#!/usr/bin/env python3
"""Assemble record.json and record-table.md from record-raw.json + cross-check files."""
import json
import glob
import os
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = json.load(open(os.path.join(ROOT, "record-raw.json")))
prov = json.load(open(os.path.join(ROOT, "src/provenance.json")))

xc = {}
for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "xc_*.json"))):
    d = json.load(open(f))
    xc[f"{d['dataset']}|{d['mode']}"] = {
        "matched": d["matched"], "compared": d["compared"], "mismatched": d["mismatched"],
        "refTrades": d["refTrades"], "ledgerTrades": d["ledgerTrades"],
    }

rows = []
for r in raw["runs"]:
    if not r.get("ok", True):
        continue
    s = r["stats"]
    k = f"{r['dataset']}|{'written' if r['mode'] == 'as-written' else 'described'}"
    rows.append({
        "dataset": r["dataset"], "label": r["label"], "symbol": r["symbol"], "timeframe": r["timeframe"],
        "mode": r["mode"], "bars": r["bars"], "firstBar": r["firstBar"], "lastBar": r["lastBar"],
        "trades": r["trades"], "openAtEnd": r["openAtEnd"], "longs": r["longs"], "shorts": r["shorts"],
        "wins": s["wins"], "losses": s["losses"], "winRate": s["winRate"],
        "profitFactor": s["profitFactor"], "netProfit": s["netProfit"],
        "returnPct": s["returnPct"], "maxDrawdownPct": s["maxDrawdownPct"],
        "sharpe": s["sharpe"], "cagr": s["cagr"], "exitAtEntryPrice": r["exitAtEntryPrice"],
        "crosscheck": xc.get(k),
    })

record = {
    "study": "donchian-ea",
    "source": prov["source_tool"],
    "defaultInputs": prov["default_inputs"],
    "codeFindings": prov["found_by_reading_the_source"],
    "port": {
        "file": "pine/channel-breakout.pine",
        "engine": "MarketView Terminal Pine v6 native strategy broker (evaluatePine, allowStrategy)",
        "modes": {
            "as-written": "break-even threshold R = InpStopATR * ATR of the latest closed bar, as line 115 of the EA recomputes it every bar",
            "as-described": "R frozen at the stop distance sent with the entry, as the page text says",
        },
        "timing": "entry signal evaluated at the close of the signal bar, filled at the next bar's open; initial stop attached as loss= ticks (live on the fill bar); break-even and trail re-issued every bar from the bar after entry, matching the EA's first-tick-of-the-new-bar update",
        "fidelity": {
            "carried": [
                "channel of the N bars before the signal bar (shift 2..N+1)",
                "EMA filter on the closed bar",
                "stop = InpStopATR x ATR of the closed bar, tick rounded (ceil)",
                "break-even to the entry price at +R",
                "ATR trail at 3 x ATR from the close, only tightening",
                "one position at a time, no opposite-signal exit, no target",
                "risk-% sizing from balance/equity, equal while flat",
            ],
            "rounded": ["MT5 NormalizeDouble on the stop price", "MT5 volume step / minimum lot skip"],
            "notModeled": ["broker spread and commission (the run is commission-free, as the author's own MT5 test likely was not stated)"],
        },
    },
    "data": {
        "path": "MarketView Terminal server/market-data.mjs fetchTerminalSeries (Yahoo)",
        "note": "XAUUSD is not carried; GC=F is the exchange symbol for gold and is the proxy. H1 reaches back 2 years, so the author's Jan 2024 - Oct 2026 window is not available at H1; the 1D run uses ten years.",
        "files": [os.path.basename(p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))],
    },
    "runs": rows,
    "crossCheck": {
        "method": "scripts/crosscheck.py: an independent Python model of ChannelBreakoutEA.mq5 (Wilder ATR, EMA, channel, next-open fill, tick-rounded stop, break-even, trail, risk sizing) compared trade by trade with the Pine ledger",
        "summary": "trade-for-trade identical on GC=F 1D, NQ=F 1H, SPY 1D and BTC-USD 1H in both modes; GC=F 1h matches 285 of 286 (one exit bar differs by one bar on a trade stopped at the entry price); EURUSD diverges from the first re-rounding of a trailing stop level on a four-decimal instrument and the source model is flagged, not used for the headline",
    },
    "guards": {
        "nativeLedger": "evaluatePine allowStrategy:true; trades and equity read from result.strategy, no recomputation by hand",
        "noLookAhead": "port reads only shift 1 and shift 2 values, mirroring the EA's iTime(...,0) new-bar guard",
    },
    "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
}
json.dump(record, open(os.path.join(ROOT, "record.json"), "w"), indent=1)

# table
L = []
L.append("| Dataset | Mode | Bars | Window | Trades | Win % | PF | Return % | Max DD % | Sharpe | BE exits | Cross-check |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    cc = r["crosscheck"]
    ccs = f"{cc['matched']}/{cc['compared']}" if cc else "-"
    L.append(f"| {r['dataset']} | {r['mode']} | {r['bars']} | {r['firstBar']} to {r['lastBar']} | {r['trades']} | {r['winRate']*100:.1f} | {r['profitFactor']:.2f} | {r['returnPct']*100:.1f} | {r['maxDrawdownPct']*100:.1f} | {r['sharpe']:.2f} | {r['exitAtEntryPrice']} | {ccs} |")
open(os.path.join(ROOT, "record-table.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
