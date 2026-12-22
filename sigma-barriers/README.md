# Sigma Barriers

An indicator that answers "how wide should my stop be" by measuring, not predicting.

`sigma-barriers.pine` (Pine v6) draws the stop and target distances that contained a stated share of
past windows, expressed in the volatility known at the entry bar, and prints the sample behind each
number. It has no arrows, no signals, no win rate and no claims.

![SPY daily](chart-spy-1d.png)

## The gap it fills

The crowded end of the indicator market is signals. Every listicle leads with RSI, MACD, VWAP,
Bollinger, ATR, SuperTrend and Ichimoku; the most-boosted community scripts are SMC and Lorentzian
Classification. The complaints are consistent and specific: arrows that repaint, win rates that
cannot be reproduced, alerts that fire during history load. One 2026-07 request on a public MQL5
project asks, in effect, for "arrows confirmed on bar close" — the bar is not closed, so the arrow
moves. (Source: `forge.mql5.io/allanninal/range-filter-signals`, "Why it was built" and the
non-repainting section.)

Meanwhile the question traders actually argue about — how far to put the stop — is answered on
forums with round percentages (2%, 5%, "below the swing low") that cannot be right across
volatility regimes. That is the thin space, and it is the one the doctrine already covers:
volatility-scaled barriers rather than fixed ones.

## Method

For each completed `h`-bar window on the loaded history:

1. **Volatility.** RiskMetrics EWMA variance of log returns, `s2_t = λ r_t² + (1-λ) s2_{t-1}` with
   `λ = 2/(span+1)`, converted to price units as `σ_px = sqrt(s2) · close`. Hand-rolled on purpose:
   `ta.stdev` is a rolling SMA statistic and would mix a window average into a point-in-time estimate.
2. **Excursion.** With the entry price `c0` and σ frozen at the entry bar:
   `MAE = (c0 − min(low)) / σ_px` and `MFE = (max(high) − c0) / σ_px` over the next `h` bars.
3. **Percentiles** P50/P80/P95 of MAE and MFE, linearly interpolated, drawn as dashed levels at
   `close ± P · σ_px` — one unit throughout, never mixed with ATR.
4. **Two counts** that make the panel falsifiable: the share of windows whose MAE stayed inside the
   user's stop, and how often the target was reached before the stop (a first-touch, bar-by-bar walk,
   not an endpoint comparison).

Defaults: span 32, horizon 20 bars, non-overlapping windows, 2σ stop, 3σ target, minimum 30 windows.

Four details the review forced:

- **Non-overlapping windows by default.** Overlapping windows are pseudo-replication: 500 windows of
  20 bars are about 25 independent blocks. The panel says which mode is active and the sample size
  it is quoting.
- **EWMA warm-up gate.** The variance is seeded from the first return on the chart, so early bars
  carry a variance that is far too small and would inflate every ratio. Entries inside the first
  three spans are refused and counted under "windows skipped". Before this gate, SPY showed a P95
  MAE of 11.2σ driven partly by the seed.
- **Tail flag.** With fewer than 100 windows the P95 rows are marked `*`: a 95th percentile over 120
  windows rests on six observations.
- **The panel states its own status.** Date range, n, σ as a percentage of price, and an explicit
  "in-sample: no OOS split" row. The quantiles and the reader's verdict use the same bars.

## Results

Daily bars, 10 years, span 32, horizon 20, non-overlapping, 2σ stop / 3σ target. Full table in
`sigma-evidence.csv`.

| symbol | n | σ (% of price) | MAE P50/P80/P95 | MFE P50/P80/P95 | inside 2σ | target first |
|---|---|---|---|---|---|---|
| SPY | 120 | 1.54 | 2.35 / 5.82 / 11.48 | 3.15 / 5.43 / 7.06 | 43.3% | 42.5% |
| QQQ | 120 | 2.24 | 2.30 / 5.14 / 9.63 | 3.48 / 6.20 / 9.86 | 45.8% | 45.0% |
| AAPL | 120 | 1.43 | 2.00 / 5.62 / 10.28 | 3.84 / 7.09 / 10.43 | 50.0% | 47.5% |
| MSFT | 120 | 2.32 | 2.15 / 4.74 / 7.75 | 3.23 / 6.76 / 9.88 | 49.2% | 45.0% |
| NVDA | 120 | 5.88 | 2.38 / 4.83 / 9.32 | 3.81 / 6.43 / 13.37 | 44.2% | 43.3% |
| TSLA | 120 | 3.69 | 2.33 / 5.25 / 8.57 | 2.57 / 6.77 / 13.17 | 45.0% | 41.7% |
| AMD | 120 | 6.31 | 2.37 / 4.79 / 7.71 | 3.38 / 7.45 / 14.76 | 45.8% | 46.7% |
| META | 120 | 2.80 | 2.06 / 5.61 / 9.49 | 3.32 / 6.21 / 8.91 | 48.3% | 46.7% |

Three readings, all descriptive:

- **The median adverse excursion is nearly constant in σ and wildly different in percent.** Daily σ
  ranges from 1.43% (AAPL) to 6.31% (AMD), a factor of 4.4; the median MAE sits between 2.00 and
  2.38σ across all eight. A 5% stop is therefore generous on AAPL and suicidal on AMD in the same
  twenty sessions. This is the Grimes point (ch8) and the AFML ch3 point, measured rather than
  asserted.
- **A 2σ stop survives less than half of all windows** (43.3–50.0%). Twenty bars is long enough for
  ordinary noise to reach 2σ; if a stop must hold most of the time on a daily chart, it belongs
  nearer P80.
- **A 3σ target ahead of a 2σ stop is reached first only 41.7–47.5% of the time** — at a 1.5:1
  reward-to-risk, that is roughly break-even before costs, not an edge. The panel reports the count
  so the reader can see the arithmetic rather than take a win rate on trust.

The MAE tail is heavier than the MFE tail (P95 7.7–11.5σ against 7.1–14.8σ with a fatter spread
across symbols), which is the shape crashes leave in a series measured against the volatility known
*before* them.

## Verification

The panel is not trusted on its own. `crosscheck.py` recomputes every printed figure in numpy from
the same bar dumps, independently of the Pine engine. Worst absolute disagreement across the eight
symbols: **0.033**, which is the rounding of the panel's own display format. The indicator also
evaluates clean through MarketView Terminal's own engine (`evaluatePine`, 2,513 daily bars, 572 ms)
and renders through `renderPinePng`.

## What was cut, and why

- **No entry rule.** Conditioning MAE/MFE on a signal would make the numbers a backtest of that
  signal. Unconditional excursion from arbitrary bars is the conservative envelope for any rule the
  user later applies, and it keeps the indicator honest about what it measures.
- **No ATR anywhere.** ATR is a range estimator; σ is a return estimator. Mixing them invites
  comparing two different quantities in one sentence.
- **No win rate, no expectancy, no arrows.** Every one of those requires a fee and slippage model and
  an out-of-sample split, none of which an overlay can supply. The `target first` count is a
  first-touch tally, labelled as such.
- **No parameter search for k.** The stop and target are user inputs, echoed on the panel, so a
  reader cannot mistake a fitted pair for a discovered one.

## Limits

- **In-sample by construction.** The quantiles describe the bars on the chart. There is no OOS split
  and no purging; AFML ch7 and ch11 exist because that matters. A forward test is the next step, not
  a feature of this script.
- **Twenty bars is not twenty days.** The horizon is in bars; on an intraday chart the same setting
  spans hours.
- **No fees, no slippage, no gaps.** Highs and lows are assumed fillable. An overnight gap through
  the stop is not modelled.
- **The sample is short in effective terms.** 120 independent windows over 10 years is 120 windows,
  not 2,400 overlapping ones; the tail rows carry a `*` when it is worse than that.
- **Fixed horizon.** AFML's triple barrier also has a vertical wall; this script has only the wall,
  and measures excursions inside it.

## A data defect found on the way

The same measurement was attempted on 4-hour bars and produced impossible numbers: a median MAE of
16σ. The cause is the data, not the script. In the 4-hour dumps pulled through MarketView Terminal's
own feed, the last bar of a session frequently carries a high or low that is inconsistent with its own
open and close — AAPL on 2025-08-08 prints `O 229.35 H 1178.37 L 194.27 C 229.99`, a 428% range;
TSLA shows 131%, SPY 29.5%. Between 15% and 45% of 4-hour bars are affected depending on the symbol,
and the daily series are clean by comparison (SPY's worst daily bar is the March 2020 session at
10.1%).

Any high/low-based measurement on 4-hour data is therefore unusable until that feed path is fixed;
close-only work such as the Lorentzian review is unaffected. This is filed separately rather than
worked around here, because a quantile of a corrupt low is still corrupt.

## Files

- `sigma-barriers.pine` — the indicator.
- `chart-spy-1d.png`, `chart-nvda-1d.png` — rendered on 2,513 daily bars each through `renderPinePng`.
- `sigma-evidence.csv` — per-symbol panel numbers, σ, dates and the numpy disagreement.
- `RESEARCH.md` — the demand evidence, the doctrine passages and the design review that shaped it.
