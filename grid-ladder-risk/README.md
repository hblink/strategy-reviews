# A grid ladder, measured: the bomb did not go off, and that is the worse answer

The question was whether a grid can be built without turning it into a ticking time bomb. This folder answers it by measuring one rather than arguing about it: a long-only ladder with fixed 2 percent spacing, ten levels, 10 percent of starting equity per level, each tranche closed 2 percent above its own entry, five basis points a side, no leverage and no funding. Four instruments, 2,509 daily bars each, a fresh grid every quarter for a year — **144 grid-years**.

The headline is not a blow-up. The worst single grid-year lost 6.6 percent, no run finished below minus 20 percent, and the hard stop that the capped variant carried **never fired once**. What the sample does say is worse for the strategy than an explosion would be: the median grid-year returned **+1.2 percent** while buy-and-hold over the same 144 windows returned a median **+24.5 percent**, and the correlation between the two is **−0.22**. The ladder is not holding the market. It is a short-volatility position with a maximum loss of the whole account if the ladder fills and price does not come back, paying about a one percent coupon for that tail.

![144 one-year grid windows against buy-and-hold over the same sessions](figures/fig1-grid-years.png)

## The rule, exactly as coded

```
anchor  = first close of the window
unit    = 10% of starting equity
buy     when p <= last_fill * (1 - s)   and len(tranches) < k_max and cash > unit
sell    one tranche when p >= last_fill * (1 + s)
s = 0.02, k_max = 10, cost = 5 bp a side, daily closes
```

The ladder commits 100 percent of equity at 20 percent below the anchor. The anchor does not follow price upward after a sale, which is what makes the ladder go dormant in a strong uptrend: that behaviour is a property of the rule as published by the community, not a bug in the port, and it is the reason the grid underperforms a bull market by so much.

Three variants were run. `uncapped` is the rule above. `capped` adds a hard stop at equity ≤ 90,000, that is minus 20 percent of the starting balance. `adaptive` replaces the fixed spacing with 0.5 × ATR(20) and keeps the same cap.

## Results

Pooled across 144 windows:

| variant | median | 5th pct | worst | best | below −20% | ruined |
|---|---|---|---|---|---|---|
| uncapped | +1.2% | −0.3% | −6.6% | +18.3% | 0% | 0% |
| capped | +1.2% | −0.3% | −6.6% | +18.3% | 0% | 0% |
| adaptive | +1.1% | −1.1% | −10.6% | +13.5% | 0% | 0% |

The capped row is identical to the uncapped row because the stop never bound: the ladder's own recycling kept equity above the trigger in every window tested.

Single crash windows, run separately:

| window | buy & hold | grid | max drawdown | levels | trades |
|---|---|---|---|---|---|
| ARKK 2021-11 → 2022-11 | −70% | −3.1% | −17.0% | 8 | 62 |
| SOXL 2020-01 → 2020-06 | −35% | +10.2% | −15.5% | 7 | 28 |
| TQQQ 2020-01 → 2020-06 | +1% | +1.7% | −3.7% | 3 | 20 |

A 70 percent collapse in the underlying cost the grid three points. The mechanism is not cleverness: the 2 percent exit kept selling every bounce on the way down, so the ladder never sat fully loaded at the bottom. That is exactly the sample that convinces people the strategy is safe.

## What the doctrine says

NotebookLM notebook `a37e3fda-4f93-41f3-a357-b8c2fb794299` ("Secrets of the Trading Pros"), 48 references. The notebook has **no grid strategy at all**: the word "grid" appears only as a parameter-search grid, in Chan, *Quantitative Trading*, Ch 7 Example 7.1, and López de Prado, *AFML*, Ch 9 §9.2.

What the sources do say about the mechanism is unanimous:

- **Grimes, Ch 5, Figure 5.12** — do not hold hoping the market comes back and do not add to average out; the margin call arrives long before the reversal.
- **Grimes, Ch 8** — planned scaling is 20 to 33 percent per step, and adding beyond the maximum intended size is "unacceptable and dangerous", with "the possibility of a catastrophic loss looming around the corner". He frames scaling as discretionary, not mechanical.
- **Minervini, Ch 13** — averaging down is "one of the quickest ways to the poorhouse"; "only losers average losers"; doubling a 5 percent position to 20 percent makes it psychologically harder to cut.

## What the community claims

Treated as claims, not evidence. An MQL5 article on why most grid EAs fail works out that a grid needs roughly 55 units where a martingale needs about 18 times more, and adds "It does not make grids safe." Marketplace listings call a classic grid without a filter or risk manager "a Martingale trap in disguise" that "performs well in backtesting until the first strong trend". TradingView grid strategies carry their own warning about "strong trending markets that break out of your range against your position". OANDA names breakout risk as the failure mode. None of these sources quantifies the tail, which is what this folder adds.

## Limits, stated before anyone else states them

Daily closes only, so intraday gaps and wicks are not modelled — and the gap through several levels at once is precisely the event the stop is meant to catch, so the sample cannot contain the case the article is about. No margin, no funding, FIFO exits, one instrument per grid, three variants rather than a parameter search. The sample ends in a bull market for all four instruments, which flatters every long-only rule and makes the 1.2 percent median, not the buy-and-hold median, the number to trust. The honest reading is that this study bounds the *observed* loss and cannot bound the *possible* one.

## Execution-assumption sensitivity

A follow-up reruns the grid under close, touch/limit and strict one-tick-through OHLC fill assumptions. In 144 matched windows, the daily median is +1.25% under the original close rule and +0.56% under touch/limit; the hourly medians are +0.50% and +0.56%, respectively. The fifth-percentile and worst daily touch windows are −6.31% and −37.18%. These are execution-sensitivity results, not proof of live fill quality or queue priority. See [the full report](execution-assumptions/feasibility_report.md), [the notebook doctrine capture](execution-assumptions/notebook_grid_doctrine_capture.md), and the [reproducible package](execution-assumptions/README.md).

## Files

| path | what it is |
|---|---|
| [article.md](article.md) | the write-up, about 1,200 words, ready for LinkedIn |
| [figures/fig1-grid-years.png](figures/fig1-grid-years.png) | the 144 windows against buy-and-hold |
| [data/per-window.json](data/per-window.json) | every window: instrument, start date, buy-and-hold, grid return, drawdown, levels, trades |
| [records/summary.json](records/summary.json) | pooled statistics per variant and per instrument |
| [records/facts.md](records/facts.md) | the doctrine and community extracts the article cites |
| [scripts/grid_study.py](scripts/grid_study.py) | the simulation: rolling windows, three variants, hard stop |

Reproduce with `python3 scripts/grid_study.py` against the research repo's cached daily bars (`mvr.data.lse_ohlcv`, bare tickers, 2017-01-01 onward).
