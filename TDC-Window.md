# TDC window の概念

TDC windowは、時間情報のうち信号として受け入れる範囲を定める条件です。信号を選ぶ操作と、受け入れた信号の時刻を較正する操作を区別します。

## 似ている三つの範囲・補正

| 要素 | 意味 |
|---|---|
| hitの受入window | 時間条件を満たすhitを選ぶ |
| 時間オフセット | 受け入れた信号の時間原点を揃える |
| fit範囲 | 推定に使う分布の領域を選ぶ |

windowとfit範囲を同じものとして扱うと、受入効率の変化とfitの変化を混同します。raw TDCの値、変換後の時刻、時間差では、原点や単位も異なり得ます。

## QAで見ること

信号の山だけでなく、背景、複数の時間構造、境界付近の分布を見ます。窓が狭すぎると、較正に必要な信号を落としたり分布を途中で切ったりします。広げる場合も、追加されたhitが信号か背景かを確認します。

選択後はhit数や効率、時間差、他の観測量との整合性を評価します。時間分布が似ていても、検出器ごとの原点やトリガー条件まで同じとは限りません。また、イベントの対応付け自体の不整合は、時間窓の調整とは別に調べる必要があります。

## 公開コードとの対応

| 役割 | 実装 |
|---|---|
| windowを扱う調整処理 | [set_tdc_window.py](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/scripts/set_tdc_window.py) |
| 時間分布とwindowの表示 | [tdc_window_web.html](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/tdc_window_web/tdc_window_web.html) |

選択後の時間応答は[Hodoscopeの較正](Hodoscope-Calibration)、ドリフト時間への変換は[DCの較正](DC-Calibration)を参照してください。
