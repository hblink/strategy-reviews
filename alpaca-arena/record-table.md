# Alpaca arena: record table

Opened 2026-12-20 on paper account `PA3L315T4`. All five books start at
$25,000.00 of notional; the account's legacy positions (`JNJ` short 82, `MSFT`
21, `NTRS` 62) are excluded from the universe and never enter an arena book.
The fifth book, `twst-study`, was added the same evening after the
twst-peer-review study.

## Books

| Agent | Capital | Instrument | Signal | Rebalance |
|---|---|---|---|---|
| delta-pulse | 25,000 | GLD | latest Delta Pulse signal on consolidated 1h bars: bull divergence / thrust up = long, bear divergence / thrust down = flat | on signal change |
| buy-hold | 25,000 | SPY | none, bought once | never |
| flat | 25,000 | cash | none | never |
| llm-discretion | 25,000 | 10-name universe | `@preset/deeps` daily weights, long-only, ≤35% per name, sum ≤1.0 | daily |
| twst-study | 25,000 | TWST + 8 peers | twst-peer-review verdict (avoid TWST at 0.71, 2026-12-20): short TWST -0.5, long the 8 peers +0.0625 each, gross 1.0, net 0 | once, held |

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

### twst-study (added 2026-12-20 18:36 UTC, queued for the same 2026-12-21 open)

| client_order_id | Symbol | Side | Qty | Reference price | Notional |
|---|---|---|---|---|---|
| arena:twst-study:000001 | TWST | sell (short) | 95 | 130.38 | 12,386.10 |
| arena:twst-study:000002 | CRSP | buy | 37 | 41.19 | 1,524.03 |
| arena:twst-study:000003 | DNA | buy | 214 | 7.27 | 1,555.78 |
| arena:twst-study:000004 | ILMN | buy | 6 | 233.40 | 1,400.40 |
| arena:twst-study:000005 | MRVI | buy | 189 | 8.24 | 1,557.36 |
| arena:twst-study:000006 | NTLA | buy | 161 | 9.69 | 1,560.09 |
| arena:twst-study:000007 | PACB | buy | 1027 | 1.52 | 1,561.04 |
| arena:twst-study:000008 | RGEN | buy | 8 | 177.66 | 1,421.28 |
| arena:twst-study:000009 | TXG | buy | 21 | 71.30 | 1,497.30 |

Long leg 12,077.28, short leg 12,386.10; gross 24,463 (0.98 of the book, the
rest is floor rounding). All nine orders accepted by the broker (`opg`, status
`accepted` at 2026-12-20T18:36Z).

Weights were struck on the 2026-12-18 close. The study's peer table is priced
on 2026-12-14; refreshed on the same 2026-12-18 IEX closes the peer median P/S
is 10.96x against TWST 19.35x (1.77x, not the study's 1.99x on mixed dates),
which is the number the book is opened on.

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
