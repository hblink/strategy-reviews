#!/usr/bin/env python3
"""Run each translated .pine through the real marketview-terminal Pine engine.

The engine is driven headlessly (see run_pine.mjs) on 400 synthetic daily bars.
This script records, per file, whether PineTS accepted the source, how many plots
and strategy orders came back, and the exact parser message when it did not.
The result is written to out/engine-check.json so the report can quote a number
that anyone can recompute.

Usage: python3 engine_check.py out/*.pine
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(path: Path) -> dict:
    proc = subprocess.run(
        ["node", str(HERE / "run_pine.mjs"), str(path)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    raw = (proc.stdout or "").strip()
    try:
        res = json.loads(raw)
    except json.JSONDecodeError:
        res = {"ok": False, "error": (raw or proc.stderr)[:400]}
    res["file"] = path.name
    res["bytes"] = path.stat().st_size
    res["lines"] = sum(1 for _ in path.open())
    return res


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or sorted((HERE / "out").glob("*.pine"))
    results = [check(f) for f in files]
    payload = {
        "engine": "marketview-terminal server/pine.mjs (PineTS 0.13.1)",
        "harness": "run_pine.mjs, 400 synthetic daily bars, allowStrategy=true",
        "files": results,
    }
    out = HERE / "out" / "engine-check.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    for r in results:
        state = "ok" if r.get("ok") else "FAIL"
        detail = "" if r.get("ok") else "  " + str(r.get("error"))[:110]
        print(f"{r['file']:34s} {state:4s} plots={r.get('plots')} trades={r.get('trades')}{detail}")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
