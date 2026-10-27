# セットアップ

## パス

`lib/paths_example.py` を `lib/paths.py` にコピーして、自分の環境に合わせる。

| 変数 | 意味 | 例（KEKCC） |
|---|---|---|
| `ANALYZER_DIR` | analyzer の作業ディレクトリ（runlist の `WORKDIR`） | `/home/had/sryuta/analyzer/JPARC2025E72` |
| `PARAM_DIR` | analyzer の `param/` | `/home/had/sryuta/analyzer/JPARC2025E72/param` |
| `DATA_DIR` | decode した重い ROOT の置き場（group 領域）。各 run の「いま使う」ROOT へのリンクもここに置く | `/group/had/sks/Users/sryuta/JPARC2025E72` |
| `SCRATCH_DIR` | 途中段の decode 出力 | `DATA_DIR / "scratch_root"` |
| `DECODE_DIR` | 最終段の decode 出力 | `DATA_DIR / "root"` |
| `OUTPUT_DIR` | 軽い出力（PDF・小さい ROOT） | `/home/had/sryuta/JPARC2025E72/results` |

検出器の番号・チャンネル数などは `lib/config.py`（`SUB_DIR = "e72"` もここ）。

## ビルド

```bash
./build.sh      # CMake → .build/ でビルドし、実行ファイルを bin/ に置く
```

ROOT は analyzer と同じもの（KEKCC では `~/local/root/6.40.04`）を使う。

## リンク

```bash
./link.sh       # calibration/scripts/ の主なスクリプトを最上位にリンク
```

以下のページのコマンドは myanalysis の最上位で実行する前提で書いている。

## decode（runmanager）

decode は analyzer の `runmanager/myrun.py` で回す。

```bash
cd /home/had/sryuta/analyzer/JPARC2025E72/runmanager
./myrun.py runlist/e72/hodo_run02580.yml            # bsub
./myrun.py runlist/e72/hodo_run02580.yml --local    # cw01〜cw08 に ssh + tmux で分散
```

`--local` の詳細は analyzer の `docs/manuals/RunManager_Local_Guide.md`。
