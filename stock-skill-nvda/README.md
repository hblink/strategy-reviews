# stock-skill, installed and checked on NVDA.US

`stock-skill` ([github.com/xiongcp/stock-skill](https://github.com/xiongcp/stock-skill), Apache-2.0,
commit `176a67c`, 3 Dec 2026) is an Agent Skills package that does deterministic K-line structure
analysis for A-shares, Hong Kong and US names. It was recommended on X on 20 December by @_zheergen,
whose post stresses one design choice above the rest: every key level is computed in Python from real
OHLCV data, and if the data cannot be fetched the script exits with `[DATA_UNAVAILABLE]` instead of
estimating.

This folder is the result of installing it here and running the NVDA.US workflow end to end, then
checking its levels against the same bars and against our own ticker-deep-dive pack.

## Installation

```bash
bash install.sh --agents codex
```

The installer cloned the repo to `/home/ubuntu/.local/share/stock-skill`, built a `.venv` with Python
3.12.3 and Pillow 12.3.0 through uv, ran its own 42-test self-check, and symlinked the skill into
`~/.agents/skills/kline-structure-chart`. `doctor` passed 8 of 9 checks; the failure was Yahoo daily
data, which is the one that matters for a US ticker.

## The data problem, and what was substituted

Yahoo is unreachable from this sandbox. `query1.finance.yahoo.com` resolves to IPv6 only
(`2001:4998:14:800::1001`) and the machine has no IPv6 route, so `curl` and the skill both time out;
a DNS-over-HTTPS lookup returns IPv4 edges, but TCP to those also times out. Our own
`terminal_bars.mjs` fails the same way, so this is the environment, not the skill.

The run therefore used **760 adjusted daily bars from London Strategic Edge**
(2023-12-08..2026-12-18), fed through the skill's own `--input` and `--offline` path:

```bash
uv run --frozen --directory kline-structure-chart python scripts/analyze_and_forecast.py \
  --market US --symbol NVDA.US --input artifacts/nvda_lse_bars.json --offline \
  --output-dir artifacts/nvda --account-equity 100000 --max-risk-pct 0.01 --backtest
```

Offline mode has two consequences the reader must carry: data quality is `PARTIAL` and there is no
benchmark (SPY), so the risk officer vetoes any long confirmation. **The veto is an artefact of
offline mode, not a judgement about NVDA.** Everything else — structure, levels, plan, band, backtest —
runs normally.

## What it produced

| Field | Value |
| --- | --- |
| Verdict | NEUTRAL_HOLD_WAIT |
| Rule score | 39.1 / 100, stated as a score, not a probability |
| Regime | HIGH_VOLATILITY_CHAOS, score 22.9, ADX14 43.98 |
| Structure | falling wedge, close above the upper rail for 3 sessions |
| Entry zone | 137.92 – 145.07 |
| Stop / TP1 / TP2 | 126.91 / 160.75 / 169.56, R:R 1.32 |
| 15-day 80% band | 103.78 – 179.76 |
| Backtest | 0 fills, buy-and-hold -12.58%, rule-score IC 0.011 |

The skill also reports its own score has no ranking power on this symbol (IC 0.011, 20 independent
samples), which is more honesty than most tools ship.

## The check: 17 of 17 dated levels reproduce

Every level the result names carries a date and a source word. Recomputed from the same bars, with the
source word choosing the extreme — a "前低" used as a resistance is still a low — all 17 match to
0.00%. One label is a session early: 缺口下沿 11-09 at 183.10 is the 2026-11-10 high.

The indicators match to the basis point as well: ADX14 43.98, close/EMA60 -16.73%, close/EMA200
-25.40%. Two of its measures look different from ours only because they are different measures:
`atr_pct` 8.88% is a 20-bar mean of TR/previous close (we verified 8.88%), not ATR14/close (6.76%),
and `sigma_1d` 5.243% is a 60-bar close-to-close estimate with an overnight-gap treatment (we get
5.19% without it).

![NVDA levels and the two volatility bands](figures/nvda-levels.png)

## Against our own pack

| Field | Pack (EODHD + SEC) | Skill (LSE bars) | Gap |
| --- | --- | --- | --- |
| Last close | 141.22 | 141.77 | +0.39% |
| 52-week high | 242.98 (scaled intrabar) | 243.37 (highs) | +0.16% |
| 52-week low | 118.25 (scaled intrabar) | 117.05 (lows) | -1.01% |
| Annual volatility | 55.0% over 250 bars | 83.2% implied by 5.243%/day | 1.51x daily |
| 15-day 80% band | 119.37 – 168.37 | 103.78 – 179.76 | 1.5x wider |

The 52-week gap was a bug on our side, fixed on 2026-12-20. `pack.py` used `max(closes[-252:])` and
`min(closes[-252:])`, so it reported the highest and lowest **close** while a trader reading "52-week
high" expects the high. It now scales each bar's intrabar high and low by `adjusted_close / close` and
reports those extremes, with `drawdown_from_high_pct` following the new high. On NVDA that moves
238.86 to 242.98, 119.22 to 118.25, and the drawdown from -40.9% to -41.9%; the table above shows the
fixed figures. The corrected pack is now versioned at [hblink/ticker-deep-dive](https://github.com/hblink/ticker-deep-dive) (private), first commit `212cc02`. The scaling is not cosmetic: EODHD returns raw high/low beside an adjusted close, so an
unscaled intrabar high would mix two bases, and the 0.16% it removes is the dividend adjustment.

The volatility gap is not a defect in either tool. The pack annualises a 250-bar standard deviation;
the skill uses the last 60 bars, and the last 60 sessions are the most volatile of the three years. The
skill's band is the local one, the pack's is the long-run one, and the honest statement is that both
are true of different windows.

## Files

- `artifacts/NVDA.US_result.json` — the 60 KB contract, every number above comes from it
- `artifacts/NVDA.US_brief.md` — the reply the agent would send, in Chinese
- `artifacts/NVDA.US_report.md`, `artifacts/NVDA.US_preview.png`, `artifacts/NVDA.US_backtest.json`
- `artifacts/nvda_lse_1d.csv` — the bars that were analysed
- `artifacts/nvda_pack.json` — our pack, for the comparison
- `scripts/crosscheck.py`, `scripts/figures.py`
- `record.json`, `record-table.md`, `provenance.json`

## Limits

One symbol, one date, offline mode. The cross-check verifies levels and indicators, not the
triple-barrier plan's profitability, and the install was exercised on this Linux sandbox only — the
Windows installer is untested upstream. Nothing here is investment advice, and nothing in this folder
has been published anywhere.
