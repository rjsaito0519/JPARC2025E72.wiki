# TPC ヒット位置補正

TPC のパッド面上で、ヒットの位置がずれている分を補正する。analyzer の conf のキーは `TPCPOS`（map ファイル `param/TPCPOS/TPCPositionCorrectionMap_*`）。運動量の全体の目盛りは別に `HSFLDCALIB`（磁場のスケール）で合わせる。

| | 何を決める | 使うデータ | ページ |
|---|---|---|---|
| 位置 | パッドごとの、パッド面内の接線方向のずれ | ビーム貫通 run と多パイオン run の残差 | [[TPC-Position-Concepts]]、手順は [[TPC-Position-Procedure]] |
| 運動量の目盛り | `HSFLDCALIB` | K run の Λ → pπ⁻ の質量 | [[TPC-Position-Procedure]] の最後 |

- 仕組み（map の形・何を使うか・何が決まらないか）: [[TPC-Position-Concepts]]
- 分かっている問題: [[TPC-Position-Known-Issues]]

## 今の状態（2026-11-07）

| | 値 |
|---|---|
| map | `param/TPCPOS/TPCPositionCorrectionMap_e72_0`。pad ごとの (x, z) の反復（xz6）に、接線方向の項 d_t = cR² を足したもの（2026-11-03） |
| `HSFLDCALIB` | 1.020（暫定。Λ のスケールが G4 に合う値） |
| conf | `param/conf/e72/` と `param/conf/example/` の E72 の conf は、この map と 1.020 を使う（G4 の conf と磁場 off の run 2594〜2596 は除く） |

以前の候補（q1p3、`HSFLDCALIB` 1.014）は `param/TPCPOS/e72/TPCPositionCorrectionMap_e72_0_tentative` に退避した。このページから辿れるページ（Concepts・Procedure）は、q1p3 までの、接線方向だけの補正の考え方で書かれている。

詳しい記録は analyzer の `docs/tpc/README.md`（今の状態）と `docs/tpc/report/tpcpos_note_20261103/`（確定版のノート）。以前の手順の記録は `docs/tpc/archive/TPCPOS_ITER_PREP.ja.md`。
