"""Fetch daily bars for every ticker in Pelosi's disclosures, plus the benchmarks.

London Strategic Edge, /v3/export, market=us_stocks, timeframe=1d, CSV, one symbol per call.
Free-plan windows start 2016-12-14; this study needs 2018-12-01 onward.
"""
from __future__ import annotations

import csv
import os
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "prices"
START, END = "2018-12-01", "2026-12-17"
BENCH = ["SPY", "NANC", "KRUZ"]
# FB is Meta under its pre-2022 ticker; the disclosure keeps the old symbol.
ALIAS = {"FB": "META", "SQ": "XYZ"}


def symbols() -> list[str]:
    rows = list(csv.DictReader((HERE / "pelosi_trades.csv").open()))
    tick = {r["ticker"] for r in rows if r["ticker"]}
    return sorted({ALIAS.get(t, t) for t in tick} | set(BENCH))


def fetch(sym: str) -> bool:
    out = OUT / f"{sym}.csv"
    if out.exists() and out.stat().st_size > 200:
        return True
    url = (
        "https://download.londonstrategicedge.com/v3/export"
        f"?market=us_stocks&symbol={sym}&timeframe=1d&from={START}&to={END}&format=csv"
    )
    r = subprocess.run(
        ["curl", "-s", "-H", f"X-API-Key: {os.environ['LSE_API_KEY']}", url, "-o", str(out), "-w", "%{http_code}"],
        capture_output=True,
        text=True,
    )
    ok = r.stdout.strip() == "200" and out.stat().st_size > 200
    if not ok:
        out.unlink(missing_ok=True)
    return ok


def main() -> None:
    OUT.mkdir(exist_ok=True)
    good, bad = [], []
    for sym in symbols():
        (good if fetch(sym) else bad).append(sym)
        time.sleep(0.3)
    print(f"fetched {len(good)}: {' '.join(good)}")
    print(f"missing {len(bad)}: {' '.join(bad)}")


if __name__ == "__main__":
    main()
