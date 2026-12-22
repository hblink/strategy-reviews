#!/usr/bin/env python3
"""Does the winning parameter survive the next period?

For each of three sub-periods, find the (fast, slow) pair with the best Sharpe
and score that same pair in the other two. If the winner rotates and each winner
gives its advantage back, the "edge" was a parameter, not a phenomenon.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
bars = json.loads((ROOT / "data/SPY.json").read_text())["bars"]
t = np.array([b["time"] for b in bars])
c = np.array([b["close"] for b in bars], dtype=float)


def sma(x, n):
    out = np.full_like(x, np.nan)
    cs = np.cumsum(x)
    out[n - 1:] = (cs[n - 1:] - np.concatenate(([0.0], cs[:-n]))) / n
    return out


def trend(cl, fast, slow):
    f, s = sma(cl, fast), sma(cl, slow)
    sig = np.concatenate(([0.0], (f > s).astype(float)[:-1]))
    r = np.concatenate(([0.0], np.diff(cl) / cl[:-1]))
    return sig * r


def sharpe(r):
    return float(r.mean() / r.std(ddof=1) * np.sqrt(252))


periods = [("2017-2020", "2017-01-01", "2021-01-01"),
           ("2021-2023", "2021-01-01", "2024-01-01"),
           ("2024-2026", "2024-01-01", "2027-01-01")]

slices = {}
for name, a, b in periods:
    m = (t >= np.datetime64(a, "s").astype("int64")) & (t < np.datetime64(b, "s").astype("int64"))
    slices[name] = c[m]

pairs = [(f, s) for f in range(3, 61, 2) for s in range(65, 251, 5) if f < s]

table = {}
for name, series in slices.items():
    scores = {p: sharpe(trend(series, *p)[1:]) for p in pairs}
    best = max(scores, key=scores.get)
    table[name] = {
        "best_pair": list(best),
        "best_sharpe": round(scores[best], 2),
        "sharpe_elsewhere": {},
        "percentile_elsewhere": {},
    }
    for other in slices:
        if other == name:
            continue
        s2 = sharpe(trend(slices[other], *best)[1:])
        all2 = {p: sharpe(trend(slices[other], *p)[1:]) for p in pairs}
        pct = sum(1 for v in all2.values() if v < s2) / len(all2) * 100
        table[name]["sharpe_elsewhere"][other] = round(s2, 2)
        table[name]["percentile_elsewhere"][other] = round(pct, 0)

out = {"periods": table, "pairs_tested": len(pairs)}
(ROOT / "records/rotation.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
