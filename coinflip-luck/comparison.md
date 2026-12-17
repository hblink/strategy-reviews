# Two coins, one experiment: the exact port against the plain one

This note reruns the full 200 searches × 500 seeds experiment with `CoinFlip.splitmix64.pine`,
the exact port of the advisor's generator, and sets it beside the plain Lehmer port, the
article's published numbers, and the correction the doctrine in the notebook
"Secrets of the Trading Pros" asks for. It also retracts one sentence of the earlier paper:
the pass-rate gap between the two coins is a difference in their tails, not in the dependence
between their seeds.

## 1. The exact port is the sequence, verified in the engine

Before any comparison, the port has to be the thing being measured. `coinflip_engine_grid.py`
runs `CoinFlip.splitmix64.pine` in the marketview-terminal Pine engine and, for every seed,
recomputes the same trades from the engine's own fills and compares the two t-statistics.

| | Result |
| --- | --- |
| seeds run in the engine | 60 |
| closed trades per seed | 477 |
| bars | 11,465 hourly GC=F |
| max abs difference in t | below 1e-6 |
| seeds matching | 60 of 60 |

So the engine's ledger and the Python replay are the same object, and the 100,000-pass grid can
be run on the replay without weakening the claim. The engine takes about two seconds a seed,
which is why the grid is not 100,000 engine runs.

## 2. The side-by-side table

Same bars (10,656 hourly GC=F bars, 2024-12-17 to 2026-10-28), same rules (a trade every 24
bars, 24-bar hold, both legs at the bar open), same cost (0.08 USD per round trip on 0.01 lot),
same 200 searches of a fresh block of 500 seeds. Only the coin changes.

| | Exact port, SplitMix64 | Plain port, Lehmer | Article (XAUUSD spot) |
| --- | --- | --- | --- |
| per-pass t, mean | -0.02 | -0.02 | -0.13 |
| per-pass t, sd | 1.002 | 1.003 | 0.98 |
| best t per search, min | 2.28 | 2.12 | 2.32 |
| best t per search, median | 2.95 | 2.96 | 2.87 |
| best t per search, max | 4.34 | 4.33 | 3.85 |
| t = 1.96 | 200 of 200, 100.0% (98.1-100.0) | 200 of 200, 100.0% (98.1-100.0) | 200 of 200, 100.0% |
| luck bar 3.53 | 13 of 200, 6.5% (3.8-10.8) | 28 of 200, 14.0% (9.9-19.5) | 9 of 200, 4.5% (2.4-8.3) |
| Bonferroni 3.72 | 8 of 200, 4.0% (2.0-7.7) | 14 of 200, 7.0% (4.2-11.4) | 3 of 200, 1.5% (0.5-4.3) |

![Pass rates against the three bars, with the rate each coin's own tail implies](fig2-compare.png)

The two coins agree on everything except the two bars that matter, where the plain coin passes
about twice as often. Both are far from a strategy: no search of either coin produces a t that a
multiple-testing correction would let through, and the best pass of the whole 100,000 is 4.34,
which is roughly what the maximum of 500 normal draws reaches one time in ten.

## 3. Why the plain coin passes twice as often

The earlier paper said the difference was dependence between seeds. That was wrong, and the
measurement that settles it is the per-pass tail over all 100,000 passes, not the correlation of
direction vectors:

| Threshold | Passes above it (of 100,000) | One-pass probability | Implied pass rate, 500 seeds | Observed |
| --- | --- | --- | --- | --- |
| 3.53, SplitMix64 | 15 | 0.015% | 7.2% | 6.5% |
| 3.53, Lehmer | 30 | 0.030% | 13.9% | 14.0% |
| 3.72, SplitMix64 | 8 | 0.008% | 3.9% | 4.0% |
| 3.72, Lehmer | 15 | 0.015% | 7.2% | 7.0% |

The pass rate of a search is the chance that its best of 500 clears the bar, and that chance is
`1 - (1 - p)^500` where `p` is the coin's own one-pass tail. For each coin the prediction lands
within a fraction of a point of the observation. The plain coin does not pass more often because
its seeds are correlated; it passes more often because its per-pass distribution has a heavier
far tail, by a factor of two at 3.53 and at 3.72.

That is not circular if the tail is estimated out of sample. Splitting the 200 searches in half,
the tail measured on the first 100 predicts the second 100:

| Coin | Bar | Tail from first half | Predicted | Observed, second half |
| --- | --- | --- | --- | --- |
| SplitMix64 | 3.53 | 0.015% | 7.2% | 4.0% (4 of 100) |
| SplitMix64 | 3.72 | 0.008% | 3.9% | 1.0% (1 of 100) |
| Lehmer | 3.53 | 0.030% | 13.9% | 15.0% (15 of 100) |
| Lehmer | 3.72 | 0.015% | 7.2% | 9.0% (9 of 100) |

Every observation sits inside the interval its prediction implies. The tails themselves are close
to normal in shape (skew +0.01, kurtosis 2.9 to 3.0) but not in the fourth decimal: the normal
tail at 3.53 is 0.021%, so the exact port is *lighter* than normal there and the plain port
*heavier*. A grid of 100,000 passes is large enough to resolve that difference, and the maximum
over 500 seeds multiplies it by 500.

The correlation measurements in the earlier paper stand as measurements - the direction vectors
of seeds 500 apart correlate at +0.0247 for Lehmer against +0.0009 for SplitMix64 - and the
effective number of independent trials they imply is 62 against 292. But dependence does not
drive the maximum here: if it did, the plain coin with 62 effective trials would pass *less*
often than the exact coin with 292, and it passes twice as often. The right reading is that
`sqrt(2 ln N)` is a statement about independent trials from a known distribution, and what the
two coins actually differ in is that distribution's tail.

## 4. What the doctrine says, and what it changes

The logic was put to the notebook "Secrets of the Trading Pros" before anything was written, and
its answer moves the bar off the fixed thresholds ([doctrine-notebooklm.json](doctrine-notebooklm.json)):

- The N that enters a multiple-testing correction is the number of **independent** trials, not the
  raw count of backtests run [1].
- The correction the corpus prefers is not a t-statistic adjustment but the **Deflated Sharpe
  Ratio**: the winner's Sharpe is compared with `SR* = sqrt(V[SR_n]) ((1-gamma) Z^-1[1-1/N] +
  gamma Z^-1[1-1/(N e)])`, the expected maximum under the null, with `gamma = 0.5772` and
  `V[SR_n]` the variance of the trials' Sharpe ratios [1, 2]. Bonferroni and
  Benjamini-Hochberg appear as alternatives [1, 3].
- Marcos' Third Law: every trial run on a dataset must be recorded and reported with the winner,
  so the winner can be deflated by the number of trials; qualitative tweaks count as trials too
  [2, 4].

Applying that to these runs: `V[SR_n]` measured across each search's 500 trials, the winner's own
skew and kurtosis, and N = 500:

| | Exact port, SplitMix64 | Plain port, Lehmer |
| --- | --- | --- |
| winner's Sharpe per trade, mean | 0.1425 | 0.1434 |
| deflated hurdle SR*, mean | 0.1452 | 0.1455 |
| median DSR of the winner | 0.456 | 0.459 |
| highest DSR in 200 searches | 0.912 | 0.924 |
| searches with DSR above 0.95 | 0 of 200 | 0 of 200 |

The winner's Sharpe sits *below* the hurdle on average, and no search of either coin survives
deflation. That is the same verdict the fixed bars give, arrived at without a fixed bar, and it
is the one to quote: the bars are a coarse instrument whose nominal level (10.0% at 3.53, 4.9% at
3.72 under independent normal trials) is not a calibrated test level once the trials are
dependent, while the DSR is built from the trials actually run.

Two caveats belong in the record. The DSR here assumes N = 500 independent trials, which
overstates the hurdle if the seeds are dependent, so the DSR values are biased downward - more so
for the plain coin, whose effective trials are 62. And 0.95 is a convention, not a level derived
from these data.

## 5. What this does and does not say about the article

The article reports 3 of 200 at the Bonferroni bar. Under 500 independent normal passes the
chance of clearing 3.72 is 4.9%, so 3 of 200 is at the low edge of what chance delivers; the
exact port gives 4.0% and the plain port 7.0%. What the data support is this: **under both coins
the winner clears 3.72 at roughly the chance rate, four to seven searches in a hundred, and never
survives deflation; the article's 3 of 200 is inside that range and is not evidence that its coin
is more honest than the port's.**

What they do not support is the stronger sentence that was drafted first - that the article's
3 of 200 is a fluke of its generator and its spot data. These runs do not run the article's
generator on its data or this generator on its data, so the two causes cannot be separated; and
the runs show that the generator alone moves the pass rate from 4.0% to 7.0%, which is an argument
against calling generator effects a fluke. An independent model (glm-5.4, through the
OpenRouter-compatible proxy) reviewed the numbers before publication and struck that sentence
along with an earlier explanation of the gap; both corrections are in the text above
([review-glm-5.4.md](review-glm-5.4.md)).

## 6. Reproducing

```bash
python3 coinflip_engine_grid.py --seeds 1-60          # section 1, the engine ledger
python3 coinflip_luck.py --seeds 500 --searches 200              # exact port, out/coinflip-luck.json
python3 coinflip_luck.py --seeds 500 --searches 200 --rng lcg --out out/coinflip-luck-lcg.json
python3 coinflip_compare.py                          # sections 2-4, out/coinflip-compare.json
python3 make_compare_figure.py                       # fig2-compare.png
```

`coinflip_compare.py` re-derives every per-pass t from the same code path as the luck run and
checks that its best-per-search values match the stored JSON to 5e-4. The doctrine answer is
`doctrine-notebooklm.json`, captured from the notebook on 2026-12-17 with its citations.

## References

[1]: https://www.pm-research.com/content/iijpormgmt/40/5/94 "Bailey and Lopez de Prado, The Deflated Sharpe Ratio, Journal of Portfolio Management 40(5), 2014"
[2]: https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086 "Lopez de Prado, Advances in Financial Machine Learning, Wiley, 2018, ch. 11 and ch. 14"
[3]: https://www.pm-research.com/content/iijpormgmt/42/1/13 "Harvey and Liu, Backtesting, Journal of Portfolio Management 42(1), 2015"
[4]: https://www.wiley.com/en-us/Quantitative+Trading-p-9780470284889 "Chan, Quantitative Trading, Wiley, 2009, ch. 3, data-snooping bias"
[5]: https://www.mql5.com/en/code/81034 "CoinFlip EA and LuckBarAudit, Robit Napit, 14 December 2026"
[6]: https://www.mql5.com/en/articles/25662 "How Many Strategies Did You Test? Why the Best Optimization Pass Is Usually Luck"

All four doctrine sources are held as PDFs in the notebook "Secrets of the Trading Pros"
(id a37e3fda-4f93-41f3-a357-b8c2fb794299), where the question in section 4 was asked; the
quotations and the formula above are from that answer, captured with its citations in
[doctrine-notebooklm.json](doctrine-notebooklm.json).
