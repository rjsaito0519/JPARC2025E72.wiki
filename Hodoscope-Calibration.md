# Hodoscope の較正（`run_hodo.py`）

```
run_hodo.py <run> {hdprm,t0,hdphc,htof} [--kaon] [--ftof] [--debug] [--force]
```

入力は `DATA_DIR/runXXXXX_Hodo.root`（`create_runlist.py --hodo` が張るリンク）。fit の結果を `update_param.py` が param に書く。`--debug` は fit と PDF だけで param を書かない。

## 順番

各段で decode し直してから fit する（前の段の結果を入れた param で decode した ROOT を使う）。

```bash
# 1. HDPRM
./create_runlist.py --hodo 2580 Pi_hdprm    # → myrun で decode
./run_hodo.py 2580 hdprm
# 2. T0 オフセット
./create_runlist.py --hodo 2580 Pi_t0       # → myrun で decode
./run_hodo.py 2580 t0
# 3. PHC
./create_runlist.py --hodo 2580 Pi_hdphc    # → myrun で decode（最終段: DECODE_DIR へ）
./run_hodo.py 2580 hdphc
```

K の窓で較正するときは suffix を `K_...` にして、`run_hodo.py` に `--kaon` を付ける。

| mode | 実行ファイル | 決めるもの | 更新する param |
|---|---|---|---|
| `hdprm` | `<検出器>_HDPRM` | 各セグメントの TDC オフセット、ADC のペデスタルと MIP | `param/HDPRM/e72/HodoParam_runXXXXX_<S>` |
| `t0` | `T0_Offset` | BH2 セグメントごとの T0 オフセット | 同上 |
| `hdphc` | `<検出器>_PHC` | パルス高補正（PHC） | `param/HDPHC/e72/HodoPHCParam_runXXXXX_<S>` |
| `htof` | `HTOF_Calib` | HTOF（別ページの範囲外。analyzer の `docs/htof/htof_calibration.md`） | HDPRM・HDPHC |

fit 範囲のヒントや run・チャンネル固有の例外は `common/include/params.h`（`hdprm_params` など）に置く。

## 検出器の組（`--ftof`）

`--ftof` は検出器を足すのではなく、FTOF（BH2 → CVC）用の組に**入れ替える**。

| mode | 既定 | `--ftof` |
|---|---|---|
| `hdprm` | BHT, BH2, BAC, KVC, T1 | BHT, BH2, BAC, CVC, SFV, SAC3 |
| `hdphc` | BHT, BH2, T1 | BHT, BH2, CVC |
| `t0` | `T0_Offset` | 同じ |

組は `lib/config.py` の `HODO_DETECTORS` の 1 か所で決まり、`run_hodo.py`（fit する検出器）と `update_param.py`（param に書く検出器）が同じものを使う。組の外の検出器の fit 結果が `results/root/` に残っていても書かない。

## param を書かずに止まるとき

`update_param.py` は、組の検出器のうち 1 つでも次に当たると、どの行も書かずに止まる。

- fit の結果が無い（`no fit output`）。前に `--ftof` だけで回した run を `--ftof` なしで書こうとしたとき（T1 の PHC が無い）などに起きる。
- fit の結果が、入力の decode（`DATA_DIR/runXXXXX_Hodo.root` の先。htof は `_TPCHelixHTOF.root` も）より古い（`older than the decode`）。decode し直したあと fit していない。

`run_hodo.py` は、組の fit の実行ファイルが 1 つでも無ければ、fit を始める前に止まる（`build.sh` でビルドする）。

## 出力

| 何 | 場所 |
|---|---|
| fit の PDF | `results/img/runXXXXX/`（例: `run02580_T0_Offset_Pi.pdf`） |
| fit の結果（`update_param.py` が読む） | `results/root/runXXXXX/`（例: `run02580_T0_Offset_Pi.root`） |
