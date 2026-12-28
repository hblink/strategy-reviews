# The claim, verbatim, and what came with it

## The post

- **Author:** @QuantifiedStrat (23,380 followers, blue-verified)
- **Posted:** Monday 28 December 2026, 10:37:32 UTC
- **URL:** https://x.com/QuantifiedStrat/status/2137498174826627471
- **Retrieved:** 28 December 2026, via GetXAPI `/twitter/tweet/detail`
- **Engagement at retrieval:** 1,542 views, 14 likes, 7 replies, 0 reposts, 0 quotes
- **Language:** English

> Trend following and mean reversion are almost polar opposites. That's why they normally work well
> together. We combined two trading strategies: - Trend following across 11 ETFs. - Short-term mean
> reversion using QLD. - Dynamic allocation of capital between the strategies. The result? A Sharpe
> ratio of 1 without optimization. Diversification across trading strategies matters (normally) more
> than diversification across assets. Full backtest:

## What was not published

The post ends on "Full backtest:" and supplies no URL. The tweet's entity block contains no link —
only one photo, `pbs.twimg.com/media/HanrI36WoAAEHZV.png`, 848×403, saved here as `post-chart.png`.
A `/twitter/tweet/replies` pull at the time of reading returned an empty set, so there is no thread
in which the link appears later.

Consequently the following are unknown and are treated as unknown throughout this folder: the eleven
tickers; the trend signal and its lookback; the rebalance frequency; per-ETF sizing; the
mean-reversion entry trigger, exit and holding period; the rule behind the "dynamic allocation"; how
capital is transferred between sleeves; the commission, spread and slippage assumptions behind the
cost figures; and the risk-free rate and return convention behind the Sharpe.

## What the attached chart prints

Title: "Multi-Asset Trend Following + QLD Mean Reversion", x-axis 2010 to 2026.

| | Trend following only | Trend following + 25% QLD mean reversion |
| --- | --- | --- |
| CAGR | 6.43% | 8.84% |
| Max drawdown | −13.71% | −15.00% |
| Sharpe | 0.85 | 0.98 |
| CAR/DD | 0.47 | 0.59 |
| Starting capital | $100,000 | $100,000 |
| Transaction costs | $5,829 | $24,091 |
| Terminal equity | $336,689 | $521,124 |

Footnotes as printed: "Mean reversion entry signals: 216", "Mean reversion time invested: 7.94%",
"Average capital allocated to QLD: 1.66%", "Average total capital invested: 100.00%",
"Capital transfer costs: $16,458".

The chart plots two equity curves and no benchmark. The terminal-equity labels sit on the right-hand
axis; they were read from the image by cropping and enlarging that axis, and they do not reconcile
with the printed CAGRs over a 17-year window (see §7 of the README).
