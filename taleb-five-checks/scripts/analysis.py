#!/usr/bin/env python3
"""Measure Taleb's five checks on the terminal's own daily bars.

Every number the article quotes is written to records/record.json here, so the
prose can be checked against a file instead of against the model's memory.

Inputs:  data/*.json  (dumped by marketview-terminal's server/market-data.mjs)
Output:  records/record.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TRADING_DAYS = 252
RNG = np.random.default_rng(20211207)


def bars(symbol: str):
    d = json.loads((DATA / f"{symbol}.json").read_text())
    b = d["bars"]
    return (
        np.array([x["time"] for x in b]),
        np.array([x["close"] for x in b], dtype=float),
    )


def rets(close: np.ndarray) -> np.ndarray:
    return np.diff(close) / close[:-1]


def sharpe(r: np.ndarray) -> float:
    s = r.std(ddof=1)
    return float(r.mean() / s * np.sqrt(TRADING_DAYS)) if s > 0 else 0.0


def max_dd(close: np.ndarray) -> float:
    peak = np.maximum.accumulate(close)
    return float(((close - peak) / peak).min())


# ---------------------------------------------------------------- 1. the tape
spy_t, spy_c = bars("SPY")
spy_r = rets(spy_c)
day = lambda t: np.datetime64(int(t), "s").astype("datetime64[D]").astype(str)

worst_idx = np.argsort(spy_r)[:10]
worst = [
    {"date": day(spy_t[i + 1]), "return_pct": round(float(spy_r[i]) * 100, 2)}
    for i in worst_idx
]
best_idx = np.argsort(spy_r)[-5:][::-1]

# ------------------------------------------------- 2. short-vol, the real one
sv_t, sv_c = bars("SVXY")
sv_r = rets(sv_c)
sv_worst_i = int(np.argmin(sv_r))
sv_worst = {
    "date": day(sv_t[sv_worst_i + 1]),
    "return_pct": round(float(sv_r[sv_worst_i]) * 100, 2),
}
pre = sv_c[: sv_worst_i + 1]
sv_pre = {
    "days_live": int(len(pre)),
    "gain_before_pct": round(float((pre[-1] / pre[0] - 1) * 100), 1),
    "positive_day_share_pct": round(float((sv_r[:sv_worst_i] > 0).mean() * 100), 1),
    "avg_up_day_pct": round(float(sv_r[:sv_worst_i][sv_r[:sv_worst_i] > 0].mean() * 100), 3),
    "avg_down_day_pct": round(float(sv_r[:sv_worst_i][sv_r[:sv_worst_i] < 0].mean() * 100), 3),
}
sv_now = {
    "total_return_pct": round(float((sv_c[-1] / sv_c[0] - 1) * 100), 1),
    "peak_to_now_pct": round(float((sv_c[-1] / sv_c.max() - 1) * 100), 1),
    "skew": round(float(((sv_r - sv_r.mean()) ** 3).mean() / sv_r.std() ** 3), 2),
    "kurtosis": round(float(((sv_r - sv_r.mean()) ** 4).mean() / sv_r.std() ** 4), 2),
}

# ------------------------------------------------------- 3. ruin by bet size
# The simulation lives in simulate.py, one seed, so the chart and the prose
# cannot quote two different numbers.
sim = json.loads((ROOT / "records/sim.json").read_text())
ruin_curve = sim["svxy_curve"]
ruin_spy = sim["spy_curve"]

# --------------------------------------------------------- 4. age of an edge
def sma(x: np.ndarray, n: int) -> np.ndarray:
    out = np.full_like(x, np.nan)
    c = np.cumsum(x)
    out[n - 1 :] = (c[n - 1 :] - np.concatenate(([0.0], c[:-n]))) / n
    return out


def trend_returns(close: np.ndarray, fast=50, slow=200) -> np.ndarray:
    f, s = sma(close, fast), sma(close, slow)
    sig = (f > s).astype(float)
    sig = np.concatenate(([0.0], sig[:-1]))  # read the close, trade the next bar
    r = np.concatenate(([0.0], rets(close)))
    return sig * r


def window(t, c, start, end):
    m = (t >= np.datetime64(start, "s").astype("int64")) & (t < np.datetime64(end, "s").astype("int64"))
    return t[m], c[m]


tr_r = trend_returns(spy_c)
subperiods = [
    ("2017-2020", "2017-01-01", "2021-01-01"),
    ("2021-2023", "2021-01-01", "2024-01-01"),
    ("2024-2026", "2024-01-01", "2027-01-01"),
]
age = []
for label, a, b in subperiods:
    _, c = window(spy_t, spy_c, a, b)
    r = rets(c)
    tr = trend_returns(c)
    age.append({
        "period": label,
        "bars": int(len(r)),
        "spy_sharpe": round(sharpe(r), 2),
        "trend_sharpe": round(sharpe(tr[1:]), 2),
        "spy_return_pct": round(float(c[-1] / c[0] - 1) * 100, 1),
        "trend_return_pct": round(float(np.prod(1 + tr[1:]) - 1) * 100, 1),
        "trend_days_in_market_pct": round(float((tr[1:] != 0).mean() * 100), 0),
    })

# --------------------------------------------------------- 5. search itself
def test_rule(close: np.ndarray, fast: int, slow: int) -> float:
    return sharpe(trend_returns(close, fast, slow)[1:])


split = int(len(spy_c) * 0.70)
is_c, oos_c = spy_c[:split], spy_c[split - 1 :]  # one bar of overlap for the signal
pairs = [(f, s) for f in range(3, 61, 2) for s in range(65, 251, 5) if f < s]
grid = []
for f, s in pairs:
    grid.append({
        "fast": f, "slow": s,
        "is_sharpe": round(test_rule(is_c, f, s), 2),
        "oos_sharpe": round(test_rule(oos_c, f, s), 2),
    })
is_v = np.array([g["is_sharpe"] for g in grid])
oos_v = np.array([g["oos_sharpe"] for g in grid])
best = int(np.argmax(is_v))
search = {
    "rules_tested": len(grid),
    "is_split_date": day(spy_t[split]),
    "is_positive_share_pct": round(float((is_v > 0).mean() * 100), 1),
    "median_is_sharpe": round(float(np.median(is_v)), 2),
    "median_oos_sharpe": round(float(np.median(oos_v)), 2),
    "corr_is_oos": round(float(np.corrcoef(is_v, oos_v)[0, 1]), 2),
    "best_is": grid[best],
    "best_is_oos_rank_pct": round(float((oos_v < oos_v[best]).mean() * 100), 0),
    "is_positive_oos_negative_share_pct": round(
        float(((is_v > 0) & (oos_v < 0)).sum() / max(1, (is_v > 0).sum()) * 100), 1
    ),
    "top10_is_mean_oos": round(float(np.sort(is_v)[-10:].mean()), 2),
    "top10_is_oos_mean": round(float(oos_v[np.argsort(is_v)[-10:]].mean()), 2),
    "grid": sorted(grid, key=lambda g: -g["is_sharpe"])[:25],
}

# --------------------------------------------------------------- the summary
record = {
    "source": "marketview-terminal server/market-data.mjs (Yahoo daily bars)",
    "window": {"spy": [day(spy_t[0]), day(spy_t[-1])], "bars": int(len(spy_c))},
    "spy": {
        "avg_day_pct": round(float(spy_r.mean()) * 100, 3),
        "median_day_pct": round(float(np.median(spy_r)) * 100, 3),
        "positive_day_share_pct": round(float((spy_r > 0).mean() * 100), 1),
        "worst_day_pct": round(float(spy_r.min()) * 100, 2),
        "worst_day_date": day(spy_t[int(np.argmin(spy_r)) + 1]),
        "worst_day_x3_pct": round(float(spy_r.min()) * 3 * 100, 1),
        "best_day_pct": round(float(spy_r.max()) * 100, 2),
        "max_drawdown_pct": round(max_dd(spy_c) * 100, 1),
        "total_return_pct": round(float((spy_c[-1] / spy_c[0] - 1) * 100), 1),
        "sharpe": round(sharpe(spy_r), 2),
        "skew": round(float(((spy_r - spy_r.mean()) ** 3).mean() / spy_r.std() ** 3), 2),
        "worst10": worst,
        "best5": [{"date": day(spy_t[i + 1]), "return_pct": round(float(spy_r[i]) * 100, 2)} for i in best_idx],
        "days_worse_than_minus3_pct": int((spy_r < -0.03).sum()),
        "share_of_days_that_are_the_worst_1pct": round(float(len(spy_r) * 0.01), 0),
    },
    "svxy": {"worst_day": sv_worst, "before": sv_pre, "since": sv_now},
    "ruin": {"svxy": ruin_curve, "spy": ruin_spy, "paths": 10_000, "bets": 250, "dead_at": 0.10},
    "age_of_edge": age,
    "search": search,
}

(ROOT / "records" / "grid.json").write_text(json.dumps(grid))
(ROOT / "records" / "record.json").write_text(json.dumps(record, indent=1))
print(json.dumps({k: v for k, v in record.items() if k != "search"}, indent=1)[:6000])
print("\nSEARCH:", json.dumps({k: v for k, v in search.items() if k != "grid"}, indent=1))
