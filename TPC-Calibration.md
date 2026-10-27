# TPC の較正（`run_tpc.py`）

TPC のパッドごとの時間・ドリフト・gain を、analyzer の `param/TPCPRM/e72/TPCParam_e72_runNNNNN` に書く。位置の補正（`TPCPOS`）は別ページ [[TPC-Position-Correction]]。

```
run_tpc.py <root> {phase,offset,gain,drift} [オプション]
```

| コマンド | 何を決める | TPCPRM の行 | 入力 |
|---|---|---|---|
| `phase` | CoBo ごとの時計の位相のずれ（`param/TPCPHASE/TpcPhase_NNNNN.root`） | aty 3（CoBo ごと） | `runNNNNN_TPCHitBcOut.root` |
| `offset` | パッドごとの時間オフセット p0 | aty 2 の p0 | hit: `runNNNNN_TPCHitBcOut.root`、trk: `TPCTrk_ResY_*` のヒストを含む DST（例 `runNNNNN_TPCHelix.root`） |
| `drift` | layer ごとのドリフト速度 | aty 2 の p1（y = (t − p0)·p1） | offset と同じ |
| `gain` | パッドごとの gain（dE の MPV を目標値にそろえる） | aty 0 の p1 | `TPCCl_dE_*` のヒストを含む DST、`--tree` なら `runNNNNN_TPCHelix.root` の tpc tree |

- run 番号は入力 ROOT の `tpc/run_number`（無ければファイル名の `runNNNNN`）から取る。複数 run を hadd した入力では `--run N` で更新する run を指定する。
- `--debug`: fit と QA の PDF だけ作り、TPCPRM を書かない（phase は `--debug` でも `TpcPhase_NNNNN.root` は書く）。
- QA の PDF は `results/img/runNNNNN/`。
- サブコマンドに関係ないオプションはエラーになる。

## 順番（`iterate_tpc_calib.py`）

`calibration/scripts/iterate_tpc_calib.py --max-iter N` が、再構成（myrun）と較正を交互に自動で回す（tmux の中で流す）。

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

- hit: BcOut の飛跡に合わせたヒット（`TPCHitBcOut`）。trk: TPC 自身の飛跡（`TPCTracking`）。
- offset は hit で `--threshold 100`、trk で `--threshold 50`、どちらも `--ave`。phase は `--rebin 2`。
- gain は自動の反復に入っていない（手で流す）。

## オプション

| コマンド | オプション | 意味 | 既定 |
|---|---|---|---|
| 共通 | `--mode hit\|trk`（gain 以外） | どちらのヒストを使うか | hit |
| | `--threshold N`（phase 以外） | 較正に使うヒストのエントリー数の下限（offset・gain はパッド、drift は layer） | offset 10、gain 20、drift 100000 |
| | `--run N` | hadd した入力で、更新する run | 入力から読む |
| | `--debug` | param を書かない | |
| phase | `--rebin N` | 時計の軸をまとめてから profile を取る | なし |
| | `--ofs-update` | 位相の fit の定数項を、CoBo ごとの一律の時間オフセットとして p0 に入れる（中心の枠は除く） | なし |
| offset | `--ave` | fit できなかったパッドを埋める（下） | なし |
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

## gain の注意

- 最近使っているのは `--tree`（Helix の tree、パッドごと、π）。クラスタサイズ 1 のヒットだけ、トラックとパッドの角度で layer 0〜9 は 0.1、10 以上は 0.2 以内を使う。
- fit で更新できるパッドは一部だけ（run 3774 の tree 方式で約 2900、run 2601 のヒスト方式で約 1000 / 5135）。残りは `--ave` を付けると両隣の平均か AsAd の中央値で上書きされる（run 2601 で約 2800 パッド）。
- `--tree --layer` は layer ごとに 1 つの倍率をかけるが、内側の layer 0〜3 は統計が少ない（数十〜数百エントリー）。
- 0 付近の低い山（ノイズ）や細すぎるピークに fit してしまうパッドがある（幅が下限 5 付近、MPV < 120 のもの。QA で確認する）。
- 中心の枠（633 パッド）の gain は、今の `tpc_gain_calib` では 0 にする。run 3774 の param は全部 0、run 2601 の param は 630 パッドが 1、3 パッドが fit された値のまま（古いコードで作ったもの）。
