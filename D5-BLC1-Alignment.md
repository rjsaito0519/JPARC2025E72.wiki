# D5 による BLC1 の位置合わせ（`run_dcprm.py` のあと、`run_d5.py`）

BcIn / BcOut の単体較正（[[DC の較正|DC-Calibration]]）のあと、D5 転送行列を通して **BLC2 を固定**し、**BLC1a・BLC1b を独立に平行移動**して合わせる。移動は DCGEO の Ofs 列だけに入れる。

```
run_d5.py <run...> {ref,pos} [--kaon] [--factor F] [--tol T] [--debug] [--force]
```

run は複数渡せる（run ごとに処理）。param の準備と測定だけをして、decode（myrun）は外で回す。粒子は DC の較正と同じ窓（p̄ ビームの run なら `--kaon`）。

## 何で何を決めるか

| 量 | 決め方 |
|---|---|
| BLC1a/b の y | BLC1 の Res を 1000 倍にした DCGEO で D5 fit する（fit が BLC2 だけで決まる）。「fit の直線 − BLC1 の飛跡」の芯の平均を dy とする |
| BLC1a/b の x の傾き成分（a に +s、b に −s） | fit を使わない指標 ⟨δx − δu⟩ = 0（BLC1 の飛跡を行列で運び、BLC2 の x に合う δ と傾き u に合う δ を比べる） |
| BLC1 の x の共通平行移動 | δ（運動量）と区別できないので変えない |

## 準備

```bash
./create_runlist.py --d5 2580 K --mom 0.735   # D5 の conf・runlist・行列（CentralMomentum は公称値）
```

## 1 サイクル

```bash
RUNS="2580 2585 2587 2589 2592"
./run_d5.py $RUNS ref --kaon
#   → BLC1 の Res を ×1000 にした DCGEO のコピーと conf を tmp に作り、
#     runlist 2 本（通常の D5 と BLC2 基準の D5）を runmanager/runlist/scratch/d5/ に作って、流すコマンドを表示する
cd /home/had/sryuta/analyzer/JPARC2025E72/runmanager
./myrun.py runlist/scratch/d5/d5_02580-02592_5runs.yml --local
./myrun.py runlist/scratch/d5/d5bc1reso_02580-02592_5runs.yml --local
cd -
./run_d5.py $RUNS pos --kaon
#   → d5_pos_review で dy と s を測り、表を出す
#     未収束の run: DCGEO の BLC1a/b の Ofs に書く（DCGEO をバックアップしてから）
#     収束した run: 何も書かず、確認の PDF（d5_plane_resi_qa）を出す
```

Ofs を書いた run は、BcIn の面ごとの段差を取り直してから次のサイクルに入る:

```
myrun で BcIn を decode → run_dcprm.py <run> resi --bcin --kaon → run_d5.py <run> ref --kaon → myrun D5 ×2 → run_d5.py <run> pos --kaon → …
```

収束: |dy| < max(`--tol`, 統計誤差の 2 倍)、かつ |s| < `--tol`（既定 0.01 mm）。

`pos` は始める前に、tmp のコピーの DCGEO が本番と BLC1 の Res 以外で一致すること（`ref` のやり直し忘れ）と、D5 の出力が param より新しいことを確かめる。

## 出力

| 何 | 場所 |
|---|---|
| 収束表 | `/group/had/sks/Users/sryuta/tmp/d5_align/d5_pos_summary_<runs>.txt` |
| 測定の PDF | `results/img/runXXXXX/d5_pos_review_runXXXXX.pdf` |
| 確認の PDF | `results/img/runXXXXX/d5_plane_resi_qa_runXXXXX.pdf` |
| DCGEO のバックアップ | `/group/had/sks/Users/sryuta/backup/dcgeo_d5pos_<日時>/` |

## D5 で決まらないもの

BLC1 の共通 x と中心運動量 p0 は D5 だけでは決まらない。外の基準（FTOF × Geant4）で run ごとに運動量の補正（k、P(δ=0)）を決め、`common/include/params.h` の `d5_ftof_momentum_corr` に置いている。

詳しい方針・注意・実績（run 2580〜2592）は analyzer の `docs/d5_beam/D5_CALIBRATION_FLOW.md`、`docs/d5_beam/FTOF_MOMENTUM_CALIBRATION.md`。
