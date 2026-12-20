# OpenTape, reverse engineered

OpenTape is a free market-data directory with a research lab attached: 42 public endpoints across 12 providers, a small hand-built candle chart, six rule-based daily bots, and a quantile "outlook" model. It is MIT licensed, ships its own MCP server and SKILL.md, and the entire front end is plain ES modules with no framework and no chart library.

This folder records what the charting and strategy layers actually do, ports the six bots to Pine v6 for MarketView Terminal, and lists what is worth taking into our engine. The headline finding is that **there is no PineScript in OpenTape at all**. Its "indicators" are JavaScript signal functions over daily candles; the Pine files in `pine/` are a transcription we wrote and measured, not code recovered from the site.

Source: `github.com/nekt0/free-trading-apis` at commit `fa9155f` (2026-12-19), MIT, copied to `src/`. Live page inspected through REA's CDP provider; the deployed base page loads only `app.js` and `markets.js`, and the lab is a lazy `import('./lab/ui.mjs')`.

## The charting layer

Everything is SVG written by string concatenation, which is why it stays legible at 20 KB per module.

The candle chart in `markets.js` draws a selectable 24, 72 or 168-hour window from a 169-bar Coinbase series into a fixed 640×260 viewBox. The y mapping is `215 - 192*(v-low)/(high-low)`, bar spacing is `550/rows.length`, each body is 66% of the spacing wide with a 1.2 px minimum height, and the wick is a single vertical path. Every candle is wrapped in a `<g><title>` carrying `O/H/L/C`, so hover text comes from the browser rather than a tooltip layer, and the whole `<svg>` gets an `aria-label` naming the instrument and window. Five dashed gridlines and five date labels are drawn in the same loop, with the label format switching from `HH:MM` to `MM-DD HHh` above 72 hours.

The sparkline uses `preserveAspectRatio="none"` so one 102×40 path stretches to any tile width, with a gradient-filled polygon underneath. The projection chart in `charts.mjs` is the more interesting one: the history occupies 55% of the right edge, the forecast the rest, the fan is a polygon between the low and high paths, the median is dashed, and inspection is handled by a pointer handler plus ArrowLeft/ArrowRight keys that move a cursor line and a tooltip clamped to the plot. Dates are anchored at start, split and end rather than ticked.

The equity curve is 340×80 with the initial capital as a dashed reference and a gradient area fill.

Two properties are worth copying because they cost almost nothing: per-mark `<title>` elements give keyboard and screen-reader access without a tooltip library, and a fixed viewBox with `preserveAspectRatio` lets the same markup serve a 100 px tile and a full-width panel.

## The six bots

Each bot is a pure `signal(state, held) -> [enter, exit]` over completed daily candles, with a 100-bar warm-up. The feature object is where the discipline lives: channels exclude the current bar (`top(n) = max high of rows[i-n..i-1]`), the volatility denominator is the **population** SD of 24 log returns, base volume excludes today, and `held` counts the fill day as bar one.

| Bot | Market | Rule, abbreviated | Exits |
| --- | --- | --- | --- |
| Meridian | BTC | six-day log move ÷ (√6 × 24-day log-return SD) > 1 and close > SMA50 | M ≤ 0 or close < SMA50 |
| Horizon | ETH | close > highest high of the previous 55 bars | close < lowest low of the previous 20 |
| Nightweave | SOL | close < SMA20 − 2 SD(20) while close > SMA100 | close ≥ SMA20 or 10 bars held |
| Orbit | BTC | SMA20 > SMA100 | SMA20 ≤ SMA100 |
| Pulse | XRP | close > previous 20-bar high and volume > 1.5× the previous 20-bar mean | close < SMA10 or 20 bars held |
| Vector | ETH | SMA20 > SMA100, yesterday ≤ SMA10, today > SMA10 | close < SMA20 or SMA20 ≤ SMA100 |

The backtester is the part I would actually lift. It decides on yesterday's close, fills at today's open, charges fee and slippage in basis points multiplicatively on each side, budgets a share of **cash** rather than equity, checks a close-based stop that fills at the next open, allows one 75% partial sale when the high exceeds entry × 1.05, marks equity at every close, reports peak-to-trough drawdown from initial capital, attributes the best trade, and always prints a buy-and-hold comparator over the identical dates.

| Bot | Net, costs included | Buy and hold | Max drawdown | Win / trades | Costs |
| --- | --- | --- | --- | --- | --- |
| Meridian BTC | +8.67% | +7.40% | 10.95% | 16 / 36 | $575 |
| Horizon ETH | +10.56% | −29.23% | 7.66% | 6 / 8 | $127 |
| Nightweave SOL | +6.88% | −26.96% | 7.30% | 6 / 9 | $139 |
| Orbit BTC | +4.37% | +7.40% | 18.71% | 8 / 14 | $215 |
| Pulse XRP | +22.22% | +28.16% | 15.38% | 9 / 16 | $276 |
| Vector ETH | +11.96% | −29.23% | 9.38% | 17 / 39 | $623 |

1,095 days to 2026-12-19, $10,000, 10 bps fee, 5 bps slippage, 50% allocation, 8% stop, 5% target with a 75% trim. Only Pulse underperforms its own buy-and-hold, and it does so while taking a third of the drawdown; the ETH and SOL bots beat holding mostly because holding lost a quarter of the capital.

![Equity curves](figures/equity-curves.png)

![Bot versus buy and hold](figures/bot-vs-hold.png)

## The Pine port

`pine/opentape-bots.pine` is a v6 strategy with a bot selector, bps costs, the stop and the partial exit; `pine/opentape-features.pine` plots the feature each rule reads. Both compile and render in MarketView Terminal's own engine. The Meridian feature at the last XRP bar matches the JavaScript to 8×10⁻¹¹ (`−0.09283216902` against `−0.09283216910`), which is float noise, not a definitional gap.

Running the same window through the terminal's broker gives:

| Bot | Pine total profit | JS total profit | Pine trades | JS trades |
| --- | --- | --- | --- | --- |
| Meridian BTC | $886 | $867 | 48 | 36 |
| Orbit BTC | $449 | $437 | 20 | 14 |
| Pulse XRP | $2,872 | $2,222 | 24 | 16 |

The Meridian and Orbit gaps are commission treatment. Pulse is the instructive one: the broker books a partial exit as its own closed trade, so the 75% trim creates a second record and inflates the count; OpenTape keeps one position with a quantity-weighted exit price and counts a win once. That is a ledger-granularity difference, not a signal difference, and it is the first thing I would fix in our tester.

## What is worth taking into MarketView Terminal

1. **The execution model, not the strategies.** Next-open fills, symmetric bps costs, cash-based allocation, a close-checked stop, close-marked equity, and a buy-and-hold comparator on identical dates. Failure mode if skipped: Pine's default close fills and percent-of-equity sizing silently flatter every result, and the Pulse discrepancy above shows how far apart two plausible accountants can drift.
2. **One trade per position, even with partial exits.** The JS ledger stores `units`, `remaining`, `paid`, `partialDate` and `partialPrice` and reports a quantity-weighted `priceOut`. Failure mode: booking the trim as a second trade doubles the denominator in win rate and misattributes the best trade.
3. **The feature contract as a testable object.** Warm-up, channel exclusion, population SD, base-volume window, `held` starting at the fill day. Failure mode: `ta.highest(high, 55)` includes the current bar and leaks the bar being decided; an off-by-one in `held` moves every time exit.
4. **The chart's accessibility primitives.** `<title>` per mark, `aria-label` per plot, fixed viewBox with `preserveAspectRatio`, and keyboard inspection on the projection chart. Failure mode: per-bar DOM titles get expensive past a few thousand bars, so cap the titled window rather than the whole history.
5. **The candle validator.** Exact 86400-second spacing, `low ≤ min(open, close)`, `high ≥ max(open, close)`, finite volume, provider-specific pagination (290/990/1000 days) and dedupe by timestamp. Failure mode: stitching two venues with different quote currencies produces a series that validates and is still wrong.
6. **The outlook validation block.** Inside-count, MAE, prior MAE and a flat baseline over expanding windows with disjoint forward periods. Failure mode: overlapping windows inflate coverage, and a fan drawn from the last close without an embargo leaks the bar it is scoring.

I would not port the hand-built SVG layer itself — the terminal already draws charts, and duplicating it fights the native crosshair, zoom and resize. I would also not port the DOM pointer handlers or the "copy prompt" product surface; the first has no DOM to attach to inside Pine, the second is packaging rather than engine logic.

A free-models pass (`audits/preset-free-models.md`) independently ranked the backtester first and the signal contract second, then claimed Pine's `ta.stdev` is sample-based. That claim is wrong: Pine's `ta.stdev` is the biased (population) estimator by default, which is exactly why the Meridian parity check lands at 8×10⁻¹¹. It is a useful reminder to keep the numeric check ahead of the prose.

## Reproducing

```bash
git clone https://github.com/nekt0/free-trading-apis && cd free-trading-apis
node tape.mjs backtest pulse XRP 1095 10000 10 scale
node /home/ubuntu/skills/indicator-port-review/scripts/pine_batch.mjs \
  --plan test/plan-features.json --pine pine/opentape-features.pine --out test/features-runs.json
node test/run-strategy.mjs pine/opentape-bots.pine test/data/xrp_1d.json Pulse out.json
```

`results/backtests.json` holds the full objects including curves and trade lists; `src/` is the MIT-licensed source as inspected; `audits/` holds the preset transcript and the REA evidence identifiers.
