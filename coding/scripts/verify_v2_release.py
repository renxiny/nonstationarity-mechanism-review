#!/usr/bin/env python3
"""Mechanical release validator for the v2 coding record."""
from __future__ import annotations

import csv
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "corpus_audit"
FRAME = ROOT / "ASOC_reframe"
REPORT = AUDIT / "v2_release_verification.txt"

ERRORS: list[str] = []
CHECKS = 0

def check(condition: bool, message: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        ERRORS.append(message)

def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        return list(reader.fieldnames or []), rows

def tex_key(cell: str) -> str:
    value = cell.strip()
    if value.startswith(r"\texttt{"):
        value = value[len(r"\texttt{"):]
    if value.endswith("}"):
        value = value[:-1]
    return value.replace(r"\hspace{0pt}", "").replace(r"\_", "_")

def clean_cell(cell: str) -> str:
    return cell.replace(r"\\", "").strip()

def parse_table_a1(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if r"\texttt{" not in line or " & [" not in line:
            continue
        cells = line.split("&")
        if len(cells) != 8:
            continue
        key = tex_key(cells[0])
        ref = clean_cell(cells[1]).strip("[] ")
        values = [clean_cell(v) for v in cells[2:]]
        rows.append({
            "citation_key": key,
            "ref": ref,
            "family_v2": values[0],
            "axis1_v2": values[1],
            "axis2_v2": values[2],
            "axis3_v2": values[3],
            "grade_v2": values[4],
            "layer_v2": values[5],
        })
    return rows

family_vocab = {"F1", "F2", "F3", "F4", "F5 (out-of-family)", "F2+F4"}
axis1_vocab = {"component-level", "global-instance", "local-slice", "frequency-band", "none", "n/a (evidence)", "n/a (out-of-family)", "n/a"}
axis2_vocab = {"trend-seasonal", "position-scale", "spectral-phase", "none", "alignment (out-of-family)", "n/a (evidence)", "n/a"}
axis3_vocab = {"component-recombination", "affine", "state-recursion", "frequency-band-recomposition", "distribution-parameter", "identity", "n/a (evidence)", "n/a (out-of-family)", "n/a"}
grade_vocab = {"I", "II", "III", "-"}
layer_vocab = {"L1", "L2", "L3", "L4", "--"}

v2_header, v2 = read_csv(AUDIT / "frozen_assignment_v2.csv")
check(len(v2) == 98, f"v2 row count is {len(v2)}, expected 98")
check(len({r["ref"] for r in v2}) == 98, "v2 refs are not unique")
check(len({r["citation_key"] for r in v2}) == 98, "v2 citation keys are not unique")
check(len({r["row_index"] for r in v2}) == 98, "v2 row indices are not unique")
check(all(r["version"] == "2.0" for r in v2), "v2 version is not 2.0 on every row")
check(all(r["freeze_date"] == "2026-11-27" for r in v2), "v2 freeze date is not 2026-11-27 on every row")
for row in v2:
    check(row["family_v2"] in family_vocab, f"{row['ref']} invalid family {row['family_v2']}")
    check(row["axis1_v2"] in axis1_vocab, f"{row['ref']} invalid axis1 {row['axis1_v2']}")
    check(row["axis2_v2"] in axis2_vocab, f"{row['ref']} invalid axis2 {row['axis2_v2']}")
    check(row["axis3_v2"] in axis3_vocab, f"{row['ref']} invalid axis3 {row['axis3_v2']}")
    check(row["grade_v2"] in grade_vocab, f"{row['ref']} invalid grade {row['grade_v2']}")
    check(row["layer_v2"] in layer_vocab, f"{row['ref']} invalid layer {row['layer_v2']}")
    evidence_triple = (row["axis1_v2"], row["axis2_v2"], row["axis3_v2"]) == ("n/a (evidence)", "n/a (evidence)", "n/a (evidence)")
    f5_triple = (row["axis1_v2"], row["axis2_v2"], row["axis3_v2"]) == ("n/a (out-of-family)", "alignment (out-of-family)", "n/a (out-of-family)")
    dual_na = (row["axis1_v2"], row["axis2_v2"], row["axis3_v2"]) == ("n/a", "n/a", "n/a")
    if evidence_triple:
        check(row["family_v2"] == "F4" and row["grade_v2"] == "-", f"{row['ref']} invalid evidence-marker combination")
    elif f5_triple:
        check(row["family_v2"] == "F5 (out-of-family)" and row["grade_v2"] == "-", f"{row['ref']} invalid out-of-family marker combination")
    elif dual_na:
        check(row["family_v2"] == "F2+F4" and row["grade_v2"] == "-", f"{row['ref']} invalid dual-role n/a combination")
    else:
        check(not any(v in {"n/a (evidence)", "n/a (out-of-family)", "n/a"} for v in (row["axis1_v2"], row["axis2_v2"], row["axis3_v2"])), f"{row['ref']} mixes an n/a marker with a coordinate")

v2_by_ref = {r["ref"]: r for r in v2}
v2_by_key = {r["citation_key"]: r for r in v2}
family_counts = Counter(r["family_v2"] for r in v2)
axis1_counts = Counter(r["axis1_v2"] for r in v2)
axis2_counts = Counter(r["axis2_v2"] for r in v2)
axis3_counts = Counter(r["axis3_v2"] for r in v2)
grade_counts = Counter(r["grade_v2"] for r in v2)
layer_counts = Counter(r["layer_v2"] for r in v2)
check(family_counts == Counter({"F1": 24, "F2": 23, "F3": 23, "F4": 23, "F5 (out-of-family)": 3, "F2+F4": 2}), f"unexpected family census: {family_counts}")
check(axis1_counts == Counter({"component-level": 44, "global-instance": 15, "local-slice": 7, "frequency-band": 7, "none": 1, "n/a (evidence)": 20, "n/a (out-of-family)": 3, "n/a": 1}), f"unexpected Axis 1 census: {axis1_counts}")
check(axis2_counts == Counter({"trend-seasonal": 44, "position-scale": 22, "spectral-phase": 7, "none": 1, "alignment (out-of-family)": 3, "n/a (evidence)": 20, "n/a": 1}), f"unexpected Axis 2 census: {axis2_counts}")
check(axis3_counts == Counter({"component-recombination": 44, "affine": 13, "state-recursion": 7, "frequency-band-recomposition": 7, "distribution-parameter": 2, "identity": 1, "n/a (evidence)": 20, "n/a (out-of-family)": 3, "n/a": 1}), f"unexpected Axis 3 census: {axis3_counts}")
check(grade_counts == Counter({"I": 8, "II": 7, "III": 58, "-": 25}), f"unexpected Grade census: {grade_counts}")
check(layer_counts == Counter({"L1": 11, "L2": 4, "L3": 10, "L4": 7, "--": 66}), f"unexpected Layer census: {layer_counts}")

# Supplementary Table A1 must equal v2 row by row.
table_rows = parse_table_a1(FRAME / "supplementary_A.tex")
check(len(table_rows) == 98, f"Supplementary Table A1 parsed {len(table_rows)} rows, expected 98")
check(len({r["ref"] for r in table_rows}) == 98, "Supplementary Table A1 refs are not unique")
fields = ("family_v2", "axis1_v2", "axis2_v2", "axis3_v2", "grade_v2", "layer_v2")
for idx, table_row in enumerate(table_rows):
    if idx >= len(v2):
        break
    target = v2[idx]
    check(table_row["ref"] == target["ref"] and table_row["citation_key"] == target["citation_key"], f"Table A1 row {idx + 1} identity mismatch")
    check(all(table_row[f] == target[f] for f in fields), f"Table A1 row {idx + 1} field mismatch")

# Target inventory and closure accounting.
target_header, targets = read_csv(AUDIT / "coding_adjudication_targets.csv")
check(len(targets) == 37, f"target row count is {len(targets)}, expected 37")
check(len({r["ref"] for r in targets}) == 37, "target refs are not unique")
check(target_header.count("adjudication_status") == 1, "target CSV must have exactly one adjudication_status column")
check(len(target_header) == len(set(target_header)), "target CSV has duplicate column names")
check(all(r["adjudication_status"] == "closed" for r in targets), "not every target is closed")
check(all(r["adjudication_date"] == "2026-11-27" and r["version"] == "2.0" for r in targets), "target date/version mismatch")
check(sum(r["is_conflict"] == "true" for r in targets) == 32, "target conflict count is not 32")
check(sum(r["is_boundary"] == "true" for r in targets) == 6, "target boundary count is not 6")
check(sum(r["is_l1"] == "true" for r in targets) == 11, "target L1 count is not 11")
expected_boundary = {"34", "38", "40", "48", "50", "75"}
expected_l1 = {"82", "68", "69", "66", "103", "91", "83", "92", "75", "6", "67"}
check({r["ref"] for r in targets if r["is_boundary"] == "true"} == expected_boundary, "boundary target refs mismatch")
check({r["ref"] for r in targets if r["is_l1"] == "true"} == expected_l1, "L1 target refs mismatch")
target_fields = (("final_family", "family_v2"), ("final_axis1", "axis1_v2"), ("final_axis2", "axis2_v2"), ("final_axis3", "axis3_v2"), ("final_grade", "grade_v2"), ("final_layer", "layer_v2"))
for row in targets:
    source = v2_by_ref.get(row["ref"])
    check(source is not None and row["citation_key"] == source["citation_key"], f"target {row['ref']} does not resolve to v2")
    if source:
        check(all(row[t] == source[s] for t, s in target_fields), f"target {row['ref']} final fields differ from v2")

# Full field-level adjudication table.
adj_header, adjudication = read_csv(AUDIT / "adjudication_table.csv")
check(len(adjudication) == 222, f"adjudication row count is {len(adjudication)}, expected 222")
pairs = Counter((r["citation_key"], r["field"]) for r in adjudication)
check(len(pairs) == 222 and all(v == 1 for v in pairs.values()), "adjudication table has duplicate or missing field rows")
check(set(r["citation_key"] for r in adjudication) == set(r["citation_key"] for r in targets), "adjudication keys differ from target keys")
check(set(r["field"] for r in adjudication) == {"Family", "Axis1", "Axis2", "Axis3", "Grade", "Layer"}, "adjudication field vocabulary mismatch")
field_map = {"Family": "family_v2", "Axis1": "axis1_v2", "Axis2": "axis2_v2", "Axis3": "axis3_v2", "Grade": "grade_v2", "Layer": "layer_v2"}
for row in adjudication:
    source = v2_by_key.get(row["citation_key"])
    check(source is not None, f"adjudication key {row['citation_key']} missing from v2")
    if source:
        check(row["final_v2"] == source[field_map[row["field"]]], f"adjudication {row['citation_key']} / {row['field']} differs from v2")
    check(bool(row["rule_applied"].strip()) and bool(row["rationale"].strip()), f"adjudication {row['citation_key']} / {row['field']} lacks rule or rationale")
check(not any(r["final_v2"] in {"UNDECIDABLE", "pending_adjudication"} for r in adjudication), "adjudication table contains a forbidden final state")

# Kappa report: final field-level replay must clear the floor.
_, kappa = read_csv(AUDIT / "kappa_report.csv")
required = {"Family", "Axis1", "Axis2", "Axis3", "Grade", "Layer", "Overall (pooled)"}
round2 = {r["field"]: r for r in kappa if r["round"] == "Round 2"}
check(set(round2) == required, f"Round 2 kappa fields mismatch: {set(round2)}")
for field in required:
    check(field in round2 and float(round2[field]["cohen_kappa"]) >= 0.6, f"Round 2 kappa below 0.6 for {field}")
    check(field in round2 and round2[field]["passes_0_6"] == "true", f"Round 2 pass flag false for {field}")
check(all("not independent human" in r["comparison"] for r in kappa if r["round"] == "Round 2"), "Round 2 comparison overstates inter-human reliability")
kappa_md = (AUDIT / "kappa_report.md").read_text(encoding="utf-8")
check("Independent human coding remains a release limitation" in kappa_md, "kappa report omits independent-human limitation")

# Archive integrity and protected crosswalk hash.
archived_rows = parse_table_a1(AUDIT / "archive_v1_pre_v2" / "supplementary_A.tex")
v1_header, v1 = read_csv(AUDIT / "frozen_assignment_v1.csv")
check(len(archived_rows) == 98 and len(v1) == 98, "archived v1 Table A1 or v1 CSV row count is not 98")
v1_fields = (("family", "family_v2"), ("axis1", "axis1_v2"), ("axis2", "axis2_v2"), ("axis3", "axis3_v2"), ("grade", "grade_v2"), ("layer", "layer_v2"))
for idx, (archive_row, v1_row) in enumerate(zip(archived_rows, v1)):
    check(archive_row["ref"] == v1_row["ref"] and archive_row["citation_key"] == v1_row["citation_key"], f"v1 row {idx + 1} identity mismatch")
    check(all(v1_row[a] == archive_row[b] for a, b in v1_fields), f"v1 row {idx + 1} field mismatch against archived Table A1")
crosswalk_hash = hashlib.sha256((AUDIT / "corpus_crosswalk.csv").read_bytes()).hexdigest().upper()
check(crosswalk_hash == "7C4C6B087DD6198D3391AC4B9FCCDC53AEA7A751B4FE9E409F9C203C65BBF79B", f"crosswalk hash changed: {crosswalk_hash}")
_, crosswalk = read_csv(AUDIT / "corpus_crosswalk.csv")
check(Counter(r["conflict_status"] for r in crosswalk) == Counter({"aligned": 66, "family": 25, "layer": 7}), "crosswalk 66/32 composition changed")

# Three substantive v2 changes and held boundary values.
expected = {
    "38": ("F1", "component-level", "trend-seasonal", "component-recombination", "III", "--"),
    "50": ("F1", "component-level", "trend-seasonal", "component-recombination", "III", "--"),
    "40": ("F1", "component-level", "trend-seasonal", "component-recombination", "III", "--"),
    "48": ("F1", "component-level", "trend-seasonal", "component-recombination", "III", "--"),
    "75": ("F4", "n/a (evidence)", "n/a (evidence)", "n/a (evidence)", "-", "L1"),
    "81": ("F2", "none", "none", "identity", "-", "L3"),
    "66": ("F4", "n/a (evidence)", "n/a (evidence)", "n/a (evidence)", "-", "L1"),
    "91": ("F4", "n/a (evidence)", "n/a (evidence)", "n/a (evidence)", "-", "L1"),
    "34": ("F1", "component-level", "trend-seasonal", "component-recombination", "III", "--"),
}
for ref, values in expected.items():
    row = v2_by_ref[ref]
    check((row["family_v2"], row["axis1_v2"], row["axis2_v2"], row["axis3_v2"], row["grade_v2"], row["layer_v2"]) == values, f"final boundary value mismatch for [{ref}]")

# Narrative and count synchronization in the manuscript sources.
body = (FRAME / "body.tex").read_text(encoding="utf-8")
title = (FRAME / "titlepage.tex").read_text(encoding="utf-8")
manual = (FRAME / "coding_manual.md").read_text(encoding="utf-8")
supp = (FRAME / "supplementary_A.tex").read_text(encoding="utf-8")
required_body_fragments = [
    "98 retained sources: 72 mechanism or application entries, 23 evidence or auxiliary sources, and 3 alignment anchors",
    "F1, explicit decomposition (24 entries); F2, normalization (23); F3, learned and frequency-adaptive decomposition (23); F4, evidence and auxiliary sources (23); and F5, alignment anchors retained as an out-of-family comparison (3). Two entries are dual-tagged F2+F4.",
    "74 receive a position on the three mechanism axes",
    "The other 24 rows carry explicit non-applicability markers: 20 are evidence-only or auxiliary entries",
    "The local evidence is the 11 L1, 4 L2, 10 L3 and 7 L4 entries",
    "Family & F1 explicit decomposition & 24",
    "& F2 normalization & 23",
    "& F3 learned/frequency-adaptive decomposition & 23",
    "& F4 evidence and auxiliary & 23",
    "& F2+F4 dual role & 2",
    "& F5 alignment (out-of-family) & 3",
    "Axis 1 & Component-level & 44",
    "& Global-instance & 15",
    "& Local-slice & 7",
    "& Frequency-band & 7",
    "Axis 2 & Trend-seasonal & 44",
    "& Position-scale & 22",
    "& Spectral-phase & 7",
    "Axis 3 & Component recombination & 44",
    "& Affine restoration & 13",
    "& State recursion & 7",
    "& Frequency-band recomposition & 7",
    "& Distribution-parameter restoration & 2",
    "Grade & I / II / III & 8 / 7 / 58",
    "& Not graded & 25",
    "Evidence layer & L1 / L2 / L3 / L4 & 11 / 4 / 10 / 7",
    "& No layer assigned (``--'') & 66",
    "The evidence-layer marker ``--'' occurs 66 times.",
    "The preceding mechanism synthesis discussed ten of the 23 F3 rows; this subsection completes the family with the remaining thirteen. Twelve share the frozen coordinate component-level / trend-seasonal / component-recombination; TFDNet occupies frequency-band / spectral-phase / frequency-band-recomposition. All thirteen receive Grade~III and evidence layer ``--''.",
    "All 32 have been adjudicated: 25 are Family-alias normalisations and seven disputed Layer cells retain their v2 labels.",
    "Six boundary cases make the coding decision visible.",
    "L1 for \\cite{Li_2026_AffineMapping}, L2 for \\cite{Ryan_2025_StochDetTrend, Cabral_2026_FinNonStationarity, Wu_2026_OODSurvey}, L3 for \\cite{Zhou_2026_StationarityRAG, Gul_2026_DiffLSTM} and L4 for \\cite{SuarezCetrulo_2023_RecurringDriftSurvey, Bayram_2022_DriftToDegradation, Hinder_2024_ConceptDriftPartA, Yuan_2022_DriftAdaptDL, Mahdi_2024_DriftRoadmap, Liu_2021_RegionDriftEnsemble}.",
    "The frozen assignment contains 98 entries",
    "All 32 have been adjudicated",
]
for fragment in required_body_fragments:
    check(fragment in body, f"body.tex missing synchronized fragment: {fragment[:90]}")
check("The retained deep-learning-era corpus contains 98 sources: 72 mechanism or application entries, 23 evidence or auxiliary sources, and 3 alignment anchors." in title, "abstract 72 / 23 / 3 mismatch")
check("L1 has 11 entries, L2 has 4, L3 has 10 and L4 has 7, while 66 entries carry ``--''." in body, "layer distribution mismatch")
check("dual-tagged F2+F4" in body, "dual=2 statement missing")
check("ten of the 25 F3 rows" not in body and "remaining fourteen" not in body and "All fourteen" not in body, "stale §4.4 F3 split remains")
check("queued for row-level adjudication" not in body and "Four boundary cases" not in body, "stale row-level/boundary wording remains")
check("queued for row-level adjudication" not in supp and "Four boundary cases" not in supp, "stale supplementary wording remains")

# Executable and worked-example content in the manual.
manual_required = [
    "family in {F1, F2, F3, F4, F5 (out-of-family), F2+F4}",
    "axis1 in {component-level, global-instance, local-slice, frequency-band,",
    "axis2 in {trend-seasonal, position-scale, spectral-phase, none,",
    "axis3 in {component-recombination, affine, state-recursion,",
    "grade in {I, II, III, -}",
    "layer in {L1, L2, L3, L4, --}",
    "Family follows the implementation locus of the removal operator",
    "Layer follows the most direct controlled measurement",
    "evaluated task",
    "treatment condition",
    "comparator",
    "metric",
    "reported result",
    "source location",
    "L1 counterexamples",
    "n/a (evidence)",
    "n/a (out-of-family)",
    "Version 2.0",
    "2026-11-27",
]
for fragment in manual_required:
    check(fragment in manual, f"coding_manual.md missing fragment: {fragment}")
forbidden_current = ["queued for row-level adjudication", "Four boundary cases", "``frozen_assignment_v1.csv`"]
for fragment in forbidden_current:
    check(fragment not in manual, f"coding_manual.md retains stale fragment: {fragment}")
worked_headings = re.findall(r"^### 13\.\d+ Example \d+:", manual, flags=re.MULTILINE)
check(len(worked_headings) == 9, f"manual has {len(worked_headings)} worked examples, expected 9")
for ref in ("[40]", "[38]", "[48]", "[50]", "[75]", "[81]", "[66]", "[91]", "[34]"):
    check(ref in manual, f"manual does not include required worked-example ref {ref}")
l1_block = manual[manual.index("### 15.3 All 11 L1 rows"):manual.index("### 15.4 Closed-target accounting")]
order = [int(x) for x in re.findall(r"^\| \[(\d+)\] \|", l1_block, flags=re.MULTILINE)]
check(order == [82, 68, 69, 66, 103, 91, 83, 92, 75, 6, 67], f"manual L1 order is {order}")

# Diff ledger presence and critical changed rows.
_, recount = read_csv(AUDIT / "recount_diff.csv")
check(len(recount) > 0, "recount_diff.csv is empty")
recount_pairs = {(r["location"], r["old_value"], r["new_value"]) for r in recount}
for pair in [
    ("body.tex Table 2: F1", "22", "24"),
    ("body.tex Table 2: F3", "25", "23"),
    ("body.tex Table 2: Axis 2 trend-seasonal", "43", "44"),
    ("body.tex Table 2: Axis 2 spectral-phase", "8", "7"),
    ("body.tex §4.4: F3 row denominator", "25", "23"),
    ("body.tex §4.4: preceding-group count", "eleven", "ten"),
    ("body.tex §4.4: remaining-group count", "fourteen", "thirteen"),
    ("body.tex §4.4: shared-coordinate count", "Thirteen", "Twelve"),
    ("body.tex §4.4: total in remaining group", "All fourteen", "All thirteen"),
    ("Supplementary Table A1: [38] Sulaiman_2022_ResidentialEMD Family", "F3", "F1"),
    ("Supplementary Table A1: [50] Li_2023_HeatLoadMEMD Family", "F3", "F1"),
    ("Supplementary Table A1: [34] Ali_2019_ICEEMDANWave Axis 2", "spectral-phase", "trend-seasonal"),
]:
    check(pair in recount_pairs, f"recount_diff missing {pair}")

# Forbidden final states in release files only; historical blind labels may remain in the audit trail.
for path in [AUDIT / "frozen_assignment_v2.csv", AUDIT / "coding_adjudication_targets.csv"]:
    text = path.read_text(encoding="utf-8-sig")
    check("pending_adjudication" not in text and "UNDECIDABLE" not in text, f"forbidden final state in {path.name}")

def summary() -> str:
    lines = []
    lines.append("V2 RELEASE VERIFICATION")
    lines.append("=======================")
    lines.append(f"Checks executed: {CHECKS}")
    lines.append(f"Status: {'PASS' if not ERRORS else 'FAIL'}")
    lines.append("")
    if ERRORS:
        lines.append("Failures:")
        lines.extend(f"- {error}" for error in ERRORS)
    else:
        lines.append("All mechanical checks passed.")
    lines.append("")
    lines.append("V2 COUNTS")
    lines.append(f"Family: {dict(sorted(family_counts.items()))}")
    lines.append(f"Axis 1: {dict(sorted(axis1_counts.items()))}")
    lines.append(f"Axis 2: {dict(sorted(axis2_counts.items()))}")
    lines.append(f"Axis 3: {dict(sorted(axis3_counts.items()))}")
    lines.append(f"Grade: {dict(sorted(grade_counts.items()))}")
    lines.append(f"Layer: {dict(sorted(layer_counts.items()))}")
    lines.append("")
    lines.append("KAPPA ROUND 2")
    for field in ("Family", "Axis1", "Axis2", "Axis3", "Grade", "Layer", "Overall (pooled)"):
        if field in round2:
            lines.append(f"{field}: {round2[field]['cohen_kappa']}")
    lines.append("")
    lines.append(f"Crosswalk SHA-256: {crosswalk_hash}")
    lines.append("Independent human inter-coder reliability: NOT COMPLETED (release limitation).")
    return "\n".join(lines) + "\n"

result = summary()
REPORT.write_text(result, encoding="utf-8")
print(result, end="")
raise SystemExit(1 if ERRORS else 0)
