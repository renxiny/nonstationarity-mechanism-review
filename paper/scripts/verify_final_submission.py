# -*- coding: utf-8 -*-
"""Verify the final submission package before delivery.

The script checks the manuscript, bibliography, BBL, generated appendix,
Chinese evidence map, manifests, citation map, PDF and build logs against one
another. It never rewrites manuscript content.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
BODY = BASE / "body_revised_v2.tex"
BIB = DATA / "final_references.bib"
BBL = DATA / "final_references.bbl"
BLG = DATA / "final_references.blg"
CROSSWALK = DATA / "citation_key_number_crosswalk.csv"
FROZEN = DATA / "frozen_assignment_v2_1_revised.csv"
A_ROWS = DATA / "supplementary_A_rows.tex"
A_TEX = BASE / "supplementary_A_revised.tex"
AUDIT = DATA / "chinese_selection_audit.csv"
EVIDENCE = DATA / "chinese_evidence_map_25.csv"
SOURCE = DATA / "source_manifest.csv"
DATA_MANIFEST = DATA / "data_manifest.csv"
CITATION_MAP = DATA / "citation_map_v2.json"
ASSESS = BASE / "实验扩展评估.md"
PDF = BASE / "main_revised.pdf"
TEMP_PDF = BASE / "temp" / "latex" / "main_revised.pdf"
LOG = BASE / "temp" / "latex" / "main_revised.log"
PASS_LOGS = [BASE / "temp" / "latex" / f"xelatex_pass{i}_console.txt" for i in (1, 2, 3)]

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
REMOVED_PREFIXES = {
    f"ZHEXT{i:02d}" for i in [
        4, 5, 6, 9, 10, 12, 13, 14, 15, 16, 20, 21, 23, 24, 26,
        27, 33, 35, 39, 40, 43, 44, 45, 47, 49,
    ]
}
CITE_RE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\s*\{([^}]*)\}")
AUTO_URL = "https://proceedings.neurips.cc/paper_files/paper/2021/file/bcc0d400288793e8bdcd7c19a8ac0c2b-Paper.pdf"
EXPECTED_REFS = {
    "Dudek_2023_STD": 73,
    "He_2025_RobustMTS": 99,
    "Salvador_2007_AccurateDTW": 20,
    "Zhang_2023_DFNet": 79,
    "Wang_2024_VHT": 98,
    "Wu_2021_Autoformer": 17,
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


def parse_bib(text: str) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,]+),", text):
        key = match.group(2).strip()
        i = match.end()
        depth = 1
        j = i
        while j < len(text) and depth:
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
            j += 1
        if depth:
            raise ValueError(f"Unbalanced BibTeX entry: {key}")
        fields = {"ENTRYTYPE": match.group(1).lower()}
        body = text[i:j-1]
        for line in body.splitlines():
            field = re.match(r"\s*(\w+)\s*=\s*\{(.*)\}\s*,?\s*$", line)
            if field:
                fields[field.group(1).lower()] = field.group(2).strip()
        entries[key] = fields
    return entries


def main() -> None:
    failures: list[str] = []
    counts: dict[str, int] = {}

    def check(condition: bool, message: str) -> None:
        if not condition:
            failures.append(message)

    required = [
        BODY, BIB, BBL, BLG, CROSSWALK, FROZEN, A_ROWS, A_TEX, AUDIT,
        EVIDENCE, SOURCE, DATA_MANIFEST, CITATION_MAP, ASSESS, PDF, TEMP_PDF,
        LOG, *PASS_LOGS,
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing required submission files:\n" + "\n".join(missing))

    body_text = BODY.read_text(encoding="utf-8")
    title_text = (BASE / "titlepage_revised_v2.tex").read_text(encoding="utf-8")
    declarations = (BASE / "declarations.tex").read_text(encoding="utf-8")
    supplementary = "\n".join(
        (BASE / f).read_text(encoding="utf-8")
        for f in ["supplementary_A_revised.tex", "supplementary_B_revised.tex", "supplementary_C_revised.tex"]
    )
    combined_manuscript = "\n".join([title_text, body_text, declarations, supplementary])

    commands = [
        [key.strip() for key in match.group(1).split(",") if key.strip()]
        for match in CITE_RE.finditer(body_text)
    ]
    cited_keys = {key for group in commands for key in group}
    counts["citation_commands"] = len(commands)
    counts["cited_unique_keys"] = len(cited_keys)
    counts["max_keys_per_command"] = max((len(group) for group in commands), default=0)
    check(len(cited_keys) == 126, f"Expected 126 cited keys, got {len(cited_keys)}")
    check(counts["max_keys_per_command"] <= 4, "A citation command contains more than four keys")

    bbl_text = BBL.read_text(encoding="utf-8")
    bbl_keys = re.findall(r"\\bibitem\{([^}]+)\}", bbl_text)
    bib_text = BIB.read_text(encoding="utf-8")
    bib = parse_bib(bib_text)
    counts["bbl_entries"] = len(bbl_keys)
    counts["bib_entries"] = len(bib)
    check(len(bbl_keys) == 126, f"Expected 126 BBL entries, got {len(bbl_keys)}")
    check(len(bbl_keys) == len(set(bbl_keys)), "Duplicate citation key in BBL")
    check(len(bib) == 126, f"Expected 126 BibTeX entries, got {len(bib)}")
    check(set(bbl_keys) == set(bib), "BibTeX and BBL keys differ")
    check(set(bbl_keys) == cited_keys, "Body and BBL key sets differ")
    check(set(FINAL_25).issubset(cited_keys), "A final Chinese key is not cited in the body")

    chinese_cited = {key for key in cited_keys if key.startswith("ZHEXT")}
    counts["chinese_cited"] = len(chinese_cited)
    check(chinese_cited == set(FINAL_25), "The cited Chinese key set differs from the final 25")
    removed_hits = sorted(
        key for key in set(bib) | set(bbl_keys) | cited_keys
        if any(key.startswith(prefix) for prefix in REMOVED_PREFIXES)
    )
    check(not removed_hits, f"Removed Chinese keys remain in manuscript or bibliography: {removed_hits}")
    check(all(prefix not in combined_manuscript for prefix in REMOVED_PREFIXES),
          "A removed Chinese key prefix remains in manuscript components")

    crosswalk_rows = read_csv(CROSSWALK)
    crosswalk = {row["citation_key"]: row for row in crosswalk_rows}
    counts["crosswalk_rows"] = len(crosswalk_rows)
    check(len(crosswalk_rows) == 126 and len(crosswalk) == 126, "Crosswalk must contain 126 unique keys")
    check(set(crosswalk) == cited_keys, "Crosswalk and body key sets differ")
    for key, expected_ref in EXPECTED_REFS.items():
        check(key in crosswalk, f"Expected regression key missing from crosswalk: {key}")
        if key in crosswalk:
            check(crosswalk[key]["ref_number"] == str(expected_ref),
                  f"Regression reference mismatch for {key}: expected {expected_ref}, got {crosswalk[key]['ref_number']}")
    check([int(row["ref_number"]) for row in crosswalk_rows] == list(range(1, 127)),
          "Crosswalk reference numbers are not the final BBL order")

    frozen_rows = read_csv(FROZEN)
    frozen = {row["citation_key"]: row for row in frozen_rows}
    counts["frozen_rows"] = len(frozen_rows)
    check(len(frozen_rows) == 122 and len(frozen) == 122, "Frozen assignment must contain 122 unique rows")
    check(len([r for r in frozen_rows if r["corpus_origin"] == "core_97"]) == 97,
          "Frozen assignment must contain 97 core rows")
    check(len([r for r in frozen_rows if r["corpus_origin"] == "chinese_extension_25"]) == 25,
          "Frozen assignment must contain 25 Chinese extension rows")
    check(all(row["citation_key"] in crosswalk for row in frozen_rows),
          "Frozen assignment contains a key absent from the crosswalk")
    for row in frozen_rows:
        check(row["ref_number"] == crosswalk[row["citation_key"]]["ref_number"],
              f"Frozen reference mismatch for {row['citation_key']}")
    salvador = frozen.get("Salvador_2007_AccurateDTW")
    check(salvador is not None, "Salvador_2007_AccurateDTW is absent from the revised frozen assignment")
    if salvador:
        check(salvador["family_v2"] == "F5 (out-of-family)",
              "Salvador_2007_AccurateDTW has the wrong family assignment")
        check(salvador["axis2_v2"] == "alignment (out-of-family)",
              "Salvador_2007_AccurateDTW has the wrong Axis 2 assignment")

    a_rows_text = A_ROWS.read_text(encoding="utf-8")
    row_pattern = re.compile(r"^\\texttt\{(.*?)\}\s*&\s*\[(\d+)\]", re.MULTILINE)
    a_rows = []
    for match in row_pattern.finditer(a_rows_text):
        key = match.group(1).replace("\\_\\hspace{0pt}", "_")
        a_rows.append((key, match.group(2)))
    counts["appendix_rows"] = len(a_rows)
    check(len(a_rows) == 122, f"Appendix A must contain 122 rows, got {len(a_rows)}")
    check(len({key for key, _ in a_rows}) == 122, "Appendix A contains duplicate citation keys")
    check({key for key, _ in a_rows} == set(frozen), "Appendix A and frozen-assignment key sets differ")
    for key, ref_number in a_rows:
        check(ref_number == crosswalk[key]["ref_number"], f"Appendix A reference mismatch for {key}")
    check(set(FINAL_25).issubset({key for key, _ in a_rows}), "A final Chinese key is absent from Appendix A")
    check("\\input{data/supplementary_A_rows.tex}" in A_TEX.read_text(encoding="utf-8"), "Appendix A wrapper does not use the generated rows")
    a_row_map = dict(a_rows)
    check(a_row_map.get("Salvador_2007_AccurateDTW") == "20",
          "Appendix A misassigns Salvador_2007_AccurateDTW")
    check(a_row_map.get("Dudek_2023_STD") == "73", "Appendix A misassigns Dudek_2023_STD")
    check(a_row_map.get("Zhang_2023_DFNet") == "79", "Appendix A misassigns Zhang_2023_DFNet")
    check(a_row_map.get("Wang_2024_VHT") == "98", "Appendix A misassigns Wang_2024_VHT")
    check(a_row_map.get("He_2025_RobustMTS") == "99", "Appendix A misassigns He_2025_RobustMTS")
    check(a_row_map.get("Wu_2021_Autoformer") == "17", "Appendix A misassigns Wu_2021_Autoformer")

    autoformer = bib.get("Wu_2021_Autoformer", {})
    check(autoformer.get("url", "").strip() == AUTO_URL,
          "Autoformer BibTeX URL is not the canonical NeurIPS proceedings URL")
    check(bib_text.count(AUTO_URL) == 1, "Autoformer canonical URL is duplicated or absent in BibTeX")
    for malformed in ("[https://proceedings]", "proceedings neurips cc", "Paper pdf"):
        check(malformed not in bib_text and malformed not in bbl_text and malformed not in combined_manuscript,
              f"Malformed Autoformer URL fragment remains: {malformed}")

    audit_rows = read_csv(AUDIT)
    counts["audit_rows"] = len(audit_rows)
    retained = {row["citation_key"] for row in audit_rows if row["保留或剔除"] == "保留"}
    excluded = {row["citation_key"] for row in audit_rows if row["保留或剔除"] == "剔除"}
    check(len(audit_rows) == 50, f"Selection audit must contain 50 rows, got {len(audit_rows)}")
    check(len(retained) == 25 and retained == set(FINAL_25), "Selection audit retained keys differ from the final 25")
    check(len(excluded) == 25, f"Selection audit must contain 25 excluded keys, got {len(excluded)}")
    check(all(any(key.startswith(prefix) for prefix in REMOVED_PREFIXES) for key in excluded),
          "Selection audit excluded keys differ from the specified removal list")
    check(all(row["剔除原因"].strip() for row in audit_rows if row["保留或剔除"] == "剔除"),
          "An excluded audit row has no reason")
    check(not any("待核实" in " ".join(row.values()) for row in audit_rows if row["保留或剔除"] == "保留"),
          "A retained audit row still contains pending-verification language")

    evidence_rows = read_csv(EVIDENCE)
    evidence = {row["citation_key"]: row for row in evidence_rows}
    counts["chinese_evidence_rows"] = len(evidence_rows)
    check(len(evidence_rows) == 25 and set(evidence) == set(FINAL_25),
          "Chinese evidence map must contain exactly the final 25 keys")
    required_evidence_fields = [
        "citation_key", "ref_number", "title", "authors", "year", "journal",
        "volume", "number", "pages", "doi", "research_question",
        "research_object_data", "method", "core_finding", "family", "axis1",
        "axis2", "axis3", "grade", "evidence_layer", "mechanism_coordinate",
        "section_location", "supported_argument", "use_mode",
        "integration_partners", "verification_status",
    ]
    for row in evidence_rows:
        for field in required_evidence_fields:
            check(bool(row.get(field, "").strip()), f"Missing {field} for {row.get('citation_key', '?')}")
        check(row["ref_number"] == crosswalk[row["citation_key"]]["ref_number"],
              f"Evidence-map reference mismatch for {row['citation_key']}")
        check(row["evidence_layer"] in {"L1", "L2", "L3", "L4"},
              f"Invalid evidence layer for {row['citation_key']}")
        check(len([part for part in row["mechanism_coordinate"].split("/") if part.strip()]) == 3,
              f"Invalid mechanism coordinate for {row['citation_key']}")
        check(row["verification_status"] == "final_verified",
              f"Unverified Chinese source: {row['citation_key']}")
        check("待核实" not in " ".join(row.values()), f"Pending language in evidence row {row['citation_key']}")
        bib_row = bib[row["citation_key"]]
        for field in ("author", "title", "journal", "year", "volume", "number", "pages"):
            check(bool(bib_row.get(field, "").strip()), f"Missing BibTeX {field} for {row['citation_key']}")
        check(bool(bib_row.get("doi", "").strip()) or "No DOI; verified" in bib_row.get("note", ""),
              f"Missing DOI and verified no-DOI note for {row['citation_key']}")
        check("[In Chinese]" in bib_row.get("title", ""),
              f"Missing [In Chinese] marker for {row['citation_key']}")

    for key in ("Kim_2022_RevIN", "Oreshkin_2020_NBEATS", "Wang_2024_TimeMixer"):
        check(bool(bib.get(key, {}).get("pages", "").strip()), f"Missing page range for {key}")

    source_rows = read_csv(SOURCE)
    counts["source_manifest_rows"] = len(source_rows)
    check(len(source_rows) == 25 and {row["citation_key"] for row in source_rows} == set(FINAL_25),
          "Source manifest must contain exactly the final 25")
    for row in source_rows:
        pdf_path = Path(row["pdf_path"])
        ocr_path = Path(row["ocr_path"])
        check(pdf_path.exists(), f"PDF source missing: {pdf_path}")
        check(ocr_path.exists(), f"OCR source missing: {ocr_path}")
        if pdf_path.exists():
            check(sha256(pdf_path) == row["pdf_sha256"], f"PDF hash mismatch for {row['citation_key']}")
            check(len(PdfReader(str(pdf_path)).pages) == int(row["pdf_pages"]),
                  f"PDF page-count mismatch for {row['citation_key']}")
        if ocr_path.exists():
            check(sha256(ocr_path) == row["ocr_sha256"], f"OCR hash mismatch for {row['citation_key']}")
            check(len(ocr_path.read_text(encoding="utf-8", errors="replace").splitlines()) == int(row["ocr_lines"]),
                  f"OCR line-count mismatch for {row['citation_key']}")
        check(row["bibliographic_status"] == "complete_verified", f"Incomplete bibliography: {row['citation_key']}")
        check(row["verification_status"] == "final_verified", f"Unverified source: {row['citation_key']}")

    manifest_rows = read_csv(DATA_MANIFEST)
    counts["data_manifest_rows"] = len(manifest_rows)
    manifest_paths = [row["artifact_path"] for row in manifest_rows]
    duplicate_paths = [path for path, count in Counter(manifest_paths).items() if count > 1]
    check(not duplicate_paths, f"Duplicate data-manifest paths: {duplicate_paths}")
    check("data/data_manifest.csv" not in manifest_paths, "Data manifest must not hash itself")
    for row in manifest_rows:
        artifact = BASE / row["artifact_path"]
        check(artifact.exists(), f"Manifested artifact missing: {row['artifact_path']}")
        if artifact.exists():
            check(sha256(artifact) == row["sha256"], f"Artifact hash mismatch: {row['artifact_path']}")
    required_artifacts = {
        "data/final_references.bib", "data/final_references.bbl", "data/final_references.blg",
        "data/citation_key_number_crosswalk.csv", "data/supplementary_A_rows.tex",
        "data/frozen_assignment_v2_1_revised.csv", "data/coding_manual_revised.md",
        "data/chinese_evidence_map_25.csv", "data/chinese_selection_audit.csv",
        "data/source_manifest.csv", "data/citation_map_v2.json", "main_revised.pdf",
        "main_revised.tex", "body_revised_v2.tex", "README.md", "修改说明.md",
        "待核实事项.md", "build_report.md", "data/scripts/verify_final_submission.py",
        "data/scripts/write_build_report.py", "data/scripts/build_pdf.ps1",
        "data/scripts/generate_final_assets.py", "data/scripts/generate_citation_map_v2.py",
        "data/scripts/build_body.py", "实验扩展评估.md",
    }
    check(required_artifacts.issubset(set(manifest_paths)), "Data manifest omits a required artifact")
    generated_paths = {
        str(path.relative_to(BASE)).replace("\\", "/")
        for path in (DATA / "generated").glob("*") if path.is_file()
    }
    figure_paths = {
        str(path.relative_to(BASE)).replace("\\", "/")
        for path in (DATA / "figures").glob("*.pdf") if path.is_file()
    }
    check(generated_paths.issubset(set(manifest_paths)), "Data manifest omits a generated number or table")
    check(figure_paths.issubset(set(manifest_paths)), "Data manifest omits a figure")

    citation_records = json.loads(CITATION_MAP.read_text(encoding="utf-8"))
    counts["citation_map_records"] = len(citation_records)
    check(isinstance(citation_records, list) and bool(citation_records), "Citation map is empty")
    citation_keys = {row["citation_key"] for row in citation_records}
    check(citation_keys == cited_keys, "Citation map and body key sets differ")
    pdf_reader = PdfReader(str(PDF))
    pdf_pages = len(pdf_reader.pages)
    counts["pdf_pages"] = pdf_pages
    check(pdf_pages >= 40, f"Unexpectedly short PDF: {pdf_pages} pages")
    check(sha256(PDF) == sha256(TEMP_PDF), "Root PDF and compiled temp PDF differ")
    body_lines = body_text.splitlines()
    pdf_hash = sha256(PDF)
    for row in citation_records:
        for field in ("citation_key", "reference_number", "citation_command", "source_file",
                      "source_path", "source_line", "source_column", "location", "pdf_file",
                      "pdf_page", "context_sentence", "context_paragraph",
                      "supported_argument", "literature_source_locator", "verification_status"):
            check(bool(str(row.get(field, "")).strip()), f"Citation-map field {field} missing for {row.get('citation_key', '?')}")
        key = row["citation_key"]
        check(row["reference_number"] == int(crosswalk[key]["ref_number"]),
              f"Citation-map reference mismatch for {key}")
        check(row["context_sentence"].endswith("."), f"Citation context is not a complete sentence for {key}")
        check(row["citation_command"] in row["context_sentence"],
              f"Citation command absent from sentence context for {key}")
        check(1 <= int(row["pdf_page"]) <= pdf_pages, f"Invalid citation PDF page for {key}")
        check(Path(row["source_path"]).resolve() == BODY.resolve(), f"Citation source path mismatch for {key}")
        line = int(row["source_line"])
        check(1 <= line <= len(body_lines), f"Citation source line out of range for {key}")
        if 1 <= line <= len(body_lines):
            check(row["citation_command"] in body_lines[line - 1],
                  f"Citation command not found at recorded source line for {key}")
        check(row["pdf_sha256"] == pdf_hash, f"Citation-map PDF hash mismatch for {key}")
        check(row["pdf_page_total"] == pdf_pages, f"Citation-map PDF page total mismatch for {key}")
        check(row["verification_status"] == "final_pdf_anchored", f"Citation map not PDF anchored for {key}")

    abstract_lower = title_text.lower()
    body_lower = body_text.lower()
    check("matched transformations are not universally better than no processing" in abstract_lower,
          "Abstract lacks the required matched-transformation conclusion")
    check("conditional directional support for d1" in abstract_lower,
          "Abstract does not use the conditional D1 evidence wording")
    check("classical-transform" in abstract_lower,
          "Abstract does not identify the simulation as a classical-transform analogue")
    check("not a lineage-specific evaluation" in abstract_lower,
          "Abstract does not state the lineage-specific scope boundary")
    check("descriptive heterogeneity relevant to d2" in abstract_lower,
          "Abstract does not use the D2 evidence wording")
    check("descriptive model- and horizon-dependent evidence relevant to d3" in abstract_lower,
          "Abstract does not use the D3 evidence wording")
    check("d4 (future-component reconstruction) remains untested" in abstract_lower,
          "Abstract does not state the untested D4 status")
    check("matched transformations are not universally better than no processing" in body_lower,
          "Conclusion does not retain the matched-transformation conclusion")
    check("d4 remains untested" in body_lower, "Body does not state the untested D4 status")
    check("conditional directional support for d1" in body_lower,
          "Body does not use the conditional directional D1 wording")
    check("direct tests of revin" in body_lower and "emd/vmd" in body_lower,
          "Body does not identify direct lineage-specific tests as the next comparison")
    for phrase in ("the simulation supports d1", "limited support for d1",
                   "limited directional support for d1", "directional evidence for d1"):
        check(phrase not in combined_manuscript.lower(), f"Unconditional D1 claim remains: {phrase}")
    assessment = ASSESS.read_text(encoding="utf-8")
    check("工程估算" in assessment, "Experiment assessment does not label cost estimates as engineering estimates")
    check("4,686" in assessment or "4686" in assessment,
          "Experiment assessment omits the measured classical-track baseline")
    check("930.8" in assessment, "Experiment assessment omits the measured deep-track baseline")
    check("RTX 2070 Super" in assessment, "Experiment assessment omits the recorded hardware context")
    forbidden_strength = [
        "d1 is proven", "d1 has been proven", "d4 is supported",
        "d4 has been tested", "d4 comparison is complete",
    ]
    check(not any(phrase in combined_manuscript.lower() for phrase in forbidden_strength),
          "A D1-D4 claim exceeds the supported evidence")

    for heading in (
        "CRediT authorship contribution statement",
        "Declaration of competing interest",
        "Data and code availability",
        "Funding",
        "Declaration of generative AI and AI-assisted technologies",
    ):
        check(heading.lower() in declarations.lower(), f"Missing declaration: {heading}")
    required_boundary_facts = [
        "coded by a single author", "deterministic replay", "inter-coder reliability",
        "PRISMA-style", "does not claim that every component was designed from scratch",
    ]
    for phrase in required_boundary_facts:
        check(phrase.lower() in body_lower or phrase.lower() in declarations.lower(),
              f"Missing reproducibility boundary statement: {phrase}")
    check("domestic" not in combined_manuscript.lower(), "An isolated domestic-studies label remains")
    check("unfortunately" not in combined_manuscript.lower(), "Defensive wording remains")

    log_text = LOG.read_text(encoding="utf-8", errors="replace")
    console_text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in PASS_LOGS)
    for label, text in (("main log", log_text), ("XeLaTeX console", console_text)):
        for token in ("Overfull", "Underfull", "Missing character", "multiply defined"):
            check(token.lower() not in text.lower(), f"{label} contains {token}")
        check("CJKttdefault" not in text, f"{label} contains CJKttdefault")
        check("undefined citation" not in text.lower(), f"{label} contains an undefined citation")
        check("undefined reference" not in text.lower(), f"{label} contains an undefined reference")
        check("there were undefined references" not in text.lower(), f"{label} reports undefined references")
    check("Output written on temp/latex/main_revised.pdf" in log_text, "Final log lacks a successful PDF output line")

    blg_text = BLG.read_text(encoding="utf-8", errors="replace")
    check("warning$ -- 0" in blg_text, "BibTeX warning count is not zero")
    check("Warning--" not in blg_text, "BibTeX log contains a warning")

    if failures:
        print(json.dumps({
            "status": "FAILED",
            "failure_count": len(failures),
            "failures": failures,
            "counts": counts,
        }, ensure_ascii=False, indent=2))
        sys.exit(1)

    print(json.dumps({
        "status": "PASSED",
        "checks": {
            "body_bib_bbl_keys_equal": True,
            "chinese_final_25": len(FINAL_25),
            "removed_chinese_keys_absent": True,
            "appendix_reference_numbers_match_crosswalk": True,
            "selection_audit_50": True,
            "source_hashes_recomputed": True,
            "data_manifest_hashes_recomputed": True,
            "citation_map_complete_sentence_anchors": True,
            "regression_reference_numbers": True,
            "autoformer_canonical_url": True,
            "classical_transform_analogue_scope": True,
            "direct_lineage_experiment_assessed": True,
            "pdf_pages": pdf_pages,
            "bibtex_warnings": 0,
            "latex_overfull_underfull_undefined_missing": 0,
        },
        "counts": counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
