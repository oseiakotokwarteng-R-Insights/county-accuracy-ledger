"""Draws the first result: how far first-published county population estimates landed from the final number.

Reads data/results/population_first_vs_later.csv and writes docs/first_result.png.
Run with:  python scripts/make_first_result_chart.py
"""

from __future__ import annotations

import csv
import random
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "results" / "population_first_vs_later.csv"
OUT = ROOT / "docs" / "first_result.png"

GROUPS = ["under 50,000", "50,000 to 249,999", "250,000 to 999,999", "1,000,000 or more"]
SURFACE, INK, INK2, GRID, AXIS, BLUE = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"


def main() -> None:
    with open(SOURCE, encoding="utf-8") as f:
        rows = [{**r, "error_pct": float(r["error_pct"])} for r in csv.DictReader(f)]

    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    rng = random.Random(7)  # fixed, so the picture is the same every time

    n = len(GROUPS)
    spot: dict[str, dict[float, float]] = {}
    for i, group in enumerate(GROUPS):
        y = n - 1 - i
        errors = [r["error_pct"] for r in rows if r["size_group"] == group]
        heights = [y + rng.uniform(-0.22, 0.22) for _ in errors]
        spot[group] = dict(zip(errors, heights))
        counties = len({r["fips"] for r in rows if r["size_group"] == group})
        ax.scatter(
            errors, heights,
            s=26, color=BLUE, alpha=0.55, edgecolors=SURFACE, linewidths=0.6, zorder=3,
        )
        typical = statistics.median(abs(e) for e in errors)
        worst = max(errors, key=abs)
        ax.text(
            11.2, y + 0.12, f"typical miss {typical:.1f}%", ha="left", va="center", color=INK, fontsize=10.5,
            fontweight="bold",
        )
        ax.text(
            11.2, y - 0.17, f"worst {abs(worst):.1f}%  ({counties} counties)", ha="left", va="center", color=INK2,
            fontsize=9.5,
        )

    worst_row = max(rows, key=lambda r: abs(r["error_pct"]))
    ax.annotate(
        f"{worst_row['county']} County, {worst_row['year']}",
        xy=(worst_row["error_pct"], spot[worst_row["size_group"]][worst_row["error_pct"]]),
        xytext=(worst_row["error_pct"] + 1.2, n - 1 + 0.42),
        color=INK, fontsize=9.5, ha="left", va="center",
        arrowprops={"arrowstyle": "-", "color": INK2, "linewidth": 0.8},
    )

    ax.axvline(0, color=AXIS, linewidth=1.2, zorder=2)
    ax.set_xlim(-25, 21)
    ax.set_ylim(-0.6, n - 0.35)
    ax.set_yticks(range(n))
    ax.set_yticklabels(GROUPS[::-1], color=INK, fontsize=10.5)
    ax.set_xticks([-20, -10, 0, 10])
    ax.set_xticklabels(["-20%", "-10%", "0", "+10%"], color=INK2, fontsize=10)
    ax.set_xlabel("First-published estimate compared with the final number  (negative = estimate was too low)",
                  color=INK2, fontsize=10, labelpad=8)
    ax.tick_params(length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)

    fig.text(0.015, 0.955, "The biggest misses are in the smallest counties", color=INK, fontsize=15,
             fontweight="bold", ha="left", va="center")
    fig.text(0.015, 0.905,
             "Each dot is one county in one year, 2011 to 2019. 58 counties, 522 numbers, grouped by 2010 Census size.",
             color=INK2, fontsize=10.5, ha="left", va="center")
    fig.text(0.015, 0.02,
             "Source: Census Bureau county estimates (first published, Vintages 2011-2019) and final 2010-2020 estimates "
             "for July 1. County Accuracy Ledger, first result.",
             color=INK2, fontsize=8.5, ha="left")

    fig.subplots_adjust(left=0.19, right=0.985, top=0.82, bottom=0.16)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=SURFACE)
    print("saved", OUT)


if __name__ == "__main__":
    main()
