# Gianluca's five-step system: a Pine port and its measurement

A post by @LabSpeculation sets out the method of Gianluca, a 23-year-old trader it credits with
three consecutive quarterly wins in the World Trading Championship and a 245% quarter [1]. The
method: measure the volatility state, read the trend from a developing value area, wait for a
retrace into yesterday's value area and a breakout of its edge, stop at the signal bar with a 2R
target, and size by a score. This folder is the Pine v6 strategy for MarketView Terminal, the
terminal's own ledger and chart, and the measurement of whether the rules pay.

Read [paper.md](paper.md). This page is the index and the receipts.

## What the study found

1. **The port is faithful where the runtime allows.** All five steps are implemented: ATR
   percentile regime, a Bayesian online change-point run length, a session volume profile with a
   70% value area compared against yesterday's, a retrace-and-breakout trigger with a tick margin
   and a volume condition, a stop at the signal bar with a 2R target and a structure-high exit, and
   a score that scales risk. Three parts are not modelled and the paper names them: the second
   entry after the target (one position only), the NFP/CPI stand-aside (no calendar), half Kelly
   (no edge estimate to feed it).
2. **It does not pay on QQQ.** 27 trades over 8,271 hourly bars, net -1.41%, profit factor 0.84,
   win rate 37.0% against the 41.3% its own payoff needs, max drawdown -4.59%, buy-and-hold +36.4%.
   On the Nasdaq future the post names, run without the volume filters because the hourly feed
   carries no volume, it is flat: 64 trades, profit factor 1.016, +0.17%.
3. **Two of the five steps are inert.** The change-point filter passes 100% of bars - the expected
   run length stays between 1 and 22 bars, so the 30-bar rule never excludes anything - and the
   breakout margin never binds (0 and 20 ticks give the same 27 trades).
4. **The volatility bucket is the wrong way round.** The post says the method is best in the 51-75
   bucket and may lose in extreme volatility; on QQQ 51-75 is the worst of the three (-1.41%),
   while 25-50 gives +4.83% and 75-100 +5.32% with a quarter of the drawdown.
5. **The terminal's report path misprices this script.** `strategy-report` reports 1,024 USD on a
   two-bar trade where QQQ moved 1.2 points; the same run's native ledger is exact to 0.00 USD
   against price x size. The numbers here come from the native ledger, the chart from the
   terminal's renderer.

## Files

| File | What it is |
| --- | --- |
| [paper.md](paper.md) | the write-up |
| [GianlucaStateMachine.pine](GianlucaStateMachine.pine) | the strategy, Pine v6, one position, every rule annotated |
| [source-post.json](source-post.json) | the post as fetched, with an English translation and the engagement counts |
| [bars-qqq-1h.json.gz](bars-qqq-1h.json.gz) | QQQ hourly from the terminal's feed, 8,271 bars, 2024-12-17 to 2026-12-17 |
| [bars-nq-1h.json.gz](bars-nq-1h.json.gz) | NQ=F hourly from the same feed, 11,436 bars |
| [native-qqq.json](native-qqq.json) | the engine's ledger for QQQ: every trade with price, size and profit |
| [native-nq.json](native-nq.json) | the same for NQ=F, volume filters off |
| [metrics-qqq.json](metrics-qqq.json) | metrics, exits, sides, per-year totals, ledger check |
| [metrics-nq.json](metrics-nq.json) | the same for NQ=F |
| [grid-qqq.json](grid-qqq.json) | the sensitivity table |
| [filter-rates.json](filter-rates.json) | share of bars on which each condition is true |
| [chart-qqq.png](chart-qqq.png) | the terminal's render: candles, the two value areas, the equity panel |
| [equity-qqq.png](equity-qqq.png) | equity and per-trade P&L over the whole run |
| [chart-nq.png](chart-nq.png) | the terminal's render for NQ=F |
| [bars.mjs](bars.mjs) | dumps the terminal's own bars for a symbol and range |
| [render.mjs](render.mjs) | runs `evaluatePine` with `allowStrategy` and renders with `renderPinePng` |
| [analyse.py](analyse.py) | metrics and figures from the ledger, with the price x size check |
| [grid.py](grid.py) | the one-input-at-a-time sensitivity runs |
| [provenance.json](provenance.json) | SHA-256 of every file, feed and engine identity, sources |

## Recomputing

```bash
node bars.mjs QQQ 1h 2y qqq-feed.json
node render.mjs GianlucaStateMachine.pine qqq-feed.json native-qqq.json chart-qqq.png
python3 analyse.py native-qqq.json qqq-feed.json metrics-qqq.json --png equity-qqq.png
python3 grid.py
```

`render.mjs` and `bars.mjs` import from a marketview-terminal checkout; the paths are at the top of
each file. The runtime refuses `pyramiding`, `strategy.position_avg_price` and
`strategy.closedtrades`, which is why the strategy tracks its own stop, target and last result.

## What this does not claim

It does not test the championship record or the 245% return, and it does not say the trader's own
results are wrong: instrument, session, costs, size, sample and the discretionary parts all differ.
Twenty-seven trades is a small sample - the 95% interval on a 37% win rate over 27 trades spans
roughly 21% to 56%, which contains the 41% the payoff needs. A negative result here is a statement
about these rules on this instrument over these two years, not about the method's author.
