# 較正runのグループ化と参照方針

このページはHodoグループと、短いphysics runのBc/D5パラメータ参照を決める正本です。較正の承認は引き続き人が各段で行います。

## Hodoグループ

- Hodoは統計量が必要なので、同じビーム条件・運動量・設定範囲を保つrunをおよそ2時間分まとめます。2時間は目安であり、厳密な上限ではありません。
- 端数のために極端に短いグループを作らず、条件が合う近接runをまとめます。グループ境界を理由にUserParamやHodo設定を変えません。
- Hodoでは短時間physics runも統計を増やすためグループに含められます。結合ROOTと代表runを記録し、Hodoの結果・承認はグループ共有として表示します。

## TDC windowの確認

- TDC windowは各Hodoグループの代表runから、人間がヒストグラムを確認して保存します。複数グループなら、それぞれの代表runで確認します。
- 保存した窓は同じグループ内のrunへ共有し、他のUserParam項目は保持します。別グループの窓を未確認のまま自動採用しません。
- 窓確認用ROOTの準備は先に進めてよいですが、代表runでの窓の確認・保存とグループ内の整合確認が済むまで本較正を開始しません。テンプレート窓は準備用です。

## BcIn・BcOut・D5の短時間run

- この短時間ルールは、元台帳の主用途がphysics runと確認でき、測定時間が5分未満（300秒未満）の場合に適用します。BcIn・BcOut・D5は、原則として近接runの承認済み値を参照します。5分ちょうど以上には、短時間という理由だけでこのルールを適用しません。
- beam calibration、beam-through、Kbeam-triggerなど較正用の短いrunは、短時間であることだけを理由に参照へ切り替えません。元runのタイトル、用途、trigger区分を確認し、単にタイトルに「Beam」が含まれるかでは分類しません。
- 参照元は近接し、ビーム粒子・運動量・設定が一致し、BcIn・BcOut・D5の現在の人間承認subjectとパラメータが全て照合できるrunを選びます。参照元の承認や値が古い、曖昧、または範囲違いなら進めません。
- 参照はtarget自身の再較正・独立承認ではありません。表示・Slack・台帳では「参照値使用」と参照元runを明記し、target自身がfit・承認済みであるように扱いません。
- 参照移行時は既存stateと設定を履歴へ保全します。UserParam、Hodo設定、QA、実行lockを無断で消さず、共有元のparameter symlink先を書き換えません。既存D5 matrixがsourceと一致すれば維持し、未作成なら通常手順で作り、異なる既存matrixは上書きしません。

## 2026-12-05に確認した4run

元台帳のタイトルはいずれも「0.735 GeV/c Physics Run」または同等の「0.735GeV/c Physics Run」で、用途はphysicsです。タイトル中のBeam/KVC語はtrigger説明の一部であり、ビーム較正用runという意味ではありません。

| 短時間run | 時間 | 参照元 | 照合 |
|---:|---:|---:|---|
| 2178 | 2:35 | 2179 | BcIn/BcOut/D5の承認subject通過。既存D5 matrixはsourceと同一のため維持 |
| 2209 | 1:45 | 2208 | 参照設定済み。再変更なし |
| 2266 | 1:22 | 2267 | BcIn/BcOut/D5の承認subject通過 |
| 2269 | 3:24 | 2268 | BcIn/BcOut/D5の承認subject通過。元行の「scaler stop」は記録に保持 |

4runともKaon、0.735 GeV/cであり、元台帳の用途記載とtrigger説明を合わせてphysics runと確認しました。参照移行後もHodoグループの構成・QA・承認には触れません。

## 関連する手順

- [Hodoscope-Calibration](Hodoscope-Calibration)
- [Calibration-Automation](Calibration-Automation)
