# Run Ledger の同期

較正laneからGoogle Sheetsへ状態を同期するときは、同じrunの開始通知をlaneごとに別々に送らず、短い時間幅でまとめて送るようにしています。較正処理はそのまま並行して動き、状態同期だけを共有cache内のキューとプロセス間ロックで順番に処理します。常駐daemonは使いません。

## 同期の流れ

`sync_run_ledger.py --write --runs ...`は、run番号を共有cache内のpending queueへ原子的に追加します。同期の担当プロセスは約1.5秒の合流時間を置いて、同じrun/tabへの要求をまとめて1回の同期にします。別の要求が送信中に到着した場合は世代番号を別に残し、先の送信が成功しても新しい要求を消さず、待機中の同期プロセスが次に処理します。これにより、開始状態を送っている最中に完了状態が来ても完了更新がpendingに残ります。

送信失敗時はpendingを削除しません。直近の失敗をすぐに複数laneが再試行しないよう、次の処理までの待ち時間を記録します。workerが同期前に待つ時間の上限は8秒で、上限を超える場合は警告を返してpendingを保持します。後続の新しい状態同期が残ったrunを再試行します。通常の較正完了同期も同じ入口を通るため、完了時の最新状態が再送対象になります。失敗が続いた場合は警告とpendingが残ります。常駐処理を置かない設計なので、以後の同期が一度も起きない状況では、担当者が通常の台帳同期を再実行し、Google Sheetsのreadbackを確認してください。

## 429への再試行

HTTP 429は最大4回の要求で再試行します。待ち時間は1、2、4秒を基準に0〜1秒の乱数を加え、1つの`SheetsClient`が使う再試行待ち時間は合計12秒までです。読み取りでは既存どおり一時的な5xxも同じ上限で再試行します。書き込みの5xxは処理済みか判別しにくいため、自動で再実行しません。

GoogleはSheets APIに対し、1ユーザー・1プロジェクトあたりread/write各60要求/分の上限を示し、429にはjitter付き指数backoffを推奨しています。サービスアカウントの要求も単一ユーザーとして数えられます。[Google Sheets API: Usage limits](https://developers.google.com/workspace/sheets/api/limits)

## 対象範囲と確認

このキューは書き込み対象runを明示する`--write --runs`に適用します。dry-run、`--local-only`、列レイアウト変更は対象外です。pendingにはrun番号、世代、宛先のハッシュ、tab名だけを保存し、認証情報やspreadsheet IDは保存しません。

2026-11-27の2177–2180開始ログでは、4runのBcIn/BcOutとHodo groupで9回の同期コマンドが立ち上がり、6回成功、3回がHTTP 429でした。回帰テストでは複数lane要求の合流、送信中に到着した完了状態の追送、失敗後もpendingを保持して次の同期で回復すること、429再試行の回数と待ち時間をfake clientで確認します。実際の較正状態やシートを使う負荷試験は行いません。

## 出力先切断と成功記録

Sheetsへの書き込みとreadbackが成功した後のコンソール表示が`BrokenPipeError`になると、同期全体が失敗したように扱われ、pendingが残る場合があります。コンソール出力はその場でflushし、切断を検出した標準出力・標準エラーを安全なsinkへ向けて終了時の再flushも防ぎます。readback成功時の`last_publish.json`と`last_publish_success.json`は成功のまま保ちます。Sheets自体の書き込み・readbackが失敗した場合は従来どおりpendingを残し、後続の通常同期で再試行します。

キューの状態を確認するときは、`last_publish.json`だけでなく`last_publish_success.json`、pending queue、実際のSheets readbackを合わせて見ます。成功receiptがある一方で最新attempt記録が失敗を示す場合、出力経路などSheets以外の失敗を確認し、較正状態や承認状態を推測で変更しません。 回帰テストではfake Sheets clientを使い、バッファ付き子プロセスのstdout pipeをreadback後に閉じて、終了コード0・成功receipt・pending消去を確認します。

### 使用不可のrunを区別する

人用の「タグ」に「使用不可」を独立したタグとして付けると、run_key・run番号・タイトルが「データなし」と同じ濃い灰色になります（複数タグは ; 区切り）。データが存在してもevent slip等で使わないrunを、データなしと混同せず表示できます。タグの色は表示用であり、較正対象からの除外はcaliblistでも行います。自動同期は人用のメモ・タグを変更しません。
