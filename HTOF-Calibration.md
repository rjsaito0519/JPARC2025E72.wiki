# HTOF の較正（`run_hodo.py ... htof`）

HTOF の TDC offset、PHC、MIP を、TPC のトラックから予想した π の到着時間に合わせて決める手順。中身（式、fit の決め方、図）は analyzer のマニュアル `docs/htof/manual/htof_tof_manual.pdf` にある。ここは流し方だけ書く。

```mermaid
flowchart LR
    T(run ごとの TPCPRM) --> HX(helix の DST) --> HD(Hodo の DST) --> HT(HTOF の DST) --> CAL(run_hodo.py htof)
    CAL -- 3 周 --> HD
    CAL --> B(BH2 の time0_seg 補正) --> HD2(さらに 2 周)
```

## 組と param

1 つの組（同じ時期の run）で 1 つの param を作り、組の run すべてがそれを使う。`run_hodo.py` は組の最初の run の param に書く。

| 組 | run | 書く param（analyzer の `param/`） |
|---|---|---|
| π | 2601、2602、2603、2604、2606、2607 | `HDPRM/e72/HodoParam_run02601_Pi`、`HDPHC/e72/HodoPHCParam_run02601_Pi` |
| K | 3774〜3779、3781 | `HDPRM/e72/HodoParam_run03774_Pi`、`HDPHC/e72/HodoPHCParam_run03774_Pi` |

組の run の `analyzer_run0XXXX_dst_tpchelixhtof.conf` と Hodo の conf の HDPRM・HDPHC は、どれも組の param を指しておく。

## 前提: TPC の helix

HTOF の予想の時間は、helix の DST の運動量と飛んだ長さで決まる。先に TPC 側をそろえる。

- `analyzer_run0XXXX_dst_tpchelix.conf` の TPCPOS（確定の map）、`HSFLDCALIB`、TPCPRM（その run 用の `TPCParam_e72_run0XXXX`）。
- run ごとの TPCPRM は、CoBo の位相と AsAd ごとの時間のずれをその run で合わせたもの（[[TPC-Calibration-Procedure#run-ごとの-tpcprmhelix-を全統計で流す前]]）。
- helix は全統計で作る（1 job 3000 イベントほどに分けて LSF）。出力は `/group/had/sks/Users/sryuta/JPARC2025E72/root/run0XXXX/run0XXXX_TPCHelix.root`。

## 1 周の流し方

analyzer の直下で decode と DST、myanalysis の直下で fit する。最初に組の param を退避する。

```bash
# analyzer
cp param/HDPRM/e72/HodoParam_run02601_Pi param/HDPHC/e72/HodoPHCParam_run02601_Pi \
   /group/had/sks/Users/sryuta/backup/<テーマ>/
./runmanager/myrun.py runlist/scratch/hodo_02601-02607_6runs.yml              # Hodo の DST（今の param で）
./runmanager/myrun.py runlist/scratch/dst_tpchelixhtof_02601-02607_6runs.yml  # HTOF の DST
# myanalysis
./run_hodo.py 2601 2602 2603 2604 2606 2607 htof
```

K の組は `hodo_03774-03781_7runs.yml`、`dst_tpchelixhtof_03774-03781_7runs.yml`、`./run_hodo.py 3774 3775 3776 3777 3778 3779 3781 htof`。オプションは要らない（ビームの seg の除外、π の bit だけの offset、予想の時間を引いた PHC は常にかかる）。

- HTOF の DST は 1 run 1 job で数分（`./bin/DstTPCHelixHTOF <conf> <TPCHelix.root> <Hodo.root> <out>` を bsub で並べてもよい）。
- `run_hodo.py ... htof` は組の run をまとめて fit し、HDPRM（offset、MIP）と HDPHC（PHC）を書く。HTOF の DST が Hodo の DST より古いと止まる（[[Hodoscope-Calibration#fit-の結果が無いとき古いとき]]）。
- 書いたあとの log の警告を見る: `fit limit`（PHC が走査の端に張り付いた ch）、`without an absolute`（π が 100 本未満で絶対 offset が付かない seg）。

## 回す回数と収束

1 周ごとに param を周の番号つきで退避し、前の周と比べる。

| 見るもの | 目安 |
|---|---|
| 1 MIP での PHC の補正量の動き（seg 6 以上） | 90% 点で 0.002 ns 以下 |
| MIP | ±1% |
| 絶対 offset | ±0.02 ns |

新しい helix から始めると 3 周でここまで来る。窓まわりの seg 0〜5 は周ごとに揺れ、seg 1〜4 の PHC は fit の端に張り付く。どちらも前からで、そのままにしている。

## BH2 の `time0_seg` の補正

time0 を出した BH2 の seg ごとに、π の dt_pi のピークがずれる（π の組で seg 3 → 9 の向きに +0.29 → −0.14 ns）。HTOF の 3 周が収束したあとに 1 回入れ、そのあとさらに 2 周回す。

- 置き場所: HDPRM の BH2 の行 `CId 3, PlId 0, SegId <seg>, AorT 1, UorD 10`、p0 = c、p1 = 1。行が無い seg は c = 0。
- 効き方: HTOF の DST が `ctof_htof = cl_time − time0 − c`（`time0_seg_corr` の branch に c）、`HTOF_Calib` の予想の時間にも c が入る。
- 決め方: seg ごとの π（p 0.25〜0.6）の dt_pi のピークから、π の数で重みを付けた平均を引いた残り r を、今の c に足す（c_new = c_old + r）。π が 200 本未満の seg は行を書かない。

```bash
python3 /group/had/sks/Users/sryuta/tmp/htof_redo/time0seg_corr.py --dry-run \
    /gpfs/home/had/sryuta/analyzer/JPARC2025E72/param/HDPRM/e72/HodoParam_run02601_Pi 02601 02602 02603 02604 02606 02607
# 残りを見て、--dry-run を外して書く。そのあと Hodo → HTOF の DST → run_hodo.py を 2 周
```

（`time0seg_corr.py` はまだ myanalysis に入っていない。）2 周のあとで、もう一度 `--dry-run` を流し、残りが ±0.01 ns 以内なら終わり（2026-11-04 は ±0.002 ns）。

## QA

```bash
root -l -b -q 'calibration/macros/htof_tof_qa.C("results/img/run02601/run02601_HTOF_TOF_QA.pdf", "/group/had/sks/Users/sryuta/JPARC2025E72", "02601,02602,02603,02604,02606,02607")'
```

| 見るもの | 2026-11-04 の値（π の組 / K の組） |
|---|---|
| π の dt_pi の半幅（p 0.15〜0.25 / 0.25〜0.4 / 0.4〜0.6） | 0.261 / 0.249 / 0.254 ns、0.255 / 0.244 / 0.260 ns |
| π の dt_pi の dE 依存（最大のずれ） | 0.10 ns / 0.14 ns |
| 陽子の m²（p 0.3〜0.4、PDG 0.880） | 0.877 / 0.930 |
| 面ごとの π の dt_pi | ±0.02 ns / 面 0 だけ −0.076 ns |

半幅が 0.25 ns 前後、面と seg のずれが 0.02 ns 以下なら HTOF の較正としてはよい。陽子の m² は TPC の運動量に強く依るので、HTOF の判定には使わない（K の組の 0.930 は TPC 側、原因は未確認）。

## 終わったら

- param の版（周ごと）と使った helix の条件を記録する（analyzer の `docs/htof/`）。
- マニュアルの図は analyzer の `docs/htof/manual/fig/` で作り直す（入口の関数はファイル名ではなく `make_figs`、`make_phcfit_fig`）:

```bash
root -l -b -q -e '.L /home/had/sryuta/JPARC2025E72/macro/htof_manual_make_figs.C' -e 'make_figs()'
```

## 既知の問題

- π の dt_pi がトラックの dip 角に依る（TPC の縦の尺度を疑っている、未解決）。高い dE の陽子が遅れて見えるのも同じ仲間と見ている。
- K の組: 陽子の m² が高い、面 0 が低い（どちらも未確認）。
- BH2 の seg ごとの傾きの元（BHT の offset か）は確かめていない。
