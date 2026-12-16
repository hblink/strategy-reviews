# Volume Order Blocks [BigBeluga] — the zones are not support, and the cloud is not a signal

**Verdict: the indicator draws exactly what it says it draws, and none of the four claims made
for it in the post that pointed us here survives measurement. On 13,409 five-minute ES bars a
touched bullish zone held for 24 bars 41.6% of the time against 52.8% for a geometry-matched
band with no EMA condition — the zones break more often than a random band at the same low
(z = −2.84, p = 0.0045) — and on 4,557 SPY bars the same test reads 30.9% against 47.6%
(z = −2.22, p = 0.027). The green/purple cloud separates forward returns by 1.44 bps on ES
(95% CI −2.34 to +5.11) and 7.23 bps on SPY (CI −4.74 to +19.70): no usable direction. The
"dip buy when purple turns green inside an uptrend" entry is the worst of the four on SPY,
at −23.65 bps over 24 bars with a CI that excludes zero.**

This review started from a Japanese post by @FxTraderCourse
([status 2132834263716499624](https://x.com/FxTraderCourse/status/2132834263716499624),
2026-12-15) that named the script and described how to read it. The script is public and open
source, so there is no reconstruction here: the body was recovered from the article page and
run as written. The post's text, translated, and the author's description are quoted in
[`claims.md`](claims.md).

## What was read

| | |
| --- | --- |
| Script | Volume Order Blocks [BigBeluga], Pine v6, 221 lines (158 non-empty) |
| URL | <https://www.tradingview.com/script/5CpArShF-Volume-Order-Blocks-BigBeluga/> |
| Access tier | open source (`open-source` badge, code tab present), retrieved 2026-12-16 |
| sha256 of the body read | `55a4ce66f603e0abf915329b36c635535ce5072fa3deb58c545375cbb26ad509` |
| Licence | CC BY-NC-SA 4.0, stated in the source header |
| Integrity | 114 open / 114 close parens, `//@version=6`, no truncation, no NBSP warnings |

The body is not redistributed in this folder. It is recoverable in one command with the
grabber from the `tradingview-article` skill, and the hash above is what any claim here is a
claim about:

```bash
python3 ~/skills/tradingview-article/scripts/grab_tv_source.py \
  "https://www.tradingview.com/script/5CpArShF-Volume-Order-Blocks-BigBeluga/" .
sha256sum source.pine   # 55a4ce66...
```

## What the script actually does

Four mechanisms, all visible in the source, none of them a forecast:

- **The cloud** is the gap between EMA(5) and EMA(18) (`length1 = 5`, `length2 = length1 + 13`,
  lines 29-30, 39-40), filled with a colour gradient whose hue is the sign of
  `ema2 − ema1` and whose alpha is its magnitude (lines 56-61). Green means the fast average is
  above the slow one; thickness means the two averages are far apart. That is a lagging
  difference of two lagging averages, plotted as area.
- **A zone** is created only when the averages cross on a confirmed bar (lines 42-43). On a
  cross up, the script walks back through the last 18 bars to the bar with the lowest low
  (lines 80-83), sets the zone's floor at that low and its ceiling at that bar's body, pushed
  at least `0.5 × atr1` above the floor (lines 88-92), and records the volume summed from the
  cross back to that bar (lines 85-86).
- **Invalidation** happens on every bar, not on the last one: a zone whose midpoint is within
  `3 × ATR(200)`-of-200-bars of its neighbour's midpoint is deleted as an overlap, and a
  bullish zone whose floor is closed below is deleted (lines 124-169). At most 15 survive per
  side (lines 143-144, 168-169).
- **Drawing** is deferred to `barstate.islast` (lines 173, 197), which is why the chart shows
  only the zones that are still alive, with their volume share of the surviving set (lines
  182, 206). The volume label is therefore not "volume at the block" but "share of the volume
  of the blocks that happen to be left" — it changes as zones die.

The post's "Ichimoku-like" framing is fair as a description of the picture: a filled band
between two averages, colour-coded by direction, is Ichimoku's cloud drawn with EMAs instead
of midpoints. What Ichimoku's cloud does not do is predict, and neither does this one — that
is the claim under test.

## The four claims, measured

Bar-by-bar replication in [`measure.py`](measure.py) (Pine's SMA-seeded EMA and RMA, the same
18-bar window, the same clamping, the same invalidation loop including its na holes and its
15-zone cap), run on 5-minute bars from Yahoo: ES 2026-10-07 to 2026-12-16 (13,409 bars, 436
up-crosses, 433 bullish zones, 318 first touches) and SPY 2026-09-23 to 2026-12-16 (4,557 bars,
121 up-crosses, 121 bullish zones, 82 touches). Intervals are moving-block bootstraps, 12-bar
blocks, 2,000 draws.

| Claim | ES 5m | SPY 5m |
| --- | --- | --- |
| C1 green cloud > purple cloud, 24 bars | green −1.30 bps (CI −3.51 to +0.80), purple −2.74 (−5.64 to +0.33), difference **+1.44** (CI −2.34 to +5.11) | green −1.71 (−8.43 to +4.59), purple −8.95 (−19.20 to +2.07), difference **+7.23** (CI −4.74 to +19.70) |
| C2 thicker cloud, stronger trend, 24 bars, direction-aligned | thin +0.23 (−0.59 to +1.09), mid −0.65, thick **+2.73** (+1.09 to +4.43) | thin +1.88, mid +1.68, thick +4.41 |
| C3 zone holds 24 bars after touch | zones **41.6%** (132/317), control 52.8% (168/318), diff −11.19 pp, z = −2.84, p = 0.0045 | zones **30.9%** (25/81), control 47.6% (39/82), diff −16.70 pp, z = −2.22, p = 0.027 |
| C4 forward return 24 bars after a flip | all flips −0.70 (CI −4.96 to +3.76); flips with price above its 200-bar mean −1.20 (CI −7.11 to +4.32); baseline −2.04 | all flips −13.74 (−26.72 to −2.80); uptrend flips **−23.65** (−48.67 to −6.04); baseline −5.58 |

Reading the table:

- **C1 is noise.** The green-minus-purple difference is positive on both instruments, which is
  the direction the post implies, but both intervals cross zero, and on ES the whole spread is
  1.4 bps — a fifth of a tick on a 7,878 index. A 24-bar horizon on 5-minute bars is two hours;
  two EMAs 13 periods apart have not said anything about the next two hours that the bar
  itself does not already contain.
- **C2 is the one claim with something behind it, and it is not what the post says.** Thick
  clouds do align with direction better than thin ones on ES (+2.73 bps at 24 bars, CI excludes
  zero; +4.32 at 48 bars, CI +2.13 to +6.85). But that is momentum measured with a momentum
  tool — it is the trend continuing, not the cloud causing it, and 4.3 bps is inside the
  round-trip cost of the instrument. The post's "thicker = stronger" is right about the
  description and empty as a signal.
- **C3 is backwards.** Zones are supposed to be where buyers step in. They break more often
  than a band of the same height anchored at the same bar's low, on both instruments, at
  p = 0.0045 and p = 0.027. The reason is visible in the construction: a bullish zone is
  created at the 18-bar low on an EMA up-cross and lives there until price closes below it, so
  a touch is a retest of a level that has already failed once. The volume share labels
  encourage exactly the wrong reading — a zone showing "74%" of the surviving volume looks
  stronger and is simply older.
- **C4 is the post's own favourite and the worst measured.** A purple-to-green flip is an EMA
  up-cross; on SPY, entering when one happens above the 200-bar mean returned −23.65 bps over
  the next 24 bars, with a CI that excludes zero (n = 64). On ES it is indistinguishable from
  the baseline. "Dip buying" on this trigger is buying after the bounce has already printed,
  in a sample where the flips cluster in falling tape.

The control in C3 deserves its caveat: it is geometry-matched, not event-matched — a band of
the same median height with its ceiling at the same bar's low, drawn without any EMA condition.
It answers "would an arbitrary band at this price have held better?", not "is the EMA-cross
selection informative after conditioning on everything else". The answer to the first question
is yes, and that is enough to reject the claim as stated.

![The indicator as its source draws it: green/purple EMA cloud, live order blocks, first touches marked](vob-es-5m.png)

![The four claims with their bootstrap intervals](claim_tests.png)

## In the MarketView engine

The recovered body runs unmodified through `server/pine.mjs` in 2.97 s on 13,409 bars and
produces the picture the source intends: 2 plots (the hidden EMA series), 1 fill for the cloud,
4 linefills and 12 lines for the surviving zones, and 30 labels. The cloud's colours are
correct — 5,935 bars green `#26BA9F`, 5,900 purple `#6626BA`, 99 black in warm-up — with
per-bar alpha from 0.05 to 1.00, so `color.from_gradient` with an `na` endpoint is handled.

One discrepancy, and it is visible on the chart: **labels whose price is na are kept instead of
dropped.** The script stores `na` holes in its arrays when a zone is invalidated (lines 135-141,
159-166) and then loops over the full array at the last bar (lines 176-194), so it calls
`label.new(bar_index, na, "⮜ NaN% (NaN)")` for every hole. TradingView draws nothing for an na
price. The engine emits 30 labels of which **26 are na-price ghosts reading "NaN% (NaN)"** —
one of them lands inside the plot area and can be seen in
[`engine-original.png`](engine-original.png) at the left of the green zone. A chart with 26
junk labels is a rendering defect, not a modelling one: the zones themselves are placed
correctly.

![The engine's own render of the unmodified script, ghost label included](engine-original.png)

Reproduce with [`engine_run.mjs`](engine_run.mjs) (counts and render) and
[`engine_probe.mjs`](engine_probe.mjs) (per-construct probes). Both write their output beside
them.

## What this does not show

- **No strategy.** The script is an indicator: it has no entry, exit or size. C3 and C4 are
  event studies on the indicator's own marks, not a backtest of a system, and no cost model is
  applied — the numbers are gross price moves in basis points.
- **One window, two instruments, one timeframe.** 60 days of 5-minute ES and SPY. A trend
  filter that fails here could work on daily bars or on a different regime; nothing in this
  folder speaks to that.
- **The volume numbers are untested.** The post does not claim anything about them and neither
  does this review; the observation that the share is computed over the surviving set is a
  reading of the code, not a measurement.
- **Nothing here is a statement about BigBeluga's other scripts.** This is one body with one
  hash.

## Reproduction

```bash
python3 measure.py --bars /tmp/es5m.json --label "ES 5m"  --out measure_es.json
python3 measure.py --bars /tmp/spy5m.json --label "SPY 5m" --out measure_spy.json
python3 plot.py     # vob-es-5m.png, claim_tests.png
node engine_run.mjs # engine_run.json, engine-original.png
```

Bars come from Yahoo's 5-minute chart endpoint with a browser user agent; the exact files used
are not committed, so the dates in the table above are the record of which window produced
these numbers. Every figure quoted in this README is a field in `measure_es.json` or
`measure_spy.json`.
