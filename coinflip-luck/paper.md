# A coin-flip expert advisor, ported to Pine and run against its own claim

CoinFlipEA ships an expert advisor with no edge by construction: one seeded coin flip per
bar, hold for a fixed number of bars, and an optimisation over the seed. Its author, Robit
Napit, publishes the experiment it exists for - 200 searches of 500 seeds on XAUUSD H1, and
the count of searches whose best pass clears three decision rules [1]. This is the port to
Pine v6 for MarketView Terminal, the parity check against the MQL5 sequence, and a rerun of
the experiment on bars we hold.

## 1. The claim

The advisor's own example reports, over 100,000 luck-only passes on XAUUSD H1 (1 January
2024 to 28 October 2026, open prices only, 0.01 lot, symbol spread, 0.08 USD commission per
round trip):

| Rule | Threshold | Searches that passed |
| --- | --- | --- |
| textbook t = 1.96 | 1.96 | 200 of 200, 100.0% (95% interval 98.1-100.0) |
| luck bar sqrt(2 ln N) | 3.53 | 9 of 200, 4.5% (2.4-8.3) |
| Bonferroni one-sided 5% | 3.72 | 3 of 200, 1.5% (0.5-4.3) |

with the best t of a search running from 2.32 to 3.85, median 2.87, and the per-pass t
distributed around -0.13 with a standard deviation of 0.98.

The point of the numbers is that the first rule is worthless as a filter - every search of
500 coins produces at least one "significant" pass - while the luck bar and the Bonferroni
correction, which price the search itself, cut the pass rate to a few percent.

## 2. What the port had to solve

Three things in the advisor do not exist in Pine.

**Bitwise arithmetic.** The sequence is SplitMix64 on a 64-bit word: XOR with a right shift,
multiply by a 64-bit constant, twice, then a final XOR. Pine has no bitwise operators and its
numbers are float64, so a 64-bit word has to be carried as two 32-bit halves and every
operation rebuilt: multiplication on 16-bit limbs (all intermediate products stay below
2^34, so float64 is exact), shifts as division and remainder, and XOR as a 32-step bit loop.
That version is `CoinFlip.splitmix64.pine`. It is correct, and it is unreadable.

**The state advance.** The first attempt got this wrong, and the way it got it wrong is worth
recording. `NextRand()` in MQL5 is:

```
g_state += 0x9E3779B97F4A7C15;
return Mix64(g_state);
```

The mixed word is an *output*; the state that advances is the raw counter. The first port
wrote the mixed word back into the state, which agrees on the first draw and diverges on the
third. Draw k is `mix64(mix64(seed) + k * gamma)`, and that is what the port computes now.
The reference model in `coinflip_reference.py` implements the advisor's arithmetic directly
on Python integers, so this distinction is checkable rather than arguable.

**The broker.** The advisor opens with `CTrade`, holds one position, closes it and reopens on
the same bar; it also writes each optimisation pass to a CSV and computes a custom tester
criterion from the deal history. In Pine the position becomes `strategy.entry`/`strategy.close`
with `process_orders_on_close=false`, so the decision made on a bar fills at the next bar's
open, which is when the advisor acts; the close and the reopen land on the same bar, as they
do in MQL5. The CSV writing and the tester criterion are gone - that work belongs to the
harness, not to the strategy, and it is done in Python here.

## 3. The plain coin, and why it matters

The delivered file, `CoinFlip.pine`, replaces the hash with a plain equivalent: a Lehmer
generator, `48271 * state mod 2^31-1`, whose product stays below 2^53 and is therefore exact
in float64, with the top bit of the 31-bit state deciding the direction. Neighbouring seeds
are spread 16,807 steps apart on the cycle before the first draw.

That makes the file readable and keeps it reproducible, but it does not reproduce the
advisor's sequence, so a given seed trades differently. The experiment does not care which
coin produced the flips - it only needs many unrelated coins. It turns out the choice is not
quite innocent, and section 5 measures that.

## 4. Parity

`coinflip_parity.py` runs each port in the MarketView Terminal engine on 11,465 hourly gold
bars (GC=F, 2024-12-17 to 2026-10-28) and compares the direction of every closed trade with
the reference model for the same seed. Both ports, seeds 1, 2 and 7, 477 trades each:

| Seed | Port | Trades compared | Result |
| --- | --- | --- | --- |
| 1 | SplitMix64 | 477 | match |
| 1 | Lehmer | 477 | match |
| 2 | SplitMix64 | 477 | match |
| 2 | Lehmer | 477 | match |
| 7 | SplitMix64 | 477 | match |
| 7 | Lehmer | 477 | match |

The exact port also matches MT5's own sequence, so seed 1 here and seed 1 in the terminal
trade the same direction at the same bar. The reference produces 478 entries and the engine
477, because the last entry has no exit inside the window and stays open; the comparison is
over the closed prefix and the JSON says so.

## 5. The experiment, rerun

`coinflip_luck.py` replays the advisor over the same bars, 200 searches of 500 seeds, 100,000
passes, entries at bars 0, 24, 48, ... at the bar open, one dollar per dollar of gold per
0.01 lot, 0.08 USD per round trip.

![The best pass of each search, and the three rules](fig1-luck.png)

| | Article (XAUUSD spot) | Rerun (GC=F futures) |
| --- | --- | --- |
| bars | 2024-01 to 2026-10 | 2024-12-17 to 2026-10-28, 10,656 |
| trades per pass | not stated | 443 |
| per-pass t | mean -0.13, sd 0.98 | mean -0.02, sd 1.00 |
| best t per search | 2.32 / 2.87 / 3.85 | 2.28 / 2.95 / 4.34 |
| t = 1.96 | 200 of 200, 100.0% | 200 of 200, 100.0% (98.1-100.0) |
| luck bar 3.53 | 9 of 200, 4.5% (2.4-8.3) | 13 of 200, 6.5% (3.8-10.8) |
| Bonferroni 3.72 | 3 of 200, 1.5% (0.5-4.3) | 8 of 200, 4.0% (2.0-7.7) |

The headline reproduces: every search of 500 luck-only passes clears 1.96, the luck bar lets
a few percent through, and the Bonferroni correction fewer still. The residual difference is
what a different instrument, a shorter window and a different cost model should produce; the
intervals for the luck bar do not overlap, the intervals for Bonferroni do. Section 6 puts a
number on the spread term that this section leaves out.

The same experiment with the plain Lehmer coin gives a different and less comfortable answer:

| Rule | SplitMix64 (the advisor's coin) | Lehmer (the plain port's coin) |
| --- | --- | --- |
| t = 1.96 | 200 of 200, 100.0% | 200 of 200, 100.0% |
| luck bar 3.53 | 13 of 200, 6.5% (3.8-10.8) | 28 of 200, 14.0% (9.9-19.5) |
| Bonferroni 3.72 | 8 of 200, 4.0% (2.0-7.7) | 14 of 200, 7.0% (4.2-11.4) |

Twice the pass rate, on the same bars and the same cost. The cause is the far tail of the
per-pass distribution, not dependence between seeds: over all 100,000 passes, 30 of the plain
coin's clear 3.53 against 15 of the exact coin's (0.030% against 0.015% one-pass, where the
normal tail is 0.021%), and `1 - (1 - p)^500` then predicts 13.9% against 7.2%, which is what
the two grids show. The correlation between seeds is real - the direction vectors of seeds 500
apart correlate at +0.0247 for Lehmer against +0.0009 for SplitMix64, an effective 62 trials
against 292 - but it points the other way, since fewer independent trials should mean fewer
passes, and the plain coin passes more. [comparison.md](comparison.md) works this through with
an out-of-sample tail estimate and a deflated-Sharpe check, and corrects an earlier version of
this paragraph that blamed dependence.

That is a finding about the port, not about the advisor: **use the exact port when the
number matters.** `CoinFlip.pine` is the readable file; `CoinFlip.splitmix64.pine` is the
faithful one, and it is the one whose pass rates reproduce the article. The rerun of the full
grid with the exact port, the side-by-side table, and the Deflated Sharpe check are in
[comparison.md](comparison.md).

## 6. Cost, and what a spread does

The rerun charges 0.08 USD per round trip, which is the article's commission and nothing else.
The article's tester also carried the symbol's spread, so "no spread term" has been a live
caveat on this study since it was written. `coinflip_costs.py` measures the caveat instead of
repeating it: the same bars, the same coin, the same 200 searches of 500 passes, one number
changed. 0.01 lot of gold is one troy ounce, so a dollar of cost per round trip is a dollar
per ounce crossed - 0.20 to 0.35 is an ordinary spot XAUUSD spread, 1.00 is a news print.

![Pass rates and the deflated Sharpe against the cost](fig3-costs.png)

| cost, USD per round trip | what it is | t = 1.96 | luck bar 3.53 | Bonferroni 3.72 | per-pass t mean | best t, median | winner's Sharpe, median | highest DSR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.08 | commission only, this study's model | 200 of 200, 100.0% | 13, 6.5% | 8, 4.0% | -0.02 | 2.95 | 0.1402 | 0.912 |
| 0.28 | commission + 0.20 spread | 200, 100.0% | 12, 6.0% | 7, 3.5% | -0.08 | 2.89 | 0.1373 | 0.900 |
| 0.38 | commission + 0.30 spread | 200, 100.0% | 9, 4.5% | 6, 3.0% | -0.11 | 2.86 | 0.1359 | 0.893 |
| 0.58 | commission + 0.50 spread | 200, 100.0% | 8, 4.0% | 6, 3.0% | -0.17 | 2.80 | 0.1330 | 0.879 |
| 1.08 | commission + 1.00 spread, a news print | 200, 100.0% | 6, 3.0% | 3, 1.5% | -0.32 | 2.65 | 0.1258 | 0.839 |

Every rule moves the same way, and the mechanism is arithmetic rather than market behaviour: a
constant cost subtracts the same amount from every pass, so the dispersion of the per-pass P&L
does not move at all (its standard deviation is 1.002 in t units in every row) and only the
mean shifts, by cost times sqrt(443) over the P&L's own standard deviation. One ounce of gold
moves about 70 USD over the 24-hour hold, so a dollar of cost per round trip costs 0.30 of t,
which is exactly the column above: -0.02 at the commission, -0.32 at a news print.

What that settles. The headline survives a spread four times ordinary - the textbook bar is
still cleared by all 200 searches at every cost, because the best of 500 luck-only passes sits
around t = 2.6 to 3.0 and the bar is 1.96. The two honest bars get harder, not easier, so the
study's verdict was already the conservative one, and the caveat can be retired: cost cannot
manufacture the pass rates, only suppress them. Profitability moves the other way and is now
quantified: the best winner's Sharpe falls from 0.206 to 0.192 while the deflated hurdle stays
at 0.145, so cost widens a gap the doctrine had already closed against the advisor.

One coincidence worth naming without claiming it. The rerun's 6.5% and 4.0% against the
article's 4.5% and 1.5% is the size of the cost term: at a 0.5 to 1.0 USD spread the rerun
prints the article's own rates. That does not establish what the article's tester charged - the
instrument and window differ too, and [mt5-engine.md](mt5-engine.md) shows why the tester's
settings cannot be read out of the shipped binary - but it means the residual difference is the
size of a cost, not a mystery.

Not modelled, in either row: slippage beyond the quoted spread, and the swap or financing on a
position held overnight. For a 24-hour hold the swap is the next term, and it is a broker
schedule, not a number this study can pick.

## 7. What the conversion cost

| Advisor | Port | Cost |
| --- | --- | --- |
| SplitMix64 on 64-bit words | 16-bit limbs, 32-step XOR loop | ~60 lines, exact, slow to read |
| `CTrade`, position bookkeeping | `strategy.entry` / `strategy.close` | one position, no per-leg stops: fine here, fatal for a basket EA |
| `OnTester`, CSV per pass, `LuckBarAudit.mq5` | Python replay and Wilson intervals | the whole audit moved out of the terminal |
| volume limits, margin check | `strategy` qty and capital | not modelled; the advisor's lot sizing is a broker question |

Nothing in this advisor needed the parts of MQL5 that Pine cannot express - no deal history
inside the trading logic, no terminal globals, no timers, no DLLs. That is why the port is
exact where the ZoneRecovery and Tokyo-fix conversions in the [MQL5 study](../mql5-to-pine/)
were not: this program is a state machine over bars, and Pine is a state machine over bars.

## 8. Reproducing

```bash
python3 coinflip_reference.py 1 11465 24 --json out/ref.json     # the advisor's sequence
node run_coinflip.mjs CoinFlip.splitmix64.pine data/gold-1h.json 1 24 out/pine.json
python3 coinflip_parity.py --seeds 1,2,7                          # the table in section 4
python3 coinflip_luck.py --seeds 500 --searches 200               # the table in section 5
python3 coinflip_luck.py --seeds 500 --searches 200 --rng lcg     # the plain coin
python3 coinflip_costs.py                                        # the cost sweep in section 6
python3 make_coinflip_figures.py
python3 make_cost_figure.py
```

The bars are `bars-gold-1h.json.gz`, 11,465 hourly GC=F bars from Yahoo Finance, trimmed to
2026-10-28 to match the article's window. Gold futures are not spot XAUUSD: the contract
trades on a session calendar with gaps and carries no spread, which is the largest single
difference between the two runs.

## References

[1]: https://www.mql5.com/en/code/81034 "CoinFlip EA and LuckBarAudit, Robit Napit, 14 December 2026"
[2]: https://www.mql5.com/en/articles/25662 "How Many Strategies Did You Test? Why the Best Optimization Pass Is Usually Luck"
[3]: https://www.mql5.com/en/code/81033 "TestLedger: luck bar for optimization results and a ledger of every idea tested"
[4]: https://www.tradingview.com/pine-script-docs/ "Pine Script v6 reference"
