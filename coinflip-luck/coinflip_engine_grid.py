#!/usr/bin/env python3
"""Run the exact Pine port in the engine over many seeds and check it against the replay.

For each seed the engine returns the closed trades of CoinFlip.splitmix64.pine on the gold
bars. The replay then recomputes the same trades from the same fills (entry at the fill bar's
open, exit at the exit bar's open) and both t-statistics must agree. That is the bridge the
full 100,000-pass experiment needs: the engine cannot be run 100,000 times, but if the port's
ledger matches the reference on every seed tried, the replay is the port.

usage: python3 coinflip_engine_grid.py --seeds 1-40 [--out out/engine-grid.json]
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BARS = HERE / "data" / "gold-1h.json"


def parse_range(text: str) -> list[int]:
    out: list[int] = []
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def tstat(pnl: list[float]) -> float:
    n = len(pnl)
    if n < 2:
        return float("nan")
    mean = sum(pnl) / n
    var = sum((x - mean) ** 2 for x in pnl) / (n - 1)
    return mean / math.sqrt(var) * math.sqrt(n)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1-40")
    ap.add_argument("--hold", type=int, default=24)
    ap.add_argument("--pine", default=str(HERE / "CoinFlip.splitmix64.pine"))
    ap.add_argument("--out", default=str(HERE / "out" / "engine-grid.json"))
    args = ap.parse_args()

    bars = json.loads(BARS.read_text())
    opens = [b["open"] for b in bars]
    seeds = parse_range(args.seeds)
    rows = []
    for seed in seeds:
        out = HERE / "out" / f"grid-{seed}.json"
        subprocess.run(
            ["node", str(HERE / "run_coinflip.mjs"), args.pine, str(BARS), str(seed), str(args.hold), str(out)],
            check=True,
            capture_output=True,
        )
        payload = json.loads(out.read_text())
        if not payload["ok"]:
            raise SystemExit(f"seed {seed}: {payload['error']}")
        trades = payload["trades"]
        # the engine's own profits are gross (commission 0), one unit per trade
        engine_pnl = [t["profit"] for t in trades]
        # replay the same fills from the bars: entry open to exit open, direction signed
        replay_pnl = [
            (opens[t["exitBar"]] - opens[t["entryBar"]]) * (1 if t["direction"] == "long" else -1)
            for t in trades
        ]
        max_diff = max((abs(a - b) for a, b in zip(engine_pnl, replay_pnl)), default=0.0)
        rows.append(
            {
                "seed": seed,
                "trades": len(trades),
                "directions": "".join("L" if t["direction"] == "long" else "S" for t in trades),
                "engine_t": round(tstat(engine_pnl), 6),
                "replay_t": round(tstat(replay_pnl), 6),
                "max_abs_pnl_diff": round(max_diff, 6),
            }
        )
        print(f"seed {seed:>4}  trades {len(trades):>4}  t {rows[-1]['engine_t']:+.6f}  "
              f"replay {rows[-1]['replay_t']:+.6f}  max|dpnl| {max_diff:.2e}", flush=True)

    payload = {
        "what": "exact Pine port in the engine, seed by seed, against the replay of its own fills",
        "pine": Path(args.pine).name,
        "bars": BARS.name,
        "hold": args.hold,
        "seeds": seeds,
        "rows": rows,
        "all_match": all(abs(r["engine_t"] - r["replay_t"]) < 1e-6 and r["max_abs_pnl_diff"] < 1e-6 for r in rows),
    }
    out = Path(args.out)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"\n{len(rows)} seeds, all match: {payload['all_match']}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
