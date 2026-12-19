# 検証の記録

`skill.md` を作り直したときの実験と照合の結果。値はすべて `parsley-storage/nautipath-app` の develop、commit `5657b2e`（2026-12-15）から読んだ。

| ファイル | 中身 | 作り直すコマンド |
|---|---|---|
| `audit-skill.md` | `skill.md` の Nautipath の色が、出典の file:line にあるか | `python3 tools/audit_values.py skill.md <nautipath-app> HEAD` |
| `audit-previous-skill.md` | 作り直す前の `skill.md` の全数値を、develop と c33792e、d6cff16 で探した結果 | `git show d029300:skill.md > old.md && python3 tools/audit_values.py old.md <nautipath-app> HEAD c33792e d6cff16` |
| `physics-vs-easing.md`、`.png` | Nautipath のイージングと物理の軌跡の差 | `python3 tools/physics_vs_easing.py evidence` |
| `lanes-dive.mp4`、`lanes-anchor.mp4`、`*-strip.png` | 手調整・物理そのまま・中間を横に並べた動画とコマ | `NODE_PATH=$(npm root -g) node tools/proto/record.js evidence` |
| `derive-sea.md` | 海の定数から出した周期と、Nautipath の値の比較 | `python3 tools/derive_sea.py > evidence/derive-sea.md` |
| `color-check.md` | 地の色の段、光の色温度、昼の空の上の文字の APCA | `python3 tools/color_check.py > evidence/color-check.md` |
| `eval/round1/`、`eval/round1-score.md` | 1 回目の汎化の検証（直す前のスキル）の表と採点 | `python3 tools/score_eval.py <その回のスキルの複製> evidence/eval/round1/*.md` |
| `eval/round2/`、`eval/round2-score.md` | 2 回目の汎化の検証（1 回目の穴をふさいだスキル）の表と採点 | 同上（`round2`） |
| `manual-checks.md` | 実機で確かめる手順 | — |

## 実験の結論

### 動き

- `Easing.out(exp)`（浮上）は、線形抵抗で止まる惰性運動と同じ式。誤差は 0.000。
- 錨の `bezier(0.42, 0, 0.88, 0.85)` は、二次抵抗つきの落下（T/τ = 1.72）と、移動距離の 0.5% 以内で重なる。ただし、着底の直前の 10% で減速する。実際の落下は着底まで減速しない。
- `Easing.in(cubic)`（潜水）は、どの落下とも合わない。もっとも近い自由落下とのずれは、移動距離の 14.8%。加速度が 0 から増え続ける形で、一定の力では作れない。
- ばねは、damping と stiffness から減衰比 ζ が出る。ライフイベントの吸着は ζ 0.67、錨の外れは 0.32、着いたあとの引きは 0.30。
- 縮尺をそろえて海の定数から出すと、波と横揺れの周期は Nautipath の値の 0.77〜0.85 倍になる。Nautipath は 1.2〜1.3 倍ゆっくり動いている。上下揺れの固有周期（3.11 秒）は、Nautipath の揺れ（7.5 秒）の 0.41 倍。灯籠の漂流（80 秒）は 0.3 m/s の流れの 4.6 倍速く、錨の時定数は 20 kg の錨の 3.4 倍遅い。

推す案は「物理そのまま」。並べた動画では、三次の潜水は最初の 0.4 秒ほとんど動かず、最後に自由落下の 1.5 倍の速さで画面の下に着く。中間（k = 0.5）は両方の欠点を半分ずつ持つだけで、物理の正確さを優先する方針では選ぶ理由がない。

### 色

- 地の 5 段の明度は、OKLCH で等間隔ではない（変動係数 0.58）。Beer–Lambert の等間隔（0.37）のほうが近いが、どちらにも従っていない。
- 推す案は、地の色を「場面に実際にある距離」で Koschmieder の式から出すこと。OKLCH は見分けられるかの確認（隣の段との明度の差 0.02 以上）にだけ使う。
- 灯りの色は黒体の軌跡の上にある。dusk だけが外れる（Duv −0.0143）。
- 昼の空の上の本文は、縁取りがないと APCA の基準（|Lc| 75）を満たさない。

### 汎化の検証

宇宙旅行、航海、デスクワーク、ドライブ、登山の 5 つのテーマで、スキルと `tools/` だけを渡した新しいエージェントに表を埋めさせた。各回 5 体。採点は `tools/score_eval.py` で、表に書かれたコマンドを再実行して値を突き合わせる。

| 基準 | 1 回目 | 2 回目 |
|---|---|---|
| (a) 色と動きの値が、表のコマンドの再実行で再現する | 81〜97% | 5 テーマとも 100%（211 個中 211 個） |
| (b) Nautipath の値を、式を通さずに写していない | 写しは 0 件。手計算の値 1 つ（24 s）が偶然一致 | 0 件 |
| (c) テーマどうしの違い（動きの時間の重なり） | 0〜12% | 0〜50%（デスクワークと登山が 50%） |
| (c) テーマどうしの違い（地の色の OKLab 距離） | 0.045〜0.376 | 0.020〜0.453 |

(c) で色が近い組は、光が同じ太陽の組か、地の段が暗い面ばかりの組（宇宙船の中、部屋の奥、夕方の松林）だった。同じ光源なら同じ色になるのは物理として正しいので、スキルの欠陥とはみなさない。

2 回目の報告から、さらに次を直した（3 回目は回していない）。

- `sun` と `sky` に露出を重ねない。`ramp` に `--white` を渡さない（白の基準が二重にかかる）。
- `linear()` の点の上限を 512 から 8192 に上げた（細かく振動するばねで誤差 0.0102 が出た）。
- `scale --m`、`parallax --period`、`calc`、`ramp --incidence` を足した。軌道の高さからの `sky` と、無重力の `bounce` が止まる不具合を直した。
- 低い太陽の光は黒体の軌跡から外れるので、Duv の確認から外した。文字は景色の照明を受けない画面の光とした。
