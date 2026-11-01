# TPC の時間・ドリフトの較正の分かっている問題

[[TPC-Calibration]]、[[TPC-Calibration-Procedure]] の補足。

## 内側の layer の、y に依存する残差

内側の layer（0〜9）の y の残差は、\|y\| < 40 mm ではほぼ 0 だが、\|y\| ≈ 150〜200 mm で ±1〜1.5 mm になる。layer 0〜4 と 5〜9 で符号が逆、layer 15 より外は平ら。磁石オンでは y に対してほぼ直線（layer 5〜6 で y = −200 mm に −1.2 mm、+200 mm に +1.6 mm）。

- トラックがパッドを横切る角度に依らないので、パッドの動径方向の位置ずれではない。p0 は y に依らない一律のずらしなので、時間のずれでもない。原因は決まっていない（TPCPOS か電場）。
- 標的から出るトラックでは、y の縮尺（v）の誤差とパッドの動径方向のずれが区別できない。
- 影響: BcOut の段（y ≈ 0）と trk の段（全部の y）が p0 を別の高さで決めて引っ張り合う。trk の段の layer 13 以下を \|y\| < 35 mm に限って避ける（`--trk-ywin 35 --trk-ywin-max-layer 13`）。
- layer 0〜3 は \|y\| < 35 mm のヒットがほとんど無く、BcOut の AsAd ごとの共通のずれだけで決まる。BcOut から見て磁石オフで約 −0.4 mm、オンで約 +0.4 mm のずれが残る。

## ドリフト速度が収束しない

- trk の drift の段は、毎回 layer 5〜9 に傾き a ≈ −0.0014 を見つけて v を 0.1〜0.15 % 上げる（磁石オフ）。外側の layer は 1 回に約 0.05 % ずつ下がる。
- トラックだけでは y 全体の縮尺は決まらず、トラックの fit が変化を吸収する。
- `--max-dev 0.01` で外側の中央値を固定し、各 layer を ±1 % に抑えても、内側が上限に張り付いた状態でトラックを傾け、中間の layer 10〜16 が反対向きの傾きを出し続ける。
- 扱い: `--drift-max-dev 0.01` で数組回したあと、`--no-drift` の 1 組で止める。磁石オフの layer 5〜9 は上限（外側の中央値の +1 %）、オンは上限の内側。layer 0〜4 は fit しない（0.055）。

## hit と trk の引っ張り合い

`--hit-common` と `--trk-ywin` を使っても、最後の組の offset の変化（\|Δp0\| の 68 %）は trk 0.75 ns、hit（fit したパッド）2 ns 程度残る（磁石オン）。BcOut は全体と AsAd の高さ、trk はパッドどうしの差という分担で受け入れる。再構成し直した残差の hit と trk の相関が負なら、引っ張り合いが残っている。

## 磁石オンの hit の段は近似

BcOut の直線の外挿と TPC のヒットを比べるので、磁場の中で曲がるトラックに対しては厳密でない。

## stat の json に FAILED が残っていると、起動してすぐ止まる

`iterate_tpc_calib.py` は `runmanager/stat/<runlist>.json` を見て再構成の終わりを待つ。前の起動で FAILED になった run が残っていると、次の起動の最初の確認で "DST FAILED" で止まる。

- 出し直して出力がそろっているなら、json を退避してから、その run の `stat` を `DONE` に直して起動し直す。
- json を直す前に、出力の ROOT が本当に全部そろっているか（segment の log が "Successfully completed"）を確かめる。

## 再構成の途中で binary が作り直されると落ちる

LSF の job は `bin/DstTPCHelixTracking` を起動時に読む。ほかの作業で作り直されている最中に始まった job は "Permission denied" で落ち、作り直しの前後で版が混ざる。

- 長く回す較正の Helix は、binary の固定のコピーを使う: `/group/had/sks/Users/sryuta/tmp/frozen_bin/DstTPCHelixTracking_current`（中身の版を指す symlink）。runlist の `bin` と、`bt_phase_chain.sh` などのスクリプトがこれを使う。
- 版を替えるときは、新しい版を同じ場所にコピーし、少ない事象（300 事象）で前の版と出力（tree と全ヒスト）が同じかを確かめてから symlink を付け替える。

## ログインノードで大量の segment を hadd すると遅い

ログインノードは I/O が絞られていて、2800 個ほどの segment の hadd に数時間かかる。run ごとの hadd は LSF に出す（`bsub -q s -n 4 hadd -ff -j 18 -d <buffer> <out> <segments...>`、1 run 約 10 分）。組全体の hadd（`hadd -T`、ヒストだけ）は小さいのでログインノードでよい。

## run ごとの phase の fit が失敗する

統計の少ない run・CoBo では段差の fit が失敗する（段差の位置が窓の外、収束しない、点が足りず skip）。c0 が大きく外れた値になり、`--ofs-update` の 1 回目ではその値が p0 に入る。

- `c0_table.py`、`c0_side.py`（[[TPC-Calibration-Procedure]]）で、fit の c0 と段差の外側から直接求めた c0 を比べる。
- 2 回目（`--ofs-update` なし）では 1 回目の失敗は直らない。その run を事象を増やして 1 回目からやり直す。
- ビーム貫通 run では、2 万事象で失敗した 2504・2512・2520・2524 が 5 万事象で直った（2524 は 2 回）。2514 の CoBo7 は約 −9 ns が残る。2535 の CoBo0 は出し直しても fit（−7.3 ns）と直接の値（+4.0 ns）が合わない。run 2537（約 1.7 万事象）は安定しないので TPCPOS の入力から外した。
- ビーム貫通の期間は、2601 から見て CoBo3 が +13〜+16 ns、CoBo4 が −23〜−27 ns ずれている（どの run でも同じ）。2601 の param をそのまま使うと、この 2 つの CoBo の y が約 0.8 mm・1.4 mm ずれる。
- 段差の fit が外れた (A, t_s) は、同じ期間のほかの run の中央値に置き換える。ビーム貫通 run では 8 個を置き換えた（2489 CoBo4、2500 CoBo3、2512 CoBo0・7、2514 CoBo7、2516 CoBo0・4、2535 CoBo0。A が −25〜−63 ns や −128・−248 ns になっていたもの）。元のファイルは `/group/had/sks/Users/sryuta/backup/bt_phase_fix_20261101/stepfix/`。CoBo 一律の p0（1 回目の c0）は変えていない。
- 段差の位置 t_s は、ビーム貫通の期間では CoBo3 が約 10 ns、CoBo4 が約 28 ns で、2594・2601 の値（CoBo3 が約 30 ns、CoBo4 が約 9 ns）と入れ替わったようになっている。
- K run（3774・3778）の phase は skip や外れた値が多い。

## noise pad の設定

磁石オンの最終の param は、反復の途中から noise pad を外す設定（`NoiseOffClusterTPC 1`）で fit した（最初の 3 組は入っていない）。noise pad だけの違いなので影響は小さいと見ている。
