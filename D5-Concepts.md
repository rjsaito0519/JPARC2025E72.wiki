# D5 の仕組み

## 配置と座標

| | z [mm] | 座標 |
|---|---|---|
| BLC1a | −180〜−120 | BcIn（z = 0 が行列の入射面 `D5ZIn`） |
| BLC1b | +120〜+180 | 同上 |
| BLC2 | 中心 −1299.8 | FF（行列の出射面 `D5ZOut` = BLC2 の中心） |

BLC1a/b は入射面を挟んで対称。d5 ツリーの `blc1_x/y`・`blc2_x/y` はどちらも各座標の z = 0 での値、`d5_mtxout_*` は D5ZOut での値。

## 転送行列

`param/TM/e72/D5TransferMatrix_runXXXXX`（`create_runlist.py --d5 --mom` が作る）。

- 2 次までの行列で、入射面の (x, u, y, v, δ) を出射面の (x, u, y, v) に運ぶ（単位は cm・mrad・%）。
- 運動量: P = `CentralMomentum` × (1 + δ/100)。`CentralMomentum` は run の公称値を入れるだけで、行列そのものは全 run で同じ（もとは e40 の頃からある `TransferMatrix.param` の `D5Matrix`。どの磁場で作ったかは不明）。
- y の 1 次: y_out = 1.236 y + 0.327 v（cm, mrad）。BLC1 → BLC2 を直線で外挿すると縦方向が合わないのはこのため（直線外挿の Δy は位置合わせの指標にならない）。

## fit（`D5Track`）

BLC1 の入射状態 (x, u, y, v) と δ の 5 パラメータを、BLC1 と BLC2 の全ワイヤーの残差で同時に fit する（Minuit2）。

```
χ² = Σ_BLC1 (残差/Res)² + Σ_BLC2 (残差/Res)²,   NDF = N_hit − 5
```

- BLC2 の予測は行列で D5ZOut まで運んで、そこから直線でワイヤーの z へ。
- 組に使う BLC の飛跡: χ²/NDF < BLC1 50、BLC2 20（UserParam `D5MaxBlc1Chi2Ndf` / `D5MaxBlc2Chi2Ndf`）。BcIn・BcOut 単体の χ²/NDF は、較正した粒子では 1 に立つ（run 2580 の K decode で K は中央値 0.91 / 0.92）。同じ decode の π は t0・drift が K に合わせてあるので BLC1 約 13、BLC2 約 5 にずれる。カットは粒子をまたいで同じ値なので、π を K decode で使うときは注意。
- BLC1 と BLC2 の組を `d5_fit_chi2_ndf` の昇順で並べ、`d5_pair_rank` = 0 がいちばんよい組。
- 主なブランチ: `d5_fit_x0/u0/y0/v0`、`d5_delta`、`d5_momentum`、`d5_fit_chi2_ndf`、`d5_mtxout_x/u/y/v`。

## D5 だけでは決まらないもの

- **BLC1 の x の共通平行移動と δ**: BLC1 を x に −12.6 mm と +7.7 mrad 動かすのと δ = 1 % がほぼ同じに見える。→ BLC1 の共通 x は動かさない（導出と図は [[D5-Alignment-Method]]）。
- **中心運動量 P(δ=0) と δ の目盛り**: 行列が正しい前提でしか決まらない。→ 外の基準（[[D5-Momentum-FTOF]]）。
- **どの行（x か u）の光学が違うか**: BLC1・BLC2 で測る量は x と u の 2 つ、未知の δ が 1 つで、残る拘束は 1 つだけ。

## 粒子の窓

BLC の t0 は粒子ごとに違う（BLC を通る時刻が飛行時間の分ずれる。π と K で BLC1 約 10.6 ns、BLC2 約 5.2 ns）。

- 較正は 1 種類の粒子の窓（`beam_flag`）で通す。p̄ ビームの run は K 窓（`--kaon`）。
- 窓の違う粒子は残差がずれる（K で合わせると π は BLC1 で ±0.35 mm の 2 山）。D5 fit の χ²/NDF も、K 窓は約 2、π などは約 9 の山になる。
- ⟨δx − δu⟩ も粒子で違う（π と K で s にして 0.1 mm）。
