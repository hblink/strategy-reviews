#!/usr/bin/env python3
"""Deflated Sharpe ratio for the faithful Gotobi rule.

Reads record.json, takes the nineteen variants in the enhancement grid as the trial set,
converts each to a per-trade Sharpe on a gross basis (every variant pays the same 2.0 pips),
and deflates the headline result for the number of trials.

Formula follows Bailey & Lopez de Prado, "The Deflated Sharpe Ratio" (2014):

    SR0 = sqrt(V[SR_n]) * ((1-g) * Z^-1[1 - 1/N] + g * Z^-1[1 - 1/(N e)])
    DSR = Z[ (SR - SR0) * sqrt(T - 1) / sqrt(1 - g3*SR + ((g4-1)/4)*SR^2) ]

where g is the Euler-Mascheroni constant, g3 and g4 the skewness and kurtosis of the returns,
T the number of observations, and N the number of independent trials.

Usage:  python3 audit/dsr.py [record.json]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

EULER = 0.5772156649
COST = 2.0  # every grid variant is quoted net of this


def z_inv(p: float) -> float:
    """Inverse standard normal, by bisection on the error function."""
    lo, hi = -8.0, 8.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def variance(xs: list[float]) -> float:
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def deflated(sr: float, sr0: float, t: int, skew: float, kurt: float) -> float:
    denom = math.sqrt(max(1e-12, 1 - skew * sr + ((kurt - 1) / 4) * sr**2))
    return phi((sr - sr0) * math.sqrt(t - 1) / denom)


def min_track_record(sr: float, sr0: float, skew: float, kurt: float, conf: float = 0.95) -> float:
    denom2 = 1 - skew * sr + ((kurt - 1) / 4) * sr**2
    return 1 + denom2 * (z_inv(conf) / (sr - sr0)) ** 2


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "record.json")
    rec = json.loads(path.read_text())

    # Headline: the faithful rule, gross of costs.
    gross = rec["cost_sensitivity"]
    idx0 = gross["cost_pips"].index(0)
    mean_gross = gross["mean_pips"][idx0]
    base = rec["grid"][0]["all"]  # faithful configuration, net of 2.0 pips
    sd = base["sd_pips"]
    t = base["n"]
    sr = mean_gross / sd

    trials = []
    for row in rec["grid"]:
        a = row["all"]
        trials.append((a["mean_pips"] + COST) / a["sd_pips"])  # gross-equivalent
    n_trials = len(trials)
    v = variance(trials)
    sr0 = math.sqrt(v) * (
        (1 - EULER) * z_inv(1 - 1 / n_trials) + EULER * z_inv(1 - 1 / (n_trials * math.e))
    )

    scenarios = [
        ("normal", 0.0, 3.0),
        ("mild fat tails", -0.5, 4.0),
        ("fat tails", -1.0, 6.0),
    ]
    out = {
        "source": str(path),
        "observations": t,
        "mean_gross_pips": round(mean_gross, 4),
        "sd_pips": sd,
        "sharpe_per_trade": round(sr, 4),
        "sharpe_annualised_55_8_per_year": round(sr * math.sqrt(t / 10), 3),
        "trials": n_trials,
        "trial_labels": [r["label"] for r in rec["grid"]],
        "trial_sd": round(math.sqrt(v), 4),
        "expected_max_under_null": round(sr0, 4),
        "t_stat": round(mean_gross / (sd / math.sqrt(t)), 3),
        "dsr": {},
        "min_track_record_observations": {},
    }
    for name, g3, g4 in scenarios:
        out["dsr"][name] = round(deflated(sr, sr0, t, g3, g4), 4)
        out["min_track_record_observations"][name] = round(min_track_record(sr, sr0, g3, g4))

    print(json.dumps(out, indent=2))
    (path.parent / "audit" / "dsr.json").write_text(json.dumps(out, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
