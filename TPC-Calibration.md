# TPC の較正（`run_tpc.py`）

TPC のパッドごとの時間・ドリフト・gain を、analyzer の `param/TPCPRM/e72/TPCParam_e72_runNNNNN` に書く。位置の補正（`TPCPOS`）は別ページ [[TPC-Position-Correction]]。

- 実際の流し方（BcOut の DST、磁石オフ・オン、ビーム貫通 run の位相）: [[TPC-Calibration-Procedure]]
- 分かっている問題と、つまずきやすいところ: [[TPC-Calibration-Known-Issues]]

```
run_tpc.py <root> {phase,offset,gain,drift} [オプション]
```

| コマンド | 何を決める | TPCPRM の行 | 入力 |
|---|---|---|---|
| `phase` | CoBo ごとの時計の位相のずれ（1 段の段差） | aty 3（CoBo ごと） | hit: `runNNNNN_TPCHitBcOut.root`、trk: `TPCTrk_ResY_vs_ClockTime_*` を含む DST |
| `offset` | パッドごとの時間オフセット p0 | aty 2 の p0 | hit: `runNNNNN_TPCHitBcOut.root`、trk: `TPCTrk_ResY_*` のヒストを含む DST（例 `runNNNNN_TPCHelix.root`） |
| `drift` | layer ごとのドリフト速度 | aty 2 の p1（y = (t − p0)·p1） | offset と同じ |
| `gain` | パッドごとの gain（dE の MPV を目標値にそろえる） | aty 0 の p1 | `TPCCl_dE_*` のヒストを含む DST、`--tree` なら `runNNNNN_TPCHelix.root` の tpc tree |

- run 番号は入力 ROOT の `tpc/run_number` のいちばん小さい値（無ければファイル名の `runNNNNN`）。複数 run を hadd した入力では、いちばん小さい run の TPCPRM を更新する。
- `--debug`: fit と QA の PDF だけ作り、param を書かない（phase の fit の結果は `results/root/runNNNNN/runNNNNN_TpcPhase_debug.root`）。
- QA の PDF は `results/img/runNNNNN/`。
- サブコマンドに関係ないオプションはエラーになる。

## 順番（`iterate_tpc_calib.py`）

`calibration/scripts/iterate_tpc_calib.py --set hsoff|hson` が、再構成（myrun）と較正を交互に自動で回す（tmux の中で流す）。組は `hsoff`（磁石オフ 2594–2596、trk は `DstTPCTracking`）と `hson`（磁石オン 2601–2604・2606・2607、trk は `DstTPCHelixTracking`）。

```mermaid
flowchart LR
    subgraph hit[hit を 2 回]
      R1(再構成) --> P1(phase --ofs-update) --> R2(再構成) --> O1(offset) --> R3(再構成) --> P2(phase) --> R4(再構成) --> O2(offset)
    end
    subgraph trk[trk を 1 回]
      T1(再構成) --> O3(offset) --> T2(再構成) --> D(drift) --> P3(phase --debug: 評価だけ)
    end
    hit --> trk --> hit
```

外側の順番は既定で hit, hit, trk の繰り返し（`--max-iter N` 組）。`--schedule trk,hit,...` で並びを直接指定できる。
- hit: BcOut の飛跡に合わせたヒット（`TPCHitBcOut`）。trk: TPC 自身の飛跡（`TPCTracking`）。
- offset は hit で `--threshold 100`、trk で `--threshold 50`、どちらも `--ave`（`--hit-common` のとき hit は `--common`）。phase は `--rebin 2`。
- gain は自動の反復に入っていない（手で流す）。

| `iterate_tpc_calib.py` のオプション | 意味 |
|---|---|
| `--set hsoff\|hson` | 組（必須） |
| `--max-iter N` | 外側の組の数（既定 6 = hit, hit, trk × 2） |
| `--schedule hit,trk,...` | 外側の並び（`--max-iter` より優先） |
| `--hit-common` | hit の offset を `--common` にする（BcOut は AsAd ごとの共通のずれだけ、パッドごとの差は trk で決める） |
| `--trk-ywin Y`、`--trk-ywin-max-layer L` | trk の offset で、layer L 以下は \|y\| < Y mm のヒットだけを使う |
| `--drift-max-dev F` | drift の `--max-dev F` |
| `--no-drift` | trk の組で drift を決めない（offset だけ。2 回目の再構成もしない） |
| `--local-except-helix` | Helix 以外の再構成を `myrun.py --local`（ログインノード）で流す |
| `--dry-run` | 読む DST、書く TPCPRM、run 番号、hadd の出力を表示するだけ |
| `--poll-sec`、`--recon-timeout-sec` | 再構成の終わりを stat の json で見る間隔と、待つ上限 |

job 完了の Discord テキスト通知は `calibration/config/discord_local.yml`（`*.example.yml` をコピーして `chmod 600`。`enabled` / `webhook_url`）。以前の `DISCORD_WEBHOOK` 環境変数は使わない。

今の決まった流し方（`--hit-common --trk-ywin 35 --trk-ywin-max-layer 13 --drift-max-dev 0.01`、最後に `--no-drift` の 1 組）とその理由は [[TPC-Calibration-Procedure]]。

## phase の中身

`RawClock` のヒスト（位相の補正を外した ResY vs CoBo の clock）から、CoBo ごとに段差を 1 つ決める。

1. clock ごとの ResY の中心を Δclock = −ResY / v_drift [ns] にする（v_drift は TPCPRM の CoBo 平均）。
2. 段差の位置 t の初期値 ± 20 ns の点で、c0 + A·Freq((clock − t)/w) を fit する（w は 0.1 ns に固定）。
3. 1 回目の fit からの残差が、残差の中央値 ± 5 × 1.4826 × MAD を超えた点（ガウス fit の失敗など）を外して fit し直す。
4. (A, t, w = 0.001 ns) を TPCPRM の aty 3 に書く。analyzer はこの行だけを使い、補正後の clock = clock + A·Freq((clock − t)/w)。`param/TPCPHASE/TpcPhase_NNNNN.root` は fit の記録と QA 用。
5. `--ofs-update` のときは c0 を CoBo 一律の時間オフセットとして aty 2 の p0 に入れる（δp0 = −c0）。

- A は全 CoBo でほぼ −80 ns（clock の 1 周期）。大きく外れていたら QA を見る。
- t の初期値は `common/include/params.h` の `tpc_phase_step_init`（キー `"NNNNN-cobo"`）。run（セット）ごとに入れる。無いと自動推定になるが、run 2595 では段差の位置を外した。
- `--mode` は hit なら `TPCHit_*`、trk なら `TPCTrk_*` だけを読む（無ければその CoBo を飛ばす）。

## オプション

| コマンド | オプション | 意味 | 既定 |
|---|---|---|---|
| 共通 | `--mode hit\|trk`（gain 以外） | どちらのヒストを使うか | hit |
| | `--threshold N`（phase 以外） | 較正に使うヒストのエントリー数の下限（offset・gain はパッド、drift は layer） | offset 10、gain 20、drift 100000 |
| | `--debug` | param を書かない | |
| phase | `--rebin N` | 時計の軸をまとめてから profile を取る | なし |
| | `--ofs-update` | 位相の fit の定数項を、CoBo ごとの一律の時間オフセットとして p0 に入れる（中心の枠は除く） | なし |
| offset | `--ave` | fit できなかったパッドを埋める（下） | なし |
| | `--common`（hit だけ。`--ave` の代わり） | AsAd ごとに、fit したパッドの Δp0 の中央値でその AsAd の全パッドをずらす（fit したパッドが 5 未満の AsAd は全体の中央値）。パッドどうしの差は変えない | なし |
| | `--ywin Y`（trk だけ） | パッドごとの ResY vs y の 2D ヒストの \|y\| < Y mm だけで fit する | なし |
| | `--ywin-max-layer L` | `--ywin` を layer L 以下だけにかける | 全 layer |
| drift | `--max-dev F` | 外側（layer 15 以上）の Δv の中央値を全 layer から引いて外側の中央値の速度を固定し、各 layer の v をその ±F 倍に抑える | なし |
| gain | `--target-mpv M` | そろえる MPV | 200 |
| | `--rebin N` | dE ヒストのまとめ | なし |
| | `--de-source all\|pion` | dE ヒストの元（全トラック / π のトラック） | pion |
| | `--tree`、`--tree --layer` | Helix の tree から dE を作る（パッドごと / layer ごと） | ヒスト |
| | `--replace` | gain = 目標/MPV にする（既定は前の gain に倍率を掛ける） | 掛ける |
| | `--ave` | fit できなかったパッドを埋める（下） | なし |

fit の細かい設定（幅・χ²/ndf・ピークの探し方など）はオプションにせず、C++ の中で固定している。offset の χ²/ndf の上限はかけない。

## fit できなかったパッドの埋め方（`--ave`）

offset と gain で共通（`common/include/tpc_pad_fill.h`）。

1. 埋めるのは、fit で更新できなかったパッド。中心の X 字の枠（不感領域）は対象外。
2. 参照するのは、fit で更新され、同じ layer・同じ AsAd の値から外れていないパッド（gain は中央値の 0.5〜2 倍、offset は中央値 ± 5 × 1.4826 × MAD）。
3. 両隣（row ± 1）がどちらも参照できて、同じ AsAd なら、その平均。
4. そうでなければ（枠や不感パッドの隣、AsAd の境目）、同じ layer・AsAd の参照パッドの中央値（3 個以上あるとき）。
5. それも無ければ前の値のまま。

AsAd をまたいだ隣を使わないのは、offset が AsAd の境目で大きく跳ぶため（run 3774 で隣どうしの差の中央値が、同じ AsAd 内 1.6、境目 18）。gain は境目でもほぼ変わらない。

QA のマップでは、fit = 100、両隣の平均 = 70、AsAd の中央値 = 40。

**offset の hit だけは「ずらす」。** BcOut 基準の hit で fit できるのはビームの通るパッドだけ（run 2594–2596 の hadd で 508 / 5135）。そこで hit では p0 そのものではなく、fit したパッドの Δp0 を上と同じ規則（両隣の平均 → AsAd の中央値）で求めて、今の p0 に足す。trk で決めたパッドごとの差は残り、BcOut で決まる全体の位置だけが伝わる。同じ入力で、埋めたパッド（約 3600）の p0 の変化は 68 % で 0.6 ns（上書きしていたときは 6.8 ns）。trk は p0 で埋める（ほぼ全パッドを fit できるので、埋めるのは数十パッド）。

## drift の注意

- layer ごとに ResY vs y（hit は BcOut の y、trk は TPC トラックの y）を |y| ≤ 40 mm で 1 次式に fit し、傾き a から δv = −a/(1+a)·v を各パッドの p1 に足す。
- 自動の反復では trk だけで回す。`--mode` は hit なら `TPCHit_ResY_vs_Y_*`、trk なら `TPCTrk_ResY_vs_Y_*` だけを読む。
- 内側の layer 5〜8 は残差が y に対して直線にならない（[[TPC-Position-Known-Issues]]）。
- layer 0〜4 は統計が閾値に届かず fit しない（v は 0.055 のまま）。
- トラックだけでは y 全体の縮尺は決まらない。反復すると内側・中間の layer の v が行ったり来たりして収束しない（[[TPC-Calibration-Known-Issues]]）。`--max-dev 0.01` で抑え、最後は drift を止める。

## gain の注意

- `--tree`（π ビームの run の Helix の tpc tree、`common/include/tpc_gain_tree.h`）：
  - トラック：ヒット数 10 以上、0.2 < p < 1.6 GeV/c、dE/dx が π の Bethe-Bloch の期待値の ±25 % 以内で、π と陽子の中間より下（期待値の大きさはデータから決める）。
  - ヒット：クラスタサイズ 1、パッドへの入射角 α（`theta_diff` を ±π で折り返したもの）が layer 0〜9 で 0.1、10 以上で 0.2 未満、|y| < 50 mm、sqrt(1+dz²) < 1.15。
  - 量：1 mm あたりの dE を、π の Bethe-Bloch で 1 GeV/c に換算したもの（12.5 mm あたり）。
  - パッドの MPV（80 ヒット以上）を内側（9 mm パッド）と外側（12.5 mm パッド）でそれぞれそろえる。外側は今の大きさのまま。内側全体は、同じトラックの内側と外側の dE/dx（truncated mean、全クラスタ）が等しくなる倍率をかける。
  - `--target-mpv`、`--rebin`、`--de-source`、`--replace` はヒストのモードだけ。
- 全 π run（2489、2516、2601〜2607）で fit できるのは 3291 / 5135 パッド。layer 0〜4、9〜10 はほとんど取れない。1 パッドの統計誤差は約 4 %、パッドどうしの gain の差は約 7 %。
- 内側の倍率は電荷で違う（負電荷 0.87、正電荷 0.93）。原因は未解明。
- K run 3774 の応答は π の run より約 6 % 低い。π の run の gain をそのまま K run には使えない。
- 詳しくは analyzer の `docs/tpc/report/tpc_gain_20261028/`。
- ヒストのモード（`TPCCl_dE_*`）は、fit できるパッドが一部だけ（run 2601 で約 1000 / 5135）で、0 付近の低い山や細すぎるピークに fit することがある（幅が下限 5 付近、MPV < 120 のもの。QA で確認する）。
- 中心の枠（633 パッド）の gain は 0 にする。
