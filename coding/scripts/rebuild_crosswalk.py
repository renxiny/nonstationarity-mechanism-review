# -*- coding: utf-8 -*-
"""Rebuild the frozen Supplementary-A to historical-CSV crosswalk.

Authority rule: Supplementary A is frozen and authoritative; the historical CSV is
retained only as an input crosswalk. This script never rewrites either source.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUPP = ROOT / "ASOC_reframe" / "supplementary_A.tex"
LEGACY_CSV = ROOT / "references" / "all_families_assignment.csv"
OUT = ROOT / "corpus_audit" / "corpus_crosswalk.csv"
SUMMARY = ROOT / "corpus_audit" / "reports" / "crosswalk_summary.json"

KEY_ALIASES = {
    "Huang_1998_EMD1998": "Huang_1998_EMD",
    "WU_2009_EEMD": "Wu_2009_EEMD",
    "WU_2009_MEEMD": "Wu_2009_MEEMD",
    "YEH_2010_CEEMD": "Yeh_2010_CEEMD",
    "vanJaarsveldt_2023_EMDTutorial": "VanJaarsveldt_2023_EMDTutorial",
    "xing_2025_S2LNet": "Xing_2025_S2LNet",
    "Kim_2022_kim2022revin": "Kim_2022_RevIN",
    "Oreshkin_2020_oreshkin2020nbeats": "Oreshkin_2020_NBEATS",
    "Wu_2021_NEURIPS2021_bcc0d400": "Wu_2021_Autoformer",
    "Zhou_2022_pmlr-v162-zhou22g": "Zhou_2022_FEDformer",
    "Wang_2024_wang2024timemixer": "Wang_2024_TimeMixer",
    "SurezCetrulo_2023_RecurringDriftSurvey": "SuarezCetrulo_2023_RecurringDriftSurvey",
    "Das_2023_TiDE_TMLR": "Das_2023_TiDE",
}


def clean_tex_key(raw: str) -> str:
    return (raw.replace(r"\hspace{0pt}", "")
               .replace(r"\_", "_")
               .replace("\\", "")
               .strip())


def parse_supplement() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    line_re = re.compile(
        r"^\\texttt\{(?P<key>.+?)\}\s*&\s*"
        r"\[(?P<ref>\d+)\]\s*&\s*(?P<family>[^&]+?)\s*&\s*"
        r"(?P<a1>[^&]+?)\s*&\s*(?P<a2>[^&]+?)\s*&\s*"
        r"(?P<a3>[^&]+?)\s*&\s*(?P<grade>[^&]+?)\s*&\s*"
        r"(?P<layer>[^\\]+?)\s*\\\\"
    )
    for line in SUPP.read_text(encoding="utf-8-sig").splitlines():
        m = line_re.match(line.strip())
        if not m:
            continue
        row = {k: clean_tex_key(v) if k == "key" else v.strip()
               for k, v in m.groupdict().items()}
        rows.append(row)
    return rows


def normalise(value: str) -> str:
    value = (value or "").strip()
    return "--" if value in {"", "--", "-"} else value


def main() -> None:
    supp = parse_supplement()
    with LEGACY_CSV.open(newline="", encoding="utf-8-sig") as fh:
        legacy = list(csv.DictReader(fh))
    if len(supp) != 98 or len(legacy) != 98:
        raise SystemExit(f"Expected 98 rows in each source, got supplement={len(supp)} legacy={len(legacy)}")

    out_rows = []
    for i, (s, l) in enumerate(zip(supp, legacy), start=1):
        legacy_key = l["key"].strip()
        expected_key = KEY_ALIASES.get(legacy_key, legacy_key)
        key_status = "exact" if legacy_key == s["key"] else ("alias" if expected_key == s["key"] else "order_fallback")
        diffs = []
        if expected_key != s["key"]:
            diffs.append("citation_key")
        for name, lcol in (("family", "family"), ("a1", "axis1_granularity"),
                           ("a2", "axis2_removed_content"), ("a3", "axis3_restoration"),
                           ("grade", "reversibility_grade"), ("layer", "evidence_layer")):
            if normalise(s[name]) != normalise(l[lcol]):
                diffs.append(name)
        out_rows.append({
            "row_index": i,
            "supplement_key": s["key"],
            "supplement_ref": s["ref"],
            "supplement_family": s["family"],
            "supplement_axis1": s["a1"],
            "supplement_axis2": s["a2"],
            "supplement_axis3": s["a3"],
            "supplement_grade": s["grade"],
            "supplement_layer": s["layer"],
            "legacy_key": legacy_key,
            "legacy_family": l["family"],
            "legacy_axis1": l["axis1_granularity"],
            "legacy_axis2": l["axis2_removed_content"],
            "legacy_axis3": l["axis3_restoration"],
            "legacy_grade": l["reversibility_grade"],
            "legacy_layer": l["evidence_layer"],
            "key_status": key_status,
            "assignment_status": "frozen_supplement_authoritative",
            "conflict_status": ";".join(diffs) if diffs else "aligned",
            "notes": "Historical CSV row matched by row order; do not use as current authority."
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        writer.writeheader()
        writer.writerows(out_rows)

    summary = {
        "supplement_rows": len(supp),
        "legacy_rows": len(legacy),
        "ref_nonempty": sum(bool(r["ref"].strip()) for r in supp),
        "aligned_rows": sum(r["conflict_status"] == "aligned" for r in out_rows),
        "rows_with_conflict": sum(r["conflict_status"] != "aligned" for r in out_rows),
        "key_alias_rows": sum(r["key_status"] == "alias" for r in out_rows),
        "order_fallback_rows": sum(r["key_status"] == "order_fallback" for r in out_rows),
        "conflict_fields": {
            field: sum(field in r["conflict_status"].split(";") for r in out_rows)
            for field in ("citation_key", "family", "a1", "a2", "a3", "grade", "layer")
        },
        "authority": str(SUPP.relative_to(ROOT)),
        "historical_input": str(LEGACY_CSV.relative_to(ROOT)),
    }
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()