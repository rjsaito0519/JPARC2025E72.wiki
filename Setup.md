# セットアップ

```bash
cp lib/paths_example.py lib/paths.py   # ANALYZER_DIR, PARAM_DIR, DATA_DIR, OUTPUT_DIR
./build.sh                             # → bin/
./link.sh                              # 主なスクリプトを最上位にリンク
```

decode は analyzer の `runmanager/myrun.py <runlist> [--local]`。
