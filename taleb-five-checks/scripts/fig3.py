#!/usr/bin/env python3
"""Figure 3: what a search over rules actually buys you.

Left  — 1,102 parameter variants of one trend rule on SPY, scored on the first
        seven years and then on the next three.
Right — 20,000 replications of a study whose true p-value is 0.12, and where the
        published p lands.

Palette is marketview-research's own (mvr/desk/charts.py), so the figure sits
with the rest of the desk's output.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rec = json.loads((ROOT / "records/record.json").read_text())
sim = json.loads((ROOT / "records/sim.json").read_text())

INK = "#1b1f24"
ABOVE = "#c2410c"
BELOW = "#1d4ed8"
NEUTRAL = "#6b7280"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#d1d5db", "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": "#4b5563", "ytick.color": "#4b5563",
    "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10, "axes.titlesize": 11,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})

# ---------------------------------------------------------------- left panel
grid = sorted(json.loads((ROOT / "records/grid.json").read_text()), key=lambda g: -g["is_sharpe"])
is_v = np.array([g["is_sharpe"] for g in grid])
oos_v = np.array([g["oos_sharpe"] for g in grid])
best = grid[0]

ax1.axhline(0, color="#e5e7eb", lw=1)
ax1.axvline(0, color="#e5e7eb", lw=1)
lims = (-0.6, 1.0)
ax1.plot(lims, lims, color="#d1d5db", lw=1, ls="--")
ax1.scatter(is_v, oos_v, s=16, color=NEUTRAL, alpha=0.35, edgecolors="none")
ax1.scatter([best["is_sharpe"]], [best["oos_sharpe"]], s=70, color=ABOVE, zorder=5,
            edgecolors="white", linewidths=1.2)
ax1.annotate(
    f"best of {rec['search']['rules_tested']}:\n{best['fast']}/{best['slow']} SMA\n"
    f"{best['is_sharpe']:.2f} → {best['oos_sharpe']:.2f}",
    xy=(best["is_sharpe"], best["oos_sharpe"]), xytext=(-8, 34),
    textcoords="offset points", ha="right", fontsize=8.5, color=ABOVE,
    arrowprops=dict(arrowstyle="->", color=ABOVE, lw=1, shrinkB=6),
)
ax1.set_xlim(*lims)
ax1.set_ylim(-0.3, 1.0)
ax1.set_xlabel("Sharpe, first seven years (2017 – Dec 2023)")
ax1.set_ylabel("Sharpe, next three years")
ax1.set_title("Same rule, 1,102 parameter pairs\nrank correlation between the two halves: "
              f"{rec['search']['corr_is_oos']:.2f}", loc="left")
ax1.text(0.02, 0.04, "each dot is one (fast, slow) pair", transform=ax1.transAxes,
         fontsize=8, color=NEUTRAL)

# --------------------------------------------------------------- right panel
hist = sim["replication"]["hist_n60"]
counts = np.array(hist["counts"], dtype=float)
edges = np.array(hist["edges"])
centres = (edges[:-1] + edges[1:]) / 2
width = (edges[1] - edges[0]) * 0.92
colours = [ABOVE if e < 0.05 else NEUTRAL for e in edges[:-1]]
ax2.bar(centres, counts / counts.sum() * 100, width=width, color=colours, alpha=0.85)
ax2.axvline(0.05, color=INK, lw=1.2, ls="--")
ax2.axvline(0.12, color=BELOW, lw=1.2, ls=":")
share = sim["replication"]["sweep"][2]["share_below_005_pct"]
ax2.annotate(f"{share:.0f}% of replications\nland left of 0.05", xy=(0.02, counts.max() / counts.sum() * 100 * 0.75),
             xytext=(0.20, counts.max() / counts.sum() * 100 * 0.82), fontsize=8.5, color=ABOVE,
             arrowprops=dict(arrowstyle="->", color=ABOVE, lw=1))
ax2.annotate("true p = 0.12", xy=(0.12, counts.max() / counts.sum() * 100 * 0.30),
             xytext=(0.30, counts.max() / counts.sum() * 100 * 0.42), fontsize=8.5, color=BELOW,
             arrowprops=dict(arrowstyle="->", color=BELOW, lw=1))
ax2.set_xlim(0, 1)
ax2.set_xlabel("p-value the study would publish")
ax2.set_ylabel("share of 20,000 replications, %")
ax2.set_title("The 5% label, measured\none true result, re-run 20,000 times", loc="left")

fig.tight_layout()
out = ROOT / "figures/fig3-search.png"
fig.savefig(out, dpi=170)
print("wrote", out)
