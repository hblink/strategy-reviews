# The panel says closed bars. The code reads the bar in progress.

*Draft for review — not published. Every number about my own runs comes from `record.json`, written by the guarded runner from the engine's own output. The author's figures are quoted from the tool's page and marked as such.*

---

Deian Ivanov's **MTF Trend Dashboard** (mql5.com/en/code/80666, published 7 December 2026) is a small, tidy MetaTrader 5 indicator. It draws a panel with one row for each of M5, M15, M30, H1, H4 and D1, and each row carries four facts: whether the fast EMA is above the slow EMA, whether price is above the slow EMA, the RSI, and a BUY / SELL / FLAT verdict. A bottom line rolls the six rows into STRONG BUY through STRONG SELL. The panel refreshes every few seconds, the inputs are the two EMA lengths, the RSI period, a corner and some cosmetics. It never trades.

The page also makes one promise that decides how the panel should be read:

> Signals are calculated on closed bars; alerts fire once per bar.

I downloaded the file to check that sentence. It is 168 lines and 6,930 bytes on the page, 7,098 bytes on disk, and it says no such thing.

## What the source actually does

Three lines settle it.

`EmaTf()` fills its working arrays with a loop that runs from `shift+depth-2` down to `shift`, and every caller passes `shift = 0`. `RsiTf()` runs its loop from `depth` down to `0`. And the price cell is filled with `iClose(_Symbol, g_tf[r], 0)` — the close of the bar in progress, not the last one that closed.

So each row is computed on the newest higher-timeframe bar, including the part of it that has not happened yet. On an H4 row at 10:05, the H4 bar being read is the one that closes at 12:00. That is the opposite of the page's sentence, and it is the difference that matters: a row that reads a forming bar changes while you watch it, and the change is not a new signal arriving, it is the same signal being recalculated.

The second half of the sentence is missing entirely. There is no `Alert`, no `SendNotification`, no `PlaySound` anywhere in the file. A reader who bought the panel expecting a once-per-bar alert is waiting for a call the code never makes.

## Porting it, and measuring the gap

I ported the panel to Pine for MarketView Terminal with two readings of the same rows. One reading does what the page says: it takes the last completed higher-timeframe bar. The other does what the code says: it takes the bar in progress. Both build the higher-timeframe series from the chart's own 5-minute bars, one EMA step and one Wilder RSI step per bar, so the only thing that differs between them is which bar the row is looking at.

Pine cannot read MT5 indicator handles, so the port rebuilds the series rather than reading Ivanov's. That is a difference in construction, and it is why the cross-check in this folder compares the Pine output against an independent Python reimplementation of the same two readings — 1, 14 and 1 mismatched row-values out of 126,732, 161,568 and 206,364. It proves the port does what it says. It does not prove the port reproduces the original bar for bar, and nothing here claims that.

The run itself is guarded. Before any measurement, the runner's self-test fires all six of its refusal cases — a mistyped input that silently re-runs the control, a hard-coded value standing in for a buffer read, two variants that turn out identical — and the real run finished with zero guards fired and twenty plots per dataset (`guards/selftest.log`, `record.json`). The numbers below come from that run.

![The port drawing the panel on GC=F 5-minute bars, closed-bar reading](figures/panel-closed.png)

## What the two readings disagree about

Three datasets, 5-minute bars, 60 days: SPY (10,561 bars), GC=F (13,464) and BTC-USD (17,197). The M5 row is identical in both readings by construction, so every count below covers the five higher-timeframe rows, M15 to D1.

| market | bars | overall score differs | any of the 5 HTF rows: score differs | any row verdict differs | overall rating differs |
|---|---|---|---|---|---|
| SPY 5m | 10,561 | 2,057 (19.48%) | 4,375 (41.43%) | 2,093 (19.82%) | 1,044 (9.89%) |
| GC=F 5m | 13,464 | 2,869 (21.31%) | 6,379 (47.38%) | 2,921 (21.69%) | 1,430 (10.62%) |
| BTC-USD 5m | 17,197 | 3,025 (17.59%) | 7,085 (41.20%) | 3,067 (17.83%) | 1,355 (7.88%) |

Read the middle columns as a pair, because they answer different questions. Any row's *score* changes on 41 to 47 per cent of bars — but most of those changes are a single point moving inside a band, and the word the panel prints does not change. Any row's *verdict* — BUY, SELL or FLAT — changes on 18 to 22 per cent of bars. The bottom line, the port's summary of the six rows, changes on 8 to 11 per cent.

So the honest headline is the verdict column, not the score column: **on roughly one bar in five, at least one row of the panel reads differently depending on whether you believe the page or the code.** The summary line differs on about one bar in ten.

Two things about those rates. They are a lower bound, because the original re-draws every two seconds inside the bar and the Pine run evaluates once per bar; intra-bar sampling can only add differences, never remove them. And they are properties of a display, not of a strategy: nothing here is a backtest, no trade rule is being tested, and no cost is modelled.

The disagreement is not concentrated at higher-timeframe boundaries, which is what I expected. It is spread through the bucket, because the live reading is wrong for the whole bucket and not just at its first bar. Per row on SPY: M15 12.4 per cent, M30 16.1, H1 14.8, H4 21.0, D1 18.5. The D1 row on BTC-USD never changes at all in either reading — all three conditions are bearish for the whole window — which is a useful reminder that a row that never moves cannot disagree, and that a 60-day window holds about 60 daily bars, so the D1 row is warm-up limited and its rate should not be read as a daily statistic.

![The same panel in the live-bar reading, at the same instant](figures/panel-live.png)

At the instant above the two readings agree on every row, which is the point of measuring 13,464 bars instead of looking at one screenshot. A strong trend hides the difference; the transitions do not.

## What the books say about it

The NotebookLM notebook behind this series (*Secrets of the Trading Pros*, 131 sources) has a clear line on the forming bar. Chan, in *Quantitative Trading*, uses the case directly at pp.58-59 of chapter 3: a signal computed from the day's low while the day is still open cannot be traded at that low, and a backtest that assumes it can is measuring an entry that never existed. His remedy is lagged data, and in chapter 5 (p.103) he names paper trading as the test that exposes the difference, because paper trading is the first time the signal has to be acted on before the bar closes.

That is exactly the failure mode here, with one twist. The MTF panel does not claim an entry price; it claims a *state*. The twist is that the state is the thing a discretionary trader reads before deciding, so a panel that flips from FLAT to SELL at 10:05 and back at 10:20 is not a small cosmetic issue — it is the difference between taking a trade and not taking it, and it is invisible in any screenshot taken after the fact.

On the multi-timeframe idea itself, Coulling (*A Complete Guide to Volume Price Analysis*, ch.5 and ch.11) is the corpus's reference: the "telescope" of three timeframes, monthly to weekly to daily, each confirming the one below, described as ripples in a pond spreading outward. Six rows is not that. Coulling's telescope has a direction of causality — the higher timeframe sets the context, the lower one times the entry — and a flat row of six equally weighted timeframes has no such structure. The port's summary line treats M15 and D1 as one point each, which is precisely the weighting Coulling argues against.

The evidence question is where the corpus is least generous, and where this study is deliberately modest. López de Prado (*Advances in Financial Machine Learning*, ch.11 p.151) is blunt that a backtest is not an experiment, and in ch.14 (pp.205-206) he sets the bar for taking a result seriously: a probabilistic Sharpe ratio or deflated Sharpe ratio above 0.95, with every trial disclosed. Nothing in this folder comes close to that bar, and it is not trying to. There is no strategy, no returns, no Sharpe ratio. What is measured is a discrepancy between a description and its code, and the size of that discrepancy on real bars.

It is also worth saying what the notebook does not contain: the word "dashboard" appears nowhere in 131 sources, and no source in the corpus tests a six-row MTF panel. The doctrine above is applied by analogy, from the forming-bar rule and the multi-timeframe rule, not quoted from a study of this tool.

## What an audit refused

I ran the port and the write-up past a second model with the source and the record attached, and asked it to list every claim the evidence does not support. Ten were refused, and all ten changed what is in this folder. The ones that matter for a reader:

- The M5 row cannot disagree, so it is out of every denominator.
- "Rows differ" was a score-level count, not a verdict-level one; both are now reported.
- The Python cross-check validates the port's construction, not its fidelity to MQL5.
- The rates are a lower bound because intra-bar sampling is unmeasured.
- The warm-up is the engine's, not MT5's depth check; the D1 row is mostly empty on 60 days of 5-minute bars.
- The port is only valid on charts at or below M5, and the table prints the chart's timeframe so that is visible.
- The alert sentence is quoted as the page's claim and marked absent from the code. It is never repeated as fact.

The full list, with the reason each claim failed and the change made in response, is in `audits/audit1.md`.

## What this means if you use the panel

Three practical conclusions, in order of how much they cost to ignore.

The last row of the panel is provisional, and so is the summary line. If you are reading the panel to decide whether to take a trade, the only reading that is stable is the one the page promised and the code did not implement: the last completed higher-timeframe bar. The port's `Closed bar` mode is that reading, and it is the one to use.

The difference is not rare. One bar in five carries at least one row whose word changes, and one bar in ten carries a different bottom line. That is often enough to matter and rare enough to be missed in a screenshot.

And the alert does not exist. If the once-per-bar alert was part of why you wanted the panel, it is not in the file.

The port, the runner, the self-test log, the cross-check and the numbers are in this folder. The engine facts behind the port — what `request.security` returns on a higher timeframe, and on the chart's own — are in `probe/`, so the one assumption the whole comparison rests on can be re-run rather than believed.
