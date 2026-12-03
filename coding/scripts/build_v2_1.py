from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\xuexi\yanjiusheng\非平稳\corpus_audit")
SRC = ROOT / "frozen_assignment_v2.csv"
OUT = ROOT / "frozen_assignment_v2_1.csv"
COUNTS = ROOT / "v2_1_counts.json"
README = ROOT / "README_v2_1.md"
REMOVE = "Malla_2026_StationarityTransformEval"
CHEN = "Chen_2024_SSMDetrend"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


with SRC.open("r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames[:]
    rows = [r for r in reader if r["citation_key"] != REMOVE]

assert len(rows) == 97, len(rows)
seen = False
for i, row in enumerate(rows, start=1):
    row["row_index"] = str(i)
    row["version"] = "2.1"
    row["freeze_date"] = "2026-11-30"
    if row["citation_key"] == CHEN:
        assert row["layer_v2"] == "L1"
        row["layer_v2"] = "L2"
        seen = True
assert seen and sum(r["citation_key"] == REMOVE for r in rows) == 0

out_fields = fields
with OUT.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=out_fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

family = Counter(r["family_v2"] for r in rows)
axis1 = Counter(r["axis1_v2"] for r in rows)
axis2 = Counter(r["axis2_v2"] for r in rows)
axis3 = Counter(r["axis3_v2"] for r in rows)
grade = Counter(r["grade_v2"] for r in rows)
layer = Counter(r["layer_v2"] for r in rows)

counts = {
    "version": "2.1",
    "freeze_date": "2026-11-30",
    "rows": len(rows),
    "source_version": "2.0",
    "source_file": "frozen_assignment_v2.csv",
    "source_sha256": sha256(SRC),
    "output_file": "frozen_assignment_v2_1.csv",
    "output_sha256": sha256(OUT),
    "changes": [
        f"Removed {REMOVE}",
        f"Changed {CHEN}.layer_v2 from L1 to L2",
        "Renumbered row_index from 1 to 97",
        "Set version to 2.1 and freeze_date to 2026-11-30",
    ],
    "family": {
        "F1": family["F1"],
        "F2": family["F2"],
        "F3": family["F3"],
        "F4": family["F4"],
        "F2+F4": family["F2+F4"],
        "F5 (out-of-family)": family["F5 (out-of-family)"],
    },
    "mechanism_composition": {
        "mechanism_application": family["F1"] + family["F2"] + family["F3"] + family["F2+F4"],
        "evidence_auxiliary": family["F4"],
        "alignment": family["F5 (out-of-family)"],
    },
    "axis1": dict(sorted(axis1.items())),
    "axis2": dict(sorted(axis2.items())),
    "axis3": dict(sorted(axis3.items())),
    "grade": dict(sorted(grade.items())),
    "layer": dict(sorted(layer.items())),
    "mechanism_coordinates": sum(v for k, v in axis1.items() if not k.startswith("n/a")),
}

expected = {
    "rows": 97,
    "family": {"F1": 24, "F2": 23, "F3": 23, "F4": 22, "F2+F4": 2, "F5 (out-of-family)": 3},
    "mechanism_composition": {"mechanism_application": 72, "evidence_auxiliary": 22, "alignment": 3},
    "axis1": {"component-level": 44, "frequency-band": 7, "global-instance": 15, "local-slice": 7, "n/a": 1, "n/a (evidence)": 19, "n/a (out-of-family)": 3, "none": 1},
    "grade": {"-": 24, "I": 8, "II": 7, "III": 58},
    "layer": {"--": 66, "L1": 9, "L2": 5, "L3": 10, "L4": 7},
    "mechanism_coordinates": 74,
}
for key, value in expected.items():
    assert counts[key] == value, (key, counts[key], value)

COUNTS.write_text(json.dumps(counts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
README.write_text(
    "# Corpus assignment v2.1\n\n"
    "This release is derived only from `frozen_assignment_v2.csv`; v2.0 remains unchanged.\n\n"
    f"- Removed `{REMOVE}`.\n"
    f"- Changed `{CHEN}` evidence layer from L1 to L2.\n"
    "- Renumbered `row_index` and set `version=2.1`; no other coding label was edited.\n"
    "- Reference numbers in Table A1 are regenerated from the final main-text bibliography, not from v2.0.\n\n"
    "`v2_1_counts.json` records source/output SHA-256 values and all derived counts.\n",
    encoding="utf-8",
)
<<<<<<< HEAD
print(json.dumps(counts, ensure_ascii=False, indent=2))
=======
print(json.dumps(counts, ensure_ascii=False, indent=2))
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
