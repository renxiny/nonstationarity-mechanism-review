# 第二档复现最终报告

## 1. 核验结论

**产物完整，可以进入判定。** 30/30 个 replication 全部落盘，共 81,000 格；主键 `(dgp, transform, model, horizon, rep, seed)` 无重复；18 DGP × 10 变换 × 5 模型 × 3 步长 × 30 rep 完全平衡；seed 逐行符合 `100000 + 1000*dgp_index + rep`（0 处不符）；包版本哈希唯一；OK 格 80,989 个，MASE/sMAPE 全部有限。

**11 个失败格已全部报告**（作者为 1 格）：10 个 `nonfinite_forecast`（boxcox 逆变换非有限，集中在 near_unit_root / random_walk / increasing_variance 的 h=12/24），1 个 `model_fit_failed`（trend_break × seasonal_difference × arima × h=12）。这不改变方向/排序判定，但属于重要诊断量。

**环境注意**：正式重跑的 `OMP_NUM_THREADS = null`，而第 5 步 parity 检查是 `OMP_NUM_THREADS = 1`。包版本一致、同 seed 两遍逐位相同，但不能声称两条轨道完全同环境。

## 2. 三个主终点

### 主终点① 对症 vs 不对症

| 量 | 本次 R'=30 | bootstrap 95% CI | 作者 v2 | 差异 | 方向判定 |
|---|---:|---:|---:|---:|---|
| 对症胜率（vs none） | 51.75% | [50.60%, 52.75%] | 53.78% | −2.04 pp | 对症 > 不对症，通过 |
| 不对症胜率（稿中口径，含 none 自比格） | 33.94% | [33.39%, 34.47%] | 34.59% | −0.65 pp | 通过 |
| 不对症胜率（作者 notebook 口径，排除 none） | 38.37% | [37.75%, 38.96%] | 39.10% | −0.74 pp | 通过 |
| 对症平均 MASE | 1.791 | [1.697, 1.924] | 1.725 | +3.85% | 对症 < 不对症，通过 |
| 不对症平均 MASE（稿中口径） | 2.160 | [2.108, 2.215] | 2.105 | +2.63% | 通过 |
| 平均 MASE 差（不对症−对症） | 0.369 | — | 0.380 | −2.9% | 通过 |

方向结论：对症组始终胜率更高、MASE 更低，与作者产物同向。但两个胜率的作者值都落在本次 CI 之外（MASE 均值被 CI 覆盖），因此**方向通过、量级不完全通过**。

### 主终点② 五个 selector 的后悔值排序

| selector | 本次后悔值 | 作者后悔值 | 相对差异 | 95% CI 是否覆盖作者值 |
|---|---:|---:|---:|---|
| oos_validation | 0.3557 | 0.3704 | −3.96% | 是 |
| unit_root_rule | 0.6663 | 0.6518 | +2.22% | 是 |
| blanket_detrend | 0.7492 | 0.6738 | +11.19% | 否（作者值略低于 CI 下界） |
| none | 0.8681 | 0.8466 | +2.54% | 是 |
| blanket_difference | 0.9255 | 0.9274 | −0.20% | 是 |

**全序与作者完全一致**：oos_validation < unit_root_rule < blanket_detrend < none < blanket_difference，Kendall τ = 1.0（p = 0.0167）。L2 排序判定通过。注意 blanket_detrend 的数值差异较大（+11.2%），虽在 ±15% 内且排序未变，但 CI 未覆盖作者值。

### 主终点③ linear_trend 上盲目差分的方向

| 量 | 本次 | 95% CI | 作者 v2 | 手册预期 |
|---|---:|---:|---:|---|
| none 平均 MASE | 1.401 | [1.333, 1.482] | 1.333 | — |
| difference 平均 MASE | 0.857 | [0.796, 0.922] | 0.903 | — |
| delta（difference − none） | **−0.544** | [−0.602, −0.484] | **−0.430** | 预期为正（变差） |

本次与作者 v2 网格**同为负号**：差分在 linear_trend 上降低 MASE，而不是变差。因此按手册预注册的定义，**该主终点方向未复现**；但它与作者发布产物一致。作者 notebook 的 Figure 3 只说明差分使 lag-1 ACF 上升，并未证明 MASE 变差。按红线 5，不调协议救结论。

## 3. 三级判定

| 级别 | 判定 | 依据 |
|---|---|---|
| L1 方向 | **部分通过** | 主终点①通过；主终点③按手册预期未通过（与作者产物同号） |
| L2 排序 | **通过** | selector 全序一致（τ=1.0），对症 > 不对症序一致 |
| L3 效应量 | **部分通过** | MASE 均值与 4/5 个 regret 的 CI 覆盖作者值；两个胜率与 blanket_detrend regret 的 CI 未覆盖 |

## 4. 第 8 步敏感性检查

**R 收敛**（R'=5/13/30，全部基于同一批新 seed 数据的截面前缀）：

| R' | 对症胜率 | 不对症胜率 | MASE 差 | selector τ | linear_trend delta | selector 全序 |
|---:|---:|---:|---:|---:|---:|---|
| 5 | 52.44% | 33.48% | 0.3863 | 1.0 | −0.5489 | 完全一致 |
| 13 | 50.90% | 33.75% | 0.3731 | 1.0 | −0.5256 | 完全一致 |
| 30 | 51.75% | 33.94% | 0.3692 | 1.0 | −0.5439 | 完全一致 |

结论：主终点在 5/13/30 三个截面上稳定，作者 R=13 的规模对本协议足够；增加重复数主要收紧 CI，不改变方向或排序。

**失败格审计**：11 个，全部列于 `verification_report.md` 与 `derived/failure_cells.csv`，未隐藏。作者 1 格。差异主要来自 boxcox 逆变换在单位根/近单位根过程上的数值不稳定。

**逆变换锚点敏感性**：把差分锚点从 `y_T` 改成 `y_{T-1}` 后，linear_trend 平均 MASE 由 0.857 升至 1.204（+0.347），random_walk 由 2.948 升至 3.117（+0.169），near_unit_root_90 由 2.292 升至 2.392（+0.101）；1,350 格中 794 格（58.8%）变差。支持正文 D4 关于“锚定在预测原点”的论证，但不是普遍规律。

**版本敏感性**：未执行（见 DEVIATIONS D20）。需要在独立 venv 换 statsmodels 版本重跑子集，比较 ARIMA 收敛失败率。

## 5. 论文措辞建议

**可以写**：

> Under independent seeds (seed = 100000 + 1000·dgp_index + rep) and R′=30, the matched-versus-mismatched direction and the full five-selector regret ordering were independently reproduced (Kendall τ = 1.0). Magnitudes are only partially reproduced: mean-MASE differences fall within the authors' bootstrap intervals, whereas the reported win rates and one selector regret do not.

**必须同时写**：

> The pre-registered linear-trend differencing direction was not reproduced under our protocol: differencing reduced MASE (Δ = −0.544, 95% CI [−0.602, −0.484]), consistent with the authors' released v2 grid but opposite to the directional claim in the review protocol. All 81,000 cells, including 11 failure cells, are reported. The source remains an unreviewed preprint.

**不许写**：

- “all three primary endpoints were reproduced”
- “magnitudes replicated / 数值已复现”
- “peer reviewed / 已通过同行评审”
- 把失败格从分母中悄悄剔除而不说明。

## 6. 下一步

1. 把本报告、DEVIATIONS D17–D20、`verification_report.md` 与 `SHA256SUMS` 纳入补充材料。
2. 若要把 L3 从“部分通过”提升，需要在 `OMP_NUM_THREADS=1` 下重跑正式轨道，并在独立 venv 做 statsmodels 版本敏感性；这属于第三档工作，不是第二档承诺。
3. 仓库 DOI 存放待修订时完成；在此之前不得声称 deposit 已完成。
