# -*- coding: utf-8 -*-
"""Verify Figure 1 values against the frozen local records.

This script is read-only with respect to the source data and figure files. It
writes a separate verification report and never rewrites the build report.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "r21"
ASOC = ROOT / "ASOC_reframe"
AUDIT = ROOT / "corpus_audit"
BUILD_SCRIPT = AUDIT / "scripts" / "build_figure1.py"
BUILD_REPORT = AUDIT / "reports" / "figure1_rebuild_report.json"
VERIFY_REPORT = AUDIT / "reports" / "figure1_verification.json"

FAILURES: list[str] = []
CHECKS: list[dict] = []


def check(
    name: str,
    condition: bool,
    detail: str = "",
    success_detail: str = "verified",
) -> None:
    CHECKS.append({
        "check": name,
        "status": "pass" if condition else "fail",
        "detail": success_detail if condition else detail,
    })
    if not condition:
        FAILURES.append(f"{name}: {detail}")


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def main() -> int:
    pools = load_json(DATA / "pool_summary.json")
    basic = load_json(DATA / "citation_basic.json")
    strat = load_json(DATA / "citation_stratified.json")
    build = load_json(BUILD_REPORT)

    check("frozen input files exist", all((DATA / name).exists() for name in (
        "pool_summary.json", "citation_basic.json", "citation_stratified.json"
    )), "one or more frozen JSON inputs are missing")

    universe = int(basic["universe"])
    deep_pool = int(basic["N_deep"])
    signal_pool = int(basic["N_signal"])
    cross_lineage = int(basic["X"])
    expected_pools = {
        "universe": 34212,
        "deep_pool": 1803,
        "signal_pool": 32452,
        "cross_lineage": 43,
    }
    observed_pools = {
        "universe": universe,
        "deep_pool": deep_pool,
        "signal_pool": signal_pool,
        "cross_lineage": cross_lineage,
    }
    check("citation pool counts", observed_pools == expected_pools,
          f"found {observed_pools}")

    field_analysis = next(
        item for item in strat["analyses"]
        if item["stratum"] == "OpenAlex field (topic domain of the citing work)"
    )
    cs = next(layer for layer in field_analysis["layers"]
              if layer["name"] == "Computer Science")
    cs_deep = int(cs["deep"])
    cs_signal = int(cs["signal"])
    cs_cross = int(cs["X"])
    check("Computer Science stratum", (cs_deep, cs_signal, cs_cross) == (1111, 3740, 20),
          f"found deep={cs_deep}, signal={cs_signal}, cross={cs_cross}")
    check("cross-lineage subset relation", 0 < cs_cross <= cross_lineage,
          f"CS numerator {cs_cross} is outside 1..{cross_lineage}")
    check("conditional deep-pool rate", math.isclose(cs_cross / cs_deep, 0.018001800180018002, rel_tol=0, abs_tol=1e-15),
          f"computed {cs_cross / cs_deep!r}")
    check("conditional signal-pool rate", math.isclose(cs_cross / cs_signal, 0.0053475935828877, rel_tol=0, abs_tol=1e-15),
          f"computed {cs_cross / cs_signal!r}")

    check("path B descriptive-only build", build.get("analysis_path") == "B",
          f"found analysis_path={build.get('analysis_path')!r}")
    inference = str(build.get("inference", ""))
    check("path B inference statement",
          "Descriptive counts and proportions only" in inference and "no hypothesis test" in inference,
          f"found inference={inference!r}")

    expected_nodes = {
        "EMD": 25024,
        "VMD": 9552,
        "CEEMDAN": 3255,
        "NTT": 1521,
        "DishTS": 265,
        "FAN": 139,
        "SAN": 184,
    }
    observed_nodes = {
        name: int(pools[name]["n_unique_citing_works"])
        for name in expected_nodes
    }
    check("anchor cited-by counts", observed_nodes == expected_nodes,
          f"found {observed_nodes}")

    report_matches = (
        int(build.get("universe", -1)) == universe
        and int(build.get("deep_pool", -1)) == deep_pool
        and int(build.get("signal_pool", -1)) == signal_pool
        and int(build.get("cross_lineage", -1)) == cross_lineage
        and build.get("snapshot") == strat.get("snapshot")
        and int(build.get("computer_science", {}).get("deep_pool", -1)) == cs_deep
        and int(build.get("computer_science", {}).get("signal_pool", -1)) == cs_signal
        and int(build.get("computer_science", {}).get("cross_lineage", -1)) == cs_cross
        and math.isclose(float(build.get("computer_science", {}).get("deep_rate", float("nan"))), cs_cross / cs_deep, rel_tol=0, abs_tol=1e-15)
        and math.isclose(float(build.get("computer_science", {}).get("signal_rate", float("nan"))), cs_cross / cs_signal, rel_tol=0, abs_tol=1e-15)
        and build.get("analysis_path") == "B"
        and "no hypothesis test" in str(build.get("inference", ""))
        and build.get("node_counts") == observed_nodes
    )
    check("build report agrees with frozen inputs", report_matches,
          "figure1_rebuild_report.json diverges from source JSON")
    statement = build.get("computer_science", {}).get("shared_numerator_statement", "")
    check("43/20 shared-numerator statement", "20 of the 43" in statement and "same 20-paper subset" in statement,
          statement)

    outputs = [
        ASOC / "figures" / "figure1_en.pdf",
        ASOC / "figures" / "figure1_en.svg",
        ASOC / "figures" / "figure1_en.png",
    ]
    check("Figure 1 outputs exist and are non-empty", all(path.exists() and path.stat().st_size > 0 for path in outputs),
          ", ".join(str(path) for path in outputs if not path.exists() or path.stat().st_size == 0))

    svg_path = outputs[1]
    svg_text = svg_path.read_text(encoding="utf-8-sig") if svg_path.exists() else ""
    font_sizes = [float(value) for value in re.findall(r"font-size:\s*([0-9.]+)px", svg_text)]
    min_svg_font = min(font_sizes) if font_sizes else None
    check("SVG font sizes are explicit", bool(font_sizes), "no numeric font-size values found")
    check("minimum SVG font size", min_svg_font is not None and min_svg_font >= 7.0,
          f"found {min_svg_font!r}px")
    font_families = re.findall(r"font-family:\s*([^;\"]+)", svg_text)
    check("SVG font family", bool(font_families) and all("DejaVu Serif" in family for family in font_families),
          f"families={sorted(set(font_families))}")
    for banned in ("p < 0.0001", "p<0.0001", "Monte Carlo", "stratified independent-label", "expected null"):
        check(f"SVG excludes statistical text: {banned}", banned.lower() not in svg_text.lower(),
              f"found {banned!r} in {svg_path.name}")

    script_text = BUILD_SCRIPT.read_text(encoding="utf-8-sig") if BUILD_SCRIPT.exists() else ""
    script_font_sizes = [float(value) for value in re.findall(r"fontsize\s*=\s*([0-9.]+)", script_text)]
    check("build script exists", BUILD_SCRIPT.exists(), str(BUILD_SCRIPT))
    check("declared minimum source font size", script_font_sizes and min(script_font_sizes) >= 7.0,
          f"found {min(script_font_sizes) if script_font_sizes else None!r}pt")
    check("build report declares 7pt", math.isclose(float(build.get("minimum_font_size_pt", float("nan"))), 7.0),
          f"found {build.get('minimum_font_size_pt')!r}")

    inputs = [BUILD_SCRIPT, DATA / "pool_summary.json", DATA / "citation_basic.json", DATA / "citation_stratified.json"]
    newest_input = max(path.stat().st_mtime for path in inputs if path.exists())
    check("outputs are not older than inputs", all(path.stat().st_mtime + 1.0 >= newest_input for path in outputs if path.exists()),
          "one or more figure outputs predate their script or frozen inputs")

    result = {
        "status": "pass" if not FAILURES else "fail",
        "generated_by": "corpus_audit/scripts/verify_figure1_counts.py",
        "source_files": [str(path.relative_to(ROOT)).replace("\\", "/") for path in inputs],
        "checks": CHECKS,
        "failures": FAILURES,
        "metrics": {
            "universe": universe,
            "deep_pool": deep_pool,
            "signal_pool": signal_pool,
            "cross_lineage": cross_lineage,
            "computer_science_deep": cs_deep,
            "computer_science_signal": cs_signal,
            "computer_science_cross_lineage": cs_cross,
            "deep_rate": cs_cross / cs_deep,
            "signal_rate": cs_cross / cs_signal,
            "analysis_path": build.get("analysis_path"),
            "inference": build.get("inference"),
            "node_counts": observed_nodes,
            "minimum_svg_font_size_px": min_svg_font,
            "declared_minimum_font_size_pt": build.get("minimum_font_size_pt"),
        },
    }
    VERIFY_REPORT.parent.mkdir(parents=True, exist_ok=True)
    VERIFY_REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "failures": FAILURES,
                      "report": str(VERIFY_REPORT)}, ensure_ascii=False, indent=2))
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    raise SystemExit(main())
