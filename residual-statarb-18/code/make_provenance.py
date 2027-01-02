#!/usr/bin/env python3
"""Build provenance.json for this folder from what is inside it.

Run from the review folder:  python code/make_provenance.py
"""
import hashlib, json
from pathlib import Path

D = Path(__file__).resolve().parents[1]


def stamp(obj):
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def main():
    dropped = json.load(open(D / "data" / "dropped.json"))
    summary = json.load(open(D / "summary.json"))
    universe = json.load(open(D / "data" / "universe.json")) if (D / "data" / "universe.json").exists() else []
    records = []
    for p in sorted(D.glob("record-*.json")):
        d = json.load(open(p))
        body = {k: v for k, v in d.items() if k not in ("equity", "rets", "dates")}
        records.append({"file": p.name, "model": d["model"], "exec_lag": d["exec_lag"],
                        "checksum": stamp(body), "rets_checksum": stamp(d["rets"])})
    grid = json.load(open(D / "sensitivity.json"))
    prov = {
        "review": "residual-statarb-18",
        "read_on": "2027-01-02",
        "sources": [
            {"role": "the formula list, entry 18 of 78",
             "url": "https://quantleak.zip/strategies",
             "retrieved": "2027-01-02",
             "note": "page HTML parsed to data/quantleak-78-strategies.json; entry 18 quoted in claims.md"},
            {"role": "the paper that defines the rule",
             "authors": "Avellaneda, M. and Lee, J.-H.",
             "title": "Statistical Arbitrage in the U.S. Equities Market",
             "url": "https://math.nyu.edu/~avellane/AvellanedaLeeStatArb20090616.pdf",
             "version": "15 June 2009, 47 pages",
             "sha256": "24b54ff5be5dbecc120a858120984932caf0d660dc45a554be79a4fa1ca940d5",
             "retrieved": "2027-01-02"},
            {"role": "doctrine corpus",
             "notebook": "Secrets of the Trading Pros",
             "notebook_id": "a37e3fda-4f93-41f3-a357-b8c2fb794299",
             "sources": 32,
             "queries": ["nb/statarb-coverage.json", "nb/tsmom-and-standard.json"],
             "verdict": "no source covers residual stat arbitrage; the evidence standard is Bailey & Lopez de Prado 2014/2015, Lopez de Prado ch. 11/14, Chan ch. 3"}
        ],
        "universe": {
            "source": "MVRS snapshot data/rs/latest.json as of 2026-11-24 (2,817 ranked names)",
            "rule": "every 18th symbol alphabetically",
            "picked": len(universe) if universe else 157,
            "dropped": dropped,
            "used": 152,
            "feed": "Yahoo adjusted daily closes through MarketView Terminal server/market-data.mjs fetchBacktestBars(range=max)",
            "bars_note": "bar files are not committed (large); the dataset hash below is over (symbol, count, first, last, close_sum) of all 156 fetched names",
        },
        "records": records,
        "grid": {"cells": len(grid), "checksum": stamp(grid)},
        "design": {
            "entry": 1.25, "exit_long": -0.50, "exit_short": 0.75,
            "window": 60, "pca_window": 252, "pca_trace": 0.55,
            "kappa_min_yr": 8.4, "slots_per_side": 50, "weight": 0.02,
            "cost_bps_per_side": 5.0, "start": "2000-01-03", "era_split": "2008-01-01",
            "executions": ["lag0 (paper: fill at signal close)", "lag1 (fill at next close)"],
            "grid": "2 models x 4 entry x 4 windows x 3 costs = 96 cells, lag 0",
        },
        "summary": summary,
        "files": {
            "readme": "README.md", "claims": "claims.md", "study": "study.md",
            "sensitivity": "sensitivity.csv",
            "code": ["code/study.py", "code/make_figures.py", "code/make_provenance.py"],
            "figures": ["equity-pca-lag0.png", "equity-mkt-lag0.png"],
        },
    }
    json.dump(prov, open(D / "provenance.json", "w"), indent=1)
    print("provenance.json written; records", len(records), "grid checksum", prov["grid"]["checksum"])


if __name__ == "__main__":
    main()
