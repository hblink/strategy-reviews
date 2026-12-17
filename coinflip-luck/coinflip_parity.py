#!/usr/bin/env python3
"""Check the Pine ports against the reference models, bar for bar.

Two claims are tested:
  exact  — CoinFlip.splitmix64.pine reproduces CoinFlipEA's SplitMix64 sequence, so
           seed k gives the same k-th direction as MT5 would.
  plain  — CoinFlip.pine reproduces its own documented Lehmer sequence, so the file
           that ships is reproducible even though its sequence is not MT5's.

usage: python3 coinflip_parity.py [--seeds 1,2,7] [--hold 24]
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BARS = HERE / "data" / "gold-1h.json"


def pine_directions(pine: Path, seed: int, hold: int, out: Path) -> list[str]:
    subprocess.run(
        ["node", str(HERE / "run_coinflip.mjs"), str(pine), str(BARS), str(seed), str(hold), str(out)],
        check=True,
        capture_output=True,
    )
    payload = json.loads(out.read_text())
    if not payload["ok"]:
        raise SystemExit(f"{pine.name} seed {seed}: engine said {payload['error']}")
    return ["L" if t["direction"] == "long" else "S" for t in payload["trades"]]


def reference(seed: int, bars: int, hold: int, rng: str, out: Path) -> str:
    subprocess.run(
        ["python3", str(HERE / "coinflip_reference.py"), str(seed), str(bars), str(hold),
         "--rng", rng, "--json", str(out)],
        check=True,
        capture_output=True,
    )
    return json.loads(out.read_text())["directions"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1,2,7")
    ap.add_argument("--hold", type=int, default=24)
    ap.add_argument("--out", default=str(HERE / "out" / "coinflip-parity.json"))
    args = ap.parse_args()

    bars = len(json.loads(BARS.read_text()))
    results = []
    for seed in [int(s) for s in args.seeds.split(",")]:
        row = {"seed": seed, "hold": args.hold, "bars": bars, "checks": []}
        for label, pine, rng in (
            ("exact", HERE / "CoinFlip.splitmix64.pine", "splitmix64"),
            ("plain", HERE / "CoinFlip.pine", "lcg"),
        ):
            got = "".join(pine_directions(pine, seed, args.hold, HERE / "out" / f"pine-{label}-{seed}.json"))
            want = reference(seed, bars, args.hold, rng, HERE / "out" / f"ref-{label}-{seed}.json")
            # the last reference entry has no exit inside the window, so the engine keeps
            # it open; compare the closed prefix and say so.
            n = min(len(got), len(want))
            same = got[:n] == want[:n]
            first_diff = next((i for i in range(n) if got[i] != want[i]), None)
            row["checks"].append(
                {
                    "port": label,
                    "pine": pine.name,
                    "rng": rng,
                    "trades": len(got),
                    "reference_entries": len(want),
                    "compared": n,
                    "match": same,
                    "first_difference": first_diff,
                    "directions_head": got[:32],
                }
            )
        results.append(row)

    payload = {
        "what": "Pine port against the MQL5 sequence model, bar for bar",
        "bars_file": BARS.name,
        "results": results,
    }
    out = Path(args.out)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    for row in results:
        for c in row["checks"]:
            state = "match" if c["match"] else f"MISMATCH at {c['first_difference']}"
            print(f"seed {row['seed']:>3}  {c['port']:<5} {c['pine']:<28} {c['compared']:>4} trades  {state}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
