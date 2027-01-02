#!/usr/bin/env python3
"""Draw the equity figure for the residual-statarb review from a record JSON.

    python code/make_figures.py record-pca-lag0.json equity-pca-lag0.png

The line is the record's own equity series; the shaded era boundary is 2008-01-01,
the split between the paper's sample and the extension.
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#1d2433"
MUTED = "#5c6773"
GRID = "#e3e6ea"


def draw(rec_path: Path, out_path: Path) -> None:
    rec = json.load(open(rec_path))
    dates = [int(d) for d in rec["dates"]]
    eq = np.array(rec["equity"], dtype=float)
    x = np.array(dates, dtype="datetime64[s]")
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=140)
    ax.plot(x, eq, color="#c2410c" if rec["model"] == "pca" else "#3b5bdb", lw=1.4)
    ax.axhline(1.0, color=MUTED, lw=0.8, ls=":")
    split = np.datetime64("2008-01-01", "s")
    ax.axvline(split, color=MUTED, lw=0.8, ls="--")
    ax.text(split, ax.get_ylim()[1], " 2008: paper's sample ends", va="top", ha="left",
            fontsize=8, color=MUTED)
    ax.set_title("%s residual book — equity, 2000-2026 (5 bps per side, 152 US names)"
                 % rec["model"].upper(), color=INK, fontsize=11, loc="left")
    ax.set_ylabel("equity (start = 1.0)", color=INK)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    note = ("sharpe %.2f · cagr %.1f%% · vol %.1f%% · maxdd %.1f%% · %d trades · %d days"
            % (rec["sharpe"], rec["cagr"] * 100, rec["vol"] * 100, rec["maxdd"] * 100,
               rec["trades"], rec["days"]))
    fig.text(0.01, 0.01, note, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out_path)
    print("wrote", out_path)


if __name__ == "__main__":
    draw(Path(sys.argv[1]), Path(sys.argv[2]))
