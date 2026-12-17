#!/usr/bin/env python3
"""Side-by-side comparison of the two coins: exact SplitMix64 port vs plain Lehmer port.

Reads the two luck runs (out/coinflip-luck.json, out/coinflip-luck-lcg.json), re-derives the
per-pass t-statistics from the same code path, and adds what a fixed luck bar cannot say:

  * the nominal pass rate a bar implies under independent trials, next to the observed rate;
  * the effective number of trials implied by the correlation of the direction vectors;
  * the Deflated Sharpe Ratio of each search's winner, with N = seeds per search, V[SR_n]
    measured across the trials of that search, skew and kurtosis of the winner's returns
    (Bailey & Lopez de Prado, "The Deflated Sharpe Ratio", as cited in the notebook
    "Secrets of the Trading Pros").

usage: python3 coinflip_compare.py [--out out/coinflip-compare.json]
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import coinflip_luck as cl

HERE = Path(__file__).resolve().parent
BARS = HERE / "data" / "gold-1h.json"
END = "2026-10-28"
HOLD = 24
COST = 0.08
SEEDS = 500
SEARCHES = 200
BARS_PER_TRADE = 24


def norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def load_bars() -> tuple[np.ndarray, np.ndarray]:
    bars = json.loads(BARS.read_text())
    bars = [b for b in bars if b["time"] <= np.datetime64(END).astype("datetime64[ms]").astype("int64")]
    opens = np.array([b["open"] for b in bars], dtype=float)
    entry = np.arange(0, len(opens) - HOLD, HOLD)
    return opens, opens[entry + HOLD] - opens[entry]


def passes(rng: str, ret: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per-pass t, per-pass mean and sd of P&L, in the same order the luck run used."""
    total = SEEDS * SEARCHES
    trades = len(ret)
    t = np.empty(total)
    mean = np.empty(total)
    sd = np.empty(total)
    chunk = 2000
    fn = cl.directions if rng == "splitmix64" else cl.directions_lcg
    for start in range(0, total, chunk):
        stop = min(start + chunk, total)
        seeds = np.arange(start + 1, stop + 1, dtype=np.uint64)
        pnl = fn(seeds, trades).astype(float) * ret[None, :] - COST
        mean[start:stop] = pnl.mean(axis=1)
        sd[start:stop] = pnl.std(axis=1, ddof=1)
        t[start:stop] = mean[start:stop] / sd[start:stop] * math.sqrt(trades)
    return t.reshape(SEARCHES, SEEDS), mean.reshape(SEARCHES, SEEDS), sd.reshape(SEARCHES, SEEDS)


def skew_kurt(x: np.ndarray) -> tuple[float, float]:
    m = x.mean()
    d = x - m
    s2 = (d * d).mean()
    return float((d ** 3).mean() / s2 ** 1.5), float((d ** 4).mean() / s2 ** 2)


def pairwise_rho(rng: str, ret: np.ndarray, sample: int = 60) -> float:
    """Mean pairwise correlation of the direction vectors inside one search of 500 seeds."""
    fn = cl.directions if rng == "splitmix64" else cl.directions_lcg
    seeds = np.arange(1, SEEDS + 1, dtype=np.uint64)
    d = fn(seeds, len(ret)).astype(float)
    d -= d.mean(axis=1, keepdims=True)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    i, j = np.triu_indices(SEEDS, k=1)
    pick = np.random.default_rng(7).choice(len(i), size=sample, replace=False)
    return float((d[i[pick]] * d[j[pick]]).sum(axis=1).mean())


def deflated(t_row: np.ndarray, mean_row: np.ndarray, sd_row: np.ndarray, ret: np.ndarray) -> dict:
    """DSR of the best pass in one search, N = 500 independent trials assumed."""
    k = int(np.argmax(t_row))
    sr_n = mean_row / sd_row                    # Sharpe per trade, not annualised
    sr = float(sr_n[k])
    v = float(sr_n.var(ddof=1))                 # V[{SR_n}] across the trials
    n = len(ret)
    g = 0.5772156649015329
    e = math.e
    sr_star = math.sqrt(v) * ((1 - g) * cl._norm_ppf(1 - 1 / SEEDS) + g * cl._norm_ppf(1 - 1 / (SEEDS * e)))
    # the winner's own return series, for its skew and kurtosis
    fn = cl.directions if False else None
    return {"sr": sr, "sr_star": sr_star, "v": v, "n": n, "t": float(t_row[k]), "k": k}


def main() -> int:
    opens, ret = load_bars()
    out = {}
    bars_block = {
        "file": BARS.name,
        "symbol": "GC=F hourly (Yahoo front-month gold futures)",
        "from": str(np.datetime64(int(json.loads(BARS.read_text())[0]["time"]), "ms")),
        "to": END,
        "bars": int(len(opens)),
        "trades_per_pass": int(len(ret)),
        "hold_bars": HOLD,
        "cost_per_round_trip_usd": COST,
    }
    stored = {
        "splitmix64": json.loads((HERE / "out" / "coinflip-luck.json").read_text()),
        "lcg": json.loads((HERE / "out" / "coinflip-luck-lcg.json").read_text()),
    }
    rules = {"t = 1.96": 1.96, "luck bar sqrt(2 ln 500)": math.sqrt(2 * math.log(SEEDS)),
             "Bonferroni 3.72": cl._norm_ppf(1 - 0.05 / SEEDS)}
    # p-value of one pass under the null, then the chance that the best of 500 iid passes clears it
    nominal = {name: 100 * (1 - (1 - 0.5 * math.erfc(th / math.sqrt(2))) ** SEEDS) for name, th in rules.items()}

    for rng in ("splitmix64", "lcg"):
        t, mean, sd = passes(rng, ret)
        best = t.max(axis=1)
        drift = float(np.abs(np.sort(best) - np.sort(np.array(stored[rng]["best_t_per_search_values"]))).max())
        rho = pairwise_rho(rng, ret)
        n_eff = SEEDS / (1 + (SEEDS - 1) * rho)
        # DSR for every search: skew/kurt of the winner's own P&L series
        fn = cl.directions if rng == "splitmix64" else cl.directions_lcg
        dsr, srs, stars = [], [], []
        for s in range(SEARCHES):
            k = int(np.argmax(t[s]))
            seed = np.array([s * SEEDS + k + 1], dtype=np.uint64)
            pnl = fn(seed, len(ret)).astype(float)[0] * ret - COST
            sr = float(mean[s, k] / sd[s, k])
            v = float((mean[s] / sd[s]).var(ddof=1))
            g = 0.5772156649015329
            star = math.sqrt(v) * ((1 - g) * cl._norm_ppf(1 - 1 / SEEDS)
                                   + g * cl._norm_ppf(1 - 1 / (SEEDS * math.e)))
            g3, g4 = skew_kurt(pnl)
            den = math.sqrt(max(1 - g3 * sr + (g4 - 1) / 4 * sr * sr, 1e-12))
            z = (sr - star) * math.sqrt(len(ret) - 1) / den
            dsr.append(0.5 * math.erfc(-z / math.sqrt(2)))
            srs.append(sr)
            stars.append(star)
        table = []
        for name, th in rules.items():
            passed = int((best > th).sum())
            lo, hi = cl.wilson(passed, SEARCHES)
            above = int((t > th).sum())
            p_one = above / t.size
            table.append({"rule": name, "threshold": round(th, 4), "passed": passed,
                          "searches": SEARCHES, "pct": round(100 * passed / SEARCHES, 2),
                          "ci95": [round(100 * lo, 2), round(100 * hi, 2)],
                          "nominal_pct": round(nominal[name], 2),
                          "passes_above_bar": above,
                          "p_one_pass": round(p_one, 7),
                          "implied_pct_from_own_tail": round(100 * (1 - (1 - p_one) ** SEEDS), 2)})
        # holdout: estimate the per-pass tail on the first 100 searches, predict the last 100
        half = t.size // 2
        holdout = []
        for name, th in rules.items():
            p_half = float((t[:half] > th).mean())
            implied = 100 * (1 - (1 - p_half) ** SEEDS)
            seen = int((best[SEARCHES // 2:] > th).sum())
            lo, hi = cl.wilson(seen, SEARCHES // 2)
            holdout.append({"rule": name, "threshold": round(th, 4),
                            "tail_from_first_half": round(p_half, 7),
                            "predicted_pct": round(implied, 2),
                            "observed_pct_second_half": round(100 * seen / (SEARCHES // 2), 2),
                            "observed_count": seen, "of": SEARCHES // 2,
                            "ci95": [round(100 * lo, 2), round(100 * hi, 2)]})
        out[rng] = {
            "rng": rng,
            "t_distribution": {"mean": round(float(t.mean()), 3), "sd": round(float(t.std(ddof=1)), 3)},
            "best_t_per_search": {"min": round(float(best.min()), 3), "median": round(float(np.median(best)), 3),
                                  "max": round(float(best.max()), 3)},
            "rules": table,
            "reproduced_stored_best_t": {"max_abs_diff": round(drift, 6)},
            "holdout": holdout,
            "trials": {
                "seeds_per_search": SEEDS,
                "mean_pairwise_direction_corr": round(rho, 5),
                "effective_trials": round(n_eff, 1),
                "independent_trials": SEEDS,
            },
            "dsr": {
                "mean_sr_of_winner": round(float(np.mean(srs)), 4),
                "mean_sr_star": round(float(np.mean(stars)), 4),
                "median_dsr": round(float(np.median(dsr)), 4),
                "searches_with_dsr_gt_0.95": int(np.sum(np.array(dsr) > 0.95)),
                "max_dsr": round(float(np.max(dsr)), 4),
            },
        }
        print(f"{rng:10s} t mean {t.mean():+.2f} sd {t.std(ddof=1):.3f} | best {best.min():.2f}/"
              f"{np.median(best):.2f}/{best.max():.2f} | rho {rho:+.4f} N_eff {n_eff:.0f} | "
              f"DSR>0.95 {int(np.sum(np.array(dsr) > 0.95))}/200 | drift {drift:.2e}")
        for row in table:
            print(f"   {row['rule']:<26} {row['threshold']:.2f} {row['passed']:3d}/200 "
                  f"{row['pct']:5.1f}% (nominal {row['nominal_pct']:.1f}%)")

    payload = {"experiment": "CoinFlipEA rerun: exact SplitMix64 port vs plain Lehmer port",
               "source": {"code": "https://www.mql5.com/en/code/81034",
                          "article": "https://www.mql5.com/en/articles/25662",
                          "author": "Robit Napit"},
               "bars": bars_block, "searches": SEARCHES, "seeds_per_search": SEEDS,
               "passes": SEEDS * SEARCHES,
               "null_reference": {"expected_max_of_500_standard_normals": 2.966,
                                  "note": "sqrt(2 ln 500) = 3.53 is an upper-tail approximation; the expected maximum of 500 iid standard normals is 2.97, and the Bonferroni quantile 3.72 corresponds to a nominal 4.9% chance of a false pass"},
               "coins": out}
    path = HERE / "out" / "coinflip-compare.json"
    path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
