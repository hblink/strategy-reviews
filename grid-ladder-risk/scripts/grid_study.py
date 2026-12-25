#!/usr/bin/env python3
"""Can a grid be built without it being a ticking time bomb?

A long-only grid buys a unit every s% down and sells each unit s% up. In a range it
looks like a money pump. In a trend it is a short-volatility position: it adds to a
loser exactly as the doctrine (Grimes Ch 5/8, Minervini Ch 13) says not to, and the
loss is unbounded until the account is gone.

Three variants on identical bars:
  A  uncapped   - keep adding, no stop (the classic "it always comes back" grid)
  B  capped     - at most K levels, liquidate everything at a hard equity stop
  C  adaptive   - spacing scaled to ATR, K levels, hard stop (the "safe grid" claim)

Outputs out/grid_study.json and out/grid_study.png.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/ubuntu/marketview-research")
from mvr.data import lse_ohlcv  # noqa: E402

START, END = "2017-01-01", "2026-12-24"
TICKERS = ["TQQQ", "SOXL", "ARKK", "SPY"]
COST = 0.0005          # 5 bp a side
EQUITY0 = 100_000.0
UNIT_FRAC = 0.10       # each level commits 10% of starting equity
HARD_STOP = 0.20       # liquidate at -20% of starting equity (capped variants)
OUT = Path("/home/ubuntu/grid/out")
OUT.mkdir(parents=True, exist_ok=True)


@dataclass
class Result:
    ticker: str
    variant: str
    spacing: float
    terminal: float
    cagr: float
    max_dd: float
    min_equity: float
    levels_max: int
    trades: int
    days_underwater: int
    ruin: bool
    ruin_date: str | None
    worst_day: float
    skew: float


def atr_pct(df: pd.DataFrame, n: int = 20) -> pd.Series:
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([(h - l), (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return (tr.rolling(n).mean() / c).fillna(0.0)


def run_grid(df: pd.DataFrame, ticker: str, variant: str, spacing: float,
             k_max: int, adaptive: bool = False) -> tuple[Result, pd.Series]:
    px = df["close"].to_numpy(float)
    dates = df.index
    atr = atr_pct(df).to_numpy(float) if adaptive else None

    unit = UNIT_FRAC * EQUITY0
    cash = EQUITY0
    tranches: list[float] = []          # entry prices
    equity_curve = np.empty(len(px))
    last_fill = px[0]
    levels_max = 0
    trades = 0
    stopped = False
    ruin_date = None
    peak = EQUITY0
    max_dd = 0.0
    underwater_days = 0

    # first unit at the first close
    qty = unit / px[0]
    cash -= qty * px[0] * (1 + COST)
    tranches.append(px[0] * (1 + COST))
    trades += 1
    last_fill = px[0]

    for i in range(1, len(px)):
        p = px[i]
        if not stopped:
            s = spacing if not adaptive else max(0.005, 0.5 * atr[i])
            # classic alternating grid: every s move trades one unit, the anchor
            # follows the last fill. Down-moves add; up-moves take one tranche off.
            if p <= last_fill * (1 - s) and len(tranches) < k_max and cash > unit:
                q = unit / p
                cash -= q * p * (1 + COST)
                tranches.append(p * (1 + COST))
                last_fill = p
                trades += 1
            elif p >= last_fill * (1 + s) and tranches:
                e = tranches.pop()          # oldest-in, first-out
                q = unit / e
                cash += q * p * (1 - COST)
                trades += 1                 # the ladder does not chase price up
            # hard stop on the marked-to-market book
            mtm = cash + sum((unit / e) * p for e in tranches)
            if variant != "uncapped" and mtm <= EQUITY0 * (1 - HARD_STOP):
                cash += sum((unit / e) * p * (1 - COST) for e in tranches)
                trades += len(tranches)
                tranches = []
                stopped = True
                ruin_date = str(dates[i].date())

        eq = cash + sum((unit / e) * p for e in tranches)
        equity_curve[i] = eq
        levels_max = max(levels_max, len(tranches))
        peak = max(peak, eq)
        dd = eq / peak - 1
        max_dd = min(max_dd, dd)
        if eq < peak - 1e-9:
            underwater_days += 1

    equity_curve[0] = EQUITY0
    rets = pd.Series(equity_curve).pct_change().dropna()
    years = (dates[-1] - dates[0]).days / 365.25
    terminal = equity_curve[-1]
    cagr = (terminal / EQUITY0) ** (1 / years) - 1 if terminal > 0 else -1.0
    res = Result(
        ticker=ticker, variant=variant, spacing=round(spacing, 4),
        terminal=round(float(terminal), 2), cagr=round(float(cagr), 4),
        max_dd=round(float(max_dd), 4), min_equity=round(float(equity_curve.min()), 2),
        levels_max=int(levels_max), trades=int(trades),
        days_underwater=int(underwater_days), ruin=bool(terminal < 0.5 * EQUITY0),
        ruin_date=ruin_date, worst_day=round(float(rets.min()), 4),
        skew=round(float(rets.skew()), 3),
    )
    return res, pd.Series(equity_curve, index=dates)


def main() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    WINDOW = 252          # a year of daily bars
    STEP = 63             # a fresh grid every quarter
    variants = [("uncapped", 0.02, 20, False), ("capped", 0.02, 20, False),
                ("adaptive", 0.02, 20, True)]
    pooled = {v[0]: [] for v in variants}
    per_ticker: dict[str, dict] = {}
    curves: dict[str, pd.Series] = {}

    for t in TICKERS:
        try:
            df = lse_ohlcv(t, "1d", START, END).dropna(subset=["close"])
        except Exception as exc:  # noqa: BLE001
            print(f"{t}: no data ({exc})"); continue
        per_ticker[t] = {"bars": len(df), "first": str(df.index.min().date()),
                         "last": str(df.index.max().date()),
                         "buyhold": round(float(df["close"].iloc[-1] / df["close"].iloc[0] - 1), 3),
                         "buyhold_maxdd": round(float((df["close"] / df["close"].cummax() - 1).min()), 3)}
        for name, sp, k, adapt in variants:
            outs = []
            for i0 in range(0, len(df) - WINDOW, STEP):
                sl = df.iloc[i0:i0 + WINDOW]
                r, _ = run_grid(sl, t, name, sp, k_max=k, adaptive=adapt)
                outs.append(r.terminal / EQUITY0 - 1)
            arr = np.array(outs)
            pooled[name].extend(arr.tolist())
            per_ticker[t][name] = {
                "n": int(arr.size), "median": round(float(np.median(arr)), 3),
                "p05": round(float(np.percentile(arr, 5)), 3),
                "worst": round(float(arr.min()), 3),
                "best": round(float(arr.max()), 3),
                "pct_below_-20": round(float((arr <= -0.20).mean()), 3),
                "pct_ruin": round(float((arr <= -0.50).mean()), 3),
            }
        # one illustrative path: first six months from the worst start for ARKK
        if t in ("ARKK", "SOXL"):
            outs = []
            for i0 in range(0, len(df) - WINDOW, STEP):
                sl = df.iloc[i0:i0 + WINDOW]
                r, c = run_grid(sl, t, "uncapped", 0.02, k_max=10)
                outs.append((r.terminal, i0, c))
            outs.sort()
            curves[f"{t}_A"] = outs[0][2]
            _, i0, _ = outs[0]
            _, c = run_grid(df.iloc[i0:i0 + WINDOW], t, "capped", 0.02, k_max=10)
            curves[f"{t}_B"] = c

    summary = {k: {"n": len(v), "median": round(float(np.median(v)), 3),
                   "p05": round(float(np.percentile(v, 5)), 3),
                   "worst": round(float(min(v)), 3), "best": round(float(max(v)), 3),
                   "pct_below_-20": round(float(np.mean(np.array(v) <= -0.20)), 3),
                   "pct_ruin": round(float(np.mean(np.array(v) <= -0.50)), 3)}
               for k, v in pooled.items()}

    (OUT / "grid_study.json").write_text(json.dumps(
        {"window_days": WINDOW, "step_days": STEP, "summary": summary,
         "per_ticker": per_ticker}, indent=2))

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    bins = np.linspace(-1.0, 1.5, 60)
    for name, color in (("uncapped", "#7a2e2a"), ("capped", "#1f4e5f"), ("adaptive", "#8a6d1f")):
        ax.hist(np.clip(pooled[name], -1, 1.5), bins=bins, histtype="step", lw=1.6,
                label=f"{name}  (worst {summary[name]['worst']:+.0%}, "
                      f"{summary[name]['pct_ruin']:.0%} ruined)", color=color)
    ax.axvline(0, color="#999", lw=0.8, ls=":")
    ax.set_xlabel("six-month return of the grid")
    ax.set_ylabel("number of grid starts")
    ax.set_title("Every six-month grid start, all four instruments", fontsize=11)
    ax.legend(fontsize=8, frameon=False)
    ax.grid(alpha=0.25, lw=0.5)

    ax = axes[1]
    for key, label, color in (("ARKK_A", "ARKK, uncapped", "#7a2e2a"),
                              ("ARKK_B", "ARKK, capped + 20% stop", "#1f4e5f"),
                              ("SOXL_A", "SOXL, uncapped", "#b98b8a"),
                              ("SOXL_B", "SOXL, capped + 20% stop", "#6f97a3")):
        if key in curves:
            c = curves[key]
            ax.plot(range(len(c)), c.values / EQUITY0, label=label, color=color, lw=1.3)
    ax.axhline(1.0, color="#999", lw=0.8, ls=":")
    ax.set_xlabel("trading days from grid start")
    ax.set_ylabel("equity / starting equity")
    ax.set_title("The worst start for each instrument", fontsize=11)
    ax.legend(fontsize=8, frameon=False)
    ax.grid(alpha=0.25, lw=0.5)

    fig.suptitle("A grid in a trend: the same rule, with and without a stop", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT / "grid_study.png", dpi=160)

    print(json.dumps(summary, indent=2))
    for t in TICKERS:
        if t in per_ticker:
            print(t, {k: per_ticker[t].get(k) for k in ("uncapped", "capped")})


if __name__ == "__main__":
    main()
