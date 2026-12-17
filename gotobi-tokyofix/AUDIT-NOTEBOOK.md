# Audit against the NotebookLM library

The review in this folder was written while the reference library was unreachable. On
17 December 2026 that library was re-authenticated — notebook `a37e3fda-4f93-41f3-a357-b8c2fb794299`,
*Secrets of the Trading Pros*, 20 sources, account `hblink1954@gmail.com`, `auth check --test`
returning `token_fetch: true`. This note records what the library says about the review, and
what it cannot say.

The short version: it has nothing on the Tokyo fix, so the doctrine in `README.md` still stands
on the primary papers. But it has a great deal on how a backtest should be judged, and by that
standard the headline is weaker than the review claims. One claim status changes, and one
paragraph of the verdict needs qualifying.

## What the library contains

| Category | Sources |
| --- | --- |
| Quantitative method | *Advances in Financial Machine Learning* (López de Prado); Bailey & López de Prado, *The Deflated Sharpe Ratio* (2014); Bailey, Borwein, López de Prado & Zhu, *The Probability of Backtest Overfitting* (2015); Chan, *Quantitative Trading* |
| Market structure | Harris, *Trading and Exchanges* (**a Bookey summary, not the book**); Hull, *Options, Futures and Other Derivatives* |
| Equity swing doctrine | Minervini, *Trade Like a Stock Market Wizard* and `MINERVINI-RULESET.md`; Weinstein; Manning, *Proven Chart Patterns*; King, *How to Read Price Action*; Coulling, *Volume Price Analysis* |
| Factor literature | Jegadeesh & Titman (1993); George & Hwang (2004); Moskowitz, Ooi & Pedersen (2012) |
| Options | Hull; *Option Volatility & Pricing* |
| Other | a hidden-Markov-models paper, and two saved AI chat transcripts of our own |

Two of the twenty are not literature at all: `Pine Script Data Mining Failed` is a two-line
Gemini refusal from an earlier request, and `[CHATGPT] Write Asset Growth Backtest` is a
generated document. Neither carries doctrine, and the first says nothing about anything.

## 1. Does it contain the Tokyo fix?

No. Asked directly, the notebook answers that its sources "do not mention the Tokyo fix or
Gotobi at all", with zero citations. The closest material is Harris's description of *order
anticipators* — speculators who "predict the future trades of others and enter the market
before them" — which is the right general idea and no help at all on fixings, because the
notebook's Harris is a summary that never reaches the benchmark-window material.

Consequence: the doctrine section of `README.md` was right to cite Ito & Yamada and the FSB
directly. Only its premise was wrong — the library is not unavailable, it is silent. That is a
different and more interesting fact, and it is now stated that way.

## 2. The deflated Sharpe ratio: the headline does not survive

Bailey and López de Prado's test asks a narrower question than a t-statistic does: not "is this
mean positive" but "is this the best of *N* tries". It compares the observed Sharpe against the
maximum a search of *N* trials would be expected to produce under a null of zero skill.

Inputs, all from `record.json` and the enhancement grid:

| Input | Value |
| --- | --- |
| Trades, T | 558 |
| Mean, gross | +1.6434 pips |
| Standard deviation | 12.677 pips |
| Sharpe per trade, SR | 0.1296 |
| Trials, N | 19 (the sixteen combinations, the two-hour and three-hour variants, the long control) |
| Dispersion of trial Sharpes | 0.0607 |
| Expected maximum under the null, SR₀ | 0.1141 |

| Statistic | Value |
| --- | --- |
| Deflated Sharpe, normal returns | **0.643** |
| Deflated Sharpe, mild fat tails (skew −0.5, kurtosis 4) | 0.639 |
| Deflated Sharpe, fat tails (skew −1, kurtosis 6) | 0.634 |
| Minimum track record length to reject at 95% | **11,236 trades** (12,820 under fat tails) |
| Trades available | 558 |

The observed per-trade Sharpe of 0.1296 sits barely above the 0.1141 that nineteen null trials
would be expected to produce. The probability that this result reflects skill rather than
selection is about 0.64 — nowhere near the 0.95 the library treats as a threshold. To clear
that bar at this Sharpe, the rule would need twenty times the sample.

Two caveats, pointing opposite ways. The trial dispersion is estimated from nineteen variants
that are strongly correlated with each other, which understates the true dispersion and
therefore *flatters* the deflated Sharpe; the true number of configurations tried in the source
thread is larger than nineteen, which would push the statistic lower still. There is no
reasonable choice of inputs under which this headline clears 0.95.

`audit/dsr.py` reproduces every number in this section from the grid in `record.json`.

## 3. The holdout is a sanity check, not validation

The review splits 2017–2023 from 2024–2026 and reports that no variant is positive in both
halves. The library is blunt about what that proves. *The Probability of Backtest Overfitting*
notes that a holdout evaluates a model "as if only a single trial occurred", that repeating a
holdout at 95% confidence makes false positives expected, and that a researcher already knows
how markets behaved in the out-of-sample window. Chan, more gently, calls out-of-sample testing
a way to "expose gross data-snooping bias" — a screen, not a proof.

So claim 8 in `claims.md` was over-credited: the holdout was run, and it is insufficient as
validation. It has been re-marked.

One criticism that does *not* apply: purging and embargo, the usual remedy in *Advances in
Financial Machine Learning*, exist because labels overlap in time and leak across a split. This
rule takes one one-hour trade per trading day, so the labels do not overlap and the leakage
argument does not bite. The weakness here is the number of trials, not the split.

## 4. Costs: confirmed, and can be put more strongly

The library agrees with the review's cost finding and gives it a sharper form. Chan measures
one-way cost as half the average spread plus commission, and counts a round trip as two
transactions. López de Prado's *return on execution costs* — net performance divided by
execution cost — "should be a large multiple, to ensure that the strategy will survive
worse-than-expected execution".

Measured that way, this strategy is not marginal, it is inverted. Gross performance of 1.6434
pips against 2.0 pips of execution cost gives a ratio of **0.82**; at one pip it is 1.64. There
is no multiple. The review's 1.55-pip breakeven and the library's ratio are the same finding
stated two ways, and the library's version is the more damning of the two.

## 5. Fill assumptions: one engine defect needs restating

No source in the library compares evaluating a stop on the bar close against the intrabar
extreme, so the audit cannot lean on it. Two adjacent findings do bear on the question:

- Chan warns that high and low prices are much noisier than opens and closes, and that a
  backtest relying on them "almost always inflates backtest returns". This is a warning about
  *generating signals* from extremes, not about honouring stops at them.
- López de Prado's triple-barrier method evaluates profit and stop barriers along the close
  series, then fills at the barrier. That is exactly the distinction the review blurred.

So defect D2 in `ACCURACY-REPORT.md` should be read in two parts: evaluating a stop on the
close is a defensible labelling convention, and filling at the close when the barrier was
crossed intrabar is the bias. The review's reference implementation fills at the intrabar
extreme, which for a short is the conservative choice, so the direction of the correction
stands — but the defect is the fill, not the evaluation.

## 6. Volume: the library's framework does not reach this rule

Coulling's volume price analysis treats volume as "the ONLY leading indicator", and sorts every
bar into validation or anomaly on the effort-versus-result principle. Judged by that framework
the review's four filters — weekend shift, New Year skip, trend, ATR — are price-only and
therefore unvalidated.

That is not a defect in the review. Spot FX has no consolidated volume; the tick count in a
retail feed is a proxy for quote updates, not for traded size, so VPA cannot be applied to this
instrument at all. It is a scope limit worth one line, and it is the reason the review reached
for order-flow literature instead of chart doctrine.

## 7. What changed in the published review

| File | Change |
| --- | --- |
| `README.md` | the doctrine section now says the library was consulted and is silent on fixings, rather than absent |
| `claims.md` | claim 8 re-marked from **done** to **done, insufficient as validation**, with the deflated Sharpe figure |
| `provenance.json` | a `notebooklm` block recording the notebook, its source count, the authentication and the finding |
| `AUDIT-NOTEBOOK.md` | this note |
| `audit/dsr.py` | the deflated Sharpe computation, reading the grid from `record.json` |

What did not change: every measured number in `record.json`, the cost conclusion, the engine
parity counts, and the other nine claim statuses. The audit did not find an arithmetic error.
It found that the review's confidence in its own headline was set by a t-statistic when the
library's standard is a deflated one, and that standard is not met.

## Verdict

| Review statement | Notebook check | Result |
| --- | --- | --- |
| "The edge survives the arithmetic" | DSR 0.64 against a 0.95 threshold, N = 19 | **over-claimed**: survives the cost test, not the selection test |
| "t = 3.06, PF 1.42, a genuine if thin edge" | minimum track record 11,236 trades | **over-claimed**: the sample cannot separate this from noise at this trial count |
| "Breakeven is 1.55 pips" | Chan's cost model, López de Prado's cost ratio | **confirmed**, and understated — the ratio is 0.82 |
| "No variant is positive in both halves" | PBO on holdout method | **confirmed as a screen**, insufficient as validation |
| "The Tokyo fix creates predictable flow" | no fixing content in twenty sources | **unchanged**: cited to Ito & Yamada and the FSB, as it should be |
| "Intrabar stops are the honest fill" | Chan on high/low noise; AFML on barrier fills | **direction confirmed, wording refined**: the fill is the defect, not the close-based evaluation |
