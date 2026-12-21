# A Discount Is Not a Setup: a five-slide process note, restated and measured

A deck by @pdicarlotrader, posted 19 December 2026 as five images under the caption "How to tell a
real pullback from a falling knife", sets out a rule for entering a pullback. It pairs a trading band
with an indicator the deck calls BX. The band gives the context and the location — a pullback into
the middle line of a green band — and BX qualifies whether buyers are present at the moment of entry.

Read [paper.md](paper.md). This page is the index and the receipts.

## What the study found

1. **The deck is a filter, not a system.** Its whole argument is that a discount is a location. Three
   conditions have to line up — a green trading band, price testing that band's middle line, and BX
   green one timeframe above the band — and BX is checked once, at entry. After entry it steps aside;
   only the target touch or a bar closing with the band red ends the trade. The deck's own figures
   make the same point from the other side: a pullback into a green band can stage a short-term
   breakout with no higher-timeframe buyers present, which is exactly the case BX is there to refuse.
2. **Neither formula is published, so this is a test of a proxy.** The band's period, width and colour
   rule are not given, and BX is described only as RSI against its own 14-period SMA. The study
   therefore states its proxies and measures those: a 20-week SMA as the middle line, edges at 1.5
   average true ranges, and monthly RSI(14) against its own 14-period SMA carried onto the weekly
   bars. Nothing here tests the author's own indicator, and the paper says so in the section that
   reports the numbers.
3. **On SPY weekly bars the proxy rule fires rarely and the filter does the work.** Over 261 weekly
   bars, 20 December 2021 to 14 December 2026, the rule produced 9 entries and 9 skips. Seven of the
   nine entries were higher 13 weeks later, median +7.2%, with one entry down 14.6%. All eight entries
   old enough to measure 26 weeks out were higher: median +12.9%, worst +4.4%, best +18.2%.
4. **The skips are the interesting half.** All nine fall between late July 2022 and late February
   2023, and the rule took no entry at all while the 2022 downtrend ran. The first qualifying entry is
   27 March 2023. That is the deck's 2022 lesson — pass on the tempting relief rallies while the
   higher-timeframe filter is red — showing up in the measurement as an absence of trades rather than
   as a win rate.
5. **Nine entries cannot support a verdict.** Every skip comes from a single bearish stretch, the
   sample is one index, and the proxies may not match the deck's own tools. The paper states this
   rather than dressing the numbers up; the deck's figures are simulated and labelled as such.

## What the deck gets right and what it leaves open

The method's discipline is real and unusual: it refuses the two habits that cost money, buying because
BX turned green and selling because it turned red, and it makes the pairing rule explicit — a daily
band needs weekly BX, a weekly band needs monthly BX, and a monthly band has no higher timeframe, so
the deck says fundamental analysis instead of inventing one. Its weakness is that none of this can be
reproduced from the deck alone. The band is described, not specified; BX is named, not defined beyond
one comparison; the "equal high" target is a phrase rather than a rule. A reader who wants to test the
author's own version has to ask for the settings.

## Files

| File | What it is |
| --- | --- |
| [paper.md](paper.md) | the article: the method in plain English, the entry table, the 2022 sequence, the checklist, and the measurement |
| [source.md](source.md) | the consolidated text of all five slides, transcribed from the images and quoted with attribution |
| [outline.md](outline.md) | the eleven-beat outline the free-models pass produced from that transcription, which the article was written from |
| [chart.png](chart.png) | the figure: SPY weekly, the proxy band, and every entry and skip marked, drawn by MarketView Terminal's SVG renderer |
| [signals.json](signals.json) | the nine entries and nine skips with their dates and closes |
| [stats.json](stats.json) | the forward returns behind the headline: 13 and 26 weeks per entry, and the window measured |
| [make_chart.mjs](make_chart.mjs) | rebuilds `chart.png` and `signals.json` from the terminal's feed and indicators |
| [forward_returns.mjs](forward_returns.mjs) | recomputes `stats.json` from `signals.json` and the same weekly bars |

Both scripts read the terminal from `MVT_REPO` (default `/home/ubuntu/marketview-terminal`) and write
beside themselves, so the folder reruns as it stands:

```bash
node make_chart.mjs SPY && node forward_returns.mjs
```

## Method

The tweet was pulled with the GetXAPI CLI (`tweet` endpoint, $0.001) and its five photographs read
visually at 4096px; the transcription in [source.md](source.md) is the deck's text, not a paraphrase,
and the slides themselves are cited by URL and hash in [provenance.json](provenance.json) rather than
redistributed. The outline was produced by OpenRouter `@preset/free-models`, which resolved to
`nvidia/nemotron-3.5-super-vl:free` at no cost; the article was written from that outline and the
transcription by `@preset/code`, then edited by hand for the mistakes section, the exact skip dates
and the proxy definitions. Bars come from the terminal's own Yahoo feed, the indicators from
`shared/indicators.mjs`, and the figure from `renderChartImage` in `server/chart-image.mjs`. Every
number in the paper is recomputable from `signals.json` and `stats.json`.

## Caveats

The deck is educational content and says its figures are simulated, not trade records; so is the
2022 sequence, which is a historical teaching example rather than an audited result. This study
measures a proxy of the method on one index over five years, with nine entries. It is not a verdict
on the author, and it is not a backtest of the indicator they actually use.
