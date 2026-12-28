"""Redraw the record figure for a dual-clock study from its JSON record.

Usage:
    python code/make_figures.py record-gc-f-1h.json record-gc-f-1h.png

The left panel shows the four cell means, signed by each bar's own direction.
The right panel shows the interaction (both clocks minus the sum of the parts)
with its 95% circular-block bootstrap interval. Both panels are drawn from the
numbers already stored in the record, so the figure cannot drift from the text.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK = "#1d2433"
MUTED = "#5c6773"
GRID = "#e3e6ea"
FILL = {"both": "#c2410c", "first_only": "#b45309",
        "second_only": "#3b5bdb", "neither": "#8b95a1"}
LABEL = {"both": "both", "first_only": "trend only",
         "second_only": "volatility only", "neither": "neither"}


def draw(record_path: Path, out_path: Path) -> None:
    rec = json.loads(record_path.read_text())
    head = rec["results"]["headline"]
    counts = head["cells"]
    means = head["cell_means_bps"]
    value, (lo, hi) = head["value"], head["ci"]
    bars = rec["data"]["bars"]
    topic = rec["topic"].split(":", 1)[0]
    symbol, interval = rec["data"]["symbol"], rec["data"]["interval"]

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16.5, 7.2), dpi=100,
                                 gridspec_kw={"width_ratios": [1.25, 1]})
    fig.patch.set_facecolor("white")

    order = ["both", "first_only", "second_only", "neither"]
    xs = range(len(order))
    heights = [means[k] for k in order]
    ax.bar(xs, heights, color=[FILL[k] for k in order], width=0.62, zorder=3)
    for x, k in zip(xs, order):
        ax.text(x, means[k] + 0.55, f"{means[k]:+.1f} bps", ha="center",
                fontsize=13, color=INK)
        ax.text(x, means[k] + 1.9, f"n={counts[k]:,}", ha="center",
                fontsize=10.5, color=MUTED)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([LABEL[k] for k in order], fontsize=12, color=INK)
    ax.set_ylabel("signed forward return (bps)", fontsize=12, color=INK)
    ax.set_title("Cell means, signed by each bar's own direction",
                 fontsize=15, color=INK, loc="left")
    ax.set_ylim(0, max(heights) * 1.22)
    ax.grid(axis="y", color=GRID, zorder=0)
    ax.axhline(0, color=INK, lw=1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED)

    bx.axvline(0, color=INK, lw=1, zorder=2)
    bx.errorbar([value], [0], xerr=[[value - lo], [hi - value]], fmt="o",
                color=INK, ecolor=INK, capsize=4, ms=7, zorder=3)
    bx.text(value, 0.22, f"{value:+.1f} bps", ha="center", fontsize=13, color=INK)
    bx.text(value, -0.28, f"[{lo:+.1f}, {hi:+.1f}]", ha="center",
            fontsize=11.5, color=MUTED)
    bx.set_ylim(-1, 1)
    bx.set_yticks([])
    bx.set_xlabel("interaction of the two clocks (bps), 95% interval",
                  fontsize=12, color=INK)
    bx.set_title("Both clocks minus the sum of the parts",
                 fontsize=15, color=INK, loc="left")
    bx.grid(axis="x", color=GRID, zorder=0)
    for side in ("top", "right", "left"):
        bx.spines[side].set_visible(False)
    bx.tick_params(colors=MUTED)

    fig.text(0.012, 0.955, f"{topic}: two compressions or one?",
             fontsize=19, color=INK, fontweight="bold")
    fig.text(0.012, 0.905, f"Verdict: {rec['verdict']}  ·  n={bars:,} bars  ·  "
             f"tail share {head['tail_share']:.3f}", fontsize=12, color=MUTED)
    fig.text(0.012, 0.02, f"source: Yahoo Finance {symbol} {interval} bars, "
             f"{rec['data']['start']} to {rec['data']['end']}", fontsize=9,
             color="#8a94a0")
    fig.tight_layout(rect=(0, 0.045, 1, 0.885))
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)
    print(out_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    draw(Path(sys.argv[1]), Path(sys.argv[2]))
