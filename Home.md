# myanalysis

E72 ビームラインと TPC の較正の使い方メモ。共通コードは `common/`、表示用は `macro/`、物理ノートは analyzer `docs/`（この wiki が手順の正本）。

```mermaid
flowchart LR
    W(TDC window) --> H(Hodo) --> C(DC) --> D(D5)
    D -. 未収束 .-> C
```

| 段 | 順番 | ページ |
|---|---|---|
| window | ブラウザ版（`~/tdcwin.sh`）か `set_tdc_window.py` | [[TDC-Window]] |
| 最終承認 | ブラウザ版（`~/finalqa.sh` / port 8766）か `/calib approve` | [[Calibration-Automation]] |
| Hodo fit | ブラウザ版（`~/hodofit.sh` / port 8767） | [[Hodoscope-Calibration]] |
| Hodo | hdprm → t0 → hdphc | [[Hodoscope-Calibration]] |
| HTOF | run ごとの TPCPRM → helix → (Hodo → HTOF の DST → htof) × 3 → BH2 の time0_seg → × 2 | [[HTOF-Calibration]] |
| DC | t0 → drift → resi ⇄ reso | [[DC-Calibration]] |
| D5 | ref ⇄ pos、運動量は FTOF | [[D5]] |
| TPC | phase ⇄ offset、drift、gain | [[TPC-Calibration]]（[[TPC-Calibration-Procedure]]、[[TPC-Calibration-Known-Issues]]） |
| TPC 位置 | 残差 → 運動量を緩く拘束 → HSFLDCALIB | [[TPC-Position-Correction]] |
| 自動化 | 1 run の iterate / YAML dispatch | [[Calibration-Automation]] |

1 段の形: `create_runlist.py`（conf・runlist）→ `myrun.py`（decode）→ `run_*.py`（fit → param 更新）。suffix と param の決まり方は [[Decode-and-Runlist]]。反復の薄いラッパは [[Calibration-Automation]]。
