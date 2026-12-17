#!/usr/bin/env python3
"""Figure 2: pass rates of the two coins against the three bars, with the rate their own
per-pass tails imply and the rate independent trials imply."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "out" / "coinflip-compare.json").read_text())

rules = [r["rule"] for r in d["coins"]["splitmix64"]["rules"]]
labels = ["t = 1.96\n(textbook)", "3.53\n(luck bar, 500)", "3.72\n(Bonferroni, 500)"]
coins = [("splitmix64", "exact port, SplitMix64", "#1f4e79"), ("lcg", "plain port, Lehmer", "#b4553a")]

fig, ax = plt.subplots(figsize=(9.2, 4.9), dpi=200)
x = np.arange(len(rules))
w = 0.34
for i, (key, name, colour) in enumerate(coins):
    rows = d["coins"][key]["rules"]
    obs = [r["pct"] for r in rows]
    lo = [r["pct"] - r["ci95"][0] for r in rows]
    hi = [r["ci95"][1] - r["pct"] for r in rows]
    pos = x + (i - 0.5) * w
    ax.bar(pos, obs, w, color=colour, label=name, zorder=3)
    ax.errorbar(pos, obs, yerr=[lo, hi], fmt="none", ecolor="#333333", elinewidth=1, capsize=3, zorder=4)
    for px, v in zip(pos, obs):
        ax.text(px, v + 6.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.5, color="#222222")
    impl = [r["implied_pct_from_own_tail"] for r in rows]
    ax.plot(pos, impl, "D", ms=6, mfc="white", mec=colour, mew=1.3, zorder=5,
            label="rate implied by that coin's own per-pass tail" if i == 0 else None)

nom = [d["coins"]["splitmix64"]["rules"][j]["nominal_pct"] for j in range(len(rules))]
for j, v in enumerate(nom):
    ax.hlines(v, x[j] - 0.46, x[j] + 0.46, colors="#777777", linestyles=(0, (4, 3)), lw=1.2, zorder=2)
ax.text(x[-1] + 0.5, nom[-1], "independent\ntrials", ha="left", va="center", fontsize=8, color="#666666")

ax.set_xticks(x, labels)
ax.set_ylabel("searches whose best seed clears the bar (%)")
ax.set_ylim(0, 114)
ax.set_title("Same rules, same bars, two generators: 200 searches of 500 seeds each", fontsize=11, loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.8, zorder=0)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
fig.text(0.01, 0.01, "GC=F hourly, 10,656 bars, 443 trades per pass, 0.08 USD per round trip. "
                     "Bars: 200 searches x 500 seeds.", fontsize=7.5, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
out = HERE / "out" / "fig2-compare.png"
fig.savefig(out)
print(f"wrote {out}")
