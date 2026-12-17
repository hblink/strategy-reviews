#!/usr/bin/env python3
"""Sensitivity grid: one input changed at a time, everything else at the post's values."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANTS = [
    ("baseline", {}),
    ("target 1.5R", {"rMult": 1.5}),
    ("target 3R", {"rMult": 3.0}),
    ("regime 25-50", {"bucketLo": 25, "bucketHi": 50}),
    ("regime 75-100", {"bucketLo": 75, "bucketHi": 100}),
    ("margin 0 ticks", {"minTicks": 0}),
    ("margin 20 ticks", {"minTicks": 20}),
    ("hazard 1/60", {"hazard": 1 / 60}),
    ("all hours", {"nyOnly": False}),
    ("no score scaling", {"dynQty": False}),
    ("no skip after loss", {"hazard": 1 / 30, "riskPct": 0.5}),
]


def run(name: str, inputs: dict, bars: str) -> dict:
    tag = name.replace(" ", "-").replace("/", "-")
    ledger = HERE / f"grid-{tag}.json"
    subprocess.run(
        ["node", "render.mjs", "GianlucaStateMachine.pine", bars, str(ledger), str(HERE / "grid-tmp.png"),
         json.dumps(inputs)],
        cwd=HERE, check=True, capture_output=True,
    )
    out = HERE / f"grid-{tag}-metrics.json"
    subprocess.run(["python3", "analyse.py", str(ledger), bars, str(out)], cwd=HERE, check=True,
                   capture_output=True)
    m = json.loads(out.read_text())
    return {"variant": name, "inputs": inputs, "trades": m["trades"], "winRatePct": m["winRatePct"],
            "netPct": m["netPct"], "profitFactor": m["profitFactor"], "maxDrawdownPct": m["maxDrawdownPct"],
            "payoff": m["payoff"], "breakevenWinPct": m["breakevenWinPct"], "sharpe": m["sharpe"]}


def main() -> int:
    rows = []
    for name, inputs in VARIANTS:
        rows.append(run(name, inputs, str(HERE / "qqq-feed.json")))
        r = rows[-1]
        print(f"{name:22s} trades {r['trades']:3d} win {r['winRatePct']:5.1f}% net {r['netPct']:+6.2f}% "
              f"PF {r['profitFactor']} DD {r['maxDrawdownPct']:6.2f}%")
    (HERE / "grid-qqq.json").write_text(json.dumps(rows, indent=2) + "\n")
    print("wrote grid-qqq.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
