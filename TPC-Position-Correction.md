# TPC ヒット位置補正

TPC のパッド面上で、ヒットの位置がずれている分を補正する。analyzer の conf のキーは `TPCPOS`（map ファイル `param/TPCPOS/TPCPositionCorrectionMap_*`）。運動量の全体の目盛りは別に `HSFLDCALIB`（磁場のスケール）で合わせる。

| | 何を決める | 使うデータ | ページ |
|---|---|---|---|
| 位置 | パッドごとの、パッド面内の接線方向のずれ | ビーム貫通 run と多パイオン run の残差 | [[TPC-Position-Concepts]]、手順は [[TPC-Position-Procedure]] |
| 運動量の目盛り | `HSFLDCALIB` | K run の Λ → pπ⁻ の質量 | [[TPC-Position-Procedure]] の最後 |

- 仕組み（map の形・何を使うか・何が決まらないか）: [[TPC-Position-Concepts]]
- 分かっている問題: [[TPC-Position-Known-Issues]]

## 今の候補

| | 値 |
|---|---|
| map | `/group/had/sks/Users/sryuta/tmp/debug/tpcpos/cfit/q1p3.map`（[[TPC-Position-Procedure]] の 2 段目の 3 回目） |
| `HSFLDCALIB` | 1.014（この map で Λ の質量が PDG に合う値） |

共有の `param/TPCPOS/` と e72 の conf はまだ変えていない（conf は補正なしの `TPCPositionCorrectionMap_0`、`HSFLDCALIB` 1.059 のまま）。

詳しい記録は analyzer の `docs/tpc/`（`TPCPOS_ITER_PREP.ja.md`、`report/`）。
