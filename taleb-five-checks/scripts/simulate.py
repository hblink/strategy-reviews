#!/usr/bin/env python3
"""The one Monte Carlo behind every ruin number in the article.

Generator: the real daily returns of the product being tested, resampled with
replacement. Free parameter: the fraction of capital put at risk each day.
Ruin: equity under 10% of the starting stake, after which the fund is closed.

One seed, one output, so the chart, the table and the prose cannot disagree.
Writes records/sim.json.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 20211207
N, BETS, DEAD = 10_000, 250, 0.10
SIZES = [1.0, 0.5, 0.25, 0.10, 0.05, 0.02]


def daily_returns(symbol: str) -> np.ndarray:
    bars = json.loads((ROOT / f"data/{symbol}.json").read_text())["bars"]
    c = np.array([b["close"] for b in bars], dtype=float)
    return np.diff(c) / c[:-1]


def run(r: np.ndarray, frac: float, rng):
    draws = rng.choice(r, size=(N, BETS), replace=True)
    eq = np.ones((N, BETS + 1))
    for j in range(BETS):
        eq[:, j + 1] = np.maximum(eq[:, j] * (1 + frac * draws[:, j]), 0.0)
    dead = eq[:, -1] < DEAD
    return {
        "frac_pct": round(frac * 100, 1),
        "ruined": int(dead.sum()),
        "ruined_per_10k": int(dead.sum()),
        "median": round(float(np.median(eq[:, -1])), 3),
        "mean": round(float(eq[:, -1].mean()), 3),
        "p05": round(float(np.percentile(eq[:, -1], 5)), 3),
        "p95": round(float(np.percentile(eq[:, -1], 95)), 3),
        "worst": round(float(eq[:, -1].min()), 3),
        "_eq": eq,
        "_dead": dead,
    }


def summarise(res):
    out = {k: v for k, v in res.items() if not k.startswith("_")}
    return out


def main():
    sv, spy = daily_returns("SVXY"), daily_returns("SPY")
    rng = np.random.default_rng(SEED)

    curve = []
    keep = {}
    for f in SIZES:
        res = run(sv, f, rng)
        curve.append(summarise(res))
        if f in (1.0, 0.10):
            keep[f] = res
    spy_curve = [summarise(run(spy, f, rng)) for f in (1.0, 0.25, 0.10)]

    # percentile fan for the chart, at full size and at a tenth of it
    fan = {}
    for f, res in keep.items():
        eq = res["_eq"]
        fan[f"{int(f*100)}"] = {
            q: np.percentile(eq, q, axis=0).round(4).tolist() for q in (5, 25, 50, 75, 95)
        }

    # a handful of individual lives for the picture
    full = keep[1.0]
    dead_i = np.flatnonzero(full["_dead"])
    alive_i = np.flatnonzero(~full["_dead"])
    sample = {
        "dead": full["_eq"][rng.choice(dead_i, size=min(30, len(dead_i)), replace=False)].round(3).tolist(),
        "alive": full["_eq"][rng.choice(alive_i, size=60, replace=False)].round(3).tolist(),
    }

    # Taleb's replication arithmetic: a study whose true p-value is 0.12.
    # Simulate two-sample t-tests with that effect and count how often the
    # published p lands under 0.05. The share depends on the sample size, so the
    # sweep is reported rather than one number.
    from math import erfc, sqrt

    def effect_for(n, target=0.12):
        lo, hi = 0.0, 2.0
        for _ in range(60):
            d = (lo + hi) / 2
            if erfc(d * sqrt(n / 2) / sqrt(2)) > target:
                lo = d
            else:
                hi = d
        return d

    sweep = []
    for n in (20, 40, 60, 120):
        d = effect_for(n)
        m = 20_000
        a = rng.normal(0, 1, size=(m, n))
        b = rng.normal(d, 1, size=(m, n))
        se = np.sqrt(a.var(axis=1, ddof=1) / n + b.var(axis=1, ddof=1) / n)
        t = (b.mean(axis=1) - a.mean(axis=1)) / se
        pv = np.array([erfc(abs(x) / sqrt(2)) for x in t])
        if n == 60:
            hist, edges = np.histogram(pv, bins=40, range=(0, 1))
            hist_out = {"counts": hist.tolist(), "edges": [round(float(e), 4) for e in edges]}
        sweep.append({
            "n_per_group": n,
            "effect_d": round(float(d), 3),
            "share_below_005_pct": round(float((pv < 0.05).mean() * 100), 1),
            "share_below_001_pct": round(float((pv < 0.01).mean() * 100), 1),
            "median_published_p": round(float(np.median(pv)), 3),
        })
    replication = {"true_p": 0.12, "replications": 20_000, "sweep": sweep, "hist_n60": hist_out}

    out = {
        "seed": SEED,
        "paths": N,
        "bets": BETS,
        "dead_at": DEAD,
        "generator": "SVXY daily returns 2016-12-22..2026-12-21, resampled with replacement",
        "svxy_curve": curve,
        "spy_curve": spy_curve,
        "fan": fan,
        "sample_paths": sample,
        "replication": replication,
    }
    (ROOT / "records" / "sim.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("fan", "sample_paths")}, indent=1))


if __name__ == "__main__":
    main()
