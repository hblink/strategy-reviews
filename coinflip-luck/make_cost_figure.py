#!/usr/bin/env python3
"""Figure 3: what a spread does to the three rules and to the deflated Sharpe."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INK = "#1a1a1a"
MUTED = "#6b6b6b"


def main() -> int:
    payload = json.loads((HERE / "coinflip-costs.json").read_text())
    rows = payload["rows"]
    costs = [r["cost_per_round_trip_usd"] for r in rows]
    by_rule = {name: [next(x for x in r["rules"] if x["rule"] == name)["pct"] for r in rows]
               for name in (x["rule"] for x in rows[0]["rules"])}

    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.2), dpi=200)
    for ax in (left, right):
        ax.set_facecolor("white")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#c8c8c8")
        ax.tick_params(colors=MUTED, labelsize=8.5)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlabel("cost per round trip, USD on 0.01 lot", color=MUTED, fontsize=9)

    left.plot(costs, by_rule["luck bar sqrt(2 ln N)"], color="#c0392b", lw=1.8, marker="o",
              ms=4.5)
    left.plot(costs, by_rule["Bonferroni one-sided 5%"], color="#2c6fbb", lw=1.8, marker="o",
              ms=4.5)
    left.set_ylim(0, 9)
    left.set_ylabel("searches whose best pass clears the rule, %", color=MUTED, fontsize=9)
    left.set_title("The bars get harder to clear, not easier", color=INK, fontsize=10.5, loc="left")
    left.text(costs[0] + 0.03, by_rule["luck bar sqrt(2 ln N)"][0] + 0.25,
              "luck bar sqrt(2 ln 500) = 3.53", color="#c0392b", fontsize=8.5, va="bottom")
    left.text(costs[-1], by_rule["Bonferroni one-sided 5%"][-1] - 0.18,
              "Bonferroni one-sided 5% = 3.72", color="#2c6fbb", fontsize=8.5,
              va="top", ha="right")
    left.text(costs[0], 8.6, "t = 1.96: 200 of 200 searches at every cost", color=MUTED,
              fontsize=8.5, va="top")

    dsr = [r["dsr"]["max"] for r in rows]
    right.plot(costs, dsr, color="#6a3d9a", lw=1.8, marker="o", ms=4.5)
    right.axhline(0.95, color="#c0392b", lw=1.0, ls=":")
    right.text(costs[-1], 0.955, "0.95, the doctrine's bar", color="#c0392b",
               fontsize=7.5, ha="right", va="bottom")
    right.set_ylim(0.80, 1.0)
    right.set_ylabel("highest Deflated Sharpe Ratio of 200 searches", color=MUTED, fontsize=9)
    right.set_title("Deflation stays out of reach", color=INK, fontsize=10.5, loc="left")
    sr0 = rows[0]["winner_sharpe"]["max"]
    sr1 = rows[-1]["winner_sharpe"]["max"]
    right.text(costs[0], 0.815, f"best winner's Sharpe {sr0:.3f} -> {sr1:.3f}", color=MUTED,
               fontsize=8, va="bottom")

    fig.tight_layout()
    fig.savefig(HERE / "fig3-costs.png", facecolor="white")
    print("wrote fig3-costs.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
