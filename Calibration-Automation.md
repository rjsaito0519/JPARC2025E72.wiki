# 較正の自動化（iterate / dispatch）

日常の**起動**はトップの `./calib.py <run>`（symlink → `calibration/scripts/calib.py`）。**状態操作**は `./ops.py`（別ターミナル / 別 cw から可）または Slack `/calib …`。`iterate_*` / 旧 `calib_session`・`calib_dispatch` / `adopt_*` / `extra_*` / `post_*` はトップに出さず `calibration/scripts/…` を直接使う。

**`./calib.py` = `create_runlist` から始まる正規連鎖**（人が先に runlist/conf を手で揃えてから起動、ではない）。各 step の iterate が段ごとに `create_runlist` → `myrun` decode → fit を回す。実 decode は analyzer の `runmanager/myrun.py`。**既定は bsub**。`--local`（`./calib.py --local` または iterate）で work サーバ。成功判定は **プロセスの exit だけに頼らず**、`common.lib.decode_run` が stat の DONE と出力 ROOT の鮮度を見る（[[Decode-and-Runlist#decode-の成功判定]]）。

## 起動（推奨）

```bash
./calib.py 2977 --init               # Hodo.root 準備のみ（無ければ hodo 0 decode）
./calib.py 2977                      # pion + both（hodo→BcOut→BcIn→D5）
./calib.py 2977 --kaon
./calib.py 2977 --hodo               # hodo のみ（副段階ごと Slack 確認）
./calib.py 2977 --auto --hodo        # 確認なしで一気に完走（粗い step のまま）
./calib.py 2977 --bcout --bcin --d5
./calib.py 2977 --local              # myrun --local（無しなら bsub）
./calib.py 2977 --dry
./calib.py 2977 --force              # session YAML 作り直し（running 中は不可）
```

- **初めての run:** 先に `./calib.py <run> --init`。`DATA_DIR/runXXXXX_Hodo.root` が無ければ `create_runlist --hodo RUN 0` → decode。あれば「ある」と表示して終了（session は作らない）。その場で窓を書いてから通常の `./calib.py <run>`。
- 起動時に「UserParam 起点・create_runlist 込み」と短い announce が出る。
- session が無ければ flags から作成し、そのまま start。
- **履歴があるとき**（`results/calib/runXXXXX/calib_dispatch_state.json`）:
  - **TTY**: 要約（status / step / `progress.jsonl` 末尾）を出して **続きから / 初めから** を聞く
  - **非対話**: **続きから**（`stopped` は resume、`held` は decide continue → resume）
  - **`--force`**: **初めから**（state クリア + `progress.jsonl` リセット + start。running 中は不可）
  - 完了済み（`awaiting_final_approval` / `approved`）は勝手に続けず、`--force` で初めから、または approve/revoke
- 進捗ログ: `results/calib/runXXXXX/progress.jsonl`（dispatch step 単位の追記）
- **Hodo の TDC window が未設定**（UserParam がテンプレのまま／欠）なら連鎖が `EXIT_CHECK` で止まり `held`。ROOT が無いときは案内で `--init` を促す。書いたあと `./ops.py decide <run> refit` → `./ops.py resume <run>`（または `./calib.py <run>`）。詳細は [[TDC-Window]] / [[Hodoscope-Calibration]]。
- 表に運動量がないときは TTY なら対話で聞く（非対話は `--momentum`）。D5 の `create_runlist --d5` も同じ運動量を使う。
- 判断（hold / decide / approve / resume の主経路）は **Slack**。kekcc で立ち上げたらあとは Slack で完結する想定。

## 状態（`./ops.py`・別ターミナル可）

状態は共有 FS の `OUTPUT_DIR/calib/runXXXXX/calib_dispatch_state.json`（同じ `paths.py` を見る）。`./calib.py` を回しているシェルとは別のログイン（別 tmux・別 cw）から操作してよい。

```bash
./ops.py status 2977
./ops.py stop 2977                   # 次の step 境界で停止（即 kill ではない）
./ops.py resume 2977 [--local]
./ops.py hold 2977 [reason…]
./ops.py decide 2977 refit|continue
./ops.py approve|revoke 2977
```

`stop` / `hold` は協調的: 実行中プロセスを kill せず、**次の step 境界**で `stop_requested` / `hold_requested` を見て止まる。長時間 myrun の最中はすぐには止まらない。

## 1 run 用 iterator（scripts 直）

| コマンド | 内容 |
|---|---|
| `calibration/scripts/iterate_dc_chamber.py <run> [--bcout\|--bcin] …` | 段ごと `create_runlist`（`{Pi\|K}_tdc/_drift/_resi`）→ decode → `t0` / `drift` / resi 反復 / reso 反復 |
| `calibration/scripts/iterate_dc_resi.py <run> [--bcout\|--bcin] [--kaon] [--max-iter N]` | 初回前に ROOT 欠落/stale なら decode → `run_dcprm resi` →（exit 2）decode → 繰り返し（runlist は既存 or 呼び出し側で用意） |
| `calibration/scripts/iterate_dc_reso.py <run> [--bcout\|--bcin] [--separate] …` | 同上で `reso`（`--separate` 可） |
| `calibration/scripts/iterate_d5_align.py <run> [--kaon] [--max-iter N] [--mom P]` | 先に `create_runlist --d5` と `--bcin …_resi` → `ref` → D5×2 decode → `pos` →（exit 2）BcIn decode → `resi --bcin` → … |
| `calibration/scripts/iterate_hodo_chain.py <run> [--kaon] [--ftof] [--skip-t0] [--skip-hdphc] [--hdphc-iter N] [--adopt auto\|K] [--only …]` | window ゲート → 段ごと `create_runlist`（`{Pi\|K}_hdprm/_t0/_hdphc`）→ decode → fit。hdphc は既定 **上限10回・最良幅の更新なしが3回で終了** → 最良 round を採用。`--only hdprm\|t0\|hdphc\|hdphc-adopt`（hdphc は `--hdphc-round I`）で単発 |

いずれも `--local` で myrun local。`iterate_hodo_chain` は `run_hodo` が **exit 0 のときだけ** 次へ進む。window 未設定時は `--assume-window` でゲートを飛ばせる（本番では使わない）。`iterate_dc_chamber` は `--only t0\|drift\|resi\|reso`、`iterate_d5_align` は `--only-pass I` で副段階単発（dispatch の細かい step から呼ばれる）。

**hdphc 反復:** 幅が悪化した回も更新した HDPHC を次の回の入力に使い、途中で最良値へ戻さない。最良幅の更新が3回続けて止まるまで反復し、上限は10回（`--hdphc-iter N` は上限、iterator の `--hdphc-patience P` は改善なし回数）。最後にだけ全履歴の最良値を復元する。各回は `run_hodo hdphc --skip-qa` → decode → CBTOF robust 幅と fit QA PDF を `hdphc_rounds/round_XX/` に記録。終了後 `auto` なら幅が最小の round の HDPHC を復元 → 最終 decode → `run_hodo hdphc --qa-only --adopted-round K`。後から変えるときは `calibration/scripts/adopt_hdphc_round.py`。連鎖後にもう 1 回だけ足すときは `calibration/scripts/extra_hdphc_iter.py`。詳細は [[Hodoscope-Calibration#hdphc-反復]]。

Hodo / DC / D5 の QA PDF 投稿・異常検知・channel flag・最終承認の意味は従来どおり（下の dispatch 節・Slack / Web）。

## 互換 CLI（scripts 内）

```bash
# 旧 session（日常は ./calib.py）
python3 calibration/scripts/calib_session.py init 3774 \
  --calib-particle pion --target both
python3 calibration/scripts/calib_session.py show 3774

# 旧 dispatch（日常の状態は ./ops.py / Slack）
python3 calibration/scripts/calib_dispatch.py start  results/calib/run03774/calib_session.yml --dry-run
python3 calibration/scripts/calib_dispatch.py status results/calib/run03774/calib_session.yml
```

- `calib_particle` は較正の粒子窓（π/K）。`beam_particle` はビーム種。混同しない。
- 運動量は `calibration/config/beam_run_condition.yml` と UserParam から。無いとき TTY 対話または `--momentum`（近隣推測はしない）。
- `--write-table` は **myanalysis の表だけ**単 run 追記。

## 共通 YAML（`calib_dispatch`）

**session YAML の読み書き:** `calib_session.yml` と各 lane の `session.yml` は同じディレクトリ内の一時ファイルへ書き、完成後に rename して公開する。読み込み側は空または不完全な YAML を短く再試行し、なお不正なら開始を止めてエラーにする。これにより、同時起動中に書きかけの設定を読む競合を避ける。

**既定（確認あり）:** `./calib.py` は粗い `hodo` / `dc_chamber` / `d5_align` を副段階 step に展開する。

| 旧（粗い） | 展開後（各成功後に Slack Proceed / Refit / Stop） |
|---|---|
| `hodo` | `hodo_hdprm` → `hodo_t0` → `hodo_hdphc`×N（round ごと）→ `hodo_hdphc_adopt` |
| `dc_chamber` | `dc_t0` → `dc_drift` → `dc_ch_resi` → `dc_reso`（`bcin` は opts で引き継ぎ） |
| `d5_align` | `d5_pass`×`max_iter`（収束後は `EXIT_SKIP` + `allow_skip`） |
| `dc_resi` | そのまま（resi のみ） |

**`--auto`:** session に `auto: true`。steps は粗いまま、**step_gate も副段階ゲートもスキップ**して一気に完走。

calibration/caliblist/beam_2177_2180_hodo_group.yml は auto: false・local: true。Hodoは4 run共有、BcIn/BcOut/D5はrun別に実行し、各段階のQAを本人がSlackで確認する。既存autoセッションはYAMLだけを書き換えても切り替わらないため、稼働中の処理を正規に停止・終了確認してから、旧履歴を保存して承認ありのセッションを新しく作る。

手書き YAML でも `hodo` / `dc_chamber` / `dc_resi` / `d5_align` と細かい名前の両方を受け付ける。状態は `OUTPUT_DIR/calib/runXXXXX/calib_dispatch_state.json`。`status` は step 開始で `running`、連鎖停止または `stop` で `stopped`、`EXIT_CHECK` または手動 `hold` で **`held`**、全完走で **`awaiting_final_approval`**、人間が `approve` すると **`approved`**。

`dc_chamber`（粗い）は 1 chamber の全段階（t0→drift→resi→reso）。`local: true` を session に書くと各 iterate に `--local` が付く。

**stop / resume:** `stop` は kill せず `stop_requested`。step 境界で `stopped`。`resume` は `status=stopped` のときだけ（**`held` では不可** → 先に decide）。

**hold / decide:** step 境界の保留。子が `EXIT_CHECK` (3) なら自動 `held` し、**step_gate と同様にプロセス内で Slack/CLI を待つ**（`gate_waiter`；`sys.exit` しない）。汎用 EXIT_CHECK は Proceed / Refit / Stop ボタン。PHC レンジ提案があるときは専用 Custom / Go を優先（汎用ボタンは重ねない）。手動 hold は `./ops.py hold` または Slack。`decide refit|continue` は waiter ありなら同一プロセスが続き、無ければ従来どおり resume。FAIL 等のハード停止は従来どおり `stopped` + exit。

**awaiting final QA:** 完走（または continue で最終 index を超えたとき）の Slack／ログは `plan=[…] last=<step> rc=… stage=<副段階>` を付ける。副段階は `progress.jsonl` の `substage`（hodo: `hdprm`/`t0`/`hdphc[i]`、dc_chamber: `t0`/`drift`/`resi[pass=i]`/`reso[pass=i]`、dc_resi: 同、d5_align: `ref[pass=i]`/`pos[pass=i]`/`bcin_resi[pass=i]`）。`last_check_reason` があれば短く添える。

**step 成功ゲート（既定）:** 各 dispatch step（副段階含む）が **EXIT_OK** で終わり、まだ次の step があるとき、自動で `held`（`hold.source=step_gate`）になり、Slack スレッドに **次へ進む / 手直ししてやり直し / 止める** ボタンが出る（各 mode の QA PDF は従来どおりその step 内で投稿済み）。プロセス内で Slack/CLI の decide を待つ（`gate_waiter`）。`auto: true` のときはこのゲートを出さない。  
- **次へ進む** → `decide continue`（waiter ありなら同一プロセスが次へ；無ければ背景 `resume`）  
- **手直ししてやり直し** → `decide refit`（同上）  
- **止める** → `decision=stop`（held のまま）  
適応反復の終了後に残る PHC 枠や収束済み D5 の `allow_skip` は実行せず、スキップ枠ごとの承認ボタンは出さない。最終 step 成功後はゲートせず、既存の **awaiting_final_approval**（Approve / Revoke）へ。cooperative `stop` / `hold` が先にあればそちらを優先。resi/reso の内部 pass ごとには聞かず、段階完了後にゲートする（hdphc だけ round ごと）。 DC の途中経過 PDF には「反復途中・この PDF に承認ボタンなし」と表示する（exit 2 は decode → 同じ resi/reso を継続）。exit 0 は段階の計算完了、exit 3 は要確認と区別して投稿する。

**PHC レンジ確認（セッション初回）:** 自動 unused 比が高いとき、または手レンジはあるが未確認のとき、まず hdphc QA PDF（**先頭 CBtof0**: 全イベント・粒子切り分けなし 1 枚）を Slack に送り、対象 det（beam: BHT/BH2、ftof: BHT/BH2/CVC；T1 除外）の範囲を聞く。**Custom → Go**（`/calib phc-go`）で proposal を消し session confirmed → refit。Go 後の round1 再実行（journal clear）は **confirmed を維持**し、同 session ではレンジ再確認しない。**初めから**（restart / `clear_dispatch_state`）だけ confirmed を消し、次の初回 hdphc で再確認。同じ連鎖のあとの hdphc round は **通常の Proceed/Refit/Stop**。中間 `--skip-qa` でも BTOF0 だけ毎回投稿。詳細は [[Hodoscope-Calibration#PHC-を使うセグメント]]。

**caliblist バッチ:** `calibration/caliblist/*.yml` に `DEFAULT` + `RUN` を書き、`./calib.py --list calibration/caliblist/<name>.yml` で **run 並列**実行（`local: true` は同時最大 5、bsub は上限なし。各 run は通常どおり Slack gate / PHC モーダル待ち）。段階は `hodo` / `bcout` / `bcin` / `d5` フラグ（複数可；`d5: true` は `bcin`+`bcout` を強制）。`calib_particle` は `pion|pi` / `kaon|k`。例: `calibration/caliblist/example.yml`。単一 run の session は従来どおり `results/calib/runXXXXX/calib_session.yml`。

`beam_table_2489_2535.yml` は16runを含む。2516 / 2518 / 2520 / 2522 / 2524 / 2527 / 2535の条件は、解析本体の `src/BeamRunCondition.cc` と照合して校正側の条件表へ補完した（2026-11-14）。この7runの電荷は本体と同じ **+1**。既存UserParam・校正定数は書き換えず、条件表から新しいセッションを作れるようにする。HodoのTDC window確認や通常のSlack承認は別途必要。

autoのPHCは `phc_conf.py` の既存レンジを優先し、無ければ有効fitのセグメント範囲を自動選択する。レンジのCustom/Goや承認待ちは作らず、選択を `results/calib/runXXXXX/auto_decisions.jsonl` に記録する。有効fitが無い場合や非有限値は採用しない。HDPRMの使えないチャンネルは既存値を維持し、更新できた有効fitとスキップの警告を残す。明示的なauto再開始では古い自動レビュー判定を再評価対象として退役させ、人のフラグとcalib lockは維持する。



### Hodoの複数run共有

同じHodoパラメータを使うrun群は、caliblist YAMLのトップレベルに `HODO_GROUP` を置く。代表runのHodoレーンだけが動き、グループ内の各runを代表runのパラメータでdecodeしてからHodo ROOTを結合し、fit結果は代表runのパラメータへ書く。各runに指定したBcIn・BcOut・D5は従来どおり個別のrunとして処理する。Hodoの較正粒子・対象run・代表runを省略せず記録する。

```yaml
HODO_GROUP:
  runs: [2601, 2602, 2603, 2604, 2606, 2607]
  representative_run: 2601
  calib_particle: pion
  hdphc_iter: 3

DEFAULT:
  hodo: true
  local: true
  auto: true
  force: false

RUN:
  2601: {bcout: true, bcin: true, d5: true}
  2602: {bcout: true, bcin: true, d5: true}
  2603: {bcout: true, bcin: true, d5: true}
  2604: {bcout: true, bcin: true, d5: true}
  2606: {bcout: true, bcin: true, d5: true}
  2607: {bcout: true, bcin: true, d5: true}
```

この例は設定形式を示す。実際に実行するときは対象runの状態と較正条件を確認してから `./calib.py --list <caliblist.yml> --local` を使う。`--dry` ではdecode・fitを行わない。

2026-11-23に、隔離コピーの2601代表・6run Hodo結合ROOTで入力引き渡しを試した。`HDPRM`・`T0`・`HDPHC`のfitとQAは動き、`--debug` の終了コード4でパラメータ書込みを抑止した。既存ROOTは以前の結合済み入力なので、この確認では各runの新規decodeと実データの `hadd` は通していない。YAMLの振分け、代表run参照、全run decodeの計画、結合と入力不足時の停止はテストで確認しており、6runの新規decodeから始める一連の実行確認は未完了。試験出力は `/group/had/sks/Users/sryuta/tmp/hodo_group_trial_20261123/` に保持している。

手元で起動するlocal / auto用には `calibration/caliblist/beam_table_2489_2535_auto_local.yml` を用意してある。対象は元と同じ16run、`local: true`・`auto: true`・`force: false`・PHC上限3回。autoでは段階ゲートと最終QA承認待ちを作らず、成功は `done` / `approval_mode: auto`（Slackは「自動処理完了・承認不要」）として記録する。人が承認した記録は作らない。エラー・CHECKではそのrunのworkerを終了し、他runへ進む。入力鮮度によるCHECKはautoの粗い段階でも最大2回decodeから再試行する。autoでもYAMLのPHC回数をHodo連鎖へ渡す。

```bash
# 起動するcwノードで先にSSH鍵を登録する（必要ならパスフレーズを入力）
~/local/bin/rmssh-start
./calib.py --list calibration/caliblist/beam_table_2489_2535_auto_local.yml
```

バッチの `max_iter` / `hdphc_iter` / `momentum` / `beam_particle` / `charge` / `write_table` は各runへ引き継ぐ。`hdphc_iter` を省略すると通常起動と同じ上限10回（明記した値はそのまま使用）。`--local`・`--dry`・`--force` は全runへの上書きとして使える。

```bash
./calib.py --list calibration/caliblist/<name>.yml --local --dry
./calib.py --list calibration/caliblist/<name>.yml --local
```

`force: false`（既定）では、完了済みrunを勝手に初めから回し直さない。確認待ちはそのまま保持し、YAMLを再投入しただけで承認しない（操作はSlack/ops）。停止済みrunは通常の再開経路を使い、再開時のセッションは維持する。実行中の同一レーンは拒否する。明示した `force: true` / CLI `--force` だけが初めからの再実行を選ぶが、稼働中workerがあれば拒否する。並列の子プロセスは端末入力を共有せず、runごとの質問が競合しない。

`--dry` は計算ジョブを起動しないが、通常の `calib.py --dry` と同様にrunごとのsession YAMLは作成する。並列レーンも計画表示だけで、workerを起動せず実行状態・進捗・承認履歴を書かない。`write_table: true` でもdry-runではビーム条件表を書き換えない。既存runの設定を変えて初めからやり直すときは、再開と区別して `force` を明示する。粒子・段階・`auto`・運動量はYAMLに書き、`--list` と同時にCLIで指定するとエラーにする。`auto: false` なら既存のSlack確認待ちを維持する。

**1 run 内レーン並列:** `hodo` / `bcout` / `bcin` は並列レーン。通常モードでは `d5` は **BcOut と BcIn の両方が最終承認された後** に開始する（hodo は走行中でも可）。「処理完了・最終承認待ち」は承認ではなく、coordinator は各レーンの承認を待つ。D5 worker の直接 start / resume も実行入口で BcIn・BcOut 両方の最終承認を再確認する。全体用の重複した最終承認投稿は行わない。各レーンの QA を確認して承認し、最後の対象レーンが承認されるとrun全体を完了にする。古い全体承認ボタンは無効として扱う。明示的な `auto: true` は人の承認を省くモードなので、両DCレーンの自動完了後に開始する。`./calib.py 2977 --hodo --bcin` でも、別ターミナルで `--hodo` と `--bcin --bcout` を分けて可（**同じレーンが running 中は拒否**；**held は bc 走行中でも resume 可**；**未開始レーンだけ attach** — session に他レーンがあっても CLI で指定した free レーンのみ開始；`stopped` は continue/resume）。`--d5` だけ後から付けたときも両DCレーンの最終承認を待つ。Slack Stop で lane が `held` のまま終了した場合は完走扱いせず D5 は開始しない。単一レーン完走の最終承認は `lanes/<id>/` の state でも可。各レーン内の副段階 step_gate は従来どおり。

**並列運転時の保留・再開:** Slack の Proceed / Refit / Stop は `hold_id` で対象レーンを固定する。PHC の Go も Hodo の `exit_check` を対象にし、待機中の worker があればそのプロセスが再実行する。worker が終了済みなら、そのレーンだけを resume する。成功後のゲートで Refit を選んだ場合も、同じ step をやり直す。`hold_journal.jsonl` に hold ID・lane・Slack 操作者、`progress.jsonl` に lane を記録する。異常理由は各 `lanes/<id>/last_check_reason.txt` に保存する（直叩きは従来の run 直下）。

**入力が古くなったとき:** dispatch 配下の fit は端末の y/N を出さない。細分化 step は `stale_input` のとき同じ段階を decode から最大 2 回自動再試行する。それでも古い場合や粗い step の場合は `EXIT_CHECK` で Slack 保留へ戻る。別レーンが decode 中に共有パラメータを更新した場合も同じ。この保留は fit 未実行なので Proceed を表示せず、CLI / Slack の `continue` も拒否する。更新内容を確認して Refit すると、その段階の decode からやり直す。`--force` による既存の明示的な入力チェック省略はそのまま。


**停止済みレーンを指定段階からやり直す:** `./ops.py rewind <run> --lane <hodo|bcin|bcout|d5> --step <step>` は、停止済みの対象レーンだけを指定段階へ戻す。同名段階を繰り返す計画（D5のpassなど）は `--index <番号>` で再開位置を指定する。実行中・保留中の別レーンや実行中の coordinator があれば拒否する。停止済み状態にだけ残った古い `gate_waiter` はプロセス待機中とは扱わず、退避後に消す。操作前の状態 JSON は `results/calib/runXXXXX/lanes/<lane>/rewind_history/` に保存し、進捗記録へ退避先と前後の段階を残す。対象段階より前の完了記録だけを残し、古い最終承認を無効化する。状態 JSONを直接編集してはならない。rewind 後は `./ops.py resume <run> --lane <lane> --local` で対象レーンだけを再開する。実行中の対象レーンだけを止める場合は `./ops.py stop <run> --lane <lane>` を使う。強制終了後に状態が running のまま残った場合は、対象PIDが消えたことを確認してから `rewind --dead-pid <pid>` を指定する。

例: `./ops.py rewind 2170 --lane bcout --step dc_ch_resi` の後、`./ops.py resume 2170 --lane bcout --local`。D5の最初のpassからやり直す場合は `./ops.py rewind 2178 --lane d5 --step d5_pass --index 0` とする。この操作は指定段階以降の較正を再実行するため、パラメータが更新され、以前のQA・最終承認は新しい実行の承認として使えない。

`dc_ch_resi` より先へ進む resume は、状態 JSON の `rc=0` だけでは判断しない。対象レーンの最新 resi pass 記録に、現行の最低3回の書き込みと、BLC1・BLC2 ともに 5 µm の収束値がそろっていることを確認する。記録が不足・不整合なら resume を拒否し、表示された `ops.py rewind <run> --lane <lane> --step dc_ch_resi` を実行してから再開する。

EXIT_CHECK の Slack 通知には対象 lane と停止理由を表示する。`stale_input` は fit 前の停止なので、その回の QA PDF は未生成。Refit で decode からやり直せる。fit 未実行や QA 未送信の段階は省略できない。その他の EXIT_CHECK の「この段階を省略して次へ」は、その step を再実行せず次の step に進む操作であり、正常完了の承認とは異なる。

**QA PDF の送信失敗:** Hodo / DC / D5 は `qa_delivery_failed` の `EXIT_CHECK` で止まり、送信失敗を無視して自動続行しない。Slack 無効・未設定の明示的な skip は従来どおり。PDF だけ再送したい場合は `calibration/scripts/post_hodo_qa_slack.py` / `post_dc_qa_slack.py` / `post_d5_qa_slack.py` に対象の `--manifest` または `--pdf` を指定する（fit・パラメータ更新は行わない）。送信失敗前に較正パラメータが書かれている場合があるため、再計算と再送を区別して判断する。`continue` は今回の `qa_exec_id` に対する全 PDF の送信成功記録と sealed PDF のハッシュを確認してから許可する。保留を解除する再送には `--manifest` を使う（別の実行や `--pdf` だけの送信記録では解除しない）。manifest が無い生成失敗は Refit が必要。DC resi/reso の途中で送信が失敗したときは、その反復も止まる。

Slack の親スレッド作成・PDF/通知の記録は run ごとに排他制御し、JSON は一時ファイルから rename して公開する。BcIn/BcOut が共有する DCDRFT ROOT の更新も排他制御する。更新済みコードは新規 Python プロセスから有効になり、起動済みの dispatcher / Socket Mode bot は通常の再起動が必要。

PHC の PDF 投稿には現在の round 番号と上限（例: 第1ラウンド・最大10回）を表示する。fit 成功後も更新後 decode と幅評価が残るため、round の承認ボタンはその評価後に出る。採用後 QA は採用した round 番号を表示し、fit の要確認・未適用停止も区別する。

**hdphc QA PDF:** Slack には常に unsuffixed `CBtof0`（全イベント 1 ページ、ROOT `CBtof0_QA` → `runXXXXX_hodo_btof0.pdf`）を先頭に付けた `BHT/BH2/T1` PHC マージ PDF（`runXXXXX_hodo_hdphc_*.pdf`）を送る。中間 `--skip-qa` でも btof0 単体は送らない。

**Slack Bot（クラスタ1本）:** step_gate / EXIT_CHECK / 最終承認 / PHC モーダルの反応には Socket Mode の `calib_slack_bot` が必要。PDF 通知投稿だけなら `enabled:true` + bot token (`xoxb-…`) で可だが、**非 `--auto` の較正開始・step_gate では bot 必須**（`ensure_slack_bot(required=True)` が失敗すると開始拒否）。cw01–08 全体で **1 プロセスだけ**。共有 heartbeat は `results/calib/slack_bot/heartbeat.json`。生きていれば起動せず、stale ならそのホストで tmux `e72_calib_slack_bot`。`--auto` / dry-run では ensure しない。CLI フォールバック: `./ops.py decide <run> continue|refit`（waiter 無しなら `resume`）。

**既存アプリへ Socket Mode を足す（新しい bot は不要）:**

1. [api.slack.com/apps](https://api.slack.com/apps) で、いま PDF を投稿しているアプリを開く  
2. **Socket Mode** → Enable  
3. **Basic Information → App-Level Tokens** → Generate Token（scope: `connections:write`）→ `xapp-…` を控える  
4. **Interactivity & Shortcuts** → On（Socket Mode なら Request URL は空でよいことが多い）  
5. **OAuth & Permissions** → 既存の `chat:write` / files 系に加え、slash を使うなら `commands`  
6. 未登録なら **Slash Commands** に `/calib`（Socket Mode 時は Request URL 空で可）  
7. `calibration/config/slack_local.yml`（gitignored）に追記:
   - `bot_enabled: true`
   - `app_token: xapp-…`
   - `allowed_user_ids: [あなたの U…]`（Slack プロフィール等で確認）
   - `allowed_channel_ids` が空なら投稿先 `channel_id` のみ許可  
8. 依存: `pip install --user slack-bolt`（未導入なら ensure が落ちる）  
9. 較正開始時に ensure が bot を上げる。確認: `tmux has-session -t e72_calib_slack_bot` と `results/calib/slack_bot/heartbeat.json`。手動: `python3 calibration/scripts/calib_slack_bot.py`

**続行:** exit 0 のみ既定で次へ。`EXIT_SKIP` (4) は `allow_skip: true` のときだけ続行。

**例 YAML:** `hodo` → `dc_chamber`（BcOut）→ `dc_chamber: {bcin: true}` → `d5_align`。新鮮な run で D5 まで行くときは BcIn も含める（analyzer `docs/beam/report/d5_calibration/d5_calibration.pdf`）。

PHC の ROOT fit status は `0` と `4000`（主最小化・誤差評価は成功、追加 IMPROVE のみ失敗）を更新対象にする。統計数・有限値の条件と、`4`・`4070` など他の失敗の除外は維持する。有効な更新や幅評価が得られないときは `EXIT_CHECK` で保留し、正常な反復完了としてスキップしない。

停止・保留中の既存レーンを `./calib.py <run> --hodo` 等で指定した場合も、対話端末では「続きから / 初めから」を選択する。入力 EOF は起動せず終了する。実行中レーンや承認待ち worker（`gate_waiter`）が残る全体 restart は拒否する。worker が終了して保留状態だけ残っている場合は、そのまま restart を選べる。承認待ち worker は Slack の「止める」で終了させる。非対話実行の既定 continue は従来どおり。

`write_blocked`（channel の要確認等で更新未適用）と `phc_round_missing`（前ラウンドの評価未完了）は省略して次へ進めない。要確認項目を解決し、未完了の段階を Refit する。PHC の次ラウンドは有効な前ラウンドの記録を必要とする。過去に段階を省略して journal が空になった場合は PHC 第1ラウンドから再実行する。

### Slack の確認メッセージ

投稿順は「今回のQA PDF → 判定・現在地 → 操作ボタン」。最終承認も、承認対象に含まれる封印済みQA PDFのSlack投稿が記録で確認できてからボタンを出す。投稿を確認できないPDFは封印済みの今回分を再送し、それでも未確認なら対象ファイル名と投稿失敗を表示して承認ボタンを出さない。再送が届いた後は同じ承認依頼を更新する。並列レーンの投稿は同じrunスレッドに混在するため、確認メッセージにレーン・段階・PHCラウンド/D5周回・対象PDFと結果ID・次に行う処理を表示する。状態は「確認待ち」「要確認・停止中」「最終承認待ち」で区別する。PHCの通常ラウンドは更新後decodeと幅評価が完了してから確認を出す。

PHCレンジ確認はPDFが送れた場合だけ表示し、再実行で新しいPDFができたら、その結果の後に新しい確認を投稿する（旧メッセージの位置へ戻らない）。範囲編集は今回の確認メッセージを更新する。ボタン操作に成功したメッセージは実行済みのボタンを除いて「選択済み」に置き換え、次の結果を待つことを表示する。失敗時は元のボタンを残し、操作した本人に理由を返す。最終承認と途中段階の「次へ進む」は別の操作。

### スレッド先頭の進捗見出し

Socket Mode bot は既存のrunスレッドの親投稿を約30秒ごとに確認し、状態が変わった場合だけ `chat.update` で書き換える。レーンごとの段階・PHCラウンド・実行中／確認待ち／要確認／ユーザー停止／処理完了・最終承認待ち／承認済みと、状態の最終更新時刻（JST）を表示する。D5の収束後は、省略した後続pass番号ではなく実際に収束した周回を表示する。

各レーンの実記録を優先し、古いcoordinatorの表示だけで実行中・完了を判断しない。coordinatorが`done`でも、現在の全レーンが完了または承認済みでなければ、見出しはレーン状態から作る。ユーザーのStopと承認待ちは区別する。これは記録上の進捗表示であり、プロセスの生存確認や科学的な採用・承認を自動で行う機能ではない。操作ボタンはスレッド内の最新の確認メッセージに置く。

更新用の監視はbot内の独立スレッドで動くため、既に起動済みの較正も対象になる。既存の親投稿だけを更新し、新しいrunスレッドや返信は作らない。Slackへの通信中はPDF投稿の記録ロックを保持せず、送信失敗時は次回に再試行する。

Slackの親投稿はBlock Kitの見出し・区切り・1レーン1行の一覧・小さい補足欄で表示する。確認メッセージも段階の見出し、判定と説明、PDF参照、操作ボタンの順で分離する。画面読み上げや通知用の全文は `text` に残す。通常のSlack `mrkdwn` は太字・コード等に用い、Markdown風の文字の並びだけで表や大見出しを作らない。

### Slackスレッドの切替

親投稿が24時間を超えた場合は、状態監視や失敗通知では切り替えず、次のQA PDFを投稿する時点で新しい親スレッドを作る。全runの初めからの再実行は `begin_run_attempt`、レーン単独の先頭からのやり直しは `ops.py rewind` が最初のstepへ戻した場合だけ切替予約を作る。通常のresumeや途中stepのrefitでは新しいスレッドを予約しない。

同じQA manifestに複数PDFがある場合は、全PDFを同じスレッドへ投稿する。どのレーンにも未解決の確認・最終承認がある場合や、そのQA一式の投稿が終わっていない場合は切替を保留し、確認が解決した後の次のQA境界で再判定する。切替要求時刻と実際の送信試行は別に記録するため、長いdecodeや承認待ちだけで要求が期限切れにならない。親投稿の送信が不確かな場合は同じ `client_msg_id` で再試行し、確定済みの現スレッドへQA・操作ボタンをまとめる。

新しい親を作れたら、Slackの [`chat.getPermalink`](https://docs.slack.dev/reference/methods/chat.getPermalink/) から実際のリンクを取得し、旧親を「旧スレッド・更新先変更」と新しいリンクだけの表示へ更新する。更新時に `attachments: []` を指定して古い色付き状態表示を消す一方、旧PDF・コメントと保存済み履歴は残す。旧親の更新に失敗した場合はredirectを未完了として記録し、次のQA境界で同じ新親を使って再試行する。

進捗の色帯は、実行中=青、確認待ち・最終承認待ち=黄、停止・開始待ち=グレー、エラー・送信失敗=赤、承認済み=緑で統一する。各レーンは縦1行のまま、Block Kitをcolor付きattachmentに入れて左端に色帯を付ける。ボタン選択後も操作に対応する色を表示し、色だけに依存せず状態名・絵文字を残す。起動済みdispatcherの未操作の確認メッセージもbotが装飾を更新する。操作済みの確認を復活させたり、採用判断を変更したりはしない。

短時間の重複操作の抑止は、runだけでなく操作対象（hold ID・承認対象等）と操作ユーザーも含めて判定する。同じrunの別レーンを続けて承認しても抑止しない。処理を実行せず重複を通知した場合は、未処理のボタンを「選択済み」に変えない。失敗した操作も有効な再試行を抑止しない。


### 個人用run台帳との手動同期

元のrun summary CSVを読み取り専用で取り込み、較正の工程別状態・承認対象版を個人用Googleスプレッドシートへ表示する。1run1行で、一覧のメモ・タグ・独自列を保持する。同期は較正の実行・承認・parameter変更を行わない。設定・所有範囲・初回テスト・同時編集の制約は [Run-Ledger](Run-Ledger) を参照。初期版は手動コマンドで、解析の未対応工程は「未連携」と表示する。


### Hodo/D5依存関係の確認・修正（2026-11-18）

`common/lib/calib_lanes.py::d5_ready` は、そのsessionのBcIn/BcOut完了を確認する。D5Trackingの粒子判定はBHT/BACの生TDCとUSER窓で、Hodoの補正時刻を使わないため、Hodoの完了を一律に待つ必要はない。11/17の16 run実行では、実際には不要なHDPHCの変更まで鮮度チェック対象になり、2491/2502のD5が停止していた。両runはD5だけ再開して完了した。

- [x] D5Trackingの入力監視をUSER/DCGEO/DCTDC/DCDRFT/D5MTXへ限定。decode中のhash監視と、pos fit前のmtime監視の両方で不要なHDPRM/HDPHC依存を除いた。
- [x] USER・DCGEO・D5行列等の変更時は引き続き再decodeを要求し、Hodoの通常ガードと混在runlistのHodo監視も維持する。関連22テストを確認。
- [x] 私有D5TrackingでHDPHCのp2を20 ns変えた2,000 eventの比較は、全40 branchと5,173 histが完全一致。メタデータ内の設定値は異なるため、比較対象を物理出力と区別した。

BcIn/BcOut完了待ち、ref→D5通常/基準decode→pos→必要時BcIn再較正というD5内の順序は変更していない。Hodoとの並列性を維持する修正であり、鮮度チェック自体を無効化していない。未知のバイナリは従来の広い監視を維持する。将来D5Trackingへ補正Hodoを使う処理を追加する場合は依存キーも更新する。

今回の私有batchの `status.json` / `exit.json` は初回試行の終了値を保持する。別tmuxでresumeした2491/2502を含めた最終完了は、recoveryのrc0と各laneの最新状態を合わせて確認する。初回exit1を消して失敗履歴を隠さない。




### QAを先に送り、届いてから判断する（2026-11-24）

失敗・保留時のQAについて、次の動作を追加した。DCとHodoはfitまたはパラメータ更新が失敗しても、利用可能なQA処理を試みてから終了する。書き込みが保留されたDC driftは `--debug` でfitしてQAだけを作り、較正値は書かない。D5の面別入力が欠けている場合もPDF生成とSlack投稿を試し、内容不備を理由にその後の幾何更新は止める。PDF自体を生成できない場合は、送信失敗として次へ進むボタンを出さない。

QA投稿が失敗した保留では、Slackの「QA PDF再送」ボタンは今回の `qa_exec_id` に結び付いた封印済みPDFだけを再投稿する。再decode・fit・パラメータ更新はしない。再投稿の成功記録を確認した後に、別の投稿として「次へ進む／手直し／停止」の判断ボタンを出す。結果ID、run、lane、段階が一致しないmanifest、ハッシュ不一致、現在のholdと一致しない結果は再送できない。

Slack送信は共有出力先のロックで直列化する。PDFアップロードからその投稿記録までを一つの区間として扱うため、別runの通知がPDFアップロードの途中へ割り込まない。これは永続FIFOキューではなく、同時送信の混線を防ぐ共有送信ゲートである。

### PHC再試行・承認待ちの整合性（2026-11-18）

新しいPHC seriesでは更新前の値も退避する。初回PHCを再試行する場合、dispatcherは同じstepの再試行であることを子処理へ渡し、最初に保存した値へ戻してからfitする。途中値で初期値を上書きしない。明示的なrestartとは区別する。

hold履歴を保存してから承認待ち状態を公開する。状態だけを先に見て操作してしまう競合を避ける。復元時は校正値の変更より先に採用後検証をpendingにし、途中失敗を以前の検証済み表示で隠さない。

ADC/TDC/USERや生hitがPHC seriesの途中で変わった場合、fit前でCHECKにする。明示した粒子/BAC条件との不一致もfit前に止め、古いQAをその停止の根拠として貼り直さない。詳細と採用/更新前維持の区別は[Hodoscope-Calibration](Hodoscope-Calibration)。

### Slackの承認・確認ボタンを現在のレーン状態へ結び付ける（2026-11-24）

Slackの最終承認ボタンは `run:subject_sha` を渡すが、承認処理がそのhashに対応する完了済みレーンを選ばず、親状態を選ぶことがあった。これによりBcInが `awaiting_final_approval` のまま残り、操作記録には承認イベントが作られない場合がある。承認処理は表示中hashに一致する完了状態を選び、現在のQA内容が変わっていれば古いボタンを拒否する。再確認可能な状態なら新しいQA hashの承認依頼を出し直す。QA PDFの更新失敗が記録されている場合は承認ボタンを出さない。

status botは現在のdispatch state・hold journal・approval journalとSlack投稿を照合し、停止・再実行・置き換え後の古い操作ボタンを無効化する。現行の保留中ゲートは残す。対象run 2168/2170/2171/2177では承認journalに `approve` がなく、Slack操作記録もそれぞれ `resi-again` / `proceed` が最後だったため、承認済み状態への復元は行わなかった。状態は引き続き承認待ち（run2168はQA PDF更新失敗で承認保留）である。cw05の常駐プロセスは旧コードを読み込んだままなので、承認ボタンは再起動待ちとして一時無効にした。再起動後のstatus botが最新hashの確認投稿を再掲する。


### 失敗・保留時にもQAを残すための確認（2026-11-24）

現状の一部経路では、fitの失敗や早期停止がQA作成処理より先に実行される。`run_hodo.py` と `run_dcprm.py` の一部でfit用 `runner.sh` が例外終了すると、その後のQA merge/postに到達しない。`run_dcprm.py` の `do_drift` には更新禁止条件でQA処理より先にreturnする経路もある。run2172ではTDC segmentが0件で終了した後のQAがなく、run2177 BcOut DRIFTは既存PDFがfit開始後に更新されずQA sealに失敗した。

変更案は、fitとQA作成の終了状態を分けること。fitが失敗しても、存在する出力から作れるPDFを先に作成・投稿し、欠けた検出器やヒストグラムを明記する。パラメータ更新は従来どおりfit成功とQA判定の両方が満たされるまで行わない。`do_drift` の早期returnも共通のQA終了処理を通す。失敗の終了コードは保ちつつ、QA作成失敗も別に記録する。この変更は今回実装していない。

### デバッグ停止時の確認と修正（2026-11-24）

較正を止めたあと19 laneが `held` のまま残った原因は、従来の `ops.py stop <run> --lane <lane>` が実行中lane向けの停止要求だけを扱い、held laneでは `hold.decision=stop` を記録しても状態本体を `stopped` に変えていなかったことだった。heldを停止する経路を追加し、hold journalとprogressにも決定を記録するようにした。step gate／exit check由来以外のheld状態は、誤った一括変更を避けるため拒否する。今回の対象9 runでは、親状態と全laneが `stopped`、Slackの確認待ちは0件である。較正プロセスは停止済みで、再開していない。

| 調査項目 | 確認・対応 | 残る制限 |
|---|---|---|
| DCGEOのdecode中変更 | BcIn・BcOutは同じrunの `DCGeomParam_runNNNNN_K` を更新し、D5もBLC1の補正で同じrunのDCGEOを使う。対象ログにはdecode入力変更による中止が複数laneで記録され、同runの別laneが補正を保存した時刻と重なっていた。decode準備からfit・更新までをrun単位の共有lockで直列化した。別runは並行できる。 | lockの効果はテストで確認したが、実データlaneを再実行してはいない。新旧コードが混在する間、古いプロセスはこのlockに参加しない。 |
| resi再開判定 | 以前の通常resumeが古い `rc=0` だけを見て `dc_ch_resi` を飛ばす問題は `c16acdb` で修正済み。最新のresi pass記録が最低3回の書き込みとBLC1・BLC2 ともに 5 µmを満たすか判定する。 | 記録が欠ける過去laneはresumeで自動補完せず、指定段階からのrewindが必要。 |
| YAMLの同時書き込み | `167b306` でYAML更新を一時ファイルからのrenameに変更し、読み込み時の一時的な空・途中状態への再試行を追加した。 | 異常終了で残る一時ファイルの清掃と、同じ設定を複数プロセスが意味的に上書きする競合は別問題。 |
| Slackの順序・承認状態 | PDF投稿は2回まで再試行し、成功後にのみ操作ボタンを出す。QA再送は封印済みPDFのみを投稿し、届いた後の判断ボタンは別投稿にする。親投稿の `chat.update` もPDF等と同じ共有送信lockに入れた。run/lane/stage/更新対象の表示とlane単位の承認経路は既存テストで確認した。 | 共有lockは同時送信を直列化するが、永続FIFOキューではなく送信の公平な順序を保証しない。Slack API自体が長時間失敗した場合は再試行上限後に要確認で停止する。 |
| HodoグループとQA | 代表run指定時に結合ROOTを使う経路、代表run側への手直し設定、グループQAの表示を確認した。Slack QA captionへグループ名・結合ROOT・出力paramの代表runを追加した。fit失敗後も利用可能なQA生成・送信を試みる。 | 期待されたPDFの一部が欠落・古いままでも、新鮮なPDFがあればその分だけを明示的な「部分QA」としてまとめてSlackへ送り、欠落・古い図の名前を表示して要確認で止める。古い図を新しい結果として混ぜない。新鮮なPDFが1枚もない場合は既存PDFで代用せず、QA送信失敗として止めて操作ボタンを出さない。decode前の失敗などfit histogram自体がない場合、新しいQA図は作れない。 |

今回の状態整理では、19件のheld laneに対して標準のlane stopを適用し、各holdの決定と段階をjournalへ残した。元の較正結果、チェックポイント、進捗記録は保持している。clock runは対象外のままで、TPCのHTOF処理には触れていない。これらの変更・テストは私有の隔離環境で確認したもので、本番較正の再実行やパラメータ採用を意味しない。

今回確認したテスト群は状態停止、resi再開条件、YAML更新、DCGEO lock、QA投稿、Slack状態更新、Hodoグループ入力を対象とする。実runでの再現確認は較正を再開していないため未実施である。再開前には、全laneを停止状態から明示的にrewindまたはresumeし、生成されたQAを人が確認する。

#### DCGEO入力変更ログの内訳（追記）

2026-11-24の `resume_20261124_080529.log` では、DCGEOのdecode前後チェックが変更を検出した記録は次のとおりだった。これは再decodeを要求した警告数で、各警告が最終的なlane失敗になったという意味ではない。

| run | lane | 検出回数 |
|---:|---|---:|
| 2170 | BcIn | 3 |
| 2173 | BcIn | 3 |
| 2174 | BcIn | 3 |
| 2177 | BcOut | 1 |
| 2178 | BcOut | 3 |
| 2179 | BcOut | 3 |
| 2180 | BcIn | 3 |
| 2180 | BcOut | 2 |

警告に記録された対象はいずれもrun別 `DCGeomParam_runNNNNN_K` である。同じrunのBcIn、BcOut、D5は同じDCGEOを読む・更新する経路があり、別laneの更新中にdecode入力hashが変わると、入力検証がそのdecodeを無効として再試行する。最大再試行でも更新が続くと段階が停止する。run02168/02177のHodoログにも入力変更警告があるが、前者は `DCDriftParam`、後者はDCGEOのスナップショット変化であり、HodoがDCGEOを書いた証拠ではない。


#### Hodo部分QAの扱い（追記）

Hodoの段階PDFを結合するとき、今回新しく作られた図だけを使う。新しい図がある場合は部分QAとして投稿し、欠落または更新されなかった図を本文に列挙する。部分QAが届いた場合も段階は自動で先へ進まず、`EXIT_CHECK` で人の確認を待つ。今回の単体テストでは、古いPDFを混ぜないこと、欠落図をcaptionに表示すること、新鮮な図がないとき既存のマージPDFを上書きしないことを確認した。


## D5のCHECK操作と最終QA

停止したセッションを `calib.py <run> --kaon --d5 --local` で続行すると、独立したHodoが承認待ちでも、D5のためにBcOut・BcInの承認待ちを再開できます。Hodoは従来の承認画面から操作します。停止時点でD5が未起動であれば、両方のDC承認が揃ってからD5の最初の周回を起動します。

D5のpassがEXIT_CHECK（rc=3）で止まった場合、「要確認を残して次へ」はそのCHECKを記録したまま次の周回へ進みます。最後の周回なら最終QAへ移ります。この操作だけではCHECKはOKに変わらず、収束の確認や承認にもなりません。「この周回を再実行」は同じ周回をやり直します。

最終QAの「承認して完了」は表示中の最新QAを承認します。「再度iter」は現在の定数で保存済みの最終周回を追加実行します。古いQAのボタンは無効になり、追加反復後に作られた新しいQAで手動承認します。画面には追加反復の回数を表示します。追加反復はD5だけを対象にし、BcIn/BcOutの承認を前提とします。他laneの進行や承認を変更しません。保存された最終pass番号・optsは維持され、反復上限やCHECK判定自体は変わりません。


### D5最終QAの確認をまとめる（2026-11-28）

D5の最後の周回が成功したら、直接最終QAの「承認して完了／再度iter」に進みます。途中周回の収束gateとEXIT_CHECKの判断は省略しません。

追加反復を要求した後にworkerを起動できなかった場合は、未承認の停止状態を残して明示的なresumeを案内します。sessionのrun番号・粒子・実行設定が保存した計画と異なる場合は、再実行準備より前に拒否します。古いQAや二重クリックによって反復や承認が上書きされることを防ぎ、手動の承認・取消操作も対象stateごとに直列化します。


### Workerの監視と明示的な復旧（2026-11-28）

レーンworkerの実行状態にはホスト名・PID・起動時刻と共有heartbeatの参照を記録します。共有heartbeatは長いdecode/Fit/確認待ちの間も更新し、通常終了・例外終了では停止を記録します。SIGKILLや通信障害による記録途絶は監視側で判定し、workerの死亡と混同して自動再実行することはありません。

Slackのretry/proceedとcalib.pyの「続きから」は、判断を記録した後の実際の確認待ち状態を使います。同一ホストで終了を確認したworkerを古いgate_waiterフラグだけで稼働中と見なさず、利用者が指定したレーンを再開します。稼働中のworkerと別ノードの確認未了workerには追加workerを重ねません。手動承認とQAの世代照合は維持します。

検証は外部通信を遮断した関連196件、Firefoxでの接続障害・Write応答欠落・再接続、隔離した実Fit/パラメータ更新/PDFから新しい手動QAまでの通し試験で行いました。本番runの自動承認・パラメータ採用は行っていません。

## 2208–2213: Hodo共有と短時間runの参照（2026-12-01）

calibration/caliblist/beam_2208_2213_hodo_group.yml は、Hodoを6 run共有、代表2208として実行する。2209も合算に含む。BcIn/BcOut/D5を個別に処理するのは2208・2210・2211・2212・2213の5 runで、2209だけd5: falseにして独立DC・D5ジョブを起動しない。auto: false、local: true、較正窓kaon、ビームkaon、運動量0.735 GeV/c、電荷-1。PHC上限10回・通常反復上限10回を保存している。

~~~bash
python3 calibration/scripts/calib.py --list calibration/caliblist/beam_2208_2213_hodo_group.yml --local
~~~

新規UserParamはテンプレートから作るので、HodoはまずTDC窓用のdecodeを行い、代表2208で人が窓を設定してから再実行する。Web画面の共有窓保存は6 runへ同じTDCキーだけを反映する。手動の保留・停止は自動で解除しない。

今回の監視はサーバーの /group/had/sks/Users/sryuta/tmp/calib_2208_2213_20261201/watch_calibration_batch.py。開始時は元データがHSM上のH状態で、runmanagerがread要求を出して読出しを待っていた。2209もHodo用に先行読出しを要求した。計算レーンがrunningと表示されても、分割ジョブ開始前のstaging待ちを含む。

監視は手動承認を代行しない。D5承認後にBcIn最終QAだけが古くなったときは、現在の対象pinを指定して ops.py refresh-qa を1回実行し、新しいPDFと手動承認を待つ。その他の失敗・保留・停止を勝手にcontinueしない。2208の承認が揃った後に2209参照設定を準備する。全体完了または72時間で監視を終え、シートは状態遷移時の通常同期だけを使う。

参照処理は [[DC-Calibration]]、共有TDC窓は [[TDC-Window]]、状態表示は [[Run-Ledger]] を参照。設定・source・監視状態・テスト記録は上記案件ディレクトリに保存する。ソースの関連テスト233件と、監視が未承認の処理を進めない3ケース、ブラウザーJavaScriptの構文を確認した。

## local decode の鍵確認と失敗記録（2026-12-04）

`--local` decode は実行worker上で、runmanagerと同じ永続SSH agent socketを使って鍵を非対話確認する。鍵が無ければ `myrun.py` を起動せず、対象ノード・理由・次の確認方法を記録して確認待ちにする。確認後すぐ鍵が使えなくなった場合も、SSH_ASKPASSを非対話にして待ち続けないようにする。

起動した試行ごとにstdout・stderr・runmanager statの控えを保存する。`STAGED` や `prog=0` だけでは子処理が起動していない証拠にならない。開始前の例外スタックを明確に確認でき、進捗も無い場合だけ「起動前失敗」として扱う。それ以外の起動後エラーは、子処理の有無が不明な通常失敗として記録し、自動再試行しない。Webは現在の実行IDとWrite開始時刻以後の失敗だけを表示するため、前の試行の失敗を次の成功や別の失敗へ誤表示しない。

失敗時も保存済みの手動調整値は保持する。Webから再編集する前に、表示された実行ノードとログを確認し、鍵が必要な場合はそのノードで `rmssh-start` / `rmssh-status` を実行してから、既存の通常のWrite経路で再試行する。旧workerや別レーンの状態を手動で変更しない。

## ノード応答停止からの引き継ぎ（2026-12-03）

SSH不可やheartbeat切れだけで、ワーカーの死亡・較正完了を自動判定しない。通常は旧ワーカーの停止確認後にresumeする。ノード停止と仮定して先へ進む必要がある場合は、操作する人が明示的にrecoverを選ぶ。これは「死亡確認済み」とは別の記録として残す。

~~~bash
python3 calibration/scripts/ops.py stop 2208 --lane hodo
python3 calibration/scripts/ops.py status 2208 --lane hodo
# statusのworker inspectionからowner_shaと旧hostを照合する
python3 calibration/scripts/ops.py recover 2208 --lane hodo \
  --from-host cw08 --owner-sha OWNER_SHA \
  --assume-host-down --reason "cw08停止を仮定して引き継ぐ" \
  --retire-job-dir /group/had/sks/Users/sryuta/tmp/runmanager_local/OLD_ATTEMPT \
  --resume-after-recovery --local
~~~

recoverは停止要求、旧hostとownerの指紋、120秒以上古いheartbeat、保存済みplan、他レーンの状態を検査する。状態・heartbeat・定数のhash・判断理由は対象レーンのrecovery_historyへ退避する。使用中の定数ロック、未完了のROOT結合、対象外の試行ディレクトリは強制的に通さない。旧hostのPIDを新hostの /proc で調べて死亡確認に代える操作も拒否する。

旧試行のenv.shは権限を絞って退避し、その試行から新しいジョブや結合を起動できないようにする。新ワーカーは世代ごとの実行権と排他ロックを持ち、失効した世代からのコマンド・定数更新・状態更新・グループ状態更新を拒否する。heartbeatと状態の控えも実行ごとに分け、旧形式ワーカーが共通状態を上書きしても現在世代の控えを優先する。

decodeのROOT出力は試行ごとの領域に分離し、成功と入力定数の一致を確認した現在世代だけが通常の出力先へ公開する。Hodoグループの結合も公開前に世代を照合する。通常のデータリンクはstageのパスを保持し、再実行後に古いROOTへ固定されない。試行別ROOTは監査・再現用に残るため、容量整理時は承認・QA・参照の使用状況を確認して対象を選ぶ。

PHCは「補正更新済み、評価用decode未完了」で中断する場合がある。この場合、更新途中の定数を保存し、journalとhashが一致する直前の評価済みroundを出発点に中断roundをやり直す。同じ補正を二度重ねない。中断roundにすでにscoreがある場合は自動的に再計算せず、確認を求める。テンプレートへの初期化や承認の自動代行は行わない。

今回の2208–2213共有Hodoは、cw08停止を仮定するユーザー指定によりcw06へ引き継いだ。未評価の第4round定数を退避し、第3roundから第4roundを再実行。cw03/cw08を除いた5ノードで分割decodeが進み、最終QAのSlack送信まで完了した。その後cw08へ再接続し、boot IDの変更と旧PIDの消失から再起動・旧処理終了も確認した。判断時の「停止仮定」の記録は書き換えず、後日の確認を別記録に保存している。

旧バージョンや直接起動したnative処理は新しい世代確認を持たないため、停止仮定の引き継ぎは明示的な運用判断である。SSH不通だけで常時自動切替する機能ではない。関連348件の回帰テストに加え、cw06での実ジョブ進行、独立した出力ROOT、Slackボット・監視、最終QA送信を確認した。
## Native較正の実行バイナリ固定

Native recovery execution context がある較正では、`create_runlist.py` が `common.lib.calib_binary_pin` を通して analyzer 実行ファイルを実行単位で固定する。初回 binding は実体の安定コピーを作った後、空でないこと、shebang script または妥当な ELF であることを確認する。ELF は識別子・header、program/section table、file-backed segment/section の範囲を確認し、検査を通らない初回入力は runlist 作成前に失敗させる。同じ実行 identity の後続段階は保存した content-addressed copy を検証して再利用するため、グローバル `bin` の差し替えに影響されない。Native execution context のない手動 runlist は従来の指定パスを維持する。

この固定は変更後に生成する runlist から有効になる。既に生成済みの runlist や稼働中 worker は変更しないため、移行のために停止・再起動しない。
