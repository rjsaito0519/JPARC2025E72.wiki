# セットアップ

```bash
cp common/lib/paths_example.py common/lib/paths.py
./build.sh                             # → bin/
```

共通コードは `common/`（C++: `include/`・`src/`、Python: `common.lib`）。トップに `lib` は置かない。import は `from common.lib import config, runner, …`。トップの symlink は人が回す入口だけ（**`./calib.py`** / **`./ops.py`** / `run_*.py` / `create_runlist.py` / `dst_create_runlist.py`）。自動化の日常起動は `./calib.py <run>`。状態は `./ops.py` または Slack。`iterate_*` / 旧 `calib_session`・`calib_dispatch` / `post_*`・`merge_*`・`set_tdc_window` などはトップに置かず `calibration/scripts/…` を直接使う（`run_*` からも呼ぶ）。

C++ は **ACLiC しない**（`AutoDict_*` などをリポに残さない）。`build.sh` / CMake で `bin/` に入れる。

- **本番の数値処理:** `calibration/src`・`analysis/src` → `bin/` を優先。次点は `calibration/scripts`・`analysis/scripts`
- **表示・手作業の便利物:** `macro/evdisp/`（helix 3D 等）、`macro/calib/`（検査用 `.C`）
- **TPCPOS beam-through run 表:** `common/lib/tpcpos_runs.py`（`RUNS` / `RunSpec`）
- **文書:** 使い方はこの wiki。物理ノートは analyzer `docs/`
- **ローカル symlink（gitignore）:** `group_root`（グループデータ）、`param` → `analyzer/.../submodule/param`（書き込みの正は `PARAM_DIR`）
- **通知設定（gitignore・環境変数は使わない）:** `calibration/config/slack_local.yml`（QA PDF 投稿と明らかな失敗の短文）、`calibration/config/discord_local.yml`（`iterate_tpc_calib` の job 完了テキスト）。それぞれ `*.example.yml` をコピーし `chmod 600`（読込時も 0600 に直す）。品質判断は人が Slack の PDF を見て行う

decode は analyzer の `runmanager/myrun.py <runlist>`（既定 bsub）。`--local` で work サーバ。`./calib.py --local` / iterate の `--local` がそれを渡す。成功判定は [[Decode-and-Runlist#decode-の成功判定]]。

## 較正スクリプトに共通の動き

`run_hodo.py`・`run_dcprm.py`・`run_d5.py` は同じ形で使う（共通の部品は `common.lib.runner`）。

```
run_XXX.py <run...> <mode> [--kaon] [--debug] [--force] [そのスクリプトだけのオプション]
```

- run は複数書ける。1 つずつ順に処理する（`run_hodo.py htof` だけは run をまとめて 1 回 fit する）。途中の run で止まったら、その先の run は処理しない。
- `--kaon` は K（param の suffix `_K`）。無ければ π（`_Pi`）。
- `--debug` は fit と PDF だけで、param を書かない。
- `--force` は入力の確認（[古い decode の検出](Decode-and-Runlist#古い-decode-の検出)）で止めない。
- fit の実行ファイルが 1 つでも無ければ、何も始めずに止まる（`build.sh` でビルドする）。

**param のバックアップ**: param のファイルを書き換える前に、必ず `BACKUP_DIR/param_history/<日付>/<ファイル名>.<時刻>` にコピーする（今は `/group/had/sks/Users/sryuta/backup/param_history/`。`BACKUP_DIR/param/` は param 全体を `rsync --delete` で写す別物なので使わない）。`update_param.py` などテキストの param（`common.lib.param` の `ParamFile`）、`BLC_DRFT` が書く DCDRFT の ROOT、`run_d5.py pos` が書く DCGEO のどれも同じ。

**param のファイルが無い run**: `update_param.py` は、書き先の param（`..._runXXXXX_<S>`）が無ければ、同じ種類の param のうち同じ粒子で run 番号がいちばん近いもの（同じ距離なら小さい run）を写して作る。同じ粒子のものが無ければもう片方の粒子、それも無ければテンプレート。どこから作ったかは警告で出る。fit で書かなかった行（BAC・KVC の決まらなかった行、組の外の検出器など）は、写した元の値になる。

**終わりのコード**（あとで自動化のドライバーが使う）:

| コード | 意味 |
|---|---|
| 0 | 済んだ（収束した、または 1 回で終わる較正で param を書いた） |
| 1 | 止まった（止まったあとは何も書いていない） |
| 2 | param を書いたが、まだ収束していない（decode し直してもう 1 周）。`run_dcprm.py` の resi・reso と `run_d5.py pos` |
| 3 | 基準の外のまま良くならない。何も書かずに止めたので、人が PDF を見る。`run_dcprm.py` の resi・reso と `run_d5.py pos` |

グループや run が複数あって判定が混じったときは 3 > 2 > 0 の順で重いほうを返す（1 つでも「落ち着いた」があれば、ほかを書いていても 3 で止まり、人が見る）。使い方の誤り（引数の間違いなど）は 1。
