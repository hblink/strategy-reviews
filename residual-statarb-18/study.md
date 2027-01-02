# Residual statistical arbitrage (#18): the rule, the paper, the measurement

**Source:** quantleak.zip/strategies entry 18 of 78, a formula with no numbers.
**Rule source:** Avellaneda and Lee (2009), "Statistical Arbitrage in the U.S. Equities
Market". **Measured:** 152 US stocks, 2000-2026, 6,789 trading days, 5 bps per side.

## The formula, as published

> Trade the leftover after a factor model, when that leftover is far from its own recent
> average.
> Fit a factor model. Residual e is what the model does not explain.
> z = (e - mean of e) / stdev of e, on a trailing window
> Enter when abs(z) > k. Exit near 0.
> k is a choice. The fit must end before the trade.

No universe, no factor list, no lookback, no threshold, no costs. The paper supplies
them: 60-day trailing fit, enter at 1.25 sd, close long at -0.50, close short at +0.75,
drop names with kappa below 8.4/yr, PCA to 55% of trace on a 252-day correlation matrix,
trades at the close, 10 bps round trip.

## What was run

- **Universe.** Every 18th symbol of the terminal's MVRS snapshot, 157 picked, 5 dropped
  for data faults (DEC negative adjusted close, four names with 5x-15x daily moves), 152
  used. Survivorship-biased upward, stated as a limitation.
- **Models.** PCA (the paper's) and the cross-sectional mean return as a one-factor null.
- **Book.** 50 slots per side at 1/50 weight (2x gross), entry |s| > 1.25, exits at the
  paper's thresholds, 5 bps per side, signal at close t, return t to t+1.
- **Grid.** 96 cells: 2 models x 4 entry thresholds x 4 windows x 3 costs, all published.
- **Sensitivity to execution.** lag 0 (the paper's close fill) and lag 1 (next close).

## The result

| model | Sharpe | CAGR | vol | max DD | trades | 2000-2007 | 2008-2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PCA | -0.18 | -0.5% | 2.5% | -18.3% | 6,130 | -0.11 | -0.21 |
| market (null) | -0.03 | -0.1% | 3.0% | -14.6% | 5,463 | -0.49 | +0.10 |

- The paper's 1.44 is not reproduced: PCA gives -0.11 over the paper's own 2000-2007
  window on this universe.
- Out of sample (2008-2026) PCA is -0.21. The strategy is negative, not merely decayed.
- Execution lag 1 (PCA): -0.08 overall, +0.09 in 2000-2007, -0.13 in 2008-2026.
- Grid: 0 of 96 cells reach Sharpe 0.5. The best cell is PCA entry 1.25 window 120 at
  0 bps cost, Sharpe +0.36; at 5 bps the same cell is 0.30. Mean Sharpe by cost: 0 bps
  +0.10, 5 bps -0.03, 10 bps -0.16.
- Deflated Sharpe at 96 trials: 0.000 for both models. The expected maximum Sharpe of
  96 unskilled trials is 0.485, above every cell in the grid.

## Verdict

**Refuted, on this operationalisation.** The rule as the paper defines it, on 152 US
names over 2000-2026 with costs, does not produce a positive edge in any of 96
configurations, and the paper's headline Sharpe does not reproduce on this universe.
It does not say residual stat arb is dead; it says this version of it, with the
authors' own parameters, is not profitable here.

## Files

`claims.md` (entry text, paper quotes with page numbers, notebook answers) ·
`provenance.json` · `record-*.json` (4 runs, checksums) · `sensitivity.csv` (96 cells) ·
`summary.json` · `code/study.py`, `code/make_figures.py`, `code/build_provenance.py` ·
`equity-pca-lag0.png`, `equity-mkt-lag0.png` · `data/dropped.json`, `data/quantleak-78-strategies.json` ·
`nb/` (NotebookLM payloads).
