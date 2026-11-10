# 較正の自動化（iterate / dispatch）

手動の `create_runlist` → `myrun` → `run_*.py` の代わりに、薄いラッパで反復・連鎖できる。実 decode は analyzer の `runmanager/myrun.py`。成功判定は **プロセスの exit だけに頼らず**、`lib/decode_run.py` が stat の DONE と出力 ROOT の鮮度を見る（[[Decode-and-Runlist#decode-の成功判定]]）。

## 1 run 用 iterator

| コマンド | 内容 |
|---|---|
| `./iterate_dc_chamber.py <run> [--bcout\|--bcin] …` | `t0` → decode → `drift` → decode → resi 反復 → reso 反復（1 chamber） |
| `./iterate_dc_resi.py <run> [--bcout\|--bcin] [--kaon] [--max-iter N]` | 初回前に ROOT 欠落/stale なら decode → `run_dcprm resi` →（exit 2）decode → 繰り返し |
| `./iterate_dc_reso.py <run> [--bcout\|--bcin] [--separate] …` | 同上で `reso`（`--separate` 可） |
| `./iterate_d5_align.py <run> [--kaon] [--max-iter N]` | `ref` → D5×2 decode → `pos` →（exit 2）BcIn decode → `resi --bcin` → … |
| `./iterate_hodo_chain.py <run> [--kaon] [--ftof] [--skip-t0] [--skip-hdphc] [--hdphc-iter N] [--adopt auto\|K]` | `hdprm` → decode → `t0` → decode → **hdphc×N** → 採用 → decode（既定 N=3） |

`iterate_hodo_chain` は `run_hodo` が **exit 0 のときだけ** 次の decode / 較正へ進む。CHECK(3) / SKIP(4) / FAIL(1) / NOT_CONVERGED(2) ではその場で停止する。

**hdphc 反復:** 各回は `run_hodo hdphc --skip-qa` → decode → CBTOF robust 幅と fit QA PDF を `hdphc_rounds/round_XX/` に記録。終了後 `auto` なら幅が最小の round の HDPHC を復元 → 最終 decode → `run_hodo hdphc --qa-only --adopted-round K`（param 非書き込みの post-adopt QA＋manifest）。`--adopt K` で手動指定。後から変えるときは `calibration/scripts/adopt_hdphc_round.py <run> <K> [--kaon] [--decode]`。連鎖後に **もう 1 回だけ**足すときは `calibration/scripts/extra_hdphc_iter.py <run>`（journal を消さず次 round を append。live HDPHC は新しい write のまま。完走済みなら最終承認をクリア）。詳細は [[Hodoscope-Calibration#hdphc-反復]]。

Hodo の hdprm / t0、および **採用後の最終 hdphc** では、detector 別 PDF を 1 冊へ連結し、`slack_local.yml` があれば Slack スレッドへ投稿する（手動は `calibration/scripts/merge_hodo_qa_pdf.py` / `post_hodo_qa_slack.py`。詳細は [[Hodoscope-Calibration]]）。DC / D5 も連結せず既存 PDF を投稿（`run_dcprm` / `run_d5`。再送は `calibration/scripts/post_dc_qa_slack.py` / `post_d5_qa_slack.py`）。明らかな失敗（merge 失敗・`EXIT_CHECK`・D5 `SETTLED` 等）はスレッドへ短文のみ。品質は人が PDF を見て判断。

DC resi/reso と D5 pos の収束履歴は、decode 入力 + 補正内容の `apply_key` と param 内容 hash で二重適用を防ぐ（write 前 `pending` → write 後 `written`）。fit ROOT の mtime だけでは判定しない。

いずれも `--dry-run` でコマンド列だけ表示。runlist は既定で `runmanager/runlist/e72/{hodo,bcout,bcin}_runXXXXX.yml`（D5 の scratch は `run_d5 ref` が書く）。

## 較正 session（run / 較正粒子 / 運動量）

```bash
./calibration/scripts/calib_session.py init 3774 --calib-particle pion --target both
./calibration/scripts/calib_session.py show 3774
# 表に運動量がないときだけ:
./calibration/scripts/calib_session.py init 9999 --calib-particle pion --target hodo \
  --momentum 0.9 --beam-particle pion --charge -1 --write-table
./calibration/scripts/calib_dispatch.py start results/calib/run03774/calib_session.yml --dry-run
```

- `calib_particle` は較正の粒子窓（π/K）。`beam_particle` はビーム種。混同しない。
- 運動量は `calibration/config/beam_run_condition.yml`（analyzer `BeamRunCondition.cc` のコピー）と UserParam（`BeamMom` 等）から取得。無いときだけ `--momentum`（近隣 run からの推測はしない）。
- `--write-table` は **myanalysis の表だけ**単 run 追記。analyzer の `.cc` は触らない。既存 multi-run range と矛盾するときは手で直せと fail。

## 共通 YAML（`calib_dispatch`）

```bash
./calibration/scripts/calib_dispatch.py start  calibration/config/calib_dispatch_example.yml --dry-run
./calibration/scripts/calib_dispatch.py start  calibration/config/calib_session_example.yml --dry-run
./calibration/scripts/calib_dispatch.py status calibration/config/calib_dispatch_example.yml
./calibration/scripts/calib_dispatch.py stop   calibration/config/calib_dispatch_example.yml
./calibration/scripts/calib_dispatch.py hold   calibration/config/calib_dispatch_example.yml --reason "human flag"
./calibration/scripts/calib_dispatch.py decide calibration/config/calib_dispatch_example.yml --action refit|continue [--note TEXT]
./calibration/scripts/calib_dispatch.py approve calibration/config/calib_dispatch_example.yml [--note TEXT]
./calibration/scripts/calib_dispatch.py revoke  calibration/config/calib_dispatch_example.yml [--reason TEXT]
./calibration/scripts/calib_dispatch.py resume calibration/config/calib_dispatch_example.yml
```

`steps` に `hodo` / `dc_chamber` / `dc_resi` / `d5_align` を並べる。状態は `OUTPUT_DIR/calib/runXXXXX/calib_dispatch_state.json`。各 step の `rc` は `steps` 配列に残る。`status` は step 開始で `running`、連鎖停止または `stop` 要求で `stopped`、`EXIT_CHECK` または手動 `hold` で **`held`**、全完走で **`awaiting_final_approval`**（自動では承認しない）、人間が `approve` すると **`approved`**。

`dc_chamber` は 1 chamber の全段階（t0→drift→resi→reso）。`bcin` / `skip_t0` / `skip_drift` / `skip_resi` / `skip_reso` / `separate` を YAML bool で指定可。resi だけのとき従来どおり `dc_resi` も使える。

**stop / resume:** `stop` は実行中プロセスを kill せず `stop_requested` を立てる。`start`/`resume` は **step 境界**（成功した step の直後）でそれを見て `stopped` にする。`resume` は `status=stopped` のときだけ可（**`held` では不可**）。停止 step の `rc` が続行可能（0、または `allow_skip` 付きの 4）なら次 index から、そうでなければ同じ index を再実行する。`resume` は state に保存した plan（steps / 粒子 / force / max_iter）が YAML と一致するときだけ可。変えたら `start`。`start` は常に先頭から（既存 state を上書き）。

**hold / decide（#24）:** step 境界の保留。子が `EXIT_CHECK` (3) なら自動で `held`（`hold.source=exit_check`）。手動は `hold --reason …`（`running` なら `hold_requested`、`stopped` なら即 `held`）。`held` のままでは `resume` できない。先に `decide --action refit`（同 index 再実行）または `continue`（CHECK 等でも次 index へ進む）。判断は `hold` オブジェクトと `hold_journal.jsonl` に残る。

**pre-write ゲート（#24）:** `status=held` または `hold_requested` のとき `runner.update_param`、D5 `write_ofs`、DC `do_drift`（`BLC_DRFT` 起動前）は param を書かず `EXIT_CHECK`。state が無い通常の単体較正は通す。`awaiting_final_approval` / `approved` ではブロックしない。

**自動異常 v0（#24・暫定閾値・要データ確認）:** `common/lib/calib_anomaly.py`。BAC/KVC skip・HTOF ADC flag・PHC bad-seg が暫定割合以上、または drift TGraph 不足のとき param を書かず `EXIT_CHECK`（理由は `last_check_reason.txt` → hold journal）。resi/reso/D5 の既存 SETTLED も同ファイルに残す。新 fit 幅アルゴリズムは入れていない。

**channel 要確認（#24）:** `OUTPUT_DIR/calib/runXXXXX/channel_flags.jsonl`。`calib_dispatch flag-channel|clear-channel`、Slack `/calib flag|clear`。open な `needs_review` があると当該 mode の param 書き込みを拒否（fit 実行自体は可）。anomaly の auto candidate も同ファイルへ追記。

**後続未検証 cascade（#24）:** hold / flag 時に依存 step（`hodo`→`dc_*`+`d5_align`、`dc_*`→`d5_align`）を state の `unverified` にマーク。`decide refit` の resume は当該 index と unverified の最小から。成功 step で解除。`approve` は unverified 残存または open `needs_review` があると拒否。

**最終承認（#25 / #37–#41）:** 処理完走 ≠ 較正完了。完走で `awaiting_final_approval`（`finished=true`）になり、run スレッドへ短文（subject_sha・QA PDF 数 + Approve/Revoke ボタン + `/calib approve`）。`approve` / `revoke` は CLI・Slack・**Web**（`calibration/final_approval_web/`、port 8766、`final_approval_local.sh` でトンネル）。画面の QA 一覧は **subject で照合 OK の sealed PDF のみ**（`results/img` の glob ではない。ファイル名はリネームしない）。承認対象の版（subject）は plan・step rc・hold・unverified・open flags に加え、**plan / `skip_*` に応じた** parameter・decode・`qa_manifests`（Hodo のみの plan に DC を要求しない。dc は BcIn/BcOut を chamber 別。param も例: `skip_hdphc` なら HDPHC 不要、`dc_resi` なら DCGEO のみ）。必須 mode は skip を除く実行段全部。hodo の時間順は **hdprm→t0→hdphc**。履歴 QA は sealed の実在/hash のみ、chain 最終 mode（通常 hodo=`hdphc` / dc=`reso` / d5=`pos_review`；`skip_hdphc` なら `t0`）だけが現行 decode の `input_token`（欠落も拒否）と現行 param sha を照合する。Hodo/DC/D5 の seal・manifest は **Slack 設定の有無に依存しない**（投稿だけ skip 可）。`approved` で現行 `subject_sha` がずれれば Web / Slack status / `calib_dispatch status` で `invalidate`→awaiting。欠落があると `approve` 拒否。Web/Slack の Approve は**閲覧時の subject_sha** を載せ、不一致なら拒否（CLI の `/calib approve <run>` は現行版をその場で承認可）。`adopt_hdphc_round` / `extra_hdphc_iter` / `revoke` 後は再確認待ち。旧 `status=finished` は awaiting 扱い。

**Slack 操作 Bot（任意）:** Socket Mode で `/calib status|stop|resume|approve|revoke|hdphc-again|flag|clear <run> …`、`/calib hold <run> <reason...>`、`/calib decide <run> refit|continue`。awaiting 通知の Approve/Revoke ボタンも同経路。`pip install slack-bolt` のあと `slack_local.yml` に `bot_enabled: true` / `app_token` / `allowed_user_ids`（`allowed_channel_ids` 空なら投稿先 `channel_id` のみ）を書き、Slack アプリに slash `/calib`・interactive と Socket Mode を有効化してから `python3 calibration/scripts/calib_slack_bot.py`。session YAML（`calib_session.py init`）が必要。`resume` / `hdphc-again` はバックグラウンド起動（完走を待たない）。`start`・任意 shell は出さない。

**続行:** exit 0 のみ既定で次へ進む。`EXIT_SKIP` (4) は **その step に `allow_skip: true` があるときだけ** 続行（例: `dc_resi: {allow_skip: true}`）。最終 exit は実行した step の `worst`（SKIP を後段の 0 で消さない）。

**YAML 検査:** 未知の top-level / step に無関係な option は実行前に拒否。`kaon` / `force` / step のフラグ（`bcin`, `ftof`, `allow_skip` 等）は YAML の bool のみ（`"false"` 文字列や `1` は不可）。`run` ≥ 1、`max_iter` は 1–100。hodo step は `hdphc_iter`（int）と `adopt`（`auto` または正の int）を渡せる（未指定は 3 / auto）。

**例 YAML の注意:** 例は `hodo` → `dc_chamber`（BcOut）→ `d5_align`。新鮮な run で D5 まで行くときは `dc_chamber: {bcin: true}` も並べるか、BcIn を先に済ませる（analyzer `docs/d5_beam/D5_CALIBRATION_FLOW.md`）。resi/reso ループは ROOT 欠落または param が decode より新しいとき **先に 1 回 decode** する（`--force` 常用はしない）。

## 関連

- 詳細手順 PDF: analyzer `docs/manuals/report/calib_operations_manual.pdf`（decode〜Hodo/DC/D5〜dispatch〜最終承認。単体 `run*` は従来どおり）
- [[DC-Calibration]] · [[D5]] · [[Hodoscope-Calibration]] · [[Decode-and-Runlist]] · [[Setup]]
