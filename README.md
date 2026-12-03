# Non-Stationarity Handling Mechanism Review

**What Non-Stationarity Handling Can Support: A Mechanism-Level Review of Decomposition and Adaptive Normalization in Time-Series Forecasting**

Xinyuan Ren

[论文 PDF](paper/main_revised.pdf) · [LaTeX 源文件](paper/main_revised.tex) · [GitHub 仓库](https://github.com/renxiny/nonstationarity-mechanism-review) · [Apache-2.0](LICENSE)

> **当前状态：结果可核验，但完整重跑不是开箱即用。**
>
> 本仓库保留论文、文献编码、图件、原始长表、派生结果和核验报告。经典与深度模拟的 runner 仍需要上游 `src/`；论文构建脚本也仍沿用旧的投稿包路径。具体边界见 [复现范围](#复现范围) 和 [已知限制](#已知限制)。

## 这个仓库是什么

这是一个论文配套研究仓库，不是单一算法或单一数据集的 benchmark。它将**分解**与**自适应归一化**放在同一个机制框架中审视：一条预测流水线移除了什么、保留了什么、预测时可以使用哪些信息，以及最后如何恢复。论文围绕这一 `remove–represent–restore` 契约，给出恢复等级、三轴机制图和按条件成立的收益框架。

仓库当前包含：

- 97 篇核心文献的冻结机制编码，以及 25 篇中文扩展文献的整合记录；
- 最终参考文献条目、引用编号对照表和中文文献证据图；
- 描述性引用谱系图 Figure 1 及其验证报告；
- 经典统计模型的 81,000 格受控模拟结果；
- MLP/GRU 深度扩展的 32,400 格结果；
- 预注册协议、偏离记录、失败格清单和 SHA-256 完整性清单。

**不应把本仓库理解为：**

- “某种分解或归一化方法普遍优于不处理”的证明；
- Figure 1 的因果检验或假设检验；
- 对 RevIN、EMD/VMD 或学习式分解的直接同条件比较；
- 三个预注册主终点全部复现的声明。

## 五分钟核验（只读）

不安装依赖、不运行实验，也可以在几分钟内核对仓库的主要产物。进入仓库根目录后执行：

```powershell
$required = @(
    'paper/main_revised.pdf',
    'paper/main_revised.tex',
    'literature/final_references.bib',
    'literature/final_references.bbl',
    'coding/frozen_assignment_v2_1.csv',
    'figure1/reports/figure1_verification.json',
    'results/classic/derived/summary.json',
    'results/deep/analysis/summary.json'
)

$missing = $required | Where-Object { -not (Test-Path -LiteralPath $_) }
if ($missing) { $missing } else { '关键文件齐全' }

(Select-String -LiteralPath 'literature/final_references.bib' -Pattern '^@').Count
(Get-Content -LiteralPath 'figure1/reports/figure1_verification.json' -Raw | ConvertFrom-Json).status
```

预期结果：

| 检查项 | 预期值 |
|---|---:|
| 关键 PDF、BibTeX/BBL、编码表和结果文件 | 全部存在 |
| `final_references.bib` 条目数 | 126 |
| Figure 1 验证状态 | `pass` |
| Figure 1 通过检查项 | 24 |
| 经典模拟格数 / 成功 / 失败 | 81,000 / 80,989 / 11 |
| 深度扩展格数 / 成功 / 失败 | 32,400 / 32,395 / 5 |

推荐直接打开以下文件：

- [论文 PDF](paper/main_revised.pdf)
- [Figure 1 验证报告](figure1/reports/figure1_verification.json)
- [经典模拟最终报告](results/classic/FINAL_REPORT.md)
- [经典模拟核验报告](results/classic/verification_report.md)
- [深度结果摘要](results/deep/analysis/summary.json)

> 本 README 只负责导航，不作为论文数字的最终来源。引用具体结论时，应回到论文、冻结编码表和对应结果报告交叉核对。

## 目录结构

```text
Warehouse/
├── paper/            # 论文 PDF、LaTeX 正文、补充材料、图件与构建脚本
├── literature/       # 126 条最终参考文献、引用编号对照、中文文献证据
├── coding/           # 机制编码手册、97 条冻结核心表、122 条整合表与审计文件
├── search/           # OpenAlex pilot 检索、筛选记录和检索协议
├── figure1/          # 引用谱系图的输入、输出、重建脚本与验证报告
├── simulation/       # 经典模拟、深度扩展、测试、预注册与偏离记录
├── results/          # 原始长表、派生统计、表格、图件、失败格和哈希清单
├── environment/      # 经典模拟依赖锁定与 BLAS 信息
├── LICENSE           # Apache License 2.0
└── README.md
```

### 各目录的用途

| 目录 | 主要内容 | 建议入口 |
|---|---|---|
| `paper/` | 完整稿、LaTeX 源码、补充材料、论文图件和提交检查脚本 | [PDF](paper/main_revised.pdf) / [TeX](paper/main_revised.tex) |
| `literature/` | 126 条 BibTeX/BBL、引用编号对照表、中文文献证据图和数据清单 | [BibTeX](literature/final_references.bib) / [编号对照](literature/citation_key_number_crosswalk.csv) |
| `coding/` | 机制编码规则、冻结核心表、97+25 整合表、判定记录和计数审计 | [冻结核心表](coding/frozen_assignment_v2_1.csv) / [整合表](coding/integrated_assignment_122.csv) |
| `search/` | OpenAlex pilot 的查询、游标、筛选和 PRISMA 计数记录 | [运行报告](search/run_report.md) |
| `figure1/` | Figure 1 的冻结输入、脚本、PNG/PDF/SVG 和 24 项验证 | [图件](figure1/outputs/figure1_en.png) / [验证](figure1/reports/figure1_verification.json) |
| `simulation/` | 经典和深度实验 runner、预注册、偏离登记、数值溯源 | [预注册](simulation/docs/PREREGISTRATION.md) / [经典说明](simulation/README_classic.md) |
| `results/` | 原始 replication 长表、派生统计、失败格、表格和 SHA-256 清单 | [经典结果](results/classic/FINAL_REPORT.md) / [深度摘要](results/deep/analysis/summary.json) |
| `environment/` | 经典模拟的 Python 依赖锁定、版本摘要和 BLAS 信息 | [依赖](environment/requirements_classic.txt) / [环境锁](environment/env_lock_classic.txt) |

## 你可以核对什么

### 1. 论文与机制框架

论文的主要贡献是提出一个可检查的机制契约，而不是给出“某方法普遍有效”的结论：

- 明确 `remove–represent–restore` 三个位置的输入、输出和假设；
- 将恢复方式区分为观察坐标下的精确恢复、近似恢复和结构性再预测；
- 用三轴机制图描述移除粒度、移除内容和恢复类型；
- 用 D1–D4 组织收益成立的条件：移除对象与非平稳性的匹配、任务和状态、模型容量与归纳偏置、未来分量重建；
- 将文献证据分层为 L1–L4，并将作者综合与单篇报告结果区分开。

入口：

- [完整论文 PDF](paper/main_revised.pdf)
- [论文 LaTeX 主文件](paper/main_revised.tex)
- [补充材料 A](paper/supplementary_A_revised.tex)
- [补充材料 B](paper/supplementary_B_revised.tex)
- [补充材料 C](paper/supplementary_C_revised.tex)

### 2. 文献、编码与证据表

`coding/frozen_assignment_v2_1.csv` 是 97 篇核心文献的冻结计数权威表；`coding/integrated_assignment_122.csv` 在此基础上加入 25 篇中文扩展文献，共 122 条整合记录。两者用途不同：

- 需要复现论文主表的 97 篇核心文献计数时，优先使用冻结表；
- 需要查看中文扩展如何进入统一机制编码时，使用 122 条整合表；
- 需要理解标签定义和非适用标记时，使用 [编码手册](coding/coding_manual.md)；
- 需要追踪具体判定和审计差异时，使用 `coding/` 下的判定表、交叉表和计数审计文件。

相关入口：

- [冻结核心编码表](coding/frozen_assignment_v2_1.csv)
- [122 条整合编码表](coding/integrated_assignment_122.csv)
- [编码手册](coding/coding_manual.md)
- [文献数据清单](literature/data_manifest.csv)
- [中文文献证据图](literature/chinese_evidence_map_25.csv)
- [引用编号对照表](literature/citation_key_number_crosswalk.csv)

> **打包状态提醒：** 当前上传包中，`coding/` 下部分派生文件仍保留未合并的 Git 冲突标记，例如整合编码表、编码手册、`README_v2_1.md` 和 `v2_1_counts.json`。在机器读取或重新发布前，应先清理冲突标记，并从冻结核心表和生成脚本重新产生这些派生文件。冻结核心表本身不含冲突标记，可用于核对 97 篇核心文献。

### 3. Figure 1：描述性引用谱系

Figure 1 展示跨谱系引用计数和比例，不进行显著性检验。验证报告中的冻结指标为：

| 指标 | 数值 |
|---|---:|
| 引用总体 `universe` | 34,212 |
| 深度引用池 `deep_pool` | 1,803 |
| 信号引用池 `signal_pool` | 32,452 |
| 跨谱系 `cross_lineage` | 43 |
| 验证状态 | `pass` |
| 通过检查项 | 24 |

Figure 1 的结论应描述为“描述性计数和比例”，不能写成因果效应或假设检验结果。

入口：

- [Figure 1 PNG](figure1/outputs/figure1_en.png)
- [Figure 1 PDF](figure1/outputs/figure1_en.pdf)
- [Figure 1 SVG](figure1/outputs/figure1_en.svg)
- [重建报告](figure1/reports/figure1_rebuild_report.json)
- [验证报告](figure1/reports/figure1_verification.json)

### 4. 检索记录

`search/` 保存的是 OpenAlex **pilot** 阶段的查询、游标分页、字段审计、去重键和筛选记录。它用于验证检索协议和字段可得性，不是完整的 PRISMA 系统检索。`search/run_report.md` 明确记录了该阶段的状态和未核验项，引用检索流程时应保留这一限定。

入口：

- [OpenAlex pilot 运行报告](search/run_report.md)
- [PRISMA pilot 计数](search/prisma_pilot_counts.md)
- [检索日志](search/search_log.csv)
- [筛选记录](search/screening_records.csv)

### 5. 经典模拟与深度扩展

| 研究轨道 | 设计规模 | 成功格 | 失败格 | 结果入口 |
|---|---:|---:|---:|---|
| 经典统计模型 | 18 DGP × 10 变换 × 5 模型 × 3 步长 × 30 次重复 = 81,000 格 | 80,989 | 11 | [最终报告](results/classic/FINAL_REPORT.md) |
| MLP/GRU 深度扩展 | 18 DGP × 10 变换 × 2 模型 × 3 步长 × 30 次重复 = 32,400 格 | 32,395 | 5 | [结果摘要](results/deep/analysis/summary.json) |

经典模拟的原始长表、派生统计、失败格和哈希清单分别位于：

- [经典原始结果与 SHA-256 清单](results/classic/raw/SHA256SUMS)
- [经典派生摘要](results/classic/derived/summary.json)
- [经典失败格](results/classic/derived/failure_cells.csv)
- [经典核验报告](results/classic/verification_report.md)

深度扩展的原始分片、分析摘要和失败诊断分别位于：

- [深度原始结果与 SHA-256 清单](results/deep/raw/SHA256SUMS)
- [深度分析摘要](results/deep/analysis/summary.json)
- [深度失败汇总](results/deep/analysis/failure_summary.csv)

## 关键结果与解释边界

### 经典模拟

在受控的经典变换模拟中，对症变换相对不对症变换表现出更高的胜率和更低的平均 MASE：

- 对症胜率：**51.75%**；
- 不对症胜率（论文口径）：**33.94%**；
- 对症平均 MASE：**1.791**；
- 不对症平均 MASE：**2.160**。

五个 selector 的后悔值排序为：

```text
oos_validation < unit_root_rule < blanket_detrend < none < blanket_difference
```

该排序与作者结果一致，Kendall τ = 1.0。这一结果支持经典变换范围内的**条件性方向**，但不支持“所有方法、所有数据、所有模型都因变换而受益”。

同时必须保留以下负面或限制性结果：

- 预注册的 `linear_trend` 方向**未复现**：差分的 `delta = -0.544`（95% CI `[-0.602, -0.484]`），即差分降低了 MASE，与预注册的“变差”预期相反；
- 两个胜率的量级没有完全复现；详细解释见 [FINAL_REPORT.md](results/classic/FINAL_REPORT.md)；
- 11 个失败格没有被删除或插补，全部保留在结果和失败格表中。

### 深度扩展

深度扩展完成了 32,400 格，其中 32,395 格成功，5 格因逆变换后出现非有限值而失败。失败格和 24 个 round-trip 审计异常均应在论文的解释边界内披露，不能把 `meta.json` 中的进程状态 `ok` 写成“所有格都成功”。

深度结果提供的是经典变换机制类比在不同模型和步长上的扩展证据，不是对 RevIN、EMD/VMD 或学习式分解的直接同条件评估。

### Figure 1

Figure 1 只提供描述性跨谱系引用视图。43 个跨谱系引用不能解释为因果影响，也不能通过 `p` 值或“显著”表述包装成假设检验。

## 复现范围

### 可以直接做的

- 阅读并核对论文 PDF、LaTeX 源文件和补充材料；
- 核对 126 条 BibTeX/BBL、引用编号对照和中文证据图；
- 核对 97 条冻结核心编码和 122 条整合记录（清理冲突标记后）；
- 核对 Figure 1 验证报告中的冻结计数并检查 24 项验证；
- 检查经典和深度原始长表、派生摘要、失败格和 SHA-256 清单。

### 需要额外准备才能重跑的

经典 runner 位于 `simulation/classic/repro_runner.py`，深度 runner 位于 `simulation/deep/deep_runner.py`。二者都从仓库根目录的 `src/` 导入上游 `stationarityResearch` 的实现；当前上传包没有包含这个目录。若要实际重跑，需要先补齐上游源码的固定提交：

```text
https://github.com/mbsuraj/stationarityResearch
e77f30690ac76894b553f78fb2dcd06137245b86
```

经典模拟的准备步骤（PowerShell）如下：

```powershell
git clone https://github.com/mbsuraj/stationarityResearch.git src
git -C src checkout e77f30690ac76894b553f78fb2dcd06137245b86

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r environment/requirements_classic.txt

# 先跑小规模 smoke，确认上游依赖与路径正常
python simulation/classic/repro_runner.py `
  --dgps baseline `
  --transforms none,difference `
  --horizons 4 `
  --reps 2 `
  --seed-mode new `
  --out results/classic/smoke
```

确认 smoke 正常后，完整经典实验使用：

```powershell
python simulation/classic/repro_runner.py `
  --reps 30 `
  --seed-mode new `
  --out results/classic/raw_rerun
```

不要用新结果覆盖已归档的 `results/classic/raw/`；建议使用新的输出目录并重新核对 SHA-256。

### 当前不能宣称“一键复现”的部分

1. **论文重建：** `paper/scripts/build_pdf.ps1` 仍假设旧的投稿包目录布局，`paper/main_revised.tex` 对样式文件和参考文献的查找路径也与当前目录结构不一致。当前应以 [paper/main_revised.pdf](paper/main_revised.pdf) 为可读版本；重建前需要调整路径。
2. **深度环境：** 当前只有经典依赖锁定，没有深度依赖的完整 `requirements` 或环境锁；深度重跑还需要 PyTorch、CUDA 兼容性和对应的训练环境。
3. **编码文件清理：** `coding/` 下部分派生文件仍有 Git 冲突标记，必须先清理后才能真正作为机器可读输入使用。
4. **完整检索：** `search/` 是 OpenAlex pilot，不是完整 PRISMA 检索，不能把 pilot 的记录数当作系统综述的最终纳排结果。
5. **独立编码证据：** 当前记录主要是单人规则编码和审计结果；确定性重放不等于独立第二编码者的人工一致性证据。

## 数据与结果的可信度检查

如果论文、README、表格和 JSON 之间出现数字差异，建议按以下顺序核对：

1. 论文正文和补充材料中的最终表述；
2. `results/classic/verification_report.md` 或深度分析摘要；
3. 对应的原始长表与 `SHA256SUMS`；
4. 最后再核对本 README 中的概述数字。

重要入口：

- [经典核验报告](results/classic/verification_report.md)
- [经典原始哈希清单](results/classic/raw/SHA256SUMS)
- [深度原始哈希清单](results/deep/raw/SHA256SUMS)
- [Figure 1 验证报告](figure1/reports/figure1_verification.json)
- [论文数据与代码可用性声明](paper/declarations.tex)

## 已知限制

- 经典模拟的 `linear_trend` 预注册方向未复现；这是结果的一部分，不应通过删除格点或改写协议来消除。
- 11 个经典失败格和 5 个深度失败格均被保留，不能只报告成功格。
- `figure1/scripts/verify_figure1_counts.py` 和部分生成脚本仍包含其原始工作区的路径假设；验证报告记录的是冻结产物而非当前目录下的自动重建。
- 当前仓库没有正式的 DOI 徽章；在正式归档完成前，不应使用占位 DOI。
- 第三方文献的版权和再分发许可不一定与仓库代码许可证相同。仓库的 Apache-2.0 许可不自动覆盖第三方论文全文或数据库内容。

## 引用

论文正式发表前，可使用以下仓库条目；正式发表后请替换为期刊或会议提供的 BibTeX：

```bibtex
@misc{ren2026nonstationarity,
  author       = {Ren, Xinyuan},
  title        = {What Non-Stationarity Handling Can Support: A Mechanism-Level Review of Decomposition and Adaptive Normalization in Time-Series Forecasting},
  year         = {2026},
  howpublished = {GitHub repository},
  url          = {https://github.com/renxiny/nonstationarity-mechanism-review}
}
```

## 许可证

本仓库中作者原创的代码和文档按 [Apache License 2.0](LICENSE) 发布。

第三方文献、引用元数据、论文正文、图表和数据库内容仍受其各自版权和许可约束。Apache-2.0 许可不构成对第三方内容再分发权的授予；使用或再利用这些材料时，请同时核查原始来源的许可条件。
