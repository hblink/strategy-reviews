# Trend plus QLD mean reversion — a validity review, not a backtest

**Source status: one post, one image, no code.** @QuantifiedStrat published a claim and a chart on
28 December 2026 and promised a "Full backtest:" that is not linked anywhere in the post. There is no
repository, no methodology note, no ticker list, no allocation sweep and no trade log. So this folder
does not re-run the strategy, which is impossible from what was published. It does the two things
that are possible: it reconstructs the strategy's *risk profile* from the author's own printed
numbers, and it measures that profile against what a reader could have bought instead.

**Verdict in three sentences.** The Sharpe of 0.98 is probably a real measurement — it is four
standard errors from zero, and reaching it by chance would take roughly ten thousand independent
trials on the same data — but it is not an edge: at the 9.0% volatility the author's own CAGR and
Sharpe imply, QQQ held at 43% of capital delivered 8.05% a year, Sharpe 0.90 and a −16.2% drawdown
over the same seventeen years, against the published 8.84%, 0.98 and −15.0%, so eleven ETFs, 216
signals, a dynamic allocation layer and $40,549 of costs bought 0.79 percentage points of CAGR and
0.08 of Sharpe, which is a third of one standard error. The eleven-ETF trend sleeve alone, net of its
own costs, came in below a 36% QQQ position on CAGR, Sharpe and drawdown at once. And two of the
post's own headline numbers do not describe the same backtest: the printed CAGRs and the printed
terminal equities reconcile only over 19.5 years, not the 17-year axis drawn on the chart.

![Where the published strategy sits, and how much of the Sharpe difference survives its own sampling error](comparison.png)

## The verdict, with its confidence

A Sharpe of 0.98 over seventeen years is not noise: it sits about 4 standard errors from zero, and
it would take roughly ten thousand independent trials on the same data to produce a Sharpe that
high by chance alone. So the author has not simply made the figure up, and he has not merely
data-mined his way to it.

What he has not done is show that it beats anything a reader could buy. Measured against the
simplest possible alternative — QQQ held at 43% of capital, the rest in cash, rebalanced — the
entire construction of eleven ETFs, 216 mean-reversion signals, a dynamic allocation layer and
$40,549 of trading and transfer costs delivers **0.79 percentage points of extra CAGR and 0.08 of
extra Sharpe at identical volatility**. That is a third of one standard error. The eleven-ETF trend
sleeve on its own, net of its own costs, comes in slightly *below* a 36% QQQ position on CAGR,
Sharpe and drawdown simultaneously.

So the honest reading is: **a well-built, honestly-costed backtest of a low-volatility equity
strategy, presented as a discovery, whose only real achievement over passive exposure is invisible
at this sample size.** "Sharpe of 1" is a description, not a result. Nothing here is validated, and
nothing here is fraudulent either — it is unverifiable in the specific sense that the post supplies
no code, no link, no methodology, and no benchmark, while asserting the two things that would
require them ("without optimization", and that strategy diversification beats asset diversification).

Confidence: high on the benchmark comparison (it is arithmetic on the author's own published
figures plus public prices); medium on the internal-consistency findings, which depend on reading
numbers off a chart image rather than a ledger.

---

## 1. What was pulled, and from where

The tweet was retrieved with GetXAPI (one call, $0.001). It is from @QuantifiedStrat — 23,380
followers, blue-verified — posted 28 Dec 2026 at 10:37 UTC, 1,542 views, 14 likes, 7 replies, 0
reposts. The text, verbatim:

> Trend following and mean reversion are almost polar opposites. That's why they normally work well
> together. We combined two trading strategies: - Trend following across 11 ETFs. - Short-term mean
> reversion using QLD. - Dynamic allocation of capital between the strategies. The result? A Sharpe
> ratio of 1 without optimization. Diversification across trading strategies matters (normally) more
> than diversification across assets. Full backtest:

The post says "Full backtest:" and then stops. **There is no URL in the tweet's entities.** The only
attachment is one chart image (848×403). A replies pull at the time of reading returned nothing, so
there is no thread in which the link appears. Every number below therefore comes from either that
image or from prices I measured myself; the code, the trade log and the allocation sweep do not
exist in public.

---

## 2. What the chart says

| | Trend only | Trend + 25% QLD mean reversion |
|---|---|---|
| CAGR | 6.43% | 8.84% |
| Max drawdown | −13.71% | −15.00% |
| Sharpe | 0.85 | 0.98 |
| CAR/DD | 0.47 | 0.59 |
| Transaction costs | $5,829 | $24,091 |
| Final equity on $100,000 | $336,689 | $521,124 |

Footnotes: 216 mean-reversion entry signals; 7.94% of time invested in the sleeve; average capital
allocated to QLD 1.66%; **average total capital invested 100.00%**; capital transfer costs $16,458.

Two things follow immediately from those footnotes. First, if 100% of capital is invested on
average, the trend sleeve is *always* in the market — this is a fully-invested rotation among eleven
ETFs, not classic trend following, which holds cash when nothing is trending. Second, the sleeve is
on 7.94% of the time and averages 1.66% of capital, so while it is on it holds about 21% of the
book. Both facts matter below.

---

## 3. The benchmarks I measured

Daily adjusted closes, 2010-01-04 to 2026-12-23 (n = 4,266), risk-free rate set to zero so the
Sharpe figures are comparable to the post's:

| | CAGR | Volatility | Sharpe | Max DD |
|---|---|---|---|---|
| QQQ buy and hold | 18.16% | 20.90% | 0.90 | −35.12% |
| SPY buy and hold | 13.50% | 17.14% | 0.82 | −33.72% |
| QLD buy and hold | 29.85% | 41.64% | 0.84 | −63.68% |
| **QQQ at 43.2% of capital** (vol-matched to the combined line) | **8.05%** | **9.02%** | **0.90** | **−16.15%** |
| **QQQ at 36.2% of capital** (vol-matched to the trend-only line) | **6.76%** | **7.56%** | **0.90** | **−13.63%** |

The two bold rows are the comparison the post never makes. Matching volatility, not drawdown, is the
test the literature asks for: Moskowitz, Ooi and Pedersen (*Time Series Momentum*, §4.1 and §4.3)
compare an active strategy against a passive long scaled to the same ex ante volatility, and Vince
(*The Mathematics of Money Management*, ch. 1) makes the same move by scaling the fixed fraction
down until drawdowns match. Chan (*Quantitative Trading*, 2nd ed., ch. 3, examples 3.4–3.5) is
explicit that a passive buy-and-hold Sharpe and drawdown must be established before any active
modification is evaluated. Doing that here takes one line of arithmetic and it changes the story
completely.

![The published strategy sits on the QQQ line, not above it](comparison.png)

Left panel: both published points lie on or beside the line traced by simply holding QQQ at between
0% and 100% of capital. Right panel: every Sharpe in this comparison, including the post's, carries a
standard error of about 0.28–0.30 over seventeen years, and the error bars all overlap.

---

## 4. Test one: the Sharpe difference is real but undecidable

- Sharpe 0.98 over 17 years has a standard error of **0.30**; its t-statistic against zero is **4.04**. The figure is not an artefact of noise.
- A DSR-style check (Bailey and López de Prado, *The Deflated Sharpe Ratio*; *Advances in Financial Machine Learning*, ch. 14 §14.7.2–14.7.4) asks how high a Sharpe a search would be expected to reach by luck. Over 17 years, the expected maximum is about 0.38 from 10 trials, 0.61 from 100, 0.79 from 1,000 and 0.94 from 10,000. Reaching 0.98 by chance would need on the order of ten thousand independent attempts. That is implausible for a single author, so **the number survives the data-mining objection in absolute terms** — which is worth saying plainly, because it is the objection most people reach for first and it does not land here.
- Where it fails is in comparison. 0.98 versus 0.85 (trend only) is a gap of 0.13 against a standard error of the difference of 0.41 — **0.32 standard errors**. 0.98 versus QQQ's 0.90 is a gap of 0.08 against roughly 0.42 — **0.19 standard errors**. Neither difference is estimable from this sample. The post's entire rhetorical payload, "the result?", rests on a difference that the sample cannot resolve.

---

## 5. Test two: the strategy is a low-volatility equity product wearing a costume

The combined line's implied volatility is 8.84/0.98 = **9.0%**. QQQ's is 20.9%. So the strategy is,
in risk terms, roughly a 43% QQQ position — and that is precisely what a 43% QQQ position delivered
over the same window: 8.05% CAGR, 9.02% volatility, Sharpe 0.90, max drawdown −16.15%.

The published strategy beat it by 0.79pp of CAGR, 0.08 of Sharpe, and 1.15pp of drawdown. For that
it paid $24,091 of transaction costs and $16,458 of capital-transfer costs — **$40,549 in total, of
which $18,262 is incremental to the trend-only line, or 18.3% of starting capital** — and took 216
decisions that are not disclosed.

The trend-only line is worse for the post's argument. At 7.56% volatility, the comparable passive
position is 36.2% QQQ, which delivered 6.76% CAGR, Sharpe 0.90 and −13.63% drawdown. The published
trend-only line delivered 6.43%, 0.85 and −13.71%. **The eleven-ETF trend book lost to a 36% QQQ
allocation on all three measures.** Whatever the trend sleeve is adding, it is not visible against
cash-plus-QQQ.

That is the finding that matters, and it does not depend on any model, any doctrine, or any reading
of the author's intent. It is arithmetic on his own headline numbers against public prices.

---

## 6. Test three: the sleeve return the numbers imply is implausible

The mean-reversion sleeve adds 8.84 − 6.43 = **2.41 percentage points** of CAGR. It is on 7.94% of
the time, holding 25% of capital at a time (1.66% average unconditional). So the return it must have
earned per unit of deployed capital is

> 2.41% / (25% × 7.94%) = **121% per year**

on deployed capital. QLD is a 2× Nasdaq-100 fund; unlevered, that implies roughly 60% per year on
the underlying timing decisions across 216 signals. Using the equity-implied increment instead of
the printed CAGR gap (see §7) raises this to 141%, or about 70% unlevered.

That is not a rounding problem, it is a plausibility problem. It requires either an extraordinarily
strong short-horizon reversal edge, or an accounting path by which the sleeve's gains are levered
more than the label suggests, or an attribution error. Chan's warning in *Quantitative Trading*,
ch. 7 is the relevant one: mean reversion and momentum need *different* exit rules, because "stop
loss can be suitable for momentum strategies but not reversal strategies", and a mean-reversion
holding period should come from an Ornstein–Uhlenbeck half-life rather than being asserted as
"short-term". With the exit rule undisclosed, the 121% cannot be checked, only noted.

---

## 7. Test four: the chart does not reconcile with itself

Take the printed terminal equities and the printed CAGRs. On $100,000:

- 6.43% over 17 years gives **$288,462**, not $336,689.
- 8.84% over 17 years gives **$422,090**, not $521,124.

Solving for the horizon that makes each pair consistent gives **19.48 years** and **19.49 years**
respectively — the two lines agree with each other to two decimal places, and both disagree with the
17-year axis printed on the chart. In other words the CAGR figures were computed over roughly 19.5
years of data while the equity curve is drawn over 17. Either the compounding denominator counts a
longer price history than the equity curve (a common and harmless-looking coding slip, which would
mean the published CAGRs *understate* the 17-year returns: 7.40% and 10.20%), or the two panels were
produced by different runs. Either way, **the post's own two headline metrics do not describe the
same backtest**, and a reader cannot tell which to believe. This is exactly the class of defect that
a published ledger removes in one glance.

---

## 8. Test five: "without optimization"

For the phrase to be literally true, every free choice in the construction must have been fixed
before the results were seen. The post displays exactly one non-zero allocation — 25% — and one
zero. There is no sweep, no sensitivity table, no pre-registration, no walk-forward.

Chan (*Quantitative Trading*, 2nd ed., ch. 3, "Data-Snooping Bias") is directly on point:

> "Not all data-snooping bias is due to the optimization of parameters. […] Numerous choices one
> makes in creating a trading model can be affected by repeated backtesting on the same data set —
> decisions such as whether to enter at the open or close, whether to hold the positions overnight,
> whether to trade large-cap or mid-cap stocks. Often, these qualitative decisions are made to
> optimize the backtest performance, but they may not be optimal going forward."

López de Prado (*Advances in Financial Machine Learning*, ch. 11 §11.5) defines backtest overfitting
as "selection bias on multiple backtests" and notes that "the only backtests that most people share
are those that portray supposedly winning investment strategies". Bailey and López de Prado add, in
*The Deflated Sharpe Ratio*, that "ignoring the full extent of trials makes the improbable more
probable". And Chan, ch. 6, gives the allocation its own theory: for independent sleeves the
Kelly-consistent weight is f = m/s², so a round 25% is an estimate of two unknown means and
variances, not a neutral default.

The disclosure problem is worse than the phrase. Because no code is published, the reader cannot
distinguish "I did not optimize" from "I optimized and did not mention it". The claim is not
falsifiable as written, which is why it cannot be marked supported.

---

## 9. Test six: 216 signals is not a sample, it is a story

216 entries over 17 years, with 7.94% time invested, is about 340 active days — 1.35 years of
exposure. Those entries cluster (mean-reversion signals arrive in stressed markets), so the
effective number of independent bets is well below 216. Chan (ch. 3, "Sample Size", citing Bailey
et al.) gives the yardstick: to be 95% confident a strategy's true Sharpe is at least 1.0 requires a
backtest Sharpe of at least 1.5 over 2,739 days, and a backtest Sharpe of 1.0 needs 681 days just to
be confident the true Sharpe is above zero. At 0.98 over 4,266 days the post clears the second bar
comfortably and fails the first by a wide margin — consistent with §4: real, but not distinguishable
from a leveraged-index benchmark.

There is also a structural point that the footnotes give away. "Average total capital invested
100.00%" means the book never sat in cash, so the trend sleeve is a rotation, and the mean-reversion
sleeve is funded by trimming it. That makes the two sleeves negatively *timed* against each other
rather than independently allocated, which is exactly the configuration in which transfer costs
compound: the post reports $16,458 of transfer costs to move capital in and out of a sleeve that was
on 8% of the time. Chan's ch. 3 cost examples show how fast this bites — a 5-minute Bollinger
mean-reversion strategy on ES futures goes from a Sharpe of about 3 to about −3 once 1 basis point
per transaction is deducted, and Khandani and Lo's daily reversal strategy goes from 4.47 to −3.19
at 5 basis points one-way. Here the costs are at least counted, which is more than most posts do, and the
sleeve still consumes $18,262 — 18.3% of starting capital — to buy 0.13 of Sharpe.

---

## 10. What the library says about the causal story

The claim's logic is "trend and mean reversion are polar opposites, therefore they combine well".
The library does not support the premise as stated, and supports the conclusion only conditionally.

- Chan, *Quantitative Trading* 2nd ed., ch. 7 ("Mean-Reverting versus Momentum Strategies"): whether
  a series trends or reverts depends on the **horizon**, not on the asset; mean-reverting regimes are
  the more prevalent; and "different regimes require different strategies, or at least different
  parameters of the same strategy". Opposition is a property of timescale, not of nature, so the
  "polar opposites" framing is a simplification that happens to be convenient for the post.
- Grimes, *The Art and Science of Technical Analysis*, ch. 5 and ch. 9, calls mean reversion and
  range expansion the "two competing forces at work in the market" and recommends combining
  with-trend and fade trades — the discretionary version of the same idea, and the closest thing in
  the library to corroboration. Ch. 9 also flags the cost asymmetry the chart shows: fade trades
  harvest a statistical tendency at much higher transaction intensity.
- On the second sentence — that strategy diversification beats asset diversification — the library
  is more sceptical than the post. Grimes, ch. 8–9: "Correlations between diverse and seemingly
  unrelated markets all tend to move toward 1.0 in times of financial stress or crisis… the supposed
  benefits of diversification are not there when they are most needed." Vince (*The Mathematics of
  Money Management*, ch. 1, 6–7) makes the strongest case *for* diversifying across market systems
  rather than assets, but warns that it "does not necessarily reduce worst-case drawdowns". And the
  post's own chart is not a test of the proposition: it never shows an assets-only diversified
  benchmark — the same eleven ETFs held passively — against which the claim could be measured.
  Aronson (*Evidence-Based Technical Analysis*, ch. 1) is blunt about why that omission matters: a
  rule must be measured against a detrended, zero-expectation benchmark, or the market's own drift
  gets counted as skill.

None of this says the idea is wrong. It says the idea is old, plausible, conditional on horizon and
exit design, and — in this post — untested against the one comparison that would show whether it
paid.

---

## 11. What the two models added

The task specified two model passes on the Surplus gateway, and both are reproduced in full alongside
this memo.

**DeepSeek (deepseek-v4.1-flash-1214), decoding.** Its job was to turn the post into a testable
specification and list what is missing. It produced the sharpest single finding of the exercise: the
mismatch between terminal equity and printed CAGR, which I then verified independently (§7) and
which neither I nor GLM had spotted. It also derived the "active-day" version of the sleeve return
(about 0.58% per active day net, roughly 0.22 daily standard deviations of QLD, every active day) and
correctly flagged that 1.66% must be read as an unconditional average for the arithmetic to be
coherent at all. Where I differ: it treated the 121–210% sleeve return as requiring "an unusually
strong short-horizon reversal edge", and stopped short of the simpler explanation, which is that the
attribution between sleeves is probably not what the labels say.

**GLM (glm-5.4), validity.** Its claim-by-claim table lands where mine does: "Sharpe of 1"
unverifiable, "without optimization" unverifiable, the polar-opposites mechanism unsupported by
Chan, the strategy-beats-assets claim untested by the post's own material, and the implicit
"worth running" claim unsupported. It contributed the drawdown-matched framing that I then made
exact (§5). Where I differ: it called the headline "internally consistent with its own chart", which
§7 shows is not quite true, and its confidence label ("medium") is more cautious than the evidence
warrants for the benchmark comparison, which is arithmetic rather than inference.

Neither model was asked to, and neither did, produce a number that is not in this memo's tables.

---

## 12. What would change the verdict

In order of what would resolve the most:

1. **The backtest itself** — the link the post promises and does not give. Code, data source, and
   the eleven tickers. Resolves everything below.
2. **A daily position and trade ledger** for both lines: entry, exit, price, weight, cash, which ETF
   funded each transfer, and the equity series. Resolves the CAGR-versus-equity mismatch and the
   121% sleeve attribution.
3. **An allocation sweep** at 0/5/10/15/20/25/30% and a sensitivity run on the trend and
   mean-reversion parameters, in-sample and walk-forward. Resolves "without optimization".
4. **A benchmark panel**: the same eleven ETFs held passively, plus QQQ and SPY at matched
   volatility, net and gross. Resolves whether there is any edge at all, and would let the second
   sentence of the post be tested rather than asserted.
5. **A paired test** of the 0.98 against 0.85 with block-bootstrap standard errors. Resolves whether
   the headline difference exists.

Until at least (2) and (4) exist, the correct label is *unverified*, not *false* and not *validated*.

---

## 13. What a reader should take

Take the craft seriously: the post counts its costs, shows the trend-only comparator, publishes the
signal count and the time invested, and does not claim a fantasy CAGR. That is better practice than
most of what circulates.

Do not take the conclusion. A Sharpe of 0.98 at 9% volatility, with a −15% drawdown and 8.84% CAGR,
is what a 43% QQQ position delivered for free over the same seventeen years, and the difference —
0.79pp of CAGR and 0.08 of Sharpe — is a third of a standard error. The claim that strategy
diversification matters more than asset diversification may well be true; this post does not test
it, because it never holds the assets passively to find out.

And the phrase "without optimization" should be read as "I have not told you what I optimized".

---

## Method and spend

- Tweet, author metadata and reply check: GetXAPI, 2 calls, **$0.002**.
- Benchmarks: QQQ, SPY and QLD daily adjusted closes, 4,266 observations each, 2010-01-04 to
  2026-12-23, pulled through the MarketView terminal bar route. EODHD's free tier returned one year
  only and the London Strategic Edge free tier refused pre-2016 history, so the terminal route was
  the only source covering the full window.
- Doctrine: NotebookLM, notebook "Secrets of the Trading Pros" (a37e3fda), two questions, 50 and 58
  references respectively.
- Models: Surplus `deepseek-v4.1-flash-1214` for decoding and reasoning (22,669 completion tokens,
  $0.0018) and Surplus `glm-5.4` for the validity judgement (1,473 completion tokens, $0.00025),
  plus $0.0018 of aborted DeepSeek attempts that exhausted their reasoning budget before emitting
  text.
- Total model and data spend for this review: **about $0.006**.

Every artefact behind these numbers is in this folder and listed under "Reproducing this folder"
below: `benchmarks.json`, `compare.py`, `figure.py`, the two model transcripts, the two notebook
answers, and the post's own chart image.

---

## Reproducing this folder

| File | What it is |
| --- | --- |
| `post-chart.png` | the image attached to the post, unaltered — every published figure in this folder is read off it |
| `benchmarks.json` | every computed statistic: QQQ, SPY, QLD, the two volatility-matched QQQ constructions, and the sampling error of each Sharpe |
| `compare.py` | builds `benchmarks.json` from the three daily bar files; run `python3 compare.py` |
| `figure.py` | builds `comparison.png` from `benchmarks.json` |
| `reply-chart.png` | the single panel posted in reply to the author: both published points against the line traced by holding QQQ at 0-100% of capital |
| `model-decode-deepseek.md` | Surplus `deepseek-v4.1-flash-1214`, asked to decode the post into a testable specification; it found the CAGR-versus-equity mismatch |
| `model-validity-glm.md` | Surplus `glm-5.4`, asked for a claim-by-claim verdict |
| `doctrine.md`, `doctrine-falsifier.md` | the two NotebookLM answers from the "Secrets of the Trading Pros" library, with chapter references |

The bar files themselves are not committed; `compare.py` reads `bar_QQQ.json`, `bar_SPY.json` and
`bar_QLD.json` (4,275 daily bars each, 2009-12-28 to 2026-12-24) from the same directory. They were
pulled through the MarketView terminal route because EODHD's free tier returns one year and the
London Strategic Edge free tier refuses history before 2016-12-28.

No study record, no workflow run and no harness registration accompanies this folder: there is no
strategy to run, only a claim to check.
