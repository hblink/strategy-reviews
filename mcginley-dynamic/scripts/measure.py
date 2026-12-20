#!/usr/bin/env python3
"""Recompute every number this study quotes, from data/btc-usd-1d.json.

    python3 scripts/measure.py            # writes record.json and prints the table

Nothing here reads the Pine output: the Pine-vs-Python agreement is measured by
scripts/run_indicator.mjs and the compare step, and is reported in the README
with the exact command beside it.
"""

import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BARS = ROOT / "data" / "btc-usd-1d.json"
HORIZON = 21


def closes():
    raw = json.loads(BARS.read_text())
    bars = raw["bars"] if isinstance(raw, dict) else raw
    return [b["close"] for b in bars], [b["time"] for b in bars]


def mcginley(series, length):
    out, md = [], None
    for c in series:
        md = c if (md is None or md == 0) else md + (c - md) / (0.6 * length * (c / md) ** 4)
        out.append(md)
    return out


def sma(series, length):
    out, run = [], 0.0
    for i, v in enumerate(series):
        run += v
        if i >= length:
            run -= series[i - length]
        out.append(run / min(i + 1, length))
    return out


def bias_states(close, md):
    return [close[i] > md[i] and md[i] > md[i - 1] for i in range(len(md))]


def flip_stats(close, md, length):
    long = bias_states(close, md)
    flips = [i for i in range(2, len(md)) if long[i] != long[i - 1]]
    fwd = [close[i + HORIZON] / close[i] - 1 for i in flips if i + HORIZON < len(close)]
    return {
        "length": length,
        "state_changes": len(flips),
        "long_share": round(sum(long) / len(long), 3),
        "fwd_21d_mean_pct": round(100 * st.mean(fwd), 2) if fwd else None,
        "fwd_21d_median_pct": round(100 * st.median(fwd), 2) if fwd else None,
        "fwd_21d_positive_share": round(sum(1 for f in fwd if f > 0) / len(fwd), 3) if fwd else None,
        "fwd_21d_n": len(fwd),
    }


def main():
    close, stamps = closes()
    table = [flip_stats(close, mcginley(close, n), n) for n in (14, 50, 150, 200)]

    s50, s150, s200 = sma(close, 50), sma(close, 150), sma(close, 200)
    gate = [i for i in range(1, len(close)) if close[i] > s200[i] and s200[i] > s200[i - 1]]
    stack = [i for i in range(1, len(close))
             if close[i] > s50[i] > s150[i] > s200[i] and s200[i] > s200[i - 1]]
    md14 = mcginley(close, 14)
    long14 = bias_states(close, md14)
    gset = set(gate)
    md200 = mcginley(close, 200)

    record = {
        "study": "mcginley-dynamic",
        "source": {
            "tweet": "https://x.com/DaviddDotTech/status/2134585851741151353",
            "card": "page 2 of 8, McGinley Dynamic, setting length 14",
            "notebook": "a37e3fda-4f93-41f3-a357-b8c2fb794299 (Secrets of the Trading Pros)",
            "bars": "BTC-USD 1D, 1827 bars, 2021-12-20..2026-12-20, MarketView Terminal / Yahoo",
        },
        "last_close": round(close[-1], 2),
        "bars": len(close),
        "flip_table": table,
        "doctrine_gate": {
            "definition": "close > rising 200-day SMA",
            "bars": len(gate),
            "share": round(len(gate) / len(close), 3),
            "stack_definition": "close > SMA50 > SMA150 > SMA200 with SMA200 rising",
            "stack_bars": len(stack),
            "stack_share": round(len(stack) / len(close), 3),
        },
        "overlap": {
            "mc14_long_bars": sum(long14),
            "inside_doctrine_gate": sum(1 for i in gset if long14[i]),
            "share_of_mc14_long_inside_gate": round(sum(1 for i in gset if long14[i]) / sum(long14), 3),
        },
        "frozen_line": {
            "md200_last_400_min": round(min(md200[-400:]), 1),
            "md200_last_400_max": round(max(md200[-400:]), 1),
            "price_last_400_min": round(min(close[-400:]), 1),
            "price_last_400_max": round(max(close[-400:]), 1),
            "md200_last": round(md200[-1], 2),
            "md14_last": round(md14[-1], 2),
        },
        "caveats": [
            "state changes, not trades: a flip includes entries and exits and the neutral state",
            "forward windows overlap, so the mean is not an independent sample",
            "one asset, five years, no costs, no benchmark",
            "the tweet's own performance numbers are the author's claims about his bots and were not reproduced",
        ],
    }
    (ROOT / "record.json").write_text(json.dumps(record, indent=1) + "\n")

    for r in table:
        print(f"len {r['length']:>3}  changes {r['state_changes']:>4}  long {r['long_share']:.3f}  "
              f"fwd21 mean {r['fwd_21d_mean_pct']:>6}%  median {r['fwd_21d_median_pct']:>6}%  "
              f"positive {r['fwd_21d_positive_share']}  n {r['fwd_21d_n']}")
    print("gate", record["doctrine_gate"]["bars"], record["doctrine_gate"]["share"],
          "stack", record["doctrine_gate"]["stack_bars"], record["doctrine_gate"]["stack_share"])
    print("overlap", record["overlap"])
    print("frozen", record["frozen_line"])


if __name__ == "__main__":
    main()
