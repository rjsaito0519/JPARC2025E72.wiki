# BHT ToT中央値によるHDPRM手直し

BHTのToTピークを、Webで指定した範囲の中央値に手直しできます。対象はBHT ToTだけです。従来のGaussian／Landau Fitと、ADC MIPの平均・中央値の動作は変わりません。

## Webでの操作

入口から「BHT」→「ToT」を選び、対象segとU/Dを開きます。計算方法で「統計値（中央値）」を選ぶと、範囲モードは固定になり、入力した範囲の中央値を計算します。画面と確認画面には平均・中央値・集計件数・範囲を「ToT channel」単位で表示します。これはADC値やnsではなく、`BHT_Hit_TOT`ヒストグラムの横軸値です。

中央値の計算では、指定範囲内のヒストグラムbinだけを使います。選択範囲が空なら試算は失敗し、仮保存やWriteはできません。中央値には新しい最小件数しきい値を設けていません。件数が少ない場合は画面の集計件数を見て判断してください。

Fitまたは中央値計算に成功したらチャンネルを仮保存し、Write前の確認画面で値と範囲を確認してからWriteします。方式と範囲は`fit_overrides.json`に保存され、C++用の`fit_override_hdprm.txt`には`bht-<seg>-<u|d>-tot:<Pi|K> median fixed <lower> <upper> ...`として出力されます。再度Webを開くと保存した方式と範囲が読み込まれます。

## 再実行と採用

Write後は対象のHodo HDPRM段を再実行し、新しいQAを確認します。`BHT_HDPRM`はToT結果を`tot_fit_method`と`tot_fit_valid`へ記録します。`update_hdprm.py`は`valid`な結果の`adc_p1_val`だけをHDPRMのToTゲイン行へ渡します。空範囲などで中央値を算出できないときは`valid=0`となり、そのチャンネルの行を出力しません。

## 隔離検証

2026-12-04に、現在のproductionソースを専用コピーへ置き、`paths.h`とPythonのpathsをすべてCASE内へ向けて`BHT_HDPRM`と`HODO_FIT_PREVIEW`をビルドしました。合成ROOTで7件の歪んだ分布を指定範囲から計算し、中央値50.7、平均61.93を得ました。範囲外の50件は中央値へ入りませんでした。空範囲はpreviewで`success=false`となり、実行した`BHT_HDPRM`の結果も`tot_fit_valid=0`で、`update_hdprm.py`は当該行を出力しませんでした。overrideなしpreviewは既存production binaryと隔離buildで同じ結果でした。

詳細なログと隔離生成物は`/group/had/sks/Users/sryuta/tmp/bht_tot_median_20261204/`にあります。実run、production parameter、Slack、承認状態は変更していません。

## 2026-12-04 build and review follow-up

通常の `HODO_FIT_PREVIEW` と `BHT_HDPRM` も再ビルドした。実際の本番preview実行ファイルは、隔離した合成ROOTに対して中央値50.7と空範囲の拒否を返した。通常fitの上書きなし結果も、隔離buildと一致した。`BHT_HDPRM`の本番実行ファイルは出力先がコンパイル時に本番固定されるため実データには実行せず、同じソースから隔離先専用にbuildした実行ファイルでROOTの品質枝と`update_hdprm.py`の採用行を確認した。対象行は中央値50.7を返し、パラメータファイルは書いていない。

確認画面でToT統計値を表示するときのJavaScript参照も修正し、`axisUnit()`を使う回帰確認を追加した。関連103テストとPython構文確認が成功した。稼働WebのHTTP状態も再起動後に中央値選択肢と`ToT channel`単位を返すことを運用担当が確認した。
