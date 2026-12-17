#!/usr/bin/env python3
"""Reproduce the CoinFlipEA luck experiment: N seeds, one search, three rules.

This is the same experiment LuckBarAudit.mq5 runs on the pass files MT5 writes, done
here on bars we can hold to account. The advisor is replayed exactly: entries at bars
0, hold, 2*hold, ... at the bar open, direction from SplitMix64(seed) with one draw per
entry, flat P&L in dollars per 0.01 lot (1 oz), a fixed cost per round trip.

usage: python3 coinflip_luck.py [--seeds 500] [--searches 200] [--hold 24] [--cost 0.08]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MASK = np.uint64(0xFFFFFFFFFFFFFFFF)
GAMMA = np.uint64(0x9E3779B97F4A7C15)
M1 = np.uint64(0xBF58476D1CE4E5B9)
M2 = np.uint64(0x94D049BB133111EB)
S30 = np.uint64(30)
S27 = np.uint64(27)
S31 = np.uint64(31)
TOP = np.uint64(1) << np.uint64(63)


def mix64(z: np.ndarray) -> np.ndarray:
    z = (z ^ (z >> S30)) * M1
    z = (z ^ (z >> S27)) * M2
    return z ^ (z >> S31)


def directions(seeds: np.ndarray, draws: int) -> np.ndarray:
    """+1 for long, -1 for short: the top bit of the k-th draw, seed hashed first."""
    state = mix64(seeds.astype(np.uint64))
    out = np.empty((len(seeds), draws), dtype=np.int8)
    for k in range(draws):
        state = state + GAMMA
        word = mix64(state)
        out[:, k] = np.where((word & TOP) != np.uint64(0), 1, -1)
    return out


def directions_lcg(seeds: np.ndarray, draws: int) -> np.ndarray:
    """The plain port's Lehmer coin: 48271 * state mod 2^31-1, top bit decides."""
    P = 2147483647
    state = (16807 * seeds.astype(np.int64)) % P
    state = np.where(state == 0, 1, state)
    out = np.empty((len(seeds), draws), dtype=np.int8)
    for k in range(draws):
        state = (48271 * state) % P
        out[:, k] = np.where(state > 1073741823, 1, -1)
    return out


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", default=str(HERE / "data" / "gold-1h.json"))
    ap.add_argument("--end", default="2026-10-28")
    ap.add_argument("--hold", type=int, default=24)
    ap.add_argument("--seeds", type=int, default=500)
    ap.add_argument("--searches", type=int, default=200)
    ap.add_argument("--cost", type=float, default=0.08, help="USD per round trip on 0.01 lot")
    ap.add_argument("--chunk", type=int, default=2000)
    ap.add_argument("--rng", default="splitmix64", choices=["splitmix64", "lcg"])
    ap.add_argument("--out", default=str(HERE / "out" / "coinflip-luck.json"))
    args = ap.parse_args()

    bars = json.loads(Path(args.bars).read_text())
    bars = [b for b in bars if b["time"] <= np.datetime64(args.end).astype("datetime64[ms]").astype("int64")]
    opens = np.array([b["open"] for b in bars], dtype=float)
    n = len(opens)

    hold = args.hold
    entry_bars = np.arange(0, n - hold, hold)
    exits = entry_bars + hold
    # MQL5 "open prices only": entry and exit both at the bar open
    ret = opens[exits] - opens[entry_bars]
    trades = len(entry_bars)

    total = args.seeds * args.searches
    tstat = np.empty(total, dtype=float)
    for start in range(0, total, args.chunk):
        stop = min(start + args.chunk, total)
        seeds = np.arange(start + 1, stop + 1, dtype=np.uint64)
        dirs = (directions(seeds, trades) if args.rng == "splitmix64" else directions_lcg(seeds, trades)).astype(float)
        pnl = dirs * ret[None, :] - args.cost
        mean = pnl.mean(axis=1)
        sd = pnl.std(axis=1, ddof=1)
        tstat[start:stop] = mean / sd * math.sqrt(trades)

    best = tstat.reshape(args.searches, args.seeds).max(axis=1)
    rules = {
        "textbook t = 1.96": 1.96,
        "luck bar sqrt(2 ln N)": math.sqrt(2 * math.log(args.seeds)),
        "Bonferroni one-sided 5%": _norm_ppf(1 - 0.05 / args.seeds),
    }

    table = []
    for name, rule in rules.items():
        passed = int((best > rule).sum())
        lo, hi = wilson(passed, args.searches)
        table.append(
            {
                "rule": name,
                "threshold": round(rule, 4),
                "passed": passed,
                "searches": args.searches,
                "pct": round(100 * passed / args.searches, 2),
                "ci95": [round(100 * lo, 2), round(100 * hi, 2)],
            }
        )

    payload = {
        "experiment": "CoinFlipEA: N seeds, best t per search, three decision rules",
        "rng": args.rng,
        "source": {
            "code": "https://www.mql5.com/en/code/81034",
            "article": "https://www.mql5.com/en/articles/25662",
            "author": "Robit Napit",
        },
        "bars": {
            "file": Path(args.bars).name,
            "symbol": "GC=F hourly (Yahoo front-month gold futures)",
            "from": str(np.datetime64(int(bars[0]["time"]), "ms")),
            "to": str(np.datetime64(int(bars[-1]["time"]), "ms")),
            "count": n,
        },
        "model": {
            "hold_bars": hold,
            "trades_per_pass": trades,
            "entry_bars": [int(entry_bars[0]), int(entry_bars[1]), int(entry_bars[-1])],
            "cost_per_round_trip_usd": args.cost,
            "lot": 0.01,
            "usd_per_dollar_move": 1.0,
            "fill": "bar open, entry and exit (MQL5 open-prices-only semantics)",
        },
        "searches": args.searches,
        "seeds_per_search": args.seeds,
        "passes": total,
        "t_distribution": {
            "mean": round(float(tstat.mean()), 3),
            "sd": round(float(tstat.std(ddof=1)), 3),
            "min": round(float(tstat.min()), 3),
            "max": round(float(tstat.max()), 3),
        },
        "best_t_per_search": {
            "min": round(float(best.min()), 3),
            "median": round(float(np.median(best)), 3),
            "max": round(float(best.max()), 3),
        },
        "rules": table,
        "best_t_per_search_values": [round(float(v), 3) for v in best],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")

    print(f"{n} bars, {trades} trades per pass, {total} passes")
    print(f"per-pass t: mean {tstat.mean():.2f}, sd {tstat.std(ddof=1):.2f}")
    print(f"best t per search: min {best.min():.2f}, median {np.median(best):.2f}, max {best.max():.2f}")
    for row in table:
        print(f"  {row['rule']:<26} {row['threshold']:.2f} : {row['passed']:3d} of {row['searches']} "
              f"= {row['pct']:5.1f}% (95% {row['ci95'][0]:.1f}-{row['ci95'][1]:.1f}%)")
    print(f"wrote {out}")
    return 0


def _norm_ppf(p: float) -> float:
    """Inverse standard normal CDF by bisection on erfc (no scipy in the sandbox)."""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 0.5 * math.erfc(-mid / math.sqrt(2))
        if cdf < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


if __name__ == "__main__":
    raise SystemExit(main())
