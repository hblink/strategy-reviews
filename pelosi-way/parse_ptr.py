"""Parse House Clerk periodic transaction report (PTR) PDFs into one row per transaction.

The PTR layout is fixed: one line per transaction carries the owner, the asset, the
transaction type (P/S), both dates and the lower bound of the amount range; the asset wraps
and the upper bound lands on a continuation line. Parsing therefore works on `pdftotext
-layout` text, line by line, rather than on word coordinates: a transaction starts wherever a
line holds two dates, and its type is the token immediately before the first date.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATES = re.compile(r"(\d{1,2}/\d{1,2}/\d{4})\s+(\d{1,2}/\d{1,2}/\d{4})")
OWNER = re.compile(r"^\s*(?:\d{10}\s+)?(SP|JT|DC)\b", re.I)
TYPE_BEFORE_DATE = re.compile(r"\b([PSps])(\s*\(partial\))?\s*$")
TICKER_RE = re.compile(r"\(([A-Za-z][A-Za-z0-9.\-]{0,5})\)")  # small-caps PDFs mangle case
MONEY = re.compile(r"\$([\d,]+)")
NON_TICKER = {"ST", "OP", "CS", "GS", "MF", "ET", "CT", "OT", "PS", "OL"}
SKIP_CONT = ("FILINg", "FILING", "LOCATION", "DESCRIPTION", "of asset type", "F S", "D ")
CUT = ("* For the complete list", "ID Owner Asset", "of asset type", "F S", "FILINg",
       "LOCATION", "DESCRIPTION", " d e f g", " c d e f g", "Cap.", "Gains")
VERTICAL = re.compile(r"\b(?:[a-g]\s+){2,}[a-g]\b")


def clean_asset(s: str) -> str:
    for marker in CUT:
        if marker in s:
            s = s[: s.index(marker)]
    s = VERTICAL.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def text_of(path: Path) -> list[str]:
    out = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True)
    return out.stdout.splitlines()


def iso(d: str) -> str:
    m, day, y = d.split("/")
    return f"{y}-{int(m):02d}-{int(day):02d}"


def parse_pdf(path: Path, filing_date: str) -> list[dict]:
    lines = text_of(path)
    blocks: list[dict] = []
    cur: dict | None = None
    for line in lines:
        if DATES.search(line):
            left = line[: DATES.search(line).start()]
            m = TYPE_BEFORE_DATE.search(left)
            if not m:
                continue
            owner_m = OWNER.search(line)
            owner = owner_m.group(1).upper() if owner_m else ""
            asset = left[owner_m.end(): m.start()].strip() if owner_m else left[: m.start()].strip()
            d = DATES.search(line)
            cur = {
                "doc": path.stem,
                "filing_date": filing_date,
                "owner": owner,
                "asset": asset,
                "type": m.group(1).upper(),
                "partial": bool(m.group(2)),
                "transacted": d.group(1),
                "notified": d.group(2),
                "amounts": [m for m in (int(x.replace(",", "")) for x in MONEY.findall(line[d.end():])) if m >= 1000],
            }
            blocks.append(cur)
            continue
        if cur is None or not line.strip():
            continue
        stripped = line.strip()
        if stripped.startswith(SKIP_CONT):
            continue
        # continuation: asset remainder on the left, the range's upper bound on the right
        money = [int(x.replace(",", "")) for x in MONEY.findall(line)]
        money = [m for m in money if m >= 1000]  # PTR ranges start at $1,001; smaller tokens are footnotes
        asset_part = MONEY.split(line)[0].strip()
        if asset_part and not asset_part.startswith(("FILINg", "LOCATION", "DESCRIPTION")):
            cur["asset"] = (cur["asset"] + " " + asset_part).strip()
        cur["amounts"] += money

    rows = []
    seen = set()
    for b in blocks:
        b["asset"] = clean_asset(b["asset"])
        key = (b["doc"], b["type"], b["transacted"], b["asset"][:40], min(b["amounts"]) if b["amounts"] else None)
        if key in seen:
            continue
        seen.add(key)
        tickers = [t.upper() for t in TICKER_RE.findall(b["asset"]) if t.upper() not in NON_TICKER]
        rows.append(
            {
                "doc": b["doc"],
                "filing_date": b["filing_date"],
                "owner": b["owner"],
                "asset": re.sub(r"\s+", " ", b["asset"]).strip(),
                "ticker": tickers[0] if tickers else "",
                "type": b["type"],
                "partial": b["partial"],
                "transacted": iso(b["transacted"]),
                "notified": iso(b["notified"]),
                "amount_min": min(b["amounts"]) if b["amounts"] else None,
                "amount_max": max(b["amounts"]) if b["amounts"] else None,
            }
        )
    return rows


def main() -> None:
    filings = json.loads((HERE / "pelosi_filings.json").read_text())
    dates = {f"{r['Year']}_{r['DocID']}": r["FilingDate"] for r in filings}
    rows: list[dict] = []
    for path in sorted((HERE / "ptr").glob("*.pdf")):
        rows += parse_pdf(path, dates.get(path.stem, ""))
    with (HERE / "pelosi_trades.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} transactions from {len(list((HERE / 'ptr').glob('*.pdf')))} filings")
    print(f"{sum(1 for r in rows if r['ticker'])} with a resolved ticker")
    print(f"{sum(1 for r in rows if not r['amount_min'])} without an amount")


if __name__ == "__main__":
    main()
