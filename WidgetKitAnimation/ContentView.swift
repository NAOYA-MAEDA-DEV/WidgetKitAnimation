//
//  ContentView.swift
//  WidgetKitAnimation
//
//  Created by Naoya Maeda on 2026/07/22.
//

import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            Text("WidgetKitAnimation")
                .font(.title2.weight(.semibold))

            VStack(alignment: .leading, spacing: 8) {
                Text("確認手順")
                    .font(.subheadline.weight(.semibold))
                Text("1. 実機へインストールする")
                Text("2. ホーム画面でウィジェットを追加する")
                Text("3. 「Frame Playback」を選ぶ")
            }
            .font(.footnote)
            .foregroundStyle(.secondary)

            Text("アニメーションはウィジェット上で再生されます。")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .foregroundStyle(.white)
        .background(Color.black)
        .preferredColorScheme(.dark)
    }
}

#Preview {
    ContentView()
}
