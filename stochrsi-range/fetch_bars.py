#!/usr/bin/env python3
"""Pull USDJPY and EURUSD H1 bars from London Strategic Edge, one calendar year per request.

The export endpoint refuses a ten-year range (export-too-wide), so the window is split.
Writes data/<symbol>_1h.csv with columns time,open,high,low,close.
"""

from __future__ import annotations

import csv
import io
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://download.londonstrategicedge.com/v3/export"
KEY = os.environ.get("LSE_API_KEY", "")
OUT = Path(__file__).parent / "data"


def fetch_year(symbol: str, year: int) -> list[list[str]]:
    q = {
        "market": "forex",
        "symbol": symbol,
        "timeframe": "1h",
        "from": f"{year}-01-01",
        "to": f"{year}-12-31",
        "format": "csv",
    }
    url = f"{BASE}?{urllib.parse.urlencode(q)}"
    req = urllib.request.Request(url, headers={"X-API-Key": KEY})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read().decode()
    rows = list(csv.reader(io.StringIO(body)))
    head = [h.strip().lower() for h in rows[0]]
    idx = {k: head.index(k) for k in ("time", "open", "high", "low", "close")}
    out = []
    for row in rows[1:]:
        if not row:
            continue
        out.append([row[idx["time"]], row[idx["open"]], row[idx["high"]], row[idx["low"]], row[idx["close"]]])
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for symbol in ("USD_JPY", "EUR_USD"):
        rows: list[list[str]] = []
        for year in range(2017, 2027):
            try:
                got = fetch_year(symbol, year)
                rows.extend(got)
                print(f"{symbol} {year}: {len(got)} bars", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"{symbol} {year}: FAILED {e}", file=sys.stderr)
            time.sleep(0.4)
        # dedupe on timestamp, keep order
        seen, clean = set(), []
        for r in rows:
            if r[0] in seen:
                continue
            seen.add(r[0])
            clean.append(r)
        name = symbol.replace("_", "") + "_1h.csv"
        with (OUT / name).open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time", "open", "high", "low", "close"])
            w.writerows(clean)
        print(f"wrote {OUT / name}: {len(clean)} bars", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
