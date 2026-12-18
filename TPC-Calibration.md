# TPC の較正

TPCでは、電荷と時刻の応答を整え、ドリフト時間からhit位置を求めます。時間原点、時間と距離の対応、電荷応答、位置補正を分けて扱います。

## 入力と補正の関係

| 要素 | 主な観測量 | 評価するもの |
|---|---|---|
| 時間オフセット | 時刻・時間差・位置との相関 | チャンネル間の時間原点 |
| ドリフト変換 | 時刻と参照位置の関係 | 時間から距離への変換 |
| ゲイン | 電荷分布・エネルギー損失に関する分布 | パッド間の相対応答 |
| 位置補正 | hitと飛跡の残差 | 空間的な偏り |

時間原点のずれとドリフト変換のずれでは、位置に現れる依存性が異なります。中心のずれだけでなく、時間・ドリフト位置に伴う傾きも確認します。

## QAで見ること

電荷は粒子種、通過距離、入射角、通過領域などにも依存します。同じ種類の試料や比較可能な条件を選び、単純な電荷の差とゲインの差を区別します。全体分布が揃っても、パッドや領域ごとの偏りが残る場合があります。

時間・位置のQAでは、平均的な残差と空間依存を合わせて読みます。統計の少ない領域や未測定の領域では、測定のある場所と同じ精度を保証できません。補正の適用範囲と不確かさも結果の一部です。

## 公開コードとの対応

| 処理 | 主な実装 |
|---|---|
| 時間オフセット | [tpc_time_offset_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/tpc_time_offset_calib.cpp) |
| ドリフト変換 | [tpc_drift_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/tpc_drift_calib.cpp) |
| 電荷応答の較正 | [tpc_gain_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/tpc_gain_calib.cpp) |
| hit位置の較正 | [tpc_pos_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/tpc_pos_calib.cpp) |
| エネルギー損失を用いた評価 | [tpc_dedx_pid_calib.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/analysis/src/tpc_dedx_pid_calib.cpp) |

位置補正の反復と独立検証は[TPC位置の補正概念](TPC-Position-Concepts)を参照してください。
