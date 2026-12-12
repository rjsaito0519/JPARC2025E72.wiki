# DC の較正（`run_dcprm.py`）

BcIn（BLC1a/b）と BcOut（BLC2a/b）をそれぞれ単体で較正する。

```
run_dcprm.py <run...> {t0,drift,resi,reso} [--bcin|--bcout|--all] [--kaon] [--separate] [--debug] [--force]
```

`--bcout` が既定。入力は `DATA_DIR/runXXXXX_BcIn.root` / `runXXXXX_BcOut.root`。`--debug` は fit と PDF だけで param を書かない。run を複数書くと 1 つずつ処理する。drift の前にも DCDRFT の ROOT をバックアップする。共通の動きは [Setup](Setup#較正スクリプトに共通の動き)。

粒子は 1 種類に決めて、以降の D5 まで同じ窓で通す（ほかの粒子は BLC を通る時刻が違い、残差がずれる）。p̄ ビームの run では K の窓（suffix `K_...`、`--kaon`）を使う。

## 順番

BcIn と BcOut それぞれについて:

```bash
# 1. TDC の t0
./create_runlist.py --bcin 2580 K_tdc       # → myrun で decode
./run_dcprm.py 2580 t0 --bcin --kaon
# 2. ドリフト関数（x-t）
./create_runlist.py --bcin 2580 K_drift     # → myrun で decode
./run_dcprm.py 2580 drift --bcin --kaon
# 3. 面ごとの位置（Ofs）: 収束するまで decode と resi を繰り返す
./create_runlist.py --bcin 2580 K_resi      # → myrun で decode（最終段: DECODE_DIR へ）
./run_dcprm.py 2580 resi --bcin --kaon
# 4. 分解能（Res）: decode と reso を繰り返す
./run_dcprm.py 2580 reso --bcin --kaon
```

| mode | 実行ファイル | 決めるもの | 更新する param |
|---|---|---|---|
| `t0` | `BLC_TDC` | 各面の TDC の t0（立ち上がりを Erfc で fit） | `param/DCTDC/e72/DCTdcParam_runXXXXX_<S>` |
| `drift` | `BLC_DRFT` | ドリフト関数 | `param/DCDRFT/e72/DCDriftParam_runXXXXX_<S>.root`（実行ファイルが直接書く） |
| `resi` | `BLC_residual` | 各面の残差の中心 → DCGEO の Ofs に**足す** | `param/DCGEO/e72/DCGeomParam_runXXXXX_<S>` |
| `reso` | `BLC_pull` | exclusive な pull の幅 p → グループ内の Res を共通の `p × 平均(Res)` にする | 同上（Res 列） |

## 1 chamber チェーンと resi/reso 反復

1 run・1 chamber の全段階ラッパ: `calibration/scripts/iterate_dc_chamber.py <run> [--bcin|--bcout]`。**段ごとに `create_runlist`**（`{Pi|K}_tdc` → t0、`_drift` → drift、`_resi` → resi/reso 反復）→ decode → fit。resi / reso だけなら同ディレクトリの `iterate_dc_resi.py` / `iterate_dc_reso.py`（runlist は呼び出し側で用意。[[Calibration-Automation]]）。dispatch の step 名は `dc_chamber`（全段階）と `dc_resi`（resi のみ）。日常起動は `./calib.py`（手で create_runlist してから、ではない）。

- `resi` はいまの Ofs への相対的な補正なので、**更新したら必ず decode し直してから**次の `resi` をする（古い ROOT で 2 回かけると二重になる。[[古い decode の検出|Decode-and-Runlist]] が止める）。
- `reso` は exclusive な残差（その面を抜いて fit）の pull を使う。analyzer の `UserBcInTracking.cc` / `UserBcOutTracking.cc` の `#define FillPullExclusive 1` で埋まるヒストを読む。
- `reso` の Res の束ね方: 既定は a と b で 1 つの Res、`--separate` で a・b 別、`--all` で BLC1 と BLC2 をまとめて 1 つ（`--all --separate` で 4 グループ）。chamber チェーンは `--separate` のみ透過（`--all` は使わない）。

## 収束の判定（resi・reso）

測るたびに、グループ（resi は BLC1・BLC2、reso は Res のグループ）ごとに次のどれかに決める。

| 判定 | 条件 | param | 終わりのコード |
|---|---|---|---|
| 収束 | resi: BcIn（BLC1）・BcOut（BLC2）とも全部の面で \|補正\| < 5 µm。reso: \|p − 1\| < 0.05 | 書かない | 0 |
| 落ち着いた | 基準の外のまま、3 回続けて測って良くならない（resi: 補正の最大が前の回の 0.8 倍より小さくならない。reso: p の変化が 0.01 未満）が 2 回続く | 書かない | 3（人が PDF を見る） |
| それ以外 | | 書く | 2（decode し直してもう 1 周） |

- `dc_ch_resi` は、収束範囲内に入っても最初の3回はOfsを書き、毎回decodeし直す。3回の更新後にもう一度測り、基準内なら書かずに終わる。D5位置補正を書いた後のBLC1 residual反復にも同じ最低3回の書き込みを適用し、その後の測定で収束を確認してから次のD5位置測定へ進む。直接の `run_dcprm.py ... resi` と全段階の `dc_chamber` はこの最低回数の対象外。
- グループや run が複数あるときは一番重いもの（3 > 2 > 0）。「落ち着いた」グループがあれば、ほかのグループを書いていても 3（書いた分は param に入っている）。
- fit の出力（`results/root/runXXXXX/runXXXXX_BLC<1|2>_<TDC|residual|pull>_<S>.root`）が無い、または入力の decode より古いときは、何も書かずに止まる（1）。fit し直す。
- 周回の記録: `results/calib/runXXXXX/dc_<BLC1|BLC2|ALL>_<resi|reso>_<K|Pi>.txt`（1 行 1 回: 時刻、グループ、測った値、判定）。「良くならない」は、最後に収束した回より後の回で数える。原因を直して数え直したいときは、このファイルを消す。
- `--debug` では `update_param.py` を呼ばないので、記録も判定もしない。

## 出力

| 何 | 場所 |
|---|---|
| fit の PDF | `results/img/runXXXXX/`（例: `run02580_BLC1_TDC_K.pdf`。BcIn が BLC1、BcOut が BLC2） |
| fit の結果（`update_param.py` が読む） | `results/root/runXXXXX/` |

`run_dcprm` 成功後、fit 開始時 hash から**書き換わった** chamber QA PDF だけを Slack の run スレッドへ投稿する（連結はしない。未更新なら投稿しない。送信失敗時はCHECKで停止する。auto実行のPDF説明は「承認操作不要」とし、承認待ちを案内しない）。成功分は `qa_manifests/<exec_id>/` へ seal し、fit 入力 / 更新後の parameter sha を manifest に残す。`EXIT_CHECK` のときはスレッドへ短文。設定は [[Hodoscope-Calibration]] と同じ `slack_local.yml`。再送: `calibration/scripts/post_dc_qa_slack.py <run> {t0|drift|resi|reso} (--pdf PATH | --manifest PATH) [--bcout|--bcin|--all] [--kaon] [--dry-run]`（`--manifest` は seal パスの sha・run/mode/particle 一致を要求）。

## このあと

BcIn・BcOut の単体較正のあと、D5 転送行列を通して BLC1 の位置を BLC2 に合わせる → [[D5]]。


## 初回DCGEOと反復入力の一致

BcIn/BcOutの `create_runlist` は、run別DCGEOが無ければexampleから一度だけ作成して、そのrun別ファイルをconfに指定する。以後のresidual（Ofsへの加算）・resolution（Resの更新）とdecodeが同じDCGEOを使う。並列laneによる初期作成はパラメータの共有ロック下で行い、既存ファイルを上書きしない。明示的な `--ref` は従来どおり参照runを使用する。

古いconfがDCGEOのexampleを参照したまま反復した場合、run別ファイルへ補正を書いてもdecodeに反映されず、同じ補正が繰り返される。原因を直して再試行する際は、現在のパラメータ・状態・履歴を退避し、runlist/confを再生成する。改善停止の履歴は退避してから数え直す。CHECKを単にcontinueして次へ進めない。

residual採用時は入力ROOTの各面のヒスト範囲も確認する。非有限値、0以下の幅、ヒスト範囲外の中心、ヒスト全幅より大きい幅はCHECKとし、Ofsへ書かない。入力ヒストが確認できない場合も止める。Fit中心が範囲外へ飛んだ結果が有限値であるだけで採用されることを防ぐ。収束閾値はBcIn（BLC1）・BcOut（BLC2）とも5 µm。

## residualのFit失敗を更新に使わない

2026-11-19より、2段のGaussian Fitの戻り値を検査し、各plane/sideの結果をROOT treeの `residual_fit_status` に保存する。主Fitが成功したstatus 0/4000のみを許可し、空ヒスト・無効な範囲・非有限値・非正の幅・自由度不足も無効とする。失敗時のmean/sigmaはNaNとし、Pythonは有限の値が残っていても失敗statusなら全体をCHECKとしてOfs更新を止める。古いROOTにstatusが無い場合は従来のfinite・幅・ヒスト範囲検査を使う。

正常なFitの手順、U1a相対補正、収束基準は変更しない。固定seedの20万件Gaussianでは修正前後のmean/sigma/errorが完全一致し、呼出し回数制限でstatus=4を発生させた場合は有限の失敗値を採用しないことを確認した。

## 独立比較による追加X-T補正（2026-11-19）

run2520 PiのBcOutでは、通常較正後に残るdrift length依存を私有環境で調べ、BLC2のwire半面graphだけを追加補正する候補を検証した。通常の較正チェーンに新しい必須段は増やしていない。run2491 Kでは改善が採用基準に届かず、従来mapを維持する。

追加補正の根拠と比較図は、analyzer `docs/beam/report/d5_calibration/d5_calibration.pdf` の第2.4節、候補順位の全件比較とBLC1/BLC2の対照は第2.5節、追加依頼run2504の検証は第2.6節。較正手順と飛跡選択の関係は第2.7節（図解）から読める。全体の流れ、実測hitの表示、維持する処理と検討中の処理を分けて説明している。入力・候補選択・独立評価・hashと退避先はサーバーの `/group/had/sks/Users/sryuta/tmp/bcout_xt_study_20261119/` にある。最終判断は同ディレクトリの `final_review.json`。現状はtrack候補比較の不安定性が見つかったため不採用で、本番mapとROOTは従来値のまま維持している。共有analyzerの修正・全件再評価後に再検討する。

通常の `drift` を再実行すると、`BLC_DRFT` が累積時間分布から作ったmapでDCDRFTを上書きする。この追加補正を自動で保持・再適用する動作はない。再採用する場合は、新しいmapと入力で独立比較をやり直す。DCDRFTを変えた後はBcOutとD5を再decodeし、残差とpullを確認する。今回のstudyではDCGEOとDCTDCを変えていない。将来反映する際の再較正は、再decode後のQAで判断する。

## residual の最低更新回数と収束閾値（2026-11-24）

ユーザー判断を受け、`dc_ch_resi` は最低3回、補正を書いてからdecodeし直す。1回目から閾値内でも収束にせず、3回の書き込みを終えた後に行う測定で収束を判定する。`dc_ch_resi` とD5内部のBLC1 residual fitには段階名と周回番号を環境経由で渡し、それぞれの反復に適用する。無効fitや入力異常は従来どおり更新せず、CHECKで止める。

収束閾値はBcIn（BLC1）・BcOut（BLC2）とも5 µmとする。従来の改善率0.8、停滞判定、最大反復数は変えていない。5 µmはユーザーが選んだ判定値であり、物理的な残差の改善を保証するものではない。実データで使う際はQA PDFを確認する。

実装は `calibration/scripts/calib_convergence.py` と `iterate_dc_resi.py`、`iterate_dc_chamber.py`、`update_param.py`。更新後のdecode・fitを繰り返すため、最低3回のOfs書き込みには最低4回のresidual fitが必要になる。既に `dc_ch_resi` を通過したレーンへこの新規則を遡及適用するかは、再開前に個別に判断する。D5内部のBLC1 residualは位置補正後に実行するため、最低3回のOfs書き込みを毎回適用する。

## 承認後に定数・ROOTが変わった場合の最終QA再確認（2026-12-01）

BcIn/BcOutの承認済み記録があっても、その後のD5位置合わせなどで現在のDCGEOやROOTが最終QAと一致しなくなることがある。サマリーの版違い表示を承認フラグだけで消さず、現在の定数によるdecodeと最終QAを作り直して確認する。

~~~bash
python3 calibration/scripts/ops.py refresh-qa 2177 --lane bcin --local
~~~

対象は、保存済み計画の最後が dc_reso で、処理完了済みのBcIn/BcOutレーン。親sessionは auto: false が必要。実行直前と状態ロック取得後に現在のQA subjectを照合し、他レーンやcoordinatorが実行中・保留中なら開始しない。--subject-sha を指定すると指定版との一致も要求する。--dry は設定・承認・状態を変更しない。

元のレーン状態・承認とsession YAMLを lanes/<lane>/rewind_history/ に退避し、最後の dc_reso だけを未完了に戻す。runlist/confを再生成し、現在の定数でdecodeした後、既存の run_dcprm.py ... reso --qa-only でpull QAを作成する。Ofs・Res・DCTDC・DCDRFTを書き換える反復は行わない。従来の通常較正の挙動は変えない。

QAのみという設定はレーンsessionと状態の計画に保存する。停止後のresumeや手直しによる再実行でも、この設定を引き継ぐ。設定・状態の更新失敗時は元の承認と設定を復元する。古いSlack操作を失効させ、新しいPDFをseal・送信したうえで最終承認を待つ。CLIを実行しただけで再承認はしない。Slack上でも「最終QAの再確認（定数更新なし）」「確認対象」と表示する。

再確認の完了は、終了コードだけで判断しない。現在のROOT・定数とQA manifestが一致すること、seal済みPDFとSlack送信記録のshaが一致すること、未解決のmissing/unverified/チャンネルフラグがないことを確認する。最終承認前はサマリーも承認待ちであり、全完了にはしない。

実装の回帰テストは tests/test_dc_qa_refresh.py と既存の承認再開・DC/D5検査・共有ロック・前提条件・承認対象・サマリー関連テストを合わせて177件成功。状態の書き込み失敗からの復元、古いsubjectの拒否、他レーン実行中の拒否、QA時にparameter更新を呼ばないこと、通常の分解能反復が変わらないことを含む。実行記録と退避はサーバーの /group/had/sks/Users/sryuta/tmp/calib_bcin_refresh_20261201/ に保存する。

### 全体計画におけるchamber QAの照合

BcIn/BcOut/D5を含む全体計画は、引き続きDCGEO全体のhashを承認対象に保持する。一方、各chamberのQAと現在定数の一致検査では、schema 1のchamber指紋がmanifestにあれば、当該chamberの現在行数・shaと照合する。BcInだけをD5で変更した結果、BcOut QAまで全ファイル差分で不一致になる誤検知を修正した。

D5 QAは従来どおりDCGEO全体と照合する。chamber指紋の無い古いmanifestは全ファイル比較を維持し、対象chamberの変更・行数不一致・指紋欠落・ROOT版違いも引き続き拒否する。実データの2177–2180で、既存のHodo・BcOut・D5承認対象hashが変わらないことを確認した。2177の誤ったBcOut警告は解消し、まだ作り直していないBcInのROOT差分は隠さない。

### 2177・2179・2180の再確認結果（2026-12-01）

3 runを --local で順番に最終QAだけ再生成し、各5ページのpull PDFをsealしてSlackへ送信した。BcInのpull幅は2177が0.9871、2179が0.9958、2180が0.9967で、各runの全16面とa/b集約Fitが正常終了した。Resなどの定数更新を行った結果ではなく、現在定数による再decodeとQAの測定値である。

| run | QA結果ID | 最終subject | 状態 |
|---|---|---|---|
| 2177 | 20261130T204351Z_0ad5e8e9 | f8a496b309f8df1d | Slack最終承認待ち |
| 2179 | 20261130T205546Z_c4dda612 | 03c7abaefe483d11 | Slack最終承認待ち |
| 2180 | 20261130T210740Z_0553c4fd | f2fa1e4030b038d9 | Slack最終承認待ち |

2026-12-01 06:13 JSTの独立確認で、3 runともmissing/unverified/未解決チャンネルフラグなし、PDF sha・入力ROOT・現在定数の一致と承認操作の送信記録を確認した。開始前の較正定数18ファイルと、対象外レーンの状態は全て不変。BcIn 2178は元の承認とROOTを維持している。

元表2件の取得成功後、実サマリーシート4行を現在の状態と照合して差分なし、誤警告なしを確認した。2177・2179・2180は「最終確認待ち」、2178は承認済み。他のHodo・BcOut・D5承認も維持している。手動承認は代行していない。

最終記録はサーバーの案件ディレクトリ内の final_audit.json と final_sheet_check.json。元表取得が一度失敗した時点の監査も final_audit_source_fetch_failure.json に残した。復旧キューと監視は処理を終え、常駐の更新処理は残していない。ソース修正・既存機能・サマリー・再試行を合わせた最終テストは184件成功。

## 短時間runへ承認済みのDC・D5値を参照させる（2026-12-01）

run2209は測定1分45秒で、直前のrun2208（19分33秒）と元表のビーム・trigger条件が同じである。ユーザー指定により2209のBcIn/BcOut/D5を独立にfitせず、2208で決めて承認した値を参照する。Hodoは2208–2213の6 run合算に2209も含め、代表2208の共有値を使う。

参照予定と参照設定の準備は、次の専用コマンドで区別する。

~~~bash
python3 calibration/scripts/prepare_calib_reference.py 2209 --source 2208 --kaon --momentum 0.735 --plan-only
# 2208のBcIn/BcOut/D5の手動承認と現在QAの一致を確認した後:
python3 calibration/scripts/prepare_calib_reference.py 2209 --source 2208 --kaon --momentum 0.735
~~~

参照元が未承認、QA/ROOT/定数が承認と不一致、未解決フラグあり、実行中・保留中レーンありの場合は準備しない。参照先に独立した較正レーンがある場合も置き換えない。予定を作っただけではconfを生成しないため、未完成の2208からテンプレートへ代替して進むことはない。

準備時はBcIn/BcOut/D5の通常runlistを --ref 2208 で作り、各confのDCTDC/DCDRFT/DCGEOが実際に2208のファイルを指すことを検査する。D5転送行列は2208から2209専用ファイルへコピーし、生成後も内容が同一であることを検査する。既存の2209行列が異なる場合は上書きしない。参照元の定数や承認を変更する処理、2209をfitする処理、2209の承認記録を捏造する処理はない。

予定・準備記録は results/calib/run02209/calibration_reference.json。承認対象のpin、実際のconf/runlist/USER/定数/行列のhashを保持し、準備前後で入力を再照合する。読み取り時も現在の参照元承認と設定の結びつきを確認し、設定の欠落や変更を承認済み扱いにしない。生成したconfを後から --ref なしで置き換えた場合も再照合が必要になる。

Run Ledgerは「参照元の承認・設定待ち」「承認済み値を参照（run02208）」「参照値の版不一致・要確認」を区別し、完了記録にも「参照値使用」と残す。参照先で独立に較正した結果とは表示を分ける。対応する実レーンがある場合は、そのレーン状態を優先する。詳細は [[Run-Ledger]]。

## 初回driftファイルの片側欠落と空入力の検出（2026-12-01）

BcIn/BcOutでrun専用DCDRFTがないとき、初回decodeは両chamberを含むexampleを読んでいたが、最初のdrift更新が片側だけの新規ROOTを作る経路があった。後続decodeはこの不完全なrun専用ROOTを優先し、他方のdrift hitが空になる。2212ではraw TDCに十分なhitがありながらBcOutの全粒子DriftTimeが空で、専用DCDRFTにはBLC1の48 graphのみ存在した。Hodoの窓設定とは別の初期化バグである。

create_runlistは最初のDC decode前に両chamberを含むexampleをrun専用DCDRFTへコピーし、同じファイルをdecode・更新に使う。既存ファイルと明示的な--refは上書きしない。過去に片側だけになったファイルを、この初期化処理が勝手に置き換えることもない。

BLC_DRFTは全48 graphの点数・有限性・時間順序・単調性を検査してから定数ファイルを開く。空または無効な面があればrc=3、定数不変のCHECKとし、利用できるPDFを閉じて残す。Slackには「入力不正・定数未更新」と示し、Continueでは進めない。窓・入力補正の原因を直し、decodeからRefitする。QAの再送だけで解除できない。

隔離したC++試験で、正常入力と片側wire半面の低統計fallbackは旧版とgraph座標が完全一致した。空入力と一部空面では定数ファイルのbyte不変、rc=3、PDF生成を確認した。通常の較正方法を変更する修正ではない。関連Python回帰テストと本番CMakeビルドも実施した。

既存の2208・2211・2212・2213は、ユーザーの再開承認後に原本hashを再確認・退避し、既存48 graphを保持したまま欠けた48 graphだけをexampleから補った。既存graphの全座標一致、復旧後の96 graphとファイルhashを照合した。5 runのDC 10レーンは通常のops.py rewindで最初のdc_t0へ戻し、新しい実行タグでdecodeから再開した。停止中の成功rcだけを見てdriftの次へ進めない。Hodoも共有窓による6 runのdecodeから再開し、承認は手動のままとする。原本・復旧記録・起動記録はサーバーのcalib_2208_2213_20261201/window_preflight_recovery案件内に保存する。

停止済みのDCと未開始のD5が混在すると、通常のcaliblist再実行は未開始レーンの追加を選ぶ場合があり、停止レーン自体を自動再開しない。今回も最初のランチャーはdecodeを始めず終了した。停止レーンはops.py resumeで明示的に再開し、D5だけを既存の承認待機処理へ追加した。動作確認ではHodo/DCの11 workerの実行状態だけでなく、分割decodeの完了件数が実際に増えること、D5の5待機処理、Slackボットと監視プロセスの生存も照合した。--forceや状態ファイルの直接書換えで回避しない。

### 手動承認中もD5の待機を維持する

外部DCレーンを待つD5では、手動モードの途中確認heldをエラー終了にしない。また、Proceed/Refitの決定は一度stoppedとして保存され、gate workerが後からrunningへ戻す。この短い移行状態も、明示的な停止と区別して待機する。どちらの場合もDCの両レーンが実際に承認されるまでD5へ進まない。failed、明示的なStop、停止要求、autoモードでのheldは引き続き進行を止める。承認処理を代行する変更ではない。

これらの状態遷移と停止の優先、既存の較正・QA・共有窓・参照処理を合わせた314件の回帰テストが成功した。通常の分割decode開始と進捗増加、T0 QA PDF送信、ユーザーのProceed後のdrift開始を実運転で確認した。2212のBcOutは、以前0だったdrift hitが今回のdecodeではBLC2a plane0のKで742,155件となり、片側DCDRFT欠落による空入力の解消も確認できた。


## drift出力のrun照合と原本保護（2026-12-13）

`run_dcprm.py RUN drift` は、指定したrunと入力ROOTの `run_number` の一致をBLC_DRFT側でも確認する。不一致はQAやparameterの出力前に停止し、`--force` でも回避しない。別runへの誤ったsymlink等を修正してから再試行する。

DCDRFTは同じディレクトリの一時ファイルで更新する。既存ROOTがあればコピーから開始し、開けない既存ファイルをRECREATEで上書きしない。Write・close・再open後の更新graphと既存keyを確認してから、既存の較正ロック内でatomic renameする。更新中の失敗では元ファイルと反対chamberのmapを保持する。失敗を解消するために元ファイルを削除せず、入力と書き込み先の状態を確認する。

対応する実行バイナリも必要であり、更新時は通常のCMake/build.sh経由でBLC_DRFT targetだけをビルドする。共有bin全体のcleanや、無関係なHodo workerの再起動は行わない。
