#!/usr/bin/env python3
"""Figures for the Delta Pulse study.

Left panel: profit factor, page claim against the replay on GC=F 1h.
Right panel: signal counts per calendar quarter on GC=F, split by family.
Reads record-replay.json, record-signals.json and runs.json only.
"""
import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "figures")


def load(name):
    path = os.path.join(ROOT, name)
    if os.path.exists(path):
        with open(path) as fh:
            return json.load(fh)
    import gzip  # the archive ships runs.json.gz; same content, one ninth the size
    with gzip.open(path + ".gz") as fh:
        return json.load(fh)


def pf_panel(ax):
    replay = load("record-replay.json")
    gc = replay["runs"][0]["rows"]
    labels = ["page claim\nXAUUSD H1\n(181 plans)",
              "GC=F 1h\nsignals only\n(371 plans)",
              "GC=F 1h\ndefault gates\n(261 plans)",
              "page claim\nGBPUSD H1\n(158 plans)",
              "GBPUSD 1h\nthis feed\n(0 plans)"]
    values = [1.40, gc[0]["pf"], gc[1]["pf"], 0.75, 0.0]
    colors = ["#b0b0b0", "#2f6fb2", "#1f4e79", "#b0b0b0", "#c0392b"]
    bars = ax.bar(labels, values, color=colors, width=0.6)
    for bar, v in zip(bars, values):
        if v == 0:
            ax.text(bar.get_x() + bar.get_width() / 2, 0.04, "no signal\n(zero volume)",
                    ha="center", va="bottom", fontsize=8, color="#c0392b")
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.02, f"{v:.2f}",
                    ha="center", va="bottom", fontsize=9)
    ax.axhline(1.0, color="#555555", lw=0.8, ls="--")
    ax.set_ylim(0, 1.75)
    ax.set_ylabel("profit factor, no costs, stop-first")
    ax.set_title("Profit factor: what the page reports and what the replay finds")
    ax.tick_params(axis="x", labelsize=7.5)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def quarter_panel(ax):
    runs = load("runs.json")
    run = runs["runs"][0]
    series = {p["title"]: p["points"] for p in run["plots"]}
    counts = defaultdict(Counter)
    for title in ("Bull divergence", "Bear divergence", "Thrust up", "Thrust down"):
        for pt in series.get(title, []):
            # plotshape series carry one point per bar; only non-zero marks are signals
            if not pt.get("value"):
                continue
            ts = datetime.fromtimestamp(pt["time"], tz=timezone.utc)
            q = f"{ts.year}Q{(ts.month - 1) // 3 + 1}"
            counts[q][title] += 1
    quarters = sorted(counts)
    fam = {
        "divergence": ("Bull divergence", "Bear divergence"),
        "thrust": ("Thrust up", "Thrust down"),
    }
    bottoms = [0] * len(quarters)
    palette = {"divergence": "#2f6fb2", "thrust": "#e08a1e"}
    for name, titles in fam.items():
        vals = [sum(counts[q][t] for t in titles) for q in quarters]
        ax.bar(quarters, vals, bottom=bottoms, label=name, color=palette[name], width=0.62)
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    for i, q in enumerate(quarters):
        ax.text(i, bottoms[i] + 1, str(bottoms[i]), ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("signals per quarter")
    ax.set_title("Delta Pulse signals on GC=F 1h, 2024-12-20 to 2026-12-18 (401 total)")
    ax.set_ylim(0, max(bottoms) * 1.35 if bottoms else 1)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.tick_params(axis="x", labelsize=8, rotation=45)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def main():
    os.makedirs(OUT, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
    pf_panel(axes[0])
    quarter_panel(axes[1])
    fig.suptitle("Delta Pulse (mql5.com/en/code/80923), ported to MarketView Terminal Pine v6", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path = os.path.join(OUT, "delta-pulse-results.png")
    fig.savefig(path, dpi=170)
    print("wrote", path)


if __name__ == "__main__":
    main()
