<<<<<<< HEAD
# -*- coding: utf-8 -*-
"""Read-only consistency checks for the reframed manuscript and corpus audit."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASOC = ROOT / "ASOC_reframe"
AUDIT = ROOT / "corpus_audit"
REPORT = AUDIT / "reports" / "corpus_verification.json"

FAILURES: list[str] = []
WARNINGS: list[str] = []
CHECKS: list[dict] = []


def check(
    name: str,
    condition: bool,
    detail: str = "",
    success_detail: str = "verified",
) -> None:
    recorded_detail = success_detail if condition else detail
    CHECKS.append({"check": name, "status": "pass" if condition else "fail", "detail": recorded_detail})
    if not condition:
        FAILURES.append(f"{name}: {detail}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def normalize_key(field: str) -> str:
    value = field.strip()
    if value.startswith(r"\texttt{") and value.endswith("}"):
        value = value[len(r"\texttt{"):-1]
    return value.replace(r"\hspace{0pt}", "").replace(r"\_", "_").strip()


def parse_supplement() -> list[dict]:
    rows = []
    for line_number, line in enumerate(read(ASOC / "supplementary_A.tex").splitlines(), 1):
        if not line.startswith(r"\texttt{") or "&" not in line:
            continue
        body = line.rstrip()
        if body.endswith(r"\\"):
            body = body[:-2].rstrip()
        parts = [part.strip() for part in body.split("&")]
        if len(parts) != 8:
            FAILURES.append(f"supplement row {line_number}: expected 8 columns, got {len(parts)}")
            continue
        ref_text = parts[1].strip()
        if not (ref_text.startswith("[") and ref_text.endswith("]")):
            FAILURES.append(f"supplement row {line_number}: invalid Ref # field {ref_text!r}")
            continue
        ref = int(ref_text[1:-1])
        rows.append({
            "line": line_number,
            "key": normalize_key(parts[0]),
            "ref": ref,
            "family": parts[2],
            "axis1": parts[3],
            "axis2": parts[4],
            "axis3": parts[5],
            "grade": parts[6],
            "layer": parts[7],
        })
    return rows


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    sup = parse_supplement()
    check("supplement row count", len(sup) == 98, f"found {len(sup)}")
    check("supplement Ref # unique", len({r['ref'] for r in sup}) == len(sup), "Ref # values are not unique")

    bbl_text = read(ASOC / "main.bbl")
    bbl_keys = re.findall(r"\\bibitem\{([^}]+)\}", bbl_text)
    check("bibliography item count", len(bbl_keys) == 103, f"found {len(bbl_keys)}")
    check("bibliography item keys unique", len(bbl_keys) == len(set(bbl_keys)), "duplicate bibitem keys")
    ref_errors = []
    for row in sup:
        ref = row["ref"]
        if ref < 1 or ref > len(bbl_keys):
            ref_errors.append(f"{row['key']} has out-of-range Ref #{ref}")
        elif bbl_keys[ref - 1] != row["key"]:
            ref_errors.append(f"{row['key']} Ref #{ref} resolves to {bbl_keys[ref - 1]}")
    check("supplement Ref # matches main.bbl", not ref_errors, "; ".join(ref_errors[:5]))

    families = Counter(row["family"] for row in sup)
    expected_families = {"F1": 22, "F2": 23, "F3": 25, "F4": 23, "F2+F4": 2, "F5 (out-of-family)": 3}
    check("family distribution", families == Counter(expected_families), f"found {dict(families)}")

    axis1 = Counter(row["axis1"] for row in sup)
    axis2 = Counter(row["axis2"] for row in sup)
    axis3 = Counter(row["axis3"] for row in sup)
    grade = Counter(row["grade"] for row in sup)
    layer = Counter(row["layer"] for row in sup)
    expected_axis1 = {
        "component-level": 44, "global-instance": 15, "local-slice": 7,
        "frequency-band": 7, "none": 1, "n/a (evidence)": 20,
        "n/a (out-of-family)": 3, "n/a": 1,
    }
    expected_axis2 = {
        "trend-seasonal": 43, "position-scale": 22, "spectral-phase": 8,
        "none": 1, "n/a (evidence)": 20, "alignment (out-of-family)": 3, "n/a": 1,
    }
    expected_axis3 = {
        "component-recombination": 44, "affine": 13, "state-recursion": 7,
        "frequency-band-recomposition": 7, "distribution-parameter": 2, "identity": 1,
        "n/a (evidence)": 20, "n/a (out-of-family)": 3, "n/a": 1,
    }
    check("Axis 1 distribution", axis1 == Counter(expected_axis1), f"found {dict(axis1)}")
    check("Axis 2 distribution", axis2 == Counter(expected_axis2), f"found {dict(axis2)}")
    check("Axis 3 distribution", axis3 == Counter(expected_axis3), f"found {dict(axis3)}")
    check("grade distribution", grade == Counter({"I": 8, "II": 7, "III": 58, "-": 25}), f"found {dict(grade)}")
    check("evidence-layer distribution", layer == Counter({"L1": 11, "L2": 4, "L3": 10, "L4": 7, "--": 66}), f"found {dict(layer)}")

    mechanism_rows = sum(1 for row in sup if not row["axis1"].startswith("n/a") and row["axis1"] != "none") + 1
    no_grade = grade["-"]
    no_layer = layer["--"]
    check("98/74/24/25/66 audit identities", mechanism_rows == 74 and no_grade == 25 and no_layer == 66,
          f"coords={mechanism_rows}, grade-dash={no_grade}, layer-dash={no_layer}")
    check("n/a (evidence) rows", sum(1 for row in sup if row["axis1"] == "n/a (evidence)") == 20,
          "evidence-only row count differs from 20")
    check("out-of-family rows", sum(1 for row in sup if row["axis1"] == "n/a (out-of-family)") == 3,
          "out-of-family row count differs from 3")
    check("dual-role row", sum(1 for row in sup if row["axis1"] == "n/a") == 1,
          "dual-role n/a row count differs from 1")

    crosswalk_path = AUDIT / "corpus_crosswalk.csv"
    with crosswalk_path.open(encoding="utf-8-sig", newline="") as handle:
        crosswalk = list(csv.DictReader(handle))
    check("crosswalk row count", len(crosswalk) == 98, f"found {len(crosswalk)}")
    status_counts = Counter(row["conflict_status"] for row in crosswalk)
    check("crosswalk aligned/conflict split", status_counts["aligned"] == 66 and sum(v for k, v in status_counts.items() if k != "aligned") == 32,
          f"found {dict(status_counts)}")
    key_status = Counter(row["key_status"] for row in crosswalk)
    check("crosswalk alias count", key_status["alias"] == 13, f"found {dict(key_status)}")
    mismatches = []
    for frozen, legacy in zip(sup, crosswalk):
        fields = [
            ("key", "supplement_key"), ("ref", "supplement_ref"), ("family", "supplement_family"),
            ("axis1", "supplement_axis1"), ("axis2", "supplement_axis2"),
            ("axis3", "supplement_axis3"), ("grade", "supplement_grade"), ("layer", "supplement_layer"),
        ]
        for left, right in fields:
            if str(frozen[left]) != legacy[right]:
                mismatches.append(f"row {legacy['row_index']} {left}: {frozen[left]!r} != {legacy[right]!r}")
    check("supplement and crosswalk agreement", not mismatches, "; ".join(mismatches[:5]))

    supp_a = read(ASOC / "supplementary_A.tex")
    header = next((line for line in supp_a.splitlines() if "Citation key & Ref" in line), "")
    check("Supplementary A has eight columns", header.count("&") == 7, f"header ampersands={header.count('&')}")
    check("Supplementary A Table A1 title", r"\renewcommand{\thetable}{A1}" in supp_a and r"\caption{Per-entry assignment of the survey corpus}" in supp_a,
          "Table A1 title/numbering not found")
    check("Supplementary A has no application-pattern column", "application-pattern" not in header.lower(), header)

    active_files = [ASOC / name for name in ("main.tex", "titlepage.tex", "body.tex", "supplementary_A.tex", "supplementary_B.tex", "supplementary_C_preprint_quantities.tex")]
    active_text = "\n".join(read(path) for path in active_files)
    check("TODO-AUTHOR count", active_text.count("TODO-AUTHOR") == 0, f"found {active_text.count('TODO-AUTHOR')}")
    check("released with the bibliography count", active_text.count("released with the bibliography") == 0,
          f"found {active_text.count('released with the bibliography')}")
    check("undated is-deposited claim count", len(re.findall(r"\bis deposited\b", active_text)) == 0,
          "active manuscript contains 'is deposited' without a DOI")
    body_text = read(ASOC / "body.tex")
    check("Figure 2 removed from main body", "figure2_en" not in body_text and r"Figure~\ref{fig:narrative-timeline}" not in body_text,
          "Figure 2 reference remains in body.tex")
    check("Malla status is unreviewed and not replicated", "replication\\_status = planned, not completed" in active_text or "replication_status = planned, not completed" in active_text,
          "planned, not completed status not found")
    check("Malla replication not overclaimed", "has not yet been independently replicated" in active_text,
          "explicit not-replicated statement not found")
    check("43/20 relationship stated", "cross-lineage set contains 43 papers, of which 20 belong to the Computer Science stratum" in body_text and "same 20-paper subset supplies both numerators" in body_text,
          "43/20 numerator relation not stated", "43/20 relationship and shared numerator are stated")
    check("Computer Science conditional-rate scope", "Conditional rates are reported for the Computer Science stratum" in body_text and "These rates do not use the full 43-paper cross-lineage count as a numerator" in body_text,
          "Computer Science stratum or 43/20 exclusion from the numerator is not explicit", "Computer Science stratum and 43/20 numerator relation are explicit")

    crossvalidation = json.loads(read(ROOT / "data" / "r21" / "crossvalidation.json"))
    rows = crossvalidation["rows"]
    adjudicable = [row for row in rows if row.get("adjudicable")]
    tp = sum(row["label"] == "POS" and row.get("verdict") == "both" for row in adjudicable)
    fn = sum(row["label"] == "POS" and row.get("verdict") != "both" for row in adjudicable)
    fp = sum(row["label"] == "NEG" and row.get("verdict") == "both" for row in adjudicable)
    tn = sum(row["label"] == "NEG" and row.get("verdict") != "both" for row in adjudicable)
    check("Crossref row count", len(rows) == 86 and len(adjudicable) == 71, f"rows={len(rows)}, adjudicable={len(adjudicable)}")
    check("Crossref matrix recomputation", (tp, fn, fp, tn) == (33, 2, 1, 35), f"recomputed {(tp, fn, fp, tn)}")
    check("Crossref agreement recomputation", round((tp + tn) / len(adjudicable), 4) == 0.9577,
          f"agreement={(tp + tn) / len(adjudicable):.4f}")
    check("Crossref aggregate FN is not reused", crossvalidation.get("FN") == 10 and "FN=10" in body_text,
          "historical JSON FN field is absent or the manuscript does not flag its misuse")

    protocol_path = AUDIT / "search" / "search_protocol.csv"
    runs_path = AUDIT / "search" / "search_runs.csv"
    with protocol_path.open(encoding="utf-8-sig", newline="") as handle:
        protocol = list(csv.DictReader(handle))
    with runs_path.open(encoding="utf-8-sig", newline="") as handle:
        runs = list(csv.DictReader(handle))
    check("search protocol entries", len(protocol) == 13, f"found {len(protocol)}")
    check("search runs entries", len(runs) == 13, f"found {len(runs)}")
    check("search dates are explicit or not recorded", all(row["date_from"] in {"not recorded", "2020-01-01", "2021-01-01"} for row in protocol),
          "unexpected date_from value")
    check("missing W1--W10 results are recorded", all(any(run["search_id"] == f"W{i}" and run["status"] == "raw_result_missing" for run in runs) for i in range(1, 11)),
          "one or more missing W runs are not recorded")
    screening_path = AUDIT / "search" / "screening_records.csv"
    with screening_path.open(encoding="utf-8-sig", newline="") as handle:
        screening = list(csv.DictReader(handle))
    check("screening log is explicitly empty", screening == [], f"found {len(screening)} records; README must explain absence")

    manifest_path = AUDIT / "manifest.csv"
    manifest_failures = []
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8-sig", newline="") as handle:
            manifest = list(csv.DictReader(handle))
        for row in manifest:
            path = ROOT / row["path"]
            if not path.exists():
                manifest_failures.append(f"missing {row['path']}")
                continue
            if str(path.stat().st_size) != row["size"]:
                manifest_failures.append(f"size changed {row['path']}")
            if sha256(path) != row["sha256"]:
                manifest_failures.append(f"hash changed {row['path']}")
        check("manifest hashes and sizes", not manifest_failures, "; ".join(manifest_failures[:5]))
        check("manifest does not move raw data", all(not row["path"].startswith("corpus_audit/") or row["role"] in {"audit record", "audit report", "audit script"} for row in manifest),
              "manifest points to unexpected copied raw data")
    else:
        check("manifest exists", False, str(manifest_path))

    ledger_path = AUDIT / "number_ledger.csv"
    claim_path = AUDIT / "claim_evidence_map.csv"
    check("number ledger exists", ledger_path.exists(), str(ledger_path))
    check("claim-evidence map exists", claim_path.exists(), str(claim_path))
    if ledger_path.exists():
        with ledger_path.open(encoding="utf-8-sig", newline="") as handle:
            ledger = list(csv.DictReader(handle))
        ledger_values = {row["number_id"]: row["value"] for row in ledger}
        check("number ledger core values", ledger_values.get("N001") == "98" and ledger_values.get("N002") == "74" and ledger_values.get("N008") == "25" and ledger_values.get("N009") == "66",
              "core ledger values missing or changed")
    if claim_path.exists():
        with claim_path.open(encoding="utf-8-sig", newline="") as handle:
            claims = list(csv.DictReader(handle))
        allowed = {"fact", "author claim", "inference"}
        check("claim types are controlled", claims and all(row["claim_type"] in allowed for row in claims),
              "claim_type must be fact, author claim, or inference")
        check("claims carry evidence and limitations", all(row["evidence_ids"] and row["limitation"] for row in claims),
              "a claim is missing evidence_ids or limitation")

    report = {
        "status": "pass" if not FAILURES else "fail",
        "generated_by": "corpus_audit/scripts/verify_corpus.py",
        "checks": CHECKS,
        "failures": FAILURES,
        "warnings": WARNINGS,
        "metrics": {
            "supplement_rows": len(sup),
            "supplement_refs": len({row["ref"] for row in sup}),
            "bbl_items": len(bbl_keys),
            "families": dict(families),
            "axis1": dict(axis1),
            "axis2": dict(axis2),
            "axis3": dict(axis3),
            "grade": dict(grade),
            "layer": dict(layer),
            "crosswalk_conflicts": dict(status_counts),
            "crossvalidation": {"rows": len(rows), "adjudicable": len(adjudicable), "TP": tp, "FN": fn, "FP": fp, "TN": tn},
            "search_protocol_rows": len(protocol),
            "search_run_rows": len(runs),
            "screening_rows": len(screening),
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "failures": FAILURES, "report": str(REPORT)}, ensure_ascii=False, indent=2))
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    raise SystemExit(main())
=======
# -*- coding: utf-8 -*-
"""Read-only consistency checks for the reframed manuscript and corpus audit."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASOC = ROOT / "ASOC_reframe"
AUDIT = ROOT / "corpus_audit"
REPORT = AUDIT / "reports" / "corpus_verification.json"

FAILURES: list[str] = []
WARNINGS: list[str] = []
CHECKS: list[dict] = []


def check(
    name: str,
    condition: bool,
    detail: str = "",
    success_detail: str = "verified",
) -> None:
    recorded_detail = success_detail if condition else detail
    CHECKS.append({"check": name, "status": "pass" if condition else "fail", "detail": recorded_detail})
    if not condition:
        FAILURES.append(f"{name}: {detail}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def normalize_key(field: str) -> str:
    value = field.strip()
    if value.startswith(r"\texttt{") and value.endswith("}"):
        value = value[len(r"\texttt{"):-1]
    return value.replace(r"\hspace{0pt}", "").replace(r"\_", "_").strip()


def parse_supplement() -> list[dict]:
    rows = []
    for line_number, line in enumerate(read(ASOC / "supplementary_A.tex").splitlines(), 1):
        if not line.startswith(r"\texttt{") or "&" not in line:
            continue
        body = line.rstrip()
        if body.endswith(r"\\"):
            body = body[:-2].rstrip()
        parts = [part.strip() for part in body.split("&")]
        if len(parts) != 8:
            FAILURES.append(f"supplement row {line_number}: expected 8 columns, got {len(parts)}")
            continue
        ref_text = parts[1].strip()
        if not (ref_text.startswith("[") and ref_text.endswith("]")):
            FAILURES.append(f"supplement row {line_number}: invalid Ref # field {ref_text!r}")
            continue
        ref = int(ref_text[1:-1])
        rows.append({
            "line": line_number,
            "key": normalize_key(parts[0]),
            "ref": ref,
            "family": parts[2],
            "axis1": parts[3],
            "axis2": parts[4],
            "axis3": parts[5],
            "grade": parts[6],
            "layer": parts[7],
        })
    return rows


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    sup = parse_supplement()
    check("supplement row count", len(sup) == 98, f"found {len(sup)}")
    check("supplement Ref # unique", len({r['ref'] for r in sup}) == len(sup), "Ref # values are not unique")

    bbl_text = read(ASOC / "main.bbl")
    bbl_keys = re.findall(r"\\bibitem\{([^}]+)\}", bbl_text)
    check("bibliography item count", len(bbl_keys) == 103, f"found {len(bbl_keys)}")
    check("bibliography item keys unique", len(bbl_keys) == len(set(bbl_keys)), "duplicate bibitem keys")
    ref_errors = []
    for row in sup:
        ref = row["ref"]
        if ref < 1 or ref > len(bbl_keys):
            ref_errors.append(f"{row['key']} has out-of-range Ref #{ref}")
        elif bbl_keys[ref - 1] != row["key"]:
            ref_errors.append(f"{row['key']} Ref #{ref} resolves to {bbl_keys[ref - 1]}")
    check("supplement Ref # matches main.bbl", not ref_errors, "; ".join(ref_errors[:5]))

    families = Counter(row["family"] for row in sup)
    expected_families = {"F1": 22, "F2": 23, "F3": 25, "F4": 23, "F2+F4": 2, "F5 (out-of-family)": 3}
    check("family distribution", families == Counter(expected_families), f"found {dict(families)}")

    axis1 = Counter(row["axis1"] for row in sup)
    axis2 = Counter(row["axis2"] for row in sup)
    axis3 = Counter(row["axis3"] for row in sup)
    grade = Counter(row["grade"] for row in sup)
    layer = Counter(row["layer"] for row in sup)
    expected_axis1 = {
        "component-level": 44, "global-instance": 15, "local-slice": 7,
        "frequency-band": 7, "none": 1, "n/a (evidence)": 20,
        "n/a (out-of-family)": 3, "n/a": 1,
    }
    expected_axis2 = {
        "trend-seasonal": 43, "position-scale": 22, "spectral-phase": 8,
        "none": 1, "n/a (evidence)": 20, "alignment (out-of-family)": 3, "n/a": 1,
    }
    expected_axis3 = {
        "component-recombination": 44, "affine": 13, "state-recursion": 7,
        "frequency-band-recomposition": 7, "distribution-parameter": 2, "identity": 1,
        "n/a (evidence)": 20, "n/a (out-of-family)": 3, "n/a": 1,
    }
    check("Axis 1 distribution", axis1 == Counter(expected_axis1), f"found {dict(axis1)}")
    check("Axis 2 distribution", axis2 == Counter(expected_axis2), f"found {dict(axis2)}")
    check("Axis 3 distribution", axis3 == Counter(expected_axis3), f"found {dict(axis3)}")
    check("grade distribution", grade == Counter({"I": 8, "II": 7, "III": 58, "-": 25}), f"found {dict(grade)}")
    check("evidence-layer distribution", layer == Counter({"L1": 11, "L2": 4, "L3": 10, "L4": 7, "--": 66}), f"found {dict(layer)}")

    mechanism_rows = sum(1 for row in sup if not row["axis1"].startswith("n/a") and row["axis1"] != "none") + 1
    no_grade = grade["-"]
    no_layer = layer["--"]
    check("98/74/24/25/66 audit identities", mechanism_rows == 74 and no_grade == 25 and no_layer == 66,
          f"coords={mechanism_rows}, grade-dash={no_grade}, layer-dash={no_layer}")
    check("n/a (evidence) rows", sum(1 for row in sup if row["axis1"] == "n/a (evidence)") == 20,
          "evidence-only row count differs from 20")
    check("out-of-family rows", sum(1 for row in sup if row["axis1"] == "n/a (out-of-family)") == 3,
          "out-of-family row count differs from 3")
    check("dual-role row", sum(1 for row in sup if row["axis1"] == "n/a") == 1,
          "dual-role n/a row count differs from 1")

    crosswalk_path = AUDIT / "corpus_crosswalk.csv"
    with crosswalk_path.open(encoding="utf-8-sig", newline="") as handle:
        crosswalk = list(csv.DictReader(handle))
    check("crosswalk row count", len(crosswalk) == 98, f"found {len(crosswalk)}")
    status_counts = Counter(row["conflict_status"] for row in crosswalk)
    check("crosswalk aligned/conflict split", status_counts["aligned"] == 66 and sum(v for k, v in status_counts.items() if k != "aligned") == 32,
          f"found {dict(status_counts)}")
    key_status = Counter(row["key_status"] for row in crosswalk)
    check("crosswalk alias count", key_status["alias"] == 13, f"found {dict(key_status)}")
    mismatches = []
    for frozen, legacy in zip(sup, crosswalk):
        fields = [
            ("key", "supplement_key"), ("ref", "supplement_ref"), ("family", "supplement_family"),
            ("axis1", "supplement_axis1"), ("axis2", "supplement_axis2"),
            ("axis3", "supplement_axis3"), ("grade", "supplement_grade"), ("layer", "supplement_layer"),
        ]
        for left, right in fields:
            if str(frozen[left]) != legacy[right]:
                mismatches.append(f"row {legacy['row_index']} {left}: {frozen[left]!r} != {legacy[right]!r}")
    check("supplement and crosswalk agreement", not mismatches, "; ".join(mismatches[:5]))

    supp_a = read(ASOC / "supplementary_A.tex")
    header = next((line for line in supp_a.splitlines() if "Citation key & Ref" in line), "")
    check("Supplementary A has eight columns", header.count("&") == 7, f"header ampersands={header.count('&')}")
    check("Supplementary A Table A1 title", r"\renewcommand{\thetable}{A1}" in supp_a and r"\caption{Per-entry assignment of the survey corpus}" in supp_a,
          "Table A1 title/numbering not found")
    check("Supplementary A has no application-pattern column", "application-pattern" not in header.lower(), header)

    active_files = [ASOC / name for name in ("main.tex", "titlepage.tex", "body.tex", "supplementary_A.tex", "supplementary_B.tex", "supplementary_C_preprint_quantities.tex")]
    active_text = "\n".join(read(path) for path in active_files)
    check("TODO-AUTHOR count", active_text.count("TODO-AUTHOR") == 0, f"found {active_text.count('TODO-AUTHOR')}")
    check("released with the bibliography count", active_text.count("released with the bibliography") == 0,
          f"found {active_text.count('released with the bibliography')}")
    check("undated is-deposited claim count", len(re.findall(r"\bis deposited\b", active_text)) == 0,
          "active manuscript contains 'is deposited' without a DOI")
    body_text = read(ASOC / "body.tex")
    check("Figure 2 removed from main body", "figure2_en" not in body_text and r"Figure~\ref{fig:narrative-timeline}" not in body_text,
          "Figure 2 reference remains in body.tex")
    check("Malla status is unreviewed and not replicated", "replication\\_status = planned, not completed" in active_text or "replication_status = planned, not completed" in active_text,
          "planned, not completed status not found")
    check("Malla replication not overclaimed", "has not yet been independently replicated" in active_text,
          "explicit not-replicated statement not found")
    check("43/20 relationship stated", "cross-lineage set contains 43 papers, of which 20 belong to the Computer Science stratum" in body_text and "same 20-paper subset supplies both numerators" in body_text,
          "43/20 numerator relation not stated", "43/20 relationship and shared numerator are stated")
    check("Computer Science conditional-rate scope", "Conditional rates are reported for the Computer Science stratum" in body_text and "These rates do not use the full 43-paper cross-lineage count as a numerator" in body_text,
          "Computer Science stratum or 43/20 exclusion from the numerator is not explicit", "Computer Science stratum and 43/20 numerator relation are explicit")

    crossvalidation = json.loads(read(ROOT / "data" / "r21" / "crossvalidation.json"))
    rows = crossvalidation["rows"]
    adjudicable = [row for row in rows if row.get("adjudicable")]
    tp = sum(row["label"] == "POS" and row.get("verdict") == "both" for row in adjudicable)
    fn = sum(row["label"] == "POS" and row.get("verdict") != "both" for row in adjudicable)
    fp = sum(row["label"] == "NEG" and row.get("verdict") == "both" for row in adjudicable)
    tn = sum(row["label"] == "NEG" and row.get("verdict") != "both" for row in adjudicable)
    check("Crossref row count", len(rows) == 86 and len(adjudicable) == 71, f"rows={len(rows)}, adjudicable={len(adjudicable)}")
    check("Crossref matrix recomputation", (tp, fn, fp, tn) == (33, 2, 1, 35), f"recomputed {(tp, fn, fp, tn)}")
    check("Crossref agreement recomputation", round((tp + tn) / len(adjudicable), 4) == 0.9577,
          f"agreement={(tp + tn) / len(adjudicable):.4f}")
    check("Crossref aggregate FN is not reused", crossvalidation.get("FN") == 10 and "FN=10" in body_text,
          "historical JSON FN field is absent or the manuscript does not flag its misuse")

    protocol_path = AUDIT / "search" / "search_protocol.csv"
    runs_path = AUDIT / "search" / "search_runs.csv"
    with protocol_path.open(encoding="utf-8-sig", newline="") as handle:
        protocol = list(csv.DictReader(handle))
    with runs_path.open(encoding="utf-8-sig", newline="") as handle:
        runs = list(csv.DictReader(handle))
    check("search protocol entries", len(protocol) == 13, f"found {len(protocol)}")
    check("search runs entries", len(runs) == 13, f"found {len(runs)}")
    check("search dates are explicit or not recorded", all(row["date_from"] in {"not recorded", "2020-01-01", "2021-01-01"} for row in protocol),
          "unexpected date_from value")
    check("missing W1--W10 results are recorded", all(any(run["search_id"] == f"W{i}" and run["status"] == "raw_result_missing" for run in runs) for i in range(1, 11)),
          "one or more missing W runs are not recorded")
    screening_path = AUDIT / "search" / "screening_records.csv"
    with screening_path.open(encoding="utf-8-sig", newline="") as handle:
        screening = list(csv.DictReader(handle))
    check("screening log is explicitly empty", screening == [], f"found {len(screening)} records; README must explain absence")

    manifest_path = AUDIT / "manifest.csv"
    manifest_failures = []
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8-sig", newline="") as handle:
            manifest = list(csv.DictReader(handle))
        for row in manifest:
            path = ROOT / row["path"]
            if not path.exists():
                manifest_failures.append(f"missing {row['path']}")
                continue
            if str(path.stat().st_size) != row["size"]:
                manifest_failures.append(f"size changed {row['path']}")
            if sha256(path) != row["sha256"]:
                manifest_failures.append(f"hash changed {row['path']}")
        check("manifest hashes and sizes", not manifest_failures, "; ".join(manifest_failures[:5]))
        check("manifest does not move raw data", all(not row["path"].startswith("corpus_audit/") or row["role"] in {"audit record", "audit report", "audit script"} for row in manifest),
              "manifest points to unexpected copied raw data")
    else:
        check("manifest exists", False, str(manifest_path))

    ledger_path = AUDIT / "number_ledger.csv"
    claim_path = AUDIT / "claim_evidence_map.csv"
    check("number ledger exists", ledger_path.exists(), str(ledger_path))
    check("claim-evidence map exists", claim_path.exists(), str(claim_path))
    if ledger_path.exists():
        with ledger_path.open(encoding="utf-8-sig", newline="") as handle:
            ledger = list(csv.DictReader(handle))
        ledger_values = {row["number_id"]: row["value"] for row in ledger}
        check("number ledger core values", ledger_values.get("N001") == "98" and ledger_values.get("N002") == "74" and ledger_values.get("N008") == "25" and ledger_values.get("N009") == "66",
              "core ledger values missing or changed")
    if claim_path.exists():
        with claim_path.open(encoding="utf-8-sig", newline="") as handle:
            claims = list(csv.DictReader(handle))
        allowed = {"fact", "author claim", "inference"}
        check("claim types are controlled", claims and all(row["claim_type"] in allowed for row in claims),
              "claim_type must be fact, author claim, or inference")
        check("claims carry evidence and limitations", all(row["evidence_ids"] and row["limitation"] for row in claims),
              "a claim is missing evidence_ids or limitation")

    report = {
        "status": "pass" if not FAILURES else "fail",
        "generated_by": "corpus_audit/scripts/verify_corpus.py",
        "checks": CHECKS,
        "failures": FAILURES,
        "warnings": WARNINGS,
        "metrics": {
            "supplement_rows": len(sup),
            "supplement_refs": len({row["ref"] for row in sup}),
            "bbl_items": len(bbl_keys),
            "families": dict(families),
            "axis1": dict(axis1),
            "axis2": dict(axis2),
            "axis3": dict(axis3),
            "grade": dict(grade),
            "layer": dict(layer),
            "crosswalk_conflicts": dict(status_counts),
            "crossvalidation": {"rows": len(rows), "adjudicable": len(adjudicable), "TP": tp, "FN": fn, "FP": fp, "TN": tn},
            "search_protocol_rows": len(protocol),
            "search_run_rows": len(runs),
            "screening_rows": len(screening),
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "failures": FAILURES, "report": str(REPORT)}, ensure_ascii=False, indent=2))
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    raise SystemExit(main())
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
