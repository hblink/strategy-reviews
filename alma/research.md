# ALMA — sources and the formula that will be implemented

## Notebook check
Notebook `a37e3fda-4f93-41f3-a357-b8c2fb794299` (20 sources): **no source discusses ALMA, Gaussian-weighted
averages, or Legoux and Kouzis-Loukas**. The notebook's answer names what it does cover — Minervini's SMA 50/150/200
and Weinstein's 30-week line. So this script is written from the primary definition, not from the corpus, and the
review says so rather than pretending a doctrine citation exists.

## Primary definition (quoted)
TA-Lib, "Arnaud Legoux Moving Average (ALMA)", https://ta-lib.org/functions/alma.html, read 2026-12-16:

> N = optInTimePeriod, m = floor(offset * (N-1)), s = N / sigma
> g[j] = exp( -(j-m)^2 / (2 s^2) ), j = 0 .. N-1, j = 0 the oldest bar of the window
> ALMA[t] = sum_j ( g[j] / sum_k g[k] ) * x[t-N+1+j]
> The first output is at bar N-1.

Defaults: period 9, sigma 6, offset 0.85. Sigma >= 0.01, offset 0..1.
Notes: "The peak is floored to a whole bar, as in the authors' code." And: "The published paper's summary
formula uses a different parameterisation; this is the form of the authors' own implementation."
Stated behaviour: at default shape and period >= 5 it lags about half as much as an SMA of the same period
and passes about twice its noise.

Citation: Arnaud Legoux and Dimitris Kouzis-Loukas, "ALMA; In search for the perfect Moving Average",
November 2009. Reference CSV: https://ta-lib.org/functions/alma.csv

## Implementation choices this forces
1. Weights are normalised by their sum, so the line stays inside the window's range.
2. `m` is floored in the authors' code. Many public Pine ports do not floor it; the difference is sub-bar and
   moves the weights slightly. Kept as a spec input (`floorPeak`), default true, and disclosed.
3. `s = N / sigma` means a larger sigma NARROWS the bell (concentrates weight), which is the opposite of what
   "sigma" suggests to most readers. The tooltip has to say so.
4. No output before bar N-1: `na`, not zero, so a chart does not draw a fake line from the first bar.
