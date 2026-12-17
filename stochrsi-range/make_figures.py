#!/usr/bin/env python3
"""Two figures for the Stochastic RSI range study.

stochrsi-chart.png   the indicator on USDJPY H1: signals, range shading, %K/%D
stochrsi-result.png  the finding: mean 12-hour pips per signal, by regime, with intervals

Usage: python3 make_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stochrsi_study import PIP, build, outcomes, signals

INK, MUTED, PAPER = "#1c1a17", "#6b655c", "#f7f4ee"
TEAL, RED, AMBER = "#0d6b5c", "#a8402c", "#8a6a1f"

P = {
    "rsi_len": 14, "stoch_len": 14, "k_smooth": 3, "d_smooth": 3,
    "os_level": 20, "ob_level": 80,
    "adx_len": 14, "adx_max": 20, "trend_adx_min": 25,
    "donch_len": 96, "width_lookback": 2000, "width_pct_max": 0.40,
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#1c1a1733",
})


def load(symbol: str) -> pd.DataFrame:
    df = pd.read_csv(Path(__file__).parent / f"data/{symbol}_1h.csv", parse_dates=["time"])
    return build(df.set_index("time").sort_index(), P)


def indicator_figure(bars: int = 700) -> None:
    d = load("USDJPY")
    long_, short_ = signals(d, P, "cross")
    sig = outcomes(d, long_, short_, PIP["USDJPY"], 12, 15.0, 15.0)
    view = d.iloc[-bars:]

    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.6, 6.4), dpi=200, sharex=True,
                                  gridspec_kw={"height_ratios": [2.0, 1]})
    fig.patch.set_facecolor(PAPER)
    for a in (ax, ax2):
        a.set_facecolor(PAPER)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)

    ax.plot(view.index, view["close"], color=INK, lw=1.0)
    shade = view["in_range"].to_numpy()
    start = None
    for i, v in enumerate(shade):
        if v and start is None:
            start = view.index[i]
        if not v and start is not None:
            ax.axvspan(start, view.index[i], color=TEAL, alpha=0.08, lw=0)
            start = None
    if start is not None:
        ax.axvspan(start, view.index[-1], color=TEAL, alpha=0.08, lw=0)

    vis = sig[sig["time"] >= view.index[0]]
    for side, colour, marker in (("long", TEAL, "^"), ("short", RED, "v")):
        s = vis[vis["side"] == side]
        ax.scatter(s["time"], view["close"].reindex(s["time"]).to_numpy(), marker=marker, s=24,
                   color=colour, zorder=5, label=f"{side} signal")
    ax.set_ylabel("USDJPY, H1", fontsize=9)
    ax.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax.set_title("Stochastic RSI crosses, gated to the range regime", fontsize=11.5, loc="left")
    ax.tick_params(labelsize=8)

    ax2.plot(view.index, view["k"], color=INK, lw=0.9, label="%K")
    ax2.plot(view.index, view["d"], color=AMBER, lw=0.9, label="%D")
    for level in (20, 80):
        ax2.axhline(level, color="#1c1a1744", lw=0.8, ls=(0, (3, 3)))
    ax2.set_ylim(-3, 103)
    ax2.set_ylabel("StochRSI (0-100)", fontsize=9)
    ax2.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax2.tick_params(labelsize=8)

    fig.text(0.01, 0.012,
             "shaded: ADX(14) < 20 and Donchian(96) width below its trailing 40th percentile. "
             "Flat runs at 0 and 100 are the ratio saturating, not a drawing error.",
             fontsize=7.2, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(Path(__file__).parent / "stochrsi-chart.png", facecolor=PAPER)
    plt.close(fig)


def result_figure() -> None:
    rec = json.loads((Path(__file__).parent / "record.json").read_text())
    rows = []
    for sym in ("USDJPY", "EURUSD"):
        e = rec["instruments"][sym]
        rows.append((f"{sym}  range, gated", e["variants"]["cross"]["by_regime"]["range"],
                     e["baseline_12h"]["range"]["mean_pips"]))
        rows.append((f"{sym}  trend regime", e["variants"]["cross_all"]["by_regime"]["trend"],
                     e["baseline_12h"]["trend"]["mean_pips"]))
        rows.append((f"{sym}  no filter", e["variants"]["cross_all"]["pooled"],
                     e["baseline_12h"]["all"]["mean_pips"]))

    labels = [r[0] for r in rows]
    means = np.array([r[1]["mean_pips"] for r in rows])
    los = np.array([r[1]["ci95"][0] for r in rows])
    his = np.array([r[1]["ci95"][1] for r in rows])
    ns = [r[1]["n"] for r in rows]
    drift = np.array([r[2] for r in rows])

    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=200)
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    y = np.arange(len(rows))[::-1]
    colours = [TEAL if m > 0 else RED for m in means]
    ax.axvline(0, color=INK, lw=1.0)
    ax.errorbar(means, y, xerr=[means - los, his - means], fmt="none", ecolor="#1c1a1766", elinewidth=1.2, capsize=3)
    ax.scatter(means, y, s=60, color=colours, zorder=4)
    ax.scatter(drift, y, marker="|", s=180, color=MUTED, zorder=3, label="regime drift, same horizon")

    text_x = max(his.max(), drift.max()) + 0.5
    for i, (m, n) in enumerate(zip(means, ns)):
        ax.annotate(f"{m:+.2f}  (n={n:,})".replace("-", "\u2212"), (text_x, y[i]),
                    va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("mean 12-hour forward return per signal, pips (95% block-bootstrap interval)", fontsize=9)
    ax.set_xlim(min(los.min(), drift.min()) - 1.2, text_x + 2.6)
    ax.grid(axis="x", color="#1c1a1712", lw=0.8)
    ax.tick_params(labelsize=8.5, length=0)
    ax.set_title("Stochastic RSI signals do not pay, in a range or out of one", fontsize=11.5, loc="left")
    fig.text(0.01, 0.015, "USDJPY and EURUSD H1, 2017-2026. Entry next open, 15-pip stop and target, no costs. "
             "Grey tick: the drift a passive long earned in the same regime.",
             fontsize=7.2, color=MUTED)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(Path(__file__).parent / "stochrsi-result.png", facecolor=PAPER)
    plt.close(fig)


if __name__ == "__main__":
    indicator_figure()
    result_figure()
    print("wrote stochrsi-chart.png and stochrsi-result.png")
