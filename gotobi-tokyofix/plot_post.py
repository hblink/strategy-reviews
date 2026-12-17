#!/usr/bin/env python3
"""Render the single chart used for the Reddit post.

Reads the cost ladder from record.json and draws mean pips per trade against round-trip
cost, with the breakeven marked. The point of the figure is that the line crosses zero at
1.64 pips, which is inside the range a retail account actually pays.

Usage: python3 plot_post.py [record.json] [out.png]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK = "#1c1a17"
MUTED = "#6b655c"
PAPER = "#f7f4ee"
TEAL = "#0d6b5c"
RED = "#a8402c"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": "#1c1a1733",
    }
)


def main() -> int:
    rec_path = Path(sys.argv[1] if len(sys.argv) > 1 else "record.json")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "gotobi-cost-ladder.png")
    rec = json.loads(rec_path.read_text())

    cs = rec["cost_sensitivity"]
    xs = [float(x) for x in cs["cost_pips"]]
    ys = [float(y) for y in cs["mean_pips"]]
    breakeven = rec["faithful_10y"]["breakeven_cost_pips"]

    fig, ax = plt.subplots(figsize=(8.4, 5.4), dpi=200)
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)

    # zero band and shading
    ax.axhspan(0, 2.0, color=TEAL, alpha=0.05, zorder=0)
    ax.axhspan(-2.0, 0, color=RED, alpha=0.05, zorder=0)
    ax.axhline(0, color=INK, lw=1.0, zorder=2)
    ax.axvline(breakeven, color=RED, lw=1.4, ls=(0, (4, 3)), zorder=2)

    ax.plot(xs, ys, color=INK, lw=2.0, zorder=3, solid_capstyle="round")
    for x, y in zip(xs, ys):
        ax.plot(x, y, "o", ms=7, mfc=PAPER, mec=TEAL if y >= 0 else RED, mew=2.0, zorder=4)

    # point labels, alternating sides so nothing collides
    offsets = {0.0: (10, 10), 0.5: (10, 10), 1.0: (10, 10), 1.5: (-12, -20), 2.0: (10, 8), 3.0: (-12, 14)}
    for x, y in zip(xs, ys):
        dx, dy = offsets.get(x, (10, 10))
        ax.annotate(
            f"{y:+.2f}".replace("-", "\u2212"),
            (x, y),
            textcoords="offset points",
            xytext=(dx, dy),
            ha="left" if dx > 0 else "right",
            fontsize=9.5,
            color=TEAL if y >= 0 else RED,
            fontweight="bold",
        )

    ax.annotate(
        f"breakeven\n{breakeven:.2f} pips",
        xy=(breakeven, 0),
        xytext=(breakeven + 0.06, 1.28),
        fontsize=9.5,
        color=RED,
        ha="left",
        va="center",
        fontweight="bold",
    )
    ax.annotate(
        "raw ECN, ~1.0",
        xy=(1.0, ys[xs.index(1.0)]),
        xytext=(0.42, -0.95),
        fontsize=9,
        color=MUTED,
        arrowprops=dict(arrowstyle="-", color="#1c1a1744", lw=0.9, shrinkA=0, shrinkB=4),
    )
    ax.annotate(
        "retail, ~2.0",
        xy=(2.0, ys[xs.index(2.0)]),
        xytext=(2.18, -1.12),
        fontsize=9,
        color=MUTED,
        arrowprops=dict(arrowstyle="-", color="#1c1a1744", lw=0.9, shrinkA=0, shrinkB=4),
    )

    ax.set_xlim(-0.05, 3.25)
    ax.set_ylim(-1.75, 1.95)
    ax.set_xlabel("round-trip cost, pips", fontsize=10, labelpad=8)
    ax.set_ylabel("mean pips per trade", fontsize=10, labelpad=8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.1f}".replace("-", "\u2212")))
    ax.grid(axis="y", color="#1c1a1712", lw=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, labelsize=9.5)

    fig.text(0.055, 0.945, "The edge is real. The round trip is bigger.", fontsize=17, fontweight="bold", color=INK)
    fig.text(
        0.055,
        0.895,
        "Short USDJPY at the Tokyo fix, 558 trades, 2017\u20132026. Gross mean +1.64 pips, t = 3.06.",
        fontsize=10.5,
        color=MUTED,
    )
    fig.text(
        0.945,
        0.035,
        "github.com/hblink/strategy-reviews",
        fontsize=8.5,
        color=MUTED,
        ha="right",
    )

    fig.subplots_adjust(left=0.095, right=0.965, top=0.80, bottom=0.135)
    fig.savefig(out, facecolor=PAPER)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
