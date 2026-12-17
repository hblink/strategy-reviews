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
   luck bar 14.0% of the time instead of 6.5%. The per-pass tails are the same; the
   dependence between seeds is not: direction vectors of two seeds correlate +0.0247 at a
   distance of 500 for Lehmer against +0.0009 for SplitMix64. A search of 500 Lehmer seeds is
   not 500 independent coins, so use the exact port when the pass rate is the number you want.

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
