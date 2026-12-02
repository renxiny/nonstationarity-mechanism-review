# -*- coding: utf-8 -*-
"""Generate a sentence-level citation map with PDF page anchors.

The map is built from the final body source, the final BBL-derived crosswalk,
and the final SyncTeX record. Every record points to an exact source line and
the PDF page returned by SyncTeX for that line. Multi-key citation commands
produce one record per cited key so that the map can be joined directly to the
bibliography and mechanism assignment.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

from pypdf import PdfReader

BASE = Path(__file__).resolve().parents[2]
BODY = BASE / "body_revised_v2.tex"
CROSSWALK = BASE / "data" / "citation_key_number_crosswalk.csv"
EVIDENCE = BASE / "data" / "chinese_evidence_map_25.csv"
SOURCE = BASE / "data" / "source_manifest.csv"
ASSIGNMENT = BASE / "data" / "frozen_assignment_v2_1_revised.csv"
BIB = BASE / "data" / "final_references.bib"
PDF = BASE / "temp" / "latex" / "main_revised.pdf"
OUT = BASE / "data" / "citation_map_v2.json"
SYNCTEX = Path(r"D:\xuexi\texlive\2026\bin\windows\synctex.exe")

CITE_RE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\s*\{([^}]*)\}")
HEAD_RE = re.compile(r"\\(section|subsection|subsubsection)\*?\{([^{}]*)\}")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def mask_comments(text: str) -> str:
    """Replace LaTeX comments with spaces while preserving offsets and newlines."""
    out = list(text)
    for m in re.finditer(r"(?<!\\)%.*?(?=\n|$)", text):
        for i in range(m.start(), m.end()):
            if out[i] != "\n":
                out[i] = " "
    return "".join(out)


def enclosing_paragraph(text: str, pos: int) -> tuple[int, int]:
    starts = [0] + [m.end() for m in re.finditer(r"\n\s*\n", text)]
    ends = [m.start() for m in re.finditer(r"\n\s*\n", text)] + [len(text)]
    for start, end in zip(starts, ends):
        if start <= pos <= end:
            return start, end
    return 0, len(text)


def sentence_bounds(text: str, para_start: int, para_end: int, pos: int) -> tuple[int, int]:
    """Return the complete sentence containing pos.

    Sentence ends are recognised at terminal punctuation followed by a capital
    letter, a backslash command or a dollar sign. The paragraph boundary is the
    safe fallback, so no record can contain a half sentence or half citation.
    """
    para = text[para_start:para_end]
    cuts = []
    for m in re.finditer(r"[.!?](?=\s+(?=[A-Z\\$]))", para):
        cuts.append(para_start + m.end())
    start = para_start
    end = para_end
    for cut in cuts:
        if cut <= pos:
            start = cut
        elif cut > pos:
            end = cut
            break
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def heading_state(text: str, heads: list[re.Match], pos: int) -> tuple[str, str, str]:
    section = subsection = subsubsection = ""
    for m in heads:
        if m.start() > pos:
            break
        level, title = m.group(1), m.group(2).strip()
        if level == "section":
            section, subsection, subsubsection = title, "", ""
        elif level == "subsection":
            subsection, subsubsection = title, ""
        else:
            subsubsection = title
    return section, subsection, subsubsection


def synctex_page(line: int, page_cache: dict[int, int]) -> int:
    if line in page_cache:
        return page_cache[line]
    cmd = [
        str(SYNCTEX), "view", "-i", f"{line}:0:body_revised_v2.tex",
        "-o", "temp/latex/main_revised.pdf",
    ]
    proc = subprocess.run(cmd, cwd=BASE, text=True, capture_output=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"SyncTeX failed at {BODY}:{line}: {proc.stderr or proc.stdout}")
    pages = [int(x) for x in re.findall(r"^Page:(\d+)$", proc.stdout, flags=re.MULTILINE)]
    if not pages:
        raise RuntimeError(f"SyncTeX returned no PDF page for {BODY}:{line}")
    page_cache[line] = pages[0]
    return pages[0]


def main() -> None:
    raw = BODY.read_text(encoding="utf-8")
    text = mask_comments(raw)
    heads = list(HEAD_RE.finditer(text))
    crosswalk = {r["citation_key"]: r for r in read_csv(CROSSWALK)}
    evidence = {r["citation_key"]: r for r in read_csv(EVIDENCE)}
    sources = {r["citation_key"]: r for r in read_csv(SOURCE)}
    assignment = {r["citation_key"]: r for r in read_csv(ASSIGNMENT)}
    if len(crosswalk) != 126:
        raise ValueError(f"Expected 126 crosswalk keys, got {len(crosswalk)}")
    if not PDF.exists():
        raise FileNotFoundError(PDF)
    pdf_page_total = len(PdfReader(str(PDF)).pages)

    page_cache: dict[int, int] = {}
    records: list[dict] = []
    seen_commands = 0
    for cmd in CITE_RE.finditer(text):
        seen_commands += 1
        line = text.count("\n", 0, cmd.start()) + 1
        line_start = text.rfind("\n", 0, cmd.start()) + 1
        column = cmd.start() - line_start + 1
        para_start, para_end = enclosing_paragraph(text, cmd.start())
        sent_start, sent_end = sentence_bounds(text, para_start, para_end, cmd.start())
        sentence = " ".join(text[sent_start:sent_end].split())
        paragraph = " ".join(text[para_start:para_end].split())
        section, subsection, subsubsection = heading_state(text, heads, cmd.start())
        page = synctex_page(line, page_cache)
        keys = [x.strip() for x in cmd.group(1).split(",") if x.strip()]
        for key in keys:
            if key not in crosswalk:
                raise ValueError(f"Citation key missing from crosswalk: {key}")
            row = crosswalk[key]
            zh = evidence.get(key)
            src = sources.get(key)
            asn = assignment.get(key)
            record = {
                "record_id": f"CM{cmd.start():06d}-{key}",
                "citation_key": key,
                "reference_number": int(row["ref_number"]),
                "corpus_origin": row["corpus_origin"],
                "citation_command": " ".join(cmd.group(0).split()),
                "source_file": "body_revised_v2.tex",
                "source_path": str(BODY),
                "source_line": line,
                "source_column": column,
                "location": f"body_revised_v2.tex:{line}:{column}",
                "section": section,
                "subsection": subsection,
                "subsubsection": subsubsection,
                "pdf_file": "temp/latex/main_revised.pdf",
                "pdf_sha256": sha256(PDF),
                "pdf_page": page,
                "pdf_page_total": pdf_page_total,
                "context_sentence": sentence,
                "context_paragraph": paragraph,
                "supported_argument": zh["supported_argument"] if zh else sentence,
                "literature_source": (
                    src["pdf_path"] if src else "data/final_references.bib"
                ),
                "literature_source_locator": (
                    f"PDF pp. 1-{src['pdf_pages']}; OCR {Path(src['ocr_path']).name} lines 1-{src['ocr_lines']}"
                    if src else f"BibTeX entry: {key}"
                ),
                "evidence_layer": asn["layer_v2"] if asn else "",
                "mechanism_coordinate": (
                    f"{asn['axis1_v2']} / {asn['axis2_v2']} / {asn['axis3_v2']}"
                    if asn else ""
                ),
                "grade": asn["grade_v2"] if asn else "",
                "verification_status": "final_pdf_anchored",
            }
            records.append(record)

    keys = {r["citation_key"] for r in records}
    if len(keys) != 126:
        raise ValueError(f"Expected 126 unique cited keys, got {len(keys)}")
    missing_crosswalk = set(crosswalk) - keys
    extra_crosswalk = keys - set(crosswalk)
    if missing_crosswalk or extra_crosswalk:
        raise ValueError(
            f"Body/crosswalk key mismatch: missing={sorted(missing_crosswalk)}, extra={sorted(extra_crosswalk)}"
        )
    if any(not r["context_sentence"] for r in records):
        raise ValueError("A citation record has an empty sentence")
    if any(r["pdf_page"] < 1 or r["pdf_page"] > r["pdf_page_total"] for r in records):
        raise ValueError("A citation record has an invalid PDF page")
    if any(r["citation_key"] not in r["context_sentence"] for r in records):
        raise ValueError("A citation record does not contain its complete sentence-level citation context")

    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "records": len(records),
        "citation_commands": seen_commands,
        "unique_keys": len(keys),
        "pdf_pages": pdf_page_total,
        "pages_with_citations": len({r["pdf_page"] for r in records}),
        "output": str(OUT),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()