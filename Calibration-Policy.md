# 較正runのグループ化と参照方針

このページはPhysics runのHodoグループ化、短時間runのBc/D5参照、junk・event slipの除外方針の正本です。以下のグループ化・短時間参照・junk/slipの既定方針はPhysics runを対象とします。beam calibration、beam-through、Kbeam-triggerなど較正専用データは、その都度のユーザー指示を優先し、この既定方針を一律に適用しません。較正の承認は引き続き人が各段で行います。

## Hodoグループ

- 新しくグループを作る際の時刻は、原則として `rawdata/misc/comment.txt` の各runのSTART/STOPを優先します。各runのSTOP−STARTを合計して約2時間を目安にし、run間の待ち時間は合計に含めません。3時間以上の空きと5分未満の判定にも同じ測定時刻を使います。出典パス・該当行・台帳との差異をバッチ計画に残します。run番号・日付・START/STOPの対応・時刻の前後関係を確認し、欠落・重複・重なりがあれば台帳やraw metadataと照合してから決めます。元のcommentや台帳時刻は無断修正せず、既に承認済みのグループも組み直しません。
- 同じような時期に取ったデータは同様の検出器応答を持つ、という前提で、同じビーム条件・運動量・検出器設定のPhysics runをまとめます。目安の約2時間は**各runの測定時間の合計**です。厳密な上限ではありません。
- **前の対象runの終了から次の対象runの開始まで3時間以上空く場合は、必ず別グループにします。** 3〜4時間以上の空きをまたいで、統計を足すためだけに結合しません。junk・slip等を一覧から除いた後も、実際の終了・開始時刻で空きを判定します。開始・終了時刻を確認できない場合は、空きを推測して結合せず確認します。
- 端数のために極端に短いグループを作らず、同じ連続した測定時期の中で配分を調整します。3時間以上の空きやビーム・設定変更の境界は、この端数調整より優先します。グループ境界を理由にUserParamやHodo設定を変えません。
- この時間間隔ルールは2026-12-10以降に新しく作るグループへ適用します。準備中の2321〜2349の2グループは組み直しません。
- Hodoでは短時間physics runも統計を増やすためグループに含められます。結合ROOTと代表runを記録し、Hodoの結果・承認はグループ共有として表示します。

## Beam trigger・Kbeam triggerをPhysicsと区別する

- グループ化や5分未満の参照判定より先に、元台帳のタイトル・主用途・triggerを各runで確認します。短時間、同じ運動量、近接runという理由だけでPhysicsと見なしません。
- 較正専用のBeam trigger・Kbeam triggerはPhysicsのHodoグループへ自動合算せず、別の較正対象として準備します。Beamで較正してKbeamへ適用する指示がある場合は、そのBeam runの承認済み値を適用し、参照元を明記します。
- 用途不明、junk/slipの疑い、設定の差がある場合は、合算や除外を決める前にユーザーへ知らせます。既に承認されたグループの構成は、用途の訂正だけで無断変更しません。
- 2293はBeam x80（4分36秒）、2294はKBeam x10（3分53秒）です。以前のPhysics短時間run扱いは誤りで、用途表示は両方「較正」に修正しました。2026-12-11のユーザー判断により今回は再較正せず、承認済みHodoグループと既存DC/D5参照（2293→2292、2294→2295）を維持します。今後の新規準備では用途を分け、Beamで較正してKbeamへ適用する指示がある場合はその構成にします。
- 用途色は元台帳を変更せず、同期先の「用途」で制御します。「Beam x80」など整数のprescaleも、連続したPhysics直前の単純Beam/KBeam triggerとして認識します。Physics Runのタイトルに含まれるBeam語は、引き続きPhysicsのtrigger説明として扱います。

## TDC windowの確認

- TDC windowは各Hodoグループの代表runから、人間がヒストグラムを確認して保存します。複数グループなら、それぞれの代表runで確認します。
- 保存した窓は同じグループ内のrunへ共有し、他のUserParam項目は保持します。別グループの窓を未確認のまま自動採用しません。
- 窓確認用ROOTの準備は先に進めてよいですが、代表runでの窓の確認・保存とグループ内の整合確認が済むまで本較正を開始しません。テンプレート窓は準備用です。

## BcIn・BcOut・D5の短時間run

- この短時間ルールは、元台帳の主用途がphysics runと確認でき、測定時間が5分未満（300秒未満）の場合に適用します。BcIn・BcOut・D5は、原則として近接runの承認済み値を参照します。5分ちょうど以上には、短時間という理由だけでこのルールを適用しません。
- beam calibration、beam-through、Kbeam-triggerなど較正用の短いrunは、短時間であることだけを理由に参照へ切り替えません。元runのタイトル、用途、trigger区分を確認し、単にタイトルに「Beam」が含まれるかでは分類しません。
- 参照元は同じ連続した測定時期の近接runから選び、ビーム粒子・運動量・設定が一致し、BcIn・BcOut・D5の現在の人間承認subjectとパラメータが全て照合できることを確認します。参照元が較正中なら参照計画のみ保存し、承認・値の照合まではコピーや完了扱いをしません。参照元の承認や値が古い、曖昧、または範囲違いなら進めません。
- 参照はtarget自身の再較正・独立承認ではありません。表示・Slack・台帳では「参照値使用」と参照元runを明記し、target自身がfit・承認済みであるように扱いません。
- 参照移行時は既存stateと設定を履歴へ保全します。UserParam、Hodo設定、QA、実行lockを無断で消さず、共有元のparameter symlink先を書き換えません。既存D5 matrixがsourceと一致すれば維持し、未作成なら通常手順で作り、異なる既存matrixは上書きしません。

## 完了承認済みD5のDCGEO照合範囲

D5の位置確認はBLC1a/BLC1bとBLC2を使うため、完了承認済みのD5ではDCGEO全体のraw hashではなく、この2範囲の数値fingerprintを照合します。TPC較正でHypTPC部分だけが後日更新されることがあるため、HypTPCだけの変更で過去の完了承認や参照設定を未完了へ戻しません。

この扱いは、保存済みの人手承認QAが示すROOT tokenとDCGEO pinを再確認し、そのROOT内のDCGEOが保存QAのraw hash（16桁または64桁）に一致し、現行DCGEOのBcIn/BcOut scopeがROOT内の値と一致する場合に限ります。scope proof付きsubjectが人に再承認された後も、後続proofのROOT token・埋込DCGEO full hash・BcIn/BcOut fingerprintが署名済みproofと一致する場合は照合を維持します。現行DCGEOが承認QAのraw値へ戻った場合は、同じROOT tokenとraw hashの完全一致を確認して照合します。D5の入力ROOT token、sealed QA、承認journalはそのまま照合します。BLC範囲の値、入力token、QA出力、または承認世代が変わった場合は従来どおり要確認です。新しいROOTやパラメータを過去に承認済みと見なすことはありません。

短時間runのprepared参照では、source pinを保存済みD5承認identityまたは検証済みBcIn初期承認→D5最終承認のchainに結びます。DCGEO artifactにはBcIn/BcOut両scopeを保存し、raw hashが変わっても両scopeが一致し、source承認とchain証跡が再検証できた場合だけ参照状態を維持します。完了承認済み親summaryに旧BcIn QA差分が1件だけ残る場合も、同じD5証拠と現行DCGEOのpath・raw hash・両scopeを確認したときだけ親の重複警告を整理します。別の親missingや未確認項目は残します。参照先conf、UserParam、D5 matrix、他のparameterは従来どおり個別hashで照合します。再生成した参照記録は旧artifactとsource pinをreconciliation historyへ残します。

## junk・event slipのPhysics run

- junk・event slipと確認されたPhysics runは、較正対象およびHodo合算から外します。短時間でも、この除外を優先し、近接runのDC/D5値を付けて較正完了とする扱いにはしません。
- 除外runと根拠をcaliblist・バッチ計画に記録します。スプレッドシートは既存のメモ・タグを保持し、タグに独立項目「使用不可」を追加します。event slipはその理由も残します。run_key・run番号・タイトルは通常の使用不可を灰色（RGB 217,217,217）、event slipを調査用の淡いピンク（RGB 244,212,220）で示します。event slipは使用不可・junkの記載があってもピンクを優先し、較正からの除外と調査上の価値を区別します。データなしは灰色を維持します。
- シートの色は表示です。実際の較正・Hodo合算からの除外はcaliblistでも確認します。
- 特徴を調べるdecodeは、較正とは別の作業ディレクトリ・出力・runlistで行えます。その出力を通常較正・Hodo合算に混ぜません。メモにslipの記載がなくても正常と断定せず、疑いがあれば調査します。検証前の特徴量だけで新たな自動除外条件を導入しません。
- 今回の確認例：2343（BHT Event slip）・2346（junk(event slip)）は除外。2327（3分21秒）は正常な短時間Physics runとしてHodo合算に残し、BcIn・BcOut・D5は2324参照の計画です。

## 2026-12-05に確認した4run

元台帳のタイトルはいずれも「0.735 GeV/c Physics Run」または同等の「0.735GeV/c Physics Run」で、用途はphysicsです。タイトル中のBeam/KVC語はtrigger説明の一部であり、ビーム較正用runという意味ではありません。

| 短時間run | 時間 | 参照元 | 照合 |
|---:|---:|---:|---|
| 2178 | 2:35 | 2179 | BcIn/BcOut/D5の承認subject通過。既存D5 matrixはsourceと同一のため維持 |
| 2209 | 1:45 | 2208 | 参照設定済み。再変更なし |
| 2266 | 1:22 | 2267 | BcIn/BcOut/D5の承認subject通過 |
| 2269 | 3:24 | 2268 | BcIn/BcOut/D5の承認subject通過。元行の「scaler stop」は記録に保持 |

4runともKaon、0.735 GeV/cであり、元台帳の用途記載とtrigger説明を合わせてphysics runと確認しました。参照移行後もHodoグループの構成・QA・承認には触れません。

## 参照較正の設定確認（2026-12-12）

参照元のDC/D5値を使うrunでも、TDC窓などrun固有の設定を保つため、生成するBcIn・BcOut・D5のconfは対象run自身の`UserParam_runNNNNN`を指定します。参照元のUserParamを使った旧confは準備済みとして扱わず、native helperで検証し直します。

既存のprepared参照で参照元QAが現在の状態でない場合や、保存済みconf・parameterの版が記録と一致しない場合は、参照の適用状態を「要確認」として扱います。承認記録を自動更新したり、照合条件を緩めたり、参照元を自動で再較正したりしません。再較正しないと決めたrunの判断も維持します。

## 関連する手順

- [Hodoscope-Calibration](Hodoscope-Calibration)
- [Calibration-Automation](Calibration-Automation)

## データを読めないrunの表示

- rawデータが空で解析できないrunは、メモ欄に確認理由を記録し、そのメモセルを黄色で示します。較正状態や承認状態を変更して、失敗や承認済みのように見せません。
- タグ欄に独立項目「データなし」がある行は、`run_key`・run番号・タイトルを薄い灰色（RGB 217,217,217）で表示します。メモ欄は原因を記録する黄色表示に分け、較正状態・承認状態の色は変更しません。タグの追加時は既存タグを残し、同じ項目を重ねて付けません。通常のPhysics色や較正状態色よりこの表示を優先します。

## 新規較正投入の実行場所（2026-12-13）

bsubの混雑を受け、別のユーザー指示があるまで、これから新規投入・再投入・再開する較正は全て`--local`で実行します。既に動いている無関係な較正や解析jobは止めません。LSFのPEND jobをlocalへ移す場合は、対象executionだけnative stop/fenceし、そのexecutionのjob終了を確認してから再開します。Slackによる手動承認、保存済み窓・journal・完了済みlaneの維持は従来どおりです。

