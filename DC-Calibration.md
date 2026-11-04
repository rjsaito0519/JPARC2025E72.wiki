# DC の較正（`run_dcprm.py`）

BcIn（BLC1a/b）と BcOut（BLC2a/b）をそれぞれ単体で較正する。

```
run_dcprm.py <run...> {t0,drift,resi,reso} [--bcin|--bcout|--all] [--kaon] [--separate] [--debug] [--force]
```

`--bcout` が既定。入力は `DATA_DIR/runXXXXX_BcIn.root` / `runXXXXX_BcOut.root`。`--debug` は fit と PDF だけで param を書かない。run を複数書くと 1 つずつ処理する。drift の前にも DCDRFT の ROOT をバックアップする。共通の動きは [Setup](Setup#較正スクリプトに共通の動き)。

粒子は 1 種類に決めて、以降の D5 まで同じ窓で通す（ほかの粒子は BLC を通る時刻が違い、残差がずれる）。p̄ ビームの run では K の窓（suffix `K_...`、`--kaon`）を使う。

## 順番

BcIn と BcOut それぞれについて:

```bash
# 1. TDC の t0
./create_runlist.py --bcin 2580 K_tdc       # → myrun で decode
./run_dcprm.py 2580 t0 --bcin --kaon
# 2. ドリフト関数（x-t）
./create_runlist.py --bcin 2580 K_drift     # → myrun で decode
./run_dcprm.py 2580 drift --bcin --kaon
# 3. 面ごとの位置（Ofs）: 収束するまで decode と resi を繰り返す
./create_runlist.py --bcin 2580 K_resi      # → myrun で decode（最終段: DECODE_DIR へ）
./run_dcprm.py 2580 resi --bcin --kaon
# 4. 分解能（Res）: decode と reso を繰り返す
./run_dcprm.py 2580 reso --bcin --kaon
```

| mode | 実行ファイル | 決めるもの | 更新する param |
|---|---|---|---|
| `t0` | `BLC_TDC` | 各面の TDC の t0（立ち上がりを Erfc で fit） | `param/DCTDC/e72/DCTdcParam_runXXXXX_<S>` |
| `drift` | `BLC_DRFT` | ドリフト関数 | `param/DCDRFT/e72/DCDriftParam_runXXXXX_<S>.root`（実行ファイルが直接書く） |
| `resi` | `BLC_residual` | 各面の残差の中心 → DCGEO の Ofs に**足す** | `param/DCGEO/e72/DCGeomParam_runXXXXX_<S>` |
| `reso` | `BLC_pull` | exclusive な pull の幅 p → グループ内の Res を共通の `p × 平均(Res)` にする | 同上（Res 列） |

## resi と reso の反復

- `resi` はいまの Ofs への相対的な補正なので、**更新したら必ず decode し直してから**次の `resi` をする（古い ROOT で 2 回かけると二重になる。[[古い decode の検出|Decode-and-Runlist]] が止める）。
- `reso` は exclusive な残差（その面を抜いて fit）の pull を使う。analyzer の `UserBcInTracking.cc` / `UserBcOutTracking.cc` の `#define FillPullExclusive 1` で埋まるヒストを読む。
- `reso` の Res の束ね方: 既定は a と b で 1 つの Res、`--separate` で a・b 別、`--all` で BLC1 と BLC2 をまとめて 1 つ（`--all --separate` で 4 グループ）。

## 出力

| 何 | 場所 |
|---|---|
| fit の PDF | `results/img/runXXXXX/`（例: `run02580_BLC1_TDC_K.pdf`。BcIn が BLC1、BcOut が BLC2） |
| fit の結果（`update_param.py` が読む） | `results/root/runXXXXX/` |

## このあと

BcIn・BcOut の単体較正のあと、D5 転送行列を通して BLC1 の位置を BLC2 に合わせる → [[D5]]。
