# Claims

Each claim this review touches, with the status the evidence supports. "Verified" means
reproduced from primary material or from the record in this folder; "not supported" means the
measurement contradicts it; "unmeasurable" means the sample cannot decide.

## About the indicator

| # | Claim | Status |
| --- | --- | --- |
| 1 | "StochRSI = (RSI − lowest RSI) / (highest RSI − lowest RSI), smoothed to %K and %D" | **verified** against Chande & Kroll, *The New Technical Trader* (1994). The Pine and the Python implement the same formula; `parity.json` shows the two %K series agreeing to 1e-5 at the 99th percentile |
| 2 | "It was built because RSI saturates between 20 and 80 and stops discriminating" | **verified as the stated motive, and measured**: on USDJPY hourly, RSI is at or beyond 20/80 on 1.6% of bars, while %K is at or beyond 20/80 on 50.7% (EURUSD 1.2% and 50.8%). %K is pinned at 0 or 100 on 7.2% of bars, and 36 of 20,000 bars show it jumping more than five points when the 14-bar RSI range collapses |
| 3 | StockCharts: "an indicator of an indicator", a second derivative of price | **verified by construction** — the definition differentiates RSI, which already differentiates price |
| 4 | StockCharts: it produces "more good signals and more bad signals" than RSI, and needs trend confirmation | **verified in count, not in quality**: 7,463 ungated crosses in ten years of hourly USDJPY, roughly one every eight bars. The recommended confirmation does not make it profitable, and the crude proxy for it makes the result worse (claim 8) |

## About the trading use

| # | Claim | Status |
| --- | --- | --- |
| 5 | "In a range, buy as %K crosses up through %D while oversold, sell as it crosses down while overbought" | **not supported**. Gated: −0.42 pips a signal on USDJPY (n = 1,232, t = −1.02, CI −1.14 … +0.28) and −0.11 on EURUSD (n = 1,180, t = −0.26, CI −0.99 … +0.81). No positive expectancy on either pair |
| 6 | "Restricting the indicator to a range improves it" | **verified in direction, not in outcome**: the gate halves the USDJPY loss (−0.85 → −0.42) and is the only component that does measurable work, but a smaller loss is not an edge. The signals still return 2.3 pips less than a passive long over the same twelve hours in the same regime |
| 7 | "Oversold and overbought readings mark turning points" | **not supported**: hit rate 48.5% against a 50% coin flip, and the 15-pip bracket resolves 569 stops to 537 targets. The distribution is symmetric around a small negative mean, which is what an entry with no information looks like |
| 8 | "Confirm the oversold cross with an uptrend" (StockCharts' own usage: 10-day mean above 60-day mean) | **partly supported and still not profitable**. With ChartSchool's actual condition the rule stops losing inside trends — −0.10 pips a signal on USDJPY (n = 1,699, t = −0.27) and +0.30 on EURUSD (n = 1,840, t = 0.88), indistinguishable from zero — but it loses 1.15 pips a signal in the ranging bars on USDJPY (t = −1.93) and −0.63 pooled (n = 3,572, t = −2.56). A crude proxy (price above its 200-bar mean) is worse still: −0.97 (n = 3,699, t = −4.04). Confirmation removes a class of losses; it does not create a return, and the crossing remains uninformative either way |
| 9 | "Fade the edge of the range when the oscillator turns there" (the band variant) | **unmeasurable**: 31 USDJPY signals and 12 EURUSD signals in ten years. The EURUSD cell reads +5.0 pips, which is eight targets and four stops out of twelve; it is not a finding |
| 10 | "The worst place for a StochRSI signal is a market that is neither ranging nor trending" | **verified**: −1.25 pips a signal (t = −4.41) on the 2,689 USDJPY signals that pass neither regime test, worse than either regime. The losing trades are ranges that end, which is the range-continuation problem the indicator cannot see |

## About the doctrine corpus

| # | Claim | Status |
| --- | --- | --- |
| 11 | "The reference library covers StochRSI's construction and parameters" | **false**: NotebookLM `a37e3fda-4f93-41f3-a357-b8c2fb794299` (*Secrets of the Trading Pros*, twenty sources) returns no citation on StochRSI at all. The definition is cited from Chande & Kroll instead, and this is stated in the README rather than papered over |
| 12 | Minervini: oscillators look accurate only in hindsight, extremes persist, buying oversold against a trend is "risky business" | **verified as doctrine and consistent with the measurement** (claims 5, 7, 8), though it is a qualitative claim about equities that this study does not test directly |
| 13 | Manning, *Proven Chart Patterns*: the "Bottom (Stochastics)" panes are reproduced blank | **verified as an absence**: the panes carry no annotation, which is weak evidence that the pattern literature treats the oscillator as decoration |

## About the implementation

| # | Claim | Status |
| --- | --- | --- |
| 14 | "The Pine indicator reproduces the Python reference" | **verified**: 177 of 177 Python longs and 226 of 226 shorts appear in Pine. Pine adds three of each inside the first 2,094 bars, where its integer `ta.percentrank` produces a value and pandas' rolling rank does not |
| 15 | "The regime flags agree" | **verified to 47 bars in 20,000**: 39 in the warm-up (same cause) and 8 where the width sits one rank above the ceiling, where pandas reads 0.4005 and Pine reads 40 |
| 16 | "Costs do not change the conclusion" | **verified in direction**: at a 1.6-pip round trip every cell gets 1.6 pips worse, so the best gated cell moves from −0.42 to about −2.0. Costs cannot rescue a negative mean, and the rule is not close enough for execution quality to matter |

## What this review adds

Nothing in the doctrine corpus measures this indicator on bars, and the trading literature that
does describe it (ChartSchool) recommends the opposite usage to the one range traders apply. The
contribution here is the measurement: the range gate is worth keeping, the signal is not, and
the transition-zone result names the reason — a StochRSI extreme is a statement about where price
sits in its own recent range, not about where it goes next.
