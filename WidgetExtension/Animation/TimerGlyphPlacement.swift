//
//  TimerGlyphPlacement.swift
//  WidgetExtension
//
//  Created by Naoya Maeda on 2026/07/22.
//

import SwiftUI

extension View {
    /// timer テキストの末尾桁が中央に来るよう配置する。
    func alignedTrailingDigit(to side: CGFloat, expandedLayout: Bool = false) -> some View {
        self
            .frame(width: side * 9, height: side)
            .multilineTextAlignment(.trailing)
            .offset(x: -side * (expandedLayout ? 8 : 4))
    }
}
