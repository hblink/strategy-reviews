# NQ 4-day Williams %R dip — @PropQuantX's rule, measured

**Verdict: the rule reproduces.** 191 trades on Nasdaq-100 daily bars, 78.0% win rate, profit
factor 3.33 gross, mean +1.01% per trade with a bootstrap interval of [+0.64, +1.36], and no
out-of-sample decay — 66 trades after 2018 at a higher average than the 125 before it. The
conditional edge is distinguishable from zero after a multiple-testing haircut. Three things in
the post do not survive contact with the chart: the **+$208,174 headline is full-size NQ at
$20/point, not the MNQ size the post recommends** (that pays about $26,600), the profit factors
omit the $3,000 of costs the author's own chart charges, and "no stop" hides a −16.35% single-trade
excursion that a 6x lever to match buy-and-hold volatility would turn into a wiped account.

Source: [@PropQuantX, 16 Dec 2026 14:14 UTC](https://x.com/PropQuantX/status/2133204046919909869),
31 likes, 1,724 views, one attached image. English, no translation needed. No TradingView link
and no code in the post: the rule is described in five lines and the code is behind a Discord.

## The rule, in his words

> "Buy at the close when 4-day Williams %R is below -90 and price is above the 200-day SMA. Sell
> at the first close where %R goes above -20, or after 10 trading days. No stop, no target, one
> trade at a time."

Stated result: "2003 to 2017 (In sample): 121 trades, PF 2.61. 2018 to 2026 (Out of sample): 66
trades, PF 2.88, 77.3% win rate, +$208,174."

The image adds what the text leaves out: 187 trades, net **$257,499**, max drawdown **−$29,005**,
Sharpe **0.61**, win rate **75.9%**, average win **$2,808.58** against average loss **−$3,140.43**
(R:R 0.89:1), 17-trade win streak, costs at **$2.50/side plus one tick of slippage**, sample
"Mar 2003 – Dec 2026", instrument "NQ · Daily".

## What had to be decided, because the post does not say

| Gap | Decision | Why it matters |
| --- | --- | --- |
| Which NQ series — front-month future, continuous contract, cash index? | `NQ=F` from Yahoo; `^NDX` measured as a cross-check | Trade counts move from 191 to 236 and the OOS profit factor from 3.51 to 2.85. The rule survives both, the decimals do not. |
| Williams %R on the 4-bar high/low range, or on closes only? | High/low, the standard form; the close-only variant measured too | Close-only fires 519 trades at PF 1.71 instead of 191 at 3.33 — the definition is the difference between a rule and a different rule. |
| "Buy at the close" — which close? | The close of the signal bar, i.e. an MOC fill | Pine's default fills at the next open, which is a different and worse rule; `process_orders_on_close=true` is set in the `.pine` for this reason. |
| "After 10 trading days" — including the entry bar? | Exit at the close of the 10th bar after entry | Affects 12 of 191 trades; the other 179 exit on the %R signal. |
| Costs | None in the Python record, $2.50/contract and 1 point slippage in the Pine run | The gap between PF 3.33 and 3.12 is exactly those costs. |

## Replication

Bars: Yahoo daily `NQ=F`, 2002-01-02 → 2026-12-15, 6,304 bars, last unclosed session dropped —
the upstream MarketView Terminal's chart route reads. Fills at the signal close, one position.

| Window | Post | Measured |
| --- | --- | --- |
| 2003–2017 | 121 trades, PF 2.61 | 125 trades, PF 2.714, win 77.6%, mean +0.83%, Sharpe 0.66 |
| 2018–2026 | 66 trades, PF 2.88, win 77.3%, +$208,174 | **66 trades**, PF 3.51, win 78.8%, mean +1.37%, Sharpe 0.64 |
| Full | 187 trades, PF 2.82 (image) | 191 trades, PF 3.33, win 78.0%, Sharpe 0.92 |

The out-of-sample trade count matches exactly and the win rate is within 1.5 points. The profit
factors come out higher because the record is cost-free; charging the author's own $2.50/side and
one tick brings the Pine run to PF 3.12 and the average win down to the size he reports.

## Is the edge distinguishable from noise?

| Test | Result |
| --- | --- |
| Per-trade mean | **+1.01%**, bootstrap CI **[+0.64, +1.36]**, t = 5.66, n = 191 |
| 5-bar forward return, signal bars vs all others | **+58.5 bps**, circular block bootstrap (21-bar blocks, 4,000 reps) CI **[+25.4, +93.7]**, p = 0.0005 |
| Sharpe, in-market series vs buy-and-hold on identical bars | **0.92 vs 0.60** |
| CAGR at 15.6% exposure vs buy-and-hold | 7.76% vs 11.70% — the Sharpe win is bought by being flat 84% of the time |
| Deflated Sharpe, 200 / 2,000 / 10,000 trials | 0.965 / 0.872 / 0.766 |

The rule is not a knife-edge. Entry −85/−95, hold 5/15 and exit −15/−30 all stay profitable
(PF 1.65–3.25), and the SMA filter is load-bearing: without it, PF 2.04 on 290 trades instead of
2.84 on 191.

## Risk the post does not price

- **No stop.** Worst closed trade −11.57% (27 Jul → 10 Aug 2011); worst excursion while open
  −16.35%; 44 of 191 trades were more than 3% underwater at some point; max drawdown on the
  in-market equity −22.7%. The author's own image shows −$29,005 against $257,499.
- **Overnight gap risk** on every position, by design.
- **Sustained bears.** 2011 −248 index points, 2022 −301 on a single trade. The SMA filter keeps
  it out of most of the damage, not all.
- **Longest losing streak is 3.** The 78% win rate is many small wins against occasional larger
  losses (average win 0.89x average loss, as his own image states), not a smooth curve.
- **The in-sample label is cosmetic.** Four parameters were chosen with the whole 2003–2026 chart
  in view; 2018–2026 is out-of-sample only relative to a choice already made. The parameter
  neighbourhood is what carries the weight, and it holds.

## Pine parity

`nq-wr4-dip.pine` is the rule written as stated, run through MarketView Terminal's own Pine broker
on the identical bars (`pine-ledger.json`, `nq-wr4-pine.png`):

| | Python record | Pine broker |
| --- | --- | --- |
| Closed trades | 191 | **191** |
| Entry and exit dates identical | — | **191 of 191** |
| Win rate | 78.0% | 77.0% (two marginal trades flipped by costs) |
| Profit factor | 3.33 gross | 3.12 with $2.50/contract and 1 point slippage |
| Net | +16,020 points gross | +15,061 points |

Two independent engines, same 191 fills on the same dates. The remaining differences are the
cost model, not the rule.

The PNG the engine renders is its last 180 bars; the ledger and the 191 fills behind the table
above are the full 6,304.

## Files

| File | What it is |
| --- | --- |
| `claims.md` | The post's claims verbatim, with the image's figures beside them |
| `provenance.json` | Tweet id, retrieval, image hash, bar source, engine revision |
| `nq-wr4-dip.pine` | Pine v6 strategy, inputs for every parameter |
| `nq_rule_check.py` | Fetches bars, measures the rule, writes the record, trades and figure |
| `record.json` | Every number in this README, with the windows, intervals and sensitivity grid |
| `trades.csv` | The 191 trades: entry, exit, points, return, exit reason |
| `pine-ledger.json` | The Pine broker's ledger for the same bars |
| `nq-rule-equity.png` | Equity against buy-and-hold, and drawdown, from `record.json` |
| `nq-wr4-pine.png` | The Pine run rendered on the bars it filled |

Reproduce: `python3 nq_rule_check.py` (needs pandas, numpy, matplotlib; the desk metrics are used
when `marketview-research` is importable and the record says when they were not), then
`node scripts/pine-strategy.mjs nq-wr4-dip.pine bars.json NQ 1D nq-wr4-pine.png` from
`marketview-terminal`.

## What this is not

A measurement of one rule on one instrument over one sample, not a verdict on the trader and not
a forward test. The out-of-sample window is in the past; nothing here says the next 66 trades
look like the last 66. Costs are modelled at one tick and $2.50 a side, which is optimistic for
an MOC fill on a −90 %R day. The dollar figures assume one contract held throughout, with no
compounding and no margin calls — at 6x leverage to match buy-and-hold volatility, the −16%
excursion is a margin event, and this record does not model it.
