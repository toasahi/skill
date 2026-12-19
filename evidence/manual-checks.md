# 実機で確かめる手順

このリポジトリの中では確かめられない項目を、実機で確かめる手順。対象は Web とデスクトップアプリ（Tauri、Electron）。

## 振動

Web とデスクトップには、振動（ハプティクス）がない。Web の Vibration API が動くのは Android の Chrome だけで、デスクトップでは何も起きない。そのため、この項目は確かめない。保存の演出で絵と合わせる対象は、音だけになる。

## CPU の負荷

景色を 10 分表示しても、端末が熱くならないことを確かめる。

1. Release ビルドを作る。Electron はパッケージしたアプリ、Tauri は `tauri build` の成果物を使う。開発サーバーでは測らない。
2. 景色が動いている画面を開く。ウィンドウを前面に出し、ほかのアプリは閉じる。
3. 2 分待ってから、8 分間 CPU を記録する。記録するプロセスは次のとおり。
   - Electron: アプリ本体、Renderer、GPU の各プロセス。アプリの中から `app.getAppMetrics()` を 1 秒ごとに呼ぶと、`cpu.percentCPUUsage` がプロセスごとに取れる。
   - Tauri（macOS）: アプリ本体と `WebKit WebContent`。アクティビティモニタか `top -pid <pid>` で見る。
   - Tauri（Windows）: アプリ本体と `msedgewebview2.exe`。タスクマネージャーの詳細タブで見る。
   - 画面を描くシステムのプロセス。macOS は `WindowServer`、Windows は `dwm.exe`。
4. OS の「視差効果を減らす」（macOS）か「アニメーション効果」をオフ（Windows）にして、同じ測定をもう一度行う。ループが止まり、CPU が下がることを確かめる。
5. 1 と 3 を 3 回くり返す。平均とばらつきを書く。

記録する項目は次のとおり。

| 項目 | 記録すること |
|---|---|
| 機種、OS、画面のリフレッシュレート | 例: MacBook Air M2、macOS 15、60 Hz |
| ビルド | Electron か Tauri か、その版 |
| 動きあり | プロセスごとの CPU の平均（3 回分）とばらつき |
| 動きを減らす設定 | 同じ |
| 本体の温度とファン | 触った感じでもよい |

## `linear()` が使えるか

物理の曲線は CSS の `linear()` で書く。WebView によっては使えないので、配布先ごとに確かめる。

1. 配布する OS ごとに、アプリの DevTools のコンソールで `CSS.supports('animation-timing-function', 'linear(0, 1)')` を実行する。
2. `false` が返ったら、その環境では Web Animations API の keyframes に同じ点を並べる。特に Linux の Tauri（WebKitGTK）の版に気をつける。

## 文字の読みやすさ

`physics.py apca` は、縁取り（テキストシャドウ）が文字の下で最大の濃さになると仮定して測る。実際の濃さはぼかしの半径と文字の太さで変わるので、景色がいちばん明るい時刻の画面を実機で開き、本文が読めることを目で確かめる。
