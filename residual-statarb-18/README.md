# Residual statistical arbitrage — review and measurement

**Source status: a published formula with no numbers.** quantleak.zip lists 78 free
trading-strategy formulas and says plainly that it claims no backtest results. Entry 18
is residual statistical arbitrage: fit a factor model, take the leftover, z-score it on a
trailing window, enter when it is far from its mean, exit near zero. The list leaves the
choices open ("k is a choice. The fit must end before the trade."). This review fills
them from the paper that actually defines the rule, fixes them in advance, and measures
the result on 30 years of US daily bars.

**Verdict in three sentences.** Over 2000-2026, on 152 US stocks with 5 bps per side, the
PCA factor model returns a Sharpe of −0.18 and the market-only null model −0.03: neither
beats zero, and both lose money. In the window the authors themselves used (2000-2007)
the PCA model gives −0.11 where Avellaneda and Lee report 1.44; in the years after their
sample (2008-2026) it gives −0.21. A 96-cell grid over entry threshold, fit window and
cost finds no cell above Sharpe 0.5 in either era (best: +0.36 at zero cost, +0.30 at
5 bps), and the data-fault screen drops 5 of 157 names before any of this is run.

![PCA residual book, 2000-2026](equity-pca-lag0.png)

## 1. What the list claims, and what the paper says

quantleak.zip, entry 18, quoted in full:

> Trade the leftover after a factor model, when that leftover is far from its own recent
> average.
> Fit a factor model. Residual e is what the model does not explain.
> z = (e - mean of e) / stdev of e, on a trailing window
> Enter when abs(z) > k. Exit near 0.
> k is a choice. The fit must end before the trade.

That is a definition, not a strategy: no universe, no factor list, no lookback, no
threshold, no costs, no sample. The paper the entry is describing is Avellaneda and Lee,
"Statistical Arbitrage in the U.S. Equities Market" (working paper, 15 June 2009). Its
parameters are what this study runs:

- 60-day trailing estimation window, per stock (p4)
- entry when the s-score exceeds 1.25 in absolute value (p4, p19)
- close a long when s reaches −0.50; close a short when s reaches +0.75 (p19)
- drop a name whose mean-reversion speed kappa is below 8.4 per year (p18, p21)
- PCA factors: eigenvectors of the 252-day correlation matrix, retained to 55% of the
  trace, weighted v_i / sigma_i (p30, section 2.1)
- trades done at that day's closing price; 10 bps round trip (p21)
- 2+2 leverage, bang-bang book: full amount in a stock once the signal is active (p22)

The paper reports Sharpe 1.44 for the PCA strategy over 1997-2007, falling to 0.9 over
2003-2007, and 1.1 for the ETF variant (p1). It says the simulation is always
out-of-sample because estimation at time t uses only the 60 days before it (p4).

## 2. The design

Fixed before any run:

- **Universe.** Every 18th symbol of the terminal's MVRS snapshot (2,817 ranked US names
  as of 24 Nov 2026), alphabetical, 157 names. 5 dropped for data faults before the run:
  DEC (negative adjusted close, −4.45e−9), ASST, AVTX, ENLT, MTA (daily moves of 5.6x to
  14.7x). 152 names remain. Survivorship is the limitation: the snapshot is today's
  names, so the sample is biased upward, not downward.
- **Data.** Yahoo adjusted daily closes, fetched through the terminal's own
  `fetchBacktestBars`, 1994-2026. A name only has a return on a day it printed on that
  day and the day before; thin names' gaps are not backfilled into a single day's return.
- **Factor models.** Two: PCA (the paper's) and the cross-sectional mean return (the
  market) as a one-factor null. Both published.
- **Book.** 50 slots per side, weight 1/50 of equity each (gross 2x), entry |s| > 1.25,
  exits at −0.50 (long) and +0.75 (short), kappa > 8.4/yr, 5 bps per side charged on
  turnover, signal at close t and return from t to t+1.
- **Execution sensitivity.** The paper fills at the signal day's close. A second run
  fills at the next close (lag 1), which is what a trader can actually do.
- **Grid.** 2 models x 4 entry thresholds (1.0, 1.25, 1.5, 2.0) x 4 windows (30, 60, 90,
  120) x 3 costs (0, 5, 10 bps) = 96 cells, every one published in `sensitivity.csv`.
- **Decision rule.** Confirm if the PCA model's Sharpe is above 0.5 out of sample
  (2008-2026) and its deflated Sharpe clears 0.95 at the count of cells run. Refute if
  the out-of-sample Sharpe is at or below zero, or if no cell in the grid is positive
  above 0.5. Otherwise inconclusive. Sample floor: 200 trades.

## 3. The result

Headline, lag 0 (paper convention), 2000-2026, 152 names, 6,789 trading days:

| model | Sharpe | CAGR | vol | max DD | trades | avg open | avg hold | turnover/day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PCA | −0.18 | −0.5% | 2.5% | −18.3% | 6,130 | 5.2 | 5.8 d | 3.6% |
| market (null) | −0.03 | −0.1% | 3.0% | −14.6% | 5,463 | 5.9 | 7.3 d | 3.2% |

By era, the paper's own window against the years after it:

| model | 2000-2007 Sharpe | 2008-2026 Sharpe |
| --- | --- | --- |
| PCA | −0.11 | −0.21 |
| market (null) | −0.49 | +0.10 |

Execution sensitivity (PCA, lag 1): Sharpe −0.08 overall, +0.09 in 2000-2007 and −0.13 in
2008-2026. The lag-1 run is the only one of the four with a positive number in the paper's
window, and it is 0.09 against the 1.44 claimed.

**The two numbers that decide it.** The paper's 1.44 is not reproduced on this universe:
the PCA model gives −0.11 over 2000-2007. And the out-of-sample Sharpe is −0.21: the
strategy does not merely decay after the sample, it is negative. The grid (96 cells)
shows the same thing; see `sensitivity.csv` and section 4.

## 4. The grid

Every cell was run and is published; 96 cells in all (2 models x 4 entry thresholds x 4
windows x 3 costs), lag 0. The findings:

- **No cell reaches Sharpe 0.5 in either era.** Best overall: PCA, entry 1.25, window
  120, 0 bps cost, Sharpe +0.36 (2000-2007 +0.00, 2008-2026 +0.45). At 5 bps the same
  cell is +0.30.
- **Cost is not the missing edge.** Mean Sharpe across the grid: +0.10 at 0 bps, −0.03 at
  5 bps, −0.16 at 10 bps. Even with free trading the average cell is barely positive and
  the best is 0.36.
- **The market-only null is level with PCA.** The best market-model cell (entry 1.50,
  window 120, 0 bps) is +0.36, identical to the best PCA cell. The factor model is not
  adding anything the market average does not.
- **Deflated Sharpe at 96 trials: 0.000 for both models.** The expected maximum Sharpe of
  96 unskilled trials is 0.485, above every cell in the grid. Nothing here survives
  deflation.

## 5. What this review does not claim

- It does not say residual statistical arbitrage is dead. It says this operationalisation
  of it, on 152 US names from a 2026 snapshot, over 2000-2026, with the paper's own
  parameters, is not profitable.
- It does not test the paper's synthetic-ETF or sector-ETF factor models, its 15-sector
  design, or its volume clock. The paper's own numbers for those are not reproduced here.
- The universe is survivorship-biased upward: if anything the true result is worse.
- No borrow cost, no shorting locate, no market impact. The book is 2x gross, dollar
  neutral in weights but not beta-hedged per stock (the paper hedges with the factor
  portfolio; this study trades the residual without an explicit hedge leg, which is a
  simplification and is stated as one).

## 6. Provenance and files

- `provenance.json` — source URLs, retrieval dates, data hashes, checksum method.
- `record-pca-lag0.json`, `record-pca-lag1.json`, `record-mkt-lag0.json`,
  `record-mkt-lag1.json` — per-run records with equity, returns, dates, checksums.
- `sensitivity.csv` / `sensitivity.json` — the 96-cell grid.
- `code/study.py` — the reference implementation (pure Python + numpy, no network).
- `code/make_figures.py` — draws the equity figure from the record.
- `claims.md` — the entry text verbatim and the paper's parameter quotes with page numbers.
- `study.md` — the full write-up.
- `data/dropped.json` — the 5 names dropped for data faults and why.
