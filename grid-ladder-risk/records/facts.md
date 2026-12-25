# Grid study — facts to write from (25 Dec 2026)

## Doctrine (NotebookLM "Secrets of the Trading Pros", id a37e3fda-4f93-41f3-a357-b8c2fb794299, 48 refs)

- The notebook does **not** discuss grid trading as a strategy. "Grid" appears only as
  parameter-search grid: Chan, *Quantitative Trading*, Ch 7, Example 7.1 [1,2]; López de
  Prado, *AFML*, Ch 9 §9.2 (Grid Search CV) [3].
- Averaging into a loser is condemned:
  - Grimes, *The Art and Science of Technical Analysis*, **Ch 5, Figure 5.12**: do not hold
    hoping the market comes back, do not add to average out — a margin call takes you out of
    business long before the reversal [4].
  - Grimes **Ch 8** ("Enter All at Once or Scale In?", "Adding to Existing Trades"):
    planned scaling is 20–33% per step; adding beyond the maximum intended size is
    "unacceptable and dangerous" with "the possibility of a catastrophic loss looming
    around the corner" [6,7,8]. He frames it as discretionary, not mechanical.
  - Minervini, *Trade Like a Stock Market Wizard*, **Ch 13** ("A Practice That Will
    Guarantee Disaster"; "Scaling In versus Averaging Down"): averaging down is "one of the
    quickest ways to the poorhouse"; **"only losers average losers"**; doubling a 5%
    position to 20% makes it psychologically harder to cut [10,11,12].

## Community prior art (claims, not evidence)

- MQL5 article 21833 "Why Most Grid EAs Fail and What Taranto Proved" — a grid EA needs
  ~55 units where martingale needs ~18x more; "It does not make grids safe."
- MQL5 blog 767250 "How I Personally Manage Risk When Trading Grid Systems".
- MQL5 Code Base / market listings: "RSI Divergence Grid EA with Risk Manager" — "a classic
  grid system without a filter or risk manager is a Martingale trap in disguise. It performs
  well in backtesting until the first strong trend."
- TradingView: "Multi-Mode Grid Strategy" — "Grid trading involves significant risk,
  particularly in strong trending markets that break out of your range against your
  position"; "GRID Trading Optimized for Directional Markets"; "Advanced Adaptive Grid
  Trading Strategy" (anacreon).
- OANDA explainer: the main danger is breakout risk when a trend breaks past the grid's
  upper/lower bound.

## Our measurement (grid_study.py, out/grid_study.json, out/grid_study.png)

Rule: long-only ladder, anchor = first close, 2% spacing, 1 unit = 10% of starting equity,
max 10 levels (100% deployed at -20%), each tranche exits at +2% above its own entry, 5 bp
a side, daily closes, no leverage, no funding. Variants: uncapped (10 levels, no stop),
capped (same + hard stop at -20% equity), adaptive (spacing = 0.5 x ATR20, same cap/stop).

Sample: TQQQ, SOXL, ARKK, SPY, 2017-01-03 to 2026-12-24 (2,509 daily bars each). Rolling
starts: a fresh grid every quarter, each run for one year (252 bars) → 36 starts per
instrument, **144 grid-years** total.

Pooled result (return of the grid over its year):
- uncapped: median +1.2%, 5th pct -0.3%, worst -6.6%, best +18.3%; 0% below -20%; 0% ruined
- capped: identical (median +1.2%, worst -6.6%) — **the hard stop never fired in the sample**
- adaptive (ATR spacing): median +1.1%, 5th pct -1.1%, worst -10.6%

Crash windows (single runs):
- ARKK 2021-11 → 2022-11: buy & hold -70%; grid -3.1%, max DD -17.0%, 8 levels, 62 trades
- SOXL 2020-01 → 2020-06: buy & hold -35%; grid +10.2%, max DD -15.5%, 7 levels, 28 trades
- TQQQ 2020-01 → 2020-06: buy & hold +1%; grid +1.7%, max DD -3.7%

Interpretation to defend: the grid survived every slow decline tested because the 2% exit
kept recycling the book — it is short volatility, and a grind pays it. The bomb is not in
the sample; it is structural: 10 levels x 10% is 100% of equity committed to a single
instrument at -20%, and a gap through several levels (or a move that never bounces) is
what converts the ladder into the loss the doctrine warns about. The stop is insurance
that the sample never shows being used — which is exactly why people leave it out.

Limitations to state: daily closes only (no intraday gaps or wicks), no margin, no funding,
FIFO exits, one instrument per grid, no parameter search beyond the three variants, and a
sample that ends in a bull market for the underlying.
