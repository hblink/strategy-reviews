"""Benchmark the published numbers against passive alternatives, including a
volatility-matched QQQ position (Chan, Quantitative Trading 2e, ch. 3 examples 3.4-3.5;
Moskowitz-Ooi-Pedersen, Time Series Momentum, sec. 4.1, scale the passive long to the
same ex ante volatility)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent


def load(ticker: str) -> tuple[np.ndarray, np.ndarray]:
    bars = json.loads((HERE / f"bar_{ticker}.json").read_text())["bars"]
    bars = [b for b in bars if b.get("adjClose") and b["time"] >= 1262304000]  # 2010-01-01
    px = np.array([b["adjClose"] for b in bars], dtype=float)
    return np.array([b["time"] for b in bars]), px


def stats(daily: np.ndarray) -> dict:
    eq = np.cumprod(1 + daily)
    yrs = len(daily) / 252
    cagr = eq[-1] ** (1 / yrs) - 1
    vol = daily.std(ddof=1) * np.sqrt(252)
    sharpe = daily.mean() / daily.std(ddof=1) * np.sqrt(252)
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1).min())
    return {"cagr": float(cagr), "vol": float(vol), "sharpe": float(sharpe), "maxdd": mdd,
            "years": float(yrs), "n": int(len(daily)),
            "se_sharpe": float(np.sqrt((1 + 0.5 * sharpe ** 2) / yrs))}


out: dict[str, dict] = {}
series = {}
for t in ("QQQ", "SPY", "QLD"):
    _, px = load(t)
    r = np.diff(px) / px[:-1]
    series[t] = r
    out[t] = stats(r)

# volatility-matched passive QQQ: constant weight w in QQQ, rest in cash at 0%
target_vol = 0.0884 / 0.98  # the combined line's implied volatility
w = target_vol / out["QQQ"]["vol"]
out["QQQ_volmatched"] = {**stats(w * series["QQQ"]), "weight": float(w)}

# same idea against a drawdown target instead of a vol target
w_dd = 0.15 / abs(out["QQQ"]["maxdd"])
out["QQQ_ddmatch"] = {**stats(w_dd * series["QQQ"]), "weight": float(w_dd)}

# the two published lines, from the chart's own figures
out["published_trend_only"] = {"cagr": 0.0643, "vol": 0.0643 / 0.85, "sharpe": 0.85,
                               "maxdd": -0.1371, "equity": 336689}
out["published_combined"] = {"cagr": 0.0884, "vol": 0.0884 / 0.98, "sharpe": 0.98,
                             "maxdd": -0.1500, "equity": 521124}

# t-statistics for the published Sharpes over 17 years
for k in ("published_trend_only", "published_combined"):
    out[k]["t_stat"] = out[k]["sharpe"] * np.sqrt(17.0)

(HERE / "benchmarks.json").write_text(json.dumps(out, indent=2))
for k, v in out.items():
    print(f"{k:22s} CAGR {v['cagr']*100:6.2f}%  vol {v['vol']*100:5.2f}%  "
          f"Sharpe {v['sharpe']:.2f}  maxDD {v['maxdd']*100:7.2f}%"
          + (f"  w={v['weight']:.3f}" if "weight" in v else ""))
