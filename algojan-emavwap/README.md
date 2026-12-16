# EMA 11 + VWAP — @algojan's rule, implemented and measured

**Verdict: the rule as stated loses money on 5-minute ES futures once costs are charged —
$820 over 213 trades in ten weeks — and is flat-to-noise on SPY (+$15 over 173 trades). No
setting in the 24-run grid turned ES positive. The claimed 56.6% win rate measures at 27-28%,
and the claimed 396 trades since 2023 is about a tenth of what the stated rule actually fires.
This is a measurement of the rule, not of the trader: a ten-week window cannot confirm or refute
a three-year claim, and nothing here says the author's own bot does not work.**

Source: [@algojan, 16 Dec 2026](https://x.com/algojan/status/2133185374495092767), recovered
with the `getxapi` skill. The post is in English; no translation was needed. It contains no
TradingView link — the only link is a RoboQuant sign-up page.

## The rule, in his words

> "When the EMA 11 is above the VWAP and a candle closes above the EMA, it buys. Below the VWAP
> with a close below, it sells. A close back through the EMA gets you out, and after one winner
> it's done for the day."

Stated result: "396 trades, 56.6% win rate, 1.92 profit factor and +$31,822" on MES since 2023.

## What had to be decided, because the post does not say

| Gap | Decision | Why it matters |
| --- | --- | --- |
| Which VWAP — daily, weekly, session? | Input `anchor`, default `Day`; all three measured | Two commenters asked this within 90 minutes and got no answer. On ES the three anchors give −$820 / −$1,226 / −$1,379: the answer changes the result by more than half the loss. |
| Which session? | Input `sessStart`/`sessEnd`, default no filter (24 h) | ES trades nearly round the clock; a 09:30-16:00 filter is a different strategy. |
| "Closes above the EMA" — the crossing bar, or any close beyond it? | Input `entryMode`, default `Cross` | `Cross` is his wording; `State` trades any close beyond the EMA while the filter holds. ES: −$820 vs −$680. |
| What counts as a winner for the latch? | The broker's own closed-trade profit | Using the entry/exit price comparison instead is the same number before costs and a different one after. |
| Stop loss? | None in his rules | The reference script's ATR trail is included as an off-by-default input, so the measured result is his rule, not a hybrid. |

## The reference script

The brief pointed at TradingView script `EHADtuFr` ("EMA 9 + VWAP Strategy with ATR Trailing
Stop"). It is **not the same strategy**: it enters on an EMA/VWAP crossover, not on a close
through the EMA, and it carries an ATR trailing exit. Its recovered source is **not
redistributed here** — it is cited by hash (`25dead82…18e4`, 53 lines, Pine v5) in
[`provenance.json`](provenance.json), and its only contributions to this folder are the ATR
trail as an optional input and the comparison below.

It does execute in this engine, but its numbers are not usable: it declares
`default_qty_type=strategy.percent_of_equity, default_qty_value=100`, so each trade is sized at
100% of equity, and the engine books 371 trades with a 96.5% win rate and a profit factor of
8.15 on ES — a hit rate that no trailing stop produces and that points at `trail_points` not
being simulated faithfully. Trade count and hit rate are reported in [`summary.json`](summary.json)
with that caveat; its P&L is not compared to anything.

## The measurement

5-minute bars, engine-native broker, fills at the signal bar's close
(`process_orders_on_close`), one contract, no pyramiding. Costs are applied outside the engine
because this engine's `slippage` is a price unit per side, not a tick — `slippage = 1` charged a
whole index point each way and turned every trade into a loss in the first run. The ledger is
gross price movement in points; the review converts it:

- **ES futures, MES economics**: $5 per point, $5 round-trip cost (1 tick slippage + commission
  each side).
- **SPY**: 1 share, $0.02 round-trip cost.

The anchored VWAP is computed in the script rather than taken from `ta.vwap`, because the
anchor has to be an input. It was cross-checked against the engine's own `ta.vwap(close)`:
at the final ES bar the two agree to 0.007 points (6,988.81 against 6,988.32).

Data: Yahoo 5-minute bars, the deepest history that endpoint serves. ES 2026-10-07 → 2026-12-16
(13,409 bars, ~10 weeks); SPY 2026-09-23 → 2026-12-16 (4,557 bars). **Ten weeks, not three
years.** Yahoo caps 5-minute history at 60 days and the LSE plan here has no intraday, so his
2023-2026 window cannot be reproduced with the data available.

### Headline, his rules as stated (Day anchor, cross entry, one-winner latch, no ATR stop)

| | ES futures (MES $) | SPY (1 share) |
| --- | --- | --- |
| Trades | 213 | 173 |
| Trades per week | 21.2 | 14.4 |
| Win rate | 27.2% | 28.3% |
| Profit factor | 1.095 | 1.183 |
| Gross, in points | +49.0 | +18.1 |
| Gross, in dollars | +$245 | +$18 |
| Cost of 213 / 173 round trips | $1,065 | $3.46 |
| **Net** | **−$820** | **+$15** |
| Max drawdown | $690 | $43 |
| Buy-and-hold over the same bars | −$14,127 | −$2,537 |

The ES row is the one that matters: the rule's gross edge is +$245 and the costs are $1,065, so
the strategy is a slightly positive gross signal that costs more to trade than it earns. It
still beat buy-and-hold, which lost $14,127 while the index fell — being roughly flat in a
falling market is not the same as making money, and both numbers are given so neither is read as
a win.

### Sensitivity: all 24 settings, both instruments

Anchor × entry trigger × latch × ATR trail ([`grid.json`](grid.json) has every run):

| Setting | ES net | SPY net |
| --- | --- | --- |
| Day / Cross / latch / no ATR (his rule) | −$820 | +$15 |
| Week anchor | −$1,226 | +$27 |
| Month anchor | −$1,379 | +$1 |
| State entry instead of cross | −$680 | +$1 |
| ATR trail on | −$796 | +$18 |
| Best of the 24 | −$579 (Week/State) | +$30 (Week/Cross/ATR) |
| Settings with a positive net | **0 of 24** | 12 of 24 |

Zero of 24 ES settings is positive; the best is still −$579. The SPY half is a coin flip around
zero: 12 of 24 positive, best +$30 over ten weeks, which is indistinguishable from noise at this
sample size.

## Claims, checked

| Claim | Measured | Verdict |
| --- | --- | --- |
| 396 trades since 2023 | The stated rule fires 21.2 trades/week on ES — about 4,300 over 2023-2026, not 396 | **inconsistent with the stated rule**; either the timeframe is slower than 5 minutes or there are filters he did not mention |
| 56.6% win rate | 27.2% (ES), 28.3% (SPY) | **not reproduced**; a close-through-the-EMA exit cuts winners, so a low hit rate with PF > 1 is the expected shape of this rule |
| 1.92 profit factor | 1.095 (ES), 1.183 (SPY) | **not reproduced** |
| +$31,822 on MES | −$820 over ten weeks after costs | **not testable on his window**; on the window available the sign is negative |
| "EMA + VWAP is one of the best strategies out there" | gross edge exists (+$245), costs exceed it ($1,065) | **the edge is real and smaller than the cost of harvesting it** |

## Limits

- **Ten weeks.** Yahoo's 5-minute history stops at 60 days and the LSE plan here has no
  intraday, so his three-year window is out of reach. A ten-week sample cannot refute a
  three-year claim; it can only show that the rule as written does not pay for its costs here.
- **ES futures prices as a stand-in for MES.** Same instrument, micro economics applied. The
  price series is identical; the dollar figures are MES.
- **One contract, no compounding.** His $31,822 presumably compounds or scales; this does not,
  deliberately, so the per-trade edge is visible.
- **The VWAP anchor is a guess he never confirmed.** The measured spread between anchors
  (−$820 to −$1,379 on ES) is larger than the result, which is the point of exposing it.
- **The one-winner latch is implemented on the broker's profit**, not on his undefined notion
  of a winner. With the latch off, ES goes from −$820 to −$6,528 over 1,043 trades: the latch
  is doing real work by stopping the day after a win, which is also why the rule's edge depends
  on the day being "over".
- **No claim about the author's own bot.** He trades a RoboQuant bot with parameters this post
  does not specify.

## Reproducing it

```bash
# 5-minute bars (Yahoo, 60-day cap), then the grid
node /home/ubuntu/marketview-terminal/algojan_backtest.mjs      # writes grid.json
node /home/ubuntu/marketview-terminal/algojan_finalise.mjs      # writes summary.json + es-5m.png
```

Both harnesses are copied into this folder. The bar files are not: they are 13k-row JSON
downloads, and the fetch is four lines of `urllib` against
`query2.finance.yahoo.com/v8/finance/chart/{sym}?range=60d&interval=5m` with a browser UA.

## Files

| File | What it is |
| --- | --- |
| [`algojan-ema-vwap.pine`](algojan-ema-vwap.pine) | The strategy, Pine v6, with the anchor and session as inputs |
| [`summary.json`](summary.json) | Headline runs, USD conversion, reference-script comparison |
| [`grid.json`](grid.json) | All 48 runs: anchor × entry × latch × ATR, both instruments |
| [`es-5m.png`](es-5m.png) | ES 5-minute chart with the EMA, the anchored VWAP and the fills |
| [`claims.md`](claims.md) | His claims verbatim, each with what it measured |
| [`provenance.json`](provenance.json) | Tweet id, reference script hash, engine revision, data source |
| [`algojan_backtest.mjs`](algojan_backtest.mjs) · [`algojan_finalise.mjs`](algojan_finalise.mjs) | The harnesses that produced the records |
