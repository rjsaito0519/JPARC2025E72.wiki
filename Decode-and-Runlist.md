# decode と runlist（`create_runlist.py`）

較正の各段で、どの param を使ってどこに decode するかを `create_runlist.py` が決める。conf・runlist・`DATA_DIR` のリンクを作るだけで、decode 自体はしない。

```
create_runlist.py <mode> <run...> <suffix...> [--ref RUN] [--mom P]
```

| mode | 実行ファイル | 出力の接頭辞 | suffix |
|---|---|---|---|
| `--hodo`（既定） | `bin/Hodoscope` | `Hodo` | `0`, `Pi_hdprm`, `Pi_t0`, `Pi_hdphc`（K は `K_...`）。unit 既定 **50000** イベント／ジョブ |
| `--bcin` | `bin/BcInTracking` | `BcIn` | `0`, `Pi_tdc`, `Pi_drift`, `Pi_resi`（K は `K_...`） |
| `--bcout` | `bin/BcOutTracking` | `BcOut` | 同上 |
| `--d5` | `bin/D5Tracking` | `D5` | `Pi`, `K`（`--mom` で中心運動量 GeV/c） |
| `--d5g4` | `bin/D5BeamMan` | `D5G4` | なし |

例:

```bash
./create_runlist.py --hodo 2580 Pi_hdprm
./create_runlist.py --bcin 2580 K_tdc
./create_runlist.py --d5 2580 K --mom 0.735
./create_runlist.py --bcout 2580 2585 2587 K_resi   # 複数 run: run ごとの runlist + まとめた runlist（runlist/scratch/）
```

## suffix の意味

suffix は `<粒子>_<段>`。

- **粒子（`Pi` / `K` / `0`）** が使う param ファイルを決める。`Pi_hdprm`・`Pi_t0`・`Pi_hdphc` はすべて同じ `..._Pi` の param と同じ conf を使い、較正の結果はそのファイルに上書きされていく。`0` はテンプレート param のまま（較正前）の decode。
- **段（`hdprm` / `t0` / `tdc` / ...）** は出力ファイル名にだけ付く。どの段の fit の入力にするかの目印。

粒子は BH2 で選んだビームの窓（π / K）。p̄ ビームの run でも K の窓を使う（`--kaon`）。

## 作られるもの（run 2580、`--bcin K_tdc` の場合）

| 何 | 場所 |
|---|---|
| conf | `param/conf/e72/analyzer_run02580_bcin_K.conf` |
| runlist | `runmanager/runlist/e72/bcin_run02580.yml` |
| decode の出力 | `SCRATCH_DIR/run02580/run02580_BcIn_tdc_K.root`（最終段 `hdphc` / `resi` と D5 は `DECODE_DIR/run02580/`） |
| リンク | `DATA_DIR/run02580_BcIn.root` → 上の出力 |

`run_hodo.py` / `run_dcprm.py` はこのリンク（`DATA_DIR/runXXXXX_Hodo.root` など）を入力にする。**リンクは最後に `create_runlist.py` を呼んだ段を指す**ので、fit の前に、その段で decode し終わっていることを確かめる。

## conf の param の決まり方

conf がなければ run 番号に応じたテンプレート（`param/conf/` の `analyzer_e72_example1〜3.conf`）からコピーし、`create_runlist.py` を呼ぶたびに param の行を次の順で解決し直す。

1. run・粒子ごとのファイル（例: `param/DCGEO/e72/DCGeomParam_run02580_K`）があればそれ
2. `--ref RUN` を付けたときは、その run の conf が使っている param
3. なければテンプレート（`param/DCGEO/DCGeomParam_e72_example` など）

| conf のキー | run ごとのファイル | 粒子 suffix |
|---|---|---|
| `USER` | `param/USER/e72/UserParam_runXXXXX` | なし |
| `HDPRM` | `param/HDPRM/e72/HodoParam_runXXXXX_<S>` | あり |
| `HDPHC` | `param/HDPHC/e72/HodoPHCParam_runXXXXX_<S>` | あり |
| `DCTDC` | `param/DCTDC/e72/DCTdcParam_runXXXXX_<S>` | あり |
| `DCDRFT` | `param/DCDRFT/e72/DCDriftParam_runXXXXX_<S>.root` | あり |
| `DCGEO` | `param/DCGEO/e72/DCGeomParam_runXXXXX_<S>` | あり |
| `D5MTX` | `param/TM/e72/D5TransferMatrix_runXXXXX` | なし |

## 古い decode の検出

`run_hodo.py` / `run_dcprm.py` / `run_d5.py pos` は param を更新する前に入力 ROOT を確かめる（`lib/input_check.py`）。

- 入力 ROOT を作った conf の HDPRM / HDPHC / DCGEO / DCTDC / DCDRFT のどれかが ROOT より新しい（param を変えたのに decode し直していない）→ 警告して y/N。相対的な更新（DCGEO の Ofs・Res）が二重にかかるのを防ぐ。
- リンク先が別の粒子の decode（K なのに `_Pi`）→ 止まる。

`--force` で確認せずに続ける。DCGEO は BLC1 と BLC2 で 1 ファイルなので、BcIn の resi で DCGEO を更新すると BcOut の ROOT もこの警告になる。

## decode の成功判定

`myrun.py` のプロセス exit だけでは、FAILED の run があっても成功に見える場合がある。較正の iterate（`iterate_dc_resi` / `iterate_d5_align` / `iterate_hodo_chain`）は `common.lib.decode_run` 経由で（既定は bsub、`--local` で work サーバ）:

1. `runmanager/stat/<runlist stem>.json` の期待 run がすべて `DONE`
2. runlist の各 `root` が decode 開始時刻以降に更新されている（古い ROOT の残存を拒否）

を満たしてから次の fit に進む。詳細は [[Calibration-Automation]]。


### decode中の校正設定の変更

`common.lib.decode_run.run_decode` は、myrun開始前と終了後にrunlist・conf・可変の校正設定（USER、HDPRM、HDPHC、DCGEO、DCTDC、DCDRFT、D5MTX、TPCPRM）のSHA-256を比較する。RUN entryにconfが無い場合はDEFAULTのconfを使う。生成ROOTが新しくstatがDONEでも、前後で設定内容が変わっていればFitへ渡さず、最大2回decodeし直す。3回とも設定が変わった場合は停止し、そのROOTで校正パラメータを更新しない。

並列laneで片方が設定を更新している間は、再decodeの警告が出ることがある。時刻だけでは検出できない「設定更新後にmergeが完了したROOT」も、この前後比較で検査する。dry-runでは設定の読込・ジョブ起動を行わない。回帰テストは `tests/test_decode_input_changes.py`。

## 現行テンプレートと run 別 DCGEO（2026-12-11 追記）

`create_runlist.py` は `param/<項目>/example/` を優先して雛形に使う。このため、run 別 DCGEO を初期化するときは `param/DCGEO/example/DCGeomParam_e72_example` を元にし、HypTPC の RA2=-0.654° を引き継ぐ。conf へ書く参照先も `param/DCGEO/example/...` の形にする。

磁場off の設定は conf の `HSFLDHALL: 0.0` を明示する。磁場on の値を `--ref` から継承した後でも、off 指定が優先される。既存の run 別 conf は生成器が上書きしないため、作業前に参照行を確認する。

