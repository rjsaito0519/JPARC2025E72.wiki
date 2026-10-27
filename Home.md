# myanalysis

E72 ビームライン較正の使い方メモ。

```mermaid
flowchart LR
    W(TDC window) --> H(Hodo) --> C(DC) --> D(D5)
    D -. 未収束 .-> C
```

| 段 | 順番 | ページ |
|---|---|---|
| window | `set_tdc_window.py` | [[TDC-Window]] |
| Hodo | hdprm → t0 → hdphc | [[Hodoscope-Calibration]] |
| DC | t0 → drift → resi ⇄ reso | [[DC-Calibration]] |
| D5 | ref ⇄ pos、運動量は FTOF | [[D5]] |

1 段の形: `create_runlist.py`（conf・runlist）→ `myrun.py`（decode）→ `run_*.py`（fit → param 更新）。suffix と param の決まり方は [[Decode-and-Runlist]]。
