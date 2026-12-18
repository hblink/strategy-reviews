# MTF Trend Dashboard — closed bars claimed, the forming bar read

Deian Ivanov's **MTF Trend Dashboard** (mql5.com/en/code/80666, published 7 December
2026) draws six rows of trend state, one per timeframe, and says on its page that
"signals are calculated on closed bars; alerts fire once per bar". The download does
neither: every row is computed at index 0, on the higher-timeframe bar that is still
forming, and the file contains no alert call at all.

This folder ports the panel to Pine for MarketView Terminal in two readings — as
claimed and as written — and measures how often the two disagree on real bars. The
qualitative finding comes from reading the code. The measurement only sizes it.

## The result

Three datasets, 5-minute bars, 60 days. The M5 row is identical in both readings by
construction and is excluded from every count; the counters cover M15 to D1.

| market | bars | overall score differs | any of the 5 HTF rows: score differs | any row verdict differs | overall rating differs |
|---|---|---|---|---|---|
| SPY 5m | 10,561 | 2,057 (19.48%) | 4,375 (41.43%) | 2,093 (19.82%) | 1,044 (9.89%) |
| GC=F 5m | 13,464 | 2,869 (21.31%) | 6,379 (47.38%) | 2,921 (21.69%) | 1,430 (10.62%) |
| BTC-USD 5m | 17,197 | 3,025 (17.59%) | 7,085 (41.20%) | 3,067 (17.83%) | 1,355 (7.88%) |

On roughly one bar in five, at least one row's BUY / SELL / FLAT verdict depends on
which reading you use; the summary line differs on about one bar in ten. Every rate
is a lower bound: the MQL5 panel redraws inside the bar and the Pine run evaluates
once per bar, so intra-bar sampling could only add differences.

Nothing here is a backtest. There is no trade rule, no cost model and no
out-of-sample test, because the artefact under review is a display.

## What is in the folder

- `pine/mtf-panel.pine` — the port, Pine v6: six rows, both readings, per-row scores,
  a summary line, the disagreement counters and twenty hidden plots.
- `pine/mtf-panel-figure.pine` — the same table without the hidden plots, because the
  raster renderer draws them as strokes over the candles.
- `src/MTF_Trend_Dashboard.mq5` — the original, 168 lines, sha256 `7329f2c3…`, with
  `src/provenance.json` beside it.
- `probe/` — four Pine probes that establish what the engine's `request.security`
  returns on a higher timeframe, on the chart's own timeframe, and for a tuple.
- `scripts/crosscheck.py` — an independent Python reimplementation of both readings.
- `scripts/record.py` — builds `record.json` and `record-table.md` from `runs.json`.
- `scripts/render_figure.mjs` — draws one panel figure through the engine's renderer.
- `doctrine/` — the NotebookLM answers (12, 15 and 53 references) this study leans on.
- `audits/` — the fidelity-audit prompt and its ten refused claims, with the change
  made in response to each.
- `guards/selftest.log` — six of six guardrail cases fired before the real run.
- `figures/` — the panel in both readings, same bars, same instant.
- `record.json`, `record-table.md` — the measurement, and the table above.
- `draft-article.md` — the article, **not published**.

## How the measurement is guarded

The run went through the `indicator-port-review` runner, which refuses to hand back a
comparison that cannot mean anything: an input value that matched no declared option,
a control series that never varies, two variants that turn out identical. The
self-test proves all six refusal paths fire before a real study uses them
(`guards/selftest.log`), and the real run finished with zero guards fired
(`record.json` → `guards`).

The engine assumption the whole comparison rests on is measured, not assumed. On a
higher timeframe, `request.security` returned the last completed bucket 6,903 times
against 3,583 final-value matches and 73 forming-bar matches out of 10,561; on the
chart's own timeframe it returned the current bar 10,561 times out of 10,561. Both
probes are in `probe/` and can be re-run.

## How to re-run it

```
node ../../skills/indicator-port-review/scripts/pine_batch.mjs \
     --plan plan.json --pine pine/mtf-panel.pine --out runs.json --png figures
python3 scripts/record.py                         # rebuilds record.json and the table
python3 scripts/crosscheck.py --symbol SPY --out /tmp/xc.json
```

The bar files are the terminal's data and are not committed: 60 days of 5-minute bars
per symbol, fetched with `notebooklm-marketview-research/scripts/terminal_bars.mjs`.

## Limits, stated plainly

- The port rebuilds the higher-timeframe series; it does not read MT5 handles. The
  cross-check (1, 14 and 1 mismatched row-values out of 126,732, 161,568 and 206,364)
  validates the port's construction, not its fidelity to the original.
- The port is valid on charts at or below M5, and the table prints the chart's
  timeframe so that stays visible.
- Warm-up is the engine's `ta.ema` and Wilder RSI warm-up, not MT5's depth check. A
  60-day window holds about 60 daily bars, so the D1 row is warm-up limited; on
  BTC-USD it never changes at all in either reading.
- Intra-bar behaviour of the original panel is not modelled, so the rates are floors.

## Doctrine

Applied by analogy, not quoted from a study of this tool — the corpus has no entry for
a six-row MTF dashboard (53 references, and the word "dashboard" appears in none of
them).

- Chan, *Quantitative Trading*, ch.3 pp.58-59: a signal computed from an unclosed bar
  cannot be traded at the price it implies; ch.5 p.103: paper trading is what exposes
  it.
- Coulling, *A Complete Guide to Volume Price Analysis*, ch.5 and ch.11: the
  three-timeframe telescope, where the higher timeframe sets context and the lower one
  times the entry — six equally weighted rows are not that structure.
- López de Prado, *Advances in Financial Machine Learning*, ch.11 p.151 and ch.14
  pp.205-206: a backtest is not an experiment, and PSR/DSR above 0.95 with all trials
  disclosed is the bar for believing one. Nothing here is a backtest.
