#!/usr/bin/env python3
"""Write provenance.json: SHA-256 of every file here, plus the tool versions and sources.

Run from the study folder: python3 make_provenance.py
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent

SKIP = {"provenance.json", "make_provenance.py"}
SOURCE_FILES = {
    "ZoneRecovery.ex5": {
        "url": "https://raw.githubusercontent.com/NadirAliOfficial/mt5-zone-recovery/HEAD/MQL5/Experts/ZoneRecovery/ZoneRecovery.ex5",
        "sha256": "3c13cffd051e33d94e481628760cb78fc1ef375c9dd796d0b06e3107117f7913",
        "bytes": 43256,
        "note": "compiled expert advisor, redistributed only by hash",
    },
    "ZoneRecovery.mq5": {
        "url": "https://raw.githubusercontent.com/NadirAliOfficial/mt5-zone-recovery/HEAD/MQL5/Experts/ZoneRecovery/ZoneRecovery.mq5",
        "note": "source of the compiled file above, 275 lines",
    },
    "AutoLot20PipScalper_v2.ex5": {
        "url": "https://raw.githubusercontent.com/NadirAliOfficial/eurusd-scalper-ea/HEAD/AutoLot20PipScalper_v2.ex5",
        "sha256": "18c3ad29fbcbb5d97d3598eee804c5ef61f5d6c19411c1e60781a45676e4d54e",
        "bytes": 36812,
        "note": "compiled expert advisor, closed source",
    },
    "ForexLAB_TokyoFix_USDJPY.mq5": {
        "url": "https://github.com/hblink/strategy-reviews/tree/main/gotobi-tokyofix",
        "note": "716 lines, 556 code lines, from the Tokyo-fix study in this repository",
    },
    "mt5setup.exe": {
        "url": "https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe",
        "sha256": "a879492dd9d7b168d0538edd1c0dc5604ca43dc0951825b3501818e8b18f4c93",
        "bytes": 23784536,
        "note": "installer carrying MetaEditor; Themida-packed, signed by MetaQuotes Ltd",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(repo: Path) -> dict:
    try:
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        date = subprocess.run(
            ["git", "-C", str(repo), "show", "-s", "--format=%cI", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
        return {"commit": head, "committed": date}
    except Exception:
        return {}


def pinets_version(mv: Path) -> str | None:
    pkg = mv / "node_modules" / "pinets" / "package.json"
    if pkg.exists():
        return json.loads(pkg.read_text()).get("version")
    return None


def main() -> int:
    files = {}
    for path in sorted(HERE.rglob("*")):
        if not path.is_file() or path.name in SKIP or path.suffix == ".pyc":
            continue
        if any(part in {"__pycache__", "artifacts"} for part in path.parts):
            continue
        rel = str(path.relative_to(HERE))
        files[rel] = {"bytes": path.stat().st_size, "sha256": sha256(path)}

    mv = Path("/home/ubuntu/marketview-terminal")
    payload = {
        "study": "mql5-to-pine",
        "written": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": files,
        "inputs_not_redistributed": SOURCE_FILES,
        "rea": {
            "server": "REA (reverse-engineer-anything), Ghidra-backed native binary analysis",
            "evidence_ids": [
                "ev_7424a611f787ae0e64423f4c2ce1655338e51458f680f179f9de48b04422128e",
                "ev_12703a14d5e5ab45be7a52fe667dceed04a5d8770252877498c5674906b4a1d7",
                "ev_4912d0371b7e180d12c8541a136a17215a5616be13513e53cb4498596d84e70e",
                "ev_fd1dc699f1a56d1076f2eff7cd670075563a5cabddf0ef79caa71f0e51a5d375",
                "ev_5e90fc82ba02a2b268caf024f76294e4cff0ba3378a6537dd6f0f81c0ed9aa62",
            ],
            "coverage_gap": "no EX5 loader, so the compiled advisors were not disassembled",
        },
        "pine_engine": {
            "repository": "marketview-terminal",
            "path": str(mv),
            **git_head(mv),
            "pinets_version": pinets_version(mv),
            "entry_point": "server/pine.mjs, evaluatePine",
            "harness": "run_pine.mjs, 400 synthetic daily bars, allowStrategy=true",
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
