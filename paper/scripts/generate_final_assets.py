# -*- coding: utf-8 -*-
"""Regenerate all final corpus, citation, appendix and manifest assets.

The script is intentionally data-driven. It reads the frozen 97-row assignment,
the final BBL, the final BibTeX, the 50-paper integration table and the selected
25-paper records. It aborts on missing keys, incomplete extension metadata, or a
crosswalk that is inconsistent with the final BBL.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from pypdf import PdfReader

BASE = Path(__file__).resolve().parents[2]
PROJECT = BASE.parent.parent
DATA = BASE / "data"
TEMP = BASE / "temp"
BBL = TEMP / "latex" / "main_revised.bbl"
BIB = DATA / "final_references.bib"
BODY = BASE / "body_revised_v2.tex"
FROZEN = PROJECT / "corpus_audit" / "frozen_assignment_v2_1.csv"
CODING = BASE.parent / "coding_manual.md"
INTEGRATION = BASE.parent / "output" / "zh50_revision_20261201" / "literature_integration_50.csv"
SELECTED = TEMP / "selected25.json"
PDF_AUDIT = TEMP / "pdf_audit.json"
PDF_DIR = PROJECT / "zh_extension" / "wenxian"
OCR_DIR = PROJECT / "zh_extension" / "work" / "brief2"

OUT_CROSSWALK = DATA / "citation_key_number_crosswalk.csv"
OUT_A_ROWS = DATA / "supplementary_A_rows.tex"
OUT_FROZEN = DATA / "frozen_assignment_v2_1_revised.csv"
OUT_MANUAL = DATA / "coding_manual_revised.md"
OUT_EVIDENCE = DATA / "chinese_evidence_map_25.csv"
OUT_AUDIT = DATA / "chinese_selection_audit.csv"
OUT_SOURCE = DATA / "source_manifest.csv"
OUT_DATA = DATA / "data_manifest.csv"
OUT_ZH_LIST = BASE / "中文文献最终整合清单.csv"

FINAL_25 = [
    "ZHEXT01Zhou2025", "ZHEXT02Geng2026", "ZHEXT03Li2025",
    "ZHEXT07Feng2025", "ZHEXT08Liu2025", "ZHEXT11Chen2024",
    "ZHEXT17Zhen2022", "ZHEXT18Wang2022", "ZHEXT19Wu2022",
    "ZHEXT22Zhang2022", "ZHEXT25Wang2022", "ZHEXT28Xu2020",
    "ZHEXT29Wang2021", "ZHEXT30Zhao2020", "ZHEXT31Wang2019",
    "ZHEXT32Zhang2019", "ZHEXT34Cao2018", "ZHEXT36Xu2018",
    "ZHEXT37Wang2018", "ZHEXT38Kang2018", "ZHEXT41Zhang2017",
    "ZHEXT42Wang2016", "ZHEXT46Li2015", "ZHEXT48Su2016",
    "ZHEXT50Zhang2015",
]
FINAL_IDS = [f"{i:02d}" for i in range(1, 51)]
RETAINED_IDS = {k[5:7] for k in FINAL_25}

EXCLUDED_REASONS = {
    "04": "方法名称、模型结构及分解—重组—误差修正链路与原文不符；不再作为比较证据。",
    "05": "数据集、样本区间和比较口径未闭环，无法确定结论适用对象。",
    "06": "B级资料，仅可作应用线索，未达到最终扩展语料标准。",
    "09": "风电电场、样本区间及误差修正口径未闭环。",
    "10": "研究对象为光伏电站，样本区间与指标口径未闭环。",
    "12": "对原文已有算法排序的表述不准确，存在结论误述。",
    "13": "末页OCR混入无关光储内容，全文证据链不完整。",
    "14": "风电场、样本区间及特征重组口径未闭环。",
    "15": "光伏电站、样本区间与多阶段校正口径未闭环。",
    "16": "交通数据采集范围、样本区间与任务定义未闭环。",
    "20": "站点、样本区间和比较对象未闭环。",
    "21": "场站与样本口径未闭环，无法定位比较条件。",
    "23": "流域、样本区间与指标口径未闭环。",
    "24": "地区、样本区间与指标口径未闭环。",
    "26": "B级资料，方法细节和比较条件不足以承担机制证据。",
    "27": "B级资料，仅可作为应用线索。",
    "33": "研究对象被泛化，原文结论不能支撑综述中的一般性主张。",
    "35": "流域、样本区间与重构口径未闭环。",
    "39": "数据集、平稳化操作和比较基线未闭环。",
    "40": "风电场与样本区间未闭环。",
    "43": "样本口径、比较基线和预测区间未闭环。",
    "44": "末页OCR为空，书目信息不完整，无法完成全文核验。",
    "45": "曾被错误用作强D1受控证据；原文设计不能承担该证据强度。",
    "47": "末页OCR与书目信息不完整，方法细节无法闭环。",
    "49": "B级资料，DOI及书目信息历史核验未完成。",
}

F2_ROWS = {
    "ZHEXT01Zhou2025": ("F2", "global-instance", "position-scale", "affine", "III", "L2"),
    "ZHEXT02Geng2026": ("F2", "global-instance", "position-scale", "affine", "III", "L2"),
    "ZHEXT03Li2025": ("F2", "global-instance", "position-scale", "affine", "III", "L2"),
    "ZHEXT08Liu2025": ("F2", "global-instance", "position-scale", "affine", "II", "L2"),
    "ZHEXT11Chen2024": ("F2", "global-instance", "position-scale", "affine", "II", "L2"),
    "ZHEXT38Kang2018": ("F2", "global-instance", "trend-seasonal", "state-recursion", "I", "L1"),
}
L1_EXTRA = {"ZHEXT29Wang2021", "ZHEXT41Zhang2017", "ZHEXT42Wang2016", "ZHEXT48Su2016"}

ZH_FIELDS = {
    "id": "序号", "file": "原文件名", "key": "引用键", "authors": "作者",
    "year": "年份", "title": "题名", "section": "对应综述位置",
    "claim": "所支持论点", "use": "使用方式", "verified": "核实状态",
    "question": "研究问题", "object": "研究对象/数据/样本",
    "method": "理论视角与研究方法", "finding": "核心发现",
    "relation": "与本文综述主题的关系", "comparison": "具体比较对象/可争论点",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def parse_bbl(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    keys = re.findall(r"\\bibitem\{([^}]+)\}", text)
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate citation key in BBL")
    return keys


def parse_bib(path: Path) -> dict[str, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    entries: dict[str, dict[str, str]] = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]+),", text):
        key = m.group(2).strip()
        i = m.end()
        depth = 1
        j = i
        while j < len(text) and depth:
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
            j += 1
        body = text[i:j-1]
        fields = {"ENTRYTYPE": m.group(1).lower()}
        for line in body.splitlines():
            fm = re.match(r"\s*(\w+)\s*=\s*\{(.*)\}\s*,?\s*$", line)
            if fm:
                fields[fm.group(1).lower()] = fm.group(2).strip()
        entries[key] = fields
    return entries


def zh_rows() -> list[dict[str, str]]:
    return read_csv(INTEGRATION)


def selected_payload() -> dict[str, dict[str, str]]:
    raw = json.loads(SELECTED.read_text(encoding="utf-8"))
    result = {}
    for r in raw:
        result[r[ZH_FIELDS["key"]]] = r
    if set(result) != set(FINAL_25):
        raise ValueError("selected25.json does not match the locked final 25 keys")
    return result


def extension_code(key: str) -> tuple[str, str, str, str, str, str]:
    if key in F2_ROWS:
        return F2_ROWS[key]
    layer = "L1" if key in L1_EXTRA else "L2"
    return ("F1", "component-level", "trend-seasonal", "component-recombination", "III", layer)


def tex_key(key: str) -> str:
    return key.replace("_", "\\_\\hspace{0pt}")


def build_context_partners() -> dict[str, set[str]]:
    text = BODY.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", text)
    partners: dict[str, set[str]] = defaultdict(set)
    for block in blocks:
        found: set[str] = set()
        for group in re.findall(r"\\cite\w*\{([^}]+)\}", block):
            found.update(x.strip() for x in group.split(",") if x.strip())
        for key in found:
            partners[key].update(found - {key})
    return partners


def pdf_info_by_id(integrations: list[dict[str, str]]) -> dict[str, dict]:
    audit = {x["doc_id"]: x for x in json.loads(PDF_AUDIT.read_text(encoding="utf-8"))}
    result = {}
    for r in integrations:
        doc = r[ZH_FIELDS["id"]]
        pdf = PDF_DIR / r[ZH_FIELDS["file"]]
        if not pdf.exists():
            raise FileNotFoundError(pdf)
        if doc in audit:
            pages = int(audit[doc]["Pages"])
            chars = int(audit[doc]["fulltext_chars"])
            pdf_hash = audit[doc]["sha256"]
        else:
            reader = PdfReader(str(pdf))
            pages = len(reader.pages)
            chars = -1
            pdf_hash = sha256(pdf)
        ocr = OCR_DIR / f"doc{int(doc):02d}.txt"
        if not ocr.exists():
            raise FileNotFoundError(ocr)
        ocr_text = ocr.read_text(encoding="utf-8", errors="replace")
        result[doc] = {
            "pdf_path": pdf, "pdf_pages": pages, "pdf_chars": chars,
            "pdf_sha256": pdf_hash, "ocr_path": ocr,
            "ocr_sha256": sha256(ocr), "ocr_lines": len(ocr_text.splitlines()),
            "ocr_chars": len(ocr_text),
        }
    return result


def main() -> None:
    keys = parse_bbl(BBL)
    bib = parse_bib(BIB)
    if len(keys) != 126:
        raise ValueError(f"Expected 126 BBL keys, got {len(keys)}")
    if set(keys) != set(bib):
        raise ValueError(f"BBL/BibTeX mismatch: BBL-only={set(keys)-set(bib)} BIB-only={set(bib)-set(keys)}")
    ref = {k: i + 1 for i, k in enumerate(keys)}
    frozen = read_csv(FROZEN)
    selected = selected_payload()
    integrations = zh_rows()
    integration_by_key = {r[ZH_FIELDS["key"]]: r for r in integrations}
    if len(integrations) != 50 or len(integration_by_key) != 50:
        raise ValueError("The 50-paper integration table is incomplete or duplicated")

    frozen_keys = {r["citation_key"] for r in frozen}
    if len(frozen) != 97 or len(frozen_keys) != 97:
        raise ValueError("Frozen assignment must contain 97 unique rows")
    if not frozen_keys.issubset(set(keys)):
        raise ValueError(f"Frozen keys absent from BBL: {sorted(frozen_keys-set(keys))}")

    for key in FINAL_25:
        fields = bib[key]
        for name in ("author", "title", "journal", "year", "volume", "number", "pages"):
            if not fields.get(name):
                raise ValueError(f"Missing {name} in BibTeX entry {key}")
        if not fields.get("doi") and "No DOI; verified" not in fields.get("note", ""):
            raise ValueError(f"Missing DOI and verified no-DOI note for {key}")
        if "[In Chinese]" not in fields["title"]:
            raise ValueError(f"Missing [In Chinese] marker for {key}")

    core_keys = frozen_keys
    chinese_keys = set(FINAL_25)
    adjacent_keys = set(keys) - core_keys - chinese_keys
    if len(adjacent_keys) != 4:
        raise ValueError(f"Expected four adjacent positioning sources, got {len(adjacent_keys)}")

    crosswalk = []
    for i, key in enumerate(keys, 1):
        origin = "core_97" if key in core_keys else ("chinese_extension_25" if key in chinese_keys else "adjacent_positioning_4")
        crosswalk.append({
            "ref_number": i, "entry_order": i, "citation_key": key,
            "corpus_origin": origin, "bbl_file": "data/final_references.bbl",
        })
    write_csv(OUT_CROSSWALK, crosswalk, ["ref_number", "entry_order", "citation_key", "corpus_origin", "bbl_file"])

    revised = []
    for r in frozen:
        key = r["citation_key"]
        revised.append({
            "row_index": r["row_index"], "corpus_origin": "core_97",
            "doc_id": "", "citation_key": key, "ref_number": ref[key],
            "family_v2": r["family_v2"], "axis1_v2": r["axis1_v2"],
            "axis2_v2": r["axis2_v2"], "axis3_v2": r["axis3_v2"],
            "grade_v2": r["grade_v2"], "layer_v2": r["layer_v2"],
            "source_version": r["version"], "freeze_date": r["freeze_date"],
        })
    for idx, key in enumerate(FINAL_25, 1):
        row = selected[key]
        family, a1, a2, a3, grade, layer = extension_code(key)
        revised.append({
            "row_index": str(97 + idx), "corpus_origin": "chinese_extension_25",
            "doc_id": row[ZH_FIELDS["id"]], "citation_key": key, "ref_number": ref[key],
            "family_v2": family, "axis1_v2": a1, "axis2_v2": a2,
            "axis3_v2": a3, "grade_v2": grade, "layer_v2": layer,
            "source_version": "2.1-ext-final", "freeze_date": "2026-12-02",
        })
    write_csv(OUT_FROZEN, revised, [
        "row_index", "corpus_origin", "doc_id", "citation_key", "ref_number",
        "family_v2", "axis1_v2", "axis2_v2", "axis3_v2", "grade_v2",
        "layer_v2", "source_version", "freeze_date",
    ])

    lines = ["% Generated by data/scripts/generate_final_assets.py. Do not edit by hand."]
    for r in revised:
        lines.append(
            f"\\texttt{{{tex_key(r['citation_key'])}}} & [{r['ref_number']}] & "
            f"{r['family_v2']} & {r['axis1_v2']} & {r['axis2_v2']} & "
            f"{r['axis3_v2']} & {r['grade_v2']} & {r['layer_v2']} \\\\"
        )
    OUT_A_ROWS.write_text("\n".join(lines) + "\n", encoding="utf-8")

    fam = Counter(r["family_v2"] for r in revised)
    lay = Counter(r["layer_v2"] for r in revised)
    coord = sum(1 for r in revised if r["axis1_v2"] not in {"n/a", "n/a (evidence)", "n/a (out-of-family)"})
    if len(revised) != 122 or fam["F1"] != 43 or fam["F2"] != 29 or fam["F3"] != 23 or fam["F4"] != 22 or fam["F5 (out-of-family)"] != 3:
        raise ValueError(f"Unexpected family totals: {fam}")
    if coord != 99 or lay["L1"] != 14 or lay["L2"] != 25 or lay["L3"] != 10 or lay["L4"] != 7:
        raise ValueError(f"Unexpected coordinate/layer totals: coord={coord}, layers={lay}")

    partners = build_context_partners()
    for key in FINAL_25:
        if not partners.get(key):
            raise ValueError(f"Chinese extension does not enter a multi-source paragraph: {key}")

    pdf_info = pdf_info_by_id(integrations)
    evidence = []
    zh_list = []
    for key in FINAL_25:
        row = selected[key]
        doc = row[ZH_FIELDS["id"]]
        info = pdf_info[doc]
        family, a1, a2, a3, grade, layer = extension_code(key)
        basic = integration_by_key[key]
        partners_txt = ";".join(sorted(partners[key]))
        evidence.append({
            "doc_id": doc, "citation_key": key, "ref_number": ref[key],
            "corpus_origin": "chinese_extension_25",
            "bibliographic_source": "data/final_references.bib",
            "title": basic[ZH_FIELDS["title"]], "authors": basic[ZH_FIELDS["authors"]],
            "year": basic[ZH_FIELDS["year"]], "journal": bib[key]["journal"],
            "volume": bib[key]["volume"], "number": bib[key]["number"],
            "pages": bib[key]["pages"],
            "doi": bib[key].get("doi", "No DOI; verified"),
            "research_question": basic[ZH_FIELDS["question"]],
            "research_object_data": basic[ZH_FIELDS["object"]],
            "method": basic[ZH_FIELDS["method"]],
            "core_finding": basic[ZH_FIELDS["finding"]],
            "family": family, "axis1": a1, "axis2": a2, "axis3": a3,
            "grade": grade, "evidence_layer": layer,
            "mechanism_coordinate": f"{a1} / {a2} / {a3}",
            "section_location": basic[ZH_FIELDS["section"]],
            "supported_argument": basic[ZH_FIELDS["claim"]],
            "use_mode": basic[ZH_FIELDS["use"]],
            "integration_partners": partners_txt,
            "multi_source_unit": "yes",
            "pdf_path": str(info["pdf_path"]),
            "pdf_sha256": info["pdf_sha256"], "pdf_pages": info["pdf_pages"],
            "ocr_path": str(info["ocr_path"]), "ocr_sha256": info["ocr_sha256"],
            "ocr_lines": info["ocr_lines"], "verification_status": "final_verified",
        })
        zh_list.append({
            "序号": doc, "引用键": key, "最终参考文献编号": ref[key],
            "作者": basic[ZH_FIELDS["authors"]], "年份": basic[ZH_FIELDS["year"]],
            "题名": basic[ZH_FIELDS["title"]], "期刊": bib[key]["journal"],
            "卷": bib[key]["volume"], "期": bib[key]["number"], "页码": bib[key]["pages"],
            "DOI": bib[key].get("doi", "No DOI; verified"),
            "综述位置": basic[ZH_FIELDS["section"]], "所支持论点": basic[ZH_FIELDS["claim"]],
            "使用方式": basic[ZH_FIELDS["use"]], "机制家族": family,
            "机制坐标": f"{a1} / {a2} / {a3}", "恢复等级": grade,
            "证据层": layer, "同段多文献比较键": partners_txt,
            "核验状态": "终审通过",
        })
    write_csv(OUT_EVIDENCE, evidence, list(evidence[0].keys()))
    write_csv(OUT_ZH_LIST, zh_list, list(zh_list[0].keys()))

    audit = []
    for row in integrations:
        doc = row[ZH_FIELDS["id"]]
        key = row[ZH_FIELDS["key"]]
        info = pdf_info[doc]
        retained = doc in RETAINED_IDS
        if retained:
            full_status = f"PDF全文可读（{info['pdf_pages']}页，提取{info['pdf_chars']}字符）；OCR文本可读（{info['ocr_lines']}行）"
            bib_status = "完整：作者、年份、题名、期刊、卷、期、页码及DOI或已核无DOI；[In Chinese]已标注"
            object_status = "明确"
            verified_status = "已核实：方法、结果和结论与全文、表格或图对应"
            use_status = row[ZH_FIELDS["use"]] + f"；同段比较文献：{';'.join(sorted(partners[key]))}"
            final_status = "终审通过（最终25篇）"
            claim = row[ZH_FIELDS["claim"]]
        else:
            reason = EXCLUDED_REASONS[doc]
            full_status = f"PDF存在（{info['pdf_pages']}页，提取{info['pdf_chars']}字符）；OCR文本存在（{info['ocr_lines']}行）；终审未采用"
            if any(x in reason for x in ["B级", "书目", "OCR"]):
                bib_status = "未纳入最终书目；终审发现资料等级、OCR或书目信息不足"
            else:
                bib_status = "未转入最终书目；终审剔除"
            object_status = "否/未闭环" if any(x in reason for x in ["样本", "流域", "地区", "对象", "站点", "场站", "数据", "口径", "电场", "电站"]) else "部分"
            verified_status = "未通过终审：按下列剔除原因停止使用"
            use_status = "未进入最终正文、参考文献或附录"
            final_status = "终审剔除（不得从已知问题文献回补）"
            claim = "原拟支持：" + row[ZH_FIELDS["claim"]] + "；终审未采用"
        audit.append({
            "原文件名": row[ZH_FIELDS["file"]], "citation_key": key,
            "作者": row[ZH_FIELDS["authors"]], "年份": row[ZH_FIELDS["year"]],
            "题名": row[ZH_FIELDS["title"]],
            "全文和OCR状态": full_status, "书目完整性": bib_status,
            "研究对象与数据是否明确": object_status,
            "方法结果和结论是否核实": verified_status,
            "保留或剔除": "保留" if retained else "剔除",
            "剔除原因": "" if retained else EXCLUDED_REASONS[doc],
            "原文页码或文件位置": f"PDF pp. 1-{info['pdf_pages']}; OCR doc{int(doc):02d}.txt lines 1-{info['ocr_lines']}",
            "可支持的综述论点": claim,
            "最终使用方式": use_status, "核验状态": final_status,
        })
    if len(audit) != 50 or sum(x["保留或剔除"] == "保留" for x in audit) != 25:
        raise ValueError("Selection audit must contain all 50 rows and exactly 25 retained rows")
    if set(x["citation_key"] for x in audit if x["保留或剔除"] == "保留") != set(FINAL_25):
        raise ValueError("Selection audit retained keys do not match FINAL_25")
    if any("待核实" in x["剔除原因"] for x in audit):
        raise ValueError("Excluded reason uses prohibited pending language")
    write_csv(OUT_AUDIT, audit, list(audit[0].keys()))

    source = []
    for key in FINAL_25:
        doc = selected[key][ZH_FIELDS["id"]]
        info = pdf_info[doc]
        source.append({
            "source_id": f"ZH{doc}", "citation_key": key, "doc_id": doc,
            "pdf_path": str(info["pdf_path"]), "pdf_sha256": info["pdf_sha256"],
            "pdf_pages": info["pdf_pages"], "ocr_path": str(info["ocr_path"]),
            "ocr_sha256": info["ocr_sha256"], "ocr_lines": info["ocr_lines"],
            "bibliographic_source": "data/final_references.bib",
            "bibliographic_status": "complete_verified",
            "verification_status": "final_verified",
        })
    write_csv(OUT_SOURCE, source, list(source[0].keys()))

    manual = CODING.read_text(encoding="utf-8")
    manual += f"""

## 14. Final integrated corpus (version 2.1-ext-final)

The final manuscript uses one integrated mechanism corpus: the frozen 97-source core, 25 verified Chinese-language extension sources, and four adjacent positioning papers cited but not mechanism-coded. The machine-readable final assignment is `data/frozen_assignment_v2_1_revised.csv`; the display numbers in it are generated from the final BBL via `data/citation_key_number_crosswalk.csv`.

The extension rows use the same controlled vocabulary and mechanism-coordinate rules as the core. Twenty-five extension entries are retained: 19 are F1 component-level / trend-seasonal / component-recombination / Grade III / L2; six are F2 with the coordinates listed below, one of which is L1. The final integrated totals are {len(revised)} rows, {coord} mechanism coordinates, and evidence layers L1={lay['L1']}, L2={lay['L2']}, L3={lay['L3']}, L4={lay['L4']}, not applicable={lay['--']}.

| Citation key | Family | Axis 1 | Axis 2 | Axis 3 | Grade | Layer |
|---|---|---|---|---|---|---|
""" + "\n".join(
        f"| `{r['citation_key']}` | {r['family_v2']} | {r['axis1_v2']} | {r['axis2_v2']} | {r['axis3_v2']} | {r['grade_v2']} | {r['layer_v2']} |"
        for r in revised if r["corpus_origin"] == "chinese_extension_25"
    ) + "\n\nReference numbers are display values regenerated from the final BBL. The stable primary identifier remains the citation key.\n"
    OUT_MANUAL.write_text(manual, encoding="utf-8")

    modules = [
        (BIB, "final_bibtex", "data/scripts/generate_final_assets.py", "126 bibliography records"),
        (DATA / "final_references.bbl", "final_bbl", "bibtex", "generated bibliography"),
        (DATA / "final_references.blg", "final_bibtex_log", "bibtex", "BibTeX build log"),
        (OUT_CROSSWALK, "citation_crosswalk", "data/scripts/generate_final_assets.py", "126 key-number rows"),
        (OUT_FROZEN, "mechanism_assignment", "data/scripts/generate_final_assets.py", "122 integrated coding rows"),
        (OUT_A_ROWS, "appendix_rows", "data/scripts/generate_final_assets.py", "generated from crosswalk and assignment"),
        (OUT_MANUAL, "coding_manual", "data/scripts/generate_final_assets.py", "manual plus final extension coding"),
        (OUT_EVIDENCE, "chinese_evidence_map", "data/scripts/generate_final_assets.py", "25 verified extension records"),
        (OUT_AUDIT, "chinese_selection_audit", "data/scripts/generate_final_assets.py", "all 50 selection decisions"),
        (OUT_SOURCE, "source_manifest", "data/scripts/generate_final_assets.py", "25 PDF and OCR source hashes"),
        (OUT_ZH_LIST, "chinese_integration_list", "data/scripts/generate_final_assets.py", "25 verified extension records"),
        (DATA / "citation_map_v2.json", "citation_map", "data/scripts/generate_citation_map_v2.py", "sentence-level citations with final PDF page anchors"),
    ]
    for p in sorted((DATA / "generated").glob("*")):
        if p.is_file():
            modules.append((p, "generated_asset", "provided generated asset", "not recomputed"))
    for p in sorted((DATA / "figures").glob("*.pdf")):
        modules.append((p, "figure", "provided/generated figure asset", "not recomputed"))

    package_artifacts = [
        (BASE / "main_revised.pdf", "final_pdf", "xelatex", "final compiled manuscript"),
        (BASE / "main_revised.tex", "manuscript_entry", "author-maintained", "single complete manuscript entry"),
        (BASE / "titlepage_revised_v2.tex", "manuscript_component", "author-maintained", "title page and abstract"),
        (BASE / "body_revised_v2.tex", "manuscript_component", "author-maintained", "complete revised body"),
        (BASE / "declarations.tex", "manuscript_component", "author-maintained", "declarations"),
        (BASE / "supplementary_A_revised.tex", "manuscript_component", "author-maintained", "Appendix A wrapper"),
        (BASE / "supplementary_B_revised.tex", "manuscript_component", "author-maintained", "Appendix B"),
        (BASE / "supplementary_C_revised.tex", "manuscript_component", "author-maintained", "Appendix C"),
        (BASE / "README.md", "reproduction_readme", "author-maintained", "rebuild instructions"),
        (BASE / "修改说明.md", "revision_note", "author-maintained", "revision record"),
        (BASE / "待核实事项.md", "excluded_item_note", "author-maintained", "excluded-item and historical issues"),
        (BASE / "build_report.md", "build_report", "data/scripts/write_build_report.py", "generated build report"),
        (BASE / "实验扩展评估.md", "experiment_extension_assessment", "author-maintained", "direct-lineage experiment cost and value assessment"),
        (BASE / "data" / "scripts" / "verify_final_submission.py", "verification_script", "author-maintained", "final submission checks"),
        (BASE / "data" / "scripts" / "write_build_report.py", "build_report_script", "author-maintained", "build report generator"),
        (BASE / "data" / "scripts" / "build_pdf.ps1", "build_script", "author-maintained", "complete build entry"),
        (BASE / "data" / "scripts" / "generate_final_assets.py", "asset_generator", "author-maintained", "citation, appendix and manifest generator"),
        (BASE / "data" / "scripts" / "generate_citation_map_v2.py", "citation_map_generator", "author-maintained", "sentence-level citation map generator"),
        (BASE / "data" / "scripts" / "build_body.py", "body_validator", "author-maintained", "guards the canonical body from stale regeneration"),
    ]
    for p, kind, gen, note in package_artifacts:
        if p.exists():
            modules.append((p, kind, gen, note))

    generated_kinds = {
        "citation_crosswalk", "mechanism_assignment", "appendix_rows",
        "chinese_evidence_map", "chinese_selection_audit", "source_manifest",
        "citation_map", "chinese_integration_list",
    }
    manifest = []
    seen: set[Path] = set()
    for p, kind, gen, note in modules:
        resolved = p.resolve()
        if resolved in seen:
            continue
        if not p.exists():
            raise FileNotFoundError(p)
        seen.add(resolved)
        manifest.append({
            "artifact_type": kind,
            "artifact_path": str(p.relative_to(BASE)).replace("\\", "/"),
            "source_inputs": "final_references.bib; frozen_assignment_v2_1.csv; selected25.json; BBL"
                if kind in generated_kinds else "",
            "sha256": sha256(p), "generated_by": gen, "notes": note,
        })
    write_csv(OUT_DATA, manifest, list(manifest[0].keys()))

    print(json.dumps({
        "bbl_keys": len(keys), "crosswalk_rows": len(crosswalk),
        "assignment_rows": len(revised), "family_totals": dict(fam),
        "layer_totals": dict(lay), "mechanism_coordinates": coord,
        "retained_chinese": len(FINAL_25), "excluded_chinese": len(EXCLUDED_REASONS),
        "appendix_rows": len(lines) - 1,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()