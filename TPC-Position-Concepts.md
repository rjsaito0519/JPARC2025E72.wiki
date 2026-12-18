# TPC 位置の補正概念

TPCのhit位置には、パッドの幾何学、ドリフト変換、検出器全体の位置合わせ、局所的な歪みが影響します。局所hitの残差と、検出器全体の飛跡や運動量のずれを区別して評価します。

## 何を参照して補正するか

| 参照 | 得られる情報 | 注意すること |
|---|---|---|
| TPC内部の飛跡fit | hit間の局所的な整合性 | fit自身が吸収できる変形がある |
| 外部の飛跡やビーム試料 | 検出器間の整合性 | 通過した領域の制約が中心になる |
| 運動量や質量などの情報 | 曲率・全体の尺度の検証 | 位置補正とは異なる系統誤差も含む |

内部fitの残差が小さくなっても、曲率や運動量の偏りまで消えたとは限りません。たとえば曲率としてfitに吸収される変形は、局所残差だけでは区別しにくくなります。

## 補正マップと反復

hit残差は、そのhitを再構成した時点の補正マップに対応します。既に補正を適用した試料から求める残差補正は、元のマップに対する追加量として理解する必要があります。補正の累積と、ゼロからの置換は異なる操作です。

更新後は再構成して残差を評価し直します。試料が通った領域、hit数、不確かさを併せて見ることで、局所的な改善と未拘束の領域を区別できます。

## 公開コードとの対応

| 処理 | 主な実装 |
|---|---|
| helix残差からのパッド単位の推定 | [tpc_pos_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/tpc_pos_calib.cpp) |
| ビーム試料による位置マップの更新 | [tpc_position_update.py](https://github.com/rjsaito0519/JPARC2025E72/blob/main/analysis/scripts/tpcpos/tpc_position_update.py) |
| 参照試料による残差の評価 | [tpcpos_residual_beamthrough.py](https://github.com/rjsaito0519/JPARC2025E72/blob/main/analysis/scripts/tpcpos/tpcpos_residual_beamthrough.py) |
| 試料の空間的なcoverage | [tpcpos_coverage_beamthrough.py](https://github.com/rjsaito0519/JPARC2025E72/blob/main/analysis/scripts/tpcpos/tpcpos_coverage_beamthrough.py) |

時間・ゲインとの関係は[TPCの較正](TPC-Calibration)、入力と検証の区別は[較正の基本概念](Calibration-Concepts)を参照してください。
