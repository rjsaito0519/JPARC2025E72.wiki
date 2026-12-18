# DC の較正

ドリフトチェンバーでは、信号時刻をワイヤーからのドリフト距離へ変換し、複数面のhitから飛跡を再構成します。時刻の原点、時間距離関係、面の位置、不確かさを区別して調べます。

## 較正で扱う要素

| 要素 | 主に見る分布 | 意味 |
|---|---|---|
| 時間原点 | TDC分布 | ドリフト時間の基準を定める |
| 時間距離関係 | 時間分布・距離に関する情報 | 時刻をセル内の距離へ変換する |
| 面の相対位置 | 面ごとの飛跡残差 | 系統的な位置の偏りを減らす |
| 測定誤差 | pull、χ²などのfit品質 | fitに与える不確かさを評価する |

時間変換と幾何学のずれは、どちらも残差に現れます。位置だけを動かして残差の一部が小さくなっても、時間距離関係が正しいとは限りません。補正後の飛跡から残差を再評価し、相互の整合性を確認します。

## 残差中心の読み方

主ピークの位置にはGaussian fitの中心を用い、分布全体の平均や中央値とは区別します。非対称な裾は中央値を動かすため、中心の点と裾の診断を混ぜて読みません。

基準面を固定し、他面とのGaussian中心の差を補正する方法では、基準面自身の絶対残差を直接ゼロへ動かしているわけではありません。面間差による収束と、図のゼロからのずれは別の量です。

fitに含まれるhitの残差は、そのhit自身の拘束を受けます。hitを外した予測との残差は独立性が異なるため、両者の幅や中心が同じになるとは限りません。

## QAで見ること

面ごとの中心と幅に加え、wire位置、入射角、ドリフト距離に対する依存性を確認します。全体を合算した分布だけでは、符号の異なる偏りが打ち消される場合があります。統計やhit選択の変化も、補正の効果と区別します。

## 公開コードとの対応

| 処理 | 主な実装 |
|---|---|
| 時間原点の推定 | [BLC_TDC.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BLC_TDC.cpp) |
| 時間距離関係 | [BLC_DRFT.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BLC_DRFT.cpp) |
| 残差のfit結果 | [BLC_residual.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BLC_residual.cpp) |
| 残差fitの共通定義 | [dcana.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/common/src/dcana.cpp) の residual_fit |
| pull・χ²による誤差評価 | [BLC_pull.cpp](https://github.com/rjsaito0519/JPARC2025E72/blob/main/calibration/src/BLC_pull.cpp) |

磁気光学を用いた検出器間の整合性は[D5](D5)、受入条件と較正の違いは[TDC window](TDC-Window)を参照してください。
