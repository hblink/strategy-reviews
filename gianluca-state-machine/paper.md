# A five-step intraday system, ported from a post and measured on QQQ

A post by @LabSpeculation describes the method of Gianluca, a 23-year-old trader it credits with
three consecutive quarterly wins in the World Trading Championship and a 245% return in the third
quarter of 2026 [1]. The method is written out as five steps: measure the state of the market,
read its trend from a developing value area, wait for a retrace and a breakout, order with a stop
at the signal bar and a 2R target, and size by a score. This folder is that method as a Pine v6
strategy, run on MarketView Terminal's own engine and feed, with the chart and the ledger the
terminal produces.

The championship and the 245% are not verifiable from here and are not tested. What is tested is
the part that can be: whether the rules, implemented as written, produce an edge on a liquid
Nasdaq instrument over two years.

## 1. The rules, as written

| Step | The post | What it means mechanically |
| --- | --- | --- |
| 1. State | ATR percentile, parameters 14 and 200, bucketed every 25; best in the 51-75 bucket, extreme volatility may lose | `ta.percentrank(ta.atr(14), 200)` in `[51, 75]`; each bucket should be tested separately |
| 2. Duration | Bayesian change-point indicator: 30 bars or fewer is new and best, 60 is mature, longer is old | run-length posterior of a Gaussian online change-point model, trade when the expected run is 30 bars or fewer |
| 3. Trend | Today's developing value area above yesterday's: longs only; below: shorts only. Structure high and low marked; a break of the structure low voids the round | session volume profile with 70% value area, compared with the previous session's; last confirmed swing high and low |
| 4. Trigger | Price retraces into yesterday's value area, then closes back above its upper edge by 6 ticks and above the previous bar's high by the same; volume below the previous bar or below the 20-bar average; no big-data days | wick touch flag, then a close and high test with a tick margin, plus a volume condition |
| 5. Order | Enter at the bar's close, stop at its low, target 2R, add after the target on a qualified engulfing, close all at the structure high | one position, stop at the signal bar's extreme, limit at 2R, close-out at the structure high |
| 5. Size | Skip the signal after a loss; score 0-5 on volatility, first win after a losing run, new volatility state, volume, New York session; half Kelly at 5 points | the skip is implemented; four of the five score items are conditions available before entry |

## 2. What the port had to solve

The terminal's Pine runtime is a faithful interpreter for the constructs it carries and refuses
the ones it cannot represent, which is how the deviations below were found rather than assumed:

- **One position at a time.** `pyramiding` is refused outright: "the backtester holds one position
  at a time". The post's rule of adding a second entry after the target is therefore not modelled.
- **No `strategy.position_avg_price`, no `strategy.closedtrades`.** The stop and target are tracked
  in variables, and the result of the previous trade is inferred from the bar that flattened the
  position: if that bar's low took the stop, the trade lost, if its high took the target, it won.
- **`time` arrives in microseconds.** `hour(time, "UTC")` and `math.mod` are not available, and
  `year()`, `month()` and `dayofmonth()` return values that cannot date a bar. The session filter
  is computed from the raw stamp with the scale detected once; the post's rule of standing aside on
  NFP and CPI days is not modelled, because the runtime carries no calendar.
- **The report path misprices this script.** `strategy-report` writes a ledger whose P&L is four
  figures on moves of a few points - 1,024 USD on a two-bar QQQ trade, where the price moved 1.2
  points. Its own native ledger, read from the same run, is exact: every trade's profit equals
  (exit - entry) x size to 0.00 USD. The numbers here come from that ledger, and the chart from the
  terminal's renderer, so both are the terminal's; only the report's translation layer is unused.

## 3. The measurement

QQQ hourly, 8,271 bars from 2024-12-17 to 2026-12-17 (the terminal's feed includes the extended
sessions), one position, 0.5% of a 100,000 USD account risked per trade, scaled 0.5 to 1.0 by the
score, notional capped at twice capital.

| | QQQ 1h | NQ=F 1h |
| --- | --- | --- |
| bars | 8,271 | 11,436 |
| trades | 27 | 64 |
| long / short | 14 / 13 | 33 / 31 |
| win rate | 37.0% | 56.3% |
| break-even win rate | 41.3% | 55.9% |
| payoff (avg win / avg loss) | 1.42 | 0.79 |
| net | -1.41% | +0.17% |
| profit factor | 0.84 | 1.02 |
| max drawdown | -4.59% | -2.25% |
| longest losing run | 9 | 4 |
| average bars held | 4.9 | 5.0 |
| exposure | 1.6% | 2.8% |
| 2025 / 2026 | -2,606 / +1,200 USD | -945 / +1,119 USD |

![QQQ hourly, the value-area levels the strategy reads, and the equity curve](chart-qqq.png)

![Equity and trade P&L, QQQ](equity-qqq.png)

On QQQ the system loses about 1.4% of capital in two years, with a drawdown four times that,
against 36.4% for buy-and-hold. Its win rate is 37% where its own payoff needs 41%, so the missing
edge is in the entry, not the exit. On the Nasdaq future - the instrument the post names, run with
the volume filters off because the hourly feed carries no volume for it - the result is flat:
profit factor 1.016, a 0.17% gain, with a 56.3% win rate against a 55.9% break-even.

## 4. Which filters do the work

Share of bars on which each condition is true, on the 8,271 QQQ bars:

| Condition | Bars true |
| --- | --- |
| volatility bucket 51-75 | 21.8% |
| change-point run length 30 or fewer | 100.0% |
| developing value area above yesterday's | 21.4% |
| below yesterday's | 19.6% |
| retrace into yesterday's value area | 62.5% |
| breakout above the upper edge, long | 15.2% |
| breakout below the lower edge, short | 13.1% |
| volume condition | 80.2% |
| New York hours | 48.2% |
| structure intact | 91.4% |
| full long signal | 1.1% |
| full short signal | 0.4% |

Two of the five steps are inert as implemented. The change-point filter passes every bar: with a
hazard rate of 1/30 and a 250-bar volatility window, the expected run length on this data stays
between 1 and 22 bars, so the 30-bar rule never excludes anything, and halving the hazard to 1/60
changes no trade. The breakout margin never binds either: 0 and 20 ticks give the same 27 trades,
because a bar that closes above yesterday's value-area edge is already well past six ticks.

## 5. The sensitivity table

One input at a time, everything else at the post's values, QQQ hourly:

| Variant | Trades | Win rate | Net | Profit factor | Max DD |
| --- | --- | --- | --- | --- | --- |
| baseline: bucket 51-75, 2R | 27 | 37.0% | -1.41% | 0.84 | -4.59% |
| target 1.5R | 28 | 42.9% | -0.60% | 0.92 | -4.53% |
| target 3R | 26 | 38.5% | +1.03% | 1.13 | -4.18% |
| volatility bucket 25-50 | 24 | 54.2% | +4.83% | 2.15 | -1.00% |
| volatility bucket 75-100 | 27 | 55.6% | +5.32% | 1.96 | -0.96% |
| all hours | 29 | 37.9% | -1.48% | 0.83 | -4.59% |
| margin 0 ticks / 20 ticks | 27 | 37.0% | -1.41% | 0.84 | -4.59% |
| hazard 1/60 | 27 | 37.0% | -1.41% | 0.84 | -4.59% |

The one result that cuts against the post is the volatility bucket. The trader says his method is
best in the 51-75 "high" bucket and may lose in extreme volatility; on QQQ the 51-75 bucket is the
worst of the three, and both the mid bucket (+4.83%) and the extreme bucket he warns about
(+5.32%) are profitable, with a quarter of the drawdown. That is the bucket choice, not the
breakout logic, and it is exactly the check the post itself asks for: backtest each bucket
separately for expectancy.

## 6. What this does not claim

It does not reproduce the 245% return, and nothing here says the trader's own results are wrong:
the instrument, the session, the commission model, the size, the sample and the discretionary
parts are all different. Twenty-seven trades is a small sample; the confidence interval on a 37%
win rate over 27 trades spans roughly 21% to 56%, which includes the 41% the payoff needs.

Three parts of the post are not modelled at all: the second entry after the target (the runtime
holds one position), the NFP and CPI stand-aside (no calendar in the runtime), and half Kelly
(there is no edge estimate to feed it - the score scales a fixed 0.5% risk instead). The
change-point filter and the tick margin are implemented but never bind, which is a statement about
this data and these parameters, not about the idea.

## 7. Reproducing

```bash
node bars.mjs QQQ 1h 2y qqq-feed.json                  # the terminal's own feed, 8,271 bars
node render.mjs GianlucaStateMachine.pine qqq-feed.json native-qqq.json chart-qqq.png
python3 analyse.py native-qqq.json qqq-feed.json metrics-qqq.json --png equity-qqq.png
python3 grid.py                                        # the sensitivity table
node bars.mjs "NQ=F" 1h 2y nq-feed.json
node render.mjs GianlucaStateMachine.pine nq-feed.json native-nq.json chart-nq.png '{"useVolume":false,"tickSize":0.25}'
```

`render.mjs` calls the terminal's `evaluatePine` with `allowStrategy` and renders the same result
with `renderPinePng`. `analyse.py` checks every trade's P&L against price x size before reporting
anything; the largest discrepancy on both runs is 0.00 USD.

## References

[1]: https://x.com/LabSpeculation/status/2133384491754512747 "@LabSpeculation, on Gianluca's five-step method, 17 December 2026 (posted in Chinese, translated in source-post.json)"
[2]: https://www.tradingview.com/pine-script-docs/ "Pine Script v6 reference"
[3]: https://github.com/hblink/marketview-terminal "MarketView Terminal: the Pine runtime, the feed and the chart renderer"
