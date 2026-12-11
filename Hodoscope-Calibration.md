# Hodoscope の較正（`run_hodo.py`）

## 較正Webの読み込み（2026-12-11）

run一覧は取得するたびにグループ設定を読み直し、同じ取得処理内での重複読み込みを省きます。結果ファイルの一覧も一度だけ取得します。入力ROOTが無いグループや重複した代表runの検査は維持します。

PlotlyのJavaScriptは内容に応じたURLでブラウザに保存します。Webを更新・再起動してライブラリが変わると新しいURLを使うため、通常のページ再読み込みで新しい版を取得できます。HTML、較正状態、操作結果は引き続き保存キャッシュの対象外です。PC側calib.shの更新は不要です。

実データ681件で一覧の内容が一致し、サーバー内計測は修正前13.9秒、修正後は初回2.2秒・再取得0.22秒でした。通信・ブラウザ描画時間を含む値ではありません。Hodo/BLC Webを含む関連126テストを確認しました。調査・反映記録はサーバーの /group/had/sks/Users/sryuta/tmp/calib_web_loading_impl_20261211/ にあります。

## BHT PHCの曲線に沿ったprofile反復（2026-12-10）

BHTのみ、従来の固定時間窓で初期fitを行った後、直前の曲線に沿った帯からprofileを作り直します。内側の反復は同じ入力ヒストグラム上で最大5回です。PHC定数を適用して再decodeする従来のラウンドとは別で、BH2・T1のfit、補正関数とパラメータ形式、Slack承認は変わりません。

各応答binの独立したピーク位置を最初に固定して比較します。帯の基本半幅は1.2 nsで、検出したピークを含めるため必要なら最大2.5 nsまで広げます。単に曲線が動かなくなっただけでは採用しません。ピークとの重み付きRMSの改善が0.01 ns以上かつ初期値の5%以上になる候補から、最もよいものを選びます。最後の反復を無条件に選ぶことはありません。

最低条件は、profileに使える応答binが6点、各binの有効統計30、fitに使う統計300、従来窓内の参照統計に対する有効binの被覆率80%です。これは選択帯に残るhitの比率ではなく、有効な応答binが参照統計をどこまで覆うかです。独立ピークの背景超過は5σ以上を要求し、fitの正常終了・共分散・自由度も確認します。これらは今回のstudyで使った初期設定で、全runでの最適値を保証するものではありません。

明瞭なピークがない、統計不足、fit失敗、改善が小さい場合は従来fitの結果をそのまま使い、QAに理由を出します。途中で使える候補を得た場合は、その後の失敗で捨てずに改善条件を満たす最良候補を使います。TH2の度数と誤差からprofileの統計を再構成し、bin度数を1個の重み付きeventとして扱いません。

QAの上部にチャンネル、選択方式、採用反復/試行回数、ピークとのRMS、帯幅と統計を示し、図には選択したprofileを実際に作った帯を点線で表示します。既存のROOT `tree` は同じ枝を保ち、別の `profile_diagnostics` treeに方式・理由・統計を保存します。

直接比較する場合は、コンパイル済みの `bin/BHT_PHC INPUT.root K --legacy-profile --output-base /private/test/output` で従来方式を指定できます。`--legacy-profile` を外すと新方式です。`--output-base` を省略すると通常の出力先になるため、studyは必ず専用先を指定してください。Allヒストグラムを選ぶ既存の環境設定もそのまま利用できます。

保存済みrun2276のraw BHT分布126側で、38側が曲線帯、88側が従来結果となり、従来結果を選んだ側の既存出力枝は全値一致しました。15Dのピークと曲線のRMSは0.237→0.044 nsでした。これは同じraw分布に対するfitの検証で、再decode後のBTOF幅の改善率ではありません。内側のRMSは最終採用スコアの代わりになりません。最終BTOFの幅・中心・裾・入力一致は従来のPHCラウンド評価と承認で確認します。詳細な再現手順は `tests/bht_phc_profile/README.md` にあります。


### 中心ピークと更新前の値を重視する運用（2026-11-18）

完全なfitを全chへ要求せず、中心ピークの細さ・位置と、同じ生hitを確実に比較できていることを優先する。新しいPHC seriesでは、最初の更新前にパラメータ・評価・入力整合性をround 0として退避し、それも採用候補にする。悪い途中値からも反復は続け、最後に保存候補を復元する。改善が確認できない場合は「更新前の値を維持」と表示し、新しいfitを採用した表示とは分ける。

- 幅1%以上の改善、または幅の悪化2%以内で|中心|が0.05 ns以上改善する候補を更新前と比較する。該当候補がなければ更新前を復元する。幅は既存histの全組合せTOFのhalf68で、Gaussian sigmaや正式な有意差判定ではない。
- 生hit・未補正時刻・ADC値の署名、全fill数、ADC領域の件数、HDPRM/USER等の固定設定は一致必須。新しいNaN/Inf、欠損hist、明らかな母集団変更は自動採用しない。
- 小さな裾・TOF軸外変化は0.1 percentage point相当から注記し、0.5 percentage pointを超える増加は採用から外す。裾と軸外で分母・意味は異なり、軸外は全fillに対する割合。疎なchの軸外移動は全体への件数寄与も使って判定する。histを消して比較対象から外す処理ではない。
- |中心|が更新前等から離れる許容はmax(0.05 ns,3×half68/√Nevent)。いずれも今回の実用的な運用基準で、物理の解析cut・検出器分解能の保証・正式な信頼区間ではない。
- 副検出器も流出・裾・入力整合性を監視する。初回から少数hitが全て軸外にあるhistも、件数があれば母集団へ残す。通常binが空になったことだけで生hit損失とは判定しない。

Slackの採用後QAに、採った候補の検出器別の中心・幅・裾と、小さな変化の注記を表示する。更新前維持の場合は、再decodeのQAであることと、再fit曲線は診断用で適用係数ではないことを明記する。手動で保存済みの更新前を選ぶ場合は、新seriesの初期snapshotがあるときだけ `--only hdphc-adopt --adopt 0 --local` を使える。

最良値が更新前のままでも、通常どおり数回更新して探索したうえで戻す。改善なしの回数には比較対象外の更新も含め、不要な反復を延々と続けない。初回のPHCが途中で失敗して再試行するときは、最初に退避した値へ戻し、途中値でround 0を上書きしない。明示的なrestartは別seriesとして扱う。復元処理は校正値を書き換える前に採用後検証をpendingにし、途中失敗を以前の検証済み表示で隠さない。

各回のfit前にも固定設定・生hit/ADCを再照合し、入力が変わっていれば次の更新を始めずCHECKにする。ROOTに設定macroがない途中eventからのdecodeでは、実際のrunlist/confが指定したファイルを照合に使う。推測した近隣runの設定は使わない。既存v1/v2 journalの続行・採用は、それぞれの旧方式を保持する。上記は新seriesのversion 3。既存の完了runを今回の実装だけで自動再較正することはない。

### 粒子選別の事前確認とrun2514

`calibration/config/beam_pid_requirements.yml` に、運用者が指定したrun/粒子ごとのBAC条件を明示する。明示的なPID条件が必要なrunにのみ使用する。2514については共通PID変更の依頼を取消し、下記のAll入力へ切り替えるため、このBAC veto要件は撤回した。ROOTのbeam_flagと生BAC TDCを、実際のUSERのBAC_TDC窓で照合する。PIDや時間窓をこの設定から書き換えず、運動量やrun番号から選別を自動推測しない。

指定と合わない場合はADC/T0/PHC fit前でCHECKにする。古いQAをその停止の判断資料として貼り直さない。現行2514 ROOTではPiタグ6,249 event全てがBAC hitありで、veto指定と矛盾することを検出した。これは旧Piタグを入力とした診断結果。現在の2514は、analyzerの共通PIDを変更せず既存Allヒストを読み、HDPRM→T0→PHCを新seriesで実行する。myanalysisはanalyzerのPIDを自動修正しない。

### 検証結果と今回の範囲

私有係数の17ケースでは、10ケースが更新を採用、6ケースが更新前を維持し、当時2514はPID不整合で除外した（現在はrun別All入力で対応）。2514以外16ケースすべてでsnapshot復元後の実native decodeが保存評価と一致した。旧「要確認5 run」は、2491/2494/2527が更新前維持、2504/2509が小さな裾変化を明記して更新採用となった。2512は更新前維持により不要な中心移動を避けた。

さらに2491/2504/2512/2520/2527の5 runで、候補選択に使っていない後続20k rawを確認した。全5ケースで同じpair集合・新しい非有限値なし・品質ガード通過。2520はhalf68 0.253→0.214 ns、中心+0.450→−0.003 ns。古いADC/T0/PHCは以前の較正に由来するため、全段階を完全独立に学習した試験ではない。

正本 `/group/had/sks/Users/sryuta/tmp/beam_batch_uniquebht_20261117/phc_completion_20261118/`。物理的な数値・比較PDFはanalyzer `docs/hodo/report/uniquebht_mixing_check_20261117/low_statistics_study_20261118.md` と `robust_phc_completion_20261118.pdf`。本番の較正値はこの私有試験から一括変更していない。

HTOF用の共有補正、HTOFの絶対time0に関わるbackup issue30、KVC NPE背景は後続TODOとして今回の完成条件から分離する。BH2の今回の基準固定は、BHT/BH2のPHC反復で共通時刻が二重に動かないためのもので、HTOF絶対time0の解決を主張しない。


### PHC候補の全体TOF評価 v2（2026-11-18）

新しく開始するPHC seriesは、低統計chの幅を同じ重みで中央値化する代わりに、初回評価で有効だったsegmentの既存U側TH2を合算した全体TOFを使う。主指標はBHTのhalf68（q84−q16の半分）、FTOFではBHT/CVCそれぞれのhalf68の平均。BH2は同じpairの二重加算を避けて主スコアへ足さず、品質の照合対象には残す。hist/branch名・既存USER窓・BH2の複数hitの扱いは変更しない。

- 初回更新前に、event・未補正時刻・hit segmentのsignature、全fill数、ADC軸外数、補正時刻の非有限hitを保存する。全ラウンドで同じ生hit・未補正時刻・fill数を要求し、新しいNaN/Infは1件でも自動採用から外す。回復した別hitで相殺しない。
- 比較するsegmentを固定し、欠損・空になったsegmentを黙って除外しない。初回から評価不能だった副検出器は「評価に使えるデータなし」と記録し、hit整合性の検査は残す。主検出器が評価不能なら自動採用しない。
- TOF軸外への増加は各hist・検出器合計で最大1 fillまたは全fillの0.1%まで。ADC領域の件数は不変とする。小さな移動を許しても、生hitの消失を許す意味にはならない。
- 中心・裾・TOF軸外は、最初の更新後だけでなく更新前の分布とも照合する。|TOF|>1.5 nsの裾増加は最大1 fill相当または0.1 percentage pointまで。|中心|の増加はmax(0.02 ns, 3×half68/√Nevent)まで。これは暫定的で保守的な運用基準であり、正式な信頼区間・物理の採用cutではない。
- quantileと裾は既存のTOF bin内を一様として補間する。under/overflowを残し、ADCの全binを合算する。独立eventへ重みを揃えたunbinned studyの数値と同じではない。Slackとsummaryに中心・幅・裾、許容内の軸外移動、除外理由を表示する。

既存のversion 1 journalをresume/採用する場合は旧スコアを保持する。同じseriesの途中で指標や許容値を変えない。v2を使うには新しいseriesを開始する。手動のround番号指定には品質警告を出す。autoで採用できる候補が一つもない場合、QAを作ってCHECKへ止まり、完了・採用済みとは表示しない。これはユーザー承認の省略とは別の品質保護で、他runへ不正な値を採用する処理ではない。

17ケース（従来のbeam16 run＋CVC/FTOF2589）で、私有パラメータによる4回のnative反復を実行。新PHCのfit用20k rawと次の評価用20k rawを分けた。元のADC/T0/既存PHCは以前の較正に由来し、全較正を完全独立に学習した試験ではない。更新前との保護を含めると2491/2494/2504/2509/2527は裾等の変化で要確認。2514は旧PiタグのBAC陽性条件が低運動量π専用runの意図に合わず、この試験から除外した。現在は共通PIDを変更せず、myanalysisのAll入力でHDPRM→T0→PHCをやり直す方針。今回の検証結果を本番runの較正値へ一括コピーしない。

再現資料: `/group/had/sks/Users/sryuta/tmp/beam_batch_uniquebht_20261117/phc_closed_loop_20261118/`。物理的な結論・比較図はanalyzer `docs/hodo/report/uniquebht_mixing_check_20261117/low_statistics_study_20261118.md` と `closed_loop_validation_20261118.pdf`。旧節の「未実装」「採用指標を変えない」は当時の記録であり、このv2と共有fallbackの実装前を指す。


## 現状と残件（2026-11-18 最終確認）

11/17開始のbeam-table 16 runは、2491/2502のD5だけ再開した分を含め、Hodo/BcOut/BcIn/D5の全64 laneがdone/rc0。PHC採用後の再decode照合も全16 runで一致した。計算の完了と全chの品質保証は区別する。

UNIQUEBHTは673e713で実装済み。Git既定0、ユーザーのローカル試用1を維持する。同segment内の成立hitが1個の場合だけをPHCに使い、BH2の選別・組合せ・重みは変えない。下方の「未実装」「再fit未検証」は当時の記録で、現在の実装状態・評価は本節を優先する。

2026-11-18追記：**BHT・BH2・CVCの共有PHC fallbackを正式な更新経路へ実装済み**。正常な個別fitをsideごとに使い、使えないsideだけ既存ROOTの生時刻ヒストグラムから共通shapeとch別offsetを求める。係数の算術平均はこれら3検出器では使わない。共有fitが成立しない場合は従来値を残して未解決と表示する。T1/HTOFの更新方式は従来のまま。

同時更新では、両sideの共有元として使えるBH2のうち統計が最も多いsegmentを基準に選び、1 MIPでの平均補正量を更新前に固定する。BH2の更新対象sideへ同じ定数を加え、shapeとch間の相対差を更新する。基準segment・定数はQAと記録に残る。

run2520の私有設定20,000 raw eventでは、中心0.461→0.027 ns、half68 0.255→0.218 ns。中央BHT27–31の中心は0.007–0.019 ns。native CMeanTimeとPython補正式も一致した。fitに使ったeventを含む実装確認であり、独立データでの性能保証とは区別する。CVCもrun2589の10,000 raw eventで入力hit・fill数を保って動作確認した。

以前完了した16 runの本番paramは今回の確認で書き換えていない。次回の通常PHC実行から新しい処理を使う。保存済み16 run分でも候補生成を確認し、境界へ達した共有fitは適用しないことを確認した。

### 次に行うこと

- [x] **PHC共有fallback・基準時刻固定・Slack表示を実装し私有decodeで確認（2026-11-18）。** BHT/BH2/CVC、手動範囲優先、今回だけの自動案採用、共有/予測のみ/未解決の表示、QA曲線、round記録のhash照合まで実装した。
- [ ] **将来の拡張：HTOF用の入力adapter。** 現在のHTOF較正方式を保持する。異なる参照時刻・分布へBTOF/FTOF入力をそのまま流用しない。
- [x] **D5の不要なHodo依存チェックを修正（2026-11-18）。** D5TrackingはHDPRM/HDPHCを演算に使わない。Hodoを一律に待つ変更はせず、D5の実入力だけをdecode中・fit前の鮮度チェック対象にした。BcIn/BcOut完了待ちとD5内部の順序は維持。詳細はCalibration-Automationの同日追記。
- [ ] **2514のAll主ピークを較正後に確認。** 以下の数値は旧Piタグ集団の診断であり、All主ピークの品質とは区別する。 同eventのBHT28/29は各約0.93 nsに対し差は約0.20 ns、相関約0.96。ch固有の幅ではなく共通成分が支配的。D5運動量の単純補正でも改善しない。共通時刻基準・ビーム条件の原因は未特定で、PHC係数で無理に吸収しない。
- [ ] **保留：KVC NPEの広い背景。** 下の既存TODOを維持する。PHC入力修正と独立の課題。
- [ ] **関連確認：BH2 time0のsegment依存。** 個人backup issue #30の道のり・運動量等との切り分けを、offsetの本番反映前に確認する。BTOFを0へ揃えたことだけで下流TOFも正しいとは判断しない。

低統計chの個別最適化は優先度を下げる。16 runの低統計chのfill寄与はBHT約1.67%、BH2約1.37%。ただし裾への寄与が相対的に大きい例があるため、範囲外率は監視する。

物理評価・比較図の正本はanalyzer側：

- `docs/hodo/report/uniquebht_mixing_check_20261117/current_version_evaluation_20261118.md`
- `docs/hodo/report/uniquebht_mixing_check_20261117/low_statistics_study_20261118.md`

共有fallbackの操作と記録は次節を参照する。以前のstudy記録は当時の未実装状態を含む履歴として残す。

## 共有PHCの操作・記録（2026-11-18）

- 起動方法は従来どおり。`./calib.py <run> --hodo --local`、または既存のYAMLから実行する。autoでは範囲の確認待ちは作らず、自動選択を記録する。
- `calibration/scripts/phc_conf.py`の`limits_dict`に手動範囲がある場合は常に優先する。指定範囲を共有shapeの学習元に使い、fitの成立条件も満たす必要がある。
- 通常モードで範囲確認が出たら、PDFを見て**「範囲を確定して再実行」**を押す。自動案はそのrun・粒子のセッションだけに保存する。`phc_conf.py`には追記しない。restartで解除、resumeでは維持する。
- **「範囲を編集」**または`/calib phc-range`で明示的に指定した場合だけ手動設定を保存する。手動値はセッション内の自動案より優先する。
- SlackのPDFコメントは検出器ごとに「個別 / 共有 / 予測のみ / 未解決」を1行で表示。単位は**readout side**。「予測のみ」は対象sideのfit域内にデータがなく、個別に較正できたという意味ではない。「未解決」は今回更新していない。
- 統合PDFに共有補正の概要と曲線を追加する。BH2の基準segmentと定数を表示し、生データへのfit曲線と適用曲線を区別する。従来の個別fitページも続く。
- `results/calib/runXXXXX/phc_shared_<Pi|K>.json`に入力ROOT/fitのtoken、設定元、源ch、side別shape、対象chのoffset推定と縮約、未解決理由、書込済みparamのhashを保存する。
- round snapshotに共有記録とhashを封印し、採用時にparamと一緒に照合・復元する。QA manifestにも同じ実行の記録を含める。
- BH2の基準に使える両sideが揃わない低統計ケースでは、BH2全体を従来値に保ってBHTの更新を続ける。BH2を「未解決・基準不足で前回値保持」と記録・表示する。片側しか成立していないfitで基準時刻を動かさない。無補正のType0から始める場合は、native analyzerと同じ補正量0を基準として扱う。
- 共有fitは既存TH2の0.6–1.4 MIP域で源ch別の定数を持つHuber fit。源は最低2ch、各300 fills以上・6振幅bin以上を要求する。統計はfill数であり独立event数とは同一視しない。境界・識別不能は未解決として保持する。

```
run_hodo.py <run...> {hdprm,t0,hdphc,htof} [--kaon] [--ftof] [--debug] [--force] [--skip-qa]
```

入力は `DATA_DIR/runXXXXX_Hodo.root`（`create_runlist.py --hodo` が張るリンク）。fit の結果を `update_param.py` が param に書く。`--debug` は fit と PDF だけで param を書かない。通常は複数runを1つずつ処理する。較正条件と参照パラメータを共有するrun群は、caliblist の `HODO_GROUP` に代表runと対象runを明記すると、各runを同じパラメータでdecodeしてHodo ROOTを結合し、代表runのHodoパラメータへfitできる。BcIn・BcOut・D5は各runで個別に処理する。共通の動き（バックアップ、終わりのコード）は [Setup](Setup#較正スクリプトに共通の動き)。

## 順番

各段で decode し直してから fit する（前の段の結果を入れた param で decode した ROOT を使う）。

**日常は `./calib.py <run> [--hodo]`**。これは人が先に `create_runlist` する前提ではなく、**連鎖の中で** `create_runlist` → decode → fit → 次段の `create_runlist` … を回す（[[Calibration-Automation]]）。手手順だけ見るときは:

```bash
# 0. TDC window（未設定なら ./calib.py がここで止まる → [[TDC-Window]]）
./create_runlist.py --hodo 2580 0          # テンプレ USER で窓を見る用
# → myrun decode → ~/tdcwin.sh などで UserParam を書く

# 1. HDPRM
./create_runlist.py --hodo 2580 Pi_hdprm    # → myrun で decode
./run_hodo.py 2580 hdprm
# 2. T0 オフセット
./create_runlist.py --hodo 2580 Pi_t0       # → myrun で decode
./run_hodo.py 2580 t0
# 3. PHC
./create_runlist.py --hodo 2580 Pi_hdphc    # → myrun で decode（最終段: DECODE_DIR へ）
./run_hodo.py 2580 hdphc
```

K の窓で較正するときは suffix を `K_...` にして、`run_hodo.py` に `--kaon` を付ける。

| mode | 実行ファイル | 決めるもの | 更新する param |
|---|---|---|---|
| `hdprm` | `<検出器>_HDPRM` | 各セグメントの TDC オフセット、ADC のペデスタルと MIP | `param/HDPRM/e72/HodoParam_runXXXXX_<S>` |
| `t0` | `T0_Offset` | BH2 セグメントごとの T0 オフセット | 同上 |
| `hdphc` | `<検出器>_PHC` | パルス高補正（PHC） | `param/HDPHC/e72/HodoPHCParam_runXXXXX_<S>` |
| `htof` | `HTOF_Calib` | HTOF（[[HTOF-Calibration]]） | HDPRM・HDPHC |

BAC・KVCのHDPRM PDFには、入力ROOTに保存されているNPE分布も末尾に載せる。BACはoffline sumとseg4のonline sum、KVCは全8セグメントのoffline/online sumとa〜d。粒子選択なし（No PID cut）、そのTDC窓内、指定粒子Pi/K、その粒子のTDC窓内を、元のbin・件数のまま重ねる。`AwT` はBACのsum（seg4）またはKVC各セグメントのsumの生TDCが `BAC_TDC` / `KVC_TDC` の窓内にある条件。`Hit_Npe` 自体にも既存のヒット選択があるため、No PID cutは無条件の全イベントという意味ではない。NPEが無い旧ROOTは欠落を表示し、既存のADC/TDC QAは残す。同じPDFに含めるため、統合QA・Slackにも通常の経路で載る。

NPEはそのROOTをdecodeした時のパラメータで計算済みの値であり、今回のHDPRM更新を反映したNPEの再計算は行わない。更新後の分布を確認したい場合だけ、decodeし直してHDPRMを再実行する。自動で2回回す処理は追加しない。

fit 範囲のヒントや run・チャンネル固有の例外は `common/include/params.h`（`hdprm_params` など）に置く。

## 検出器の組（`--ftof`）

`--ftof` は検出器を足すのではなく、FTOF（BH2 → CVC）用の組に**入れ替える**。

| mode | 既定 | `--ftof` |
|---|---|---|
| `hdprm` | BHT, BH2, BAC, KVC, T1 | BHT, BH2, BAC, CVC, SFV, SAC3 |
| `hdphc` | BHT, BH2, T1 | BHT, BH2, CVC |
| `t0` | `T0_Offset` | 同じ |

組は `common/lib/config.py` の `HODO_DETECTORS` の 1 か所で決まり、`run_hodo.py`（fit する検出器）と `update_param.py`（param に書く検出器）が同じものを使う。組の外の検出器の fit 結果が `results/root/` に残っていても書かない。

## HDPRM の fit の決め方（検出器ごとの違い）

TDC はピークのガウス fit（KVC・BAC は下のとおり）。ほかは次のとおり（例外の値は `common/include/params.h`）。

- **ADC の MIP（BH2・T1・CVC・SAC3）**: 範囲内のイベントが 3000 以上なら fit。3000 未満なら fit せず、MIP の範囲の 20〜50% 分位の間の平均を書く（単純な平均は Landau の尾で 1〜2 割大きく出るため）。範囲が空ならペデスタル + 既定の距離。どちらでも何らかの値を書く。
- **KVC の TDC（SUM）**: 小さいパルスが遅れて出る裾（slewing）があるので、いちばん早い鋭いピークだけを fit する（ピークの周り [μ−1.5σ, μ+2σ]、尤度 fit）。ピークの周り ±1500 ch のヒットが 1000 未満なら、その行は書かず今の値のまま（警告が出る）。
- **KVC の SUM ADC ペデスタル**: 幅の広い分布なので、fit せず、21 bin の移動和が最大になる位置を使う。seg 5・6 は今までの fit（`kvc_sum_pedestal_fit_segs`）。
- **BAC の ADC ペデスタル**: seg 0 は、鋭いピークが無いとき（最大の bin が右隣の平均の 2 倍未満）に、広いペデスタルとして移動和の最大の位置を使う。その位置が 300 ch の端にかかったら、信号に埋もれて決まらないとみなし、書かずに今の値のまま。
- **BAC の TDC（SUM）**: fit の位置が `bac_tdc_window` の外なら書かず、今の値のまま。K の trigger の run では BAC の veto でピークの位置に穴があき、外れやすい。
- **SAC3・SFV**: FTOF の run（2580〜2592）でだけ使う。TDC を探す範囲は UserParam の `SAC3_TDC`・`SFV_TDC` の窓。SAC3 の ADC は解析で使わない。

書かなかった行は、`update_param.py` が警告を出す。KVC・BAC の fit の結果に `tdc_ok`（BAC は `adc_ok` も）の列が無い（古い fit）ときは止まるので、fit し直す。

## hdphc 反復

通常の 1 run 連鎖は `./calib.py` → `calibration/scripts/iterate_hodo_chain.py`（[[Calibration-Automation]]）。**段のたびに `create_runlist`**（`Pi_hdprm` / `Pi_t0` / `Pi_hdphc`、K なら `K_*`）。UserParam の TDC window がテンプレのままなら `EXIT_CHECK` で止まり、設定後に `./ops.py decide <run> refit` → resume。hdprm / t0 は 1 回、hdphc は適応反復（既定は **上限10回・最良幅の更新なし3回で終了**）。`--hdphc-iter N` は上限、iterator の `--hdphc-patience P` は改善なし回数を指定する。

各回:

1. `run_hodo.py <run> hdphc --skip-qa`（中間でも CBtof0+PHC マージ PDF は Slack に出す。fit 自体は detector 別 PDF を書く）
2. Hodo decode
3. `DATA_DIR/runXXXXX_Hodo.root` の CBTOF/CTOF（FTOF 時は CFTOF 含む）を Y 投影し、セグメント横断の robust half-width `(q84−q16)/2` の中央値をスコア化
4. 現行 `HodoPHCParam_runXXXXX_<S>` と **その回の fit QA PDF** を `OUTPUT_DIR/calib/runXXXXX/hdphc_rounds/round_XX/`（PDF は `qa/`）へコピーし、`journal.jsonl` に 1 行追記（`qa_kind=fit`。ログにも `hdphc round k: width=...`）

終了後:

- `--adopt auto`（既定）: 有限幅が最小の round を採用
- `--adopt K`: K 番目を採用
- `--skip-hdphc-adopt`: 最後の write のまま終了（復元しない）

採用後に HDPHC を復元 → 最終 decode → `run_hodo.py <run> hdphc --qa-only --adopted-round K`（**parameter は書かない**。最終 decode 上で fit 図を再生成し、連結・Slack・manifest。`qa_kind=post_adopt`）。最後の round の残存 PDF をそのまま最終 QA には使わない。モニター表は同 dir の `summary.txt`。

手動で後から差し替える:

```bash
calibration/scripts/adopt_hdphc_round.py <run> <K> [--kaon] [--decode]
calibration/scripts/extra_hdphc_iter.py <run> [--kaon] [--ftof]   # 連鎖後に +1 回（journal append）
```

各回は、幅が悪化してもその回で更新した値を次の入力に使う。途中で最良値へ戻さず、最良幅の更新が止まってから追加の回を試したうえで、最後に全履歴の最良 round を復元する。やり直した round より後の評価は依存関係が変わるので無効化する。

`calib_dispatch` の hodo step では YAML で `hdphc_iter: 10` / `hdphc_patience: 3` / `adopt: auto`（または整数）を渡せる。Slack からは `/calib hdphc-again <run>`。

## 対話 fit Web（#23）

2026-11-25追記: この節の `hodo_fit_web` はMIP左端などを扱う簡易画面。PCの `~/calib.sh` が開くBH2 ADC MIP／T0の画面は、下の「BH2 ADC MIPをWebで手直しする」「BH2 T0 offsetをWebで手直しする」を使う。両者は別の画面で、同じ既定ポート8767を使う。

`calibration/hodo_fit_web/`（port **8767**、`hodo_fit_local.sh`）。time-window Web とは別。run 限定の条件は `OUTPUT_DIR/calib/runXXXXX/fit_overrides.json`（MIP 左端など）と `calib_locks`（較正値固定）。C++ は環境変数 `E72_FIT_OVERRIDE`（flat テキスト）を `ana_helper::hdprm_mip_left_override` が読む。`run_hodo` の HDPRM も同ファイルを渡す。画面で再 fit（既存 `*_HDPRM`）→ adopt（`update_param`）。較正値ロック中の key は `update_hdprm` がスキップ。channel 要確認は `/flag` → `channel_flags`。mode 切替（hdprm / t0 / hdphc / htofprm）あり。hdprm の MIP 左端対話は BH2/CVC/T1/SAC3 向け；t0/hdphc は表示・ロック・flag 中心（PHC の Web 再 fit 範囲は今後拡張）。

2026-11-27追記: dispatchでは改善が落ち着くまでPHCラウンド間の承認待ちを挟まない。既存の品質基準では、比較候補が更新前より幅1%以上改善するか、主ピーク中心が0.05 ns以上0へ近づくことを実質的な改善とし、幅2%超の悪化は候補から除く。固定した比較対象で3回連続して有効な比較候補に実質的な改善が無ければ安定とし、その時点でQA確認を1回出す。無効・比較不能な回は「改善なし」の回数に含めない。安定後は「最良値を採用して終了」または「もう1回だけ回して再判定」を選び、後者では追加1回の後に必ず再確認する。上限10回に達しても安定条件を満たさない場合は自動完了にせず、人の確認を待つ。判定は品質基準上の安定であり、物理的に最適な補正の証明ではない。

## PHC を使うセグメント

PHC の fit が使えないセグメントには、同じ検出器・同じ側の使えるセグメントの平均を書く。使えるかどうかの決め方:

- `calibration/scripts/phc_conf.py` にその run・検出器（`"02585_Pi_bht": [16, 50]` の形）があれば、その範囲を使う（手で決める）。**手レンジがある検出器は、範囲外セグメントを異常カウントしない**（意図的除外）。
- 無ければ自動: どちらかの側で fit に使ったイベント（時間の窓と dE の fit 範囲の中）が 300 未満、または fit できなかったセグメントを使わない。χ²/ndf は使わない（統計が多いほど大きくなり、よいセグメントほど外れるため）。
- 自動で未使用比が約 25% 以上のときは連鎖を壊さず、**まず QA PDF を Slack に送り**（先頭に **CBtof0 / btof0**: 全イベント・suffix なしの 1 枚）、続けてレンジ確認対象（beam: BHT/BH2、ftof: BHT/BH2/CVC；**T1 は1 segのため対象外**）を聞く（`phc_range_proposal.json`）。各 det は確定 range（緑）/ hint（橙）/ unset（赤）。**Custom range**（または `/calib phc-range <run> <det> <first> <last>`）で `phc_conf.py` を書くと **同じ Slack 投稿が更新**される。そろったら **Go（refit）**（`/calib phc-go <run>`）→ proposal を消し、`phc_range_confirmed.json` で**このセッション確認済み**にする（同じ連鎖のあとの iter はレンジ UI なし）。
- **初めからやり直し**（`./calib.py` の restart / `clear_dispatch_state`）や **hdphc round1 の journal clear**（`clear_rounds`）では confirmed を消す。`phc_conf` の手レンジは残るが、次の初回 `collect_phc` は**念のためもう一度 Custom/Go で確認**する（resume はそのまま confirmed を引き継ぐ）。
- **2 round 目以降**（セッション確認済み）は通常の Proceed / Refit / Stop（step_gate）。中間 `--skip-qa` でも **フル PHC ブック**（先頭は ROOT `CBtof0_QA` の全イベント CBtof0 1 枚、続けて BHT/BH2/T1）を毎回 Slack に出す。btof0 単体 PDF は送らない。
- HTOF は自動の判定をせず、手の範囲が無ければ全セグメントを使う（HTOF_Calib に別の確認がある）。

自動の判定は、`*_PHC` が書き出す `n_fit`（イベント数）・`chi2_ndf`・`fit_status` を使う。これらの列が無い古い fit 結果では、自動の判定ができずに止まるので、fit し直す（`run_hodo.py <run> hdphc` は fit から通すので問題ない）。

## fit の結果が無いとき・古いとき

`update_param.py` は、組の検出器ごとに fit の結果を確かめる。

- **無い**（`no fit output`）: 警告を出してその検出器だけ飛ばす。その検出器の行は今の値（テンプレートのデフォルトなど）のまま。decode は止まらず、補正がかからないだけ。
- **入力の decode より古い**（`older than the decode`）: どの行も書かずに止まる。decode し直したあと fit していない（前の fit の残り）。入力の decode は `DATA_DIR/runXXXXX_Hodo.root` の先。htof は `_TPCHelixHTOF.root` も見る。

`run_hodo.py` は、組の fit の実行ファイルが 1 つでも無ければ、fit を始める前に止まる（`build.sh` でビルドする）。

## HDPRM・T0 の fit status

HDPRM と T0 の値をパラメータへ反映するときは、ROOT の有限値確認に加えて fit 出力の `*_fit_valid` を確認する。Fitを実行しなかった低統計 fallback は、`status=-1` でも `valid=true` かつ `method` が `moments` や `quantile_mean` のように明示されていれば利用できる。失敗・空の入力は `valid=false` とし、値が有限でも現在のパラメータを維持する。

HDPRM の `tree` には TDC・ADC pedestal・MIP（BHTはToT）ごとの status、valid、method がある。T0 の詳細は `t0_fit` tree に保存し、`ch` を使って offset の行と対応させる。BAC/KVC の `adc_ok`・`tdc_ok` は従来の範囲・統計判定を表すため、fit statusとは別に確認する。HTOF の `adc_flag` も診断情報であり、`*_fit_valid` の代わりにはしない。

これらのstatus枝が無い古い ROOT 出力は自動更新に使わず、対応する fit を再実行する。正常 fit の値は従来どおり更新し、無効 fit の値は有限でも書き込まない。

## 出力

| 何 | 場所 |
|---|---|
| fit の PDF | `results/img/runXXXXX/`（例: `run02580_T0_Offset_Pi.pdf`） |
| 段階の連結 QA PDF | 同 dir（例: `run02580_hodo_hdprm_Pi.pdf`）。detector 別 PDF は残す |
| fit の結果（`update_param.py` が読む） | `results/root/runXXXXX/`（例: `run02580_T0_Offset_Pi.root`） |

`run_hodo` の hdprm / t0 / hdphc 成功後、detector 別 PDF を `pdfunite` で 1 冊に連結する（ページ再描画なし。順は `HODO_DETECTORS`）。欠落・破損時は不完全 QA として `EXIT_CHECK`（Slack にも短文）。手動: `calibration/scripts/merge_hodo_qa_pdf.py <run> {hdprm|t0|hdphc} [--kaon] [--ftof] [--dry-run]`。

自動経路は fit 開始時に期待 PDF の hash を記録し、**今回書き換わった source だけ**を連結・投稿する（古い同名 PDF が残っていても不足扱いで `EXIT_CHECK`）。版は `OUTPUT_DIR/calib/runXXXXX/qa_manifests/<exec_id>.json`。連結 PDF は同 dir の `<exec_id>/` へ seal し、manifest の `outputs` はその不変パスと sha を記録する。`params` は fit 入力時の parameter（`role: fit_input`）、`params_written` は update 後。連結に成功したら、設定があれば **seal 済み PDF** を Slack の run スレッドへ投稿する（失敗しても較正の exit は変えない）。設定:

```bash
cp calibration/config/slack_local.example.yml calibration/config/slack_local.yml
chmod 600 calibration/config/slack_local.yml
# token / channel_id を書く（gitignore。環境変数は使わない。読込時も 0600 に直す）
```

再送のみ（較正は回さない）: `calibration/scripts/post_hodo_qa_slack.py <run> {hdprm|t0|hdphc} (--pdf PATH | --manifest PATH) [--kaon] [--ftof] [--dry-run]`（どちらか必須。最新の暗黙採用はしない）。`--manifest` は seal 済み PDF を使い、run / mode / particle と on-disk sha が manifest と一致しないと拒否する（同名の `img/` を後から上書きしても旧版を誤投稿しない）。親投稿の `ts` は `OUTPUT_DIR/calib/runXXXXX/slack_thread.json`。`channel_id` を変えたら新しい親投稿を作り、旧 thread は同ファイルの `history` へ退避する（failure dedup も引き継がない）。

### PHC fit status と更新

ROOT の fit status `4000` は追加 IMPROVE のみの失敗で、MIGRAD・MINOS・HESSE は成功しているため、`0` とともに更新対象にする（[ROOT fit status](https://root.cern.ch/doc/master/classTH1.html)）。各側の統計数300以上、有限なパラメータ、非負のχ²/ndfは引き続き要求し、`4`・`4070`等は除外する。更新対象ゼロや幅評価不能は `EXIT_CHECK` で保留する。TOF幅が一時的に悪化したこと自体では更新を止めない。

PHC の `write_blocked` は更新未適用の停止であり、次の反復や adopt へ省略できない。channel の要確認を解決して Refit する。次ラウンドを直接実行する場合も前ラウンドの更新・幅評価記録を確認し、不足時は `phc_round_missing` で止まる。

レンジの Go 承認では、その proposal の detector に対応する自動 `phc_range_proposal:` フラグだけを解消して再実行する。人が付けた要確認や別の異常フラグは残す。再開失敗時は proposal・確認状態・該当フラグを戻す。

「初めから」では、破棄するレンジ proposal に由来する自動 `phc_range_proposal:` フラグも無効化する（新しいレンジの承認とは異なる）。人の要確認や別の異常フラグは維持し、次のセッションではレンジを改めて確認する。古い proposal のフラグだけが残って更新を阻止する状態を避ける。

### PHCの反復を手動で終える

正常に更新・幅評価を終えたラウンドでは「最良値を採用して終了」を選べる。現在までの有効な評価記録と最良ラウンドの保存を確認し、残りの反復を省略して既存の採用処理（最良パラメータ復元→decode→採用後QA）へ進む。QA確認・最終承認は別途必要。CLI相当は `/calib phc-finish <run>:<hold_id>`。終了要求はその時点のjournalに固定し、再fitや新規シリーズで記録が変わると無効になる。

「一時停止」は現在の段階で保留する操作で、正常完了・最良値採用を意味しない。更新や幅評価が未完了のCHECKでは採用して終了できない。

## BH2 ADC MIPをWebで手直しする

TDC windowと同じ方式で、PC（WSL）からSSHトンネルを開く。ROOTを自分で開く必要はない。初版の対象はBH2のみ。TDC・pedestalの手動調整には使わない。

PCへ初回だけ起動スクリプトをコピーする。

```bash
scp kek:/home/had/sryuta/JPARC2025E72/calibration/mip_web/calib_local.sh ~/calib.sh
chmod +x ~/calib.sh
~/calib.sh
# runを直接指定して開くことも可能
~/calib.sh 2977
# Kを直接選ぶ場合
~/calib.sh 2977 --kaon
```

`http://localhost:8767/` が較正レビューの入口。run番号なしで接続し、Slackの「Webで手直し」から対象run・段階を開くか、入口の保存済み結果一覧からrun・粒子・段階を選ぶ。WSLで `explorer.exe` が使える場合は自動でブラウザを開く。終了は起動端末でCtrl-C。ポート変更は `CALIB_PORT=18767 ~/calib.sh 2977`。SlackのHDPRM確認カードにもWebへのリンクが付くが、PC側で先に起動が必要。別runのリンクも同じ接続で開ける。run・粒子・段階ごとに仮保存と操作トークンを分離し、画面上部に対象を常時表示する。Pi/Kが両方ある場合は較正セッションを優先し、粒子を決められなければ一覧で明示選択する。サーバーはKEKのconda `work` を使用し、追加のpip installは不要。

2026-11-27追記: PCの `~/calib.sh` の既定接続先をcw08に固定した。`ssh kek` のlogin自動振り分けで別ノードへ入ることを避ける。移行先を変える場合は `CALIB_NODE=cwNN.cc.kek.jp ~/calib.sh` と指定する。既存のPCコピーを使う場合は上記の `scp` で起動スクリプトを更新する。

### 画面と操作

- 入口の「対象」でグループと個別runを区別する。グループ名またはメンバーrun番号でも絞り込める。グループのリンクは代表runを開く。
- 画面上部にグループ名・代表run・メンバーrunを表示する。「入力と保存先」を開くと、Hodo入力ROOT、表示中のFit結果ROOT、手直し設定の保存先を確認できる。グループの設定は代表run側へ保存する。

- 一覧は最大12グラフ（4列×3行）。BH2は15セグメント×U/Dで30グラフ、3ページ。セグメント番号は解析コードと同じ0–14。Y軸はLinearが初期状態で、Logへ切り替えられる。
- グラフを選ぶと、左に拡大図、右に操作欄。チャンネルを変えるときは一覧へ戻る。開くだけでは手動Fitを実行しない。
- 拡大図では、右ボタンを押したまま横にドラッグしてFit／集計範囲の下限・上限を指定する。ドラッグ中は選択区間を表示し、右ボタンを離すと右の範囲を更新して「固定」へ切り替える。逆向きのドラッグも可。右クリックだけでは値を変えず、ドラッグ中のEscで取り消せる。左ドラッグはPlotlyの表示拡大・移動に使い、Fit範囲は変更しない。選択後はFit／集計を再実行してから仮保存する。保存済み結果の表示中は、グラフ操作で範囲を変更しない。
- `p0`–`p3` と範囲の下限・上限をスライダーまたは数値で調整する。スライダーの表示幅はFitの制約ではなく、数値入力で広げられる。固定パラメータの操作は設けず、全パラメータを自由にFitする。
- スライダーは現在値の近くを調整する。位置と範囲の端はピーク幅を基準にし、ADC軸の全域を一度に動かさない。「操作幅」の「細かく／標準／広く」で動かせる幅を変える。操作幅の切り替え自体は値を変えず、ドラッグ中も目盛りは動かさない。数値を直接入力すると、その値を中心に操作幅を取り直す。
- 関数はAuto / Gaussian / Landau。実式は `gausn(0)+pol0(3)` / `landaun(0)+pol0(3)`。p0は規格化、p1は位置、p2は幅、p3は定数背景。Landauのp1と、校正値に使う関数の最大位置は区別する。
- 範囲モードは「自動調整」が初期状態で、「固定」に切り替えられる。自動調整は既存と同じ2回のFit、位置−1.8幅〜位置＋2.2幅を基本とする。保存済み条件があればそのモードを優先する。
- 一覧と拡大図の橙点線は、表示中のFit曲線のピーク位置。曲線の最大付近を補間して描き、Landauの `p1` と取り違えない。スライダーのプレビュー、Fit後、保存済み結果への切り替えに追従する。Fit未実施・不正結果など曲線が無い場合や、表示範囲内にピークが無い場合は点線を出さない。統計値モードの平均・中央値の表示は従来どおり。
- スライダー操作では初期曲線だけ更新する。「Fit」でROOTのFitを実行し、結果をスライダーへ戻す。通常は今回の曲線を表示し、チェックで自動Fit結果へ切り替えられる。「自動Fit結果に戻す」は編集欄を戻す操作で、以前の仮保存は置き換えない。
- 通常のHDPRMを実行してQAを確認し、気になるchがあればWebを開く。WebはHDPRM出力に保存した元のADCヒストグラムと `mip_fit` treeの関数・全パラメータ・範囲を表示する。後続のdecodeで入力ROOTが更新されても、表示時にFitを再計算しない。保存済みの結果が無い旧出力はHDPRMの再実行を案内する。
- 一覧は「保存済みFit」「保存済みFit（失敗）」「Fit未実施（低統計）」を区別する。低統計の推定値は調整用の初期値とし、Fit曲線としては描かない。編集の初期値は仮保存、保存済み条件、前回結果の順で復元する。Fitボタンで明示的に再Fitし、成功後に仮保存する。

### 仮保存とWrite

低統計チャンネルでは保存済みの統計値を表示する。「計算方法」で **統計値（平均） / Fit（Auto・Gaussian・Landau）** を切り替える。統計値モードの自動範囲は従来と同じ探索範囲の20〜50％分位で、境界のbinは部分重みで計算する。範囲を固定にすると上下限を編集でき、指定した範囲のbinを集計する。画面は探索範囲、実際の集計範囲、平均、集計範囲内の中央値、探索範囲全体の中央値、件数を示す。中央値は参考表示で、採用値は平均。青い帯は集計範囲、橙実線は平均、緑点線は集計範囲内の中央値。中央値はヒストグラムの累積件数からbin内を線形補間して求める。

「集計する」で有効な結果を得てから仮保存する。空の範囲は採用できない。Write後のHDPRM再実行も保存した統計値モードと範囲を使う。設定の `function: mean` は統計値モードを表す。Fitへ切り替えた場合は従来のFit成功条件を満たす必要がある。画面を開くだけでは計算方法や校正値を変更しない。

「このchを仮保存」はFit成功または有効な統計値の計算後に有効。MIPの成功条件はROOT statusが0または4000、共分散品質が2以上、NDFが正、有限なパラメータ・χ²、正の規格化と幅、位置がFit範囲内。4000は既存PHCと同じ追加IMPROVEのみの失敗として扱う。成功条件を満たさないFitを強制採用する操作は設けない。

仮保存後は編集画面に残る。ブラウザを閉じても仮保存は残り、次回自動復元して知らせる。再編集でFitに失敗しても前の仮保存を維持し、成功後に再度仮保存すると置き換える。チャンネル単位で仮保存を取り消せる。未保存の変更があるまま一覧に戻ると、仮保存／破棄して戻る／編集を続ける、を選ぶ。Fit未成功では仮保存を選べない。

最後に「Writeする内容を確認」で、対象chと変更した項目だけを変更前→変更後で確認する。必要ならそのchの編集画面へ戻ってグラフを見る。「確定してWrite・再実行」で、仮保存したchだけをrun・粒子別の条件へ反映する。問題なく、触っていないchの保存操作は不要で、その設定・calib lockは維持する。`params.h`や校正定数へプレビュー値を直接書かない。

Writeは既存の `hodo_hdprm` 確認待ちに結び付ける。別段階や承認済みrunでは、閲覧・調整・仮保存まで。表示対象が最後の段階で `awaiting_final_approval` の場合もWriteできる。明示的にWriteした時だけ、その段階を修正用の確認待ちへ戻し、既存のretryで再実行する。画面を開くだけでは状態を変えない。既存の `retry` 操作で当該段階をdecodeから再実行し、次へ自動承認せず、新しいQA・確認待ちに戻る。実行方式（`local`等）はそのセッションを引き継ぐ。自動進行 `auto: true` のセッションではWriteを拒否する。

再実行中は画面全体を待機表示にし、閲覧・編集・Writeを停止する。成功後は新しい一覧に戻る。失敗時はWriteした条件を維持し、エラーを表示する。再実行を開始できなかった場合も保存済み条件は残す。入力ROOT、校正設定、Fitコード等が変わった場合は古い仮保存を破棄し、理由を表示する。複数画面で仮保存や確認待ちの対象が変わった場合は、古い確認画面からWriteできない。

保存先:

- 仮保存・Fit成功記録・再実行状態: `results/calib/runXXXXX/mip_web_Pi.json`（Kは `_K`）。
- 採用した初期条件: `results/calib/runXXXXX/fit_overrides.json` のBH2/hdprm/ch/`mip_fit`/PiまたはK。
- C++への受け渡し: 同dirの `fit_override_mip.txt`、環境変数 `E72_MIP_FIT_OVERRIDE`。既存の `fit_override_mip_left.txt` と互換。
- 書換前の条件バックアップ・プレビュー作業ファイル: group scratchの `tmp/mip_web/runXXXXX/{Pi,K}/`。


### autoで承認を省略する場合

`calib.py` の `auto: true` セッションではPHCレンジも自動で処理する。既存の手レンジを優先し、無ければ有効fitから候補範囲を選ぶ。Custom/Goや最終承認を待たず、選択はrunの `auto_decisions.jsonl` に自動判定として残す。HDPRMのスキップ割合が高い場合も、有効なfitだけを書き込み、使えないchの値は維持して警告する。非有限値や有効fitなしは採用しない。通常の非autoセッションの確認フローは従来どおり。


## TODO: KVCのペデスタル以外の広いNPE成分を調べる

- [ ] **保留（2026-11-15、run02489）**: HDPRM QAのKVC NPEに、ペデスタル以外の広い成分が見える。既存ROOTの比較ではTDC時間窓（AwT）やPi選択でも残る。T1ヒット条件を加えるとseg0では高NPE成分が減る一方、seg2〜3では残り、セグメント差がある。
- [x] 既存ROOTの同じセグメントのonline / offline sumとa〜dを比較した（2026-11-16、下記）。原因の特定は別途必要。
- [x] 粒子選択なし / Pi・K、AwTあり・なし、T1ヒットありの既存ヒストグラムを比較した。例: `KVC_Hit_Npe_seg0S_offline`、`_AwT`、`_Pi`、`_AwT_Pi`、`_T1_Pi`、`_T1_AwT_Pi`。
- [ ] 必要に応じてrun間・時間による変化も調べ、定常性を確認する。現段階では「定常BG」は仮説であり、信号・BG・校正由来の区別は未確定。原因を確認するまでは、この成分を除くカットや校正変更を追加しない。


### 既存NPEヒストグラムの比較（2026-11-16）

run2489/2500/2509/2512/2524/2977/3005の7run・2,688ヒストグラムを読み取り専用で比較した。ROOTのinode・size・mtimeを前後で照合し、入力の変化がないことを確認した。再decode・Fit・新しいカット・校正値変更は行っていない。

run2489のoffline sum、Pi+AwTでは、通常bin内で50 NPE以上の割合がseg0で約17.0%、T1を追加すると約3.2%だった。一方、seg2は約88.7→89.0%、seg3は約84.8→85.2%で残る。50 NPEは比較のための診断値で、BG判定や本番の採用カットではない。T1追加は選択する集団も変えるため、BG除去効率とは解釈しない。

同じPi+AwTのa〜dの通常bin内中央値はseg2で約44.5〜52.2 NPE、seg3で約39.0〜41.9 NPE。特定の1本だけに偏った形ではない。online sumにも大きなNPE成分があるが、個別の周辺分布だけで信号・BG・共通校正ずれを区別できない。異なるrunはビーム・trigger条件が違うため、今回のrun比較だけで定常性を確定しない。underflow/overflowは通常binの集計から分け、overflowを物理的な高NPE成分と決めつけない。

作業記録と比較資料はサーバーの `/group/had/sks/Users/sryuta/tmp/kvc_npe_followup_20261116/`。`kvc_npe_existing_histograms.pdf`（10ページ）、`histogram_metrics.csv/json`、入力を記録した`manifest.json`、再現スクリプトを保存した。原因同定、同じビーム・trigger条件での時間変化、eventごとの相関・時間sidebandの確認は未完了。


## BH2 T0 offsetをWebで手直しする

PC側はADC MIPと同じ `~/calib.sh` で接続し、SlackのT0リンクか入口の一覧から選ぶ。runを直接指定する `~/calib.sh RUN [--kaon]` も使える。画面上部の「校正段階」を **BH2 T0 offset** に切り替えるか、`http://localhost:8767/?run=RUN&mode=t0` を開く。Slackの `hodo_t0` 確認カードからもこの画面へ進める。

通常のT0校正が保存した時間差ヒストグラムとGaussian Fitを表示し、Webを開いただけでは再Fitしない。15セグメントを12個ずつ2ページに分ける。p0（規格化）、p1（offset / ns）、p2（幅 / ns）とFit範囲を調整し、Fitに成功したchを仮保存する。範囲は固定、または指定範囲内で中心±2σに自動調整する。負のoffset・範囲にも対応する。

差分確認 → WriteでT0用の初期条件だけを保存し、既存の `hodo_t0` 確認待ちに対してdecodeから再実行する。HDPRMやPHCを自動で進めず、新しいT0 QAと確認待ちへ戻る。Writeは粒子・run・確認待ちのidが一致する場合のみ有効。T0が最後の段階で最終承認待ちの場合もWriteでき、T0だけを再実行して新しい最終承認待ちへ戻す。承認済みrunは閲覧・調整・仮保存まで。元のFit結果が無い旧出力はT0校正の再実行を案内する。

T0の仮保存は `results/calib/runXXXXX/t0_web_<S>.json`。確定条件は既存 `fit_overrides.json` の `fit/BH2/t0/bh2-SEG-t0/gaussian_fit/<S>` に保存し、`fit_override_t0.txt` と `E72_T0_FIT_OVERRIDE` でC++へ渡す。ADC MIPの条件・仮保存とは分離する。校正定数への反映は従来の `T0_Offset` → `update_param t0` が担当し、Webから直接offset値を書き換えない。PHCの範囲選択は従来どおり。


### Web手直しの状態整合性（2026-11-15）

Hodoのlane状態が存在する場合、それだけをWrite可否の判定に使う。親の古い完了状態へ戻って判定しない。lane側のセッションとauto指定も確認し、再実行中・承認済み・別段階・auto運転中のWriteを拒否する。親runの最終承認も、対象laneの処理が終わるまで受け付けない。

Fit中はパラメータと画面切替を一時的に無効にする。遅れて届いた別chの曲線は表示しない。別タブで仮保存や確認待ちが変わった場合、古い差分確認のWriteを無効にする。入力や校正設定が変わった際は一覧・編集・曲線の応答を返す直前にも再確認する。

保存済みFitにNaN等の不正値があるchは、曲線を描かず、不正な保存値であることを表示して調整用の初期値だけを用意する。ほかのchの一覧は表示を続ける。不正なchはFit・集計に成功するまで採用できない。

初期条件は全項目を検証してから保存し、C++用テキストを一時ファイルから置き換える。既存JSONの破損を空の設定として扱わず、エラーにして既存ファイルを保護する。

回帰テストは `tests/test_hodo_web_audit.py`。ブラウザの遅延・別タブ操作は `tests/browser_hodo_web_races.js` で確認する。後者は既存のPlaywrightとPlotlyを使用し、`PLOTLY_JS` を指定する。必要に応じて `PLAYWRIGHT_MODULE`、`BROWSER_EXECUTABLE` を指定できる。APIはすべて模擬応答で、実データや校正状態を変更しない。


### PHCの初期値と採用後の再現性確認（2026-11-16）

初回Hodo設定の生成時にrun別HDPHCが無ければ、exampleから一度だけ作成し、そのrun別ファイルをconfへ指定する。初回だけexampleをdecodeで読みながら別のrunファイルへ更新する不整合を防ぐ。既存のHDPHCと明示的な `--ref` は維持する。

採用段階では対象粒子のhdphc用runlist/confを必ず再生成する。保存パラメータのSHAとjournalが一致することを確認し、共有ロック下で一時ファイルからHDPHCを置き換える。復元時刻を現在にするため、古いsnapshotのmtimeによって既存ROOTの古さを隠さない。

復元直後の `hdphc_rounds/adoption_validation.json` は `pending_decode`。通常の採用段階は再decode後に、記録された幅・件数・検出器別の評価を照合する。一致しない場合はQAを送ったうえでCHECKで止め、完了扱いにしない。これは同じ候補の再現性検査であり、収束・品質基準を緩める変更ではない。復元のみの手動操作は評価確認済みを意味しない。

今後のstudy用に、journalには各回のprepare/decode、Fit・更新、評価用decode、scoreの所要時間を保存する。検出器別の評価には各ヒストグラムの幅・範囲内件数・flow込み件数も記録する。現在の採用指標（検出器別のsegment中央値をさらに中央値化）と反復更新の方式は変更しない。

### PHCの速度・収束studyの初期結果

2026-11-16に21run・22系列・74回の履歴を比較した。3005では第3回の悪化後、第4回で最良値を更新しており、改善なし1回での打ち切りは観測済み最良幅を約2.5%取り逃す。この資料だけでpatienceを短縮しない。3回上限の系列が多く、未観測の将来の改善は判定できない。

各回にFit前と更新後評価用のdecodeがある。前回評価済みROOTと全入力が同じなら、次回のFit前decodeを再利用できる候補がある。5回反復・最後に過去の最良回を復元する場合、PHC部分のdecodeは11回から7回への削減候補となる。隔離したconf/校正値/出力での試作では、実decode約245秒に対し、再利用の検証は約0.13秒で、ROOTのSHA一致とパラメータ変更時の無効化を確認した。本番のdecode省略は未導入。

統計の少ないsegmentも現在の中央値へ同じ重みで入る。2516ではBHTの126中98、BH2の30中16が範囲内300件未満だった。T1は範囲内65件、PHC Fit範囲内3件で、TOFの大半が表示範囲外にある。評価の安定性・範囲外のデータ・測定対象を分けて検討する。300件などの条件は診断比較に使っただけで、採用条件へは追加していない。

また、2500・2509・2512・2524で、採用パラメータのSHAが一致する一方、履歴の評価と採用後ROOTの評価が一致しないことを確認した。初回HDPHC参照先の不整合を修正し、これらはコピーした設定と別出力ROOTで全12候補の再評価を完了した。従来の中央値が最良の候補と、固定した統計十分なchの幅が最良の候補は一致しない場合がある。例えば2500では従来指標は第2回を選ぶが、300件以上あった同じBH2 chの中央値は第1回0.2809、第2回0.2903となった。300件条件は診断用であり、新しい採用条件にはしていない。この段階では本番パラメータや元journalを変更せず、指標と採用方針を検討する。実験スクリプト・JSON・PDFは `/group/had/sks/Users/sryuta/tmp/phc_study_20261116/`。


### PHC品質study: 本番値を変更しないBTOF比較

`calibration/scripts/study_hodo_phc.py` は、保存済みの候補ROOTを同じイベント・同じBHT/BH2ヒット組み合わせで比較する診断用ツール。全チャンネルをまとめた `BHT_CBTOF_vs_DeltaE_Pi/K` を再構成して元ヒストグラムとの一致を確認する。補正後に0へ最も近いヒットを選び直す `btof0` は使わない。候補間でヒット集合・未補正時間・BH2 TimeOffsetが変われば、比較対象を黙って減らさずエラーにする。HDPRMは全候補で同じコピーを使う。

入力JSONは以下のような配列。同じrun/粒子で2候補以上を用意し、パスには凍結した設定とROOTを指定する。先頭の候補が比較・評価不能chの維持に使う参照値であり、校正前の値とは限らない。

```json
[
  {"run": 2500, "label": "round 1", "root": "/group/.../round1.root", "hdprm": "/group/.../HDPRM", "particle": "K"},
  {"run": 2500, "label": "round 2", "root": "/group/.../round2.root", "hdprm": "/group/.../HDPRM", "particle": "K"}
]
```

```bash
python calibration/scripts/study_hodo_phc.py /group/.../candidates.json --out /group/.../new_comparison
```

出力先は新しいscratchディレクトリを指定する。`comparison.json`、同一ペアイベントのNPZ、`btof_comparison.pdf` を保存する。イベント番号の決定的ハッシュで候補選択用と検証用を分け、同じイベントの複数ペアを別側へ分散させない。重ね描きは共通ペア数で規格化し、表示範囲内だけで面積を揃えない。非有限値の数を残す。ROOTでNaNがoverflowへ入ることも再構成の照合に含める。

診断では0を中心に±0.3/0.5/0.75/1/1.5 nsのGaussian＋定数を、bin積分したPoisson尤度で比較する。中心位置は0に固定しない。`ok` は数値的なFit成功を表し、物理的な採用可否ではない。複数ピークや範囲依存がある場合に単一Gaussianの幅で自動採用しない。`sigma_error_pair_naive` は同一イベント内の相関を含まないので、採用判断の誤差には使わない。

ch別混合は、相手検出器を先頭候補に固定して各segmentの回を選び、同じsegmentのU/Dを同じ回から組み合わせる一つの試案。統計の目安は300ペアだけでなく300独立イベントとし、不足・評価不能・非有限値の増加がある場合は参照値を維持する。300はstudy上の条件であり、本番の品質条件として確定したものではない。`mixture_status` が示すとおり、ツール内の混合分布は予測だけで、実パラメータを作ってdecodeする検証は別途必要。ツールはlive校正値、元journal、承認待ちを変更しない。

2026-11-16の品質studyは2500/2509/2512/2524/2977/3005の22候補で行い、イベント単位のpaired bootstrap、混合パラメータの隔離decode、検出器単位の組み合わせも比較する。実験コード・図・結果は `/group/had/sks/Users/sryuta/tmp/phc_peak_study_20261116/`。ライブの採用スコア・反復更新方法は、この診断ツールの追加では変更していない。

合意した次期方針は、0付近の中央BTOFピークの細さと位置を評価し、途中の悪化後も更新を続け、改善が止まってから数回待つこと。判断不能chは旧値を維持して理由を残し、autoは他の対象を進める。現行 `update_phc.py` には未使用chへ平均を補う処理が残っているため、「統計不足chを旧値のまま残す」本番動作は今後の更新方式の比較・実装対象であり、このstudyツールの追加によって実装済みにはならない。

#### QA先頭のCBtof0と全ヒット組み合わせの区別

Slack QAの先頭ページは、粒子選択なしの `CBtof0`。BHT/BH2の全組み合わせを集計した `BHT_CBTOF_vs_DeltaE` の射影とは別の分布で、符号も逆になる。`CBtof0` はtime0クラスターと0に最も近いBHTヒットを選ぶので、同じイベントでもPHCの候補によって代表ヒットが変わる場合がある。診断CLIは全組み合わせの比較用であり、そのPDFをQA先頭の再現図とは扱わない。

品質studyでは元の `CBtof0` TH1もTTreeから照合し、粒子選択・イベントを揃えたnative選択と、基準回の代表ペアを固定した比較を併記した。後者は単一ヒットのBH2クラスターでペアが一意に特定できる部分集合。選び直しによる見かけの細さを、補正自体の改善と混同しない。図は上記scratchの `cbtof0_comparison.pdf`。

イベントを候補選択用・検証用に分けたが、元のPHC Fitは全イベントを使用している。この検証は採用候補選びの過剰調整を見るもので、校正Fitから完全に独立した評価ではない。次の更新方式の比較では、校正Fit用イベントも分離する。


#### ch位置・PHC形状を分けた追加study（2026-11-16）

同じ6runの凍結した本番候補を出発点に、固定代表ペアからヒット自身のADC/TOTとside別の未補正時間を取り出し、既存PHC関数によるCMeanTimeを再現した。BHTはraw trailingをmatched leadingへ対応させ、各entryのTOTをHDPRMで変換する。TTreeの `bht_de_u/d` は既定のentry0の値なので、後のentryのTOTとして使わない。

診断では、BHT/BH2のch別定数項を同時に解く方式と、それに残存ADC/TOT依存を加える方式を比較する。追加補正のFitは選択用イベントだけで行い、別のイベントでch別中心・分布の幅・ADC/TOT依存を確認する。相手chを固定した比較も用い、両検出器のずれを別々に全量補正して二重に引かない。BTOFだけでは両検出器の絶対offsetを一意に分離できないため、定数項の分担はgaugeの選び方に依存する。

形状の試案は既存type1関数のp1を固定し、p0の残差とch別定数を同時に推定する。低統計・対応不能のchは旧値をそのまま維持する。このstudy上の条件やHuber損失を本番基準として導入したわけではない。数値的な再現・収束と、信号ピークの適切な校正を区別する。中央値が揃っても複数成分の主峰が0に立つとは限らないため、単一Gaussian・複数Gaussian・共通形状による比較も診断として残す。Gaussianの各成分へ粒子名を自動付与しない。

また、`EventAnalyzer::HodoHit` のBHT PHC TH2では、2個目以降の時間にも最初のentryのDeltaEを使っている不整合を確認した。nativeのFiberHit補正は各entry自身のDeltaEを使う。analyzerの修正依頼は `docs/change_requests/hodo_phc_multihit_amplitude.md` に記録した。本番analyzerを変更したという意味ではない。代表イベントでの誤対応率を全PHC Fit標本の割合と混同しない。

実験コード・native照合・結果は `/group/had/sks/Users/sryuta/tmp/phc_channel_study_20261116/`。旧値維持・新しい採用基準・反復更新をライブ運転へ切り替える前に、主峰の位置とモデルの曖昧さを含めて検証する。既存のlive更新・承認待ち・元journalは、このstudyでは変更しない。

同じサーバーノード・ポートに較正レビューの入口が起動済みなら再利用する。既存の入口を再利用した場合、Ctrl-CはSSH接続だけ閉じる。新しく起動した場合は接続終了時にその入口も終了する。既存の較正ジョブを接続のために再実行しない。

### Web入口からWriteまでの隔離検証（2026-11-16）

`tests/test_calib_portal_flow.py` はADC/T0それぞれについて、localhostのHTTP入口からFit→仮保存→差分確認→Write→再実行依頼→新しい確認待ちへの復帰を検証する。別粒子・別検出器の条件とlock保持、二重Writeの拒否、確認待ちid・粒子が変わった場合の拒否も確認する。

保存先と状態はテスト用ディレクトリへ隔離する。ROOT previewとdispatch再実行をテスト用処理へ差し替え、完了後の確認待ちを模擬するため、本番の再decode・PDF生成・Slack送信を通した検証とは区別する。実際の新しい入口からの採用・再実行・QA投稿は、必要な手直しが生じたrunで別途確認する。

### PHC候補を比較できる条件

2026-11-17追記。自動採用と改善なし回数の判定は、初回評価時に有効だったsegment・上下端のヒストグラム集合を固定して行う。初回の必須検出器はその実行の hdphc 設定に従い、各検出器に有効な比較対象が必要。後から有効になったヒストグラムは参考集計には含むが、固定した比較幅には追加しない。比較幅の集計は従来どおり検出器内median → 検出器間median。

以下の候補は「要確認」とし、自動採用から除外する。

- 固定した対象が欠けた、空になった、または幅が無効になった。
- 粒子・検出器設定やヒストグラム軸が変わった、比較情報が不足している。
- いずれかの対象で、初回より通常binの件数またはflow込み件数が減った。
- 通常bin外の割合、TOF方向のみ・dE方向のみ・両方向のflow割合のいずれかが初回より増えた。

件数はヒストグラムのfill数であり、独立なイベント数ではない。現在の最低条件は初回に有限幅かつ通常bin件数 > 0、その後は各対象で初回件数を下回らないこと。絶対的な最低統計や流出の許容幅はまだ物理的に決定していない。初回に1〜2件しかない対象もあり、比較可能という表示は良い較正・収束の保証ではない。根拠のない閾値や故障ch除外は追加していない。

要確認の回でも、その更新パラメータを次回の入力に使って反復は続ける。比較不能な回を「改善なし」として収束回数には加算しない。上限回数は従来どおり有効。autoは比較可能な候補の中から固定集合の幅が最小の回を選び、候補がなければ採用を停止する。要確認候補より初回が選ばれることもある。明示的な番号指定による手動採用は警告付きで可能で、採用後の再decode照合も維持する。

各ラウンド後の hdphc_rounds/summary.txt と comparison.json に、基準回、固定対象数、欠損数、統計減・範囲外増の対象数、segmentごとの件数・flow割合・基準との差と除外理由を記録する。Slackの確認文にも比較幅と要確認・件数の概要を表示する。従来の全有効segmentによる集計幅は参考値として残す。

比較情報のない古いjournalは、幅だけでauto選択しない。新しい系列として再実行するか、保存済みROOTと対応パラメータを確認して再評価する。resumeだけでは旧履歴に必要な情報は補完されないため、まずsummaryを確認する。旧履歴・承認・パラメータをこの修正が自動で書き換えることはない。

凍結ROOTによる4run・12候補のread-only検証では、2509の後続回で対象が2個・4個欠けた。4runすべての後続候補に件数減またはflow増があり、暫定条件では初回を選択した。この検証は比較ガードの動作確認であり、候補の物理的な優劣の証明ではない。analyzer側のPHC入力修正と、最低統計・許容幅のstudyは引き続き必要。

### BHT multi-hit入力のstudy（2026-11-17）

analyzerのown-entry振幅・Hit QA修正（1a6645c / 51c091e）を確認し、2977・2509の各30,000イベントを私有conf・別出力でdecodeした。各252のBHT PHCヒストをflow込みで再構成でき、同じhitの時刻は旧凍結ROOTと一致した。

6run・約416万pairでFill政策を比較した。BHT Uの既存PHC時間/X範囲内に残るentry>0は2977で3.86%、3005で3.68%。この後続入力の同じsegment/参照のentry0は範囲外で、first-onlyは妥当な後続候補も除いてしまう。範囲内の複数入力には隣接segmentの時刻の近いhit群が多く、複数=BGとは扱えない。一方、離れたsegmentの候補やBH2への重複参照は別に評価する必要がある。

補正後BTOFが0最近傍のhitだけを採ると、真のhitを含まないtoyでも幅が細くなる。この分布だけをPHC改善の根拠にしない。対象chごとのイベント重みを揃えると入力平均・Profileにも差があり、群化/重み/独立な対応付けのstudyを続ける。本番のFill政策・時間窓・PHC値・journal・承認状態は変更していない。

物理的な結果と5ページの図はanalyzer docs/hodo/bht_multihit_phc_study_20261117.md と docs/hodo/report/bht_multihit_phc_20261117.pdf。再現資料はサーバーの /group/had/sks/Users/sryuta/tmp/bht_multihit_study_20261117/。比較ガードの実装と、較正自体の物理的な完成を区別する。

### 私有analyzerでの群選択PHC試験（2026-11-17）

個人tmpのanalyzerコピーで2509/2977/3005、4政策×5回の較正を作り、event単位50/50で未使用側を比較した。BH2 raw timeが一つだけの条件に加え、既存Time0のraw時刻選択で先に基準を固定する条件も試した。raw countが複数でもTime0が一つに決められることを区別する。参照・BHT群は反復前に固定し、補正後0最近傍へ選び直していない。

全政策を同じTime0先決の検証群で比較すると、一括置換を支持する結果ではなかった。Time0先決・BH2群平均の方式は、2977でch間のずれを抑えたが幅はほぼ同じ、2509/3005ではhalf68が全組み合わせ方式より約5ps悪化した。0からの共通offsetが小さいことと、幅・ch差・shapeが良いことは別に判断する。十分な件数でもFitが失敗するchがあり、値が変わらないことを収束と扱わない。

4学習modeのnative入力TH2を照合し、最終候補10件を各30,000raw event再decodeして個別hit補正時刻が再現することを確認した。未使用event混入なし、map不変、unsupported/他検出器のparam保持も照合。元側のD5 libraryの並行再buildは実験へ取り込まず、私有snapshotで固定した。本番ソース・PHC・journal・承認状態にはこの試験を適用していない。

詳細と7ページ図: analyzer docs/hodo/phc_unique_group_trial_20261117.md、docs/hodo/report/phc_unique_group_trial_20261117.pdf。正本・再現用sourceと全候補: /group/had/sks/Users/sryuta/tmp/phc_unique_group_trial_20261117/。次はFitの識別性・初期値・振幅範囲と、独立な対応付けの評価が必要。本試験だけで自動採用条件を緩めない。

### EventAnalyzer較正入力の方針訂正（2026-11-17、本番未実装）

今回の変更は、通常のhit窓（BHT_TDC）内で同じBHT segmentに複数の成立hitがある場合、そのsegmentをPHC入力から外すことだけ。既存の上下対応条件を使い、別segmentの同時hitは残す。PHC fit窓で候補を減らして一意にしない。

BH2自身のhit選別・組合せ・重みは従来どおり。BH2をTime0の1hitに固定したり、BHTをevent平均・中央値・代表hitに置き換えたりしない。除外したBHTを参照するT0/BTOF PHC Fillは減るが、BH2独自の選別を追加するものではない。

既存設定では従来動作を維持し、任意設定で明示的に有効化した場合だけBHTの選別を適用する。hist追加、reader切替、必須の外部pair mapは導入しない。CVC/FTOF・T0_TimeOffset・通常QA・TTreeは保つ。

現行UNIQUEBHTをPHC固定で保存済み6 runに適用して入力混入を検証した。同じBHT segmentの異なる時間entryがfit用TH2へ混ざる組はU/D 7,003/7,037→0/0、較正対象eventは440,536→440,530（減少約0.00136%）。通常hit窓内の実際の多重hitもnative再decodeで非採用を確認した。BH2が複数ある組合せは従来どおり残す。PHC再fit・品質改善は未検証。Gitの既定はUNIQUEBHT=0、ユーザーのローカル試用は1。詳細はanalyzer docs/change_requests/done/hodo_phc_multihit_amplitude.md。現行条件の図は docs/hodo/report/uniquebht_mixing_check_20261117/uniquebht_mixing_check_20261117.pdf。


### 共有補正の表し方（2026-11-18 study）

平均係数を作る代わりに、使えるchのデータから共有形状を直接fitし、振幅1で補正を0に規格化してch別の一定offsetを分ける方法が候補。Type1の既存p0/p1/p2で表せるので、新しい必須histやparam形式は不要。BHTで有望な一方、BH2の一律共有は幅を悪くするため、既存の有効な個別補正を優先する。これはまだ本番未反映。

既存issue30の今回の照合では、古いstudy ROOTは既に暫定BH2補正を含むことをembedded HDPRMから確認した。補正済みデータの平坦さを原因解明の証拠にしない。単hit BH2の保存trackに限り、元のtime0係数へ戻した残差のsegment依存も再構成した。元係数での再decodeと飛行距離仮説の検証は未実施で、issueは未解決。


### 共有補正の手動設定を優先する（次期仕様・2026-11-18合意）

共有補正をBHT/BH2/CVCへ実装し、将来HTOFへ接続する際にも、手動指定を自動処理で上書きしない。

1. `calibration/scripts/phc_conf.py` に該当run・粒子suffix・検出器の指定があれば、それを最優先で読む。既存の `limits_dict` の指定を維持する。
2. 指定がない場合だけ共有元chの候補を自動提案する。自動fit・反復・resume・auto実行の結果を `phc_conf.py` へ自動保存しない。
3. 設定を更新するのは、ユーザーがファイルを編集した場合、またはSlackで範囲等を明示的に指定・変更して保存した場合だけ。
4. 自動提案でその回を実行・採用する操作と、手動設定として保存する操作を区別する。自動提案の採用だけで恒久設定を作らない。自動結果の実行履歴は別途保存する。
5. Slack/PDFには「phc_conf.pyの手動設定」か「自動提案」かを表示する。手動範囲で共有元を作れない場合はその旨を表示し、指定を勝手に拡張・置換しない。

これは次期共有補正の設定・UI仕様。既存の手動range優先は現行にもあるが、新しい共有fitや新UIを実装済みという意味ではない。設定ファイルの名称は `phc_conf.py`。


### 手動設定の読み取り・保存を修正（2026-11-18、共有PHCの前提整備）

Slack側の範囲読取と保存処理を、通常のliteral辞書として扱う形へ修正した。一重/二重引用符、複数行、コメント、list/tupleの範囲に対応し、コメントアウトされた指定を有効設定と誤認しない。重複key・不正な範囲・構文エラーは未指定として自動選択へ流さず、設定エラーとして扱う。辞書の宣言後にPythonコードで動的に書き換える記述は、Slack側では未対応として明示的に拒否する。

明示的なCustom保存では対象keyの値だけを更新し、他の範囲や辞書・コメントを保持する。共有ロック下でread-modify-writeし、一時ファイルからのatomic置換で保存するため、複数の明示保存が重なっても他の指定を消さない。保存失敗時は元ファイルを残す。同じ値の再保存ではmtimeも変えない。

自動提案・確認済み状態の保存は実行用JSONだけを更新し、phc_conf.pyは変更しない。実ファイルの39指定は読み取りだけでPythonのliteral定義と一致し、内容不変を確認した。30テスト成功。本番のphc_conf.pyにあるユーザーの未commit編集はそのまま保持した。

これは既存設定の扱いを堅くした第一段階。新しい共有曲線fitと、そのための自動提案を一時採用する新UIはまだ実装していない。

## KEKCCのlocal実行用SSH鍵

analyzerの新版runmanagerでは `--local` も実行ノードへのSSHを使う。開始前に、起動ホスト（今回cw05）で `~/local/bin/rmssh-start` を実行してpersistent ssh-agentの鍵を有効にする。鍵が期限切れの場合も同じ手順で更新する。`--auto` は較正の承認操作を省く指定であり、OSのSSH認証は別途必要になる。非対話batchを鍵が無いまま開始すると、decode前の `rmssh-start` で認証待ちになる。

## PHC反復時のUNPACK比較

PHC v3はADC/T0・USER・CMAP・DIGIT・UNPACKとraw hit集団を固定して比較する。runmanagerが毎decode生成するUNPACKのschema参照については、`runmanager/tmp/tmp*/` の一時ディレクトリ名だけを正規化する。XMLの制御値、参照先のファイル名・それ以外のパス、元のschema内容は比較対象に残す。schemaが読めなければ検証を省略しない。

フィンガープリント方式を変更する前のv3系列はそのまま継ぎ足さず、履歴とパラメータを退避して新系列で測り直す。ADC/T0が完了済みならその値を保ち、PHC初期snapshotを戻してPHCだけを再実行できる。入力変更で止まった場合は、理由に表示するparameter名・detector名を確認する。変更検知をcontinueで迂回しない。

## run別のAll入力とπ用パラメータ

`calibration/config/hodo_input_selection.yml` は入力ヒストの選別を指定する。2514/Piの `histograms: All` は、既存の無suffixヒストを読み、既存の `HodoParam_run02514_Pi` / `HodoPHCParam_run02514_Pi` へ保存する指定。Piは較正パラメータの参照粒子であり、入力がPiタグで選別済みという意味ではない。登録のないrunとKは従来どおり。analyzerのPID、ROOT branch名、元のAll/Pi/Kヒストは変更しない。

`peak_window_ns` は補正後BTOFの主ピーク評価範囲（BHT/BH2、FTOF時はCVC）を固定する。全profile・全fill数・裾・軸外・raw hit signature・新しい非有限時刻も引き続き監査する。主ピーク内の件数が許容幅以上に失われた候補は自動採用しない。範囲を狭めたり、別の山へ移して幅だけを良く見せる比較は不可。

raw PHC Fitの範囲は時刻の符号・参照が異なるため、`fit_time_windows_ns` にBHT/BH2/T1等ごとに指定する。All ADC/T0後の分布で主ピークを確認してから設定し、比較系列の途中で変更しない。未指定の検出器がある場合はPHC Fit前に停止する。通常のrunへこの範囲を適用しない。

All FitのROOT出力には入力選別と出力粒子を記録する。All設定で旧Pi Fit結果を流用しようとすると、ファイル名が一致していても書込前に停止する。QA bookの表紙とSlackには「入力All（PID選別なし）/ 出力Pi」、Webの一覧と調整画面にもAll入力を表示する。Webのヒスト・preview・Write後の再実行は同じ入力選別を使い、旧入力で保存したFitは読み替えない。

AllのT0は `t0_fit_window_ns` でraw `T0_seg*_TimeOffset` の対象ピーク探索範囲を指定する。2514ではADC後の分布から `[0, 3] ns` とし、その範囲の局所ピークへGaussianを初期化する。100 fills以上のチャンネルでは選んだFitの失敗を更新へ流さず停止する。Webの明示設定があればそちらを優先する。低統計の従来の平均値による推定は残り、成功したGaussianと同一視しない。

2514の別の山をπ・μ等と同定したわけではない。π専用beamという運転情報をもとに較正対象ピークを明示し、他の山を含む全分布もQAに残す。run02514のAll T0初回実行は終了コード0でも一部にFit失敗・混合ピークを含んだため、主ピーク指定を追加して再実行する。通常2491/KのT0は修正前後で全出力branchの値が一致した。

2514の対象ピークを指定したT0再実行と新decodeは正常終了。raw PHC Fit範囲をBHT `[-2, 1]`、BH2 `[-0.5, 2]`、T1 `[-2, 0.8] ns` に固定した（補正後BTOF評価範囲とは別）。AllのQAにはnative Fitの拡大図に加えて全軸のT0分布一覧を含め、別の山とflow数も表示する。主要7chのT0 Fit成功、実BHT/BH2 All PHC fit・共有fallback生成を私有出力で確認した。反復・採用後の本番検証結果は別途確認する。

### run02514 PHC反復の現在地（2026-11-21）

既存の最終判定は `retained_initial` で、round 0のPHC定数を保持している。round 1–3の総合幅はround 0の0.41545 nsに対して0.53710、0.51777、0.51085 nsで、いずれも狭くならなかった。各候補はT1の中心移動でも比較不可と判定された。

T1のglobal TOF中央値はround 0の+0.0444 nsから、round 1 +0.1875 ns、round 2 +0.5143 ns、round 3 +0.5000 nsへ移った。ただし、T1の全2,176 fill中1,767（81.2%）がTOF軸外で、half68幅は全roundで算出できない。したがってこの中央値をT1の主ピーク中心と同一視できず、中心移動の判定にはこの統計上の制限がある。

round 0–3でT1のPHC定数行は同じだった。analyzerのCTOFはBH2の補正時刻 `CTime0` からT1の補正平均時刻 `CMeanTime` を引くため、T1分布はBH2側の補正にも影響される。一方、round 1–3のBH2共有PHCモデルは `shape_at_limit` で不成立だった。既存の総合記録だけでは、T1中央値の移動を有効なBH2補正またはT1自身のPHC定数へ帰属できない。

次に再検証する場合は、BH2/T1の個別fitとTOF分布を同じ入力・選択で追い、T1の軸外を含む品質指標を確認する。今回の記録から追加補正を採用しない。根拠は `results/calib/run02514/hdphc_rounds/{comparison.json,adoption_validation.json,journal.jsonl}` と各roundのPHC parameter snapshot.

### HodoグループのHDPRM停止と再実行（2026-11-24）

グループ1（代表run 2168）は、最初の停止原因だった古い `BHT_HDPRM` のfit状態枝不足を解消した。HDPRM/T0/HDPHCで使うHodo実行ファイル13個を現行ソースで再ビルドし、BHT・BH2・BAC・KVC・T1の必要枝を確認した。グループ1は既存の結合Hodo ROOTでfitをやり直し、`update_param.py` の枝不足エラーは出なくなった。

ただしKVCのseg6/seg7でTDC異常が2/8（25%）検出され、パラメータ更新は行われなかった。QA PDFも `results/img/run02168` に書き込めず保存されず、HDPRMは終了コード3で保留中である。`HodoParam_run02168_K` は変更していない。KVCの確認とPDF出力先の復旧が必要。

グループ2（代表run 2177）は再ビルド後のHDPRMを使う再実行がdecode中。完了結果は未確認であり、別途確認する。DC用バイナリ、本番パラメータは変更していない。

古いSlack確認投稿は現在状態と照合し、停止・再実行済みのボタンを無効化した。4件のBcIn最終承認待ちは承認journalとSlack操作記録に承認実績がなく、承認済みには変更していない。QA内容のhashが変わった3件は最新の確認依頼を作り直したが、常駐botが旧コードの間は誤操作を避けるためボタンを一時無効にした。cw05のbot再起動後、status botが最新hashのボタンを再掲する。run2168はQA PDF更新失敗があるため承認を保留し、操作ボタンを無効化した。

一時物の棚卸しでは、2026-11-23の旧 `/group/had/sks/Users/sryuta/tmp/calib_2168_2180`（195 KiB）だけを削除した。新しい `/group/had/sks/Users/sryuta/tmp/calib_2168_2180_physics`（215 KiB）と共有 `runmanager_local` は、最近の実行または稼働中の可能性があるため保持した。


### 現状追記（2026-11-24）

グループ1（代表run 2168）とグループ2（代表run 2177）のHDPRM QAを、既存の結合Hodo ROOTから再生成した。5検出器それぞれのPDFと結合PDFが作られ、Slackへの投稿も確認した。QA manifestはそれぞれ `20261123T174249Z_9659815b` と `20261123T174422Z_a973e444` に記録されている。

このときは `--debug` を使ったため、終了コード4はdebug実行の結果であり、通常の較正段を完了した意味ではない。両方のHodoParam SHA-256は `1f6717fffebd53a3d0a15d4640f58a6cf6dd4a888dd5332185d260ea8e9fd4b0` のままで、パラメータ変更はない。dispatch stateはグループ1が `hodo_hdprm` rc=1、グループ2が `hodo_t0` rc=0で停止しており、再開していない。グループ2のKVC許容は「physics run は KVC veto でヒット少、KVC は許容」というユーザー判断がhold journalに記録されている。グループ1にも同じ方針を適用することを記録したが、状態を進めてはいない。

2026-11-24の確認時点でrunmanagerの対象タスクはすべてDONEまたはTERMINATEDで、進行中のものはなかった。2172はTDC処理が0/4・0/2 segmentでTERMINATEDとなり、該当QA PDFがない。run 2177 BcOutのDRIFT PDFはファイル自体はあるが、fit開始時から更新されていないためQA sealに失敗し、最新結果としては確認できない。ほかの停止・確認待ちレーンでは、現在段に対応するQA PDFが見つかった。

旧承認・確認投稿は中止表示へ更新したが、cw05上の古いstatus botが同じ最終承認待ち投稿を再掲した形跡がある。再掲を止める修正をmyanalysisへ入れた。中継役がcw05のbotを再起動するまでは、投稿が再び出ないことを保証できない。今回の再起動・再較正は行わない。

### Hodoグループ機能の参照範囲監査（2026-11-24）

現状との差分（2026-11-25追記）: 以下は監査時点の記録。代表runのWeb入力は「グループHodoの手直し」の対応を反映済み。BH2 ADC／T0画面のグループ表示と入力・保存先の明示も追加した。停止・承認・台帳の状態同期は別の修正として扱う。

この節はコードと設定の読み取り監査であり、較正レーン、パラメータ、KVCフラグ、QA、Slackの状態は変更していない。現在の2グループは、グループ1が代表run 2168と5 run（2168, 2170, 2171, 2173, 2174）、グループ2が代表run 2177と4 run（2177–2180）である。どちらもHodoの入力ROOTを結合し、Hodoパラメータは代表runへ保存する設計だが、補助情報の一部はrun単位のままで、参照範囲が一致していない。

| 対象 | 実際に使うrun・ROOT・パラメータ | 記録・表示先 | 不一致・注意点 |
|---|---|---|---|
| `hdprm` | グループ全runを代表runの設定で個別decodeし、Hodo ROOTを1本に結合する。fitは結合ROOTを使い、`HodoParam` は代表runへ書く。 | fit出力、QA manifest、検出器別PDF、結合PDF、Slackスレッドは代表run名。manifestには結合入力とグループ名が記録される。 | Slack本文にはグループ名・全メンバーが見えず、代表runだけの単独解析と誤認され得る。Webの手直しは単独run ROOTを読む。 |
| `t0` | `hdprm` と同様に全runを代表run参照でdecode・結合し、代表runの `HodoParam` を更新する。`fit_override_t0.txt` も代表runの設定から作る。 | QAとSlackは代表run。 | `collect_t0` は `calib_locks` による行除外を呼ばない。T0のoverrideはfitへ渡るが、保存したlockがT0書込みを保護するとは限らない。 |
| `hdphc` の各round | 各roundで全メンバーを再decodeし、結合ROOTを作り直してから代表runのPHC fitを行う。fit範囲設定は代表runをキーに読む。 | roundのjournal・候補snapshotはグループディレクトリ。PHCパラメータとrun単位のdispatch stateは代表run。round QAは代表runのPDF・Slackスレッド。 | group journalとrun状態が別の場所にあり、resume時にグループ設定・環境を取り違えない確認が必要。非代表runのPHC範囲設定は共有fitへ使われない。 |
| `adopt` と採用後decode | group journalからroundを選び、代表runのPHCを復元する。その後、全メンバーを再decode・再結合して採用値の評価とQA-only fitを行う。 | round選択はグループ、パラメータとQA manifestは代表run。 | グループ所属・代表run・採用round・最後に結合した全入力の対応を一か所で確認できる表示がない。 |
| Webの手直し | `mip_web` と `hodo_fit_web` は選択したrunの `runNNNNN_Hodo.root` とrun別fit ROOTを読む。Write/Adoptも選択runのoverride・パラメータへ書く。 | `fit_overrides.json`、flat override、Web作業記録は選択runごと。 | 代表runでWebを開いても結合ROOTではなく代表run単独の分布を見て手直しする。非代表runで編集すると、共有fitに使わないrun別パラメータを変更し得る。グループ中のWeb手直しは参照先が明示されるまで避ける。 |
| `fit_overrides` | JSONとC++ flat設定はrun単位。グループfitでは代表runの設定だけをfitへ渡す。 | `results/calib/run<run>/fit_overrides.json` 等。 | 非代表runに保存したoverrideはグループfitへ反映されない。共有設定の正本が代表runなのかグループなのかを明記する必要がある。 |
| `calib_locks` | ロック記録はrun単位。現在、HDPRM書き込み時に代表runのlockだけを参照する。 | 代表runの `fit_overrides.json`。 | 非代表runのロックは共有Hodo fitを保護しない。呼び出しを確認できたのは `update_hdprm` の経路で、T0/HDPHCまで同じ効力があると見なせない。 |
| `channel_flags` と書込み・承認ゲート | フラグはrun・mode・detector・channel単位。グループfitの実行runが代表runなので、代表runのフラグだけがHodo更新に見える。 | 代表runの `channel_flags.jsonl` とhold記録。 | `run_dcprm.do_drift` はmodeを指定せず `write_blocked(run)` を呼ぶため、代表runのHodo KVC flagがDC driftも止める。最終承認も現在はそのrunの全open flagを確認するため、DC承認まで止め得る。反対に非代表runのflagは代表runのグループfitを止めない。グループ2では以前のhold承認記録があっても、現在のKVC `needs_review` 行は残っている。hold承認とchannel flagの解決は別記録である。どのゲートも対象modeとlaneに限定する必要がある。 |
| QA PDFとSlack | PDFは結合ROOTから作るが、ファイル名・保存先・manifestのrun番号・Slack threadは代表run。 | `results/img/run<代表>/` と代表runのSlack thread。group専用Slack state pathは定義されているが、現在のコードから利用箇所を確認できなかった。 | manifestのgroup metadataだけでは、SlackのタイトルやQA本文を見た人にグループ範囲が伝わらない。 |
| 再decodeと進捗 | 各段・PHC round・adopt後に全メンバーを再decodeし、各runのHodo ROOTを代表run名の結合ROOTへ作り直す。DC/BcIn/BcOut/D5の処理はrunごと。 | グループ状態は `results/calib/hodo_groups/<group>/status.json`。Run Ledgerは同じグループ状態を全メンバー行へ表示し、DC/D5は各run状態を表示する。 | LedgerのHodo状態と代表runのlane state、Slack親投稿が異なる状態源を使う。段階失敗時にどの状態を正とするかを明確にする必要がある。 |

コード上の根拠は、`calibration/scripts/calib.py::do_list`、`calibration/scripts/iterate_hodo_chain.py::stage_prepare_and_decode` / `run_hdprm_stage` / `run_t0_stage` / `run_hdphc_one_round` / `run_hdphc_adopt_stage`、`common/lib/hodo_group.py::input_path` / `merge_inputs`、`common/lib/hodo_hdphc_rounds.py::rounds_dir` にある。fit・更新・QAは `calibration/scripts/run_hodo.py::fit_and_update` / `do_t0` / `after_qa_merge`、`common/lib/hodo_qa_pdf.py::source_paths` / `merge`、`common/lib/slack_notify.py::post_hodo_qa` が参照先を決める。Webと設定は `calibration/mip_web/mip_web.py`、`calibration/hodo_fit_web/hodo_fit_web.py`、`common/lib/fit_overrides.py`、`calibration/scripts/update_hdprm.py::_drop_locked`、`calibration/scripts/update_param.py::collect_t0` を確認した。停止ゲートは `common/lib/channel_flags.py`、`common/lib/calib_approval.py::write_blocked`、`calibration/scripts/calib_dispatch.py::do_approve`、台帳表示は `common/lib/run_ledger.py::hodo_group_memberships` を確認した。

#### 整理案と優先順位

1. **先に停止範囲を正す。** パラメータ書込み・承認の判定を、少なくともlaneとmodeに結び付ける。HodoのKVC `hdprm` 確認がBcIn/BcOut/D5の更新や承認を誤って止めず、逆に対象Hodo段階の未解決フラグは通さないようにする。今回見つかった `do_drift` と最終承認の両ゲートを一緒に確認する。
2. **グループを状態・QAの正式な単位として見せる。** QA manifest・PDF表紙・Slackタイトルと本文へ、group名、全member run、代表run、stage、結合ROOTの識別hashを表示する。Run LedgerとSlack親投稿で同じgroup statusを参照し、代表runの個別laneと混同しないようにする。
3. **手動設定の所有範囲を決める。** 初期案は、共有パラメータを代表runが所有することを画面で明示し、非代表runからのWeb書込みを防ぐ。後で必要になればWebをgroup-awareにし、結合ROOTとgroup単位のoverride/lockを扱う。単独run Webが共有fitの代理になるとは扱わない。
4. **再開時にgroup入力を検証する。** すべてのmemberが指定どおりの参照パラメータでdecodeされたこと、結合ROOTがその全入力から作られたこと、round journalと採用paramが同じgroupに属することを、fit・resume・adopt前に照合する。失敗・途中停止のQAもgroup/stage単位で残す。
5. **境界の回帰テストを追加する。** 代表・非代表、Hodo/DC/D5、各mode、Web手直し、lock/flag、round再開、Slack/QA表示を分けて確認する。既存の単独run手順のbranch・パラメータ・QA形式は維持する。

この優先順位は監査結果に基づく提案であり、グループ運用のコードや状態はまだ変更していない。KVCの許容記録を含む稼働中runの状態変更、Hodo/DCの再開・再fitは、方針を確認してから行う。

### グループHodoの手直し（2026-11-24）

グループのHodo分布を確認・fitするときは、グループ設定に書かれた**代表run**を指定する。結合ROOTは `scratch_root/hodo_groups/<caliblist名>/run<代表run>_Hodo.root` に保存され、代表runの単独ROOTではなくこのファイルを入力に使う。対象runを個別に処理するBcIn・BcOut・D5の流れは変わらない。

```bash
# 代表runの結合入力でHDPRM / T0 / HDPHCをfitする
./calibration/scripts/run_hodo.py <代表run> hdprm
./calibration/scripts/run_hodo.py <代表run> t0
./calibration/scripts/run_hodo.py <代表run> hdphc

# HDPHCの保存roundを採用し、グループ全runを再decode・再結合する
./calibration/scripts/adopt_hdphc_round.py <代表run> <round> --decode
```

2026-11-25追記: BH2 ADC MIP／T0のWeb手直しは、PC/WSL側で起動する。

```bash
~/calib.sh <代表run>
# Kを指定する場合
~/calib.sh <代表run> --kaon
```

一覧または画面上部でグループ名・代表run・メンバーを確認する。`hodo_fit_local.sh` は別の簡易画面なので、このBH2手直し画面の起動コマンドと取り違えない。

`run_hodo.py` と両Web画面は設定からグループを自動判定する。BH2 ADC／T0画面ではグループ名・メンバーと入力ROOT・Fit結果ROOT・保存先を確認できる。手直し値（`fit_overrides.json` とC++向けflat設定）は共有パラメータの所有者である代表run側に保存される。HDPHC round採用時は全メンバーを代表runの参照設定でdecodeし直してから、同じ固定場所へ結合する。`adopt_hdphc_round.py` では必要なら `--group-config <caliblist.yml>` を明示できる。

グループ設定が重複して代表runの所属先を一意に決められない場合は処理を停止する。グループ結合ROOTがまだ作られていない場合は通常のrun単独ROOTへ黙ってfallbackせず、fitを開始しない。グループの手直しをする際は、非代表runではなく代表runを選ぶ。

Webを開いたまま入力先が変わった場合、次の要求で現在のグループ入力へ追従する。実際の入力が変われば既存のfingerprint照合で古いFit成功記録・仮保存を失効させる。入力ファイルが同じまま表示用メタデータだけ変わった場合は、有効な調整を破棄しない。Python側の更新はWebサーバーの次回起動時に反映される。既存サーバーへ再接続するだけの経路では古いPythonが再利用されるため、サーバーを起動したPC端末で終了して起動し直すか、未使用の別ポートで新しく起動する。較正ジョブ自体の再起動は不要。


## 検出器別HDPRMのWeb手直し（2026-11-28）

PC側の ~/calib.sh を起動し、Slackの対象チャンネルのリンク、または入口の保存済み結果一覧から開く。画面上部の「検出器」「調整項目」で切り替える。同時描画は最大12チャンネルで、残りはページを送る。BH2 T0は従来どおり「校正段階」で切り替える。

| 検出器 | 手直しできる項目 |
|---|---|
| BH2・T1・CVC・SAC3 | ADC MIP、TDC peak |
| BHT | ToT peak、TDC peak |
| BAC | ADC pedestal（PMT 0–3とSUM 4）、SUMのTDC peak |
| KVC | ADC pedestal（a/b/c/d/S）、各segmentのSUM TDC peak |
| SFV | TDC peak |

TDC peakはraw TDC channel、T0 offsetはns。両者を取り違えない。TDCはGaussianのp0/p1/p2、その他はGaussianまたはLandau＋定数背景のp0/p1/p2/p3を調整する。平均値による採用は従来のADC MIPだけに対応する。範囲は右ドラッグ、初期値は細かいスライダーと数値入力で調整できる。ピークの縦点線は描画した曲線の最大位置を示す。

BH2 ADCとT0は従来の保存済みヒストグラム／fitを表示する。その他のHDPRMは、保存済みQAの入力token・粒子・Hodoグループと現在の入力ROOTを照合し、その入力に保存済みの手直し条件または従来の自動fitを読み取り専用で適用して表示する。この再計算では較正定数やQA PDFを更新しない。表示には再計算であることを明記し、失敗したfitを成功した曲線として描かない。BAC/KVCはproductionと同じ全eventのヒストグラムを使う。

Fitに成功 → このchを仮保存 → Write前の確認 → Write、の順で操作する。仮保存はrun・粒子・HDPRM段階で共通のため、KVCからBACへ切り替えても残る。触っていないチャンネルは保存しない。書き込む項目は fit_overrides.json の fit/検出器/hdprm/チャンネル/項目_fit/粒子。C++には fit_override_hdprm.txt と E72_HDPRM_FIT_OVERRIDE で渡す。既存のBH2 MIPとT0の形式は維持する。

要確認で止まっている場合は、対象全チャンネルの成功した試fitを仮保存する。未知の要確認項目や人間が付けた未解決フラグは勝手に解除しない。Writeは成功した対象だけを「手直しして再fit」として解決し、同じHodoレーンのHDPRMを再実行する。productionで手直しfitが失敗した場合は、古い値を保持したまま成功扱いせず要確認に戻す。再実行後も新しいSlack QAの手動承認が必要。Writeだけで次の較正段階へは進まない。

例: run2177のKVC TDCを直接開く場合

    http://localhost:8767/?run=2177&particle=K&mode=hdprm&detector=KVC&quantity=tdc

回帰テストは tests/test_hodo_tuning.py。実データの読み取り専用プレビュー記録は /group/had/sks/Users/sryuta/tmp/calib_web_detectors_20261128/ に保存した。Python変更を使うには ~/calib.sh を起動している端末で一度終了し、起動し直す。


### Web手直しの品質確認とWrite（2026-11-28）

BH2に加え、BHT・BAC・KVC・T1・CVC・SAC3・SFVの対応項目を検出器／調整項目から選びます。右ドラッグは範囲指定、左ドラッグは表示の拡大または移動です。範囲指定だけではFitしません。数値入力と細かいスライダー操作も使用できます。

編集画面の上にも「Writeする内容を確認」があり、一覧に戻らず確認へ進めます。未保存の編集があるときは、仮保存して進む／破棄して進む／編集を続ける、から選びます。Writeするのは仮保存した対象だけです。自動進行のセッションや別の較正段階からはWriteできません。

手動Fitでピークが選択範囲の端に張り付いた場合や、幅が制約の端に達した場合は、ROOTの数値ステータスだけで成功とせず仮保存を止めます。ピーク両側を含む範囲と初期値を調整してください。このチェックは検出器の時間windowを変更しません。失敗した手動FitもQA ROOT/PDFを作り、PDFには赤字のREJECTEDを表示し、失敗曲線・ピーク線を正常な結果として描きません。

Write後は対象段階を再実行し、新しいQAをSlackで確認します。手動Fitの失敗や、MIPの前提となるpedestal不良で更新対象の行が作れない場合は、その段階のパラメータ更新全体を止めます。必須T0 Fitの失敗も同様です。PDFが生成できたことと、較正値を採用できたことは別に判定します。

「較正値を固定中」の対象はWriteできません。固定を解除するか、その対象の仮保存を取り消してください。保存済みの手動設定があっても、明示的に固定した較正値は保持し、ほかの対象の更新を妨げません。再実行の途中で固定された対象も、Web上で変更反映済みとは表示しません。T0 offsetでも固定を尊重します。

隔離環境でC++ Fitからパラメータ更新・QA生成・新しい手動確認待ちまで通し試験を行い、Firefoxのマウス操作も確認しました。実runの較正値採用・物理品質の承認はこの試験に含みません。


### 保存済み不合格FitのWeb表示（2026-11-28 追補）

BH2 ADC MIP／T0 offsetの保存済み結果でも、ROOT statusが0や4000という理由だけでは曲線を再表示しません。保存されたsuccess判定を優先し、不合格なら曲線・ピーク点線を表示せず、不合格である旨を説明します。調整に使う初期値は残します。低統計によるFit未実施、成功Fitの表示、編集時の解析関数プレビューは維持します。


### 接続切れ・再実行中断からの復旧（2026-11-28）

Writeの前に、設定保存と再実行準備の記録を残します。Webが途中で終了しても、再接続時はこの記録と実際のレーン状態を照合します。応答が失われたWriteは自動再送しません。二重クリック・再送で再実行を重ねず、保存前に中断して入力が変わっていなければ仮保存を残します。

接続に失敗すると日本語で案内し、初回読み込みに失敗した場合も接続が戻れば一覧を描画します。状態取得は10秒、操作の応答は120秒でタイムアウトさせ、画面が操作中のまま固まることを防ぎます。Webを再起動して接続セッションが変わった場合は、ページを再読み込みしてください。未保存の編集は復元できませんが、仮保存した内容はサーバーに残ります。

状態ファイルの欠落・破損・読取失敗は一時的な復旧を待ち、120秒以上続けば「確認できない」と表示します。同一ホストのworkerはホスト名・PID・プロセス起動時刻で識別し、PID再利用を稼働中と誤認しません。古い形式でも、そのrunのdispatcherとして確認できた同一ホストのプロセスは識別します。

新規起動workerは共有領域のworker_heartbeat.jsonを10秒ごとに更新します。別ノードでも記録を読めます。生存記録が120秒以上更新されない場合や、継続して取得できない場合は通知します。通信障害とプロセス終了は区別し、別ノードの終了を推測して再起動しません。この生存記録はファイル更新だけで、台帳やSlackの定期送信を増やしません。

Webの失敗表示は、実処理を停止・再開したことを意味しません。Slack、ログ、実プロセスを確認し、必要な停止確認後に明示的に再開してください。終了を確認できる古い確認待ちworkerについては、利用者がretryを指示したときにそのレーンを再開します。識別できない旧形式・別ノードのworkerがある場合は確認未了として扱い、自動で重複起動しません。

run2177のKVC seg5/6/7は、現時点では物理QAの判断待ちです。元ROOTの自動Fitは不成立、手動範囲でも特にseg7は範囲依存・Fit失敗があり、今回の復旧実装で自動採用していません。


### 検出器の選択とWebの再利用（2026-11-28）

KVCを開くときは「校正段階: Hodo ADC / TDC」「検出器: KVC」「調整項目: TDC peak」を選びます。検出器の選択は校正段階の右隣です。BH2 T0 offsetの段階ではBH2だけを扱います。結果ファイルが無い検出器は「結果なし」として無効表示します。

画面の定期更新中も、開いている検出器・調整項目のメニューと選択途中の値を保持します。変更の無いoptionsは作り直しません。古い画面が残っている場合はCtrl+F5で再読み込みしてください。仮保存していない編集には注意してください。

同じノード・ポートに現行の較正Webがあれば、calib.shはそのWebを再利用します。health応答に追加情報があっても、対応versionと検出器選択機能を持つサーバーなら再利用します。旧形式や別サービス、応答不良の場合は理由を表示し、同じポートに別サーバーを重ねて起動しません。


### Fit曲線と初期の表示範囲（2026-11-28）

初期表示と拡大図は、原則としてFit／集計に使った範囲を表示します。MIPより桁違いに大きなpedestalを含めてY軸が広がり、MIPのFit線が潰れて見えることを防ぎます。「表示範囲 → 広く表示」で周辺の分布も確認できます。この切り替えは描画だけで、ヒストグラム、bin幅、Fit係数、採用値は変えません。右ドラッグによるFit範囲指定とは区別してください。

一覧の「Fit結果」は計算結果の表示です。採用・承認済みという意味ではありません。BH2／T0は保存されたFit係数を使い、KVCなどの対応項目はQAと同じ入力・条件で再計算して表示します。実run2177では係数・規格化を数値照合しました。曲線が各binの最大値を通るとは限らず、非対称なピークや裾の再現性は引き続きQAで判断します。


### 編集中の切り替えとヒストグラムのbin位置（2026-11-29）

未保存の編集がある状態で検出器・調整項目・較正段階・runを切り替えると、仮保存して進む／破棄して進む／編集を続ける、の確認を表示します。Fit・集計が成功していなければ仮保存は選べません。キャンセルすると選択欄も現在の編集対象に戻ります。すでに仮保存した別チャンネルの内容は残します。確認中に入力データが更新された場合は、その確認を閉じて新しい一覧へ戻します。

run指定でWebを起動した場合も、上部の「runを選び直す」からrun一覧に戻れます。起動時のrun指定URLと、APIの既定runの扱いは維持します。

ヒストグラムはROOTから取得したrebin後のbin境界で階段線を描きます。従来のbin中心から階段を開始する描き方にあった半binの表示ずれを修正しました。counts、Fit曲線・係数、採用値は変更しません。旧Webがまだ動いている間も、等間隔binなら中心から境界を復元して表示します。

画面の変更は仮保存後にCtrl+F5で読み込んでください。run一覧へ戻るサーバー側の修正と明示的なbin境界の配信には、元のWebを起動した端末でCtrl+Cを押し、~/calib.sh 2177 --kaonなど元と同じ指定でWebを起動し直す必要があります。再利用中の接続だけを開き直しても、元サーバーのPythonコードは更新されません。ブラウザ内の未保存編集を保護するため、今回の作業では稼働中Webを強制再起動していません。

検証: 関連71件の回帰テスト、Firefoxでの保存・破棄・キャンセルと入力更新時の確認解除、KVC/BACでの右ドラッグ範囲指定・左ドラッグ拡大・Fit失敗後の仮保存禁止を確認しました。ブラウザのFitと仮保存はlocalhostの試験データだけを使用し、Writeは実行していません。記録は /group/had/sks/Users/sryuta/tmp/calib_ui_detail_review_20261129/ にあります。本番較正の進行・承認・パラメータ採用は行っていません。


### KVC/BAC ADC曲線の関数識別（2026-11-29）

KVC/BACの自動ADC pedestal FitがLandauを選んでも、Web用の結果がGaussianと記録される不具合を修正しました。自動Fit内部の関数名（ped_l_）から関数種別を推測していたことが原因です。選択済みの関数種別を明示的に描画用の結果へ渡します。Fitの候補、選び方、係数、範囲、採用するpedestal位置は変更しません。

run2177のKVC全40チャンネルで確認し、Landau Fitの34チャンネルの表示を修正しました。残る6チャンネルは従来どおり最頻値による推定で、Fit曲線は描きません。例としてseg0 Aでは、分布ピーク135,520 countsに対し誤表示のGaussianが264,139 counts、修正後のLandauが約129,245 countsになります。全40チャンネルで係数・範囲・Fit成否・status・共分散・自由度が修正前と一致しました。

合成ROOT入力で修正前の誤識別を再現し、Gaussian／Landau／手動Landau／BAC／最頻値の5件と、Hodo手直しの関連試験を確認しました。Firefoxでも実データの複製をlocalhostで表示し、曲線とピーク点線が修正されたことを確認しました。比較図・PDF・数値記録は /group/had/sks/Users/sryuta/tmp/calib_kvc_adc_overlay_20261129/ にあります。

表示用実行ファイルHODO_FIT_PREVIEWの更新後、Webを再読み込みすると反映されます。較正本体の再実行や承認は不要です。ただしWebは実行ファイルの変更を検出して古い仮保存・未保存編集を無効にするため、編集を終えてから表示用実行ファイルを更新してください。本番の較正定数や保存済みQAを、この表示修正だけで更新することはありません。


反映確認（2026-11-29）: 修正版の表示用実行ファイルを配置し、稼働中WebのHTTP応答でKVC ADC全40チャンネルが検証済み結果と一致することを確認しました。実際のWebをFirefoxで開き、seg0 Aの分布最大135,520 countsに対し曲線最大129,244.67 counts、ピーク点線123.912 ADCとなりました。現在はページ再読み込みで修正版を使用できます。較正本体の再開・承認・定数更新やWebプロセスの強制再起動は行っていません。反映前の仮保存は0件で、状態の控えは調査記録内に保持しています。


### HodoとD5の並行実行時の入力監視（2026-11-29）

Hodo decode中にD5がDCGEOを更新すると、Hodoが不要な設定変更として再decodeを繰り返し、上限到達でexit=1となる不具合を修正しました。run2177の共通Hodo入力作成では、run2179のdecodeが3回完走した後、DCGeomParam_run02177_Kの更新を理由にFit前で停止していました。ADCのFit曲線表示とは別の問題です。

Hodoscopeの較正依存関係は、analyzerのUserHodoscope.ccにあるInitializeParameterFilesに合わせてUSER・HDPRM・HDPHCだけを監視します。decode中とFit直前の両方で同じ対象を使います。この3種類が変更されれば再decode・停止する既存の安全確認は維持し、無関係なDCGEO・DCTDC・DCDRFT・D5MTX・TPCPRMによってHodoを止めません。D5Trackingの監視対象は維持し、混在runlistでは各decodeの依存関係を合算します。未知の実行ファイルは従来の広い監視対象を維持します。

停止した共通Hodoを再開するときは、代表run2177のhodoレーンだけを対象にします。例: python3 calibration/scripts/ops.py resume 2177 --lane hodo --local。保存済みの手直し条件からHDPRMを再実行し、以後のQAは引き続き手動承認します。再開は本番操作の承認後に行い、このコード修正だけでレーンを進めたり既存承認を変更したりしません。

検証: 本番ログとanalyzerの初期化対象を照合し、実際の4runのrunlistを読み取り専用で確認しました。無関係なDC更新・必要なHodo更新・継続更新時の停止・混在runlist・D5/未知decoderの監視・Fit前のstale判定など、関連23テストが成功しました。既存の隔離Hodoチェーン試験は古いUSERテンプレート名を使っていたため、試験用ファイルだけを現行のexample/UserParam_e72_exampleに合わせました。本番テンプレートは変更していません。記録は /group/had/sks/Users/sryuta/tmp/calib_hodo_d5_dependency_20261129/ に保存しています。実ジョブによる並行再実行の確認は、再開後に別途行います。


### 入力監視の再発防止・Web経路とYAML（2026-11-29）

通常のHodo実行に加え、旧Hodo fit Webの再Fit関数とHTTPの再Fit操作も、共通のHODOSCOPE_PARAM_KEYS（USER・HDPRM・HDPHC）で入力を確認します。どの経路でも無関係なDC更新によってHodoを止めず、必要なHodo設定の更新は検出します。D5・DCの監視対象を緩める変更はありません。

Fit前の入力確認がrunlistのDEFAULT.confを見落とす問題も修正しました。各RUNのconf指定を優先し、省略時はDEFAULTから継承します。相対パラメータパスは、そのdecodeを実行したrunlistのWORKDIRを基準に照合します。これにより、共通confをDEFAULTにまとめたりWORKDIRを変えたりした場合に、更新チェックが抜けることを防ぎます。従来のfind_conf_for_rootの戻り値とread_conf_paramsの既定呼び出しは維持します。

検証は関連33テスト。YAMLのDEFAULT／個別指定の優先順位／WORKDIR／ROOT symlink／不正なDEFAULT、必要な設定更新時の確認、無関係なDC更新時に確認しないこと、旧Webの2経路、既存のdecode・D5・DC・Hodoチェーンを確認しました。実4runのrunlistについてもconfと3種類のHodoパラメータの解決先を読み取り専用で照合しました。記録は /group/had/sks/Users/sryuta/tmp/calib_dependency_guard_followup_20261129/ にあります。今回の確認のために較正を追加起動・再起動・承認していません。


### 不調ノードを除外した再開と分割出力の分離（2026-11-30）

ローカルdecodeの使用ノードを限定するときは、E72_LOCAL_NODESにcw01〜cw08のカンマ区切りを指定します。myanalysisからmyrun.pyの--nodesへ渡します。--localでない実行には適用しません。今回の再開ではcw06を除き、cw01,cw02,cw03,cw04,cw05,cw07,cw08を指定しています。起動時に接続できないノードはmyrun側で使用対象から外れます。

終了未確認の旧分割とファイル名が衝突しないように再実行する場合は、E72_DECODE_ATTEMPT_TAGに英数字・_・-だけのラベルを指定します。decodeごとに一意な名前のrunlistコピーをWORK_DIR/decode_attempt_runlistsに作り、myrunの分割ROOT・ログ・終了記録の名前を分けます。元のYAML内容、conf、粒子、最終ROOTの保存先は維持します。成功判定は新しいrunlist固有のstatと新鮮なROOTで行い、旧statや欠落した終了コードを成功扱いに書き換えません。元runlist・必要パラメータの途中変更チェックも維持します。未指定なら従来の動作です。

run2177の復旧ではops.py stopでHodo停止を要求した後、cw08側の対象myrunとiterator・workerの終了を確認しました。cw06の旧分割は接続できず終了未確認として記録に残し、正常終了とは扱っていません。新しい分割名を使うため、旧cw06分割が後から出力しても新しい分割を上書きしません。PHCの現在値が完了済み第2ラウンドの保存値と一致することを確認し、第3ラウンドのdecodeから再開しています。以後も手動QA承認です。

関連41テストで、ノード制限、一意なrunlist名、旧DONE/RUNNING記録を新しい実行の成功と誤認しないこと、設定変更時の再decode、既存Hodo/DC/D5/YAML経路を確認しました。ログと記録は /group/had/sks/Users/sryuta/tmp/calib_cw06_restart_20261130/ にあります。旧分割の終了確認が取れるまでは、旧ファイルを削除・上書きしないでください。


### PHC再実行時の入力照合と未完了ラウンド（2026-11-30）

一意な再実行名でdecodeした場合、そのラベルが埋め込みUNPACKの一時schemaファイル名にも入ります。これを実設定の変更として誤検知し、PHC更新・幅評価の前で停止する不具合を修正しました。runmanagerが生成した一時ディレクトリ内の既知のHodo schema名だけから再実行ラベルと一意suffixを除き、従来の照合値へ揃えます。decode範囲・エラーチェックなどのUNPACK設定と、schema本体の内容は引き続き比較します。手動配置したschema名や場所の変更は無視しません。

phc_input_changed、phc_input_integrity_unavailableでは、今回の更新・評価が未実施のため「次へ」を表示せず、Slack・CLIの続行操作も拒否します。実設定を変えていなければ原因解消後に同じラウンドを再実行し、実設定を変えた場合はPHC系列を再開始してください。phc_round_missingの場合はRefitで先へ進めず、未完了ラウンドまで戻す必要があります。ops.py stopで待機を終了し、worker終了を確認してからops.py rewind 2177 --lane hodo --step hodo_hdphc --index 4で保存計画の該当箇所へ戻します。このindexは保存計画の0始まりの位置で、例では第3ラウンドです。他runへ数字をそのまま流用せず、statusと保存計画を先に確認してください。履歴はrewind_historyへ保存します。

現在段階に完了記録がなければ、幅は「直近完了の第Nラウンドの参考幅」と表示します。run2177で第4ラウンドの停止通知に出た0.4830は、完了済み第2ラウンドの値でした。第3ラウンドの記録を作ったり、未実施の更新を採用済みに扱ったりしません。

検証は関連19テスト。旧・再実行schema名の同一視、実設定・schema内容変更の検出、生成場所外の名前の区別、Slack/CLI続行拒否、完了ラウンド表示を確認しました。実際の共通Hodo ROOTでも、修正後の固定入力条件が初回記録と完全一致し、保存済みラウンドが0・1・2だけであることを確認しました。調査・検証記録は /group/had/sks/Users/sryuta/tmp/calib_phc_resume_guard_20261130/ にあります。以後も手動QA承認を維持します。


### BTOF優先・T1の独立評価と独立採用（2026-12-01）

beam用PHCの新版評価（scoring version 3、通常のadopt auto）では、BTOFとT1を別々に評価・採用します。BTOFを最優先にし、T1の裾や範囲外率だけを理由にBTOFが改善した候補を全て除外しません。adopt autoは保存候補の選択方法であり、Slackの手動承認を省く指定ではありません。

| 評価・採用の単位 | 判定 |
| --- | --- |
| BTOF（BHT・BH2） | 同じBTOFを作る一組として選択。幅、中心、裾、範囲外、固定したhit集合と入力条件を確認します。 |
| T1 | 自身の候補だけを比較。評価不能・安全な改善なしならT1定数だけ更新前の値を維持し、その理由を表示します。 |

BHTとBH2を別ラウンドから寄せ集めることはしません。各検出器の定数は保存済みsnapshotの該当行を使い、パラメータを平均しません。採用候補のsnapshotと共有PHC報告のhash、channel集合、数値の有限性を確認し、対象外の検出器は初期ファイルのまま保持します。採用元のラウンド、組み合わせ後の定数hash、再decodeの照合はadoption_validation.jsonへ記録します。

「独立評価」は物理的な時刻基準まで独立という意味ではありません。T1のCTOFはBH2の補正時刻を使うため、T1定数を変えなくてもBH2更新でT1分布は変化します。そこで、まず採用するBTOF定数と従来のT1定数でdecodeします。T1にも更新候補がある場合は、同じBTOF/BH2定数を固定して更新候補を再decodeし、同じ基準時刻の従来T1と比較します。安全な改善を確認できなければT1だけ初期値へ戻し、再decodeします。差し戻しは一度に制限し、不一致を繰り返した場合は停止します。BTOFの選択をT1の都合で差し戻しません。

最終decodeでは、BTOFの全profile・segment・時刻情報が採用元の記録を再現し、raw hit集合や固定設定が一致することを確認します。不一致やBTOFの採用可能候補なしではQAを出して停止し、Slack・CLIの「次へ」では飛ばせません。T1の品質上の注意は独立して表示します。実行ファイルの異常終了やQAの送信失敗まで無視する変更ではありません。

Slackには例えば「BTOF: 第3ラウンド」「T1: 更新前の値を維持（評価できる幅なし）」と一行ずつ表示します。最終PDFにも組み合わせ、照合状態、最終ROOTの評価値を説明するページを追加します。後続ページのfit曲線は再fit診断であり、適用中の定数そのものではありません。ROOT tokenが照合記録と一致しないQAを検証済みとは表示しません。

今回の保存済みrun2177〜2180共通Hodoを再評価すると、BTOFは第3ラウンド（half68 0.47953 ns、更新前0.61679 ns）、T1は初期定数維持になります。最小幅の第1ラウンドは中心のずれで除外されます。T1は全体幅を評価できず、BTOFから分離して要確認として記録します。

実decode検証では、run2177の同じ先頭50,000イベントを初期値・第3ラウンド一式・BTOF第3ラウンド＋T1初期値の3条件で実行しました。BTOFの総fill 88,344は不変、幅は0.68530→0.51021 ns、裾は25.106→24.707%、TOF範囲外は16,988→16,984でした。第3ラウンド一式と組み合わせ後のBTOFは、profileとsegmentを含めて完全一致しました。T1は定数維持でもBH2基準が変わり、中央値は+1.248→-0.717 ns、範囲外fillは8,229→8,331となりました。このT1の変化をBTOFの改善と混同せず、別の注意事項として扱います。5万イベントの試験値と4run全体の保存済み評価値は、統計・対象が異なります。

関連143テストで独立選択、T1だけの差し戻し、BTOF不一致時のQAと停止、欠損・入力変更・snapshot破損・数値異常、Slack/PDF表示、従来経路を確認しました。古い試験fixtureのgroup未指定と戻り値の期待値が現行interfaceからずれていた6失敗は、修正前のsourceでも再現を確認してfixtureを更新しています。旧version 1/2、--ftof、明示的なadopt Nによる全体snapshotの指定は従来どおりです。HTOF・KVCのPHCへ適用する変更は含めません。

実験用の定数・ROOT・数値・比較図PDFと検証記録は /group/had/sks/Users/sryuta/tmp/calib_phc_independent_20261201/ にあります。実験では承認済みの本番定数・状態・summaryを変更していません。保存済みの承認を新方式の採用と読み替えず、本番でこの組み合わせを採用するときは採用段階を再実行し、新しいQAを確認・承認してください。


### 承認済みHodoの採用段階だけを再実行する（2026-12-01）

既に承認したHodoを新しい採用方法で見直す場合、既存の承認を新しい定数へ引き継ぎません。ops.py rewindに--reopen-completedと現在の最終QAの--subject-shaを明示すると、対象レーンの状態・承認をrewind_historyへ保存し、その承認を取り消して指定段階を停止状態へ戻します。SHAは現在の承認対象と一致する必要があり、state lock取得後にも再確認します。他レーンやcoordinatorが稼働・確認待ちなら拒否します。通常のrewindは、明示指定なしに完了・承認済みのレーンを開き直しません。

run2177の保存計画では、最後のhodo_hdphc_adoptはindex 12です。保存済み最終QAの対象SHAを確認してから、次の順で操作します。indexは0始まりの保存計画の位置なので、他のrun・別計画へそのまま流用しないでください。

~~~sh
python3 calibration/scripts/ops.py rewind 2177 --lane hodo --step hodo_hdphc_adopt --index 12 --reopen-completed --subject-sha <現在の最終QAの対象SHA>
python3 calibration/scripts/ops.py resume 2177 --lane hodo --local
~~~

rewindは再実行の準備だけを行い、resumeまでdecodeしません。今回は共有Hodoの代表run2177だけを対象にし、2177〜2180の共通入力を再decodeします。HDPRM・T0とPHC第0〜10ラウンドの記録、BcIn・BcOut・D5の承認を維持します。新しいQAと承認対象を作り、auto:falseのままSlackの最終承認を待ちます。反復を初めから回し直す操作ではありません。

関連153テストで、明示指定・SHAなし・古いSHA・lock前後の変更・稼働中の別レーンを拒否すること、承認を含む旧状態の退避、対象レーンだけの再開、旧rewind経路と独立PHC採用を確認しました。操作・検証記録は /group/had/sks/Users/sryuta/tmp/calib_phc_apply_2177_20261201/ に保存しています。


実行結果（2026-12-01）: run2177を代表とする2177〜2180の共通Hodoで、最終採用段階だけを--localで再実行し、exit=0で完了しました。BTOFは第3ラウンド、T1は初期定数維持です。4run結合後のBTOF profile・segment・時刻情報は保存済み第3ラウンドと完全一致しました。BTOFのhalf68は初期0.61679→0.47953 ns、中央値−0.00500 ns、総fill 4,440,694で、raw入力条件の一致も確認しました。

新しいrun02177_hodo_hdphc_K.pdfは81ページで、採用内訳を説明する2ページ目を画像として目視確認し、sealed PDFのhashとSlackの送信記録を照合しました。最終状態は手動承認待ちです。HDPRM、PHC反復journal、2177〜2180のBcIn・BcOut・D5の承認は変更していません。T1はBH2基準変更の影響を受け、最終中央値−0.72974 ns、half68は未評価として別に記録しています。判定・PDF確認・操作履歴の詳細は上記作業ディレクトリのfinal_review.jsonとfinal_cover_visual_review.jsonにあります。


### PHC初期評価が無効なときの停止（2026-12-12）

PHC version 3では、最初の更新前に固定入力・時刻の整合性を検証した後、初期係数と評価をround 0へ保存します。初期幅が非有限、または初期評価が無効なら、PHCのfit・係数更新・更新後decodeへ進まずCHECKで止まります。保存されたround 0の評価が無効な場合、Refitでも更新を重ねません。初期snapshotのない既存のversion 3失敗履歴は、Refitで履歴を消して途中値を初期値扱いせず、根拠を確認して系列を復旧するまで止めます。

停止理由には更新前/更新後の区別、評価失敗の理由、主検出器のTOF軸外率を記録します。軸外が多い分布では、統計が十分でも全分布のhalf68を計算できない場合があります。この保護修正はピーク評価窓・採用条件を変更せず、人間の承認も代行しません。中央ピークだけを評価する場合も、別途その範囲・中心ずれ・裾・軸外・無効hitを検証します。
