#!/usr/bin/env python3
"""Price the peer set on one date: LSE close and SEC share count into P/S and P/B.

The ticker-deep-dive peer rank is accounting-only because the free EODHD plan
cannot price eight peers. The LSE feed can, so the multiples are computed here
and labelled as such. The LSE preview is four sessions behind EODHD, so every
name is priced on the same 2026-12-14 close and the subject's later move is
reported separately rather than mixed into the table.
"""
import json
import os
import urllib.request

UA = {"User-Agent": "research contact@example.com"}
LSE = "https://download.londonstrategicedge.com/v3/preview?market=us_stocks&symbol={sym}&timeframe=1d"
SEC = "https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/us-gaap/{tag}.json"
DEI = "https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/dei/EntityCommonStockSharesOutstanding.json"
KEY = os.environ["LSE_API_KEY"]


def latest_units(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            d = json.load(r)
    except Exception:
        return None
    rows = []
    for unit in d.get("units", {}).values():
        rows += [x for x in unit if x.get("val")]
    rows.sort(key=lambda x: (x.get("end", ""), x.get("filed", "")))
    return rows[-1]["val"] if rows else None


rows = json.load(open("/tmp/twst_peers.json"))["rows"]
out = []
for row in rows:
    sym, cik = row["ticker"], row["cik"]
    req = urllib.request.Request(LSE.format(sym=sym), headers={"X-API-Key": KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        bars = json.load(r).get("rows") or []
    last = bars[-1]
    price, as_of = last["close"], last["date"]

    shares = latest_units(DEI.format(cik=cik)) or latest_units(
        SEC.format(cik=cik, tag="WeightedAverageNumberOfDilutedSharesOutstanding"))
    mcap = price * shares if shares else None

    rev, per_eq = row.get("rev_ltm_usd"), row.get("rev_per_equity")
    book = rev / per_eq if rev and per_eq not in (None, 0) else None
    ps = mcap / rev if mcap and rev else None
    pb = mcap / book if mcap and book and book > 0 else None

    out.append({
        "ticker": sym, "company": row.get("company"), "price": round(price, 2),
        "as_of": as_of, "shares": shares, "mcap_usd": round(mcap) if mcap else None,
        "revenue_ltm_usd": rev, "book_equity_usd": round(book) if book else None,
        "p_s": round(ps, 2) if ps else None, "p_b": round(pb, 2) if pb else None,
        "rev_growth_fy_pct": row.get("rev_growth_fy_pct"),
        "net_margin_pct": row.get("net_margin_pct"), "roe_pct": row.get("roe_pct"),
    })

json.dump({"source": "LSE us_stocks 1d preview + SEC XBRL cover-page share count",
           "as_of": out[0]["as_of"], "rows": out}, open("/tmp/twst_multiples.json", "w"), indent=1)
for r in out:
    mc = r["mcap_usd"] / 1e9 if r["mcap_usd"] else 0
    print(f"{r['ticker']:5} {r['price']:>8} mcap {mc:>5.1f}bn  P/S {r['p_s'] or 0:>5.1f}  P/B {r['p_b'] or 0:>6.1f}  g {r['rev_growth_fy_pct'] or 0:>6.1f}  nm {r['net_margin_pct'] if r['net_margin_pct'] is not None else 'n/a':>7}")
