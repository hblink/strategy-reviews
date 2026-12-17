#!/usr/bin/env python3
"""Figures for the CoinFlip study: the per-pass t distribution and the best-of-N."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def load(name: str) -> dict:
    return json.loads((OUT / name).read_text())


def fig_luck() -> Path:
    sm = load("coinflip-luck.json")
    lcg = load("coinflip-luck-lcg.json")
    best_sm = np.array(sm["best_t_per_search_values"])
    best_lcg = np.array(lcg["best_t_per_search_values"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.6), dpi=200)

    # left: the best t of each of the 200 searches, both coins
    bins = np.arange(1.6, 5.0, 0.12)
    ax1.hist(best_sm, bins=bins, color="#1f3b73", alpha=0.85, label="SplitMix64 (the advisor's coin)")
    ax1.hist(best_lcg, bins=bins, color="#b45309", alpha=0.45, label="Lehmer (the plain port's coin)")
    for value, label, style in (
        (1.96, "t = 1.96", "-"),
        (sm["rules"][1]["threshold"], "luck bar 3.53", "--"),
        (sm["rules"][2]["threshold"], "Bonferroni 3.72", ":"),
    ):
        ax1.axvline(value, color="#111827", ls=style, lw=1)
        ax1.text(value + 0.03, 2.4, label, fontsize=6.5, rotation=90, va="bottom")
    ax1.set_xlabel("best t of one search of 500 seeds")
    ax1.set_ylabel("searches")
    ax1.set_title("Every search clears 1.96; the bar separates them", fontsize=9, loc="left")
    ax1.legend(fontsize=6.5, frameon=False, loc="upper left")
    ax1.grid(axis="y", color="#e5e7eb", lw=0.6)

    # right: the pass rates against the three rules
    rules = [r["rule"] for r in sm["rules"]]
    xs = np.arange(len(rules))
    sm_pct = [r["pct"] for r in sm["rules"]]
    lcg_pct = [r["pct"] for r in lcg["rules"]]
    sm_ci = np.array([r["ci95"] for r in sm["rules"]])
    lcg_ci = np.array([r["ci95"] for r in lcg["rules"]])
    ax2.bar(xs - 0.2, sm_pct, 0.38, color="#1f3b73", label="SplitMix64")
    ax2.bar(xs + 0.2, lcg_pct, 0.38, color="#b45309", alpha=0.7, label="Lehmer")
    ax2.errorbar(xs - 0.2, sm_pct, yerr=[np.array(sm_pct) - sm_ci[:, 0], sm_ci[:, 1] - np.array(sm_pct)],
                 fmt="none", ecolor="#111827", lw=1, capsize=2)
    ax2.errorbar(xs + 0.2, lcg_pct, yerr=[np.array(lcg_pct) - lcg_ci[:, 0], lcg_ci[:, 1] - np.array(lcg_pct)],
                 fmt="none", ecolor="#111827", lw=1, capsize=2)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(["t = 1.96", "luck bar\nsqrt(2 ln 500)", "Bonferroni\none-sided 5%"], fontsize=7)
    ax2.set_ylabel("searches that passed, %")
    ax2.set_ylim(0, 108)
    ax2.set_title("200 searches of 500 luck-only passes", fontsize=9, loc="left")
    ax2.legend(fontsize=6.5, frameon=False, loc="upper right")
    ax2.grid(axis="y", color="#e5e7eb", lw=0.6)

    for ax in (ax1, ax2):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    path = OUT / "fig1-luck.png"
    fig.savefig(path)
    plt.close(fig)
    return path


if __name__ == "__main__":
    print(fig_luck())
