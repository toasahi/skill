| 節 | 項目 | 値 | 式 | 入力と出典 |
|---|---|---|---|---|
| 設計思想 | 世界 | シルバーバンク（北緯 20°、ドミニカ共和国の北の浅瀬）を帆走する 12 m のヨット。12 月 17 日 9 時（地方太陽時）。観測者はコックピットの舵の後ろに立つ航海者で、目は水面上 2.5 m。アプリは Tauri のデスクトップ版の航海日誌（長い目標の記録） | — | テーマ「航海」。場所・時刻・目の高さは仮定 |
| 設計思想 | 対応 | 目標＝航路の先の錨地。進み具合＝船の下の水深（遠いうちは深い水の上、近づくほど浅い砂の上を走り、海の色が明るくなる）。1 日の記録＝測深（水深と底の砂）。過去の記録＝海図台の海図に打たれた測深点 | — | テーマ。数字（距離、％、日数）は出さない |
| 設計思想 | 入口 | 舵輪を押すと航路の設定。航路ブイを押すと目標の一覧（ブイが沈んで戻る）。測深鉛を押すと今日の記録。コンパニオンウェイ（船室への口）を押すと海図台と過去の記録。テンダー（小舟）を押し出すと寄港地の一覧 | — | — |
| 設計思想 | 本人の値 | その日の手応えが、貿易風の強さとして波長を変える。手応えが低い日は短く急な波（λ 18 m）、ふつうは λ 36 m、高い日は長いうねり（λ 72 m）。周期は水深 4 m の分散関係で出す | `ω² = g k tanh(k h)` | 値と λ の対応は仮定。周期は下の「待っている間の揺れ」の行 |
| 設計思想 | 残す瞬間 | 測深鉛（3.2 kg の鉛）を舷側から落とす。水の抵抗を受けて 4 m 沈み、砂の底で止まる（跳ねない）。鉛の底の獣脂に砂が付く。止まったあとで、その日の記録が海図の測深点として現れる | 抵抗のある沈降、反発 | 下の「動き」の行 |
| 設計思想 | 物理と設計思想の食い違い | (1) 本文の文字の APCA が足りない。日の当たる紙と墨の組は、いちばん明るい正午でも Lc 74.8 で、75 に 0.2 届かない。紙の反射率を上げて合わせることはせず、物理の値を残した（「確かめた結果」の行）。(2) 空の色は一次散乱だけなので、昼でも暗い灰青（#22282F）に出る。実際の空より暗いが、ツールの値をとった。(3) 航路ブイの戻りは 7.806 s 揺れ続ける。UI の反応としては長いが、ζ を変えずにそのまま使う。(4) テンダーは 7.024 s 惰性で進む。ブレーキの力が働く物ではないので slide にはしない | — | — |
| 世界の定数 | 縮尺 | 12 m のヨットを 240 px に描く。20.0000 px/m、画面 1440 px = 72.00 m | `scale` | `python3 tools/physics.py scale --size-m 12 --size-px 240 --screen-px 1440`。船の長さと描く大きさは仮定 |
| 世界の定数 | 重力 | g 9.81 m/s²、画面で g_px 196.20 px/s² | — | 標準重力。`python3 tools/physics.py scale --size-m 12 --size-px 240 --screen-px 1440` |
| 世界の定数 | 時間倍率 | s = 1（全部の動きに共通） | — | スキルの初期値 |
| 世界の定数 | 媒質（水） | 海水 ρ 1025 kg/m³。σ 0.34、0.0565、0.0092 /m（R、G、B） | Beer–Lambert | 海水の密度は測定値。σ は純水の吸収、Pope & Fry 1997：`python3 tools/physics.py sigma --water`。外洋の澄んだ水を純水とみなすのは仮定 |
| 世界の定数 | 媒質（空気） | σ 0.0001036、0.0001113、0.0001309 /m（海面、視程 40 km） | レイリー散乱とかすみ | `python3 tools/physics.py sigma --air --visibility 40`。視程 40 km（貿易風帯の晴天）は仮定 |
| 世界の定数 | 光源 | 主光源：太陽（黒体 5772 K）、高度 28.30°、大気の厚さ 2.10 倍。副光源：青空（天頂の一次散乱光） | 黒体＋大気の透過 | 太陽の有効温度 5772 K（IAU）。`python3 tools/physics.py sun --elevation 28.3 --visibility 40 --white 6500` |
| 世界の定数 | 白の基準 | 6500 K（D65、昼の屋外） | — | スキルの規定（昼の屋外は D65） |
| 世界の定数 | 露出 | 9 時 60000 lx で 0.8434。正午 95000 lx で 0.9830 | 画面の明るさ ∝ 照度^(1/3) | 照度は仮定（熱帯の晴天、水平面）。`python3 tools/physics.py exposure --lux 60000`、`python3 tools/physics.py exposure --lux 95000` |
| 世界の定数 | 時刻と場所 | 北緯 20°、12 月 17 日（351 日目）。9 時 28.30°、12 時 46.62°、17 時 5.02° | `sin h = sin φ sin δ + cos φ cos δ cos H` | `python3 tools/physics.py sun-elevation --lat 20 --day 351 --hour 9 12 15 17` |
| 世界の定数 | 代表物（測深鉛） | 3.2 kg、密度 11340 kg/m³、C_d 0.9、A 0.002 m²（直径 5 cm の円柱を縦に） | — | 7 ポンドの手用測深鉛。鉛の密度は測定値。C_d と A は仮定 |
| 世界の定数 | 代表物（ヨット） | 長さ 12 m、幅 B 3.8 m、GM 1.2 m、喫水 1.8 m、船速 6 ノット（3.09 m/s） | — | 仮定（12 m のクルージングヨット） |
| 世界の定数 | 代表物（航路ブイ） | 喫水 0.4 m の小さなスパーブイ、減衰比 ζ 0.15 | — | 仮定 |
| 世界の定数 | 代表物（テンダー） | 60 kg、C_d 1、水中の正面の面積 0.15 m²、押し出す速さ 1 m/s | — | 仮定 |
| 世界の定数 | 代表物（海図台の吊りランプ） | 吊りの長さ 0.3 m | — | 仮定 |
| 世界の定数 | 代表物（砂、紙、墨、雲） | 砂の反射率 #C8BFA8、深い外洋の水の反射率 #021430、航海日誌の紙 #F5F3EE、墨 #101012、貿易風の積雲 #E6E6E6 | — | 仮定（石灰質の砂、外洋の反射率は R 0.0005・G 0.006・B 0.03 程度、白い紙、黒い墨、雲の反射率 0.8） |
| 世界の定数 | 海の深さ（地の段） | 砂の底までの水深 1、2、4、7、12 m。光の道のりは往復で 2、4、8、14、24 m。その先はバンクの外の深い外洋 | — | シルバーバンクの水深は数 m から 30 m（海図）。段の深さと、往復を 2 倍とみなすのは仮定 |
| カラーコード | 深い外洋の色（地の段の背景） | 9 時 `#010B17`（L 0.1450）。正午 `#010E1E`（L 0.1605） | 光 × 反射率 | `python3 tools/physics.py ramp --light '#D8C5A1' --albedo '#021430' --distances 0 --white 6500 --exposure 0.8434`、`python3 tools/physics.py ramp --light '#E3D3B6' --albedo '#021430' --distances 0 --white 6500 --exposure 0.9830` |
| カラーコード | 地の色 5 段（9 時、基準） | 水深 1 m `#71825E` L 0.5829、2 m `#517B5D` L 0.5431、4 m `#286F5B` L 0.4912、7 m `#0A5F59` L 0.4386、12 m `#014956` L 0.3732 | Koschmieder の式（水中） | `python3 tools/physics.py ramp --light '#D8C5A1' --albedo '#C8BFA8' --distances 2 4 8 14 24 --sigma 0.34 0.0565 0.0092 --background '#010B17' --white 6500 --exposure 0.8434` |
| カラーコード | 地の色 5 段（正午、いちばん明るい時刻） | `#7F9673` L 0.6454、`#5C8E72` L 0.6029、`#2E8070` L 0.5456、`#0C6E6D` L 0.4883、`#015569` L 0.4163 | Koschmieder の式（水中） | `python3 tools/physics.py ramp --light '#E3D3B6' --albedo '#C8BFA8' --distances 2 4 8 14 24 --sigma 0.34 0.0565 0.0092 --background '#010E1E' --white 6500 --exposure 0.9830` |
| カラーコード | 光の色（1 色） | 9 時の日光 `#D8C5A1`（OKLCH L 0.8301、C 0.0527、h 83.4）。CCT 4692 K、Duv +0.0056 | 黒体 5772 K × 大気の透過、白の基準 6500 K | `python3 tools/physics.py sun --elevation 28.3 --visibility 40 --white 6500`、`python3 tools/physics.py cct '#D8C5A1'`、`python3 tools/physics.py oklch '#D8C5A1'` |
| カラーコード | 正午の日光（紙と地を照らす光） | `#E3D3B6`（CCT 5007 K、Duv +0.0046） | 黒体 × 大気の透過 | `python3 tools/physics.py sun --elevation 46.62 --visibility 40 --white 6500`、`python3 tools/physics.py cct '#E3D3B6'` |
| カラーコード | 副光源の色（青空、天頂） | 9 時 `#22282F`（CCT 10022 K、Duv +0.0062、黒体の外）。正午 `#383D43` | 一次散乱 | `python3 tools/physics.py sky --sun-elevation 28.3 --view 90 30 10 1 0 --azimuth 180 --visibility 40 --white 6500 --exposure 0.8434`、`python3 tools/physics.py sky --sun-elevation 46.62 --view 90 --azimuth 180 --visibility 40 --white 6500 --exposure 0.9830`、`python3 tools/physics.py cct '#22282F'` |
| カラーコード | 文字の地（日の当たる航海日誌の紙） | 9 時 `#BDAF88`（L 0.7560）。正午 `#D5C9A6`（L 0.8367） | 光 × 反射率 | `python3 tools/physics.py ramp --light '#D8C5A1' --albedo '#F5F3EE' --distances 0 --white 6500 --exposure 0.8434`、`python3 tools/physics.py ramp --light '#E3D3B6' --albedo '#F5F3EE' --distances 0 --white 6500 --exposure 0.9830` |
| カラーコード | 文字の色（墨） | 9 時 `#0A0806`。正午 `#0C0B09` | 光 × 反射率 | `python3 tools/physics.py ramp --light '#D8C5A1' --albedo '#101012' --distances 0 --white 6500 --exposure 0.8434`、`python3 tools/physics.py ramp --light '#E3D3B6' --albedo '#101012' --distances 0 --white 6500 --exposure 0.9830` |
| カラーコード | 文字の不透明度の段（9 時、紙の上） | 本文 1.0 `#0A0806` Lc 61.0。副 0.8 `#2E2920` Lc 56.3。注 0.65 `#494233` Lc 48.2 | sRGB の重ね | `python3 tools/physics.py over --top '#0A0806' --alpha 1 0.8 0.65 --bg '#BDAF88'`、`python3 tools/physics.py apca --text '#0A0806' --bg '#BDAF88'`、`python3 tools/physics.py apca --text '#0A0806' --bg '#BDAF88' --alpha 0.8`、`python3 tools/physics.py apca --text '#0A0806' --bg '#BDAF88' --alpha 0.65` |
| カラーコード | 文字の不透明度の段（正午、紙の上） | 本文 1.0 `#0C0B09` Lc 74.8。副 0.8 `#343128` Lc 68.3。注 0.65 `#524E40` Lc 57.8 | sRGB の重ね | `python3 tools/physics.py over --top '#0C0B09' --alpha 1 0.8 0.65 --bg '#D5C9A6'`、`python3 tools/physics.py apca --text '#0C0B09' --bg '#D5C9A6' --alpha 1`、`python3 tools/physics.py apca --text '#0C0B09' --bg '#D5C9A6' --alpha 0.8`、`python3 tools/physics.py apca --text '#0C0B09' --bg '#D5C9A6' --alpha 0.65` |
| カラーコード | 海の上の見出し（紙の色の文字） | 正午の紙の色 `#D5C9A6` を見出しに使う。深い外洋の上 Lc −73.8、水深 12 m の上 −59.3、7 m の上 −51.3、4 m の上 −44.3（見出しは 7 m より深い段の上だけに置く） | — | `python3 tools/physics.py apca --text '#D5C9A6' --bg '#010E1E' '#015569' '#0C6E6D'`、`python3 tools/physics.py apca --text '#D5C9A6' --bg '#015569' '#0C6E6D' '#2E8070'` |
| カラーコード | 空と背景（9 時、太陽と反対側） | 真上 `#22282F`、30° `#222E39`、10° `#344247`、1° `#282D2D`、水平線 `#242829` | 一次散乱 | `python3 tools/physics.py sky --sun-elevation 28.3 --view 90 30 10 1 0 --azimuth 180 --visibility 40 --white 6500 --exposure 0.8434` |
| カラーコード | 空と背景（正午、太陽と反対側） | 真上 `#383D43`、30° `#25313C`、10° `#36444B`、1° `#2E3335`、水平線 `#2A2F31` | 一次散乱 | `python3 tools/physics.py sky --sun-elevation 46.62 --view 90 30 10 1 0 --azimuth 180 --visibility 40 --white 6500 --exposure 0.9830` |
| カラーコード | 遠景の色（貿易風の積雲、9 時） | 3 km `#9B8F70` L 0.6524、6 km `#877C5F` L 0.5884、12 km `#685E46` L 0.4848 | Koschmieder の式（空気） | `python3 tools/physics.py ramp --light '#D8C5A1' --albedo '#E6E6E6' --distances 3000 6000 12000 --sigma 0.0001036 0.0001113 0.0001309 --background '#242829' --white 6500 --exposure 0.8434` |
| カラーコード | 水面の映り込みの強さ | 真上から見ると 0.020、60° で 0.060、80° で 0.348、85° で 0.584。足元の水は底が見え、遠くの水面ほど空が映る | フレネルの式（n 1.333） | `python3 tools/physics.py fresnel --n 1.333 --angle 0 60 80 85` |
| 動き | 測深鉛の沈降（残す瞬間） | 4 m（80 px）を 1.152 s。v_t 5.564 m/s、τ 0.652 s。`linear(0.0000, 0.0055, 0.0219, 0.0489, 0.0858, 0.1318, 0.1861, 0.2477, 0.3157, 0.3893, 0.4675, 0.5497, 0.6352, 0.7234, 0.8139, 0.9062, 1.0000)`（最大誤差 0.0014） | `x = (v_t²/g′) ln cosh(g′t/v_t)` | `python3 tools/physics.py fall --mass 3.2 --rho-body 11340 --rho-fluid 1025 --cd 0.9 --area 0.002 --distance 4`。px は 4 m × 20 px/m |
| 動き | 測深鉛が砂に着く（跳ね返り） | e 0.05 で跳ね上がりは 0.0100 m（0.2 px）、0.090 s。画面では跳ねない。着いた位置で止める | 跳ね返りの高さ `e² h` | `python3 tools/physics.py bounce --e 0.05 --height 4`。e（鉛と砂）は仮定 |
| 動き | 航路ブイを押して戻る（ばね） | T₀ 1.39 s、ζ 0.15、ω₀ 4.520 rad/s。行き過ぎ 62.1%、0.5% に収まるまで 7.806 s。CSS は `spring` が出す `linear(...)`（最大誤差 0.0023）。押す指に付いて動く間は requestAnimationFrame で同じ式を解く | `x = 1 − e^{−ζω₀t}(cos ω_d t + (ζω₀/ω_d) sin ω_d t)` | `python3 tools/physics.py periods --heave 0.4`、`python3 tools/physics.py spring --zeta 0.15 --period 1.39` |
| 動き | テンダーを押し出す（惰性） | 1 m/s で押すと L 0.7805 m。7.024 s で 10% の速さに落ち、1.797 m 進む。`linear(0.0000, 0.1076, 0.1938, 0.2657, 0.3274, 0.3813, 0.4293, 0.4726, 0.5119, 0.5479, 0.5812, 0.6121, 0.6410, 0.6680, 0.6935, 0.7176, 0.7404, 0.7620, 0.7827, 0.8023, 0.8212, 0.8392, 0.8566, 0.8732, 0.8893, 0.9048, 0.9197, 0.9342, 0.9482, 0.9617, 0.9749, 0.9876, 1.0000)`（最大誤差 0.0033） | `x = L ln(1 + v₀t/L)`、`L = 2m/(ρ C_d A)` | `python3 tools/physics.py coast --v0 1 --mass 60 --rho 1025 --cd 1 --area 0.15 --until 0.1` |
| 動き | 待っている間の波（基準、手応えふつう） | λ 36 m、水深 4 m で T 6.18 s、位相速度 5.82 m/s。波高 1 m（仮定）で上下の振れ幅 ±0.5 m（±10 px） | `ω² = g k tanh(k h)` | `python3 tools/physics.py periods --wavelength 18 36 72 --depth 4`。波高は仮定、px は × 20 px/m |
| 動き | 待っている間の波（手応えが低い日） | λ 18 m で T 3.61 s、位相速度 4.99 m/s。短く急な波 | `ω² = g k tanh(k h)` | `python3 tools/physics.py periods --wavelength 18 36 72 --depth 4` |
| 動き | 待っている間の波（手応えが高い日） | λ 72 m で T 11.72 s、位相速度 6.14 m/s。長いうねり | `ω² = g k tanh(k h)` | `python3 tools/physics.py periods --wavelength 18 36 72 --depth 4` |
| 動き | ヨットの上下と横揺れ | 波が来ている間は波の周期（基準 6.18 s）で揺れる。固有周期は上下 2.95 s、横揺れ 2.78 s で、突風のあとの揺れ戻りだけに使う。横揺れの振れ幅 ±3°（仮定） | `T = 2π √((1 + C_a) d / g)`、`T = 2 C B / √GM` | `python3 tools/physics.py periods --roll 3.8 1.2 --heave 1.8`、`python3 tools/physics.py periods --wavelength 36 --depth 4`。振れ幅は仮定 |
| 動き | 海図台の吊りランプ | T 1.10 s（船の揺れに引かれて揺れる） | `T = 2π √(L/g)` | `python3 tools/physics.py periods --pendulum 0.3` |
| 動き | 船の横を流れ去るホンダワラ | 画面の幅 72 m を 6 ノットで 23.30 s | `T = 画面の幅 / 速さ` | `python3 tools/physics.py periods --drift 72 3.09`。船速は仮定 |
| 動き | 視差の比 | 近くの水面 15 m : 沖の水面 300 m : 積雲 6 km = 1 : 0.0500 : 0.0025 | `v × f / z` | `python3 tools/physics.py parallax --z 15 300 6000`。層の距離は仮定 |
| 動き | 画面の移動（カメラ）：舳先の水平線から海図・日誌へ首を回す | 90° を最大 200°/s で 0.844 s。`linear(0.0000, 0.0022, 0.0161, 0.0488, 0.1035, 0.1800, 0.2752, 0.3840, 0.5000, 0.6160, 0.7248, 0.8200, 0.8965, 0.9512, 0.9839, 0.9978, 1.0000)`（最大誤差 0.0028）。倍率 1（距離は変わらない） | 最小躍度 `x = 10τ³ − 15τ⁴ + 6τ⁵` | `python3 tools/physics.py reach --distance 90 --vpeak 200`。首の速さは仮定 |
| 動き | 画面の移動（カメラ）：舷側から水の中をのぞき込む | 下へ 50° を最大 150°/s で 0.625 s。同じ `linear(...)`。そのあと測深鉛について沈むときは、鉛の `fall` の曲線（1.152 s）で動かす | 最小躍度、ついて行く物の式 | `python3 tools/physics.py reach --distance 50 --vpeak 150`、`python3 tools/physics.py fall --mass 3.2 --rho-body 11340 --rho-fluid 1025 --cd 0.9 --area 0.002 --distance 4` |
| 動き | 止めた姿 | `prefers-reduced-motion: reduce` のとき、波・揺れ・ランプ・ホンダワラ・雲のループを全部 t = 0 の姿で止め、点滅を消す。カメラは動かさずに終わりの姿（日誌か水中）へ切り替える。測深鉛は砂に着いた姿だけを見せる | — | — |
| 動き | `linear()` が使えない WebView | `CSS.supports('animation-timing-function', 'linear(0, 1)')` が偽のとき（Linux の Tauri の古い WebKitGTK など）、上の `linear()` と同じ点を Web Animations API の keyframes に並べる | — | — |
| 確かめた結果 | 全部の値に式と入力と出典がある | 合格。出典のない値は「仮定」と書いた | — | この表 |
| 確かめた結果 | 色と動きの値がコマンドの出力と一致する | 合格。reproduced 57/57（100%）、失敗したコマンド 0、Nautipath から写した値なし | — | `python3 tools/score_eval.py . voyage.md` |
| 確かめた結果 | `linear()` の最大誤差 ≤ 0.005 | 合格。沈降 0.0014、ばね 0.0023、惰性 0.0033、首の動き 0.0028 | — | 各行の `fall`、`spring`、`coast`、`reach` のコマンド |
| 確かめた結果 | 物理の式から出ないイージングがない | 合格。`ease-in` の三次は使っていない。全部 `fall`、`spring`、`coast`、`reach` の出力 | — | — |
| 確かめた結果 | 光の色の |Duv| < 0.006 | 合格。日光 `#D8C5A1` の Duv +0.0056 | — | `python3 tools/physics.py cct '#D8C5A1'` |
| 確かめた結果 | 隣り合う地の色の明度の差 ≥ 0.02 | 合格。9 時の差は 0.0398、0.0519、0.0526、0.0654。正午は 0.0425、0.0573、0.0573、0.0720 | — | 地の色 5 段の `ramp` のコマンド |
| 確かめた結果 | いちばん明るい時刻（正午）の本文 |Lc| ≥ 75 | 不合格。紙の上の墨で Lc 74.8（9 時は 61.0）。紙の上の暗い文字は縁取りで直せず、紙より明るい面が世界にない。見出し（45 以上）と大きな文字（60 以上）は合格 | — | `python3 tools/physics.py apca --text '#0C0B09' --bg '#D5C9A6' --alpha 1`、`python3 tools/physics.py apca --text '#0A0806' --bg '#BDAF88'` |
| 確かめた結果 | 時間倍率 s が全部の動きで同じ | 合格。s = 1 | — | — |
| 確かめた結果 | Nautipath の値を写していない | 合格。色と動きの値は全部この世界の定数からコマンドで出した。純水の σ と海水の密度は物理の測定値として使った | — | — |
| 確かめた結果 | reduced-motion で全部のループが止まり、点滅が消える | 合格（設計上）。「止めた姿」の行 | — | — |
| 確かめた結果 | `linear()` が使えない WebView の代わり | 合格（設計上）。「`linear()` が使えない WebView」の行 | — | — |
