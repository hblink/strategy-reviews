# Delta Pulse: a divergence indicator with two data problems

Review of [Delta Pulse](https://www.mql5.com/en/code/80923), an MQL5 indicator by Mohammadjavad
Manashti (AlgoNexta), published 12 December 2026 and posted by @mql5com on 20 December. The script
estimates buying and selling pressure per bar from tick volume, keeps a cumulative delta for the
trading day, and flags two events: a divergence where price makes a lower low while cumulative delta
rises, and a one-sided "thrust" bar. It ships a trade plan with the usual thirds and a time stop, and
the page quotes two profit factors.

The port is [pine/delta-pulse.pine](pine/delta-pulse.pine), Pine v6, written 2026-12-20.

## What the page claims

> "Measured on MetaQuotes demo history, no costs: XAUUSD H1 profit factor 1.40 over 181 plans. It
> was weak on GBPUSD H1: profit factor 0.75 over 158 plans."

> "Closed bars only, no repaint. A swing is known 4 bars after its low or high"

Both claims are quoted in full in [src/claims.md](src/claims.md).

## What this study measured

On GC=F hourly, 11,432 bars from 2024-12-20 to 2026-12-18, the port produces 401 signals: 169
divergences (95 buy, 74 sell) and 232 thrusts (127 up, 105 down). Replaying the written plan without
costs gives a profit factor of 1.13 over 371 plans with signals only, and 1.45 over 261 plans with the
author's own default gates (H4 EMA50 trend, ATR band 0.6 to 2.8). That is close to the 1.40 the page
reports, on a different gold series, over more plans.

The GBPUSD claim cannot be tested on this feed at all. Every one of the 12,319 hourly bars carries
zero volume, so delta is identically zero and the indicator emits nothing. The 0.75 is neither
confirmed nor contradicted here; it is simply out of reach without a tick-volume feed.

![Profit factor and signal counts](figures/delta-pulse-results.png)

All numbers are in [record-table.md](record-table.md) and [record.json](record.json).

## The two data problems

The indicator is a volume instrument, and the free hourly feed this study can reach is not a volume
feed in the sense MetaQuotes means. Gold futures carry tick volume on 96.4% of bars, which is enough
to run the estimate path, but 416 bars have none and the FX pair has none anywhere. Second, there is
no spot XAUUSD hourly series from this vendor; GC=F futures is the proxy, and its levels, spreads and
session gaps differ from the spot metal the page measured.

Neither substitution is hidden. Every number above names the series it came from.

## The port, and what it does not carry

| Source feature | Port |
| --- | --- |
| Bar delta as `2 x buy - volume`, buy from the bar shape | carried |
| M1 signing path: each minute's tick volume signed by its direction | lost, no intrabar minutes in this engine |
| Session cumulative delta, reset at the day change | carried |
| Confirmed swing, 4 bars each side | carried |
| Divergence pair test, 60-bar gap, same-source rule | carried |
| Confirm within 3 bars, cancel on a break of the swing | carried |
| Thrust: z of 2.5 over the prior 50 bars, close in the outer quarter, 10-bar break, ATR margin | carried |
| Both 0-40 scores with the source's thresholds | carried |
| Trade plan: stop, thirds, break-even, time stop, daily guard | lost from Pine, replayed in Python |
| Drawing, labels, dashboard | lost, plots only |

The M1 signing path is the one the author says he measured. The bar-shape estimate is the source's own
fallback, which is why the port is a faithful estimate-path implementation rather than a rewrite.

## The defect the cross-check caught

The first Pine run produced 405 signals against the replay's 401. The four extras sat at bars 7, 9, 13
and 21, all divergences, all before the swing window had enough history. `swLow` and `swHigh` were
initialised `true` and only falsified inside the `bar_index > 3 * n` guard, so the warm-up bars
carried phantom swings and the pair test compared against a swing that did not exist. Initialising
both `false` and setting them inside the guard brings the Pine count to 401 and the per-family counts
to 169 and 232, matching the replay exactly.

This is the reason the study runs two implementations. A single implementation that reports 405
signals looks fine; only the second one says which four are wrong.

## Doctrine check

Three questions went to the NotebookLM notebook "Secrets of the Trading Pros"
(`a37e3fda-4f93-41f3-a357-b8c2fb794299`), answers and references in [doctrine/](doctrine/).

- No book in the notebook names a price-versus-cumulative-delta divergence. Coulling introduces delta
  volume and cumulative delta volume in *A Complete Guide To Volume Price Analysis*, Chapter 12,
  without a divergence test, and treats price/volume disagreement as an "anomaly" in Chapter 4.
- Coulling states in Chapter 4 that volume price analysis "is an art, it is not a science" and "does
  not lend itself easily to automation or software". A mechanical divergence rule therefore has no
  discretionary precedent in the notebook to lean on.
- López de Prado treats order flow imbalance as a sampling rule (Chapter 2.3.2), not as a reversal
  signal.
- For a profit-factor claim the notebook's standard is Sharpe-based, not PF-based: Chan, Chapter 3,
  requires 681 daily observations for a Sharpe of 1.0 at 95% confidence, 174 for 2.0, and at most five
  adjustable parameters. A PF over roughly 200 trades with no out-of-sample split is below that bar.

So the doctrine neither supports nor refutes the signal. It says the literature has not formalised
this pattern, and that the page's evidence format is weaker than the one the notebook's sources use.

## Reproduce

```bash
node skills/notebooklm-marketview-research/scripts/terminal_bars.mjs GC=F 1h 2y data/gc_1h.json
node skills/indicator-port-review/scripts/pine_batch.mjs --plan plan.json --pine pine/delta-pulse.pine --out runs.json
python3 scripts/measure.py     # record-signals.json
python3 scripts/replay.py      # record-replay.json
python3 scripts/figures.py     # figures/delta-pulse-results.png
```

The archive ships `runs.json.gz` rather than the raw 19 MB `runs.json` the batch runner writes; the
two scripts read either, and the content is identical. The first command regenerates the raw file if
you want it back.

## Limits

One symbol, one timeframe, one two-year window, no costs, no spread, no out-of-sample split, and the
trade plan is a Python replay of the written rules rather than the original's plan engine. The gold
series is futures, not spot. Nothing here is a recommendation, and nothing here has been published
outside this repository.
