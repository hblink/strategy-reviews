#!/usr/bin/env python3
"""Figures for the stock-skill NVDA comparison.

Left: the last 120 daily bars with the skill's key levels, entry zone, stop and
first target. Right: the 15-day 80% band the skill reports against the band a
long-run volatility estimate from our own pack would give.
"""
import csv
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = os.path.join(ROOT, "artifacts")
OUT = os.path.join(ROOT, "figures")


def bars():
    rows = list(csv.DictReader(open(os.path.join(ART, "nvda_lse_1d.csv"))))
    return [{"day": r["date"], "open": float(r["open"]), "high": float(r["high"]),
             "low": float(r["low"]), "close": float(r["close"])} for r in rows]


def level_panel(ax, bars, res):
    tail = bars[-120:]
    xs = list(range(len(tail)))
    ax.plot(xs, [b["close"] for b in tail], color="#1f4e79", lw=1.1, label="NVDA close, adjusted")
    kl = res["structure"]["key_levels"]
    sup = [it["price"] for it in kl["supports"][:6]]
    resl = [it["price"] for it in kl["resistances"][:4]]
    for p in sup:
        ax.axhline(p, color="#2e8b57", lw=0.8, ls="--", alpha=0.7)
    for p in resl:
        ax.axhline(p, color="#b03a2e", lw=0.8, ls="--", alpha=0.7)
    box = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5)
    ax.text(0.985, 0.965, "resistances  " + ", ".join(f"{p:.2f}" for p in resl), transform=ax.transAxes,
            ha="right", va="top", fontsize=6.6, color="#b03a2e", bbox=box)
    ax.text(0.985, 0.895, "supports  " + ", ".join(f"{p:.2f}" for p in sup), transform=ax.transAxes,
            ha="right", va="top", fontsize=6.6, color="#2e8b57", bbox=box)
    plan = res["plan"]["long"]
    lo, hi = plan["entry_zone"]
    ax.axhspan(lo, hi, color="#f2c14e", alpha=0.25, label=f"entry zone {lo:.0f}-{hi:.0f}")
    ax.axhline(plan["stop_loss_barrier"], color="#7f3f98", lw=1.1, ls=":",
               label=f"stop {plan['stop_loss_barrier']:.2f}")
    ax.axhline(plan["take_profit_1"], color="#c0392b", lw=1.1, ls=":",
               label=f"TP1 {plan['take_profit_1']:.2f}")
    ax.set_xticks([0, len(xs) // 2, len(xs) - 1])
    ax.set_xticklabels([tail[0]["day"], tail[len(xs) // 2]["day"], tail[-1]["day"]], fontsize=7)
    ax.set_ylabel("USD")
    ax.set_title("Key levels on the same bars, last 120 sessions", fontsize=9.5)
    ax.legend(frameon=False, fontsize=6.8, loc="upper left")
    ax.tick_params(axis="y", labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def band_panel(ax, res, pack):
    last = res["structure"]["last_close"]
    z80 = 1.2815515655446004
    h = res["scenarios"]["horizon_bars"]
    band = res["volatility_range"]["band_80"][-1]
    sig_pack = pack["price"]["ann_vol_pct"] / math.sqrt(252)
    lo2 = last * math.exp(-z80 * sig_pack / 100 * math.sqrt(h))
    hi2 = last * math.exp(z80 * sig_pack / 100 * math.sqrt(h))
    sig_skill = res["scenarios"]["sigma_1d_pct"]

    ax.barh([1], [band[1] - band[0]], left=band[0], height=0.28, color="#2f6fb2",
            label=f"skill, 60-bar sigma {sig_skill:.2f}%/day")
    ax.barh([0], [hi2 - lo2], left=lo2, height=0.28, color="#9aa7b4",
            label=f"pack, annual {pack['price']['ann_vol_pct']:.1f}% ({sig_pack:.2f}%/day)")
    ax.axvline(last, color="#111111", lw=1.0)
    ax.text(last, 1.55, f"last {last:.2f}", ha="center", fontsize=7.5)
    for y, (a, b) in ((1, band), (0, (lo2, hi2))):
        ax.text(a, y - 0.28, f"{a:.2f}", fontsize=7, ha="left", va="top")
        ax.text(b, y - 0.28, f"{b:.2f}", fontsize=7, ha="right", va="top")
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["our pack", "stock-skill"], fontsize=8)
    ax.set_xlabel("price, USD")
    ax.set_title("15-session 80% range: whose volatility?", fontsize=9.5)
    ax.set_ylim(-0.5, 1.75)
    ax.legend(frameon=False, fontsize=6.8, loc="lower right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def main():
    os.makedirs(OUT, exist_ok=True)
    b = bars()
    res = json.load(open(os.path.join(ART, "NVDA.US_result.json")))
    pack = json.load(open(os.path.join(ART, "nvda_pack.json")))
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.8), gridspec_kw={"width_ratios": [1.35, 1]})
    level_panel(axes[0], b, res)
    band_panel(axes[1], res, pack)
    fig.suptitle("stock-skill (kline-structure-chart 6.1.0) on NVDA.US, 2026-12-18 close", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path = os.path.join(OUT, "nvda-levels.png")
    fig.savefig(path, dpi=170)
    print("wrote", path)


if __name__ == "__main__":
    main()
