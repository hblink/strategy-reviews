# Does the 3-1-2 structure's 2 (a break of the inside range) reach the edge of the marked range more often than its own risk-reward arithmetic needs?

**Verdict: inconclusive.** mean net R per break of the 1 +0.07R (95% CI -0.10 to +0.28, n=121 breaks)

Record: `strat-312-structure.json` (checksum `b572e824ea5572e4`) · figure: `strat-312-structure.png` ·
design: `strat_structure_barrier` · data: London Strategic Edge v3 export, SPY daily,
2016-12-15 to 2026-12-14, 2512 bars, dataset `ab08027da3592f63`.

## The rule that was measured

On 1d bars for SPY, anchor the range as the trailing 20-bar high-low range, find the first swing high and first swing low strictly inside it (one candle on each side), and take every break of that box as a signal: target the range edge on the traded side, stop the opposite range edge or the opposite side of the 1, time exit after 20 bars, entry at the next bar's open. Charge 2.0 bps per round trip and report the mean net R with a circular block bootstrap interval. The range is a reconstruction of a level the script asks the trader to type; no out-of-sample split is run and no parameter is optimised inside the sample.

## What came out

| side | n | target_share | stop_share | breakeven_p | mean_r_net | mean_bars_held |
| --- | --- | --- | --- | --- | --- | --- |
| 2U (long) | 66 | 0.758 | 0.076 | 0.79 | 0.165 | 7.1 |
| 2D (short) | 55 | 0.618 | 0.273 | 0.684 | -0.051 | 6.4 |
| both | 121 | 0.694 | 0.165 | 0.742 | 0.067 | 6.8 |

The target share is the share of breaks that reached the range edge before the stop;
`breakeven_p` is the hit rate the geometry needs, net of the 2 bps round
turn (risk / (risk + reward)). Mean net R is in units of the distance to the stop.

| volume regime | n | target_share | mean_r_net |
| --- | --- | --- | --- |
| >= 1.5x the 20-bar median | 25 | 0.72 | -0.087 |
| < 1.5x | 96 | 0.688 | 0.107 |
| volume unknown | 0 | nan | nan |

The book holds one position at a time, so it is in the market 24% of the
days; the benchmark is fully invested. That makes the raw-return row a comparison of two
different risk budgets and it is printed for accounting, not as the answer. The question
this study asks is the barrier one in the table above.

## Every reading tried

| variant | symbol | events | mean_r_net | ci | target_share | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| literal reading: 20-bar anchor, stop past the range | SPY | 121 | 0.067 | [-0.10, +0.28] | 0.694 | inconclusive |
| slower anchor: 10-bar range | SPY | 128 | 0.039 | [-0.09, +0.23] | 0.742 | inconclusive |
| wider anchor: 40-bar range | SPY | 108 | -0.025 | [-0.09, +0.04] | 0.602 | inconclusive |
| stop past the 1 instead of the range | SPY | 121 | -0.01 | [-0.15, +0.15] | 0.645 | inconclusive |
| break 10 bps through the edge | SPY | 108 | 0.063 | [-0.12, +0.30] | 0.685 | inconclusive |
| the 1 never expands | SPY | 120 | 0.058 | [-0.10, +0.26] | 0.675 | inconclusive |
| QQQ on the same dates | QQQ | 138 | 0.006 | [-0.13, +0.13] | 0.659 | inconclusive |
| IWM on the same dates | IWM | 129 | -0.04 | [-0.17, +0.08] | 0.566 | inconclusive |

A conclusion that survives all of these is a finding; one that does not is a choice, and
the record says which. The anchor length is the field the published script leaves to the
trader, so it is the one that matters most: the verdict is the same at 10 and 40 bars
because in every case the interval covers zero.

## Method

- 1d bars for SPY from the London Strategic Edge v3 export, split- and dividend-adjusted, indexed by the date the data carries (each symbol stamps its own session time, so dates are normalised before anything is aligned).
- The range (the 3) is reconstructed, not typed: it is the trailing 20-bar high-low range ending one bar before each swing search, and it stays fixed until a side of it is taken out. The swing test is the source file's: one candle on each side, strictly inside the range, and a swing taken out before both are found is dropped.
- The 1 is boxed when both a swing high and a swing low are inside the range. A break is 0 bps through either edge of the 1, read on the close; the position opens at the next bar's open, so no fill uses a price the bar had not printed. The first break stands; a break of the other side before the range resolves replaces it as the standing signal.
- Target is the range edge on the traded side (the far edge of the script's 2 box); stop is the opposite range edge when stop_mode is 'range', or the opposite side of the 1 when it is 'one'. Time exit after 20 bars at the close. A bar that touches both the target and the stop is read as the stop, because the intrabar order is not observable from OHLC; a bar that opens beyond a level fills at the open.
- Each round trip is charged 2 bps in total and reported in R units (the distance to the stop is 1R), so the break-even hit rate of the geometry is risk/(risk+reward) net of that cost and is printed beside the realised one.
- Interval: circular block bootstrap over the 121 signals in date order, 20-signal blocks, 4,000 replicates, seed 7, percentile endpoints. Blocks keep the clustering of breaks inside one range and the overlap of holding windows; dependence across blocks is discarded.

## What this cannot tell you

- The 3 is a reconstruction. The published script has the trader type the high and the low, so its own range cannot be tested; a trailing high-low range is one reading of the intent, and the record prices 10 and 40 bars beside 20.
- Signals cluster inside a single range and holding windows overlap, so the effective sample is smaller than the event count; the block bootstrap only partly repairs that.
- One instrument, one window, daily bars. It says nothing about another symbol, another timeframe, or the years after the sample.
- Targets sit at the range edge a few bars away on a trailing anchor, so the reward is often small and the geometry is sensitive to the exact anchor.
- The intrabar convention is fixed, not measured: touching both levels in one bar is scored as a loss, and gaps are filled at the open. A live trader's fills depend on order type and queue position, which no OHLC test can see.
- Costs are a flat round-turn charge; no borrow, no financing, no market impact, and no allowance for the slippage a stop in a fast tape actually pays.
