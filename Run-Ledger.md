# run台帳とGoogleスプレッドシートの手動同期

[Issue #55](https://github.com/rjsaito0519/JPARC2025E72/issues/55) の手動同期。2026-11-16にKEKCC cw05から、元CSV2つの取得、個人用シートでのメモ・タグ・独自列の保持、並べ替え後の再同期、全体一覧への書き込みと再読込を確認した。

元シートは公開済みCSV exportを読み取り専用で取得する。Google認証を元シートへ送らず、元情報の共有設定も変更しない。書き込むのは設定で指定した別ファイルだけ。元の2つのIDを同期先へ指定した場合は拒否する。

## 初回設定

1. Google CloudでSheets APIを有効化し、サービスアカウントのJSON鍵を本人だけ読めるGit管理外の場所へ保存する。
2. 個人用スプレッドシートを、そのJSONの `client_email` へ編集共有する。元シートをサービスアカウントへ追加共有する必要はない。
3. `calibration/config/run_ledger_example.yml` を `~/.config/e72/run-ledger.yml` へコピーし、同期先ID、認証ファイル、タブ名を設定する。個人設定・鍵をリポジトリへ置かない。

```yaml
destination: YOUR_PERSONAL_SPREADSHEET_ID
credential_file: ~/.config/e72/google-sheets-service-account.json
tab: E72_Test
cache_dir: ~/.cache/e72/run-ledger
sources:
  - name: SOURCE_NAME
    spreadsheet_id: YOUR_READ_ONLY_SOURCE_ID
    gid: 0
    layout: 2025-11
junk_runs: []
```

`sources` は必須。実際の元シートID・gidは個人設定にだけ記載する。対応layoutは `2025-11` と `2026-04`。元の2シートはIDのハッシュでも同期先への指定を拒否する。同期先URL/ID、元シートURL/ID、鍵、共有先メールアドレスをコード・設定例・Wikiへ載せない。個人設定は `~/.config/e72/` に置き0600、ディレクトリは0700とする。`.gitignore` は既に追跡されたファイルや履歴からの削除機能ではないため、コミット前に差分も確認する。

認証には `google-auth` を使い、シート操作は小さいRESTクライアントで行う。KEKCCではCondaの正本へ追加する。2026-11-16の検証では既存work環境へcondaで導入し、envfsも再作成した。

```bash
conda install -n work --freeze-installed --override-channels -c conda-forge google-auth
```

envfsを使う場合は、環境更新が終わってから `~/local/bin/envfs.sh repack work` を行う。使用中のプロセスがあると再マウントできないため、既存の管理手順に従って利用中サービスを再起動する。他ノードの既存マウントには、そこで安全に再マウントするまで反映されない。実環境を直接使う場合は `~/.conda/envs/work/bin/python3` でも実行できる。

## コマンド

myanalysisルートから実行する。既定はdry-runで、Googleへの書き込みはしない。元CSVの成功cache・読み取り専用の較正snapshot・更新予定はローカルへ保存する。

```bash
# Google認証を使わず、元CSVとローカルの較正記録を取得・保存
python calibration/scripts/sync_run_ledger.py --local-only

# 接続先を読み、変更予定を表示する。タブが未作成でも作成はしない
python calibration/scripts/sync_run_ledger.py

# 初回はテスト用タブへ少数runを書いて確認
python calibration/scripts/sync_run_ledger.py --write --tab E72_Test --runs 1916,2189,2500,2977,3005

# 設定した本番一覧へ同期
python calibration/scripts/sync_run_ledger.py --write
```

`--config PATH` で設定ファイルを変更できる。`--runs` はカンマ区切りのrunと `2977-2978` の範囲を扱う。この指定時は対象runだけ更新し、ほかの行を削除しない。元CSVは全体を取得・検証する。

成功はexit 0。一部の元シート取得失敗は、前回成功分を維持し、取得できた部分を反映してexit 2。認証・書き込み・整合性等の失敗はexit 1。Google側の失敗を較正失敗へ変換せず、同期だけ再実行できる。同期コマンドから較正の再実行・承認・parameter変更は行わない。

## 表示と用途分類

`--write` のたびに最新の較正記録を読み、状態の値と表示を反映する。常駐の定期同期は行わない。較正中・終了後など、更新したいときに同じコマンドを実行する。

- 状態セルだけを色付け：承認照合済みは緑、実行中/待機中は青、最終確認待ち/保留/停止/処理完走（承認は別）/検証不能は黄、失敗/状態不整合は赤、未連携は灰。処理完走を承認済みの緑にしない。
- run番号とタイトルのセルは同じ用途の色でつなげる：Physicsは薄紫、較正は淡い青緑、その他は白（色なし）、不明は灰。`用途` と `分類根拠` の列も表示する。メモ・タグへ色を延長しない。
- 明示的なPhysics Run/E72PhysicsはPhysics。pedestal/calibration/beam through/FTOFは較正。cosmic/junk/dummyはその他。
- 単純なBeam/KBeam triggerがrun番号の欠番なくPhysicsの直前に連続している場合も較正候補として分類する。複合トリガー・Beam checkだけの記載・調整/scan/study・離れたrunは推測で較正にしない。用途分類はデータ品質の保証ではない。
- 明示的なbeam tune/tuning、threshold scan、trigger timing adjustment、DAQ test/checkはその他。Physics Runや明示的なcalibration/FTOF等を優先し、Beam checkだけの記載や前後関係を確認していない単純Beam triggerは不明のまま残す。\n- 検出器OFFは一律junkにしない。本人が確認したrunのみ個人設定の `junk_runs` に追加する。未確認のOFF記載は不明とする。
- 旧表には不足する用途列を末尾へ追加する。独自列・メモ・タグは移動も上書きもしない。
- タイトルは幅560pxで折り返し、上揃え。状態列も折り返す。表示設定の初回反映時は行の高さを内容に合わせる。
- 条件付き書式の独自マーカーを持つルールだけ更新する。本人が作った他のルールは削除しない。同期中の構造編集は後述の制約に従う。

## 一覧の所有範囲

1runにつき1行。初期配置はrunキー・run番号・タイトル・**メモ・タグ**・較正状態・各工程の状態を先に並べ、元情報や確認情報を続ける。

- `run_key` が識別子。`run02977` のような形式で、行番号を識別子にしない。手で書き換えない。
- **メモ・タグは一覧上で直接編集する正本**。同期はこれらへ書かない。メモ専用タブや履歴タブは作らない。
- 元情報・較正状態等は機械管理。手で変えても次回同期で元情報・ローカル記録へ戻る。
- 名前を付けた独自列を追加しても、その値は更新しない。必要な既存ヘッダーは削除・改名しない。
- 行の並べ替え後も、次回同期でキーを再解決する。新しいrunは末尾に追加し、既存行を自動で並べ替えない。
- runキーの重複や未知のヘッダー構成は、書き込む前に停止する。キーなしのメモ行があっても、その行を新run用に再利用しない。

元シートの `memo` は個人メモと区別し、`元シートメモ` に表示する。

## 状態の意味

`Hodo / BcIn / BcOut / D5` はlaneごとの最新記録を優先する。coordinatorだけに記録がありlaneのJSONがない場合は未確認。失敗・実行中・保留のlaneを、古い親の承認表示で隠さない。

- 処理完走と最終確認待ち・承認済みを区別する。
- `対象範囲の承認済み` は記録されたplanだけの承認であり、全工程の較正済みを意味しない。対象工程・較正粒子・版を一緒に表示する。
- 保存された承認のsubject SHAと現在のparameter/decode/QA等を、既存の `calib_approval.build_subject` で照合する。不一致・検証不能・未確認項目は明示する。
- この照合で元の承認や状態を無効化しない。副作用のある `ops.py status` / `reconcile_stale_approval` は呼ばない。
- JSON一覧のtokenとsubjectを再確認し、同時更新で一貫したsnapshotが取れなければ未確認とする。前回snapshotと成功情報はcacheに保持する。
- snapshot全体または一部工程の読取・対象版照合に失敗した場合、前回取得した状態・版・照合情報を残して「今回未確認」と表示する。古い承認済み表示を緑の現在承認として扱わない。分かっている新しい処理失敗は隠さない。
- `ローカル最終確認` は全体を成功確認した時刻、`ローカル最終試行` は最後の試行時刻。`工程別最終確認` は各工程の成功確認時刻。読めなかった部分の確認時刻は進めない。初回から読めない場合は「未確認」。記録がないことを正常に確認できた場合の「未連携」と区別する。
- 較正粒子は工程ごとの情報。元シートの `粒子` と同じとは限らない。
- `解析状態` は初期版では **未連携**。記録がないことを未解析・未較正と断定しない。
- `前回成功` は同期で観測した検証可能な処理完走等と、既存の承認journalによる過去の記録。現在の失敗でも消さない。導入以前のすべての成功を復元する機能ではない。

## 元情報と取得失敗

2つのCSVは別々の既知layoutで検証する。Titleは2025-11がF列、2026-04がG列。ラベルのない列も隣接ヘッダーを検査し、列のずれを黙って受け入れない。既存のbeam分類スクリプトの除外・手動補正は適用せず、元値を保存する。

- 複数出典の値が食い違えば両方を保持し、要確認にする。一方を後勝ちで採用しない。
- 範囲行はrunごとに展開する。元の範囲・行・出典・範囲全体の時刻はcacheに保持し、個別runの時刻・所要時間は不明として空欄にする。
- 元シートから消えたrunも、過去の元情報・較正記録・個人メモとともに残し、不在を表示する。
- HTTP/認証HTML・空CSV・ヘッダー変更・壊れたrun範囲は失敗扱い。前回成功分と最終成功時刻を維持し、取得失敗を削除と扱わない。
- 成功したraw CSVはSHA別に保存し、検証後にJSON cacheをatomic更新する。cacheのsource ID/gid/layoutが変わった場合は、別のsource名/cacheを使う。

## 同時編集・通信切断

同じcacheと同じ同期先への実行は、共有ホーム上のファイルロックで直列化する。既存runの値はGoogle Sheetsの行に付けた `e72_run_key_v1` metadata IDで更新する。metadataがrunキーと一致することを検証してから使い、更新時の固定A1行番号には依存しない。行全体の並べ替え・途中の行挿入が事前確認後に発生しても、metadataが追う同じrunへ更新する。

行IDの初期登録中に対応が変わった場合は、そのIDだけ削除して値を書かず停止する。もう一度同期すれば現在のrunキーへ関連付け直す。metadataの応答消失時は検索し直し、盲目的に二重登録しない。runキーの重複は引き続き停止する。

新しいrunは `appendCells` でシートの最終データ行の後へ追加する。既存のメモだけの行へ固定行番号で書かない。メモ・タグ・独自列はnullでスキップし、値はRAWで送る。入力文字列を式として実行しない。

**同期中の列の挿入・削除・並べ替え・ヘッダー変更・runキーの手動書き換えは避ける。** 行を並べ替えるときはrunキー・メモ等を含む行全体を対象にする。一部列だけのソートで人が崩した対応を自動復元する機能ではない。行を削除した場合は対象がなくなったことを検出して停止し、別runへ書き込まない。

書き込み後はrunキーで値を再読込する。応答が失われても結果を照合し、確認できなければ未反映として終了する。次回は現在のキー配置から更新を作り直す。途中失敗時の再同期も同じ方式で行い、較正を再実行せず対象runを照合する。

REST要求は1回の手動実行あたり30回の予算、データ更新は約700 KBずつに分割。GETと読み取り専用metadata検索の429/5xxは上限付きbackoffを行い、値の書き込みは盲目的に再送しない。実シートの専用テストタブでも、確認直後の並べ替え・行挿入・更新応答消失を発生させ、一部runだけの更新で対象外runとメモ・タグが変わらないことを確認した。API側の仕様は [Google Sheets API limits](https://developers.google.com/workspace/sheets/api/limits)、[metadata guide](https://developers.google.com/workspace/sheets/api/guides/metadata) を参照。常駐・定期同期は行わない。

## 保存場所と検証

既定cacheは `~/.cache/e72/run-ledger/`。

- `sources/*.json`, `raw/*.csv`: source別の成功分と取得時刻。
- `ledger.json`: 最新snapshot、出典、前回成功。Googleへ保存できなくても保持する。
- `export.json`, `plan.json`: 更新用の値と予定。個人メモ・タグの値はコピーしない。
- `last_publish.json`: 最後の書き込み試行結果。
- `last_publish_success.json`: 最後に再読込確認まで成功した結果。

回帰テストは `tests/test_run_ledger.py`。source競合・範囲・削除/取得失敗・raw cacheの修復・読み取り専用承認照合・古い親と現在laneの食い違い・メモ/独自列・行並べ替え・途中batch失敗・応答消失等を確認する。実シートでは5runのテスト用タブでメモ・タグ・独自列を追加して並べ替え、2回の再同期と較正状態ファイルの不変を確認した。
