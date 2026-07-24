//
//  SimpleBlinkingView.swift
//  WidgetExtension
//
//  Created by Naoya Maeda on 2026/07/22.
//

import SwiftUI

/// 点滅フォントで「見せる / 隠す」を切り替える View。
/// `mask` に渡し、下のコマの表示可否を制御する。
struct SimpleBlinkingView: View {
    private static let anchorDate = Date() - FramePlaybackConfig.timelineAnchorSkew

    /// 点滅タイミングのずらし（秒）。大きいほど開閉が遅れる。
    var blinkOffset: TimeInterval

    var body: some View {
        GeometryReader { geometry in
            let side = max(geometry.size.width, geometry.size.height)
            Text(Self.anchorDate - blinkOffset, style: .timer)
                .font(.custom(FramePlaybackConfig.maskFontName, size: side))
                .alignedTrailingDigit(to: side, expandedLayout: true)
        }
        .clipped()
    }
}
