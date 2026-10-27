# JPARC2025E72 myanalysis

E72 の解析で使う較正・解析ツール群（このリポジトリ）。analyzer（k18-analyzer の E72 ブランチ）で decode した ROOT を読み、較正パラメータを analyzer の `param/` に書き戻す。

この Wiki では、ビームライン検出器の較正を **TDC window → Hodoscope → DC（BcIn / BcOut）→ D5** の順に、どのスクリプトで何を作り・何を更新するかをまとめる。物理的な背景や数値の経過は analyzer 側の `docs/`（KEKCC 上の `/gpfs/home/had/sryuta/analyzer/JPARC2025E72/docs/`）にある。

## 較正の流れ

```mermaid
flowchart TD
    A["create_runlist.py --hodo run 0<br/>(テンプレ param で decode)"] --> B["set_tdc_window.py<br/>USER の TDC window"]
    B --> H1["Hodo: hdprm<br/>(TDC/ADC オフセット・ペデスタル・MIP)"]
    H1 --> H2["Hodo: t0<br/>(BH2 seg ごとの T0 オフセット)"]
    H2 --> H3["Hodo: hdphc<br/>(PHC)"]
    H3 --> D1["DC: t0<br/>(DCTDC)"]
    D1 --> D2["DC: drift<br/>(DCDRFT)"]
    D2 --> D3["DC: resi<br/>(DCGEO Ofs、収束まで反復)"]
    D3 --> D4["DC: reso<br/>(DCGEO Res、反復)"]
    D4 --> E["D5: ref / pos<br/>(BLC2 基準で BLC1a/b の Ofs)"]
    E -->|未収束| D3
```

各段は同じ形をしている:

1. `create_runlist.py` で conf と runlist を作る（段ごとの suffix を付ける）
2. `runmanager/myrun.py` で decode する（bsub または `--local`）
3. `run_hodo.py` / `run_dcprm.py` / `run_d5.py` で fit して param を更新する
4. 次の段の suffix で decode し直す

| ページ | 内容 |
|---|---|
| [[セットアップ|Setup]] | パスの設定、ビルド、リンク |
| [[decode と runlist|Decode-and-Runlist]] | `create_runlist.py` の suffix、conf・param の決まり方、出力の置き場所 |
| [[TDC window|TDC-Window]] | `set_tdc_window.py` |
| [[Hodoscope の較正|Hodoscope-Calibration]] | `run_hodo.py`（hdprm / t0 / hdphc、`--ftof`） |
| [[DC の較正|DC-Calibration]] | `run_dcprm.py`（t0 / drift / resi / reso） |
| [[D5 による BLC1 の位置合わせ|D5-BLC1-Alignment]] | `run_d5.py`（ref / pos） |

HTOF（`run_hodo.py ... htof`）と TPC（`run_tpc.py`）はこの Wiki の範囲外。analyzer 側の `docs/htof/htof_calibration.md`、`docs/tpc/` を参照。

## ディレクトリ構成

| パス | 中身 |
|---|---|
| `calibration/scripts/` | 較正のフロントエンド（`create_runlist.py`、`run_hodo.py`、`run_dcprm.py`、`run_d5.py`、`set_tdc_window.py`、`update_param.py` など）。主なものは最上位にシンボリックリンクがある |
| `calibration/src/` | 較正の fit 本体（C++、1 ファイル 1 実行ファイル: `BH2_HDPRM`、`T0_Offset`、`BLC_TDC`、`BLC_DRFT`、`BLC_residual`、`BLC_pull` など） |
| `analysis/src/`, `analysis/scripts/` | 較正以外の解析・確認用（`d5_pos_review`、`d5_plane_resi_qa`、`FTOF_analysis` など） |
| `common/include/`, `common/src/` | 共通部品。`common/include/params.h` に fit 範囲のヒントや run・チャンネル固有の例外処理を置く |
| `lib/` | Python の共通部品（`config.py`、`paths.py`、`param.py`、`input_check.py`） |
| `bin/` | ビルドした実行ファイル（`build.sh` が作る） |
| `results/` | 出力（`results/img/runXXXXX/*.pdf`、`results/root/runXXXXX/*.root`） |
| `param` | analyzer の `param/` へのシンボリックリンク |
