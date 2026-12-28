"""Two panels: where the published strategy sits relative to the QQQ capital-market line,
and how much of the Sharpe difference survives its own sampling error."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
B = json.loads((HERE / "benchmarks.json").read_text())

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.4), gridspec_kw={"width_ratios": [1.15, 1]})

# ---------- panel A: risk vs return, with the passive QQQ line ----------
import json as _json
_bars = _json.loads((HERE / "bar_QQQ.json").read_text())["bars"]
_bars = [b for b in _bars if b.get("adjClose") and b["time"] >= 1262304000]
_px = np.array([b["adjClose"] for b in _bars])
_r = np.diff(_px) / _px[:-1]
curve = []
for f in np.linspace(0, 1.0, 41):
    x = f * _r
    yrs = len(x) / 252
    curve.append((x.std(ddof=1) * np.sqrt(252) * 100,
                  (np.prod(1 + x) ** (1 / yrs) - 1) * 100))
curve = np.array(curve)
ax1.plot(curve[:, 0], curve[:, 1], color="#8a8f98", lw=2, ls="--", zorder=1,
         label="QQQ held at 0-100% of capital (same daily series)")

pts = [
    ("Trend only\n(published)", B["published_trend_only"], "#1f6feb", "o", 150),
    ("Trend + 25% QLD\n(published)", B["published_combined"], "#c2410c", "o", 170),
    ("QQQ 43% vol-matched", B["QQQ_volmatched"], "#8a8f98", "s", 110),
    ("QQQ buy & hold", B["QQQ"], "#111827", "^", 110),
    ("SPY buy & hold", B["SPY"], "#4b5563", "^", 90),
    ("QLD buy & hold", B["QLD"], "#9ca3af", "^", 90),
]
for label, s, colour, marker, size in pts:
    ax1.scatter(s["vol"] * 100, s["cagr"] * 100, s=size, color=colour, marker=marker,
                edgecolor="white", linewidth=1.2, zorder=3)
    off = {"Trend only\n(published)": (-6, -26, "right"),
           "Trend + 25% QLD\n(published)": (10, 8, "left"),
           "QQQ 43% vol-matched": (12, -16, "left"),
           "QQQ buy & hold": (10, 2, "left"),
           "SPY buy & hold": (10, 2, "left"),
           "QLD buy & hold": (-10, -14, "right")}[label]
    ax1.annotate(label, (s["vol"] * 100, s["cagr"] * 100), textcoords="offset points",
                 xytext=(off[0], off[1]), ha=off[2], fontsize=8.5, color=colour)

ax1.set_xlabel("annualised volatility, %")
ax1.set_ylabel("CAGR, % (2010-2026, net of stated costs)")
ax1.set_title("The published strategy sits on the QQQ line, not above it", fontsize=11, loc="left")
ax1.grid(alpha=0.25, lw=0.6)
ax1.legend(loc="upper left", fontsize=8, frameon=False)
ax1.set_xlim(0, 45)
ax1.set_ylim(0, 33)

# ---------- panel B: Sharpe with sampling error ----------
names = ["Trend only", "Trend + QLD", "QQQ", "SPY", "QLD", "QQQ 43%"]
vals = [B["published_trend_only"]["sharpe"], B["published_combined"]["sharpe"],
        B["QQQ"]["sharpe"], B["SPY"]["sharpe"], B["QLD"]["sharpe"], B["QQQ_volmatched"]["sharpe"]]
se = [np.sqrt((1 + 0.5 * v ** 2) / 17.0) for v in vals]
colours = ["#1f6feb", "#c2410c", "#111827", "#4b5563", "#9ca3af", "#8a8f98"]
bars = ax2.bar(range(len(vals)), vals, color=colours, width=0.62, alpha=0.9,
               yerr=se, capsize=5, error_kw={"lw": 1.2, "ecolor": "#374151"})
for i, (v, e) in enumerate(zip(vals, se)):
    ax2.text(i, v + e + 0.06, f"{v:.2f}\n±{e:.2f}", ha="center", fontsize=8)
ax2.axhline(B["published_combined"]["sharpe"], color="#c2410c", lw=1, ls=":", alpha=0.7)
ax2.set_xticks(range(len(vals)))
ax2.set_xticklabels(names, fontsize=8)
ax2.set_ylabel("Sharpe ratio (rf = 0)")
ax2.set_ylim(0, 1.75)
ax2.set_title("Every Sharpe here is one overlapping error bar", fontsize=11, loc="left")
ax2.grid(axis="y", alpha=0.25, lw=0.6)

fig.text(0.01, 0.01,
         "Sources: published figures read off the chart attached to the 28 Dec 2026 post; "
         "benchmarks computed from daily adjusted closes, 2010-01-04 to 2026-12-23 (n=4,266), "
         "risk-free rate 0. Error bars are the standard error of a Sharpe over 17 years.",
         fontsize=7.2, color="#4b5563")

fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(HERE / "quantifiedstrat-comparison.png", dpi=190)
print("wrote", HERE / "quantifiedstrat-comparison.png")
