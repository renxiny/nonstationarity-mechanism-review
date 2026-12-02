# -*- coding: utf-8 -*-
"""Build Figure 1 from frozen local JSON records.

This script is intentionally separate from the legacy ``scripts/r21_figs_svg.py``.
It reads all displayed counts from data/r21/*.json, validates the 43/20 subset
relation, and writes PDF, SVG and PNG outputs into ASOC_reframe/figures.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "r21"
OUT = ROOT / "ASOC_reframe" / "figures"
REPORT = ROOT / "corpus_audit" / "reports" / "figure1_rebuild_report.json"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "mathtext.fontset": "dejavuserif",
    "font.size": 7.4,
    "axes.labelsize": 7.4,
    "xtick.labelsize": 7.0,
    "ytick.labelsize": 7.0,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
    "axes.linewidth": 0.6,
    "lines.linewidth": 0.9,
})

DARK = "#264653"
TEAL = "#2a9d8f"
RED = "#c1121f"
GREY = "#555555"
DEEP_COLORS = {
    "NTT": "#c1121f",
    "DishTS": "#e76f51",
    "FAN": "#8e7dbe",
    "SAN": "#6d597a",
}
SIGNAL = ["EMD", "VMD", "CEEMDAN"]
DEEP = ["NTT", "DishTS", "FAN", "SAN"]


def load_json(name: str) -> dict:
    with (DATA / name).open(encoding="utf-8-sig") as fh:
        return json.load(fh)


def ribbon(ax, x0, x1, y0a, y0b, y1a, y1b, color):
    """Draw a smooth ribbon, preserving the input and output vertical extents."""
    xm0 = x0 + 0.42 * (x1 - x0)
    xm1 = x0 + 0.58 * (x1 - x0)
    verts = [
        (x0, y0a), (xm0, y0a), (xm1, y1a), (x1, y1a),
        (x1, y1b), (xm1, y1b), (xm0, y0b), (x0, y0b), (x0, y0a),
    ]
    codes = [
        MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
        MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
        MplPath.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=color,
                           edgecolor="none", alpha=0.27, zorder=1))


def main() -> None:
    pools = load_json("pool_summary.json")
    basic = load_json("citation_basic.json")
    strat = load_json("citation_stratified.json")

    universe = int(basic["universe"])
    n_deep = int(basic["N_deep"])
    n_signal = int(basic["N_signal"])
    x_obs = int(basic["X"])
    per_pair = {k: int(v) for k, v in basic["per_pair"].items()}

    cs = next(
        layer for layer in strat["analyses"][0]["layers"]
        if layer["name"] == "Computer Science"
    )
    cs_deep = int(cs["deep"])
    cs_signal = int(cs["signal"])
    cs_x = int(cs["X"])
    snapshot = str(strat["snapshot"])

    for key in SIGNAL + DEEP:
        assert int(pools[key]["n_unique_citing_works"]) > 0
    assert x_obs == 43
    assert cs_x == 20 and cs_x <= x_obs
    assert cs_deep == 1111 and cs_signal == 3740
    assert abs(cs_deep / n_deep - 0.0) > 0

    out = OUT
    out.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=(5.51, 3.15))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.63, 1.0], wspace=0.04,
        left=0.015, right=0.992, top=0.90, bottom=0.055,
    )
    ax = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")

    # Node heights are log-scaled cited-by counts within each side.
    top, bottom, gap = 0.82, 0.08, 0.045
    def node_heights(names):
        weights = [__import__("math").log10(max(1, int(pools[n]["n_unique_citing_works"])))
                   for n in names]
        avail = top - bottom - gap * (len(names) - 1)
        return [avail * w / sum(weights) for w in weights]

    lh = node_heights(SIGNAL)
    rh = node_heights(DEEP)
    lys, rys = [], []
    y = top
    for h in lh:
        y -= h
        lys.append(y)
        y -= gap
    y = top
    for h in rh:
        y -= h
        rys.append(y)
        y -= gap

    edges = []
    for di, d in enumerate(DEEP):
        for si, s in enumerate(SIGNAL):
            w = per_pair.get(f"{d}|{s}", 0)
            if w > 0:
                edges.append((si, di, w))

    src_den = [sum(w for si, _, w in edges if si == i) for i in range(len(SIGNAL))]
    dst_den = [sum(w for _, di, w in edges if di == i) for i in range(len(DEEP))]
    src_cursor = list(lys)
    dst_cursor = list(rys)
    # Put the largest flows first to keep small ribbons legible.
    for si, di, w in sorted(edges, key=lambda e: -e[2]):
        h0 = lh[si] * (__import__("math").log1p(w) / sum(
            __import__("math").log1p(e[2]) for e in edges if e[0] == si
        ))
        h1 = rh[di] * (__import__("math").log1p(w) / sum(
            __import__("math").log1p(e[2]) for e in edges if e[1] == di
        ))
        ribbon(ax, 0.125, 0.675, src_cursor[si], src_cursor[si] + h0,
               dst_cursor[di], dst_cursor[di] + h1, DEEP_COLORS[DEEP[di]])
        src_cursor[si] += h0
        dst_cursor[di] += h1

    for n, yy, h in zip(SIGNAL, lys, lh):
        ax.add_patch(Rectangle((0.075, yy), 0.05, h, color=TEAL, lw=0, zorder=3))
        ax.text(0.063, yy + h / 2,
                f"{n}\n{int(pools[n]['n_unique_citing_works']):,}",
                ha="right", va="center", fontsize=7.4, color=DARK,
                linespacing=1.05, zorder=4)
    for n, yy, h in zip(DEEP, rys, rh):
        ax.add_patch(Rectangle((0.675, yy), 0.05, h,
                               color=DEEP_COLORS[n], lw=0, zorder=3))
        label = "Dish-TS" if n == "DishTS" else n
        ax.text(0.737, yy + h / 2,
                f"{label}\n{int(pools[n]['n_unique_citing_works']):,}",
                ha="left", va="center", fontsize=7.4, color=DARK,
                linespacing=1.05, zorder=4)

    ax.text(0.075, 0.96, "Signal side", ha="left", va="top",
            fontsize=7.8, color=TEAL, fontweight="bold")
    ax.text(0.725, 0.96, "Deep side", ha="right", va="top",
            fontsize=7.8, color=RED, fontweight="bold")
    ax.text(0.50, 0.01, "Ribbon width follows the recorded pairwise cross-citations",
            ha="center", va="bottom", fontsize=7.0, color=GREY, style="italic")

    ax2.text(0.02, 0.96, "Cross-lineage counts", ha="left", va="top",
             fontsize=7.9, color=DARK, fontweight="bold")
    ax2.text(0.02, 0.825, "43 papers cite both lineages", ha="left", va="top",
             fontsize=7.8, color=DARK, fontweight="bold")
    ax2.text(0.02, 0.715,
             "20 of the 43 are in Computer Science",
             ha="left", va="top", fontsize=7.3, color=DARK)
    ax2.text(0.02, 0.625,
             "20 / 1,111 = 1.80%  (deep pool)",
             ha="left", va="top", fontsize=7.1, color=DARK)
    ax2.text(0.02, 0.545,
             "20 / 3,740 = 0.53%  (signal pool)",
             ha="left", va="top", fontsize=7.1, color=DARK)
    ax2.plot([0.02, 0.98], [0.475, 0.475], color="#bbbbbb", lw=0.6)
    ax2.text(0.02, 0.415, "All values are descriptive counts or proportions.",
             ha="left", va="top", fontsize=7.2, color=GREY)
    ax2.text(0.02, 0.335, "No hypothesis test is reported.",
             ha="left", va="top", fontsize=7.2, color=GREY)
    ax2.text(0.02, 0.055,
             f"OpenAlex snapshot {snapshot}\nDescriptive; not a research-gap test",
             ha="left", va="bottom", fontsize=7.0, color=GREY, linespacing=1.25)

    stem = out / "figure1_en"
    fig.savefig(stem.with_suffix(".pdf"), format="pdf",
                bbox_inches="tight", pad_inches=0.025)
    fig.savefig(stem.with_suffix(".svg"), format="svg",
                bbox_inches="tight", pad_inches=0.025)
    fig.savefig(stem.with_suffix(".png"), format="png", dpi=300,
                bbox_inches="tight", pad_inches=0.025)
    plt.close(fig)

    report = {
        "status": "rebuilt_from_frozen_json",
        "source_files": [
            "data/r21/pool_summary.json",
            "data/r21/citation_basic.json",
            "data/r21/citation_stratified.json",
        ],
        "snapshot": snapshot,
        "universe": universe,
        "deep_pool": n_deep,
        "signal_pool": n_signal,
        "cross_lineage": x_obs,
        "computer_science": {
            "deep_pool": cs_deep,
            "signal_pool": cs_signal,
            "cross_lineage": cs_x,
            "deep_rate": cs_x / cs_deep,
            "signal_rate": cs_x / cs_signal,
            "shared_numerator_statement": "20 of the 43 cross-lineage papers; the same 20-paper subset is used in both descriptive proportions",
        },
        "analysis_path": "B",
        "inference": "Descriptive counts and proportions only; no hypothesis test.",
        "node_counts": {
            n: int(pools[n]["n_unique_citing_works"]) for n in SIGNAL + DEEP
        },
        "outputs": [
            "ASOC_reframe/figures/figure1_en.pdf",
            "ASOC_reframe/figures/figure1_en.svg",
            "ASOC_reframe/figures/figure1_en.png",
        ],
        "minimum_font_size_pt": 7.0,
        "font_family": "DejaVu Serif",
        "note": "Node heights use anchor-level cited-by counts on a log scale; they are not union-pool sizes.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

