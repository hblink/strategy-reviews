#!/usr/bin/env python3
"""Write provenance.json for the gianluca-state-machine folder."""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"provenance.json", "make_provenance.py"}
MV = Path("/home/ubuntu/marketview-terminal")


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
        if not path.is_file() or path.name in SKIP or path.suffix == ".pyc" or "__pycache__" in path.parts:
            continue
        files[str(path.relative_to(HERE))] = {"bytes": path.stat().st_size, "sha256": sha256(path)}

    feeds = {}
    for name in ("bars-qqq-1h.json.gz", "bars-nq-1h.json.gz"):
        p = HERE / name
        if p.exists():
            raw = gzip.decompress(p.read_bytes())
            rows = json.loads(raw)
            feeds[name] = {"rows": len(rows), "first": rows[0]["time"], "last": rows[-1]["time"],
                           "sha256_uncompressed": hashlib.sha256(raw).hexdigest(),
                           "source": "marketview-terminal fetchBacktestBars, Yahoo feed, interval 1h, range 2y"}

    payload = {
        "study": "gianluca-state-machine",
        "written": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_post": {
            "url": "https://x.com/LabSpeculation/status/2133384491754512747",
            "author": "LabSpeculation",
            "language": "zh",
            "pulled": "2026-12-17, GetXAPI tweet/detail, 1 call, $0.001",
        },
        "files": files,
        "feeds": feeds,
        "pine_engine": {
            "repository": "marketview-terminal",
            "path": str(MV),
            **git_head(MV),
            "entry_point": "server/pine.mjs, evaluatePine with allowStrategy, renderPinePng for the chart",
            "refusals": ["pyramiding", "strategy.position_avg_price", "strategy.closedtrades", "math.mod"],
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
