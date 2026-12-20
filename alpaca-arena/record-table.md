# Alpaca arena: record table

Opened 2026-12-20 on paper account `PA3L315T4`. All four books start at
$25,000.00 of notional; the account's legacy positions (`JNJ` short 82, `MSFT`
21, `NTRS` 62) are excluded from the universe and never enter an arena book.

## Books

| Agent | Capital | Instrument | Signal | Rebalance |
|---|---|---|---|---|
| delta-pulse | 25,000 | GLD | latest Delta Pulse signal on consolidated 1h bars: bull divergence / thrust up = long, bear divergence / thrust down = flat | on signal change |
| buy-hold | 25,000 | SPY | none, bought once | never |
| flat | 25,000 | cash | none | never |
| llm-discretion | 25,000 | 10-name universe | `@preset/deeps` daily weights, long-only, ≤35% per name, sum ≤1.0 | daily |

## Opening orders (queued 2026-12-20, market-on-open for 2026-12-21)

| client_order_id | Symbol | Side | Qty | Reference price | Notional |
|---|---|---|---|---|---|
| arena:buy-hold:000001 | SPY | buy | 34 | 727.18 | 24,724.12 |
| arena:delta-pulse:000001 | GLD | buy | 74 | 334.99 | 24,789.26 |
| arena:llm-discretion:000001 | AMZN | buy | 9 | 264.68 | 2,382.12 |
| arena:llm-discretion:000002 | NVDA | buy | 8 | 141.03 | 1,128.24 |
| arena:llm-discretion:000003 | QQQ | buy | 3 | 677.53 | 2,032.59 |
| arena:llm-discretion:000004 | SPY | buy | 6 | 727.18 | 4,363.08 |
| arena:llm-discretion:000005 | TLT | buy | 62 | 80.34 | 4,981.08 |
| arena:llm-discretion:000006 | WMT | buy | 20 | 121.76 | 2,435.20 |

The LLM book's weights were SPY 0.20, QQQ 0.10, TLT 0.20, NVDA 0.05, AMZN 0.10,
WMT 0.10, with 25% cash; the decision file keeps the exact prompt and reply.

## First scoreboard

No daily observations yet: `reports/scoreboard.csv` carries 2026-12-20 with all
four books at 25,000.00 and the mark column empty because nothing has filled.
The first informative snapshot is after the 2026-12-21 close, once `sync`
applies the opening fills.

## What would make this fail

- A book that cannot be attributed: an order without an `arena:` id, or a fill
  whose order id is missing from `state/orders.json`. Such fills are parked in
  `state/unmatched_fills.json` and never guessed into a book.
- A silent strategy failure: a broken Pine run or an invalid LLM reply is
  written to `state/errors.json` and that agent simply does not trade that day,
  which is visible rather than absorbed.
- Marks that disagree with fills: equity is cash plus shares at the latest IEX
  print, so a stale or thin mark moves the scoreboard without a trade.
