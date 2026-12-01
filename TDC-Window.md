# TDC window

Hodoscope・Cherenkov の TDC window を USER param に書く。較正の最初に、テンプレート param で decode した Hodo の ROOT を見て決める。

## 推奨の順

```bash
./calib.py <run> --init [--local]   # Hodo.root が無ければ hodo 0 を create+decode
~/tdcwin.sh <run>                   # または set_tdc_window.py
./calib.py <run>                    # 本較正（create_runlist 連鎖）
```

`--init` は session を作らず、`DATA_DIR/runXXXXX_Hodo.root` の有無だけ見る。あれば「ある」と出して終了。

`./calib.py` 本走（`iterate_hodo_chain`）は **window 未設定ならここで止まる**（UserParam 欠、または主要 `*_TDC` が create_runlist の USER テンプレと同じ）。止まっているあいだは dispatch が `held`。ROOT が無いときは `./calib.py <run> --init` を案内する。書いたら:

```bash
./ops.py decide <run> refit
./ops.py resume <run>    # または ./calib.py <run>
```

連鎖内の suffix `0` bootstrap も残っているが、正規の準備経路は `--init`。

決め方は 2 通りある。どちらも書く先と書く行は同じ。

| ツール | 使う場所 | 向いているとき |
|---|---|---|
| ブラウザ版（`calibration/tdc_window_web/`） | 自分の PC のブラウザ（ssh のトンネル越し） | 普段はこちら。X 転送が要らず、回線が細くても軽い。run を続けて切り替えられる |
| `set_tdc_window.py` | KEKCC 上の matplotlib の窓（X 転送） | X が使える環境で 1 検出器だけ直すとき |

## 先に decode する

```bash
./calib.py 2580 --init              # 推奨（ROOT が無ければ同じことをやる）
# 手でやるとき:
./create_runlist.py --hodo 2580 0
# myrun で decode → SCRATCH_DIR/run02580/run02580_Hodo_0.root（DATA_DIR/run02580_Hodo.root がこれを指す）
```

## ブラウザ版

### 準備（PC ごとに 1 回）

`calibration/tdc_window_web/tdcwin_local.sh` を自分の PC（WSL）に `~/tdcwin.sh` としてコピーし、`chmod +x ~/tdcwin.sh`。ssh の接続先は `~/.ssh/config` の `kek` を使う。

### 起動

```bash
~/tdcwin.sh          # 最初に開く run は一覧の先頭
~/tdcwin.sh 2580     # run 2580 を最初に開く
~/tdcwin.sh --trial  # 本物の UserParam ではなく /group/had/sks/Users/sryuta/tmp/tdc_window_web/ の写しに書く
```

ssh でトンネルを張り、KEKCC 側で `tdcwin_remote.sh` → `tdc_window_web.py` を起動し、準備ができると Windows のブラウザで `http://localhost:8765` が開く（約 10 秒）。Ctrl-C でサーバーとトンネルが止まる。ポートは `TDCWIN_PORT=8790 ~/tdcwin.sh` で変えられる。

### 操作

| 操作 | 意味 |
|---|---|
| 上の欄に run 番号 / 一覧から選ぶ / ◀ ▶ | run を切り替える。候補は `DATA_DIR/runXXXXX_Hodo.root` がある run。一度読んだ run は待たずに出る |
| 検出器のボタン / ← → | 検出器を切り替える（上流から BHT, (T0), BH2, BAC, HTOF, KVC, T1, CVC, SAC3, SFV） |
| 右クリック ×2 | window の両端（カウント 0 の谷でも反応。`set_tdc_window.py` と同じ。コンテキストメニューは出さない） |
| BHT は右クリック ×3 | 3 回目が π/K の境目。π（下側）が緑、K（上側）が紫で塗られる。境目を決めないときはチェックを外す |
| 書く（`w`） | UserParam に書く |
| やり直し（`r`） | 選び直す |
| 左ドラッグ / ダブルクリック | 拡大 / 全体 |

- 灰色が今の window、赤が新しく選んだもの。
- 見ている decode が `_0` でないときは赤字で出る。
- 書いた検出器のボタンには赤枠が付く。
- run を開いたとき `UserParam_runXXXXX` が無ければ `param/USER/example/UserParam_e72_example` からコピーして作り、そのレンジを灰色で出す（`set_tdc_window.py` と同じ）。
- 書く前に、run ごとにその回で 1 回、元の UserParam を `/group/had/sks/Users/sryuta/backup/userparam_tdcwin_<日時>/` にコピーする。

### 通信量

拡大・クリックはブラウザの中だけで済む。通信が起きるのは次の 3 つだけ。

- 最初の plotly.js: gzip で 1.5 MB。ブラウザが 30 日覚える。
- run の切り替え: gzip で 1 run 約 0.5 MB。
- 書き込み: 数十バイト。

## `set_tdc_window.py`（X の窓）

```bash
./calibration/scripts/set_tdc_window.py /group/had/sks/Users/sryuta/JPARC2025E72/run02580_Hodo.root BHT
./calibration/scripts/set_tdc_window.py /group/had/sks/Users/sryuta/JPARC2025E72/run02580_Hodo.root BH2
...
```

| 操作 | 意味 |
|---|---|
| 右クリック ×2 | window の両端 |
| `w` | 最後に選んだ window を書き込む（`<検出器>_TDC  min  max`） |
| `1` | BHT モード: 右クリック ×3（両端 + π/K の境目）。`BHT_TDC`、`BHT_TDC_Pi`、`BHT_TDC_K` を書く |
| `2` | BHT モードを抜ける |

## 共通

- 対応する検出器: BHT, T0, T1, BH2, CVC, HTOF, SAC3, SFV（U と D を重ねて表示）、BAC（和）、KVC（SUM の和）。
- 書き込み先は `param/USER/e72/UserParam_runXXXXX`（粒子 suffix なし。π と K で共通）。なければ `param/USER/example/UserParam_e72_example` からコピーして作る（無ければ `param/USER/UserParam_e72_example`）。ブラウザ版は run 表示時、`set_tdc_window.py` は起動時。どちらのツールも、ファイルにすでにある行だけを書き換える。
- BHT の `_Pi` / `_K` はビーム粒子の窓（以降の段の `Pi` / `K`）を決めるので、π と K の山の間に境目を置く。

## このあと

USER param を作ったら、次の段で `create_runlist.py` を呼び直すと conf の `USER` が `UserParam_runXXXXX` に切り替わる（[[decode と runlist|Decode-and-Runlist]]）。BLC の TDC・TOT・ドリフト時間の window（`BLC1a_TDC` など）もこのファイルにあるが、どちらのツールでも扱わない（テキストで直接編集する）。

## Hodoグループの共有窓を保存する（2026-12-01）

HODO_GROUPのメンバーは、TDC Webでも代表runから設定する。2208–2213のグループでは代表2208を開く。ヒストグラムはグループの結合ROOTを読み、画面に共有設定名と保存対象6 runを表示する。非代表runからの保存は拒否して代表runを案内する。単独runの保存範囲は従来どおりそのrunだけ。

「書く」は選んだ検出器のTDCキーだけを全メンバーへ反映し、各runのほかのUserParam項目を保持する。全ファイルでキーの存在・重複を先に検査し、ファイルごとの共有ロック、原本バックアップ、atomic置換を使う。途中の書込みが失敗した場合は変更分を戻す。--trialでは6 runの試行コピーだけに書き、実UserParamには書かない。

従来はWebが代表runだけを書き換えたため、次のHodo再開時にメンバーとの窓不一致で止まることがあった。この経路を修正し、保存後の既存グループ整合性検査を通ることを回帰テストで確認した。更新されたROOTは再読込みし、不正な範囲・非有限値・非代表run・JSON異常は画面へエラーを返す。保存失敗を成功扱いにしない。

~~~bash
# 自分のPCで、ROOTの準備後:
~/tdcwin.sh 2208
~~~

既に開いているTDC Webサーバーには古いPython処理が残るので、起動し直してから使う。窓の採用後も較正の承認・再実行は手動で行う。新規batchのテンプレート窓を、今回の修正だけで自動採用することはない。

検証は共有保存、他項目保持、書込み前の全件検査、失敗時rollback、試行コピー、単独run、代表結合ROOT、再decode時のキャッシュ更新、実HTTPのエラー応答、保存後のグループ再開整合性を含む関連233件とJavaScript構文検査。実データの窓を試験で変更していない。

## グループ初期設定は代表runのROOTから始める

結合ROOTがまだない場合、TDC Webは完成済みの代表runの初期ROOTを表示できる。画面では「代表runのみ」と明記し、保存対象は引き続きグループ全runとする。結合ROOTができれば通常のグループ表示になる。これは窓設定用の表示であり、共有Hodo fitで全runを合算する要件は変えない。

HODO_GROUPのcaliblistは、代表runの窓がテンプレートのままなら全レーンの起動前に止まる。必要なら代表runの初期ROOTだけを用意して窓設定を案内する。この時点ではHodo fit・DC・D5を始めない。設定後に同じcaliblistを再実行する。既存ROOTがあれば再decodeせず、初期decodeが失敗した場合はその失敗を返す。dry-runは入力や定数を書き換えない。

2208–2213では2026-12-01にユーザーが共有窓を更新し、6 runのTDC値一致とready判定を確認した。窓保存時点では停止を維持し、その後ユーザーの再開承認を受けて--local・手動承認でdecodeから再開した。窓保存だけで較正を自動再開しない。
