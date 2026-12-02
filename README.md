# 122 最终投稿包

本目录是综述修订稿的唯一最终交付目录。原始 `main.tex`、`body.tex`、`titlepage.tex` 及 A/B/C 附录均未改写；本轮新增和修订内容只写入本目录。

## 唯一主入口

- 完整主稿：`main_revised.tex`
- 最终 PDF：`main_revised.pdf`
- 可直接替换的完整正文：`body_revised_v2.tex`
- 题名页与摘要：`titlepage_revised_v2.tex`
- 声明：`declarations.tex`
- 附录 A/B/C：`supplementary_A_revised.tex`、`supplementary_B_revised.tex`、`supplementary_C_revised.tex`

`main_revised.tex` 是唯一投稿编译入口，包含题名页、摘要、正文、CRediT、利益冲突声明、数据与代码可用性、资助、生成式 AI 使用声明、参考文献及附录 A/B/C。

## 语料与证据文件

- `中文文献最终整合清单.csv`：最终保留的 25 篇中文扩展文献及编号、机制坐标和证据层。
- `data/chinese_selection_audit.csv`：全部 50 篇中文文献的逐篇保留或剔除决定。
- `data/chinese_evidence_map_25.csv`：25 篇最终文献的完整证据映射。
- `data/source_manifest.csv`：25 篇 PDF 与 OCR 文件的路径、哈希、页数和核验状态。
- `data/data_manifest.csv`：稿件表格、图形、生成数字、编号资产及交付文件的 SHA256 清单。
- `data/citation_map_v2.json`：126 个引用键的完整句级上下文、源文件位置、PDF 页码和支持论点。
- `data/final_references.bib`、`data/final_references.bbl`、`data/final_references.blg`：最终参考文献、BBL 与 BibTeX 日志。
- `data/citation_key_number_crosswalk.csv`：由最终 BBL 自动生成的 citation key 与 Reference Number 映射。
- `data/frozen_assignment_v2_1_revised.csv`：97 篇核心语料与 25 篇中文扩展文献的 122 行机制编码。
- `data/coding_manual_revised.md`：更新后的编码手册。
- `data/supplementary_A_rows.tex`：由 crosswalk 和 frozen assignment 自动生成的附录 A 行。
- `build_report.md`：最近一次成功构建的页数、引用和告警报告。
- `实验扩展评估.md`：两条机制谱系直接实验的范围、现有实测基线、分阶段成本与实施建议。
- `实验扩展评估.md`：两类机制直接实验的范围、实测基线、成本分级与实施建议。

## 一键重建

在 PowerShell 中运行：

```powershell
powershell -ExecutionPolicy Bypass -File "D:\xuexi\yanjiusheng\非平稳\ASOC_reframe\122\data\scripts\build_pdf.ps1"
```

构建流程为：

1. 校验 `body_revised_v2.tex` 的 126 个引用键、25 篇中文文献和禁用键；
2. 第一遍 XeLaTeX；
3. BibTeX；
4. 从最终 BBL 生成编号映射、附录 A 行、冻结分配修订表、编码手册和中文证据映射；
5. 第二遍和第三遍 XeLaTeX；
6. 复制最终 PDF、BBL 和 BLG；
7. 生成句级 `citation_map_v2.json`；
8. 刷新 `data_manifest.csv`；
9. 生成 `build_report.md`，再次刷新数据清单；
10. 执行 `verify_final_submission.py` 终检。

生成脚本：

- `data/scripts/build_body.py`：只校验正文，不重写正文，避免旧稿覆盖当前修订稿。
- `data/scripts/generate_final_assets.py`：生成编号、附录、编码表和清单。
- `data/scripts/generate_citation_map_v2.py`：生成句级引用映射。
- `data/scripts/write_build_report.py`：生成构建报告。
- `data/scripts/verify_final_submission.py`：执行最终交付核验。

## 单独核验

```powershell
python data/scripts/verify_final_submission.py
```

成功时输出 `"status": "PASSED"`。失败时返回非零退出码并列出具体问题。

## 复现输入

最终编号与附录重建依赖：

- 冻结编码表：`D:\xuexi\yanjiusheng\非平稳\corpus_audit\frozen_assignment_v2_1.csv`
- 50 篇整合表：`D:\xuexi\yanjiusheng\非平稳\ASOC_reframe\output\zh50_revision_20261201\literature_integration_50.csv`
- 最终选择记录：本目录 `temp/selected25.json`
- PDF 审计缓存：本目录 `temp/pdf_audit.json`
- 中文 PDF 与 OCR 原件：用户指定的 `zh_extension\wenxian` 与 `zh_extension\work\brief2`

不要手工修改 `data/supplementary_A_rows.tex`、`data/citation_key_number_crosswalk.csv` 或冻结分配修订表；这些文件应由最终 BBL 和生成脚本重新产生。

## 临时文件

`.aux`、`.log`、`.out`、`.toc`、`.spl`、SyncTeX、编译控制台日志及中间稿均位于 `temp/`，不影响根目录最终交付文件。
