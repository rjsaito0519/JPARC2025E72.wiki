# Hodoscope の較正

Hodoscopeの較正では、信号量と時刻の応答を整え、検出器間の時間差を比較できるようにします。電荷の基準、時間の基準、信号量に依存する時刻のずれを分けて扱います。

## 何を補正するか

| 要素 | 入力・観測量 | 補正の目的 |
|---|---|---|
| ペデスタル | 信号のない側のADC分布 | 電荷の基準を定める |
| 電荷応答 | ADC、MIPなどの参照応答 | チャンネル間の信号量の尺度を揃える |
| 時間オフセット | TDC分布、検出器間の時間差 | 時刻の基準を揃える |
| PHC / time-walk | ADCまたはToTと時間差の相関 | 信号量による時間のずれを減らす |

適用する項目は読み出し方式によって異なります。時間差のゼロは、選んだ参照粒子や基準検出器に対する較正上の基準です。物理的な飛行時間そのものとは区別して読みます。

## QAで見ること

PHCでは、信号量に対する時間差の傾きと、補正後の時間差分布を合わせて確認します。全体のピークが細くなることに加え、segmentごとの中心や幅、評価に残った統計も重要です。対象が減っただけで全体が細く見える場合を区別します。

ADCのpeak fitでは、fit範囲、ピーク位置、幅、背景との重なりを確認します。低統計で平均や中央値を代表値に使う場合は、fit中心とは別の推定として、計算範囲と統計量を伴わせます。

チェレンコフ検出器の光電子数分布は、ADCのピークとは別の応答情報です。表示された分布がどの係数で再構成されたものかも含めて読みます。

## 公開コードとの対応

| 処理 | 主な実装 |
|---|---|
| 信号量・TDC応答の推定 | [BHT_HDPRM.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BHT_HDPRM.cpp)、[BH2_HDPRM.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BH2_HDPRM.cpp) |
| 電荷ピークの共通fit | [mip_fit.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/common/src/mip_fit.cpp) |
| 時間差のオフセット | [T0_Offset.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/T0_Offset.cpp) |
| PHCの例 | [BHT_PHC.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BHT_PHC.cpp)、[BH2_PHC.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BH2_PHC.cpp) |
| 光電子数のQA | [cherenkov_npe_qa.h](https://github.com/rjsaito0519/JPARC2025E72/blob/main/common/include/cherenkov_npe_qa.h) |

信号を受け入れる時間範囲の考え方は[TDC window](TDC-Window)、中心指標の違いは[較正の基本概念](Calibration-Concepts)にまとめています。
