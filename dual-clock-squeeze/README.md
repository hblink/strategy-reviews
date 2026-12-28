# Dual-clock squeeze — review and measurement

**Source status: two posts, one repository.** Post one publishes no code at all, only a
chart and a sentence about two moving averages; post two points at a public Pine
repository, which was cloned and read rather than trusted. The study tests the claim
neither post makes — that the two compressions are worth more together than apart — and
publishes every configuration it tried.

**Verdict in three sentences.** The two clocks do fire together, but rarely: 26 times in
11,433 gold hours, 12 times in ten years of gold daily bars, twice in ten years of SPY.
The interaction that would justify combining them is −1.28 bps [−106.68, +95.32] on gold
hourly, −11.41 [−270.28, +210.02] daily and +145.08 [−68.57, +378.77] on SPY — every
interval spans zero, so the pair is not worth measurably more than either clock alone.
The book it produces is 13 trades and −0.81% on gold hourly against +36.68% for buy and
hold, with a timing null that beats the real dates at the 41.5th percentile, and the
whole grid of nine variants per tape produces nothing that survives the pre-registered
25-event floor.

![The joint cell on GC=F hourly, and the interaction interval](record-gc-f-1h.png)

## 1. What the two posts claim

Full quotations, translations, dates and engagement in [claims.md](claims.md).

Post one, Japanese, 27 Dec 2026: put SMA20 and SMA200 on the chart, wait for the two to
*stick together*, and take the move when they start travelling in the same direction.
The chart is XAUUSD 1H with an ellipse around a converged section and an arrow marking a
$124 fall. It supplies a state, a direction and a picture; it supplies no entry bar, no
stop, no exit and no sample.

Post two, Chinese, 28 Dec 2026: a $697 indicator, *Squeeze Pro*, attributed to John
Carter, has been reproduced free in three Pine v5 scripts. The repository was cloned:
`insideKC(mult) => upperBB <= upperKC(mult) and lowerBB >= lowerKC(mult)` with KC
multipliers 1.0 / 1.5 / 2.0, a `ta.linreg` momentum histogram, and
`launchNow = level == 0 and level[1] > 0` for the release marker. Note the direction of
the multiplier — 1.0 is the *tightest* squeeze, the opposite of what the labels suggest.

The two posts compress different quantities. One compresses the *separation of two
averages*; the other compresses *price around a mean*. Neither asks for both, and that
gap is the study.

![The kiss, drawn honestly: 760 of 11,433 gold hours](chart-1-sma-kiss.png)

## 2. The design

A 2×2 factorial on the joint claim, fixed from the two posts before the run.

- **Trend clock.** `sep = |SMA20 − SMA200| / ATR14`, percentile-ranked against its own
  trailing 250 bars, compressed at rank ≤ 0.20, released on the first bar out of
  compression. The *state* reading (every glued bar) is carried as a variant because the
  post says "from the point where they stick together" and never names a release bar.
- **Volatility clock.** Bollinger(20, 2) inside Keltner(20, 1.5 × mean true range) — one
  of the three grades the repository ships.
- **Direction.** Both average slopes agree, and price sits on that side of both averages.
- **Cells.** both / trend only / volatility only / neither, with every forward return
  signed by the bar's own direction so a cell mean is an edge per event rather than
  long-only drift.
- **Deciding statistic.** The interaction `mean(both) − mean(trend) − mean(vol) +
  mean(neither)`, with a 4,000-replicate circular block bootstrap of horizon-length
  blocks, seed 7.
- **Pre-registered.** A joint cell under 25 events may not produce a verdict, and every
  variant tried is declared so the trial count is the grid size.

## 3. What the bars said

| Tape | Bars | Joint events | Interaction (bps) | 95% CI | Trades | Net | Buy and hold |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GC=F 1h, 2y | 11,433 | 26 | −1.28 | [−106.68, +95.32] | 13 | −0.81% | +36.68% |
| GC=F 1d, 10y | 2,515 | 12 | −11.41 | [−270.28, +210.02] | 5 | +1.83% | +216.78% |
| SPY 1d, 10y | 2,513 | 2 | +145.08 | [−68.57, +378.77] | 1 | +0.95% | +227.14% |

The gold hourly cell means are all positive and close together — both +12.4, trend only
+4.5, volatility only +16.0, neither +6.8 bps — which is the signature of directional
drift rather than a compression effect. Raw return is the wrong scoreboard for a rule
invested 2.3% of the time; the book's Sharpe is −0.118, 0.106 and 0.131 against buy and
hold's 0.757, 0.755 and 0.742.

The one number worth carrying forward is not the joint cell but the volatility clock
alone on gold daily: +73.88 bps [−29.97, +185.06], the largest single-clock contrast in
the study, and it does not need the trend clock to fire. That is a hypothesis for another
study, not a result from this one.

## 4. Sensitivity: nine configurations per tape

Twenty-seven rows in [sensitivity.csv](sensitivity.csv); the tables are in
[study.md §6](study.md#6-sensitivity-nine-configurations-per-tape). Three rows have
intervals that exclude zero — two positive on SPY with 11 and 8 events, one negative on
gold with 8 events — and all three are blocked by the 25-event floor, disagree with each
other in sign, and disagree with the literal readings on the same tape. A grid that
produces that pattern contains a search, not a finding.

## 5. Pine versus Python

| Tape | Pine trades | Pine return | Pine maxDD | Python trades | Python return | Python maxDD |
| --- | --- | --- | --- | --- | --- | --- |
| GC=F 1d | 5 | +1.76% | 5.87% | 5 | +1.83% | 6.42% |
| SPY 1d | 1 | +0.95% | 0.50% | 1 | +0.95% | 1.83% |
| GC=F 1h | 14 | +1.18% | 4.30% | 13 | −0.81% | 4.31% |

The daily tapes agree trade for trade and on dates. The hourly tape does not: the Pine
engine's `ta.percentrank` returns a value on a partial window where
`rolling(250, min_periods=250)` refuses, so Pine enters one extra trade at bar 386,
inside the warm-up. That single trade moves the book from −0.81% to +1.18% and flips its
sign, which is the most useful thing the parity run produced: a result that flips on one
warm-up bar is a statement about the size of the book.

![Pine and Python on the same hourly bars](parity-gc-f-1h.png)

## 6. What ships, and what it is not

`code/dual-clock-squeeze.pine` is a research indicator: both clocks drawn, the joint
release marked, the direction gate applied, and a 450-bar warm-up enforced so the two
implementations agree. It is not a validated edge, not a reproduction of Squeeze Pro
(clock two is one of its three grades and none of its momentum or EMA logic), and not a
system that beat buy and hold on any tape here.

The primary texts argue against the trend clock rather than merely omitting it: Manning's
*Proven Chart Patterns* requires the cross to *hold*, and Grimes finds moving-average
slope does not test well in quantitative testing. Both are quoted in
[study.md §3](study.md#3-what-the-primary-texts-say).

## Files

| File | What it is |
| --- | --- |
| `study.md` | the full study: claims, literature, design, results, sensitivity, limits |
| `claims.md` | both posts quoted and translated, with what each supplies and omits |
| `record-gc-f-1h.json`, `record-gc-f-1d.json`, `record-spy-1d.json` | the three study records, one per tape |
| `record-*.png` | the figure drawn from each record |
| `summary.json` | the three tapes side by side |
| `sensitivity.csv` | all 27 configurations |
| `parity.json`, `parity-gc-f-1h.png` | the Pine-versus-Python run on identical bars |
| `provenance.json` | sources, bar counts, checksums, and how the published copies differ from the run |
| `code/dual-clock-squeeze.pine` | the indicator |
| `code/dual_clock.py` | standalone reference implementation, numpy and pandas only |
| `code/make_figures.py` | redraws a record figure from its JSON |
| `chart-1-sma-kiss.png`, `chart-2-squeeze-pro.png` | the two charts used in the public replies |
