# 复现工作区说明（fuxian）

这里集中存放本次「第二档复现」过程中**我生成的全部文件**。作者仓库原始文件（`src/` 下的作者代码、`results/` 下的作者 CSV、`data/`、`notebook/`、`figures/` 等）保持原位，未被改写。

> 状态：按你的要求，正式重跑已停止（停在第 7/30 个 replication，进程已退出）。**当前没有任何实验在后台运行**。`pilot_data/partial_formal_run/` 里的 7 个 CSV 是不完整产物，不能当最终结果用。

## 目录与文件逐个说明

### `docs/` — 协议与台账

| 文件 | 用处 |
|---|---|
| `PREREGISTRATION.md` | 预注册：三个主终点、L1/L2/L3 判定、seed 规则、R'=30、承诺不挑格。已在运行任何东西前提交并打 tag `prereg-v2-tier2`（commit `210cfe2`）。 |
| `protocol_extraction.md` | 第 2 步产物：逐字抄录六个口径（seed 注入、切分、MASE 分母、后悔值、18 行 matched 表、失败格记录）以及 BH 族大小、模型超参，全部带作者源码文件名+行号。 |
| `number_provenance.csv` | 第 3 步产物：稿中 20 个 †/关键数字（含 39.1% 作者口径对照）逐条定位到源文件+筛选条件+复算值。 |
| `DEVIATIONS.md` | 全程偏离登记 D01–D16：手册与真实仓库的差异、我改过的 runner bug、34.6% vs 39.1% 口径冲突、linear_trend 方向冲突等。 |

### `env/` — 环境锁定

| 文件 | 用处 |
|---|---|
| `env_lock.txt` | `pip freeze` + Python/numpy/scipy/statsmodels/pandas/lightgbm 版本 + 平台/CPU 核数，UTF-8。 |
| `blas_info.txt` | `numpy.show_config()` 输出，记录 BLAS/LAPACK 后端，便于跨机器对齐。 |

### `scripts/` — 可复用脚本（从新位置可直接运行）

| 文件 | 用处 |
|---|---|
| `repro_runner.py` | 第 4–6 步主 runner：调用作者的 DGP 生成器、变换引擎、指标与模型调用方式；提供 CLI、新 seed、逐 rep 断点续跑、显式失败格与诊断列。每完成 1 轮打印进度并同步写 `progress.log`；`--verbose-dgp` 可看每个 DGP 的进度。作者代码本身没有 CLI 且路径硬编码，见 D05。 |
| `repro_analyze.py` | 第 7 步：从 raw 长表复算三个主终点，按 replication 做 bootstrap 95% CI 与 MC 标准误，算 Kendall τ，并自动复算作者对照值。支持 `--max-reps` 做 R 收敛检查。 |
| `repro_sensitivity.py` | 第 8 步检查 4：把差分逆变换锚点从 `y_T` 改成 `y_{T-1}`，看结论是否翻转。 |
| `provenance_probe.py` | 第 3 步辅助：只读复算作者 `results/` 里的胜率、均值、selector regret、h=24 数字，用来填 `number_provenance.csv`。 |
| `test_repro_protocol.py` | 第 1 步修复 `pytest tests/ -q` 报 `no tests ran` 的 3 个 pytest 用例，检验逆变换锚点不变量。 |

### `checks/` — 检查日志

| 文件 | 用处 |
|---|---|
| `parity_check.log` | 第 5 步结果：同 seed 两遍 2700 格，MASE/sMAPE/状态/诊断量逐位相同（max diff = 0），只有 `wall_time_s` 不同。 |
| `parity_a_run.log` / `parity_b_run.log` | 两遍 parity 运行时的 stdout 与 meta。 |
| `formal_run.log` | 正式重跑被停止前的进度日志（7/30 reps，约 95 s/rep）。仅作记录。 |

### `pilot_data/` — 试点与中间产物（不是最终重跑结果）

| 文件/目录 | 用处 |
|---|---|
| `smoke/TIMING.md` | 第 4 步：冒烟命令、20/20 格成功、单 rep 实测 98.7 s、R'=13/30 预算推算。 |
| `smoke/meta.json`、`smoke/replication_log_rep00{0,1}.csv` | 冒烟测试的 20 格长表。 |
| `parity_a/`、`parity_b/` | 各 1 个完整 replication（2700 格），作者 seed 轨道，用于第 5 步。 |
| `partial_formal_run/replication_log_rep00{0..6}.csv` | 我启动但被你叫停的正式重跑前 7 个 replication。**不完整，请勿用于结论**；你自己重跑请用新的 `--out`。 |
| `anchor_sensitivity.csv` | 错误锚点敏感性结果（3 DGP × 5 rep × 3 h × 5 模型 = 225 格）。 |
| `analysis_test/`、`analysis_test.log` | 用 1 个 rep 的试点数据验证 `repro_analyze.py` 是否可运行的中间产物，不是结论。 |

## 你要怎么重跑（从仓库根目录执行）

以下全部使用 Git Bash，工作目录 `D:/xuexi/yanjiusheng/预印本复现`，Python 用项目自带 `.venv`。建议输出统一放 `fuxian/output/`（全新目录）。

**0. 环境自检（不跑实验）**
```bash
.venv/Scripts/python.exe -m pytest fuxian/scripts/test_repro_protocol.py -q
```
预期 `3 passed`。注意：文件已从 `tests/` 迁出，所以旧的 `pytest tests/ -q` 又会显示 `no tests ran`，这是正常的。

**1. 冒烟（约 1 秒）**
```bash
OMP_NUM_THREADS=1 .venv/Scripts/python.exe fuxian/scripts/repro_runner.py \
  --dgps baseline --transforms none,difference --horizons 4 \
  --reps 2 --seed-mode new --out fuxian/output/smoke/
```

**2. 随机性 parity（可选，约 2 × 100 秒）**
```bash
OMP_NUM_THREADS=1 .venv/Scripts/python.exe fuxian/scripts/repro_runner.py --reps 1 --seed-mode author --out fuxian/output/parity_a/
OMP_NUM_THREADS=1 .venv/Scripts/python.exe fuxian/scripts/repro_runner.py --reps 1 --seed-mode author --out fuxian/output/parity_b/
.venv/Scripts/python.exe -c "import pandas as pd,numpy as np;a=pd.read_csv('fuxian/output/parity_a/replication_log_rep000.csv');b=pd.read_csv('fuxian/output/parity_b/replication_log_rep000.csv');print('MASE max diff =',np.nanmax(abs(a.MASE-b.MASE)))"
```
预期 `0.0`。

**3. 正式重跑（核心步骤，R'=30 约 50 分钟）**
```bash
OMP_NUM_THREADS=1 .venv/Scripts/python.exe fuxian/scripts/repro_runner.py \
  --reps 30 --seed-mode new --out fuxian/output/raw/
```
- **进度提示**：每完成 1 轮（replication）会在终端打印一行 `[OK] 第 x/30 轮完成 | 本轮 2700 格 | 累计 … | 已用 … | 预计剩余 …`，同时写入 `fuxian/output/raw/progress.log`。即使把 stdout 重定向到别处，也可以另开窗口 `tail -f fuxian/output/raw/progress.log` 看进度。想看到每个 DGP 级别的细粒度提示，命令末尾加 `--verbose-dgp`。
- `--reps 13` 则是作者同规模（约 21 分钟）；预注册写的是 30，改的话记进 `DEVIATIONS.md`。
- `--seed-mode new` 用新 seed `100000 + 1000*dgp_index + rep`；`author` 是作者 seed `1000*dgp_index + rep`，只用于 parity。
- 支持断点续跑：中断后原样再敲一遍，已完成的 rep 会被跳过。
- 不要用 `fuxian/pilot_data/partial_formal_run/` 当输出目录，那是我不完整的结果。

**4. 统计再分析（第 7 步）**
```bash
.venv/Scripts/python.exe fuxian/scripts/repro_analyze.py \
  --raw fuxian/output/raw --out fuxian/output/derived
```
看 `fuxian/output/derived/summary.json`：三个主终点点估计、bootstrap CI、MC 标准误、selector 排序与 Kendall τ，以及作者对照值。

**5. 第 8 步敏感性**
```bash
# R 收敛：分别用前 5/13/30 个 replication 重算
for r in 5 13 30; do .venv/Scripts/python.exe fuxian/scripts/repro_analyze.py --raw fuxian/output/raw --max-reps $r --out fuxian/output/derived/R$r; done

# 错误锚点
OMP_NUM_THREADS=1 .venv/Scripts/python.exe fuxian/scripts/repro_sensitivity.py --reps 5 --seed-mode new --out fuxian/output/derived/anchor_sensitivity.csv

# 完整性哈希
sha256sum fuxian/output/raw/*.csv > fuxian/output/raw/SHA256SUMS
```
换 statsmodels 版本重跑子集这一项我没做（会动到当前环境），你可在另建的 venv 里做再记入 `DEVIATIONS.md`。

## 重跑完成后的最终产物（`fuxian/output/`）

用户已于 2026-11-25 18:30 完成 R'=30 正式重跑，以下是核验与后续分析结果：

| 文件/目录 | 用处 |
|---|---|
| `raw/replication_log_rep000..029.csv` | 30 个 replication 的原始长表，81,000 格，含 11 个失败格 |
| `raw/SHA256SUMS` | 30 个原始 CSV 的哈希 |
| `raw/progress.log`、`raw/meta.json` | 进度日志与运行配置 |
| `verification_report.md` | 第 6 步完整性核验：键唯一、网格平衡、seed 正确、失败格明细 |
| `derived/summary.json`、`analysis_run.log` | 三主终点点估计、bootstrap CI、MC 标准误、Kendall τ、作者对照值 |
| `derived/endpoint1_per_rep.csv`、`selector_per_cell.csv`、`linear_trend_per_rep.csv` | 逐 rep / 逐格中间量 |
| `derived/failure_cells.csv` | 11 个失败格 |
| `derived/R5/`、`R13/`、`R30/` | R 收敛三截面 |
| `derived/anchor_sensitivity.csv` | 错误锚点敏感性（1,350 格） |
| `MANIFEST.md`、`FINAL_REPORT.md` | 可追溯性锚点、三级判定、措辞建议与未完成项 |
| `scripts/verify_raw.py` | 可重复运行的产物核验脚本 |

## 已知结论与风险（供你判断措辞）

- 数字对号入座：稿中数字全部能在作者 `results/` 里定位；selector 5 个 regret 从网格逐格复算与作者 CSV **完全一致**。
- 口径冲突：34.6% 含 `none` 自比格，作者 notebook 的 39.1% 排除它；两者都报，别混用。
- 方向冲突：手册假定 linear_trend 上差分变差，但作者 v2 网格里 `difference` MASE=0.9027 < `none`=1.3326（delta=−0.4299）。若你的重跑也是负号，按红线 5 写“无法复现该方向”，并列出此差异，不要改协议救结论。
- 迁移说明：git 里 `prereg-v2-tier2` 这个 tag 仍指向文件迁移前的 commit（`210cfe2`）；工作区现在显示这些文件被删除并在 `fuxian/` 下新增，这是整理目录造成的，不影响 tag 的预注册效力。
