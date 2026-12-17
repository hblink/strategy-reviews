# Stochastic RSI, range gated

Stochastic RSI is the oscillator range traders reach for: it saturates at 0 and 100 far more
often than RSI reaches 30 or 70, so on a quiet chart it produces a steady supply of
oversold-and-turning readings. The rule under test here is the usual one — fade the edge of a
range when %K crosses back out of an extreme — measured on USDJPY and EURUSD hourly bars from
2017 to 2026, with a regime gate that requires the market to actually be ranging.

**Verdict: no positive expectancy in any variant, on either pair, gated or ungated.** The range
gate does real work — it roughly halves the loss on USDJPY, from −0.85 to −0.42 pips a signal —
but it turns a bad signal into a less bad one, not into an edge, and the 95% interval still
spans zero. On EURUSD the gated rule is indistinguishable from zero (−0.11 pips, t = −0.26).
The band variant, the one closest to how range traders describe the setup, fires 31 times in
ten years on USDJPY and 12 times on EURUSD: too rare to evaluate at all.

The indicator in this folder is a working Pine v6 implementation of the gated reading. It is
shipped because the gate is worth having on a chart — it tells you when the oscillator's
readings mean anything — not because the signals pay.

![Stochastic RSI signals gated to the range regime, USDJPY H1](stochrsi-chart.png)

## The claim under test

The construction is Chande & Kroll's (*The New Technical Trader*, 1994):

    StochRSI = (RSI − lowest RSI over n) / (highest RSI over n − lowest RSI over n)

scaled to 0–100, smoothed to %K and %D. They designed it because plain RSI spends long stretches
compressed between 20 and 80 and stops discriminating; normalising it against its own recent
range forces it to visit both ends. That is the property that makes it attractive to range
traders, and also the property that makes it fire constantly.

The usage tested, in the words a range trader would use: *when price is ranging, buy as %K
crosses up through %D while oversold, sell as it crosses down while overbought.* Four readings
of that sentence were measured, plus the doctrine's own reading:

| Variant | Rule |
| --- | --- |
| `cross` | %K crosses %D with %K previously below 20 (long) or above 80 (short), **range gate required** |
| `cross_all` | the same crosses with no gate, i.e. the indicator used as published |
| `level` | %K crosses back up through 20 / down through 80, gate required |
| `band` | a `cross` or `level` signal **and** price in the outer 10% of the Donchian channel, gate required |
| `trend` | no gate; crude trend confirmation: oversold cross only when price is above its 200-bar mean, overbought only below |
| `trend_doc` | no gate; StockCharts' own condition, translated to H1: oversold cross only when the 240-bar mean (ten days) is above the 1,440-bar mean (sixty days), overbought only when it is below |

The last two variants exist because the doctrine does not endorse the range reading. StockCharts'
ChartSchool page on StochRSI calls it "an indicator of an indicator", a second derivative of
price, warns that it produces "more good signals and more bad signals" than RSI, and recommends
confirming with trend. Measuring only the range reading would have tested a usage the sources
argue against; measuring both is the honest comparison. The crude version is kept alongside the
faithful one because the difference between them turns out to matter (see below).

## Doctrine

| Source | What it says about this indicator |
| --- | --- |
| Chande & Kroll, *The New Technical Trader* (1994) | the definition above; the motive is RSI's saturation, not a claim about ranges |
| StockCharts ChartSchool, *Stochastic RSI* | indicator of an indicator; 80/20 levels, 50 centreline; whipsaws; use trend confirmation (10-SMA against 60-SMA) and other analysis |
| Minervini, *Trade Like a Stock Market Wizard*, ch. 4 (p. 56), via the reference notebook | oscillators look accurate in hindsight; extremes persist for months; buying oversold against a trend is "risky business" |
| Manning, *Proven Chart Patterns*, via the reference notebook | the "Bottom (Stochastics)" panes are reproduced blank, with no commentary on them |

The reference notebook for this series is *Secrets of the Trading Pros* (NotebookLM
`a37e3fda-4f93-41f3-a357-b8c2fb794299`, twenty sources, consulted 2026-12-17). It **contains no
StochRSI construction, parameters or study** — asked directly it returns nothing on the
indicator — so the definition is cited from Chande & Kroll and the usage from ChartSchool. What
the library does contain is the case against oscillators as triggers, which is the case the
measurement ends up supporting: the corpus says the oscillator locates and does not time, and
the bars agree.

That leaves a tension worth stating plainly. ChartSchool's recommended use is trend
confirmation, which is the opposite of fading a range. If the doctrine is right, the
trend-confirmed rule should beat the range reading, and it does not — but the two proxies for
"confirm with trend" give different answers, which is worth reporting rather than smoothing over.
With the crude proxy (price above its 200-bar mean) the trend rule is the worst in the study on
USDJPY: −0.97 pips a signal, t = −4.04. With ChartSchool's actual condition — the ten-day mean
above the sixty-day mean — it improves to −0.63 (t = −2.56) and, inside trending bars, becomes
indistinguishable from zero (−0.10, t = −0.27). That is precisely what the doctrine promises: it
stops you fading a trend. What it does not do is earn anything. In the bars that *are* ranging it
loses 1.15 pips a signal (t = −1.93), because the filter has no opinion about ranges and the
crossing carries no information there either. On EURUSD the faithful version is flat everywhere
(−0.03 pooled, +0.30 in trending bars, t = 0.88). The doctrine's advice is sound risk management,
not an edge, and the measurement says the same thing about the range reading.

## Design decisions

Every number below depends on these choices, so they are listed rather than buried.

| Choice | Value | Why |
| --- | --- | --- |
| RSI | 14, Wilder | the length in every published description |
| Stochastic window | 14 | ditto; 10 and 20 tested in the sensitivity table |
| %K, %D | SMA 3, SMA 3 | Chande & Kroll's smoothing; the 0–100 scale of the smoothed series |
| Range test | ADX(14) < 20 **and** Donchian(96) width ≤ its trailing 2000-bar 40th percentile | two independent conditions: no directional pressure, and a channel narrow against its own recent history. The percentile makes the test scale-free, so the same 40 works on a 150-yen pair and a 1.10 pair |
| Donchian length | 96 bars (about four trading days on H1) | long enough to be a range, short enough to move |
| Trend regime | ADX ≥ 25 | a clean separation from the range ceiling of 20; bars between 20 and 25 are neither |
| Entry | next bar's open | the signal is known only at the close of the bar that produces it |
| Exit | 15-pip stop, 15-pip target, or 12 bars | symmetric bracket so the hit rate is interpretable, horizon roughly half a trading day |
| Both levels touched in one bar | stop assumed first | conservative: it cannot flatter the rule |
| Costs | none in the record | the record measures signal information; at a 1.6-pip round trip every cell below gets 1.6 pips worse |
| Confidence intervals | block bootstrap, 24-bar blocks, 4,000 iterations | hourly returns are serially dependent; i.i.d. resampling would understate the interval |

The regime gate is deliberately computed from the bar's own close, with no future data: the
percentile ranks today's width against the previous 2,000 widths, so a bar's regime flag is
known when the bar closes.

## What the bars say

Sixty-one thousand nine hundred and seventy-seven hourly bars per pair, 2017-01-01 to
2026-12-17, London Strategic Edge data, UTC. USDJPY spends 18.0% of its bars in the range
regime and 46.0% in the trend regime; EURUSD 17.4% and 48.0%.

Chande & Kroll's motive is easy to confirm before any signal is tested: RSI sits at or beyond
20/80 on 1.6% of USDJPY bars, while %K sits at or beyond 20/80 on 50.7% of them (EURUSD 1.2%
and 50.8%), and is pinned at exactly 0 or 100 on 7.2% of bars. The normalisation does what it
says: it guarantees the oscillator spends its time at the extremes a range trader wants to
fade, on a chart that may not be ranging at all. That is the mechanism behind the signal count
below, and behind the need for a gate.

The baseline matters, because a rule that goes long and short equally inherits the drift of the
bars it trades. Twelve-hour forward returns, no signal:

| Regime | USDJPY mean (pips) | t | EURUSD mean (pips) | t |
| --- | --- | --- | --- | --- |
| all bars | +0.97 | 4.72 | +0.11 | 0.74 |
| range regime | **+1.88** | 4.17 | +0.20 | 0.57 |
| trend regime | −0.05 | −0.15 | −0.77 | −3.90 |

A passive long inside the range regime earned 1.88 pips per twelve hours on USDJPY over this
decade. The gated StochRSI rule earned −0.42. The signals are not merely unprofitable, they are
2.3 pips *worse than doing nothing* in exactly the regime they are designed for, which is the
signature of an entry that systematically buys the top of a range's wiggle and sells its bottom.

![Mean 12-hour forward return per signal, by regime](stochrsi-result.png)

USDJPY:

| Variant | n | mean (pips) | 95% CI | t | hit | PF |
| --- | --- | --- | --- | --- | --- | --- |
| `cross`, gated | 1,232 | **−0.42** | −1.14 … +0.28 | −1.02 | 48.5% | 0.94 |
| `cross_all`, ungated | 7,463 | **−0.85** | −1.20 … −0.51 | −5.05 | 47.2% | 0.89 |
| `level`, gated | 1,046 | −0.27 | −1.05 … +0.49 | −0.62 | 49.7% | 0.96 |
| `band`, gated | 31 | −0.31 | −3.28 … +2.67 | −0.12 | 51.6% | 0.96 |
| `trend`, crude (200-bar mean) | 3,699 | −0.97 | −1.48 … −0.43 | −4.04 | 46.9% | 0.87 |
| `trend_doc`, 10 vs 60-day means | 3,572 | −0.63 | −1.16 … −0.11 | −2.56 | 48.1% | 0.92 |

EURUSD:

| Variant | n | mean (pips) | 95% CI | t | hit | PF |
| --- | --- | --- | --- | --- | --- | --- |
| `cross`, gated | 1,180 | −0.11 | −0.99 … +0.81 | −0.26 | 50.1% | 0.98 |
| `cross_all`, ungated | 7,521 | −0.03 | −0.36 … +0.30 | −0.19 | 50.4% | 1.00 |
| `level`, gated | 1,043 | −0.05 | −1.03 … +0.86 | −0.12 | 49.9% | 0.99 |
| `band`, gated | 12 | +5.00 | — | +1.17 | 66.7% | 2.00 |
| `trend`, crude (200-bar mean) | 3,738 | −0.10 | −0.57 … +0.37 | −0.42 | 49.9% | 0.99 |
| `trend_doc`, 10 vs 60-day means | 3,655 | −0.03 | −0.56 … +0.47 | −0.13 | 50.5% | 1.00 |

Three things to read out of those tables.

**The gate is the only part that works.** On USDJPY the ungated indicator loses 0.85 pips a
signal across 7,463 signals; requiring a range halves that to 0.42. The improvement is not a
filtering artefact of a smaller sample — the ungated rule is significantly negative (t = −5.05),
and its worst cell is the bars that are neither ranging nor trending (−1.25 pips, t = −4.41,
derived as the residual of the three buckets). StochRSI signals in the transition zone between
a range and a trend are the worst trades in the study, which is what you would expect if the
indicator is a locator: it says "edge of a range" precisely when the range is about to stop
being one.

**The exit mix is not a stop-hunting story.** Of the 1,232 gated USDJPY signals, 569 hit the
stop, 537 the target and 126 ran out the horizon. A 15-pip bracket that resolves roughly half
each way with no drift is what a coin-flip entry looks like; the loss comes from the small
asymmetry in the middle, not from stops being picked off.

**EURUSD is flat, and flat is not a defence.** −0.11 pips a signal with an interval spanning
±1 pip is a rule that does nothing, and the sensitivity table below shows the sign flipping
freely with parameter changes. A rule that is noise on one pair and negative on another is not
a rule with an edge that this sample failed to detect.

## Sensitivity

Each row re-runs the gated `cross` variant with one thing changed, on both pairs. The point is
not to find a profitable cell — with ten variants per pair, one of them will look good by
accident — but to see whether the sign is stable.

| Change | USDJPY mean (n) | t | EURUSD mean (n) | t |
| --- | --- | --- | --- | --- |
| literal 14/14/3/3, h = 12 | −0.42 (1,232) | −1.02 | −0.11 (1,180) | −0.26 |
| faster stochastic, 10 | −0.57 (1,412) | −1.50 | −0.31 (1,392) | −0.81 |
| slower stochastic, 20 | −0.83 (1,050) | −1.88 | **+0.43** (1,018) | 0.94 |
| levels 30/70 | −0.27 (1,535) | −0.74 | −0.03 (1,472) | −0.09 |
| horizon 6 bars | −0.29 (1,232) | −0.77 | −0.32 (1,180) | −0.83 |
| horizon 24 bars | −0.43 (1,232) | −1.02 | −0.17 (1,180) | −0.39 |
| ADX ceiling 15 | −0.12 (479) | −0.18 | **+0.64** (449) | 0.93 |
| ADX ceiling 25 | −0.70 (1,951) | −2.13 | **+0.38** (1,898) | 1.16 |
| no range filter | −0.81 (7,217) | −4.68 | −0.06 (7,267) | −0.32 |
| no stop or target | −0.50 (1,232) | −0.36 | +0.14 (1,180) | 0.12 |

The `no range filter` row is not quite the `cross_all` variant: it runs the same crosses through
the gate machinery with the thresholds switched off, so the 2,000-bar warm-up still drops out
where the width percentile is undefined. That is the 7,217 against 7,463 signals, and the reason
its mean (−0.81) differs slightly from the ungated table (−0.85).

USDJPY is negative in all ten. EURUSD changes sign three times and none of the positive cells
clears t = 1.2. That is the noise signature: an effect that exists would not care whether the
stochastic window is 14 or 20.

The one pattern worth naming: relaxing the ADX ceiling to 25 makes USDJPY *more* negative
(−0.70, t = −2.13), because it admits the transition zone described above. Tightening it to 15
makes the loss disappear by shrinking the sample to 479 signals. Neither is a strategy.

## Why the band variant cannot be judged

`band` was the closest thing in the study to the setup as range traders describe it — price at
the outer tenth of the channel *and* the oscillator turning. It produced 31 USDJPY signals in
ten years and 12 on EURUSD. The EURUSD cell shows +5.0 pips a signal, which is exactly what
eight targets and four stops out of twelve produces; its interval is uncomputable at that size
and the number means nothing. Reporting it as a finding would be the error this series exists
to catch. The variant is unusable at H1 on these pairs: it needs a faster trigger or a lower
timeframe, and a rule that needs re-specification before it can be measured is not yet a rule.

## Engine parity

The indicator was run through this repository's Pine engine (revision `434ae82`) on the last
20,000 USDJPY bars, and its signals compared with the Python reference that produced the record.
`pine-strategy.mjs` refuses indicators, so parity calls `evaluatePine` with `allowStrategy:
false` and reads the hidden plots directly (`parity.mjs`, `compare_parity.py`).

| | Python | Pine | identical |
| --- | --- | --- | --- |
| long signals | 177 | 180 | **177** |
| short signals | 226 | 229 | **226** |
| range-regime bars | 3,593 | 3,640 | 3,593 of 20,000 |

Every Python signal appears in Pine. Pine adds three longs and three shorts, all inside the
first 2,094 bars, where the Python percentile is undefined because its 2,000-bar window is not
full yet and `ta.percentrank` is not so patient. The regime flags differ on 47 bars: those 39
warm-up bars, plus 8 bars where the Donchian width sits one rank above the ceiling and pandas
reads 0.4005 while Pine's integer percentrank reads 40 and passes `<= 40`. Neither difference
changes a measurement: the Python gate cannot open during the warm-up at all, so the six extra
signals have no counterpart in the record, and the boundary bars are 8 out of 20,000.

The %K series agrees to 1e-5 at the 99th percentile. Thirty-six bars differ by more than five
points, maximum 58.8, and all of them are cases where the 14-bar RSI range collapses to a few
tenths and the ratio jumps — the flat runs at 0 and 100 in the chart above are the same
behaviour, not a drawing fault. It is a known instability of the normalised form, and it is why
the indicator's own table shows the regime rather than the oscillator alone.

## Using the indicator

`stochrsi-range.pine`, Pine v6, `overlay=false`. It draws %K and %D with the 20/50/80 levels,
shades the bars where the range gate passes, marks signals, and shows a small table with the
current regime, ADX, width percentile and gate state.

| Input | Default | Note |
| --- | --- | --- |
| RSI length / Stochastic length | 14 / 14 | the published construction |
| %K / %D smoothing | 3 / 3 | ditto |
| Overbought / Oversold | 80 / 20 | |
| Require a range regime | on | turn off to reproduce the ungated variant |
| ADX length / ceiling | 14 / 20 | |
| Donchian length | 96 | |
| Width percentile lookback / ceiling | 2000 / 40 | the scale-free half of the gate |
| Signal | `cross` | `cross`, `level`, `band` |
| Display | shading, levels, table on | |

Alerts: "StochRSI range long" and "StochRSI range short", both gated. The hidden plots
`sigLong`, `sigShort`, `inRange`, `kRaw`, `dRaw` exist for parity tests and are not drawn.

Read it as a locator. The shading tells you the oscillator's readings are meaningful; the
signal tells you price is at an extreme of a range that is still narrow. What the measurement
says it does not tell you is where the next twelve hours go.

## What would change the verdict

- **A range-continuation filter.** The transition-zone result (−1.25 pips, t = −4.41) says the
  losing trades are ranges that end. Anything that predicts a range surviving its next twelve
  hours — a volatility term structure, an options-implied range, a session effect — is the
  missing half, and it is not in the price bars used here.
- **A lower timeframe with the band variant.** 31 signals in ten years is not a sample. M15 or
  M5 with the same gate would give a testable count, at the cost of spread dominating a 15-pip
  bracket.
- **Costs.** They cannot rescue a negative mean. At a 1.6-pip round trip the best gated USDJPY
  cell is −2.0 pips and the EURUSD cell −1.7, so the rule is not close enough for execution
  quality to matter.

## Limits

Two pairs, one venue, hourly bars, no costs, no tick-level fills. The range definition is itself
a parameter and the sensitivity table is the honest response to that, not a defence. Ten
variants per pair were tried; at that trial count a single cell with t ≈ 1.2 is what noise
produces, which is why no cell is called a finding. The stop-first convention makes the
bracketed results slightly pessimistic and the unbracketed ones unaffected. Nothing here
measures whether the indicator is *useful* as a descriptive tool — only whether its signals pay.

## Files

| File | Contents |
| --- | --- |
| `stochrsi-range.pine` | the indicator, Pine v6 |
| `stochrsi_study.py` | builds the series, runs the five variants, writes `record.json`, `signals-*.csv` and the chart |
| `make_figures.py` | draws both figures from `record.json` |
| `record.json` | every number quoted above, per instrument, per variant, per regime, plus the sensitivity table |
| `signals-usdjpy.csv`, `signals-eurusd.csv` | one row per gated `cross` signal: time, side, %K, ADX, regime flags, outcome in pips, exit type |
| `parity.mjs` | runs the indicator through the terminal's Pine engine |
| `compare_parity.py` | aligns Pine's plots with the Python reference, writes `parity.json` |
| `parity.json` | the parity result above, with the disputed timestamps |
| `bars-usdjpy-1h-20k.json.gz` | the 20,000-bar engine slice, so parity can be re-run without a data key |
| `fetch_bars.py` | pulls the full history from London Strategic Edge, one calendar year per request |
| `stochrsi-chart.png`, `stochrsi-result.png` | the two figures |
| `claims.md` | each claim in this review with its status |
| `provenance.json` | sources, hashes, parameters, engine revision |
| `post.md` | the 280-character summary |

## Reproduce

```bash
python3 fetch_bars.py                       # writes data/USDJPY_1h.csv, data/EURUSD_1h.csv
python3 stochrsi_study.py                   # writes record.json, signals-*.csv
python3 make_figures.py                     # writes both PNGs
node parity.mjs && python3 compare_parity.py  # writes parity.json
```

`stochrsi_study.py` reads both CSVs from `data/` and takes `--out`, `--chart`, `--horizon`,
`--stop` and `--target`; the defaults are the literal run and reproduce the record exactly.
