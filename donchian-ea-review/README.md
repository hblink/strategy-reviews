# donchian-ea-review

Channel Breakout EA (mql5.com/en/code/78886, Bolot Aliev / alikantar, 1 Dec 2026, 153 lines, 7,093 bytes, sha256 7bd02db486543091b66632b24b182d5c03a3a193e765921d6df69b4605e23b0a), ported to Pine v6 for MarketView Terminal and measured.

## What the page claims and what the code does

| Claim | Verdict |
|---|---|
| Signals calculated once per bar on the closed bar; Open prices only and Every tick give the same entries | TRUE. `OnTick` returns unless `iTime(0)` changed; every read is shift 1 or 2 (`iClose(...,1)`, ATR/EMA at 1, `iHighest/iLowest(..., start=2)`) |
| Stop moves to break-even after +R in profit, R = the initial stop distance | FALSE as written. Line 115 recomputes `risk = InpStopATR * atr` from the latest closed bar's ATR every bar; the threshold drifts with volatility |
| ATR trailing stop follows the bar close and only moves in the trade's favour | TRUE (`MathMax`/`MathMin`) |
| Example: XAUUSD H1 Jan 2024 - Oct 2026, 0.5% risk: 428 trades, PF 1.40, max DD 7.8% | Not reproducible exactly: XAUUSD not in the feed, H1 history is 2 years. GC=F (gold proxy) 1H, 18 Dec 2024 - 18 Dec 2026: 286 trades, PF 1.32, +28.5%, max DD 9.8% |

## Files

- `src/ChannelBreakoutEA.mq5` — the downloaded source; `src/provenance.json` — quotes + code readings
- `pine/channel-breakout.pine` — the port. Two modes: `As written (live ATR)` and `As described (initial stop distance)`
- `scripts/run-record.mjs` — runs the port on the terminal's own data through the native broker; writes `record-raw.json`, `data/*.json`
- `scripts/crosscheck.py` — independent Python model of the EA; compares trade by trade against the Pine ledger (`scripts/xc_*.json`)
- `scripts/build_record.py` — builds `record.json` + `record-table.md`
- `scripts/make_figures.mjs` — the three figures via the terminal's renderers
- `probe/` — engine behaviour probes (loss= vs stop= timing, tick rounding)
- `doctrine/` — the three questions to the notebook "Secrets of the Trading Pros" (a37e3fda-4f93-41f3-a357-b8c2fb794299)
- `record.json`, `record-table.md`, `figures/`, `draft-article.md`, `plan.json`

## Results (as written, default inputs, 0.5% risk, no commission)

| Dataset | Trades | Win % | PF | Return % | Max DD % | Cross-check |
|---|---|---|---|---|---|---|
| GC=F 1H 2y (11,496 bars) | 286 | 30.1 | 1.32 | 28.5 | 9.8 | 286/286 |
| GC=F 1D 10y (2,516) | 62 | 37.1 | 2.19 | 21.6 | 5.3 | 62/62 |
| NQ=F 1H 2y (11,472) | 322 | 28.3 | 1.00 | 3.1 | 12.7 | 322/322 |
| SPY 1D 10y (2,514) | 74 | 33.8 | 1.37 | 6.9 | 4.3 | 74/74 |
| BTC-USD 1H 2y (17,332) | 494 | 25.9 | 1.37 | 66.2 | 10.8 | 494/494 |
| EURUSD=X 1H 2y (12,350) | 364 | 23.6 | 0.83 | -16.9 | 22.2 | 362/364 |

The "as described" mode differs by at most a handful of trades (GC=F 1H 285 trades / PF 1.33 / DD 9.3%; see record.json).

Buy and hold GC=F over the same 1H window: +40.8% (max DD 37.9%).

## Cross-check

The Python model is written from the MQL5 source: Wilder ATR, EMA, channel, next-open fill, tick-rounded stop, break-even, trail, risk sizing. It reproduces the Pine ledger trade for trade on five datasets and on 362 of 364 EURUSD trades (two boundary cases at a four-decimal tick).

## Doctrine (notebook)

- Q1: no source describes an N-bar Donchian breakout or defines the channel. Minervini mentions Donchian as the pioneer of managed futures trend following but describes a 5/20 moving-average cross; Chan lists the Donchian Channel only as one of seven ML features on GLD/GDX.
- Q2: Minervini (ch.13 p.308) moves a stop to break-even at three times the risk; ch.12 p.296 at a multiple of the initial stop. No source mentions ATR or ATR trailing stops; volatility-scaled stops in the corpus use EWMA standard deviation (Lopez de Prado ch.3 sec.3.3) or a multiple of standard deviation (Bailey et al. sec.6).
- Q3: Chan ch.3 pp.69-71: 681 observations (2.71y) for 95% confidence that a true Sharpe > 0 at backtest Sharpe 1.0, 2,739 (10.87y) for true Sharpe >= 1 at 1.5, no more than five parameters. Lopez de Prado ch.14: PSR > 0.95 and regime coverage (sec.14.3 p.196); ch.11 sec.11.2 on multiple testing.

## Re-run

```
node scripts/run-record.mjs          # rewrites record-raw.json + data/
python3 scripts/crosscheck.py data/GC_F_1h.json data/GC_F_1h_ledger_as-written.json --mintick 0.01
python3 scripts/build_record.py
node scripts/make_figures.mjs
```
