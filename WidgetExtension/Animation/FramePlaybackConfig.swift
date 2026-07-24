//
//  FramePlaybackConfig.swift
//  WidgetExtension
//
//  Created by Naoya Maeda on 2026/07/22.
//

import CoreGraphics
import Foundation

/// コマ送りアニメの定数。点滅マスクが約1秒オン / 約1秒オフのため、2秒で一周する。
enum FramePlaybackConfig {
    static let fontPrefix = "FrameFont"
    static let maskFontName = "Custom-Regular"
    static let frameCount = 16
    static let framesPerSecond: CGFloat = 8
    static let frameDuration: CGFloat = 1 / framesPerSecond
    /// 複数の timer Text の基準をそろえるためのオフセット。
    static let timelineAnchorSkew: TimeInterval = 60
}
