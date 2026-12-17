# Pine engine accuracy report — Gotobi / Tokyo-fix USDJPY short

## What was tested

| | |
| --- | --- |
| Script | `gotobi-tokyofix.pine`, Pine v6, `strategy()`, `process_orders_on_close = true` |
| Engine | `hblink/marketview-terminal` at `434ae82b4f7a558eba5b9d95caa2e41e17fe887f`, `server/pine.mjs` through `scripts/pine-strategy.mjs` with `allowStrategy: true` |
| Bars | `bars-usdjpy-1h-20k.json.gz`, 20,000 USDJPY H1 bars, 2023-09-28 23:00 to 2026-12-17 07:00 UTC, interval key `1h` |
| Reference | `gotobi_reference.py`, plain pandas, no engine code |
| Render | `gotobi-pine-h1.png`, 1200×900, candles with the last 180 bars of the run |

The script is a reconstruction, not a published TradingView script: the source repository
ships MQL5 only. The Pine is therefore tested against my own independent recomputation of
the same rule, which is the only honest baseline available.

## Result

| Measure | Engine | Reference | Agreement |
| --- | --- | --- | --- |
| Trades | 178 | 178 | 178/178 same entry timestamps |
| Entry price | — | — | 178/178 identical to the tick (0.000 difference) |
| Exit price | — | — | 131/178 identical; 47 differ |
| Gross P&L | +443.9 pips | +329.5 pips | engine **+34.7%** higher |
| Profit factor | 1.54 | 1.37 | — |

All 47 divergences are one class: bars where the 15-pip stop was touched inside the hour
and the engine exited at the bar close instead. Example, 2023-11-30: entry 146.967, stop
147.117, reference exit 147.117 (stop), engine exit 147.030 (close). Example, 2024-05-31:
entry 156.734, stop 156.884, reference exit 156.884, engine exit 156.670 — the engine
records a profit on a trade that was stopped out.

## Calendar series

`hour(time, "UTC")`, `dayofmonth(time + 9h, "UTC")`, `dayofweek(time + 9h, "UTC")` and the
last-of-month flag were compared with pandas on all 20,000 bars: **0 mismatches** on all
four, over 1,007 change points. The engine's plot output is run-length deduplicated (1,007
points for 20,000 bars), so a series comparison has to forward-fill or compare change
points, not assume one point per bar.

## Causality

Prefixes of 82%, 93% and 97% of the bar series produce identical entry sets inside the
prefix: 147/147, 166/166, 173/173 (`causality.json`). No look-ahead, no unstable state.

## Defects

**D1 — an unknown timeframe string silently becomes daily.** `server/pine.mjs` maps the
interval with `TIMEFRAME_SECONDS[timeframe] ?? 86400` and `PINE_TIMEFRAME[timeframe] ?? '1D'`.
Passing the Pine literal `'60'` instead of the app's key `'1h'` resampled 20,000 hourly bars
into daily bars with no warning: `bar_index` reached 1 on a 20-bar series. The first run of
this strategy used `'60'` and produced 103 trades on daily bars that looked plausible. The
app should refuse an interval it does not know rather than guess daily.

**D2 — stop orders are evaluated on the close, and filled at the close.** A long entered at
150.00 with `strategy.exit(stop=149.80)` on a bar with low 149.60 and close 149.65 exits at
**149.65**, not at 149.80. On a bar whose low touches 149.80 but which closes at 150.30 the
stop does not fire at all. Two repros, three bars each:

```js
// bars: [150.00..150.05], [open 150.00, high 150.10, low 149.60, close 149.65], [...]
strategy.entry("L", strategy.long)                       // bar 0
strategy.exit("sl", from_entry="L", stop=149.80)          // -> exit 149.65, should be 149.80
```

**D3 — a `strategy.close` on the same bar outranks an intrabar stop.** With both orders
pending, the close wins and the stop is never consulted, which is the mechanism behind all
47 divergent exits and the +34.7% overstatement. This is the defect that matters for any
strategy with a protective stop and a timed exit, which is most intraday rules.

**D4 — time-zone builtins default to the chart's exchange zone, not UTC.** `hour(time)`
returns 19 for a 23:00 UTC bar on this symbol (America/New_York). Session and fix rules must
pass `"UTC"` explicitly, as this script does. Related and not a defect: `time` inside the
runtime is epoch **milliseconds** while the bar objects the app returns carry seconds, so
arithmetic on `time` has to pick a unit deliberately.

## Not claimed

- No pixel parity with TradingView, and no comparison with TradingView's own broker fills —
  no reference exists here.
- Broker commission and slippage models were left at zero; costs are applied in Python, so
  nothing in this report validates the engine's cost accounting.
- `strategy.exit(limit=…)` fills at the bar close in the runs observed; I did not test that
  path exhaustively enough to call it a defect.
- The 20,000-bar cap means this run covers 3.2 years of H1, not the ten years in the
  measurement. Session counts, the equity panel and the footer belong to the slice.

## Buckets

- **Verified** against the independent reference: 178/178 entries, the four calendar
  series, the three causality prefixes.
- **Observed** in engine output: 131/178 identical exits, the 47 divergences, D1–D4 repros,
  the rendered chart.
- **Unverified**: TradingView's behaviour on the same script, and any claim about the
  engine's fill model beyond the four cases reproduced above.
