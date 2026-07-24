#!/usr/bin/env python3
"""
最小の GIF → Widget 用 OT-SVG フォント変換スクリプト。

やること:
  1. GIF の各コマを取り出す
  2. 16 枚に間引く
  3. 正方形へリサイズして色数を抑える
  4. 各コマを FrameFont{N}-Regular.ttf として書き出す

使い方:
  python3 -m pip install -r tools/requirements.txt

  # プロジェクトルートで実行する。第1引数は実在する GIF のパス。
  python3 tools/make_widget_fonts.py ~/Downloads/anim.gif
  python3 tools/make_widget_fonts.py ./Assets/anim.gif \
    --out-dir WidgetExtension/Fonts \
    --name FrameFont

注意:
  - 出力するのは絵コマ用フォント（FrameFont0..15）のみ
  - 点滅マスク用 Custom-Regular.otf は生成しない（同梱ファイルを使用）
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from io import BytesIO
from pathlib import Path

from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.S_V_G_ import SVGDocument
from fontTools.ttLib.tables import otTables

DIGIT_NAMES = [
    "zero", "one", "two", "three", "four",
    "five", "six", "seven", "eight", "nine",
]
FRAME_COUNT = 16
EM = 500
MAX_SIZE = 220
COLORS = 48


def extract_gif_frames(path: Path) -> list[Image.Image]:
    im = Image.open(path)
    frames: list[Image.Image] = []
    canvas = Image.new("RGBA", im.size, (0, 0, 0, 0))

    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        dispose = im.info.get("disposal", 0)
        before = canvas.copy() if dispose == 3 else None

        layer = im.convert("RGBA")
        canvas.paste(layer, (0, 0), layer)
        frames.append(canvas.copy())

        if dispose == 2:
            canvas = Image.new("RGBA", im.size, (0, 0, 0, 0))
        elif dispose == 3 and before is not None:
            canvas = before

    return frames


def sample_frames(frames: list[Image.Image], count: int) -> list[Image.Image]:
    if len(frames) <= count:
        # 足りない分は末尾を繰り返す
        while len(frames) < count:
            frames.append(frames[-1])
        return frames
    idxs = [round(i * (len(frames) - 1) / (count - 1)) for i in range(count)]
    return [frames[i] for i in idxs]


def prepare_frame(frame: Image.Image) -> Image.Image:
    frame = frame.convert("RGBA")
    bbox = frame.split()[-1].getbbox()
    if bbox:
        frame = frame.crop(bbox)

    w, h = frame.size
    scale = min(1.0, MAX_SIZE / max(w, h))
    if scale < 1.0:
        frame = frame.resize(
            (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
            Image.Resampling.NEAREST,
        )

    alpha = frame.split()[-1]
    rgb = (
        frame.convert("RGB")
        .quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        .convert("RGB")
    )
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def rgba_to_hex(r: int, g: int, b: int, a: int) -> str | None:
    if a < 16:
        return None
    if a < 255:
        return f"#{r:02x}{g:02x}{b:02x}{a:02x}"
    return f"#{r:02x}{g:02x}{b:02x}"


def frame_to_svg_paths(frame: Image.Image) -> str:
    """ピクセルを横ランレングスで <path> にする。"""
    w, h = frame.size
    scale = EM / max(w, h)
    ox = (EM - w * scale) / 2
    oy = (EM - h * scale) / 2
    px = frame.load()

    xs = [int(round(ox + x * scale)) for x in range(w + 1)]
    ys = [int(round(oy + y * scale)) for y in range(h + 1)]

    paths: dict[str, list[str]] = defaultdict(list)
    for y in range(h):
        x = 0
        y0, y1 = ys[y], ys[y + 1]
        if y1 <= y0:
            continue
        hh = max(1, y1 - y0)
        while x < w:
            color = rgba_to_hex(*px[x, y])
            if color is None:
                x += 1
                continue
            start = x
            while x < w and rgba_to_hex(*px[x, y]) == color:
                x += 1
            x0, x1 = xs[start], xs[x]
            if x1 <= x0:
                continue
            ww = max(1, x1 - x0)
            paths[color].append(f"M{x0} {y0}h{ww}v{hh}h{-ww}z")

    return "".join(f'<path fill="{c}" d="{"".join(ds)}"/>' for c, ds in paths.items())


def empty_glyph():
    return TTGlyphPen(None).glyph()


def box_glyph():
    pen = TTGlyphPen(None)
    pen.moveTo((40, 40))
    pen.lineTo((EM - 40, 40))
    pen.lineTo((EM - 40, EM - 40))
    pen.lineTo((40, EM - 40))
    pen.closePath()
    return pen.glyph()


def add_digit_gsub(font, frame_glyph: str) -> None:
    """数字（と数字の2文字）を frame グリフへ置換する。"""
    single = otTables.SingleSubst()
    single.mapping = {name: frame_glyph for name in DIGIT_NAMES}

    lookup_single = otTables.Lookup()
    lookup_single.LookupType = 1
    lookup_single.LookupFlag = 0
    lookup_single.SubTable = [single]
    lookup_single.SubTableCount = 1

    ligatures: dict[str, list] = defaultdict(list)
    for first in DIGIT_NAMES:
        for second in DIGIT_NAMES:
            lig = otTables.Ligature()
            lig.Component = [second]
            lig.LigGlyph = frame_glyph
            ligatures[first].append(lig)

    liga = otTables.LigatureSubst()
    liga.ligatures = dict(ligatures)

    lookup_liga = otTables.Lookup()
    lookup_liga.LookupType = 4
    lookup_liga.LookupFlag = 0
    lookup_liga.SubTable = [liga]
    lookup_liga.SubTableCount = 1

    lookup_list = otTables.LookupList()
    lookup_list.Lookup = [lookup_liga, lookup_single]
    lookup_list.LookupCount = 2

    feat_liga = otTables.Feature()
    feat_liga.LookupListIndex = [0, 1]
    feat_liga.LookupCount = 2
    rec_liga = otTables.FeatureRecord()
    rec_liga.FeatureTag = "liga"
    rec_liga.Feature = feat_liga

    feat_ccmp = otTables.Feature()
    feat_ccmp.LookupListIndex = [1]
    feat_ccmp.LookupCount = 1
    rec_ccmp = otTables.FeatureRecord()
    rec_ccmp.FeatureTag = "ccmp"
    rec_ccmp.Feature = feat_ccmp

    feature_list = otTables.FeatureList()
    feature_list.FeatureRecord = [rec_liga, rec_ccmp]
    feature_list.FeatureCount = 2

    def make_script(tag: str) -> otTables.ScriptRecord:
        script = otTables.Script()
        lang = otTables.DefaultLangSys()
        lang.ReqFeatureIndex = 0xFFFF
        lang.FeatureIndex = [0, 1]
        lang.FeatureCount = 2
        script.DefaultLangSys = lang
        script.LangSysRecord = []
        script.LangSysCount = 0
        record = otTables.ScriptRecord()
        record.ScriptTag = tag
        record.Script = script
        return record

    script_list = otTables.ScriptList()
    script_list.ScriptRecord = [make_script("DFLT"), make_script("latn")]
    script_list.ScriptCount = 2

    gsub = newTable("GSUB")
    gsub.table = otTables.GSUB()
    gsub.table.Version = 0x00010000
    gsub.table.ScriptList = script_list
    gsub.table.FeatureList = feature_list
    gsub.table.LookupList = lookup_list
    font["GSUB"] = gsub


def build_font(paths_inner: str, family: str) -> bytes:
    frame_glyph = "frame"
    glyph_order = [".notdef", "space", "colon", frame_glyph, *DIGIT_NAMES]
    frame_gid = glyph_order.index(frame_glyph)

    fb = FontBuilder(EM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(
        {
            ord(" "): "space",
            ord(":"): "colon",
            **{ord(str(i)): name for i, name in enumerate(DIGIT_NAMES)},
        }
    )

    glyphs = {name: empty_glyph() for name in glyph_order}
    glyphs[frame_glyph] = box_glyph()
    for name in DIGIT_NAMES:
        glyphs[name] = box_glyph()
    fb.setupGlyf(glyphs)

    advance = {
        ".notdef": (EM // 2, 0),
        "space": (EM // 4, 0),
        "colon": (EM // 5, 0),
        frame_glyph: (EM, 0),
        **{name: (EM, 0) for name in DIGIT_NAMES},
    }
    fb.setupHorizontalMetrics(advance)
    fb.setupHorizontalHeader(ascent=EM, descent=0)
    fb.setupNameTable(
        {
            "familyName": family,
            "styleName": "Regular",
            "uniqueFontIdentifier": f"{family}-Regular",
            "fullName": f"{family}-Regular",
            "psName": f"{family}-Regular",
            "version": "Version 1.0",
        }
    )
    fb.setupOS2(sTypoAscender=EM, sTypoDescender=0, usWinAscent=EM, usWinDescent=0)
    fb.setupPost()

    font = fb.font
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{EM}" height="{EM}" '
        f'id="glyph{frame_gid}">'
        f'<g transform="translate(0 -{EM})">{paths_inner}</g></svg>'
    )
    svg_table = newTable("SVG ")
    svg_table.docList = [SVGDocument(svg.encode("utf-8"), frame_gid, frame_gid)]
    svg_table.colorPalettes = None
    font["SVG "] = svg_table

    add_digit_gsub(font, frame_glyph)

    buf = BytesIO()
    font.save(buf)
    return buf.getvalue()


def convert(gif_path: Path, out_dir: Path, name: str) -> list[Path]:
    frames = sample_frames(extract_gif_frames(gif_path), FRAME_COUNT)
    out_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for i, frame in enumerate(frames):
        prepared = prepare_frame(frame)
        family = f"{name}{i}"
        data = build_font(frame_to_svg_paths(prepared), family=family)
        out = out_dir / f"{family}-Regular.ttf"
        out.write_bytes(data)
        written.append(out)
        print(f"wrote {out.name} ({len(data)} bytes, {prepared.size[0]}x{prepared.size[1]})")

    print(f"done: {len(written)} fonts -> {out_dir}")
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gif", type=Path, help="入力 GIF")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("WidgetExtension/Fonts"),
        help="出力ディレクトリ",
    )
    parser.add_argument(
        "--name",
        default="FrameFont",
        help="フォント名プレフィックス（省略時: FrameFont）",
    )
    args = parser.parse_args()
    convert(args.gif, args.out_dir, args.name)


if __name__ == "__main__":
    main()
