# TPC の時間・ドリフトの較正の流し方

[[TPC-Calibration]] の phase・offset・drift を、`iterate_tpc_calib.py` で磁石オフ・オンの組ごとに回す手順。gain と TPCPOS は含まない。

```mermaid
flowchart LR
    B(BcOut の DST を作り直す) --> K(退避) --> OFF(磁石オフ hsoff) --> ON(磁石オン hson) --> N(no-drift の 1 組) --> C(2602–2607 にコピー) --> P(ビーム貫通・K run の phase)
```

## 何が何を決めるか

ヒットの y は analyzer の `TPCHit::Calculate` で次の順に決まる。

1. `GetCTime`: TDC を時間 t にする（aty 1、全パッド共通。較正しない）。
2. `GetCClock`: 事象の CoBo の clock c を、そのパッドの CoBo の aty 3 (A, t_s, w) で c' = c + A·Freq((c − t_s)/w) に直し、t に足す。w = 0.001 ns なので、c > t_s の事象だけ A（ほぼ −80 ns、時計の 1 周期）ずらす段差になる。
3. `GetDriftLength`: y = (t − p0)·v（aty 2。p0 がパッドごとの時間オフセット、p1 = v がドリフト速度）。
4. TPCPOS でパッド面の位置を直す。

| 段 | 基準 | 決めるもの |
|---|---|---|
| hit（`DstTPCHitBcOutTracking`） | BcOut の直線の外挿 | phase（A, t_s と、`--ofs-update` で CoBo 一律の p0）、全体と AsAd ごとの p0 の高さ |
| trk（`DstTPCTracking` / `DstTPCHelixTracking`） | TPC のトラック | パッドどうしの p0 の差、layer ごとの v |

1 ns は y で約 0.055 mm。

## 準備

1. **BcOut の DST を今の conf で作り直す。** hit の段の基準になる。DST に入っている param が古いと TPC の y の絶対位置がずれる（run 2594–2596 の古い DST は標的で y が 2.6 mm ずれていた）。BLC2 の合わせ方は [[DC-Calibration]]。
2. **conf**: 組ごとに `param/conf/analyzer_e72_tpciter_{hsoff,hson}.conf`。TPCPRM は書き込み先（組のいちばん小さい run）、TPCPOS は使う map、`HSFLDCALIB`。
3. **runlist**: `runmanager/runlist/scratch/tpciter_{hsoff,hson}_{hit,trk}.yml`。出力は `/group/had/sks/Users/sryuta/JPARC2025E72/scratch_root/tpciter/`。hson の trk は Helix の固定のコピー（[[TPC-Calibration-Known-Issues]]）を `bin` に書く。
4. **退避**: 対象の TPCPRM と `param/TPCPHASE/TpcPhase_NNNNN.root` を `/group/had/sks/Users/sryuta/backup/<テーマ>/` に置く。節目ごとに版を残す（`*.after_<段>_<日付>`）。
5. `--dry-run` で、読む DST、書く TPCPRM、run 番号、hadd の出力を確かめる。

## 回し方

tmux の中で流す。myanalysis の直下で:

```bash
./calibration/scripts/iterate_tpc_calib.py --set hsoff --schedule trk,hit,trk,hit --hit-common --local-except-helix \
    --trk-ywin 35 --trk-ywin-max-layer 13 --drift-max-dev 0.01
./calibration/scripts/iterate_tpc_calib.py --set hsoff --schedule trk,hit --hit-common --local-except-helix \
    --trk-ywin 35 --trk-ywin-max-layer 13 --no-drift
```

磁石オンは `--set hson` で同じ（新しい param から始めるときは hit を先に、`--schedule hit,trk,hit,trk,hit`）。

| オプション | 理由 |
|---|---|
| `--hit-common` | hit と trk が同じ p0 を別の基準で決めると引っ張り合う。BcOut は全体と AsAd の高さ、trk はパッドどうしの差、と分担する |
| `--trk-ywin 35 --trk-ywin-max-layer 13` | 内側の layer の残差は y に強く依存する。BcOut のビームは y = −27〜+31 mm にしかないので、trk も同じ高さ（\|y\| < 35 mm）で p0 を決める。layer 14 以上は y に依らないので全部使う |
| `--drift-max-dev 0.01` | 内側の layer の v は反復のたびに上がり続ける。外側（layer 15 以上）の中央値の ±1 % に抑える |
| `--no-drift`（最後の 1 組） | 抑えても v は収束しない（中間の layer が行ったり来たりする）。最後は v を止め、p0 だけを合わせる |
| `--local-except-helix` | hit と磁石オフの trk はログインノードで速く終わる。Helix だけ LSF |

1 回の再構成の目安: hit 7–15 分、磁石オフの trk 50–70 分、磁石オンの trk（6 run の Helix、LSF）3.5–10 時間。

## 出力

`results/tpc_calib_iter/<set>_<開始時刻>/`（myanalysis）:

| 何 | 中身 |
|---|---|
| `iter_log.txt` | 起動のオプション、各段の開始・終了、stat の json の状態 |
| `steps/NNN_iXX_<hit\|trk>_<phase\|offset\|drift>.log` | 各段の `run_tpc.py` の出力 |
| `params/NNN_.../` | その段の後の TPCPRM、TpcPhase、QA の PDF |

TPCPRM は書き込み先（`param/TPCPRM/e72/TPCParam_e72_run02594`、`_run02601`）を直接更新する。

## 確かめるもの

| 段 | 見るもの | 目安 |
|---|---|---|
| phase | CoBo ごとの A、t_s、c0、外した点の数 | A はほぼ −80 ns。c0 が大きいまま、t_s が窓の外なら fit の失敗 |
| offset | fit したパッドの数、\|Δp0\| の 68 %・95 %、hit と trk で向きが逆でないか | 最後の組で trk の 68 % が 1 ns 以下 |
| drift | layer ごとの傾き a と v、上下限に当たった layer | |
| 再構成し直した残差 | パッドごとの残差のピーク（trk・BcOut）、hit と trk の相関 | 相関が負なら引っ張り合っている |

段ごとの数を並べるには `/group/had/sks/Users/sryuta/tmp/tpc_iter_20261028/summarize.py <記録のディレクトリ>`、パッドごとの残差のピークは `/group/had/sks/Users/sryuta/tmp/tpc_val_hsoff/padres.py hit|trk <out.npy> <DST...>`（まだ myanalysis に入っていない）。

## 磁石オンの param を run にコピーする

2601–2607 は 1 つの param（`TPCParam_e72_run02601`）を共有し、2602–2604・2606・2607 に同じ中身をコピーする。run ごとに phase を確かめると、CoBo0 の +1〜+2.6 ns のほかは ±1 ns 以内でそろっている。

## ビーム貫通 run と K run の phase

日時の違う run（ビーム貫通 2489–2537、K run 3774・3778）は CoBo の位相が変わるので、磁石オンの param をコピーして run ごとに phase だけを合わせる。p0 のパッドごとの差と v はそのまま。

`/group/had/sks/Users/sryuta/tmp/bt_phase/bt_phase_chain.sh <元の TPCParam> [事象数=20000] [回数=2]`（まだ myanalysis に入っていない）:

1. run ごとの `TPCParam_e72_runNNNNN` を元の param のコピーにする（前のものは `/group/had/sks/Users/sryuta/backup/bt_phase_<日付>/`）。
2. 先頭の事象で Helix（LSF、500 事象/job、noise pad off、固定の binary）。
3. run ごとに hadd（LSF）→ `run_tpc.py <hadd> phase --mode trk --rebin 2`。1 回目は `--ofs-update`、2 回目は付けない。

環境変数 `BTPHASE_RUNS`（run の一覧のファイル）と `BTPHASE_WORK`（作業場所）で対象を変えられる。

確かめ方:

```bash
python3 /group/had/sks/Users/sryuta/tmp/bt_phase/check/c0_table.py <work>/out/r1 <work>/out/r2   # run・CoBo ごとの c0、失敗に "!"
python3 /group/had/sks/Users/sryuta/tmp/bt_phase/check/c0_side.py <work>/out/r2                  # fit の c0 / 段差の外側から直接求めた c0
```

2 回目の c0 が 0 から大きく外れた run・CoBo、fit と直接の値が 5 ns 以上違うもの、skip は、その run だけ事象を増やして（5 万事象）出し直す。2 回目は p0 を変えないので、1 回目の失敗は 2 回目では直らない。

## helix を流す前に、その run の CoBo を確かめる

CoBo の phase（aty 3）と CoBo ごとの一律の時間のずれは run ごとに決める。`param/TPCPRM/TPCParam_example` の phase の行は 0 のまま。run を helix（Tracking も同じ）で流す前に、その run の TPCPRM で次を確かめる。

1. その run 用の `TPCParam_e72_runNNNNN` があり、phase の行がその run で当てたものになっている。
2. 先頭の数千〜2 万事象の helix で `run_tpc.py <helix> phase --mode trk --rebin 2 --debug` を流し、CoBo ごとの c0 を見る。数 ns 以内ならよい。数十 ns、段差の位置が窓の外、段差の大きさ A が約 −80 ns から大きく外れる、のどれかがあれば、上の手順で phase を合わせ直す。
3. 統計の少ない run は段差の fit が失敗しやすい。A・t が同じ時期のほかの run と大きく違うときは、その CoBo を時期の中央値に置き換えるか、その run を使わない。

## run ごとの TPCPRM（helix を全統計で流す前）

磁石オンの確定の param（`TPCParam_e72_run02601`）を土台に、run ごとに CoBo の位相（aty 3 の A, t_s）と AsAd ごとの一律の時間のずれ（aty 2 の p0 を AsAd ごとに一律にずらす）を合わせる。パッドどうしの p0 の差と v は土台のまま。HTOF の較正（[[HTOF-Calibration]]）の前にやる。上の「ビーム貫通 run と K run の phase」の chain は位相だけを合わせ、`--ofs-update` を使う古いやり方。今はこちらを使う。

`/group/had/sks/Users/sryuta/tmp/tpc_runprm/calib_pass.sh pi|k [run あたりの事象数=100000]`（まだ myanalysis に入っていない）:

1. 対象の run の `TPCParam_e72_runNNNNN` を土台のコピーにする（先に退避する）。
2. 土台の param で各 run の先頭 10 万事象の helix を作る（LSF、3000 事象/job、固定の binary）。conf は `analyzer_runNNNNN_dst_tpchelix.conf` の TPCPRM だけをその run のものに替えた写し。
3. hadd（LSF）→ `run_tpc.py <hadd> phase --mode trk --rebin 2`。`--ofs-update` は使わない（外れた fit の c0 がそのまま CoBo の全パッドに入り、10 ns 級のずれになる）。
4. `guard_phase.py <土台> <その run の param>`: A が −95〜−65 ns の外、または t_s が土台から 5 ns を超えて動いた CoBo は、土台の行に戻す。
5. 位相 fit と offset fit の入力が、位相を反映する前に作った同じ helix ROOT の場合は、`run_tpc.py <hadd> offset --mode trk --common --debug` で生の AsAd 共通 p0 変化を測る。位相と AsAd の値をそのまま両方足すと、同じ CoBo のずれを二度足すことになる。採用した CoBo 位相 fit のベースラインを $c_0$ とし、位相による p0 変化が $-c_0$ なので、AsAd に適用する残りは `delta_p0_asad_residual = delta_p0_asad_measured + c0` とする。この二つを足した合計は生の AsAd 測定値と一致する。CoBo 位相を据え置いた場合は、その CoBo の $c_0$ を補正式に入れない。fit 済み pad が5個未満の AsAd は補正を0にし、全体中央値で代用しない。

位相補正後に helix を作り直してから offset を測る方法も使える。その場合、offset fit は位相補正後に残ったずれを測るため、$c_0$ をもう一度引かず、測定値をそのまま AsAd 補正にする。どちらの方法でも、fit 結果を本番 param に直接書かず、候補で確認する。

| 組 | やり方 | 理由 |
|---|---|---|
| π（2602–2604、2606、2607） | run ごと | 10 万事象で足りる |
| K（3774–3779、3781） | 7 run をまとめて 1 つ出し、7 run に同じものを入れる | K ビームは TPC のトラックが少なく、run ごとでは位相の fit が壊れる（A が −62〜−134 ns） |

- K の組は、位相の段の位置が土台と違う CoBo がある（CoBo 3・4 で t_s ≈ 20–23 ns）。ガードが外したら、同じ組の前の fit と合っているかを見て、手で通す。位相を反映する前の helix を使って AsAd offset も fit する場合は、上の式で同じ CoBo の位相成分を差し引く。位相反映後に helix を作り直した場合は、その新しい ROOT で `offset --mode trk --common` を測る。古い ROOT の生の offset を位相補正後の param にそのまま重ねない。
- 確かめ方: 全統計の helix で `phase --mode trk --rebin 2 --debug` と `offset --mode trk --common --debug`（param を書かない）。2026-11-04 の π の組では、A はどの CoBo も約 −80 ns、c0 は 2 ns 以内、AsAd の残りは大半が 1.3 ns 以内（約 0.07 mm）。10 万事象の run ごとの A（−78〜−86 ns）の差は fit の揺れだった。
- 終わったら、`analyzer_runNNNNN_dst_tpchelix.conf` の TPCPRM を run ごとのファイルに替えてから helix を作る（conf を替える前に退避する）。

## 新しい TPCHelix conf の既定値（2026-12-11 追記）

`dst_create_runlist.py` で新しい TPCHelix 系 conf を作る場合、共通 TPCPRM は `TPCParam_e72_example`、TPCPOS は `TPCPositionCorrectionMap_e72_1`、DCGEO は RA2=-0.654° の `param/DCGEO/example/DCGeomParam_e72_example` を使う。HS 磁場は `HSFLDCALIB: 1.0051` と `SHSMAPSCALE: 1.0183` を組にする。run 別 TPCPRM が既存confで選ばれていればそれを優先し、複数の異なる参照があって一意に決まらない場合は自動選択しない。

磁場off の新規confを作るときは `dst_create_runlist.py --field-off ...` を指定する。これは新しく作るconfの `HSFLDHALL: 0.0` を強制し、`--ref` から磁場onの値を引き継がない。すでにあるconfは自動で書き換えない。

