#!/usr/bin/env python3
"""Metrics, equity curve and trade tables from a native MarketView Terminal ledger.

The report skill's translated fill model misprices this script (it reports four-figure P&L on
moves of a few points), so the numbers here come from the engine's own ledger: evaluatePine with
allowStrategy, where every trade carries entry/exit price, size and profit. Every P&L is checked
against (exit - entry) * size before it is used.

usage: python3 analyse.py <native.json> <bars.json> <out.json> [--png equity.png]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

CAPITAL = 100000.0


def load(native_path: str, bars_path: str) -> tuple[dict, list[dict]]:
    return json.loads(Path(native_path).read_text()), json.loads(Path(bars_path).read_text())


def check_ledger(trades: list[dict]) -> float:
    worst = 0.0
    for t in trades:
        sign = 1 if t["direction"] == "long" else -1
        expect = (t["exitPrice"] - t["entryPrice"]) * sign * abs(t["size"])
        worst = max(worst, abs(expect - t["profit"]))
    return worst


def metrics(trades: list[dict], bars: list[dict], capital: float = CAPITAL) -> dict:
    pnl = np.array([t["profit"] for t in trades], dtype=float)
    size = np.array([abs(t["size"]) for t in trades], dtype=float)
    # P&L as a share of capital, so the equity curve is comparable to a percentage return
    ret = pnl / capital
    equity = capital + np.cumsum(pnl)
    peak = np.maximum.accumulate(np.concatenate([[capital], equity]))
    dd = (np.concatenate([[capital], equity]) - peak) / peak
    wins, losses = pnl[pnl > 0], pnl[pnl <= 0]
    bars_in_market = sum(max(1, t["exitBar"] - t["entryBar"]) for t in trades)
    years = (bars[-1]["time"] - bars[0]["time"]) / (365.25 * 24 * 3600)
    gross_win, gross_loss = float(wins.sum()), float(-losses.sum())
    # trade-level Sharpe, annualised by the trade rate
    trades_per_year = len(pnl) / years if years > 0 else 0
    sharpe = (ret.mean() / ret.std(ddof=1) * math.sqrt(trades_per_year)) if len(ret) > 1 and ret.std(ddof=1) > 0 else 0.0
    downside = ret[ret < 0]
    sortino = (ret.mean() / downside.std(ddof=1) * math.sqrt(trades_per_year)) if len(downside) > 1 else 0.0
    # longest losing streak
    streak = best = 0
    for p in pnl:
        streak = streak + 1 if p <= 0 else 0
        best = max(best, streak)
    return {
        "trades": len(pnl),
        "wins": int(len(wins)),
        "losses": int(len(losses)),
        "winRatePct": round(100 * len(wins) / len(pnl), 2) if len(pnl) else 0.0,
        "netUsd": round(float(pnl.sum()), 2),
        "netPct": round(100 * float(pnl.sum()) / capital, 3),
        "grossWinUsd": round(gross_win, 2),
        "grossLossUsd": round(-gross_loss, 2),
        "profitFactor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "avgWinUsd": round(float(wins.mean()), 2) if len(wins) else 0.0,
        "avgLossUsd": round(float(losses.mean()), 2) if len(losses) else 0.0,
        "payoff": round(float(wins.mean() / -losses.mean()), 3) if len(wins) and len(losses) else None,
        "breakevenWinPct": round(100 * -losses.mean() / (wins.mean() - losses.mean()), 2) if len(wins) and len(losses) else None,
        "maxDrawdownPct": round(100 * float(dd.min()), 3),
        "sharpe": round(float(sharpe), 3),
        "sortino": round(float(sortino), 3),
        "maxConsecLosses": int(best),
        "avgBarsHeld": round(float(np.mean([t["exitBar"] - t["entryBar"] for t in trades])), 2) if trades else 0.0,
        "exposurePct": round(100 * bars_in_market / len(bars), 2),
        "avgSize": round(float(size.mean()), 3) if len(size) else 0.0,
        "years": round(years, 2),
        "tradesPerYear": round(trades_per_year, 1),
    }


def main() -> int:
    native_path, bars_path, out_path = sys.argv[1:4]
    png = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
    native, bars = load(native_path, bars_path)
    trades = native["trades"]
    worst = check_ledger(trades)
    m = metrics(trades, bars)
    m["ledgerCheckMaxAbsUsd"] = round(worst, 9)
    m["bars"] = len(bars)
    m["first"] = bars[0]["time"]
    m["last"] = bars[-1]["time"]
    # exits and sides
    exits: dict[str, int] = {}
    sides: dict[str, int] = {}
    for t in trades:
        exits[t["exitId"]] = exits.get(t["exitId"], 0) + 1
        sides[t["direction"]] = sides.get(t["direction"], 0) + 1
    m["exits"] = exits
    m["sides"] = sides
    # per side totals
    for side in ("long", "short"):
        sel = [t for t in trades if t["direction"] == side]
        m[f"{side}NetUsd"] = round(sum(t["profit"] for t in sel), 2)
        m[f"{side}Trades"] = len(sel)
    # per year
    years: dict[int, float] = {}
    for t in trades:
        y = int(np.datetime64(int(t["entryTime"]), "s").astype(str)[:4])
        years[y] = years.get(y, 0.0) + t["profit"]
    m["perYearUsd"] = {str(k): round(v, 2) for k, v in sorted(years.items())}
    Path(out_path).write_text(json.dumps(m, indent=2) + "\n")

    if png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        eq = CAPITAL + np.cumsum([t["profit"] for t in trades])
        when = [np.datetime64(int(t["exitTime"]), "s") for t in trades]
        fig, ax = plt.subplots(2, 1, figsize=(9.6, 5.6), dpi=200, gridspec_kw={"height_ratios": [3, 1]})
        ax[0].plot(when, eq, color="#1f4e79", lw=1.4)
        ax[0].axhline(CAPITAL, color="#999999", lw=0.8, ls=(0, (4, 3)))
        ax[0].set_ylabel("equity, USD")
        ax[0].set_title(f"QQQ 1h, {len(trades)} trades, net {m['netPct']:+.2f}%", loc="left", fontsize=11)
        ax[1].bar(when, [t["profit"] for t in trades], width=0.8,
                  color=["#2e7d32" if t["profit"] > 0 else "#b4553a" for t in trades])
        ax[1].set_ylabel("trade P&L, USD")
        ax[1].axhline(0, color="#666666", lw=0.8)
        for a in ax:
            a.spines[["top", "right"]].set_visible(False)
            a.grid(axis="y", color="#e8e8e8", lw=0.7)
            a.set_axisbelow(True)
        fig.tight_layout()
        fig.savefig(png)
    print(json.dumps(m, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
