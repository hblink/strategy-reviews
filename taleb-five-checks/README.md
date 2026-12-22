# taleb-five-checks

The five risk questions that circulate from the 2021 Nassim Taleb × Stephen Wolfram conversation, answered on ten years of daily bars rather than repeated as advice. Source: *A conversation between Nassim Nicholas Taleb and Stephen Wolfram*, Wolfram Summer School, recorded 30 July 2021, 3 h 31 min ([youtube.com/watch?v=_8j1XZ0N_wE](https://www.youtube.com/watch?v=_8j1XZ0N_wE)).

This is the first folder here that reviews a talk instead of a script. There is no Pine to port and no author's claim to falsify; the claims belong to a lecture, and the measurement is of the market behaviour each claim is about. The lecture itself is not redistributed. `records/segments.json` holds the concepts extracted from the full transcript with their estimated timestamps, and `records/attribution.json` holds the second-model check of every attribution in the article against the transcript text.

## The five checks and what each measured

| Check | The lecture's claim | What the bars say |
|---|---|---|
| Size | a bet can have good odds and still ruin you if every bet is big enough | 119 of 10,000 resampled lives of a short-vol ETP closed at 100% of capital per day; 0 closed at 50%, 25% or 10%. The mean outcome was *better* at full size (1.12× against 1.01×) |
| Worst day | do not cross a river four feet deep on average | SPY 2016-26: average day +0.054%, worst day −10.94% (16 Mar 2020), 34 days under −3%, max drawdown −34.1%. The same worst day three times worse is −32.8% |
| Crash bet | many strategies collect small premiums and take one account-ending loss | SVXY gained 49.5% over 281 days, then fell 82.96% from the 5 Feb 2018 close to the next. Still 79.9% below its peak; daily skew −9.2, kurtosis 221 |
| Age | simple mispricings last a year or two, not decades | the best of 1,102 moving-average pairs in 2017-20 sat at the 2nd percentile of the same 1,102 in 2021-23, then the 90th in 2024-26. The rank is a property of the window |
| Search | spurious patterns grow with the square of what you test | rank correlation between halves 0.22 on 1,102 pairs; a study whose true p is 0.12 publishes under 0.05 in 34.6% of 20,000 replications |

Two of the five hold up as stated. The size and worst-day checks are arithmetic once you write them down. The crash-bet check is a description of a payoff, not a test, and it is the one that names the 2018 product and the 1998 fund. The age check is the one that failed: nothing in these ten years was old enough to have an age, and the ranking that the check asks you to trust moves with the window. The search check survives, but the number is smaller than the lecture's 53%.

## Results

Ruin simulation: SVXY's own daily returns, resampled with replacement, 10,000 paths of 250 bets, seed 20211207, no costs, a life closed below 10% of its starting stake.

| Capital at risk per day | Lives closed | Median | 5th pct | Worst |
|---|---|---|---|---|
| 100% | 119 | 1.077× | 0.186× | 0.003× |
| 50% | 0 | 1.064× | 0.618× | 0.212× |
| 25% | 0 | 1.036× | 0.807× | 0.476× |
| 10% | 0 | 1.017× | 0.927× | 0.766× |
| 5% | 0 | 1.009× | 0.964× | 0.880× |
| 2% | 0 | 1.003× | 0.985× | 0.951× |

The same test on SPY closes no lives at any size, because the index never lost 90% in a session on these bars. The generator decides what the sizing rule can save you from.

| Window | Best pair of 1,102 | Sharpe there | Rank in the other two windows |
|---|---|---|---|
| 2017-2020 | 15/75 | 0.97 | 2nd pct (2021-23), 90th (2024-26) |
| 2021-2023 | 21/190 | 0.82 | 27th (2017-20), 56th (2024-26) |
| 2024-2026 | 3/85 | 1.24 | 91st (2017-20), 42nd (2021-23) |

The plain 50/200 rule: Sharpe 0.25, 0.26, 0.29 across the three windows, in the market 65%, 44% and 66% of the time, against buy-and-hold 0.73, 0.57, 0.99.

Replication arithmetic: a two-sample test whose true p is 0.12, 20,000 replications per sample size. Published p below 0.05 in 35.4% of runs at n = 20, 34.4% at 40, 34.6% at 60 and 34.3% at 120; below 0.01 in 16.9%, 15.9%, 16.1% and 15.8%. The share is a property of the test, not of the sample size, once the effect is rescaled to hold the true p fixed.

## Files

- `article.md` — the write-up, with the three figures inline
- `lecture-concepts.md` — the concept map: what the talk actually argues, with timestamps, and the two corrections to the circulating summary
- `scripts/simulate.py` — the ruin simulation; writes `records/sim.json` (one seed, so the chart and the prose cannot disagree)
- `scripts/analysis.py` — the index, the product and the search grid; writes `records/record.json` and `records/grid.json`
- `scripts/rotation.py` — best pair per window and its rank elsewhere; writes `records/rotation.json`
- `scripts/figs.mjs` — figure 1 through MarketView Terminal's chart renderer
- `scripts/fig_fan.mjs` — figure 2 through the terminal's raster primitives, because the chart renderer gives every series a legend line and ten thousand lives will not fit
- `scripts/fig3.py` — figure 3 in the marketview-research house palette
- `scripts/verify.py` — reads every number back out of the records and fails if the article and the record disagree
- `scripts/or_extract.py`, `scripts/attribute_check.py` — transcript extraction and attribution check on an OpenRouter free-model chain; both need `records/lecture.md`, which is not shipped
- `data/SPY.json`, `data/SVXY.json` — the terminal's daily bars, 2,512 each, 22 Dec 2016 to 21 Dec 2026
- `figures/fig1-svxy.png`, `figures/fig2-fan.png`, `figures/fig3-search.png`

## Re-run

```
python3 scripts/simulate.py      # records/sim.json
python3 scripts/analysis.py      # records/record.json, records/grid.json
python3 scripts/rotation.py      # records/rotation.json
node scripts/figs.mjs            # figures/fig1-svxy.png
node scripts/fig_fan.mjs         # figures/fig2-fan.png
python3 scripts/fig3.py          # figures/fig3-search.png
python3 scripts/verify.py        # every claim in article.md against the records
```

`verify.py` is the gate: it re-reads each quoted figure from the records and exits non-zero on a mismatch. It passed on the run that produced this folder.

## What this does not show

The resampling gives the February 2018 day the same chance as any other day, which understates a real crisis where bad days cluster; the ruin count at full size is therefore a floor, not an estimate. Costs, borrow and taxes are zero. The 250-bet horizon is one year of trading, not a career. The search grid is 1,102 parameter pairs of a single rule family on a single index, so its 0.22 rank correlation describes trend-following on SPY and not strategy search in general.

## Provenance

Daily bars come from MarketView Terminal's own market-data path (`server/market-data.mjs`, Yahoo daily, ten-year ceiling), dumped by the skill's `terminal_bars.mjs`. Figures 1 and 2 are drawn with the terminal's renderer and raster library; figure 3 uses the palette and canvas settings of `marketview-research`'s `mvr/desk/charts.py`. Lecture concepts were extracted from the full transcript in 16 segments through `@preset/free-models` (served throughout by `nvidia/nemotron-3.5-super-vl:free`, hidden reasoning disabled, which was the difference between 0 of 16 segments parsed and 16 of 16), then each of the ten attributions in the article was re-checked against the transcript by a second pass of the same chain; nine were confirmed with an exact supporting phrase and the tenth, the Kelly passage, was confirmed by hand from the transcript text.
