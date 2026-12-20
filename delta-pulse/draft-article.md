Draft for review — not published.

# Delta Pulse, and the two things a free hourly feed cannot tell you

An MQL5 indicator that reads buying and selling pressure from tick volume, ported to Pine, measured
on two years of gold, and stopped by two data problems the page never mentions.

## The claim, in the author's words

Delta Pulse was published on the MQL5 code base on 12 December 2026 by Mohammadjavad Manashti
(AlgoNexta) and posted by the @mql5com account on 20 December
([mql5.com/en/code/80923](https://www.mql5.com/en/code/80923)). The page's load-bearing sentences are
these:

> "Measured on MetaQuotes demo history, no costs: XAUUSD H1 profit factor 1.40 over 181 plans. It was
> weak on GBPUSD H1: profit factor 0.75 over 158 plans."

> "Closed bars only, no repaint. A swing is known 4 bars after its low or high"

Two profit factors, two symbols, one method, no costs. That is a stronger claim than most indicator
pages make, because it names the losers as well as the winners.

## What the code actually does

The script estimates order flow from tick volume, which is the only volume a spot FX or CFD feed
carries. For each bar it computes a buy share from the bar's shape, `(close - low) / (high - low)`,
and converts that into a signed delta, `tick volume x (2 x share - 1)`. Where minute history exists it
does something better: it signs each minute's tick volume by the direction that minute closed, and
sums. The author is explicit that the second path is the one he measured and that the first is a
fallback: "Delta here is an estimate of order flow, not exchange data", and "a measured bar is never
compared with an estimated bar".

Those deltas accumulate into a session cumulative delta that resets at the day change. Two events are
then flagged. A **divergence** needs a confirmed swing low (four bars each side), a lower low than the
previous swing within sixty bars, and a rise in cumulative delta between the two swings; it fires when
a bar closes back above the high of the second swing bar within three bars, and it is cancelled if
price trades below the swing low first. A **thrust** is a single bar whose delta is at least 2.5
standard deviations of the previous fifty, closing in the outer quarter of its range and beyond the
previous ten-bar extreme.

Both events carry a 0-40 score built from the size of the divergence against the gross delta in
between, the z-score of the bar, relative volume, the distance to the swing in ATR, and two run
slopes. The trade plan takes the signal at the close, stops beyond the swing, and closes in thirds at
1R, 2R and 3R, moving to break-even after the first target and trailing the first target's stop after
the second, with an eighty-bar time stop. When one bar touches both stop and target, the stop counts
first.

## The port, and what it could not carry

The port is one Pine v6 file, [pine/delta-pulse.pine](../delta-pulse/pine/delta-pulse.pine). It carries
the bar-shape delta, the session reset, the swing logic, both event rules, both scores, and the
author's thresholds as inputs.

It does not carry the minute-signing path. This engine has no per-bar access to the minutes inside a
chart bar, so every bar uses the estimate the source itself falls back to. That is the single largest
fidelity loss in the study, and it is the path the author says he measured.

It does not carry the trade plan either. Pine here plots signals; the plan is a Python replay of the
written rules, with the same stop-first convention, the same thirds, the same break-even and trailing
moves, and the same eighty-bar time stop. The page's profit factors belong to the plan, not to the
signals, which is why the study runs both.

Drawing is lost: no boxes, no dashboard, plots only.

## The measurement

Gold futures, GC=F, hourly, 11,432 bars from 20 December 2024 to 18 December 2026, from the
terminal's own data path. The port produces **401 signals**: 169 divergences (95 buy, 74 sell) and
232 thrusts (127 up, 105 down). Mean score is 24.7 on divergences and 33.7 on thrusts, out of 40.
Bars with `|z| >= 2.5` are 3.8% of the sample, which is roughly what a 2.5-sigma cut should give on a
fat-tailed series.

Replaying the plan without costs:

| Symbol | Mode | Plans | Profit factor | Win rate | Mean R | Net R |
| --- | --- | --- | --- | --- | --- | --- |
| GC=F 1h | signals only | 371 | 1.13 | 52.0% | +0.062 | +23.2 |
| GC=F 1h | default gates | 261 | 1.45 | 57.1% | +0.193 | +50.4 |

The gates are the author's own defaults: an H4 EMA50 trend filter and an ATR band of 0.6 to 2.8. With
them the replay lands at 1.45 over 261 plans against the page's 1.40 over 181. Without them it is 1.13
over 371 plans. Either way the plan clears break-even on two years of gold at a profit factor in the
same neighbourhood as the claim, with more trades than the page reports — but on GC=F futures, which
is a proxy for the spot XAUUSD series the page measured, not that series, and on a different tick
volume source. The comparison is between a proxy and a claim, not a replication of the claim.

![Profit factor: page claim against the replay, and Delta Pulse signals per quarter on GC=F hourly](figures/delta-pulse-results.png)

The left panel is the claim and the replay side by side; the right panel shows the 401 signals are not
clustered in one regime but spread across the two years, roughly fifty a quarter, with the first
partial quarter low only because the series starts in late December.

## The number the tool cannot produce

The page's second statistic is the interesting one, because it is the one that says the method is not
universal. It cannot be recomputed here.

On this feed the GBPUSD hourly series is 12,319 bars and **every one of them carries zero volume**. The
delta formula multiplies tick volume, so delta is identically zero on every bar, the z-score is zero,
no swing pair ever shows a rise in cumulative delta, and the indicator emits nothing at all. Zero
signals, zero plans, no profit factor. The 0.75 is neither confirmed nor contradicted by this study;
it is out of reach without a tick-volume feed.

The gold series has the milder version of the same problem: 416 of 11,432 bars, 3.6%, carry no
volume. Those bars contribute zero delta and cannot trigger anything, which is correct behaviour but
worth knowing when a divergence spans one of them.

And the gold series is not the one the page measured. There is no spot XAUUSD hourly series from this
vendor; GC=F futures is the proxy. Levels, spreads and session gaps differ from spot metal, so the
1.45 is a futures number against a spot claim.

## The defect the cross-check caught

Two implementations, one number each, and they disagreed: the Pine run reported 405 signals, the
replay 401. The four extras sat at bars 7, 9, 13 and 21 — all divergences, all in the first day of
the sample. The swing flags were initialised `true` and only falsified inside the guard that waits
for three swing widths of history, so the warm-up bars carried swings that do not exist and the pair
test compared against them.

Initialising both flags `false` and setting them inside the guard brings the Pine count to 401 and the
family counts to 169 and 232, matching the replay exactly. A single implementation reporting 405 looks
perfectly healthy. Only the second one says which four are wrong, which is the whole argument for
running the cross-check before believing any indicator count.

## What the doctrine says

Three questions went to the NotebookLM notebook "Secrets of the Trading Pros", and the answers are
less comfortable than the numbers.

No book in the notebook names a divergence between price and cumulative delta. Anna Coulling, in *A
Complete Guide To Volume Price Analysis*, introduces delta volume and cumulative delta volume in
Chapter 12, and does not give them a divergence test; in Chapter 4 she treats price and volume
disagreeing as an "anomaly". Worse for a mechanical rule, in the same chapter she states that volume
price analysis "is an art, it is not a science", is subjective, and "does not lend itself easily to
automation or software". López de Prado handles order flow imbalance as a sampling rule in Chapter
2.3.2 of *Advances in Financial Machine Learning*, not as a reversal signal.

So the pattern Delta Pulse trades has no formal statement in this library. That is not a refutation —
the indicator is a codification of a discretionary idea, and codifying a discretionary idea is a
legitimate thing to do. It does mean the page cannot lean on the literature for its thresholds, and
the reader should treat 2.5 sigma, four-bar swings and a sixty-bar gap as fitted choices.

On evidence, the notebook's standard is not profit factor. Ernest Chan, *Quantitative Trading*,
Chapter 3, gives minimum sample sizes in return observations: 681 daily observations for a Sharpe of
1.0 at 95% confidence, 174 for a Sharpe of 2.0, and at most five adjustable parameters as a rule of
thumb. Delta Pulse has at least eight inputs a user can move, and 261 to 371 trades over two years is
not a return series at all. The notebook would ask for a Sharpe, a deflated Sharpe across the
parameter grid, and an out-of-sample split. None of those exist here.

## What this does not establish

It does not establish that the page's 1.40 is right. The replay is on futures rather than spot, on one
symbol and one timeframe, with no costs and no spread, with a Python plan engine that is a reading of
the written rules rather than the original's code. It does not establish that the 0.75 is wrong; that
number was not testable on this feed. It does not establish anything about the minute-signing path,
which is the path the author measured.

What it does establish is narrower and still useful: the indicator's event logic reproduces exactly
across two independent implementations once the warm-up bug is fixed, the plan as written makes money
on two years of gold at roughly the claimed profit factor, and the claim about FX cannot be checked
without a tick-volume feed, a limitation any hourly source without tick volume shares.

## Rerun it yourself

Everything is in [strategy-reviews/delta-pulse](../delta-pulse/): the original `.mq5` with its sha256,
the quoted claims, the Pine port, the two hourly datasets, the measurement and replay scripts, the
doctrine answers with reference counts, and the record with every number above.

```bash
node skills/notebooklm-marketview-research/scripts/terminal_bars.mjs GC=F 1h 2y data/gc_1h.json
node skills/indicator-port-review/scripts/pine_batch.mjs --plan plan.json --pine pine/delta-pulse.pine --out runs.json
python3 scripts/measure.py
python3 scripts/replay.py
```

If you have a feed with real tick volume, the GBPUSD question is still open, and it is the more
interesting half of the page's claim.
