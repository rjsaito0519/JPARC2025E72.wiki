# D5 の位置合わせの手順（`run_d5.py`）

考え方は [[D5-Alignment-Method]]。前提: BcIn / BcOut の単体較正（t0 → drift → resi → reso）が同じ粒子の窓で済んでいること。

```
run_d5.py <run...> {ref,pos} [--kaon] [--factor 1000] [--tol 0.01] [--debug] [--force]
```

## 準備

```bash
./create_runlist.py --d5 2580 K --mom 0.735   # conf・runlist・行列（CentralMomentum = 公称値）
```

日常は `./calib.py` → `iterate_d5_align` が **ループ前に** `create_runlist --d5` と `create_runlist --bcin {Pi|K}_resi` を呼ぶ（運動量は session / 表 / `--mom`）。手で先に揃える必要はない。`create_runlist.py` の `--dry-run` は効かない（runlist とリンクを書き換える）。

## 1 周

```bash
RUNS="2580 2585 2587 2589 2592"
./run_d5.py $RUNS ref --kaon
cd /home/had/sryuta/analyzer/JPARC2025E72/runmanager
./myrun.py runlist/scratch/d5/d5_02580-02592_5runs.yml --local
./myrun.py runlist/scratch/d5/d5bc1reso_02580-02592_5runs.yml --local
cd -
./run_d5.py $RUNS pos --kaon
```

| mode | すること |
|---|---|
| `ref` | BLC1 の Res を ×1000 にした DCGEO のコピーと conf を tmp に作り、runlist 2 本（通常・BLC2 基準）を作って流すコマンドを表示。param/ は触らない |
| `pos` | `d5_pos_review` で dy と s を測って表を出す。未収束 → BLC1a/b の Ofs に書く（DCGEO をバックアップしてから）。収束 → 書かずに確認の PDF（`d5_plane_resi_qa`）。`--debug` は測るだけ |

Ofs を書いた run は: BcIn を decode → `run_dcprm.py <run> resi --bcin --kaon` → `ref` に戻る。

`pos` は run ごとに、収束・書く・落ち着いた（基準の外のまま、3 回測って良くならないのが 2 回続く。|dy_a|・|dy_b|・|s| をそれぞれの許容で割った最大が前の回の 0.8 倍より小さくならない）に決める。落ち着いた run は書かずに止める（人が `d5_pos_review` の PDF を見る）。終わりのコードは、落ち着いた run があれば 3（ほかの run の Ofs を書いていても）、なければどれかの Ofs を書いたら 2、全部収束（または `--debug`）なら 0、失敗なら 1（[[DC-Calibration]] の resi・reso と同じ）。

`pos` は、tmp のコピーが本番の DCGEO と BLC1 の Res 以外で一致するか（`ref` のやり直し忘れ）と、D5 の出力が param より新しいかを先に確かめる。

## 出力

| 何 | 場所 |
|---|---|
| 収束表 | `/group/had/sks/Users/sryuta/tmp/d5_align/d5_pos_summary_<runs>.txt` |
| 周回の記録 | `results/calib/runXXXXX/d5_pos_<K|Pi>.txt`（1 行 1 回: 時刻、BLC1、許容で割った最大、判定、dy_a・dy_b・誤差・s。数え直すときは消す） |
| 測定の PDF | `results/img/runXXXXX/d5_pos_review_runXXXXX_<Pi|K|All>.pdf` |
| 確認の PDF | `results/img/runXXXXX/d5_plane_resi_qa_runXXXXX_<Pi|K|All>.pdf` |
| BLC2 基準の D5（使い捨て） | `/group/had/sks/Users/sryuta/JPARC2025E72/scratch_root/runXXXXX/runXXXXX_D5_<S>_bc1reso.root` |
| DCGEO のバックアップ | `/group/had/sks/Users/sryuta/backup/param_history/<日付>/DCGeomParam_runXXXXX_<S>.<時刻>` |

`run_d5 pos` では、計測／確認 PDF 生成前に hash を記録し、**今回書き換わった** `d5_pos_review` / `d5_plane_resi_qa` だけを Slack の run スレッドへ投稿する（連結なし。未更新なら投稿しない。失敗しても較正 exit は変えない）。成功分は `qa_manifests/<exec_id>/` へ seal し、DCGEO の fit 入力 / 時点 sha を manifest に残す。`SETTLED` や確認 PDF 作成失敗はスレッドへ短文。設定は [[Hodoscope-Calibration]] と同じ `slack_local.yml`。再送: `calibration/scripts/post_d5_qa_slack.py <run> {pos_review|plane_resi_qa} (--pdf PATH | --manifest PATH) [--kaon] [--dry-run]`（`--manifest` は seal パスの sha・run/mode/particle 一致を要求）。`ref` は投稿しない。

UserParam に `D5WireResiExclusive 0` を入れると D5 の decode が約 3 倍速くなる（D5 の結果は同じ）。ただし確認の PDF の exclusive・pull が出なくなるので、位置合わせの周回では入れない。

## 確認の PDF で見るもの

- 各チェンバー単体の fit の残差（面ごとの芯の平均が 0）
- D5 fit の残差・exclusive な残差・pull（面ごと）
- D5 fit の残差 vs ワイヤーに沿った位置（s_perp）、面が測る座標（s_para）
- D5Track の QA: δ、運動量、χ²/NDF、fit の x0・y0 と BLC1、D5 出口での「BLC2 − 行列の出力」
