# The claim, verbatim, and what came with it

## The list entry

- **Source:** https://quantleak.zip/strategies, entry 18 of 78
- **Title:** residual statistical arbitrage
- **Category:** Factor · **Markets:** Stocks · **Tier:** free
- **Source cited by the page:** https://en.wikipedia.org/wiki/Statistical_arbitrage
- **Retrieved:** 2 January 2027 (page HTML parsed to JSON, saved as
  `quantleak-78-strategies.json`)

> Trade the leftover after a factor model, when that leftover is far from its own recent
> average.
> Fit a factor model. Residual e is what the model does not explain.
> z = (e - mean of e) / stdev of e, on a trailing window
> Enter when abs(z) > k. Exit near 0.
> k is a choice. The fit must end before the trade.

The page's own preamble: "Published rules with the formula written out and a source you
can open. No backtest results are claimed here." and "A formula is a definition, not a
forecast. Costs, borrow and regime changes are not inside the expression. Thresholds that
are conventions are labeled as choices."

## What the entry does not supply

Universe, factor set, lookback length, entry threshold k, exit rule, costs, sample period,
sizing. Every one of those is a choice the entry explicitly leaves open. A test that has
to choose them is testing an operationalisation, and the choices are named in the review.

## The paper the entry describes

Avellaneda, M. and Lee, J.-H., "Statistical Arbitrage in the U.S. Equities Market",
working paper, first draft 11 July 2008, this version 15 June 2009. Retrieved from
https://math.nyu.edu/~avellane/AvellanedaLeeStatArb20090616.pdf, 2 January 2027,
47 pages, SHA-256 24b54ff5be5dbecc120a858120984932caf0d660dc45a554be79a4fa1ca940d5.

Parameters quoted with page numbers (all from the PDF text layer):

- p4: "the estimation of the residual process is done using a 60-day trailing window
  because this corresponds roughly to one earnings cycle."
- p4: "We select as entry point for trading any residual that deviates by 1.25 standard
  deviations from equilibrium, and we exit trades if the residual is less than 0.5
  standard deviations from equilibrium, uniformly across all stocks."
- p19: "we found that a good choice of cutoffs is sbo = sso = 1.25 sbc= 0.75 and ssc = 0.50
  ... We close long trades when the s-score reaches -0.50. Closing short trades sooner, at
  s=0.75, gives slightly better results than 0.50 in the training period of 2000-2002."
- p18: "We selected stocks with mean-reversion times less than 1/2 period (kappa > 252/30
  = 8.4)."
- p21: "When kappa_i crosses this threshold, we reject the model and (i) do not open trades
  or (ii) close open trades."
- p21: "We assume that all trades are done at the closing price of that day ... a
  round-trip transaction cost per trade of 10 basis points."
- p30: "the number of factors chosen so as to explain a given level of variance ... 55% of
  the total variance ... The estimation window for the correlation matrix is 252 days."
- p22: "The choice of 2+2 leverage ... Given the discrete nature of the signals, the
  investment strategy that we propose is 'bang-bang'."
- p1: "PCA-based strategies have an average annual Sharpe ratio of 1.44 over the period
  1997 to 2007 ... During 2003-2007, the average Sharpe ratio of PCA-based strategies was
  only 0.9 ... Strategies based on ETFs achieved a Sharpe ratio of 1.1 from 1997 to 2007."

## What the doctrine corpus says

Asked of the "Secrets of the Trading Pros" notebook (32 sources, id a37e3fda…), 2 Jan
2027, payloads in `../nb/statarb-coverage.json` and `../nb/tsmom-and-standard.json`:

- **No source in the notebook covers residual (factor-residual) statistical arbitrage.**
  Nearest: Chan, *Quantitative Trading* ch. 7 trades factor momentum, not residual
  reversion (PCA on S&P 600, Example 7.4); ch. 3 Example 3.6 pairs enter z>=2 / exit
  z<=1; ch. 7 grid lookback {30,60,90,120,180,240,360,720} minutes with exit
  -0.6 x entry; Jegadeesh and Titman (1993) section III.A uses a one-factor decomposition
  for momentum, not a residual trade.
- The standard the corpus imposes before a backtest is reported: Bailey and Lopez de Prado
  (2014) deflated Sharpe (report the trial count; reject if DSR below 95%), Bailey,
  Borwein, Lopez de Prado and Zhu (2015) PBO (reject above 0.05), Lopez de Prado
  *Advances in Financial Machine Learning* ch. 11 and 14 ("every backtest result must be
  reported in conjunction with all the trials involved"), Chan ch. 3 (no realistic backtest
  without transaction costs).
- unresolved_citations 0 on both answers.

That standard is what the 96-cell grid and the trial count in this review are for.
