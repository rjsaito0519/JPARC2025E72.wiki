# TPC ヒット位置補正の手順

```mermaid
flowchart LR
    Z(補正なし) -->|残差だけ × 8| R(residual_iter8) -->|運動量を緩く拘束 × 3| S(soft1pct_iter3) --> B(HSFLDCALIB を Λ で合わせる)
```

2 段で反復する。1 段目は残差だけで大きなずれを取り、2 段目でビーム貫通の運動量を緩く拘束して曲率型のずれを取る（理由は [[TPC-Position-Concepts]]）。

## 道具

| 何 | スクリプト（myanalysis） |
|---|---|
| 反復の実行（Helix → 補正 → 次の map → Helix …） | `calibration/scripts/iterate_tpc_position.sh` |
| 1 回分の補正を計算して新しい map を書く | `analysis/scripts/tpcpos/tpc_position_update.py` |
| 評価（ビーム貫通の運動量、残差） | `analysis/scripts/tpcpos/tpcpos_iter_eval.py`（残差は非重複 chunk でサンプリング。足りなければ全件を一度だけ、多ければ間隔を広げて間引き） |
| Λ の質量（`HSFLDCALIB` を合わせる） | `analysis/scripts/tpcpos/tpcpos_lam_eval.py` |

`iterate_tpc_position.sh` は、map ごとの Helix の DST を作る補助スクリプトを呼ぶ。これらはまだ myanalysis に入っておらず、`/group/had/sks/Users/sryuta/tmp/debug/tpcpos/` にある（[[TPC-Position-Known-Issues]]）:

| 補助スクリプト | 中身 |
|---|---|
| `btskim/bt_chain.sh <label> <map>` | ビーム貫通 17 run の 1/3 の事象で Helix（LSF、500 事象/ジョブ）→ `bt17s_<label>.root` |
| `bt_recon/make_cand.sh` | ビーム貫通の全事象で Helix を流すときの runlist（`--bt-skim` を付けないとき） |
| `htof/htof_chain.sh <label> <map>` | 多パイオン 6 run のスキムで Helix → `htof6_<label>.root` |
| `lamk/lamk_chain.sh`、`lamk/lam_chain.sh` | K⁻p 弾性と Λ の確認（補正には使わない） |

各 run の Helix の conf（`param/conf/e72/analyzer_runXXXXX_dst_tpchelix.conf`）の `TPCPOS` だけを差し替えたコピーで流す。共有の conf と map は書き換えない。

## 1 段目: 残差だけ

```bash
calibration/scripts/iterate_tpc_position.sh --from map0 --iterations 8 --name residual \
    --momentum-constraint none --update-fraction 0.7 --bt-skim --zero-layers 0-4
```

- `--from map0`: 補正なし（全部 0）の map から始める。最初の Helix は先に作っておく。
- できる map: `residual_iter1` 〜 `residual_iter8`（`/group/had/sks/Users/sryuta/tmp/debug/tpcpos/cfit/`）。
- 1 回に数時間（Helix の LSF ジョブ待ち）。nohup か tmux で流す。

## 2 段目: 運動量を緩く拘束

```bash
calibration/scripts/iterate_tpc_position.sh --from residual_iter8 --iterations 3 --name soft1pct \
    --momentum-constraint soft --momentum-width 0.01 --update-fraction 0.7 --bt-skim --zero-layers 0-4
```

- ビーム貫通の円の半径を、run の運動量の中央値のまわり ±1 % に寄せる。
- できる map: `soft1pct_iter1` 〜 `soft1pct_iter3`。今の候補 `cfit/q1p3.map` はこの手順の 3 回目にあたる（名前を変える前に作ったもの）。

## オプション

| オプション | 意味 | 既定 |
|---|---|---|
| `--from LABEL` | 始める map | 必須 |
| `--iterations N` | 反復の回数 | 必須 |
| `--name NAME` | できる map の名前 `NAME_iterK` | 必須 |
| `--momentum-constraint` | `none`（残差だけ）、`soft`（緩く拘束）、`fixed`（run の中央値に固定）、`charge-pair`（極性 ± でそろえる） | 必須 |
| `--momentum-width S` | `soft` の幅（相対） | 0.01 |
| `--pair-weight W` | `charge-pair` での + 側の重み | 0.5 |
| `--update-fraction F` | 1 回に足す残差の割合 | 0.7 |
| `--zero-layers L0-L1` | 0 のまま固定する layer | なし |
| `--bt-skim` | ビーム貫通は 1/3 の事象だけ使う（速い） | 全事象 |
| `--first-iteration K` | 番号を K から始める（続きを流すとき） | 1 |
| `--from-bt-hadd FILE` | 始める map のビーム貫通 Helix を既存のファイルにする | |
| `--no-kp-check` | K⁻p 弾性と Λ の確認を流さない | 流す |

## 評価

反復ごとに `tpcpos_iter_eval.py` が走り、`/group/had/sks/Users/sryuta/tmp/tpcpos_iter/tpcpos_iter_eval_<NAME>_upto_<label>.{pdf,txt}` に出る。

| 指標 | 意味 | 見方 |
|---|---|---|
| per-run width（mom0/p_beam の (q84−q16)/2） | run の中でのトラックどうしの運動量のばらつき | 小さいほどよい |
| eps | 運動量の全体のスケールのずれ | `HSFLDCALIB` で合わせるので、0 でなくてよい |
| b [1/(GeV/c)] | 極性 + と − の曲率の差 | 参考（極性で |p| が同じとは限らない） |
| 多パイオンの残差 rt rms、パッドごとの \|⟨r_t⟩\| | 残差 | 下がって止まれば収束 |

収束は「残差と per-run width が前の回から変わらなくなる」で判断する。

## 最後: HSFLDCALIB を Λ で合わせる

決めた map で K run（3774 など）の Helix を `HSFLDCALIB` を何点か変えて流し、`tpcpos_lam_eval.py` で Λ → pπ⁻ の質量のピークが PDG（1115.683 MeV）になる値を選ぶ。今の候補では 1.014（質量 −0.02 MeV、幅 5.89 MeV）。
