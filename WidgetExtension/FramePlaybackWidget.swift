//
//  FramePlaybackWidget.swift
//  WidgetExtension
//
//  Created by Naoya Maeda on 2026/07/22.
//

import SwiftUI
import WidgetKit

@main
struct FramePlaybackWidgetBundle: WidgetBundle {
    var body: some Widget {
        FramePlaybackWidget()
    }
}

struct FramePlaybackWidget: Widget {
    let kind = "FramePlaybackWidget"

    var body: some WidgetConfiguration {
        StaticConfiguration(kind: kind, provider: FramePlaybackProvider()) { entry in
            FramePlaybackEntryView(entry: entry)
                .containerBackground(for: .widget) {
                    Color.black
                }
        }
        .configurationDisplayName("Frame Playback")
        .description("timer とカスタムフォントでコマ送りアニメーションを表示します")
        .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
        .contentMarginsDisabled()
    }
}

struct FramePlaybackProvider: TimelineProvider {
    func placeholder(in context: Context) -> FramePlaybackEntry {
        FramePlaybackEntry(date: .now)
    }

    func getSnapshot(in context: Context, completion: @escaping (FramePlaybackEntry) -> Void) {
        completion(FramePlaybackEntry(date: .now))
    }

    func getTimeline(
        in context: Context,
        completion: @escaping (Timeline<FramePlaybackEntry>) -> Void
    ) {
        completion(Timeline(entries: [FramePlaybackEntry(date: .now)], policy: .never))
    }
}

struct FramePlaybackEntry: TimelineEntry {
    let date: Date
}

struct FramePlaybackEntryView: View {
    var entry: FramePlaybackEntry

    var body: some View {
        GeometryReader { geo in
            let side = max(geo.size.width, geo.size.height)
            FramePlaybackCanvas(side: side)
                .frame(width: side, height: side)
                .position(x: geo.size.width / 2, y: geo.size.height / 2)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .clipped()
    }
}

#Preview(as: .systemSmall) {
    FramePlaybackWidget()
} timeline: {
    FramePlaybackEntry(date: .now)
}
