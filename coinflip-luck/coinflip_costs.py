#!/usr/bin/env python3
"""What a spread does to the luck bar: the same experiment at several costs.

The advisor's native environment always charges something to cross the book, and
the article that published it ran the tester with a symbol spread plus a
commission. The study's own cost model is a single number, 0.08 USD per round
trip on 0.01 lot, which is the commission and nothing else. This script asks the
only question that matters for the conclusion: does paying the spread make luck
*less* likely to clear the three rules, or more?

It reuses `coinflip_luck.py`'s coin and replay unchanged — the directions, the
entry bars, the t-statistic — and varies one number. Nothing about the bars, the
window or the hold changes between rows, so a difference between two rows is the
cost and nothing else. The Deflated Sharpe Ratio is rebuilt exactly as
`coinflip_compare.py` builds it, so the published rejections can be read against
the sweep directly.

usage: python3 coinflip_costs.py [--seeds 500] [--searches 200] [--hold 24]
                                 [--costs 0.08,0.28,0.38,0.58,1.08]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

import coinflip_luck as cl

HERE = Path(__file__).resolve().parent

# What the numbers mean, in the instrument the advisor trades: 0.01 lot of gold
# is one troy ounce, so one dollar of cost per round trip is one dollar per
# ounce crossed. Commission 0.08 is the article's; a spot XAUUSD spread of 0.20
# to 0.35 is ordinary, 1.00 is a news print.
COST_NOTES = {
    0.08: "commission only (the study's own model)",
    0.28: "commission + 0.20 spread",
    0.38: "commission + 0.30 spread",
    0.58: "commission + 0.50 spread",
    1.08: "commission + 1.00 spread (news print)",
}


def skew_kurt(x: np.ndarray) -> tuple[float, float]:
    m = x.mean()
    d = x - m
    s2 = (d * d).mean()
    return float((d ** 3).mean() / s2 ** 1.5), float((d ** 4).mean() / s2 ** 2)


def run(bars: list[dict], hold: int, seeds: int, searches: int, cost: float) -> dict:
    opens = np.array([b["open"] for b in bars], dtype=float)
    n = len(opens)
    entry_bars = np.arange(0, n - hold, hold)
    exits = entry_bars + hold
    ret = opens[exits] - opens[entry_bars]
    trades = len(entry_bars)

    total = seeds * searches
    tstat = np.empty(total, dtype=float)
    means = np.empty(total, dtype=float)
    sds = np.empty(total, dtype=float)
    for start in range(0, total, 2000):
        stop = min(start + 2000, total)
        ids = np.arange(start + 1, stop + 1, dtype=np.uint64)
        dirs = cl.directions(ids, trades).astype(float)
        pnl = dirs * ret[None, :] - cost
        means[start:stop] = pnl.mean(axis=1)
        sds[start:stop] = pnl.std(axis=1, ddof=1)
        tstat[start:stop] = means[start:stop] / sds[start:stop] * math.sqrt(trades)

    t2 = tstat.reshape(searches, seeds)
    m2 = means.reshape(searches, seeds)
    s2 = sds.reshape(searches, seeds)
    best = t2.max(axis=1)

    rules = {
        "textbook t = 1.96": 1.96,
        "luck bar sqrt(2 ln N)": math.sqrt(2 * math.log(seeds)),
        "Bonferroni one-sided 5%": cl._norm_ppf(1 - 0.05 / seeds),
    }
    rows = []
    for name, rule in rules.items():
        passed = int((best > rule).sum())
        lo, hi = cl.wilson(passed, searches)
        rows.append(
            {
                "rule": name,
                "threshold": round(rule, 4),
                "passed": passed,
                "pct": round(100 * passed / searches, 2),
                "ci95": [round(100 * lo, 2), round(100 * hi, 2)],
            }
        )

    # Deflated Sharpe Ratio, per search, exactly as coinflip_compare.py builds it:
    # the winner's per-trade Sharpe against the expected maximum of N = 500 iid
    # trials, corrected for the winner's own skew and kurtosis.
    g = 0.5772156649015329
    dsr, srs, stars = [], [], []
    for s in range(searches):
        k = int(np.argmax(t2[s]))
        sr = float(m2[s, k] / s2[s, k])
        v = float((m2[s] / s2[s]).var(ddof=1))
        star = math.sqrt(v) * ((1 - g) * cl._norm_ppf(1 - 1 / seeds)
                               + g * cl._norm_ppf(1 - 1 / (seeds * math.e)))
        pnl = cl.directions(np.array([s * seeds + k + 1], dtype=np.uint64), trades).astype(float)[0] * ret - cost
        g3, g4 = skew_kurt(pnl)
        den = math.sqrt(max(1 - g3 * sr + (g4 - 1) / 4 * sr * sr, 1e-12))
        z = (sr - star) * math.sqrt(trades - 1) / den
        dsr.append(0.5 * math.erfc(-z / math.sqrt(2)))
        srs.append(sr)
        stars.append(star)

    return {
        "cost_per_round_trip_usd": cost,
        "note": COST_NOTES.get(round(cost, 2), ""),
        "rules": rows,
        "per_pass_t": {
            "mean": round(float(tstat.mean()), 3),
            "sd": round(float(tstat.std(ddof=1)), 3),
        },
        "best_t": {
            "min": round(float(best.min()), 3),
            "median": round(float(np.median(best)), 3),
            "max": round(float(best.max()), 3),
        },
        "winner_sharpe": {
            "median": round(float(np.median(srs)), 4),
            "max": round(float(np.max(srs)), 4),
            "deflated_hurdle_median": round(float(np.median(stars)), 4),
        },
        "dsr": {
            "median": round(float(np.median(dsr)), 4),
            "max": round(float(np.max(dsr)), 4),
            "searches_with_dsr_gt_0.95": int(np.sum(np.array(dsr) > 0.95)),
        },
        "best_t_values": [round(float(v), 3) for v in best],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", default=str(HERE / "data" / "gold-1h.json"))
    ap.add_argument("--end", default="2026-10-28")
    ap.add_argument("--hold", type=int, default=24)
    ap.add_argument("--seeds", type=int, default=500)
    ap.add_argument("--searches", type=int, default=200)
    ap.add_argument("--costs", default="0.08,0.28,0.38,0.58,1.08")
    ap.add_argument("--out", default=str(HERE / "coinflip-costs.json"))
    args = ap.parse_args()

    bars = json.loads(Path(args.bars).read_text())
    bars = [b for b in bars if b["time"] <= np.datetime64(args.end).astype("datetime64[ms]").astype("int64")]

    costs = [float(c) for c in args.costs.split(",")]
    rows = [run(bars, args.hold, args.seeds, args.searches, c) for c in costs]

    payload = {
        "experiment": "CoinFlipEA: the luck bar at several per-round-trip costs",
        "rng": "splitmix64",
        "source": {
            "code": "https://www.mql5.com/en/code/81034",
            "article": "https://www.mql5.com/en/articles/25662",
            "author": "Robit Napit",
        },
        "bars": {
            "symbol": "GC=F hourly (Yahoo front-month gold futures)",
            "count": len(bars),
            "trades_per_pass": int(len(np.arange(0, len(bars) - args.hold, args.hold))),
        },
        "searches": args.searches,
        "seeds_per_search": args.seeds,
        "rows": rows,
    }
    Path(args.out).write_text(json.dumps(payload, indent=2) + "\n")

    print(f"{len(bars)} bars, {payload['bars']['trades_per_pass']} trades per pass, {args.seeds * args.searches} passes per row")
    print(f"{'cost':>6}  {'t=1.96':>7}  {'luck bar':>8}  {'Bonferroni':>10}  "
          f"{'best t':>7}  {'SR med':>7}  {'SR max':>7}  {'hurdle':>7}  {'DSR med':>8}  {'DSR max':>7}  {'DSR>0.95':>8}")
    for row in rows:
        r = {x["rule"]: x for x in row["rules"]}
        print(
            f"{row['cost_per_round_trip_usd']:>6.2f}  "
            f"{r['textbook t = 1.96']['pct']:>6.1f}%  "
            f"{r['luck bar sqrt(2 ln N)']['pct']:>7.1f}%  "
            f"{r['Bonferroni one-sided 5%']['pct']:>9.1f}%  "
            f"{row['best_t']['median']:>7.2f}  "
            f"{row['winner_sharpe']['median']:>7.4f}  "
            f"{row['winner_sharpe']['max']:>7.4f}  "
            f"{row['winner_sharpe']['deflated_hurdle_median']:>7.4f}  "
            f"{row['dsr']['median']:>8.4f}  "
            f"{row['dsr']['max']:>7.4f}  "
            f"{row['dsr']['searches_with_dsr_gt_0.95']:>5d}/200"
        )
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
