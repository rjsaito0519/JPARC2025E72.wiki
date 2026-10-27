# TDC window（`set_tdc_window.py`）

Hodoscope・Cherenkov の TDC window を USER param に書く。較正の最初に、テンプレート param で decode した Hodo の ROOT を見て決める。

## 手順

```bash
./create_runlist.py --hodo 2580 0
# myrun で decode → SCRATCH_DIR/run02580/run02580_Hodo_0.root
./set_tdc_window.py /group/had/sks/Users/sryuta/JPARC2025E72/run02580_Hodo.root BHT
./set_tdc_window.py /group/had/sks/Users/sryuta/JPARC2025E72/run02580_Hodo.root BH2
...
```

対応する検出器: BHT, T0, T1, BH2, CVC, HTOF, SAC3, SFV（U と D を重ねて表示）、BAC（和）、KVC（和）。

書き込み先は `param/USER/e72/UserParam_runXXXXX`（粒子 suffix なし。π と K で共通）。なければテンプレートからコピーして作る。いまの window は薄い灰色で表示される。

## 操作

| 操作 | 意味 |
|---|---|
| 右クリック ×2 | window の両端 |
| `w` | 最後に選んだ window を書き込む（`<検出器>_TDC  min  max`） |
| `1` | BHT モード: 右クリック ×3（両端 + π/K の境目）。`BHT_TDC`、`BHT_TDC_Pi`、`BHT_TDC_K` を書く |
| `2` | BHT モードを抜ける |

BHT の `_Pi` / `_K` はビーム粒子の窓（以降の段の `Pi` / `K`）を決めるので、π と K の山の間に境目を置く。

## このあと

USER param を作ったら、次の段で `create_runlist.py` を呼び直すと conf の `USER` が `UserParam_runXXXXX` に切り替わる（[[decode と runlist|Decode-and-Runlist]]）。BLC の TDC・TOT・ドリフト時間の window（`BLC1a_TDC` など）もこのファイルにあるが、このツールでは扱わない（テキストで直接編集する）。
