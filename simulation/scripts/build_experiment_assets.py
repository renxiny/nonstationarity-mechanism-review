"""Rebuild manuscript experiment assets from frozen raw results.

This script is read-only with respect to the experiment directories. It
recomputes reported quantities from replication logs, checks frozen totals,
and writes only files under generated/ and figures/.
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
CLASSIC_RAW = Path(r"D:\xuexi\_fuxian_tmp\output\raw")
CLASSIC_DERIVED = Path(r"D:\xuexi\_fuxian_tmp\output\derived")
DEEP_RAW = Path(r"D:\xuexi\_fuxian_tmp\deep\output\main_deep_v1_r30")
DEEP_ANALYSIS = Path(r"D:\xuexi\_fuxian_tmp\deep\output\main_deep_v1_r30_analysis")
SRC = Path(r"D:\xuexi\_fuxian_repo_tmp\src")
CORPUS_ASSIGNMENT = Path(r"D:\xuexi\yanjiusheng\非平稳\corpus_audit\frozen_assignment_v2_1.csv")
CORPUS_COUNTS = Path(r"D:\xuexi\yanjiusheng\非平稳\corpus_audit\v2_1_counts.json")
GENERATED = ROOT / "generated"
FIGURES = ROOT / "figures"

sys.path.insert(0, str(SRC))
from dgp_balanced import DGPS, make_dgp  # noqa: E402
from full_experiment import unit_root_rule_transform  # noqa: E402

CLASSIC_SEED = 20261125
DEEP_SEED = 20261128
CLASSIC_BOOT = 2000
DEEP_BOOT = 10000
EXPECTED_CLASSIC = 81000
EXPECTED_CLASSIC_OK = 80989
EXPECTED_DEEP = 32400
EXPECTED_DEEP_OK = 32395
SHA_EXPECTED = 1369

SELECTOR_ORDER = [
    "oos_validation",
    "unit_root_rule",
    "blanket_detrend",
    "none",
    "blanket_difference",
]
CONFIRMATORY_DGPS = [
    "linear_trend", "quadratic_trend", "trend_seasonal", "random_walk",
    "random_walk_drift", "near_unit_root_90", "near_unit_root_95",
    "near_unit_root_99", "arfima_d20", "arfima_d40",
    "seasonal_unit_root", "deterministic_seasonal", "trend_break",
    "increasing_variance", "multiplicative_variance",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def fmt_p(value: float) -> str:
    return "$<0.001$" if value < 0.001 else f"{value:.3f}"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def add_number(store: dict, group: str, name: str, value, source: list[str],
               filt: str, definition: str) -> None:
    if isinstance(value, np.generic):
        value = value.item()
    store.setdefault(group, {})[name] = {
        "value": value,
        "source_files": source,
        "filter": filt,
        "definition": definition,
    }


def load_csv_parts(pattern: str, label: str) -> tuple[pd.DataFrame, list[Path]]:
    paths = [Path(p) for p in sorted(glob.glob(pattern))]
    check(bool(paths), f"no {label} CSV files match {pattern}")
    frames = [pd.read_csv(path, low_memory=False) for path in paths]
    frame = pd.concat(frames, ignore_index=True)
    key = ["dgp", "transform", "model", "horizon", "rep"]
    check(not frame.duplicated(key).any(), f"duplicate keys in {label}")
    return frame, paths


def make_matched_map(seed: int) -> dict[str, set[str]]:
    rng = np.random.default_rng(seed)
    result = {}
    for name in DGPS:
        _, meta = make_dgp(name, rng)
        result[name] = set(meta["matched"])
    return result


def attach_matched(frame: pd.DataFrame, seed: int) -> pd.DataFrame:
    mapping = make_matched_map(seed)
    out = frame.copy()
    out["matched"] = [
        t in mapping.get(d, set()) for d, t in zip(out["dgp"], out["transform"])
    ]
    return out


def mark_success(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["success"] = (
        out["status"].eq("ok")
        & out["MASE"].notna() & np.isfinite(out["MASE"])
        & out["sMAPE"].notna() & np.isfinite(out["sMAPE"])
    )
    return out


def bootstrap_mean_rows(per_rep: pd.DataFrame, columns: list[str], n_boot: int,
                        seed: int) -> tuple[pd.Series, pd.Series, dict[str, tuple[float, float]]]:
    point = per_rep[columns].mean()
    mcse = per_rep[columns].std(ddof=1) / np.sqrt(len(per_rep))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(per_rep), len(per_rep))
        draws.append(per_rep.iloc[pick][columns].mean())
    boot = pd.DataFrame(draws)
    ci = {c: (float(boot[c].quantile(0.025)), float(boot[c].quantile(0.975))) for c in columns}
    return point, mcse, ci


def tex_escape_key(key: str) -> str:
    return key.replace("_", r"\_\hspace{0pt}")


def analyze_classic() -> dict:
    frame, paths = load_csv_parts(
        str(CLASSIC_RAW / "replication_log_rep*.csv"), "classic"
    )
    check(len(frame) == EXPECTED_CLASSIC, f"classic rows={len(frame)}")
    check(frame["rep"].nunique() == 30, "classic replication count is not 30")
    check(frame["dgp"].nunique() == 18, "classic DGP count is not 18")
    frame = attach_matched(frame, seed=0)
    frame = mark_success(frame)
    ok = frame[frame["success"]].copy()
    check(len(ok) == EXPECTED_CLASSIC_OK, f"classic successful rows={len(ok)}")
    failures = frame[~frame["success"]].copy()
    check(len(failures) == 11, f"classic failures={len(failures)}")

    none = (
        ok[ok["transform"] == "none"]
        [["dgp", "rep", "horizon", "model", "MASE"]]
        .rename(columns={"MASE": "none_MASE"})
    )
    paired = ok.merge(none, on=["dgp", "rep", "horizon", "model"], how="left")
    check(paired["none_MASE"].notna().all(), "missing none baseline in classic track")
    paired["beats_none"] = paired["MASE"] < paired["none_MASE"]
    rows = []
    for rep, group in paired.groupby("rep"):
        matched = group[group["matched"]]
        mismatched_all = group[~group["matched"]]
        mismatched_author = mismatched_all[mismatched_all["transform"] != "none"]
        rows.append({
            "rep": rep,
            "matched_win": matched["beats_none"].mean(),
            "mismatched_win_paper": mismatched_all["beats_none"].mean(),
            "mismatched_win_author": mismatched_author["beats_none"].mean(),
            "matched_mean_mase": matched["MASE"].mean(),
            "mismatched_mean_mase_paper": mismatched_all["MASE"].mean(),
            "mismatched_mean_mase_author": mismatched_author["MASE"].mean(),
        })
    per_rep = pd.DataFrame(rows).sort_values("rep")
    columns = [c for c in per_rep.columns if c != "rep"]
    endpoint_point, endpoint_mcse, endpoint_ci = bootstrap_mean_rows(
        per_rep, columns, CLASSIC_BOOT, CLASSIC_SEED
    )
    difference = (
        endpoint_point["mismatched_mean_mase_paper"]
        - endpoint_point["matched_mean_mase"]
    )

    seed_mode = json.loads((CLASSIC_RAW / "meta.json").read_text(encoding="utf-8")).get(
        "seed_mode", "author"
    )
    grouped = (
        ok.groupby(["dgp", "rep", "horizon", "transform"], as_index=False)["MASE"]
        .mean()
    )
    grouped["oracle"] = grouped.groupby(["dgp", "rep", "horizon"])["MASE"].transform("min")
    rule_choice = {}
    for dgp_index, dgp in enumerate(DGPS):
        for rep in sorted(grouped["rep"].unique()):
            seed = (
                1000 * dgp_index + rep
                if seed_mode == "author"
                else 100000 + 1000 * dgp_index + rep
            )
            series, _ = make_dgp(dgp, np.random.default_rng(seed))
            rule_choice[(dgp, rep)] = unit_root_rule_transform(series[:-4])
    selector_rows = []
    for (dgp, rep, horizon), group in grouped.groupby(["dgp", "rep", "horizon"]):
        values = dict(zip(group["transform"], group["MASE"]))
        oracle = float(group["oracle"].iloc[0])
        horizon4 = grouped[
            grouped["dgp"].eq(dgp) & grouped["rep"].eq(rep) & grouped["horizon"].eq(4)
        ]
        choices = {
            "none": "none",
            "blanket_difference": "difference",
            "blanket_detrend": "linear_detrend",
            "unit_root_rule": rule_choice[(dgp, rep)],
            "oos_validation": horizon4.loc[horizon4["MASE"].idxmin(), "transform"],
        }
        for method in SELECTOR_ORDER:
            chosen = choices[method]
            mase = float(values.get(chosen, values["none"]))
            selector_rows.append({
                "dgp": dgp, "rep": rep, "horizon": horizon, "method": method,
                "chosen": chosen, "MASE": mase, "regret": mase - oracle,
            })
    selector_cells = pd.DataFrame(selector_rows)
    selector_rep = (
        selector_cells.groupby(["rep", "method"])["regret"].mean().unstack()
        [SELECTOR_ORDER]
    )
    selector_point, selector_mcse, selector_ci = bootstrap_mean_rows(
        selector_rep, SELECTOR_ORDER, CLASSIC_BOOT, CLASSIC_SEED
    )
    selector_order = list(selector_point.sort_values().index)
    tau, tau_p = kendalltau(
        [SELECTOR_ORDER.index(m) for m in selector_order],
        [SELECTOR_ORDER.index(m) for m in SELECTOR_ORDER],
    )

    linear = ok[ok["dgp"] == "linear_trend"]
    linear_pivot = linear.groupby(["rep", "transform"])["MASE"].mean().unstack()
    linear_rep = pd.DataFrame({
        "rep": linear_pivot.index,
        "none": linear_pivot["none"].to_numpy(),
        "difference": linear_pivot["difference"].to_numpy(),
    })
    linear_rep["delta"] = linear_rep["difference"] - linear_rep["none"]
    linear_columns = ["none", "difference", "delta"]
    linear_point, linear_mcse, linear_ci = bootstrap_mean_rows(
        linear_rep, linear_columns, CLASSIC_BOOT, CLASSIC_SEED
    )

    progress_text = (CLASSIC_RAW / "progress.log").read_text(encoding="utf-8")
    match = re.search(r"总用时\s+(\d+):(\d+):(\d+)", progress_text)
    check(match is not None, "cannot parse classic run elapsed time")
    elapsed_s = sum(int(x) * m for x, m in zip(match.groups(), (3600, 60, 1)))
    failure_rows = failures[
        ["dgp", "transform", "model", "horizon", "rep", "status"]
    ].sort_values(["dgp", "transform", "model", "horizon", "rep"])

    return {
        "frame": frame,
        "ok": ok,
        "failures": failure_rows,
        "paths": paths,
        "per_rep": per_rep,
        "endpoint_point": endpoint_point,
        "endpoint_mcse": endpoint_mcse,
        "endpoint_ci": endpoint_ci,
        "mase_difference": difference,
        "selector_point": selector_point,
        "selector_mcse": selector_mcse,
        "selector_ci": selector_ci,
        "selector_order": selector_order,
        "selector_tau": float(tau),
        "selector_tau_p": float(tau_p),
        "linear_point": linear_point,
        "linear_mcse": linear_mcse,
        "linear_ci": linear_ci,
        "elapsed_s": elapsed_s,
        "seed_mode": seed_mode,
    }


def analyze_anchor_sensitivity() -> dict:
    path = CLASSIC_DERIVED / "anchor_sensitivity.csv"
    frame = pd.read_csv(path, encoding="utf-8")
    frame["delta"] = frame["MASE_wrong_anchor"] - frame["MASE_correct"]
    check(len(frame) == 1350, f"anchor rows={len(frame)}")
    result = {
        "n_cells": int(len(frame)),
        "n_worse": int((frame["delta"] > 0).sum()),
        "share_worse": float((frame["delta"] > 0).mean()),
        "mean_delta": float(frame["delta"].mean()),
        "wrong_anchor_mean_mase": float(frame["MASE_wrong_anchor"].mean()),
        "linear_trend_mean_delta": float(
            frame.loc[frame["dgp"] == "linear_trend", "delta"].mean()
        ),
        "path": str(path),
    }
    check(result["n_worse"] == 794, f"anchor worse count={result['n_worse']}")
    check(abs(result["mean_delta"] - 0.2052821) < 1e-6, "anchor mean changed")
    return result


def verify_deep_checksums() -> dict:
    checksum_path = DEEP_RAW / "SHA256SUMS"
    checked = 0
    mismatches = []
    missing = []
    with checksum_path.open(encoding="ascii") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            expected, name = line.split(None, 1)
            target = DEEP_RAW / name.strip()
            if not target.is_file():
                missing.append(name.strip())
            elif sha256_file(target) != expected:
                mismatches.append(name.strip())
            checked += 1
    check(not mismatches, f"SHA256 mismatches: {mismatches[:5]}")
    check(not missing, f"SHA256 missing files: {missing[:5]}")
    check(checked == SHA_EXPECTED, f"deep checksum entries={checked}")
    return {"checked": checked, "mismatches": mismatches, "missing": missing}


def bootstrap_effect(effect_frame: pd.DataFrame, n_boot: int, seed: int) -> dict:
    grouped = {
        dgp: group["effect"].to_numpy(float)
        for dgp, group in effect_frame.groupby("dgp")
        if len(group) >= 2
    }
    arrays = list(grouped.values())
    dgp_means = np.array([values.mean() for values in arrays])
    point = float(dgp_means.mean())
    rng = np.random.default_rng(seed)
    boot = np.empty(n_boot)
    for index in range(n_boot):
        draw_means = np.array([
            rng.choice(values, size=len(values), replace=True).mean()
            for values in arrays
        ])
        boot[index] = draw_means.mean()
    p_raw = 2.0 * min(float(np.mean(boot <= 0)), float(np.mean(boot >= 0)))
    p_raw = min(1.0, max(1.0 / (n_boot + 1), p_raw))
    variance = sum(np.var(values, ddof=1) / len(values) for values in arrays)
    return {
        "effect": point,
        "ci_low": float(np.quantile(boot, 0.025)),
        "ci_high": float(np.quantile(boot, 0.975)),
        "p_raw": p_raw,
        "mcse": float(np.sqrt(variance) / len(arrays)),
        "n_dgp": len(arrays),
        "n_rep_min": int(min(len(v) for v in arrays)),
        "n_rep_max": int(max(len(v) for v in arrays)),
    }


def bh_adjust(frame: pd.DataFrame, family_size: int) -> pd.DataFrame:
    out = frame.copy()
    out["p_BH"] = multipletests(out["p_raw"].fillna(1.0), method="fdr_bh")[1]
    check(len(out) == family_size, f"BH family size={len(out)}, expected {family_size}")
    return out


def build_per_dgp_effects(cells: pd.DataFrame) -> pd.DataFrame:
    keys = ["dgp", "rep", "horizon", "model", "cls"]

    def summarize(group: pd.DataFrame) -> pd.Series:
        valid = group.dropna(subset=["delta", "matched"])
        matched = valid[valid["matched"]]
        mismatched = valid[~valid["matched"]]
        if matched.empty or mismatched.empty:
            return pd.Series({
                "matched_delta": np.nan, "mismatched_delta": np.nan,
                "effect": np.nan, "matched_win_rate": np.nan,
                "mismatched_win_rate": np.nan, "n_matched": len(matched),
                "n_mismatched": len(mismatched),
            })
        return pd.Series({
            "matched_delta": matched["delta"].mean(),
            "mismatched_delta": mismatched["delta"].mean(),
            "effect": mismatched["delta"].mean() - matched["delta"].mean(),
            "matched_win_rate": (matched["delta"] < 0).mean(),
            "mismatched_win_rate": (mismatched["delta"] < 0).mean(),
            "n_matched": len(matched), "n_mismatched": len(mismatched),
        })

    return (
        cells.groupby(keys, dropna=False)
        .apply(summarize, include_groups=False)
        .reset_index()
    )


def analyze_deep() -> dict:
    sha_status = verify_deep_checksums()
    frame, paths = load_csv_parts(
        str(DEEP_RAW / "replication_log_rep*.csv"), "deep"
    )
    check(len(frame) == EXPECTED_DEEP, f"deep rows={len(frame)}")
    check(frame["rep"].nunique() == 30, "deep replication count is not 30")
    check(frame["model"].nunique() == 2, "deep model count is not 2")
    frame = attach_matched(frame, DEEP_SEED)
    frame = mark_success(frame)
    ok = frame[frame["success"]].copy()
    check(len(ok) == EXPECTED_DEEP_OK, f"deep successful rows={len(ok)}")
    failures = frame[~frame["success"]].copy()
    check(len(failures) == 5, f"deep failures={len(failures)}")
    audit = frame[frame["roundtrip_audit_error"].notna()].copy()
    check(len(audit) == 24, f"deep audit anomalies={len(audit)}")
    audit_success = audit[audit["success"]]
    check(len(audit_success) == 23, f"successful audit anomalies={len(audit_success)}")

    baseline = ok[ok["transform"] == "none"][
        ["dgp", "rep", "horizon", "model", "MASE", "sMAPE"]
    ].rename(columns={"MASE": "none_MASE", "sMAPE": "none_sMAPE"})
    cells = ok[ok["transform"] != "none"].merge(
        baseline, on=["dgp", "rep", "horizon", "model"], how="left"
    )
    check(cells["none_MASE"].notna().all(), "missing deep none baseline")
    cells["delta"] = cells["MASE"] - cells["none_MASE"]
    cells["beats_none"] = cells["delta"] < 0

    per_dgp = build_per_dgp_effects(cells)
    estimable = per_dgp[
        per_dgp["dgp"].isin(CONFIRMATORY_DGPS) & per_dgp["effect"].notna()
    ].copy()
    check(estimable["dgp"].nunique() == 15, "deep confirmatory DGP count is not 15")

    primary_rows = []
    for (model, horizon), group in estimable.groupby(["model", "horizon"]):
        stats = bootstrap_effect(group, DEEP_BOOT, DEEP_SEED)
        primary_rows.append({
            "model": model, "horizon": int(horizon), **stats,
            "matched_minus_mismatched_delta": -stats["effect"],
        })
    primary = bh_adjust(pd.DataFrame(primary_rows), 6)

    class_rows = []
    for (model, horizon, cls), group in estimable.groupby(
        ["model", "horizon", "cls"]
    ):
        stats = bootstrap_effect(group, DEEP_BOOT, DEEP_SEED)
        class_rows.append({
            "model": model, "horizon": int(horizon), "cls": cls, **stats,
            "matched_minus_mismatched_delta": -stats["effect"],
        })
    class_effects = bh_adjust(pd.DataFrame(class_rows), 54)

    unit_rows = []
    for (model, dgp, horizon), group in estimable.groupby(
        ["model", "dgp", "horizon"]
    ):
        stats = bootstrap_effect(group, CLASSIC_BOOT, DEEP_SEED)
        unit_rows.append({
            "model": model, "dgp": dgp, "horizon": int(horizon), **stats,
            "matched_win_rate": float(group["matched_win_rate"].mean()),
            "mismatched_win_rate": float(group["mismatched_win_rate"].mean()),
        })
    unit_effects = pd.DataFrame(unit_rows)
    check(len(unit_effects) == 90, f"deep DGP-horizon effects={len(unit_effects)}")

    ranks = []
    for (model, dgp, rep, horizon), group in ok.groupby(
        ["model", "dgp", "rep", "horizon"]
    ):
        ordered = group.sort_values("MASE")
        for rank, row in enumerate(ordered.itertuples(index=False), start=1):
            ranks.append({
                "model": model, "dgp": dgp, "rep": rep,
                "horizon": horizon, "transform": row.transform,
                "rank": rank, "top1": int(rank == 1),
            })
    rank_frame = pd.DataFrame(ranks)
    rank_summary = (
        rank_frame.groupby(["model", "horizon", "transform"])
        .agg(n_rep_ranked=("rank", "size"), mean_rank=("rank", "mean"),
             top1_share=("top1", "mean"))
        .reset_index()
    )
    check(len(rank_summary) == 60, f"rank summary rows={len(rank_summary)}")

    interaction = cells.pivot_table(
        index=["dgp", "cls", "horizon", "transform", "rep"],
        columns="model", values="delta",
    ).reset_index()
    interaction["gru_minus_mlp"] = interaction["gru"] - interaction["mlp"]
    interaction_summary = (
        interaction.dropna(subset=["gru_minus_mlp"])
        .groupby(["horizon", "transform"])
        .agg(n_rep=("gru_minus_mlp", "size"),
             mean_delta_mlp=("mlp", "mean"),
             mean_delta_gru=("gru", "mean"),
             gru_minus_mlp=("gru_minus_mlp", "mean"))
        .reset_index()
    )
    check(len(interaction_summary) == 27, "interaction summary rows are not 27")

    win_rates = (
        cells.groupby(["model", "horizon", "matched"])
        .agg(win_rate=("beats_none", "mean"), n_cells=("beats_none", "size"))
        .reset_index()
    )
    matched_vs_none = (
        estimable[estimable["matched_delta"].notna()]
        .groupby(["model", "horizon", "dgp"])["matched_delta"].mean()
        .reset_index()
    )
    matched_vs_none["better"] = matched_vs_none["matched_delta"] < 0
    matched_dgp_counts = (
        matched_vs_none.groupby(["model", "horizon"])["better"].sum().reset_index()
    )
    negative_units = unit_effects[unit_effects["effect"] < 0].copy()
    common_negative = (
        negative_units.groupby("dgp")["model"].nunique().sort_values(ascending=False)
    )
    common_negative_dgps = common_negative[common_negative >= 2].index.tolist()

    finite_mase = ok[np.isfinite(ok["MASE"])]
    max_row = finite_mase.loc[finite_mase["MASE"].idxmax()]
    extreme_rows = finite_mase[finite_mase["MASE"] > 10][
        ["dgp", "transform", "model", "horizon", "rep", "MASE", "sMAPE"]
    ].sort_values("MASE", ascending=False)
    progress_text = (DEEP_RAW / "progress.log").read_text(encoding="utf-8")
    match = re.search(r"用时=([0-9.]+)s", progress_text)
    check(match is not None, "cannot parse deep elapsed time")
    elapsed_s = float(match.group(1))
    meta = json.loads((DEEP_RAW / "meta.json").read_text(encoding="utf-8"))

    checks = {
        ("gru", 4): 0.978747, ("gru", 12): 1.585834, ("gru", 24): 1.072585,
        ("mlp", 4): 0.774511, ("mlp", 12): 0.938135, ("mlp", 24): 2.385682,
    }
    for row in primary.itertuples(index=False):
        expected = checks[(row.model, int(row.horizon))]
        check(abs(row.effect - expected) < 3e-6, "deep primary effect changed")

    failure_rows = failures[
        ["dgp", "transform", "model", "horizon", "rep", "status", "failure_reason"]
    ].sort_values(["dgp", "transform", "model", "horizon", "rep"])
    audit_rows = audit[
        ["dgp", "transform", "model", "horizon", "rep", "status", "success",
         "roundtrip_audit_error"]
    ].sort_values(["dgp", "transform", "model", "horizon", "rep"])

    return {
        "frame": frame, "ok": ok, "cells": cells, "paths": paths,
        "sha_status": sha_status, "failures": failure_rows, "audit": audit_rows,
        "per_dgp": per_dgp, "primary": primary, "class_effects": class_effects,
        "unit_effects": unit_effects, "rank_summary": rank_summary,
        "interaction_summary": interaction_summary, "win_rates": win_rates,
        "matched_dgp_counts": matched_dgp_counts, "negative_units": negative_units,
        "common_negative_dgps": common_negative_dgps, "max_row": max_row.to_dict(),
        "extreme_rows": extreme_rows, "elapsed_s": elapsed_s, "meta": meta,
    }


def read_bibitem_order(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8")
    keys = re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", text)
    check(len(keys) == len(set(keys)), "duplicate bibitem keys in main.bbl")
    return {key: index for index, key in enumerate(keys, start=1)}


def analyze_corpus() -> dict:
    frame = pd.read_csv(CORPUS_ASSIGNMENT, encoding="utf-8")
    recorded = json.loads(CORPUS_COUNTS.read_text(encoding="utf-8"))
    coordinate_columns = ["axis1_v2", "axis2_v2", "axis3_v2"]
    frame[coordinate_columns] = frame[coordinate_columns].fillna("n/a")
    check(len(frame) == 97, f"corpus rows={len(frame)}")
    check(frame["citation_key"].is_unique, "duplicate corpus citation keys")
    families = frame["family_v2"].value_counts().to_dict()
    grades = frame["grade_v2"].value_counts().to_dict()
    layers = frame["layer_v2"].value_counts().to_dict()
    axis1 = frame["axis1_v2"].value_counts().to_dict()
    axis2 = frame["axis2_v2"].value_counts().to_dict()
    axis3 = frame["axis3_v2"].value_counts().to_dict()
    mechanism_application = sum(families.get(k, 0) for k in ("F1", "F2", "F3", "F2+F4"))
    evidence_auxiliary = families.get("F4", 0)
    alignment = sum(value for key, value in families.items() if key.startswith("F5"))
    coordinate_na = {"n/a", "n/a (evidence)", "n/a (out-of-family)"}
    mechanism_coordinates = int(
        (~frame[coordinate_columns].isin(coordinate_na).any(axis=1)).sum()
    )
    check(mechanism_application == 72, "mechanism/application count is not 72")
    check(evidence_auxiliary == 22, "evidence/auxiliary count is not 22")
    check(alignment == 3, "alignment count is not 3")
    check(mechanism_coordinates == 74, "mechanism coordinate count is not 74")
    check(families == {k: v for k, v in recorded["family"].items()}, "family counts changed")
    check(grades == recorded["grade"], "grade counts changed")
    check(layers == recorded["layer"], "layer counts changed")
    check(axis1 == recorded["axis1"], "axis 1 counts changed")
    check(axis2 == recorded["axis2"], "axis 2 counts changed")
    check(axis3 == recorded["axis3"], "axis 3 counts changed")
    return {
        "frame": frame,
        "families": families,
        "grades": grades,
        "layers": layers,
        "axis1": axis1,
        "axis2": axis2,
        "axis3": axis3,
        "mechanism_application": mechanism_application,
        "evidence_auxiliary": evidence_auxiliary,
        "alignment": alignment,
        "mechanism_coordinates": mechanism_coordinates,
    }


def write_supplementary_a_rows(corpus: dict) -> None:
    frame = corpus["frame"].sort_values("row_index")
    bib_order = read_bibitem_order(ROOT / "main.bbl")
    missing = sorted(set(frame["citation_key"]) - set(bib_order))
    check(not missing, f"corpus keys missing from main.bbl: {missing}")
    lines = ["% Generated by scripts/build_experiment_assets.py. Do not edit by hand."]
    for row in frame.itertuples(index=False):
        family = str(row.family_v2).replace("F5 (out-of-family)", "F5")
        lines.append(
            f"\\texttt{{{tex_escape_key(row.citation_key)}}} & [{bib_order[row.citation_key]}] & "
            f"{family} & {row.axis1_v2} & {row.axis2_v2} & {row.axis3_v2} & "
            f"{row.grade_v2} & {row.layer_v2} \\\\"
        )
    (GENERATED / "supplementary_A_rows.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_number_store(classic: dict, anchor: dict, deep: dict, corpus: dict) -> dict:
    numbers = {"metadata": {"script": "scripts/build_experiment_assets.py"}}
    classic_sources = [str(path) for path in classic["paths"]]
    deep_sources = [str(path) for path in deep["paths"]]
    corpus_source = str(CORPUS_ASSIGNMENT)

    def add_row_fields(group: str, key: str, row, fields: dict[str, str],
                       source: list[str], filt: str) -> None:
        for field, definition in fields.items():
            add_number(numbers, group, f"{key}_{field}", getattr(row, field),
                       source, filt, definition)

    add_number(numbers, "classic", "n_cells", len(classic["frame"]), classic_sources,
               "all replication rows", "count")
    add_number(numbers, "classic", "n_success", len(classic["ok"]), classic_sources,
               "status == ok and finite MASE and sMAPE", "count")
    add_number(numbers, "classic", "n_failed", len(classic["failures"]), classic_sources,
               "not successful under the primary definition", "count")
    add_number(numbers, "classic", "elapsed_s", classic["elapsed_s"],
               [str(CLASSIC_RAW / "progress.log")], "final run summary", "wall-clock seconds")
    endpoint = classic["endpoint_point"]
    endpoint_ci = classic["endpoint_ci"]
    for name, value in endpoint.items():
        add_number(numbers, "classic", name, float(value), classic_sources,
                   "successful cells; one value per replication; baseline none merged on dgp, rep, horizon and model",
                   "mean of replication-level statistics")
        add_number(numbers, "classic", f"{name}_ci_low", endpoint_ci[name][0], classic_sources,
                   f"bootstrap seed {CLASSIC_SEED}; 2,000 replication resamples",
                   "2.5th percentile")
        add_number(numbers, "classic", f"{name}_ci_high", endpoint_ci[name][1], classic_sources,
                   f"bootstrap seed {CLASSIC_SEED}; 2,000 replication resamples",
                   "97.5th percentile")
    add_number(numbers, "classic", "mase_difference", float(classic["mase_difference"]),
               classic_sources, "paper mismatched definition minus matched",
               "difference of point estimates")
    for method in SELECTOR_ORDER:
        add_number(numbers, "classic_selector", method,
                   float(classic["selector_point"][method]), classic_sources,
                   "successful cells; oracle within each dgp-rep-horizon cell",
                   "mean regret across replications")
        add_number(numbers, "classic_selector", f"{method}_ci_low",
                   float(classic["selector_ci"][method][0]), classic_sources,
                   f"bootstrap seed {CLASSIC_SEED}; 2,000 replication resamples",
                   "2.5th percentile of mean selector regret")
        add_number(numbers, "classic_selector", f"{method}_ci_high",
                   float(classic["selector_ci"][method][1]), classic_sources,
                   f"bootstrap seed {CLASSIC_SEED}; 2,000 replication resamples",
                   "97.5th percentile of mean selector regret")
    add_number(numbers, "classic_selector", "kendall_tau", classic["selector_tau"],
               classic_sources, "order of five candidate rules", "Kendall rank correlation")
    linear = classic["linear_point"]
    linear_ci = classic["linear_ci"]
    for name, value in linear.items():
        add_number(numbers, "classic_linear_trend", name, float(value), classic_sources,
                   "dgp == linear_trend; successful cells", "mean MASE or paired difference")
        add_number(numbers, "classic_linear_trend", f"{name}_ci_low", linear_ci[name][0],
                   classic_sources, "2,000 replication bootstrap", "2.5th percentile")
        add_number(numbers, "classic_linear_trend", f"{name}_ci_high", linear_ci[name][1],
                   classic_sources, "2,000 replication bootstrap", "97.5th percentile")
    for name, value in anchor.items():
        if isinstance(value, (int, float, np.integer, np.floating)):
            add_number(numbers, "anchor_sensitivity", name, float(value), [anchor["path"]],
                       "all anchor-sensitivity cells", "count, share, mean, or MASE as named")

    add_number(numbers, "deep", "n_cells", len(deep["frame"]), deep_sources,
               "all replication rows", "count")
    add_number(numbers, "deep", "n_success", len(deep["ok"]), deep_sources,
               "status == ok and finite MASE and sMAPE", "count")
    add_number(numbers, "deep", "n_failed", len(deep["failures"]), deep_sources,
               "not successful under the primary definition", "count")
    add_number(numbers, "deep", "success_rate", len(deep["ok"]) / len(deep["frame"]),
               deep_sources, "all replication rows", "successful rows divided by all rows")
    add_number(numbers, "deep", "n_audit_anomalies", len(deep["audit"]), deep_sources,
               "roundtrip_audit_error is non-null", "count")
    add_number(numbers, "deep", "n_audit_success", int(deep["audit"]["success"].sum()),
               deep_sources, "audit anomaly and finite MASE/sMAPE", "count")
    add_number(numbers, "deep", "sha256_checked", deep["sha_status"]["checked"],
               [str(DEEP_RAW / "SHA256SUMS")], "all listed files", "verified checksum entries")
    add_number(numbers, "deep", "sha256_mismatches", len(deep["sha_status"]["mismatches"]),
               [str(DEEP_RAW / "SHA256SUMS")], "all listed files", "checksum mismatches")
    add_number(numbers, "deep", "sha256_missing", len(deep["sha_status"]["missing"]),
               [str(DEEP_RAW / "SHA256SUMS")], "all listed files", "missing checksum targets")
    add_number(numbers, "deep", "elapsed_s", deep["elapsed_s"], [str(DEEP_RAW / "progress.log")],
               "final parallel run summary", "wall-clock seconds")
    add_number(numbers, "deep", "n_negative_units", int((deep["unit_effects"]["effect"] < 0).sum()),
               deep_sources, "15 confirmatory DGPs x 3 horizons x 2 models",
               "count of negative DGP-horizon-model effects")
    add_number(numbers, "deep", "n_positive_units", int((deep["unit_effects"]["effect"] > 0).sum()),
               deep_sources, "15 confirmatory DGPs x 3 horizons x 2 models",
               "count of positive DGP-horizon-model effects")
    add_number(numbers, "deep", "max_mase", float(deep["max_row"]["MASE"]), deep_sources,
               "successful finite MASE cells, no trimming", "maximum observed MASE")
    add_number(numbers, "deep", "n_mase_gt_10", len(deep["extreme_rows"]), deep_sources,
               "successful finite MASE cells", "count of MASE > 10")
    add_number(numbers, "deep", "n_units", len(deep["unit_effects"]), deep_sources,
               "15 confirmatory DGPs x 3 horizons x 2 models", "DGP-horizon-model effect count")
    add_number(numbers, "deep", "n_classes", len(deep["class_effects"]), deep_sources,
               "confirmatory DGP classes x 3 horizons x 2 models", "class-horizon-model effect count")
    add_number(numbers, "deep", "n_rank_rows", len(deep["rank_summary"]), deep_sources,
               "10 transforms x 3 horizons x 2 models", "transform ranking row count")
    add_number(numbers, "deep", "n_interactions", len(deep["interaction_summary"]), deep_sources,
               "10 transforms x 3 horizons", "model-interaction row count")
    add_number(numbers, "deep", "n_dgps", int(deep["unit_effects"]["dgp"].nunique()), deep_sources,
               "confirmatory DGP subset only", "DGP count")
    add_number(numbers, "deep", "n_replicates", int(deep["frame"]["rep"].nunique()), deep_sources,
               "main_deep_v1_r30 final run", "replication count")
    add_number(numbers, "deep", "n_transforms", int(deep["frame"]["transform"].nunique()), deep_sources,
               "main_deep_v1_r30 final run", "transform count")
    for row in deep["primary"].itertuples(index=False):
        key = f"{row.model}_h{int(row.horizon)}"
        for field in ("effect", "ci_low", "ci_high", "mcse", "p_BH"):
            add_number(numbers, "deep_primary", f"{key}_{field}", float(getattr(row, field)),
                       deep_sources,
                       "15 confirmatory DGPs; 30 replications per DGP; seed 20261128",
                       "DGP-stratified bootstrap effect" if field != "p_BH" else "BH-adjusted p-value")
    for row in deep["unit_effects"].itertuples(index=False):
        key = f"{row.model}_{row.dgp}_h{int(row.horizon)}"
        add_row_fields(
            "deep_unit_effects", key, row,
            {
                "effect": "mean mismatched delta minus mean matched delta",
                "ci_low": "2.5th percentile of DGP-stratified bootstrap effect",
                "ci_high": "97.5th percentile of DGP-stratified bootstrap effect",
                "mcse": "DGP-stratified bootstrap Monte Carlo standard error",
                "matched_win_rate": "share of matched-transform cells with delta < 0",
                "mismatched_win_rate": "share of mismatched-transform cells with delta < 0",
            },
            deep_sources,
            "15 confirmatory DGPs x 3 horizons x 2 models; 30 replications per DGP; 2,000 bootstrap draws",
        )
    for row in deep["class_effects"].itertuples(index=False):
        key = f"{row.model}_h{int(row.horizon)}_{row.cls}"
        add_row_fields(
            "deep_class_effects", key, row,
            {
                "effect": "mean mismatched delta minus mean matched delta within DGP class",
                "ci_low": "2.5th percentile of DGP-stratified bootstrap effect",
                "ci_high": "97.5th percentile of DGP-stratified bootstrap effect",
                "mcse": "DGP-stratified bootstrap Monte Carlo standard error",
                "p_BH": "Benjamini-Hochberg adjusted p-value across 54 class tests",
            },
            deep_sources,
            "confirmatory DGP classes with at least two DGP-level effect series; 30 replications per DGP; 10,000 bootstrap draws",
        )
    for row in deep["rank_summary"].itertuples(index=False):
        key = f"{row.model}_h{int(row.horizon)}_{row.transform}"
        add_row_fields(
            "deep_rank", key, row,
            {
                "mean_rank": "mean within-DGP-replication-horizon MASE rank; lower is better",
                "top1_share": "share of replication cells with the lowest MASE",
                "n_rep_ranked": "number of DGP-replication cells entering the ranking",
            },
            deep_sources,
            "successful deep cells; all 10 transforms and both models",
        )
    for row in deep["interaction_summary"].itertuples(index=False):
        key = f"h{int(row.horizon)}_{row.transform}"
        add_row_fields(
            "deep_interaction", key, row,
            {
                "mean_delta_mlp": "mean MASE change versus none for MLP",
                "mean_delta_gru": "mean MASE change versus none for GRU",
                "gru_minus_mlp": "paired GRU delta minus MLP delta",
                "n_rep": "number of paired DGP-replication cells",
            },
            deep_sources,
            "successful non-identity deep cells with both GRU and MLP present",
        )
    for row in deep["win_rates"].itertuples(index=False):
        name = f"{row.model}_h{int(row.horizon)}_{'matched' if row.matched else 'mismatched'}_win"
        add_number(numbers, "deep_win", name, float(row.win_rate), deep_sources,
                   "15 confirmatory DGPs; transform != none", "cell-level win rate against none")
    for row in deep["matched_dgp_counts"].itertuples(index=False):
        name = f"{row.model}_h{int(row.horizon)}_matched_better_dgp_count"
        add_number(numbers, "deep_matched_none", name, int(row.better), deep_sources,
                   "15 confirmatory DGPs; mean matched delta < 0", "DGP count")
    add_number(numbers, "deep", "n_common_negative_dgps", len(deep["common_negative_dgps"]),
               deep_sources, "DGP has a negative DGP-horizon effect for both models",
               "count of common negative DGPs")
    for index, dgp in enumerate(deep["common_negative_dgps"], start=1):
        add_number(numbers, "deep_common_negative_dgps", f"dgp_{index}", dgp,
                   deep_sources, "negative effect in both GRU and MLP",
                   "DGP identifier")

    for index, row in enumerate(classic["failures"].itertuples(index=False), start=1):
        key = f"classic_failure_{index:02d}"
        add_row_fields(
            "classic_failures", key, row,
            {
                "dgp": "failing DGP identifier", "transform": "failing transform identifier",
                "model": "failing model identifier", "horizon": "forecast horizon",
                "rep": "replication index", "status": "recorded failure status",
            },
            classic_sources, "not successful under the primary definition",
        )
    for index, row in enumerate(deep["failures"].itertuples(index=False), start=1):
        key = f"deep_failure_{index:02d}"
        add_row_fields(
            "deep_failures", key, row,
            {
                "dgp": "failing DGP identifier", "transform": "failing transform identifier",
                "model": "failing model identifier", "horizon": "forecast horizon",
                "rep": "replication index", "status": "recorded failure status",
                "failure_reason": "recorded reason for non-finite result",
            },
            deep_sources, "not successful under the primary definition",
        )
    audit_success = deep["audit"][deep["audit"]["success"]]
    for index, row in enumerate(deep["audit"].itertuples(index=False), start=1):
        key = f"deep_audit_{index:02d}"
        add_row_fields(
            "deep_audit", key, row,
            {
                "dgp": "audited DGP identifier", "transform": "audited transform identifier",
                "model": "audited model identifier", "horizon": "forecast horizon",
                "rep": "replication index", "status": "recorded status",
                "success": "primary success indicator after finite MASE/sMAPE check",
                "roundtrip_audit_error": "recorded round-trip audit condition",
            },
            deep_sources, "roundtrip_audit_error is non-null",
        )
    add_number(numbers, "deep_audit_summary", "n_successful_audit_anomalies",
               len(audit_success), deep_sources,
               "roundtrip audit anomaly and primary success", "count")
    add_number(numbers, "deep_audit_summary", "n_stationary_ar2_rep18",
               len(audit_success[(audit_success["dgp"] == "stationary_ar2")
                                 & (audit_success["rep"] == 18)]),
               deep_sources, "successful audit anomalies", "count")
    add_number(numbers, "deep_audit_summary", "n_near_unit_root_99_rep20",
               len(audit_success[(audit_success["dgp"] == "near_unit_root_99")
                                 & (audit_success["rep"] == 20)]),
               deep_sources, "successful audit anomalies", "count")
    add_number(numbers, "deep_audit_summary", "n_failed_audit_overlap",
               len(deep["audit"][~deep["audit"]["success"]]), deep_sources,
               "audit anomaly overlapping a failed primary cell", "count")
    add_number(numbers, "deep_failure_summary", "n_nonfinite_after_inverse_transform",
               int(deep["failures"]["failure_reason"].eq(
                   "nonfinite_after_inverse_transform").sum()),
               deep_sources, "failed cells", "count by failure reason")
    add_number(numbers, "corpus", "n_sources", len(corpus["frame"]), [corpus_source], "v2.1 frozen assignment", "row count")
    add_number(numbers, "corpus", "mechanism_application", corpus["mechanism_application"], [corpus_source], "family_v2 in F1/F2/F3/F2+F4", "count")
    add_number(numbers, "corpus", "evidence_auxiliary", corpus["evidence_auxiliary"], [corpus_source], "family_v2 == F4", "count")
    add_number(numbers, "corpus", "alignment", corpus["alignment"], [corpus_source], "family_v2 == F5", "count")
    add_number(numbers, "corpus", "mechanism_coordinates", corpus["mechanism_coordinates"], [corpus_source], "assigned mechanism coordinates only", "count")
    for group, counts in (("family", corpus["families"]), ("grade", corpus["grades"]), ("layer", corpus["layers"])):
        for key, value in counts.items():
            add_number(numbers, f"corpus_{group}", str(key), int(value), [corpus_source], f"{group} label in v2.1", "count")
    return numbers


def write_number_json(numbers: dict) -> None:
    (GENERATED / "experiment_numbers.json").write_text(
        json.dumps(numbers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def write_number_macros(classic: dict, deep: dict, corpus: dict) -> None:
    endpoint = classic["endpoint_point"]
    endpoint_ci = classic["endpoint_ci"]
    linear = classic["linear_point"]
    linear_ci = classic["linear_ci"]
    primary = deep["primary"].set_index(["model", "horizon"])
    lines = ["% Generated by scripts/build_experiment_assets.py. Do not edit by hand."]

    def macro(name: str, value: str) -> None:
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}")

    macro("ExpClassicCells", "81{,}000")
    macro("ExpClassicSuccess", "80{,}989")
    macro("ExpClassicFailures", "11")
    macro("ExpClassicMatchedWinPct", fmt(100 * endpoint["matched_win"], 2))
    macro("ExpClassicMismatchWinPct", fmt(100 * endpoint["mismatched_win_paper"], 2))
    macro("ExpClassicMismatchAuthorPct", fmt(100 * endpoint["mismatched_win_author"], 2))
    macro("ExpClassicMatchedWinLoPct", fmt(100 * endpoint_ci["matched_win"][0], 2))
    macro("ExpClassicMatchedWinHiPct", fmt(100 * endpoint_ci["matched_win"][1], 2))
    macro("ExpClassicMismatchWinLoPct", fmt(100 * endpoint_ci["mismatched_win_paper"][0], 2))
    macro("ExpClassicMismatchWinHiPct", fmt(100 * endpoint_ci["mismatched_win_paper"][1], 2))
    macro("ExpClassicMatchedMASE", fmt(endpoint["matched_mean_mase"], 3))
    macro("ExpClassicMismatchMASE", fmt(endpoint["mismatched_mean_mase_paper"], 3))
    macro("ExpClassicMASEGap", fmt(classic["mase_difference"], 3))
    macro("ExpClassicLinearDelta", fmt(linear["delta"], 3))
    macro("ExpClassicLinearDeltaLo", fmt(linear_ci["delta"][0], 3))
    macro("ExpClassicLinearDeltaHi", fmt(linear_ci["delta"][1], 3))
    macro("ExpDeepCells", "32{,}400")
    macro("ExpDeepSuccess", "32{,}395")
    macro("ExpDeepFailures", "5")
    macro("ExpDeepAudit", "24")
    macro("ExpDeepAuditSuccess", "23")
    macro("ExpDeepSuccessPct", "99.9846")
    macro("ExpDeepNegativeUnits", str(int((deep["unit_effects"]["effect"] < 0).sum())))
    macro("ExpDeepPositiveUnits", str(int((deep["unit_effects"]["effect"] > 0).sum())))
    macro("ExpDeepUnits", str(len(deep["unit_effects"])))
    macro("ExpDeepClasses", str(len(deep["class_effects"])))
    macro("ExpDeepRankRows", str(len(deep["rank_summary"])))
    macro("ExpDeepInteractions", str(len(deep["interaction_summary"])))
    macro("ExpDeepDGPs", str(int(deep["unit_effects"]["dgp"].nunique())))
    macro("ExpDeepReplicates", str(int(deep["frame"]["rep"].nunique())))
    macro("ExpDeepTransforms", str(int(deep["frame"]["transform"].nunique())))
    macro("ExpCorpusSources", str(len(corpus["frame"])))
    macro("ExpCorpusMechanism", str(corpus["mechanism_application"]))
    macro("ExpCorpusEvidence", str(corpus["evidence_auxiliary"]))
    macro("ExpCorpusAlignment", str(corpus["alignment"]))
    for (model, horizon), row in primary.iterrows():
        horizon_word = {4: "Four", 12: "Twelve", 24: "TwentyFour"}[int(horizon)]
        key = f"{model.upper()}H{horizon_word}"
        macro(f"Exp{key}Effect", fmt(row["effect"], 3))
        macro(f"Exp{key}Lo", fmt(row["ci_low"], 3))
        macro(f"Exp{key}Hi", fmt(row["ci_high"], 3))
    (GENERATED / "experiment_numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def tex_text(value: object) -> str:
    text = str(value)
    for old, new in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"),
                     ("_", r"\_"), ("{", r"\{"), ("}", r"\}")):
        text = text.replace(old, new)
    return text


def tex_num(value: float, digits: int = 3) -> str:
    return f"${value:.{digits}f}$"


def tex_ci(interval: tuple[float, float], digits: int = 3) -> str:
    return f"$[{interval[0]:.{digits}f},\\,{interval[1]:.{digits}f}]$"


def tex_model(model: str) -> str:
    return model.upper()


def write_tex(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_experiment_tables(classic: dict, deep: dict) -> None:
    endpoint = classic["endpoint_point"]
    endpoint_ci = classic["endpoint_ci"]
    selector = classic["selector_point"]
    selector_ci = classic["selector_ci"]
    linear = classic["linear_point"]
    linear_ci = classic["linear_ci"]

    selector_names = {
        "oos_validation": "Out-of-sample validation",
        "unit_root_rule": "Unit-root rule",
        "blanket_detrend": "Blanket detrending",
        "none": "No processing",
        "blanket_difference": "Blanket differencing",
    }
    rows = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\small",
        r"\setlength{\tabcolsep}{5pt}",
        r"\begin{tabular}{@{}p{0.48\linewidth}rr@{}}",
        r"\toprule",
        r"Quantity & Estimate & 95\% bootstrap CI \\",
        r"\midrule",
        r"\multicolumn{3}{@{}l}{\textit{Panel A. Primary endpoints and the pre-specified trend case}}\\",
        f"Matched transform vs none, win rate (\\%) & {tex_num(100 * endpoint['matched_win'], 2)} & {tex_ci(tuple(100 * x for x in endpoint_ci['matched_win']), 2)} \\\\",
        f"Mismatched transform vs none, including none, win rate (\\%) & {tex_num(100 * endpoint['mismatched_win_paper'], 2)} & {tex_ci(tuple(100 * x for x in endpoint_ci['mismatched_win_paper']), 2)} \\\\",
        f"Mismatched transform vs none, excluding none, win rate (\\%) & {tex_num(100 * endpoint['mismatched_win_author'], 2)} & {tex_ci(tuple(100 * x for x in endpoint_ci['mismatched_win_author']), 2)} \\\\",
        f"Mean MASE, matched transforms & {tex_num(endpoint['matched_mean_mase'])} & {tex_ci(endpoint_ci['matched_mean_mase'])} \\\\",
        f"Mean MASE, mismatched transforms including none & {tex_num(endpoint['mismatched_mean_mase_paper'])} & {tex_ci(endpoint_ci['mismatched_mean_mase_paper'])} \\\\",
        f"Mismatched minus matched MASE & {tex_num(classic['mase_difference'])} & -- \\\\",
        f"Linear trend: mean MASE without processing & {tex_num(linear['none'])} & {tex_ci(linear_ci['none'])} \\\\",
        f"Linear trend: mean MASE with differencing & {tex_num(linear['difference'])} & {tex_ci(linear_ci['difference'])} \\\\",
        f"Linear trend: differencing minus none & {tex_num(linear['delta'])} & {tex_ci(linear_ci['delta'])} \\\\",
        r"\midrule",
        r"\multicolumn{3}{@{}l}{\textit{Panel B. Descriptive regret of five candidate selection rules}}\\",
    ]
    for method in SELECTOR_ORDER:
        rows.append(
            f"{selector_names[method]} & {tex_num(selector[method], 4)} & {tex_ci(selector_ci[method], 4)} \\\\"
        )
    rows.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\caption{Classical-model track: primary endpoints and descriptive selector regret. Win rates compare each non-identity transform with the same cell's no-processing forecast. The paper-facing mismatched definition includes the identity comparison, whereas the author-facing alternative excludes it; the two definitions are not interchangeable. Regret is the mean MASE above the ex-post best transform in each DGP--replication--horizon row. It is a within-study selection diagnostic, not a decision utility. Intervals are percentile intervals from 2{,}000 replication bootstraps.}",
        r"\label{tab:classic-summary}",
        r"\end{table}",
    ])
    write_tex(GENERATED / "classic_summary_table.tex", rows)

    primary = deep["primary"].sort_values(["model", "horizon"])
    rows = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\small",
        r"\begin{tabular}{@{}llrrrr@{}}",
        r"\toprule",
        r"Model & Horizon & Effect & 95\% CI & MCSE & $p_{\mathrm{BH}}$ \\",
        r"\midrule",
    ]
    for row in primary.itertuples(index=False):
        rows.append(
            f"{tex_model(row.model)} & {int(row.horizon)} & {tex_num(row.effect)} & "
            f"{tex_ci((row.ci_low, row.ci_high))} & {tex_num(row.mcse)} & {fmt_p(row.p_BH)} \\\\"
        )
    rows.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\caption{Deep-model track: the six pre-specified confirmatory effects. The effect is $\mathrm{mean}(\Delta_{\mathrm{mismatched}})-\mathrm{mean}(\Delta_{\mathrm{matched}})$, where $\Delta=\mathrm{MASE}_{\mathrm{transform}}-\mathrm{MASE}_{\mathrm{none}}$. A positive value therefore favours matched over mismatched transformation. The estimand is the equal-weight mean over the 15 confirmatory DGPs, with the DGP as the resampling unit; 10{,}000 bootstrap draws were used. The six-effect family uses Benjamini--Hochberg adjustment.}",
        r"\label{tab:deep-confirmatory}",
        r"\end{table}",
    ])
    write_tex(GENERATED / "deep_confirmatory_table.tex", rows)

    master = [
        "% Generated table master. Include individual tables selectively in the manuscript.",
        r"\input{generated/classic_summary_table.tex}",
        r"\input{generated/deep_confirmatory_table.tex}",
        r"\input{generated/deep_unit_effects_table.tex}",
        r"\input{generated/deep_class_effects_table.tex}",
        r"\input{generated/deep_rank_table.tex}",
        r"\input{generated/deep_interaction_table.tex}",
        r"\input{generated/classic_failures_table.tex}",
        r"\input{generated/deep_failures_table.tex}",
        r"\input{generated/deep_audit_table.tex}",
    ]
    write_tex(GENERATED / "experiment_tables.tex", master)


def longtable_start(columns: str, caption: str, label: str) -> list[str]:
    return [
        r"\begingroup",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{3pt}",
        f"\\begin{{longtable}}{{{columns}}}",
        f"\\caption{{{caption}}}\\label{{{label}}}\\\\"
        r"\toprule",
    ]


def write_supplement_tables(deep: dict) -> None:
    units = deep["unit_effects"].sort_values(["model", "dgp", "horizon"])
    rows = longtable_start(
        r"@{}llrrrrrr@{}",
        r"Complete deep-model DGP--horizon effects for the 15 confirmatory DGPs. The effect uses the same definition as Table~\ref{tab:deep-confirmatory}; win rates compare transform with none within the same cell. All rows use 30 replications per DGP.",
        "tab:deep-unit-effects",
    )
    rows.extend([
        r"Model & DGP & $h$ & Effect & 95\% CI & MCSE & Matched win & Mismatched win \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Model & DGP & $h$ & Effect & 95\% CI & MCSE & Matched win & Mismatched win \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in units.itertuples(index=False):
        rows.append(
            f"{tex_model(row.model)} & {tex_escape_key(row.dgp)} & {int(row.horizon)} & "
            f"{tex_num(row.effect)} & {tex_ci((row.ci_low, row.ci_high))} & {tex_num(row.mcse)} & "
            f"{tex_num(100 * row.matched_win_rate, 2)} & {tex_num(100 * row.mismatched_win_rate, 2)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_unit_effects_table.tex", rows)

    classes = deep["class_effects"].sort_values(["model", "horizon", "cls"])
    rows = longtable_start(
        r"@{}lllrrrr@{}",
        r"Deep-model effects by generating-process class. Classes with fewer than two replicate-level effects are not bootstrapped and therefore do not enter the 54-row class table.",
        "tab:deep-class-effects",
    )
    rows.extend([
        r"Model & $h$ & Class & Effect & 95\% CI & MCSE & $p_{\mathrm{BH}}$ \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Model & $h$ & Class & Effect & 95\% CI & MCSE & $p_{\mathrm{BH}}$ \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in classes.itertuples(index=False):
        rows.append(
            f"{tex_model(row.model)} & {int(row.horizon)} & {tex_escape_key(row.cls)} & "
            f"{tex_num(row.effect)} & {tex_ci((row.ci_low, row.ci_high))} & {tex_num(row.mcse)} & {fmt_p(row.p_BH)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_class_effects_table.tex", rows)

    ranks = deep["rank_summary"].sort_values(["model", "horizon", "mean_rank", "transform"])
    rows = longtable_start(
        r"@{}lllrr@{}",
        r"Within-cell transform rankings in the deep-model track. Mean rank is computed over 30 replications for each model, horizon and transform; lower is better. Top-one share is the fraction of replications in which the transform had the lowest MASE within its DGP and horizon.",
        "tab:deep-rank",
    )
    rows.extend([
        r"Model & $h$ & Transform & Mean rank & Top-one share (\%) \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Model & $h$ & Transform & Mean rank & Top-one share (\%) \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in ranks.itertuples(index=False):
        rows.append(
            f"{tex_model(row.model)} & {int(row.horizon)} & {tex_escape_key(row.transform)} & "
            f"{tex_num(row.mean_rank, 3)} & {tex_num(100 * row.top1_share, 2)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_rank_table.tex", rows)

    interactions = deep["interaction_summary"].sort_values(["horizon", "transform"])
    rows = longtable_start(
        r"@{}llrrr@{}",
        r"Model interaction by horizon and transform. Entries are mean change in MASE relative to none. A negative GRU-minus-MLP value means that the GRU delta was lower than the MLP delta in the paired cells. This is a descriptive model contrast, not a capacity intervention.",
        "tab:deep-interaction",
    )
    rows.extend([
        r"$h$ & Transform & MLP $\Delta$ & GRU $\Delta$ & GRU $-$ MLP \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"$h$ & Transform & MLP $\Delta$ & GRU $\Delta$ & GRU $-$ MLP \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in interactions.itertuples(index=False):
        rows.append(
            f"{int(row.horizon)} & {tex_escape_key(row.transform)} & {tex_num(row.mean_delta_mlp)} & "
            f"{tex_num(row.mean_delta_gru)} & {tex_num(row.gru_minus_mlp)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_interaction_table.tex", rows)

    failures = deep["failures"]
    rows = longtable_start(
        r"@{}llllll@{}",
        r"All five unsuccessful deep-model cells under the primary success definition. Each failed after an inverse transform returned a non-finite forecast. These cells are not imputed or silently omitted.",
        "tab:deep-failures",
    )
    rows.extend([
        r"DGP & Transform & Model & $h$ & Rep. & Status / reason \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"DGP & Transform & Model & $h$ & Rep. & Status / reason \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in failures.itertuples(index=False):
        rows.append(
            f"{tex_escape_key(row.dgp)} & {tex_escape_key(row.transform)} & {tex_model(row.model)} & "
            f"{int(row.horizon)} & {int(row.rep)} & {tex_escape_key(row.status)}; {tex_escape_key(row.failure_reason)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_failures_table.tex", rows)

    audit = deep["audit"][deep["audit"]["success"]].copy()
    rows = longtable_start(
        r"@{}llllllp{0.20\linewidth}@{}",
        r"The 23 cells with a non-finite round-trip audit error but finite forecasts and finite MASE/sMAPE. They remain successful under the primary definition. One additional audit anomaly is already listed among the five failed cells, so the audit total is 24 rather than 23.",
        "tab:deep-audit",
    )
    rows.extend([
        r"DGP & Transform & Model & $h$ & Rep. & Status & Audit condition \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"DGP & Transform & Model & $h$ & Rep. & Status & Audit condition \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in audit.itertuples(index=False):
        rows.append(
            f"{tex_escape_key(row.dgp)} & {tex_escape_key(row.transform)} & {tex_model(row.model)} & "
            f"{int(row.horizon)} & {int(row.rep)} & {tex_escape_key(row.status)} & "
            f"{tex_escape_key(row.roundtrip_audit_error)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    write_tex(GENERATED / "deep_audit_table.tex", rows)

    classic_failures = classic_failure_table_rows()
    write_tex(GENERATED / "classic_failures_table.tex", classic_failures)


def classic_failure_table_rows() -> list[str]:
    frame, _ = load_csv_parts(
        str(CLASSIC_RAW / "replication_log_rep*.csv"), "classic-failure-table"
    )
    failures = frame[~mark_success(frame)["success"]].copy()
    failures = failures.sort_values(["dgp", "transform", "model", "horizon", "rep"])
    rows = longtable_start(
        r"@{}llllll@{}",
        r"All eleven unsuccessful classical-model cells. Ten are non-finite forecasts and one is a model-fit failure. No cell is imputed or omitted.",
        "tab:classic-failures",
    )
    rows.extend([
        r"DGP & Transform & Model & $h$ & Rep. & Status \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"DGP & Transform & Model & $h$ & Rep. & Status \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
    ])
    for row in failures.itertuples(index=False):
        rows.append(
            f"{tex_escape_key(row.dgp)} & {tex_escape_key(row.transform)} & {tex_model(row.model)} & "
            f"{int(row.horizon)} & {int(row.rep)} & {tex_escape_key(row.status)} \\\\"
        )
    rows.extend([r"\end{longtable}", r"\endgroup"])
    return rows


def write_effect_figure(deep: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    units = deep["unit_effects"]
    models = ["gru", "mlp"]
    matrices = []
    for model in models:
        pivot = units[units["model"] == model].pivot(
            index="dgp", columns="horizon", values="effect"
        ).reindex(index=CONFIRMATORY_DGPS, columns=[4, 12, 24])
        check(pivot.notna().all().all(), f"missing effect cells in figure for {model}")
        matrices.append(pivot.to_numpy(float))

    vmax = max(float(np.nanmax(np.abs(matrix))) for matrix in matrices)
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 8.2), sharey=True, constrained_layout=True)
    image = None
    for ax, model, matrix in zip(axes, models, matrices):
        image = ax.imshow(matrix, cmap="PuOr", vmin=-vmax, vmax=vmax, aspect="auto")
        ax.set_xticks([0, 1, 2], labels=["$h=4$", "$h=12$", "$h=24$"])
        ax.set_yticks(
            range(len(CONFIRMATORY_DGPS)),
            labels=[name.replace("_", " ") for name in CONFIRMATORY_DGPS],
        )
        ax.set_title(tex_model(model), fontweight="bold")
        ax.set_xlabel("Forecast horizon")
        ax.tick_params(axis="both", labelsize=9)
        for row_index, col_index in np.argwhere(matrix < 0):
            ax.add_patch(Rectangle(
                (col_index - 0.5, row_index - 0.5), 1, 1,
                fill=False, edgecolor="black", linewidth=1.0, hatch="///",
            ))
        for row_index in range(matrix.shape[0]):
            for col_index in range(matrix.shape[1]):
                value = matrix[row_index, col_index]
                ax.text(
                    col_index, row_index, f"{value:.2f}", ha="center", va="center",
                    fontsize=8, color="black",
                    bbox={"boxstyle": "round,pad=0.12", "facecolor": "white",
                          "alpha": 0.55, "edgecolor": "none"},
                )
        ax.set_xticks(np.arange(-0.5, 3, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, len(CONFIRMATORY_DGPS), 1), minor=True)
        ax.grid(which="minor", color="white", linewidth=0.8)
        ax.tick_params(which="minor", bottom=False, left=False)
    axes[0].set_ylabel("Confirmatory data-generating process")
    colorbar = fig.colorbar(image, ax=axes, shrink=0.82, pad=0.02)
    colorbar.set_label(r"Effect: mismatched $\Delta$ minus matched $\Delta$")
    fig.suptitle(
        "Transformation-DGP matching effects by model, DGP and horizon",
        fontsize=13, fontweight="bold",
    )
    fig.savefig(FIGURES / "experiment_dgp_horizon_effects.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / "experiment_dgp_horizon_effects.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    GENERATED.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    print("Recomputing classical track ...", flush=True)
    classic = analyze_classic()
    print("Recomputing anchor sensitivity ...", flush=True)
    anchor = analyze_anchor_sensitivity()
    print("Verifying and recomputing deep track ...", flush=True)
    deep = analyze_deep()
    print("Recounting frozen corpus ...", flush=True)
    corpus = analyze_corpus()

    write_experiment_tables(classic, deep)
    write_supplement_tables(deep)
    write_effect_figure(deep)
    write_supplementary_a_rows(corpus)
    numbers = build_number_store(classic, anchor, deep, corpus)
    write_number_json(numbers)
    write_number_macros(classic, deep, corpus)
    print(
        f"Wrote assets: classic={len(classic['ok'])}/{len(classic['frame'])}, "
        f"deep={len(deep['ok'])}/{len(deep['frame'])}, corpus={len(corpus['frame'])}",
        flush=True,
    )


if __name__ == "__main__":
    main()
