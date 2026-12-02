# 第二档复现产物清单与可追溯性锚点

生成时间：2026-11-25 19:26:11 +08:00

## 版本锚点

| 项 | 值 |
|---|---|
| 作者代码 commit | `e77f30690ac76894b553f78fb2dcd06137245b86`（2026-06-09 22:08:01 -0700） |
| 本地预注册 commit | `210cfe29c01f6fd7aa6a649e780718d1dc220e55` |
| 预注册 tag | `prereg-v2-tier2` |
| 当前分支 | main |
| Python | 3.12.0 |
| numpy / scipy / statsmodels / pandas / lightgbm | 2.0.0 / 1.13.1 / 0.14.2 / 2.2.2 / 4.5.0 |
| 包版本哈希 | `698790126ffe7de0` |
| BLAS 信息 | `fuxian/env/blas_info.txt` |
| 环境锁 | `fuxian/env/env_lock.txt` |
| OMP_NUM_THREADS | 正式重跑为 null；parity 检查为 1（见 DEVIATIONS D17） |

## 正式重跑配置（meta.json）

- 命令：`python fuxian/scripts/repro_runner.py --reps 30 --seed-mode new --out fuxian/output/raw/ --verbose-dgp`
- seed 规则：`100000 + 1000*dgp_index + rep`（已逐行核验，0 处不符）
- DGP 18 × 变换 10 × 模型 5 × 步长 3 × rep 30 = 81,000 格
- 挂钟用时 4,686.1 s（1:18:06）
- 原始长表：`fuxian/output/raw/replication_log_rep000.csv` … `rep029.csv`
- 完整性哈希：`fuxian/output/raw/SHA256SUMS`（30 行，覆盖全部原始 CSV）
- 进度日志：`fuxian/output/raw/progress.log`

## 核验与派生文件

| 文件 | 内容 |
|---|---|
| `verification_report.md` | 第 6 步核验：30 文件、81,000 行、主键唯一、网格平衡、seed 正确、11 个失败格全部列出 |
| `analysis_run.log` | 第 7 步完整 stdout（summary JSON） |
| `derived/summary.json` | 三主终点点估计、bootstrap 95% CI、MC 标准误、Kendall τ、作者对照值 |
| `derived/endpoint1_per_rep.csv` | 主终点①逐 rep 统计量 |
| `derived/selector_per_cell.csv` | 5 个 selector 逐格 regret |
| `derived/linear_trend_per_rep.csv` | 主终点③逐 rep 差分与不加工 MASE |
| `derived/failure_cells.csv` | 11 个失败格明细 |
| `derived/R5/`、`R13/`、`R30/` | R 收敛三截面 |
| `derived/anchor_sensitivity.csv` | 错误锚点敏感性（1,350 格） |
| `FINAL_REPORT.md` | 最终判定、措辞建议与未完成项 |

## 未完成项

- 换 statsmodels 版本重跑子集的版本敏感性：未执行（见 DEVIATIONS D20）。
- Zenodo/OSF DOI 存放：未执行；仓库地址在修订时加入（见正文数据可用性声明）。
