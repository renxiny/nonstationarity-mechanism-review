# 第 6 步：重跑产物核验报告

核验目录：`fuxian/output/raw`
核验时间：2026-11-25 19:23:53

## 检查清单

| 检查项 | 实测值 | 结果 |
|---|---|---|
| replication 文件数 | 30 | PASS |
| rep 编号集合 | 0..29 (30 个) | PASS |
| 每 rep 行数 | [2700] | PASS |
| 总行数 | 81000 | PASS |
| 主键重复数 | 0 | PASS |
| DGP 数 | 18 | PASS |
| 变换数 | 10 | PASS |
| 模型数 | 5 | PASS |
| 步长数 | 3 | PASS |
| seed 规则不符数 | 0 | PASS |
| 包版本哈希种类 | 1 | PASS |
| status=ok 行数 | 80989 | PASS |
| 失败格数 | 11 | PASS |
| ok 行 MASE 非有限数 | 0 | PASS |
| ok 行 sMAPE 非有限数 | 0 | PASS |
| 非 ok 行 MASE 非 NaN 数 | 0 | PASS |

## 平衡性

| 维度 | 每组行数 | 组数 |
|---|---:|---:|
| dgp | 4500–4500 | 18 |
| transform | 8100–8100 | 10 |
| model | 16200–16200 | 5 |
| horizon | 27000–27000 | 3 |

## 失败格明细（全部列出）

| status | dgp | transform | model | horizon | n |
|---|---|---|---|---:|---:|
| nonfinite_forecast | random_walk | boxcox | ucm | 24 | 3 |
| model_fit_failed | trend_break | seasonal_difference | arima | 12 | 1 |
| nonfinite_forecast | increasing_variance | boxcox | ucm | 24 | 1 |
| nonfinite_forecast | near_unit_root_95 | boxcox | ucm | 24 | 1 |
| nonfinite_forecast | near_unit_root_90 | boxcox | ucm | 12 | 1 |
| nonfinite_forecast | near_unit_root_99 | boxcox | ar | 24 | 1 |
| nonfinite_forecast | near_unit_root_99 | boxcox | ets | 24 | 1 |
| nonfinite_forecast | near_unit_root_99 | boxcox | ucm | 24 | 1 |
| nonfinite_forecast | random_walk | boxcox | ucm | 12 | 1 |

**结论：全部通过**
