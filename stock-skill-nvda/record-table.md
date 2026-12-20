# stock-skill on NVDA.US, measured

Run: `kline-structure-chart 6.1.0`, installed at `/home/ubuntu/.local/share/stock-skill`, analysed
through `--input` with 760 adjusted daily bars (2023-12-08..2026-12-18) because the sandbox cannot reach
Yahoo. All figures as of the 2026-12-18 close, last close 141.77.

## What the skill produced

| Field | Value |
| --- | --- |
| Verdict | NEUTRAL_HOLD_WAIT (观望等待突破信号) |
| Rule score | 39.1 / 100, explicitly not a probability |
| Risk veto | true: no benchmark series, breakout volume RVOL 1.10 < 1.15 |
| Regime | HIGH_VOLATILITY_CHAOS, score 22.9, ADX14 43.98, BBW percentile 86.67, HV20/60 1.48 |
| Entry zone | 137.92 – 145.07 |
| Stop | 126.91 (1.52 ATR, 10.3% below the zone mid) |
| TP1 / TP2 | 160.75 / 169.56 (2.01 ATR to TP1), R:R 1.32 |
| Break-even ratchet | trigger 154.62, stop moved to 142.66 |
| Time barrier | 15 bars |
| 15-day 50% band | 124.98 – 158.56 |
| 15-day 80% band | 103.78 – 179.76 |
| Calibration | 631 samples, 42 independent, 50% band covered 49.9%, 80% band 79.6% |
| Backtest | 0 fills, buy-and-hold -12.58%, rule-score IC 0.011 over 301 decision days |

## Level fidelity: 17 of 17 named levels reproduce exactly

Each level the skill names carries a date. Recomputed from the same bars, picking the extreme the
label names (a "前低" used as resistance is a low, not a high), every one matches to 0.00%.

| Side | Label | Price | Bar | Diff |
| --- | --- | --- | --- | --- |
| support | 前低 11-25 | 141.17 | 2026-11-25 low | 0.00% |
| support | 前高 12-10 | 134.71 | 2026-12-10 high | 0.00% |
| support | 缺口上沿 12-17 | 128.02 | 2026-12-17 | 0.00% |
| support | 前低 11-20 | 124.50 | 2026-11-20 low | 0.00% |
| support | 前低 12-09 | 122.99 | 2026-12-09 low | 0.00% |
| support | 近120日最低 12-15 | 117.05 | 2026-12-15 low | 0.00% |
| resistance | 近期高点 12-18 | 141.96 | 2026-12-18 high | 0.00% |
| resistance | 前低 11-12 | 148.80 | 2026-11-12 low | 0.00% |
| resistance | 前高 12-01 | 160.75 | 2026-12-01 high | 0.00% |
| resistance | 前高 11-13 | 171.49 | 2026-11-13 high | 0.00% |
| resistance | 缺口下沿 11-09 | 183.10 | 2026-11-10 high | 0.00%, one session later than the label |
| resistance | 前低 07-29 | 188.78 | 2026-07-29 low | 0.00% |
| resistance | 前低 08-26 | 203.49 | 2026-08-26 low | 0.00% |
| resistance | 前高 07-22 | 214.49 | 2026-07-22 high | 0.00% |
| resistance | 前高 08-17 | 228.00 | 2026-08-17 high | 0.00% |
| resistance | 前高 09-04 | 234.77 | 2026-09-04 high | 0.00% |
| resistance | 前高 10-06 | 243.37 | 2026-10-06 high | 0.00% |

The 13 supports and 38 resistances without a date are pivot levels, Fibonacci ratios and moving
averages; they were not checked one by one.

## Indicators

| Measure | Skill | Recomputed | Note |
| --- | --- | --- | --- |
| ADX14 | 43.98 | 43.98 | exact |
| +DI / -DI | 18.4 / 26.9 | 18.5 / 26.9 | rounding |
| close / EMA60 | -16.72% | -16.73% | exact |
| close / EMA200 | -25.35% | -25.40% | exact |
| ATR% | 8.88% | 8.88% | 20-bar mean of TR/previous close |
| ATR14 / close | — | 6.76% | a different measure, not a disagreement |
| daily sigma | 5.243% | 5.19% | 60-bar close-to-close, overnight treatment differs |

## Against our own ticker-deep-dive pack

| Field | Pack (EODHD + SEC) | Skill (LSE bars) | Gap |
| --- | --- | --- | --- |
| Last close, 2026-12-18 | 141.22 | 141.77 | +0.39% |
| 52-week high | 242.98 (scaled intrabar) | 243.37 (highs) | +0.16% |
| 52-week low | 118.25 (scaled intrabar) | 117.05 (lows) | -1.01% |
| Drawdown from high | -40.9% | — | — |
| 1m / 3m / 6m change | -6.3% / -37.8% / -32.1% | — | — |
| Annual volatility | 55.0% (250 bars) | 83.2% implied by 5.243%/day | 1.51x on the daily figure |
| 15-day 80% band | 119.37 – 168.37 (from the pack sigma) | 103.78 – 179.76 | the skill is 1.5x wider each side |

The 52-week gap was a bug in our pack, fixed 2026-12-20: `pack.py` took `max(closes[-252:])` and
`min(closes[-252:])`, reporting the highest and lowest close, while the skill reports the highest high
and lowest low. It now scales each bar's intrabar extremes by `adjusted_close/close`. Before the fix
the pack read 238.86 / 119.22 and a -40.9% drawdown; after it, 242.98 / 118.25 and -41.9%.

The volatility gap is not a defect either. Our pack annualises a 250-bar standard deviation (55%,
3.46% a day); the skill uses the last 60 bars (5.243% a day, 83% annualised). The last 60 sessions are
the most volatile of the three years, so the skill's band is the local one and ours is the long-run
one. Neither is wrong; they answer different questions.
