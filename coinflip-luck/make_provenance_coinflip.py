#!/usr/bin/env python3
"""Write provenance.json for the coinflip-luck folder."""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"provenance.json", "make_provenance_coinflip.py"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(repo: Path) -> dict:
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    date = subprocess.run(["git", "-C", str(repo), "show", "-s", "--format=%cI", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    return {"commit": head, "committed": date}


def main() -> int:
    files = {}
    for path in sorted(HERE.rglob("*")):
        if not path.is_file() or path.name in SKIP or path.suffix == ".pyc":
            continue
        if any(p in {"__pycache__", "out", "data"} for p in path.parts):
            continue
        files[str(path.relative_to(HERE))] = {"bytes": path.stat().st_size, "sha256": sha256(path)}

    bars = HERE / "bars-gold-1h.json.gz"
    bar_meta = None
    if bars.exists():
        raw = gzip.decompress(bars.read_bytes())
        bars_json = json.loads(raw)
        bar_meta = {
            "file": bars.name,
            "rows": len(bars_json),
            "first": bars_json[0]["time"],
            "last": bars_json[-1]["time"],
            "sha256_uncompressed": hashlib.sha256(raw).hexdigest(),
            "source": "Yahoo Finance chart API, GC=F, interval=1h, range=2y, fetched 2026-12-17",
        }

    mv = Path("/home/ubuntu/marketview-terminal")
    pinets = mv / "node_modules" / "pinets" / "package.json"
    payload = {
        "study": "coinflip-luck",
        "written": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_code": {
            "url": "https://www.mql5.com/en/code/81034",
            "author": "Robit Napit",
            "published": "2026-12-14",
            "files": [
                "CoinFlipEA.mq5",
                "TestLedger.mqh (Include/TestLedger)",
                "LuckBarAudit.mq5 (Scripts/TestLedger)",
            ],
            "note": "the advisor is redistributed here only as the port and the reference model; the .mq5 is not copied",
        },
        "files": files,
        "bars": bar_meta,
        "pine_engine": {
            "repository": "marketview-terminal",
            "path": str(mv),
            **git_head(mv),
            "pinets_version": json.loads(pinets.read_text()).get("version") if pinets.exists() else None,
            "entry_point": "server/pine.mjs, evaluatePine",
            "harness": "run_coinflip.mjs, allowStrategy=true, inputs {seedIn, holdIn}",
        },
        "python": subprocess.run(["python3", "--version"], capture_output=True, text=True).stdout.strip(),
        "node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(),
    }
    out = HERE / "provenance.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {out} with {len(files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
