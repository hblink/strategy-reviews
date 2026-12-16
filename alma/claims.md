# Claims, in their own words, and what each one measured

Source: TA-Lib, "Arnaud Legoux Moving Average (ALMA)", <https://ta-lib.org/functions/alma.html>,
read 2026-12-16. Original: Legoux & Kouzis-Loukas, "ALMA; In search for the perfect Moving
Average", November 2009.

## C1 — the formula

> N = optInTimePeriod, m = floor( offset * (N-1) ), s = N / sigma
> g[j] = exp( -(j-m)^2 / (2 s^2) ), j = 0 .. N-1, j = 0 the oldest bar of the window
> ALMA[t] = sum_j ( g[j] / sum_k g[k] ) * x[t-N+1+j]

**Tested:** implemented exactly as written, run on TA-Lib's own reference bars, compared with
their `outReal` on every bar that has one.

**Result:** 244 bars, worst absolute difference 5.27e-9, pass at 1e-6
(`parity_talib.json`). The residual is `exp` rounding, not structure: a wrong index order or a
missing normalisation would show at 1e-2 or worse.

## C2 — lag

> "at the default shape and a period of 5 or more, it lags about half as much as an `SMA` of
> the same period"

**Tested:** synthetic 60 bars at 100 then 200; bars until each line reaches 150, engine output
for both plots, same run.

**Result:** ALMA 2 bars, SMA(9) 4 bars. Holds on this test. This is lag in the linear-filter
sense — response to a step — not lag against a noisy series, and it is one window.

## C3 — noise

> "and passes about twice its noise"

**Tested:** standard deviation of first differences, AAPL daily 2016-12-16 to 2026-12-16,
2,502 differences, ALMA(9) against SMA(9) from the same engine run.

**Result:** 1.2691 against 0.8856, ratio **1.43**, not 2. **Does not hold as stated.** The
direction is right — ALMA is noisier than the SMA — but the magnitude is 30% lower than the
description implies, which makes ALMA at these defaults a quieter line than a reader would
expect from the claim.

## C4 — range

> "The weights are non-negative and sum to one, so the line stays within the range of its
> window, up to rounding."

**Tested:** for every bar with a value, is ALMA inside min/max of the 9 closes in its window?
AAPL daily, 2,503 bars checked.

**Result:** 0 violations, worst excursion 0 (`range_check.json`). Kernel weights printed in
`behaviour.json` sum to 1.000000 and are all positive.

## C5 — warm-up

> "The first output is at bar N-1."

**Tested:** the parity run's first reference bar, and whether the script emits anything before
it.

**Result:** first reference value at bar 8 for N=9; zero warm-up violations. The script returns
`na`, not a partial average, so no line is drawn before the window is full.

## C6 — sigma's direction

> "Sigma sets the width: the Gaussian's standard deviation is `N / sigma` bars, so a larger
> sigma concentrates the weight around the peak and smooths less."

**Tested:** by construction of the kernel as implemented; `s = N / sigma` in the divisor of the
exponent. Not measured as a separate experiment.

**Result:** holds by definition, and it is the sentence most often inverted in tooltips. The
script's tooltip states it in the same direction as the source: larger sigma, narrower bell,
less smoothing.

## C7 — what is *not* claimed

The source makes no profitability claim and neither does this folder. There is no strategy here:
no entry, exit, stop, target, cost or return. The notebook contains no ALMA doctrine at all
(`doctrine/q1_alma_coverage.json`), and Chan's parameter-budget rule of thumb
(`doctrine/q2_ma_parameter_budget.json`) is a caution about the three inputs, not support for
them.
