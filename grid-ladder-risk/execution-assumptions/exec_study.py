#!/usr/bin/env python3
"""Rerun the grid-ladder-risk backtest under the execution models of arXiv 2612.42444v1.

The published study (hblink/strategy-reviews, grid-ladder-risk) acts once per daily bar at
the bar CLOSE: a buy triggers when close <= last_fill*(1-s) and fills AT that close. The
paper's point is that a resting limit order fills AT ITS OWN PRICE, only when the market
trades through it. We keep the strategy rule identical and vary only the execution model:

  close        published model: trigger on the close, fill at the close (a market order at
               the close, not the resting ladder the study describes)
  touch_close  trigger on the bar's low (the level really traded), fill at the close
  touch        paper base rule on bars: fills at P on a touch, or at the open if the
               market gaps through P (bar-data analogue of a marketable limit)
  strict       paper strict rule: requires a one-tick trade-through; gap-throughs fill
               at the open rather than being granted the resting price

Usage: python3 exec_study.py 1d|1h
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "out"
OUT.mkdir(parents=True, exist_ok=True)

TICKERS = ["TQQQ", "SOXL", "ARKK", "SPY"]
COST = 0.0005
EQUITY0 = 100_000.0
UNIT_FRAC = 0.10
HARD_STOP = 0.20
WINDOW, STEP = 252, 63
TICK = 0.01
MODELS = ["close", "touch_close", "touch", "strict"]
SPACING = 0.02
K_MAX = 20
TF = sys.argv[1] if len(sys.argv) > 1 else "1d"
MARKOUTS = {"1d": (1, 5, 20), "1h": (1, 4, 24)}[TF]


def load(ticker: str, tf: str) -> pd.DataFrame:
    df = pd.read_csv(DATA / f"{ticker}_{tf}.csv")
    df["time"] = pd.to_datetime(df["time"])
    return df.dropna(subset=["close"]).sort_values("time").reset_index(drop=True)


def atr_pct(df: pd.DataFrame, n: int = 20) -> np.ndarray:
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([(h - l), (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return (tr.rolling(n).mean() / c).fillna(0.0).to_numpy(float)


@dataclass
class Run:
    ret: float
    terminal: float
    max_dd: float
    trades: int
    levels_max: int
    fills: list  # (side, bar_index, level, fill, gap_bps)


def run_grid(df: pd.DataFrame, model: str, spacing: float = SPACING, k_max: int = K_MAX,
             adaptive: bool = False, stop: bool = True) -> Run:
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    px = df["close"].to_numpy(float)
    atr = atr_pct(df) if adaptive else None

    unit = UNIT_FRAC * EQUITY0
    cash = EQUITY0
    tranches: list[float] = []
    fills: list = []
    last_fill = px[0]
    levels_max, trades = 0, 0
    peak, max_dd = EQUITY0, 0.0
    eq_curve = np.empty(len(px))
    stopped = False

    qty = unit / px[0]
    cash -= qty * px[0] * (1 + COST)
    tranches.append(px[0] * (1 + COST))
    trades += 1

    for i in range(1, len(px)):
        p = px[i]
        if not stopped:
            s = spacing if not adaptive else max(0.005, 0.5 * atr[i])
            lbuy = last_fill * (1 - s)
            lsell = last_fill * (1 + s)

            if model == "close":
                buy_hit, buy_px = (p <= lbuy), p
                sell_hit, sell_px = (p >= lsell), p
            elif model == "touch_close":
                buy_hit, buy_px = (l[i] <= lbuy), p
                sell_hit, sell_px = (h[i] >= lsell), p
            elif model == "touch":
                buy_hit, buy_px = (l[i] <= lbuy), (o[i] if o[i] < lbuy else lbuy)
                sell_hit, sell_px = (h[i] >= lsell), (o[i] if o[i] > lsell else lsell)
            elif model == "strict":
                buy_hit, buy_px = (l[i] < lbuy - TICK), (o[i] if o[i] < lbuy else lbuy)
                sell_hit, sell_px = (h[i] > lsell + TICK), (o[i] if o[i] > lsell else lsell)
            else:
                raise ValueError(model)

            if buy_hit and len(tranches) < k_max and cash > unit:
                q = unit / buy_px
                cash -= q * buy_px * (1 + COST)
                tranches.append(buy_px * (1 + COST))
                last_fill = buy_px
                trades += 1
                fills.append(("buy", i, lbuy, buy_px,
                              (lbuy - o[i]) / lbuy * 1e4 if o[i] < lbuy else 0.0))
            elif sell_hit and tranches:
                e = tranches.pop()
                q = unit / e
                cash += q * sell_px * (1 - COST)
                trades += 1
                fills.append(("sell", i, lsell, sell_px,
                              (o[i] - lsell) / lsell * 1e4 if o[i] > lsell else 0.0))

            mtm = cash + sum((unit / e) * p for e in tranches)
            if stop and mtm <= EQUITY0 * (1 - HARD_STOP):
                cash += sum((unit / e) * p * (1 - COST) for e in tranches)
                trades += len(tranches)
                tranches = []
                stopped = True

        eq = cash + sum((unit / e) * p for e in tranches)
        eq_curve[i] = eq
        levels_max = max(levels_max, len(tranches))
        peak = max(peak, eq)
        max_dd = min(max_dd, eq / peak - 1)

    eq_curve[0] = EQUITY0
    return Run(ret=float(eq_curve[-1] / EQUITY0 - 1), terminal=float(eq_curve[-1]),
               max_dd=float(max_dd), trades=int(trades), levels_max=int(levels_max),
               fills=fills)


def summarise(arr: np.ndarray) -> dict:
    return {"n": int(arr.size), "median": round(float(np.median(arr)), 4),
            "mean": round(float(arr.mean()), 4),
            "p05": round(float(np.percentile(arr, 5)), 4),
            "worst": round(float(arr.min()), 4), "best": round(float(arr.max()), 4),
            "pct_below_-20": round(float((arr <= -0.20).mean()), 4),
            "pct_ruin": round(float((arr <= -0.50).mean()), 4)}


def clustered_se(vals: np.ndarray, clusters: np.ndarray) -> float:
    df = pd.DataFrame({"v": vals, "c": clusters})
    g = df.groupby("c")["v"]
    n, k = len(vals), g.ngroups
    if k < 2:
        return float("nan")
    mean = vals.mean()
    ss = sum(len(x) ** 2 * (x.mean() - mean) ** 2 for _, x in g)
    return float(np.sqrt(ss / (n ** 2) * k / (k - 1)))


def main() -> None:
    res = {"spec": {"source_study": "hblink/strategy-reviews/grid-ladder-risk",
                    "paper": "arXiv 2612.42444v1", "timeframe": TF,
                    "spacing": SPACING, "k_max": K_MAX, "unit_frac": UNIT_FRAC,
                    "cost_bps_side": COST * 1e4, "tick_usd": TICK,
                    "window_bars_daily": WINDOW, "step_bars_daily": STEP,
                    "models": MODELS, "markout_bars": MARKOUTS,
                    "note": "one action per bar in every model; windows are the published "
                            "daily windows, applied as calendar ranges at hourly frequency"}}
    res["research_gates"] = {
        "notebooklm": {"status": "complete_doctrine_capture",
                       "notebook_title": "Grid Trading Backtest",
                       "notebook_id": "dca40113-bce4-4993-a7b6-99e14ecb9b3c",
                       "source_count": 5,
                       "answer_summary": "Doctrine points most directly to close-only fill optimism and average-down tail risk; the 3 bp touch-versus-strict gap modestly aligns with fees/slippage, while boundary failure is plausible but not isolated. Sources do not prove causation. OHLC cannot establish queue priority or market impact, and transfer from minute BTC/ETH DGT to ETF bars is unproven.",
                       "capture_file": "notebook_grid_doctrine_capture.md",
                       "caveat": "NotebookLM doctrine is not statistical evidence; the earlier answer is partially captured, while the post-measurement answer is captured in full. No search results were imported."},
        "required_model": {"status": "unavailable",
                           "model": "nvidia/nemotron-3-super-120b-a12b",
                           "reason": "OpenRouter returned HTTP 402 insufficient credits, including on a minimal request; no model analysis was used."},
        "verdict": "doctrine captured; no causal verdict — measured OHLC sensitivity is provisional, not validation"
    }
    variants = (("uncapped", False, False), ("capped", False, True), ("adaptive", True, True))
    pooled = {m: {v[0]: [] for v in variants} for m in MODELS}
    pooled_bench = []
    starts = {m: [] for m in MODELS}
    per_ticker: dict = {}
    marks = {m: [] for m in MODELS}      # per-fill markouts, pooled across tickers
    slips = {m: [] for m in MODELS}

    for t in TICKERS:
        d1 = load(t, "1d")
        fine = load(t, TF)
        idx = [i0 for i0 in range(0, len(d1) - WINDOW, STEP)]
        per_ticker[t] = {"bars": len(d1), "first": str(d1["time"].iloc[0].date()),
                         "last": str(d1["time"].iloc[-1].date()),
                         "buyhold": round(float(d1["close"].iloc[-1] / d1["close"].iloc[0] * (1 - COST) ** 2 - 1), 3),
                         "windows": len(idx)}
        windows = []
        ticker_bench = []
        for i0 in idx:
            a, b = d1["time"].iloc[i0], d1["time"].iloc[i0 + WINDOW - 1]
            sl = d1.iloc[i0:i0 + WINDOW] if TF == "1d" else \
                fine[(fine["time"] >= a) & (fine["time"] <= b)].reset_index(drop=True)
            windows.append((str(a.date()), sl))
            ticker_bench.append(float(sl["close"].iloc[-1] / sl["close"].iloc[0] * (1 - COST) ** 2 - 1))
        pooled_bench.extend(ticker_bench)
        per_ticker[t]["buyhold_window"] = summarise(np.asarray(ticker_bench))
        for m in MODELS:
            for name, adapt, stop in variants:
                rets = []
                for start, sl in windows:
                    r = run_grid(sl, m, adaptive=adapt, stop=stop)
                    rets.append(r.ret)
                    pooled[m][name].append(r.ret)
                    if name == "uncapped":
                        starts[m].append(f"{t}:{start}")
                        cl = sl["close"].to_numpy(float)
                        for side, i, level, fill, gap in r.fills:
                            sgn = 1.0 if side == "buy" else -1.0
                            row = [str(pd.Timestamp(sl["time"].iloc[i]).date()), side, level, fill, gap]
                            for hz in MARKOUTS:
                                row.append(sgn * (cl[min(i + hz, len(cl) - 1)] / fill - 1) * 1e4 if i + hz < len(cl) else np.nan)
                            marks[m].append(row)
                            slips[m].append(sgn * (fill - level) / level * 1e4)
                per_ticker[t][f"{m}_{name}"] = summarise(np.array(rets))

    res["per_ticker"] = per_ticker
    res["benchmark"] = {"same_capital_buy_and_hold": summarise(np.asarray(pooled_bench)),
                         "basis": "each identical ticker/window, fully invested at first close and exited at final close; 5 bp each side"}
    res["pooled"] = {}
    for m in MODELS:
        for name, _, _ in variants:
            a = np.array(pooled[m][name])
            s = summarise(a)
            s["window_start_clustered_se"] = round(clustered_se(a, np.array(starts[m])), 4)
            s["median_excess_vs_buyhold"] = round(float(np.median(a - np.asarray(pooled_bench))), 4)
            s["mean_excess_vs_buyhold"] = round(float(np.mean(a - np.asarray(pooled_bench))), 4)
            res["pooled"][f"{m}_{name}"] = s

    # fill diagnostics (pooled over tickers, uncapped runs)
    res["fills"] = {}
    for m in MODELS:
        rows = marks[m]
        if not rows:
            continue
        df = pd.DataFrame(rows, columns=["day", "side", "level", "fill", "gap_bps"] +
                          [f"mo{h}" for h in MARKOUTS])
        ent = {"n_fills": int(len(df)), "buys": int((df.side == "buy").sum()),
               "sells": int((df.side == "sell").sum()),
               "fills_per_window": round(len(df) / (len(TICKERS) * 36), 2),
               "slip_vs_level_bps": round(float(np.mean(slips[m])), 2),
               "slip_buy_bps": round(float(np.mean([s for s, sd in zip(slips[m], df.side) if sd == "buy"])), 2) if (df.side == "buy").any() else None,
               "slip_sell_bps": round(float(np.mean([s for s, sd in zip(slips[m], df.side) if sd == "sell"])), 2) if (df.side == "sell").any() else None,
               "gap_fill_share": round(float((df.gap_bps > 0).mean()), 3)}
        for h in MARKOUTS:
            keep = df[f"mo{h}"].notna()
            v = df.loc[keep, f"mo{h}"].to_numpy()
            cl = df.loc[keep, "day"].to_numpy()
            ent[f"markout_{h}_bps"] = round(float(v.mean()), 2)
            ent[f"markout_{h}_day_clustered_se"] = round(clustered_se(v, cl), 2)
        res["fills"][m] = ent

    u = np.array(pooled["close"]["uncapped"])
    a = np.array(pooled["close"]["adaptive"])
    res["spread_test"] = {
        "strategy_spread_median_abs": round(float(np.median(np.abs(u - a))), 4),
        "model_spread_close_vs_touch_median_abs": round(
            float(np.median(np.abs(np.array(pooled["close"]["uncapped"]) - np.array(pooled["touch"]["uncapped"])))), 4),
        "model_spread_close_vs_strict_median_abs": round(
            float(np.median(np.abs(np.array(pooled["close"]["uncapped"]) - np.array(pooled["strict"]["uncapped"])))), 4),
        "sign_flips": int(sum(1 for x, y in zip(pooled["close"]["uncapped"], pooled["touch"]["uncapped"]) if (x > 0) != (y > 0))),
    }

    (OUT / f"exec_study_{TF}.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res["pooled"], indent=1))
    print(json.dumps(res["fills"], indent=1))
    print(json.dumps(res["spread_test"], indent=1))


if __name__ == "__main__":
    main()
