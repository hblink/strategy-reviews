# CoinFlip: a luck-only expert advisor, ported and rerun

CoinFlipEA is a MetaTrader 5 expert advisor with no edge by construction: one seeded coin
flip per bar, hold for a fixed number of bars, and an optimisation over the seed. Its author
publishes the experiment it exists for - 200 searches of 500 seeds, and the count of searches
whose best pass clears the textbook t, the luck bar and a Bonferroni bar [1]. This folder is
the Pine v6 port for MarketView Terminal, the bar-for-bar parity check against the MQL5
sequence, and a rerun of the experiment on hourly gold bars.

Read [paper.md](paper.md). This page is the index and the receipts.

## What the study found

1. **The port is exact.** `CoinFlip.splitmix64.pine` reproduces the advisor's SplitMix64
   sequence draw for draw: 477 closed trades, seeds 1, 2 and 7, no differences against the
   reference model. Pine has no bitwise operators, so the 64-bit word is carried as 16-bit
   limbs and XOR is a 32-step bit loop.
2. **The deliverable is readable.** `CoinFlip.pine` replaces the hash with a Lehmer
   generator, 48271 * state mod 2^31-1, which is exact in float64 and five lines long. It
   reproduces its own sequence, not MT5's.
3. **The experiment reproduces.** Every one of 200 searches of 500 luck-only passes clears
   t = 1.96; the luck bar sqrt(2 ln 500) = 3.53 lets 6.5% through (article: 4.5%); the
   Bonferroni bar 3.72 lets 4.0% through (article: 1.5%).
4. **The coin is not innocent.** The same experiment with the plain Lehmer coin passes the
   luck bar 14.0% of the time instead of 6.5%. The cause is the far tail of the per-pass
   distribution, not the dependence between seeds: 30 of the plain coin's 100,000 passes clear
   3.53 against 15 of the exact coin's, and 1 - (1 - p)^500 predicts 13.9% against 7.2%. A tail
   estimated on the first 100 searches predicts the pass rate of the second 100 for both coins.
   Use the exact port when the pass rate is the number you want.
5. **The doctrine rejects both coins.** With the Deflated Sharpe Ratio, N = 500, V[SR_n]
   measured across each search's trials and the winner's own skew and kurtosis, no search of
   either coin survives deflation: 0 of 200 above 0.95, the highest 0.912. The winner's Sharpe
   (0.1425) sits below the deflated hurdle (0.1452) on average. See [comparison.md](comparison.md).
6. **A spread makes the verdict more conservative, not less.** The rerun charges the commission
   and no spread. Adding a spread and rerunning the same 200 searches of 500 passes at five
   costs: the textbook bar stays at 200 of 200 everywhere, the luck bar falls 6.5% to 3.0% and
   the Bonferroni bar 4.0% to 1.5% as the cost goes from 0.08 to 1.08 USD per round trip, and
   the highest Deflated Sharpe Ratio falls 0.912 to 0.839 against a 0.95 bar. The caveat is
   measured and retired. See [paper.md](paper.md) section 6.
7. **The native engine cannot be read for its fills.** The MetaTrader 5 build the advisor ran
   on (5.0.0.6390) is three binaries - terminal, compiler, tester agent - with the compiler
   emitting EX5 only and the standard library shipped as source. Nothing in the static evidence
   set decodes the tester's strings, so the article's reported tester settings are unverified in
   both directions, and the port's fidelity claim stays the narrow one: same direction, same
   bar. See [mt5-engine.md](mt5-engine.md).

## Files

| File | What it is |
| --- | --- |
| [paper.md](paper.md) | the write-up |
| [CoinFlip.pine](CoinFlip.pine) | the delivered port: plain Lehmer coin, complete, runs as-is |
| [CoinFlip.splitmix64.pine](CoinFlip.splitmix64.pine) | the exact port: 16-bit limbs and a bit-loop XOR, reproduces MT5's sequence |
| [coinflip_reference.py](coinflip_reference.py) | the advisor's arithmetic on Python integers, plus the Lehmer twin |
| [coinflip_parity.py](coinflip_parity.py) | runs both ports in the engine and compares every trade direction |
| [run_coinflip.mjs](run_coinflip.mjs) | the headless harness: `evaluatePine` with `inputs` and `allowStrategy` |
| [coinflip_luck.py](coinflip_luck.py) | the 100,000-pass experiment, both coins, Wilson intervals |
| [coinflip-parity.json](coinflip-parity.json) | the parity table, seeds 1/2/7 |
| [coinflip-luck.json](coinflip-luck.json) | the rerun with the advisor's coin |
| [coinflip-luck-lcg.json](coinflip-luck-lcg.json) | the rerun with the plain coin |
| [fig1-luck.png](fig1-luck.png) | best pass per search against the three rules, and the pass rates |
| [make_coinflip_figures.py](make_coinflip_figures.py) | builds the figure |
| [comparison.md](comparison.md) | the exact port against the plain one: full table, tail arithmetic, Deflated Sharpe |
| [coinflip_compare.py](coinflip_compare.py) | the comparison, the holdout test and the DSR check, writes `coinflip-compare.json` |
| [coinflip_engine_grid.py](coinflip_engine_grid.py) | runs the exact port in the engine seed by seed against the replay of its own fills |
| [engine-grid.json](engine-grid.json) | 60 seeds, 477 trades each, engine t equal to the replay's to 1e-6 |
| [coinflip-compare.json](coinflip-compare.json) | both grids, nominal rates, effective trials, holdout, DSR |
| [coinflip-diagnostics.json](coinflip-diagnostics.json) | per-pass tail counts, skew, kurtosis, seed-order autocorrelation |
| [fig2-compare.png](fig2-compare.png) | pass rates against the bars, with the rate each coin's own tail implies |
| [doctrine-notebooklm.json](doctrine-notebooklm.json) | the question put to the notebook and its cited answer |
| [coinflip_costs.py](coinflip_costs.py) | the same experiment at five costs, 0.08 to 1.08 USD per round trip, with the Deflated Sharpe per search |
| [coinflip-costs.json](coinflip-costs.json) | the cost sweep: pass rates, per-pass t, winner's Sharpe, DSR at each cost |
| [fig3-costs.png](fig3-costs.png) | pass rates and the highest DSR against the cost |
| [make_cost_figure.py](make_cost_figure.py) | builds the figure |
| [mt5-engine.md](mt5-engine.md) | the MetaTrader 5 build behind the advisor: what the evidence set shows, and what it does not |
| [review-glm-5.4.md](review-glm-5.4.md) | the independent consistency review that removed two claims |
| [review-mt5-engine.md](review-mt5-engine.md) | the model read of the engine comparison, verbatim, with its two errors marked |
| [bars-gold-1h.json.gz](bars-gold-1h.json.gz) | 11,465 hourly GC=F bars, 2024-12-17 to 2026-10-28 |
| [provenance.json](provenance.json) | SHA-256 of every file, engine commit, PineTS version, sources |

## Recomputing

```bash
python3 coinflip_reference.py 1 11465 24 --json out/ref.json
node run_coinflip.mjs CoinFlip.splitmix64.pine bars-gold-1h.json 1 24 out/pine.json
python3 coinflip_parity.py --seeds 1,2,7
python3 coinflip_luck.py --seeds 500 --searches 200
python3 coinflip_luck.py --seeds 500 --searches 200 --rng lcg
python3 make_coinflip_figures.py
python3 coinflip_engine_grid.py --seeds 1-60
python3 coinflip_compare.py
python3 make_compare_figure.py
python3 coinflip_costs.py --costs 0.08,0.28,0.38,0.58,1.08
python3 make_cost_figure.py
```

`run_coinflip.mjs` imports `evaluatePine` from a marketview-terminal checkout at commit
`434ae82` or later; the path is at the top of the file. The two rules the audit applies are
the luck bar sqrt(2 ln N) and the Bonferroni one-sided 5% quantile, both computed in
`coinflip_luck.py`.

## What this does not claim

It does not claim the port reproduces the article's numbers exactly: the instrument is gold
futures rather than spot XAUUSD, the window starts eleven months later, and no spread term is
modelled. It does not claim `CoinFlip.pine` reproduces MT5's sequence - it does not, by
design, and section 5 of the paper measures what that costs.

It does not claim the Deflated Sharpe Ratio in [comparison.md](comparison.md) is exact under
dependence: it assumes N = 500 independent trials, which overstates the hurdle for both coins,
more so for the plain one, whose effective trials are 62 by direction correlation. The verdict
(0 of 200) has room for that bias; the reported DSR values are conservative.
