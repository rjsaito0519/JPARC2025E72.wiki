# Hodoscope の較正（`run_hodo.py`）

```
run_hodo.py <run...> {hdprm,t0,hdphc,htof} [--kaon] [--ftof] [--debug] [--force]
```

入力は `DATA_DIR/runXXXXX_Hodo.root`（`create_runlist.py --hodo` が張るリンク）。fit の結果を `update_param.py` が param に書く。`--debug` は fit と PDF だけで param を書かない。run を複数書くと 1 つずつ処理する（htof だけはまとめて fit）。共通の動き（バックアップ、終わりのコード）は [Setup](Setup#較正スクリプトに共通の動き)。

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

## PHC を使うセグメント

PHC の fit が使えないセグメントには、同じ検出器・同じ側の使えるセグメントの平均を書く。使えるかどうかの決め方:

- `calibration/scripts/phc_conf.py` にその run・検出器（`"02585_Pi_bht": [16, 50]` の形）があれば、その範囲を使う（手で決める）。
- 無ければ自動: どちらかの側で fit に使ったイベント（時間の窓と dE の fit 範囲の中）が 300 未満、または fit できなかったセグメントを使わない。χ²/ndf は使わない（統計が多いほど大きくなり、よいセグメントほど外れるため）。
- HTOF は自動の判定をせず、手の範囲が無ければ全セグメントを使う（HTOF_Calib に別の確認がある）。

自動の判定は、`*_PHC` が書き出す `n_fit`（イベント数）・`chi2_ndf`・`fit_status` を使う。これらの列が無い古い fit 結果では、自動の判定ができずに止まるので、fit し直す（`run_hodo.py <run> hdphc` は fit から通すので問題ない）。

## fit の結果が無いとき・古いとき

`update_param.py` は、組の検出器ごとに fit の結果を確かめる。

- **無い**（`no fit output`）: 警告を出してその検出器だけ飛ばす。その検出器の行は今の値（テンプレートのデフォルトなど）のまま。decode は止まらず、補正がかからないだけ。
- **入力の decode より古い**（`older than the decode`）: どの行も書かずに止まる。decode し直したあと fit していない（前の fit の残り）。入力の decode は `DATA_DIR/runXXXXX_Hodo.root` の先。htof は `_TPCHelixHTOF.root` も見る。

`run_hodo.py` は、組の fit の実行ファイルが 1 つでも無ければ、fit を始める前に止まる（`build.sh` でビルドする）。

## 出力

| 何 | 場所 |
|---|---|
| fit の PDF | `results/img/runXXXXX/`（例: `run02580_T0_Offset_Pi.pdf`） |
| fit の結果（`update_param.py` が読む） | `results/root/runXXXXX/`（例: `run02580_T0_Offset_Pi.root`） |
