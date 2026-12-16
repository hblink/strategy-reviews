# Arnaud Legoux Moving Average — an implementation checked against its reference output

**Verdict: the formula reproduces TA-Lib's published ALMA to 5.3e-9 on 244 bars, and the lag
claim it is sold on holds on a step test — 2 bars against the SMA's 4 — but the "twice the
noise" half of the claim measures at 1.43× on AAPL, not 2×. It is a smoother, not a strategy,
and nothing here says it makes money.**

This folder is not a review of someone else's TradingView script. It is an original Pine v6
implementation of ALMA, written from the primary definition and then measured against the one
oracle that exists for it: TA-Lib's reference output for the function, published as a CSV with
the input bars beside it.

## What the notebook had to say, and what it did not

The doctrine corpus is the NotebookLM notebook used for every review in this repo. Asked
directly whether any source discusses ALMA, Gaussian-weighted averages, or Legoux and
Kouzis-Loukas, the notebook answered **no** — none of the 20 sources do — and named what it
does cover instead: Minervini's 50/150/200-day simple averages in the Trend Template, and
Weinstein's 30-week line ([`doctrine/q1_alma_coverage.json`](doctrine/q1_alma_coverage.json)).

That gap is the honest starting point. There is no doctrine citation for ALMA in this corpus,
so none is invented. The formula comes from the authors' paper and from TA-Lib's transcription
of their code; the only thing the corpus contributes is the parameter budget, and that is a
constraint on use, not a licence for the indicator
([`doctrine/q2_ma_parameter_budget.json`](doctrine/q2_ma_parameter_budget.json)).

## The definition being implemented

TA-Lib, "Arnaud Legoux Moving Average (ALMA)", <https://ta-lib.org/functions/alma.html>, read
2026-12-16, states the operational form:

> N = optInTimePeriod, m = floor( offset \* (N-1) ), s = N / sigma
> g[j] = exp( -(j-m)^2 / (2 s^2) ), j = 0 .. N-1, j = 0 the oldest bar of the window
> ALMA[t] = sum_j ( g[j] / sum_k g[k] ) \* x[t-N+1+j]
> The first output is at bar N-1.

Defaults are window 9, sigma 6, offset 0.85. The page adds the sentence that decides how the
script is written: *"The peak is floored to a whole bar, as in the authors' code."* It also
notes that the published paper's summary formula uses a different parameterisation, and that
the floored form is the authors' own implementation. The citation is Arnaud Legoux and
Dimitris Kouzis-Loukas, "ALMA; In search for the perfect Moving Average", November 2009.

## What the script does

`alma.pine` is one indicator, one loop, no recursion:

| Input | Default | What it does, and the trap |
| --- | --- | --- |
| Window | 9 | Bars in the weighted window. Below about 5 the floored peak lands on an older bar, so the line is mostly the bar before last. |
| Offset | 0.85 | Where the Gaussian peak sits, 0 oldest to 1 newest. Higher cuts lag and passes more noise. |
| Sigma | 6 | Divides the window to set the bell's width: `s = N / sigma`. **A larger sigma narrows the bell and smooths less** — the opposite of what the name suggests, and the reason the tooltip says so. |
| Floor peak | on | `m = floor(offset*(N-1))`, as in the authors' code. Off gives `m = offset*(N-1)`, the variant most public ports use. Sub-bar difference, exposed rather than silently chosen. |
| Source | close | Any series. |
| SMA overlay | off | The plain average of the same window, for looking at lag — not a signal. |
| Colour by slope | on | Teal rising, maroon falling, so the line's own turn is visible without a second plot. |

Two implementation decisions worth stating because they are where ports go wrong:

1. **The weights are normalised by their sum**, so the line stays inside the range of its
   window. Verified, not assumed: 0 violations in 2,503 checks on AAPL
   ([`range_check.json`](range_check.json)).
2. **Nothing is plotted before bar N-1.** The window returns `na` rather than a partial
   average, because a partial average with a full-size kernel is a different, faster line that
   looks like ALMA and is not.

The kernel at the defaults, so the lag number later is explainable rather than magical: peak
weight 0.2784 on the bar 2 back from the newest, then 0.2229 either side, tapering to 0.000093
at the oldest bar of the window. Total 1.000000.

## Parity against TA-Lib's reference output

TA-Lib publishes the input bars and the expected `outReal` for IBM daily 1999, at the defaults
(<https://ta-lib.org/functions/alma.csv>). The script was run on those 252 bars through this
repo's Pine engine, and every bar with a reference value compared:

| | |
| --- | --- |
| Bars in the file | 252 |
| Bars with a reference value | 244 (first at bar 8 = N-1) |
| Bars compared | 244 |
| Warm-up violations (a value where the reference has none) | 0 |
| **Worst absolute difference** | **5.27e-9** |
| Worst bar | 1999-07-13 |
| Tolerance | 1e-6 |
| Result | **pass** |

([`parity_talib.json`](parity_talib.json), full per-bar comparison in the file's `sample`
field; last five bars agree to eight decimals.)

5.3e-9 on a price near 100 is double-precision rounding in `exp`, not a formula error — the
same order as the difference between two `exp` implementations. The tolerance is stated at 1e-6
because a cent is 1e-2 and pretending to 1e-9 would be false precision.

## Measured behaviour, and the claims it is checked against

Two measurements, both from the engine on the script as written
([`behaviour.json`](behaviour.json)):

**Step response.** 60 synthetic bars at 100, then 200, so the answer is unambiguous. Bars
until the line reaches 150:

| Line | Bars after the step | Value when it crossed |
| --- | --- | --- |
| ALMA(9, 0.85, 6) | 2 | 161.58 |
| SMA(9) | 4 | 155.56 |

**Noise.** Standard deviation of first differences on AAPL daily, 2016-12-16 to 2026-12-16,
2,502 differences, same window:

| Line | Std of first differences |
| --- | --- |
| ALMA(9) | 1.2691 |
| SMA(9) | 0.8856 |
| Ratio | **1.43** |

Against the source's own claims:

| Claim (TA-Lib page) | Measured | Verdict |
| --- | --- | --- |
| "at the default shape and a period of 5 or more, it lags about half as much as an SMA of the same period" | 2 bars vs 4 on a step | holds on this test |
| "and passes about twice its noise" | 1.43× on AAPL | **does not hold as stated** — less noise than claimed, which is a point in ALMA's favour, not against it |
| "the weights are non-negative and sum to one, so the line stays within the range of its window" | 0 violations in 2,503 checks | holds |
| "the first output is at bar N-1" | first reference bar 8, zero warm-up violations | holds |

The second row is the one worth keeping. A claim of *twice* the noise implies a specific
trade-off; the measured 1.43× means ALMA at these defaults is closer to its SMA than the
description suggests, and a reader who chose the window expecting EMA-like responsiveness is
getting something nearer a smoothed SMA.

## Limits

- **This is a smoother, not a strategy.** No entry, no stop, no target, no costs, no returns.
  Nothing in this folder is a backtest, and no Sharpe, hit rate or P&L is claimed. The
  measurements are of the line, not of a rule.
- **One instrument for the noise figure.** AAPL daily, one decade, one parameter set. The
  1.43× ratio is that sample's, not a constant of the indicator; the script ships the
  measurement harness so another instrument can be run instead of believed.
- **The step test is synthetic.** It measures response to a clean jump, which is the definition
  of lag in the linear-filter sense. Real bars are not steps, and lag against a noisy series is
  not the same number.
- **Three free parameters.** Window, offset and sigma. Chan's rule of thumb, quoted in
  [`doctrine/q2_ma_parameter_budget.json`](doctrine/q2_ma_parameter_budget.json), is not to
  employ more than five parameters *including* entry, exit and holding period — so ALMA alone
  can consume most of a rule's budget. No optimisation was performed here, and none should be
  read into the defaults: 9/0.85/6 are the authors' defaults, not fitted values.
- **The floored peak is a choice.** It follows the authors' code; the unfloored variant is
  exposed as an input because it is what many ports ship, and a reader comparing this line to a
  chart elsewhere should be able to reproduce the difference rather than wonder at it.

## Reproducing it

```bash
# parity against TA-Lib's published reference output
node /home/ubuntu/marketview-terminal/parity_alma.mjs alma.csv

# step response, kernel weights, noise ratio on AAPL
node /home/ubuntu/marketview-terminal/alma_behaviour.mjs
```

Both harnesses are copied in, and import `evaluatePine` from MarketView Terminal's
`server/pine.mjs`, so they run from this folder with the terminal checked out beside it.

Hashes: `alma.pine` 3d5dd271…c838, `alma.csv` 17e070a2…74d5. The engine is MarketView
Terminal's `server/pine.mjs`; its revision is recorded in [`provenance.json`](provenance.json)
so a later engine change can be separated from a later script change.

## Files

| File | What it is |
| --- | --- |
| [`alma.pine`](alma.pine) | The indicator, Pine v6, 63 lines |
| [`parity_talib.json`](parity_talib.json) | Per-bar comparison against TA-Lib's reference output |
| [`behaviour.json`](behaviour.json) | Step response, kernel weights, AAPL noise ratio |
| [`range_check.json`](range_check.json) | Window-range test: 2,503 bars, 0 violations |
| [`alma.csv`](alma.csv) | TA-Lib's reference data, as downloaded (input bars + `outReal`) |
| [`alma-aapl.png`](alma-aapl.png) | AAPL daily, last 180 bars, ALMA coloured by slope with the SMA(9) beside it |
| [`claims.md`](claims.md) | The claims in their own words, and what each one measured |
| [`provenance.json`](provenance.json) | Sources, dates, hashes, engine revision |
| [`research.md`](research.md) | The notes taken before the script was written, including the notebook's negative answer |
| [`doctrine/`](doctrine/) | The two notebook answers, verbatim, with the question asked |
| [`parity_alma.mjs`](parity_alma.mjs) | The parity harness, so the folder runs without the terminal repo |
| [`alma_behaviour.mjs`](alma_behaviour.mjs) | The step, kernel and noise harness |
