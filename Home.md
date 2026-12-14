# 解析と較正の考え方

検出器の観測値から物理量を再構成し、その信頼性を評価するための基本的な考え方をまとめます。較正、飛跡再構成、品質評価を結びつけて解析結果を理解します。

## 概念の道筋

```mermaid
flowchart LR
  A[条件のそろったデータ] --> B[検出器応答の較正]
  B --> C[位置・時刻・運動量の再構成]
  C --> D[独立な品質評価]
  D --> E[不確かさと由来の記録]
```

## 各検出器

- [較正の基本概念](Calibration-Concepts)
- [Hodoscope の較正](Hodoscope-Calibration)
- [DC の較正](DC-Calibration)
- [D5 の概念](D5) / [D5 の補足](D5-Concepts)
- [TDC window](TDC-Window)
- [TPC の較正](TPC-Calibration) / [TPC 位置の概念](TPC-Position-Concepts)
