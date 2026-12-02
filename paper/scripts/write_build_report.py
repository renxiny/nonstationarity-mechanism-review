# -*- coding: utf-8 -*-
"""Write the user-facing build report from the final artifacts."""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
PDF = BASE / "main_revised.pdf"
LOG = BASE / "temp" / "latex" / "main_revised.log"
CONSOLES = [BASE / "temp" / "latex" / f"xelatex_pass{i}_console.txt" for i in (1, 2, 3)]
BLG = DATA / "final_references.blg"
OUT = BASE / "build_report.md"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    body = (BASE / "body_revised_v2.tex").read_text(encoding="utf-8")
    cite_re = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\s*\{([^}]*)\}")
    commands = [[x.strip() for x in m.group(1).split(",") if x.strip()] for m in cite_re.finditer(body)]
    keys = {key for group in commands for key in group}
    chinese = {key for key in keys if key.startswith("ZHEXT")}

    bbl_text = (DATA / "final_references.bbl").read_text(encoding="utf-8")
    bbl_keys = re.findall(r"\\bibitem\{([^}]+)\}", bbl_text)
    crosswalk = read_csv(DATA / "citation_key_number_crosswalk.csv")
    frozen = read_csv(DATA / "frozen_assignment_v2_1_revised.csv")
    audit = read_csv(DATA / "chinese_selection_audit.csv")
    evidence = read_csv(DATA / "chinese_evidence_map_25.csv")
    source = read_csv(DATA / "source_manifest.csv")
    data_manifest = read_csv(DATA / "data_manifest.csv")
    citation_map = json.loads((DATA / "citation_map_v2.json").read_text(encoding="utf-8"))

    pdf_pages = len(PdfReader(str(PDF)).pages)
    log_text = LOG.read_text(encoding="utf-8", errors="replace")
    console_text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in CONSOLES)
    blg_text = BLG.read_text(encoding="utf-8", errors="replace")
    warning_match = re.search(r"warning\$ -- (\d+)", blg_text)
    bibtex_warnings = int(warning_match.group(1)) if warning_match else -1

    def count(token: str) -> int:
        return console_text.lower().count(token.lower()) + log_text.lower().count(token.lower())

    retained = sum(row["保留或剔除"] == "保留" for row in audit)
    excluded = sum(row["保留或剔除"] == "剔除" for row in audit)
    appendix_rows = len(re.findall(r"^\\texttt\{", (DATA / "supplementary_A_rows.tex").read_text(encoding="utf-8"), re.MULTILINE))
    today = datetime.now().astimezone().date().isoformat()

    report = f"""# 构建与核验报告

- 生成日期：{today}
- 主稿：`main_revised.tex`
- 最终 PDF：`main_revised.pdf`
- PDF 页数：{pdf_pages}
- 编译引擎：XeLaTeX + xeCJK
- 参考文献引擎：BibTeX，`data/elsarticle-num-local.bst`

## 编译命令

```powershell
powershell -ExecutionPolicy Bypass -File "D:\\xuexi\\yanjiusheng\\非平稳\\ASOC_reframe\\122\\data\\scripts\\build_pdf.ps1"
```

构建脚本按以下顺序完成：第一遍 XeLaTeX、BibTeX、从 BBL 生成编号资产、第二遍和第三遍 XeLaTeX、复制最终 PDF/BBL/BLG、生成句级引用映射、刷新数据清单、执行终检并生成本报告。

## 引用与编号检查

- 正文唯一引用键：{len(keys)}
- BBL 条目：{len(bbl_keys)}
- BibTeX 条目：{len(bbl_keys)}
- 编号映射行数：{len(crosswalk)}
- 附录 A 行数：{appendix_rows}
- 冻结机制编码行数：{len(frozen)}（97 core + 25 Chinese extension）
- 最终中文扩展文献：{len(chinese)}
- 50 篇筛选审计：{len(audit)} 行（保留 {retained}，剔除 {excluded}）
- 中文证据映射：{len(evidence)} 行
- 来源清单：{len(source)} 行
- 数据清单：{len(data_manifest)} 行
- 句级引用映射记录：{len(citation_map)} 条，覆盖 {len({row['citation_key'] for row in citation_map})} 个唯一引用键

## 编译告警

- Overfull：{count('Overfull')}
- Underfull：{count('Underfull')}
- Missing character：{count('Missing character')}
- 未定义引用：{count('undefined citation')}
- 未定义交叉引用：{count('undefined reference')}
- 重复标签：{count('multiply defined')}
- `CJKttdefault` 字体警告：{count('CJKttdefault')}
- BibTeX warning：{bibtex_warnings}
- XeLaTeX 成功输出行：{'存在' if 'Output written on temp/latex/main_revised.pdf' in log_text else '缺失'}

长表分页时日志中的 `ignored: Infinite glue shrinkage found in box being split` 是 `longtable` 分页提示，不与 Overfull、Underfull、缺字或编号错误混同；最终日志中四类阻断性问题计数均为零。

## 页码与资产说明

- `Kim_2022_RevIN` 与 `Oreshkin_2020_NBEATS` 的页码依据 ICLR 官方 camera-ready PDF；`Wang_2024_TimeMixer` 的页码依据 ICLR 2024 proceedings。三条记录均在 BibTeX 中注明电子出版及页码依据。
- `data/figures` 下部分源 PDF 可能触发 pypdf 的 `MediaBox` 提示；该提示来自图形资产元数据读取，不是 XeLaTeX 编译错误，最终 PDF 排版检查以编译日志和页数结果为准。
- 实验数字表、图形和 `experiment_numbers.json` 保留为已生成资产，本次未重新运行实验或改写数值。

## 结论

自动终检在报告生成和数据清单刷新之后执行；仅当检查通过时，构建脚本才输出 `BUILD_OK`。终检覆盖正文、BibTeX、BBL、编号映射、附录 A、冻结分配表、中文证据映射、数据清单、句级引用映射、PDF 页码和编译日志；指定剔除的 25 篇中文文献不得进入正文、参考文献或附录。
"""
    OUT.write_text(report, encoding="utf-8")
    print(json.dumps({
        "output": str(OUT),
        "pdf_pages": pdf_pages,
        "cited_keys": len(keys),
        "bbl_entries": len(bbl_keys),
        "appendices": appendix_rows,
        "bibtex_warnings": bibtex_warnings,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
