# RepaintCheck: a repaint test ported from MetaTrader to Pine

Allan Ninal's `RepaintCheck.mq5` (mql5.com/en/code/80718) is a Strategy Tester
harness that never trades. On every tick it re-reads the last 300 closed bars of
an indicator's buffer and compares them with the values it stored when each bar
closed; a closed bar whose value differs is a repaint, counted once. This folder
is the port of that test to MarketView Terminal's Pine engine, the record of what
it measured, and the draft of an article about it.

![the same test, three markets](figures/repaint-summary.png)

## What it measured

Same port, both modes, window 300 closed bars, pivot depth 12, tolerance 1e-10
relative. Full detail in `record.json`; the table is `record-table.md`.

| market | mode | closed bars checked | changed after the close | share |
|---|---|---|---|---|
| EURUSD 1H | moving average (control) | 517 | 0 | 0.00% |
| EURUSD 1H | ZigZag-style write-back | 517 | 23 | 4.45% |
| SPY 1D | moving average (control) | 2,513 | 0 | 0.00% |
| SPY 1D | ZigZag-style write-back | 2,513 | 107 | 4.26% |
| BTCUSD 1H | moving average (control) | 730 | 0 | 0.00% |
| BTCUSD 1H | ZigZag-style write-back | 730 | 37 | 5.07% |

The control is the original's own smoke test: a moving average of closed prices
cannot change after the close, so a non-zero count there would mean the harness
is broken. It reads zero on all three.

The write-back count is a **floor**, not a description. The port models the
retroactive write (a confirmed swing written onto the bar it belongs to) and not
the provisional last leg, the erasure to empty, or the intra-bar flip; all three
would add changes. It also tests one buffer, with default inputs, on bars rather
than ticks, and it cannot read another script's buffer, so the buffer under test
is built in the script.

## The guarded re-run

The first version of this port could have reported a perfect zero without
reading anything: its control returned a hard-coded `0.0`, and only a code audit
caught it. The port now plots the value it stored at each close under the fixed
title `buffer_stored` (hidden from the chart, recorded by the engine), and the
runner refuses a comparison it cannot justify:

| guard | what it refuses |
|---|---|
| `input-override` | a variant whose input value matched no option, so the engine kept the default and the "control" re-ran the treatment |
| `constant-control` | a control whose stored plot never varies — a hard-coded value, not a buffer read |
| `identical-variants` | two variants with the same stored series, which is what an ignored mode input looks like |

Re-run on 2026-12-18 with `guards/plan.json`: **exit 0, no guard fired, and every
number in the table above reproduced exactly** (0/517, 23/517, 0/2,513, 107/2,513,
0/730, 37/730). The control's stored plot holds 507 values on EURUSD 1H and 507 of
them are distinct (2,503 and 2,497 on SPY, 720 and 720 on BTCUSD), so the zero is a
property of a moving average's buffer rather than a constant the script chose.
In write-back mode that plot holds nothing at all: at each bar's close the swing is
not yet in the buffer, which is the mechanism stated as a series.

The guard is then tested against the defect it exists for. Putting `0.0` back into
control mode makes it fire on all three datasets and exit 3, refusing to report a
comparison (`guards/defect-run.log`). The runner's own guardrails are self-tested
before use: `node scripts/selftest.mjs` in the `indicator-port-review` skill runs a
correct port, a mistyped variant, a hard-coded control, an ignored mode, a missing
stored plot and an HTML download, and fails if any of them passes silently.

## What the port cannot carry

| MT5 original | port | consequence |
|---|---|---|
| `iCustom` handle to any indicator | buffer built in the script | the port demonstrates the mechanism, it does not audit an arbitrary indicator |
| re-read on every tick | re-read on every later bar | an intra-bar flip is invisible here, though the original catches it |
| CSV in the terminal's common folder | table on the chart plus three hidden plots | nothing is written to disk |

## The two methods disagree, and both are right

`measure/causality.mjs` in the terminal repository implements Chan's truncation
test: run the script over the full series, then over prefixes, and compare the
values at shared bars. On the same data it reports every shared value identical —
743/743 and 2,295/2,295 on EURUSD 1H, including a cut placed inside a twelve-bar
confirmation gap (1,099/1,099), and 3,497/3,497 and 10,535/10,535 on ten years of
SPY. Output: `causality-runs.txt`.

That is not a defect. The truncation test asks whether a program can reach the
future; the values it compares are the final ones, and a retroactive write is
present in both runs. RepaintCheck asks what a bar held at its close and what it
holds now. The measured reason is in `record.json` under `engineChecks`: this
engine records a `plotshape` marker at the bar where its condition is true and
does not move the recorded point for an offset, so the drawn marker is causal
under truncation, while the port's buffer write for the same bar lands twelve
bars later, outside any prefix that ends at the cut.

## Doctrine

NotebookLM "Secrets of the Trading Pros", three narrow questions, cached with
their references in `doctrine/`:

- No book in the corpus uses the word "repainting"; the named error is
  **look-ahead bias** (Chan, *Quantitative Trading*, ch. 3 p. 58; López de Prado,
  *Advances in Financial Machine Learning*, ch. 11 p. 152).
- Chan prescribes the test this repository already had: truncate the last N days,
  N of ten to a hundred, and compare the overlapping positions (pp. 58–59; his
  own example uses 60, p. 67).
- A clean repaint result is not evidence of an edge. The corpus requires a
  benchmark and a significance test, and warns that a fixed cut-off is the
  selection bias the deflated Sharpe ratio exists to correct (ch. 14, pp. 203–205).

## Audits

Two reviews by `glm-5.4` are kept in `audits/`. The first found the defect that
mattered: the first version stored a hard-coded zero as the value at the close,
so "the buffer repaints" was true by construction. The port now reads the buffer
at that moment. Two of the first audit's other findings were rejected after
testing — its expected counts near the cut were the moving average's warm-up, not
a hole in the comparison.

## Files

| file | what it is |
|---|---|
| `src/RepaintCheck.mq5` | the original, downloaded 2026-12-18 |
| `pine/repaint-check.pine` | the port: control mode and ZigZag-style write-back mode |
| `pine/repaint-pivots.pine`, `pine/causal-ma.pine` | the pair the truncation measure runs on |
| `pine/probe-hist.pine` | the probe behind `engineChecks` (history offsets, pivot semantics) |
| `guards/plan.json`, `guards/runs.json` | the guarded re-run: plan with its `guards` block, and the plots it read |
| `guards/defect-run.log` | the same port with a hard-coded control, refused by the guard on all three datasets |
| `record.json` | every number in the write-up, plus the engine checks and the quoted source figures |
| `record-table.md` | the same table as above, generated |
| `causality-runs.txt` | the truncation measure's output, verbatim |
| `figures/repaint-summary.png` | the summary, drawn with the terminal's raster renderer |
| `figures/rc-eurusd-writeback.png`, `figures/rc-eurusd-control.png` | the port's own chart, both modes |
| `draft-article.md` | the LinkedIn draft, awaiting review |
| `doctrine/q*.json` | notebook answers with references |
| `audits/audit*.md` | the two model reviews |

## Rerun it

```bash
export MV_TERMINAL=/path/to/marketview-terminal
node scripts/run-record.mjs      # both modes over the three datasets -> record.json
node scripts/engine-checks.mjs   # the four engine facts -> record.json
node scripts/make_summary_chart.mjs
# the guarded re-run, from the skill's runner:
node ~/skills/indicator-port-review/scripts/pine_batch.mjs \
  --plan guards/plan.json --pine pine/repaint-check.pine --out guards/runs.json
cd "$MV_TERMINAL" && node measure/causality.mjs \
  ../repaint-check/pine/repaint-pivots.pine ../repaint-check/data/eurusd_1h.json 1H 0.7143
```

Bars are dumped with `terminal_bars.mjs` (`EURUSD=X 1H 2y`, `SPY 1D 10y`,
`BTC-USD 1H 2y`); they are not committed, because they are the terminal's data,
not this repository's.
