//
//  FramePlaybackCanvas.swift
//  WidgetExtension
//
//  Created by Naoya Maeda on 2026/07/22.
//

import SwiftUI

/// timer Text + コマフォント + SimpleBlinkingView でコマ送りを組み立てるキャンバス。
struct FramePlaybackCanvas: View {
    var side: CGFloat

    private var anchorDate: Date {
        Date() - FramePlaybackConfig.timelineAnchorSkew
    }

    private var halfCount: Int {
        FramePlaybackConfig.frameCount / 2
    }

    var body: some View {
        ZStack {
            earlyLayers
            lateLayers
                .mask(
                    SimpleBlinkingView(blinkOffset: 1)
                        .frame(width: side, height: side)
                )
        }
        .frame(width: side, height: side)
        .clipped()
    }

    /// 0〜7コマ。0は下地、1〜7は blinkOffset をずらして表示・非表示を切り替える。
    private var earlyLayers: some View {
        ZStack {
            frameLayer(index: 0, usesBlinkMask: false)

            ForEach(1 ..< halfCount, id: \.self) { index in
                frameLayer(index: index, usesBlinkMask: true)
            }
        }
    }

    /// 8〜15コマ。外側の点滅マスクで後半1秒だけ前面に出す。
    private var lateLayers: some View {
        ZStack {
            ForEach(halfCount ..< FramePlaybackConfig.frameCount, id: \.self) { index in
                frameLayer(index: index, usesBlinkMask: true)
            }
        }
    }

    @ViewBuilder
    private func frameLayer(index: Int, usesBlinkMask: Bool) -> some View {
        let text = Text(
            anchorDate + 1 + FramePlaybackConfig.frameDuration * CGFloat(index),
            style: .timer
        )
        .font(.custom("\(FramePlaybackConfig.fontPrefix)\(index)-Regular", size: side))
        .alignedTrailingDigit(to: side)

        if usesBlinkMask {
            text.mask(
                SimpleBlinkingView(
                    blinkOffset: -FramePlaybackConfig.frameDuration * CGFloat(index)
                )
                .frame(width: side, height: side)
            )
        } else {
            text
        }
    }
}
