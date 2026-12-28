# Dual-clock squeeze: two compressions or one?

**Verdict: inconclusive on all three tapes.** The joint signal of the two posts is
rare, its interaction with either clock alone is not separated from zero, and the
book it produces cannot be distinguished from the same directions placed on random
dates. This is a study of two posts, not a validated system.

| Tape | Bars | Joint events | Interaction (bps) | 95% CI | Trades | Net | Buy and hold | Deflated Sharpe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GC=F 1h, 2y | 11,433 | 26 | −1.28 | [−106.68, +95.32] | 13 | −0.81% | +36.68% | 0.046 |
| GC=F 1d, 10y | 2,515 | 12 | −11.41 | [−270.28, +210.02] | 5 | +1.83% | +216.78% | 0.119 |
| SPY 1d, 10y | 2,513 | 2 | +145.08 | [−68.57, +378.77] | 1 | +0.95% | +227.14% | 0.132 |

Records: `record-gc-f-1h.json` (checksum `830af400a03bd0b5`), `record-gc-f-1d.json`
(`6a7e3f19b737e1dc`), `record-spy-1d.json` (`869a921574add2f1`), each with the figure
of the same name. Pine: `code/dual-clock-squeeze.pine`. Reference implementation:
`code/dual_clock.py`. Figure script: `code/make_figures.py`.

## 1. What the two posts actually claim

**Post one** — [@DEMOCRACIAVST](https://x.com/DEMOCRACIAVST/status/2137187565832950090),
Japanese, 132 followers, 2,815 views, 45 bookmarks, 27 Dec 2026. Translated: *"I will
say it as many times as it takes: this shape is the strongest. The method is simple —
put out two SMAs, periods 200 and 20. From the point where the two stick together,
when they start moving in the same direction, that is the chance to take a big move."*
The attached chart is XAUUSD 1H: SMA200 in blue, SMA20 in orange, an ellipse around
the section where the two averages converge near 4,375, then a purple arrow down
labelled 約$124下落 — roughly a $124 fall.

What the post supplies: a state (glued), a direction rule (both slopes agree), and a
picture. What it does not supply: an entry bar, an invalidation, a stop, an exit, a
sample, or a single number beyond one charted move. Its implicit claim is that the
convergence carries information about the size of the next move.

**Post two** — [@_zheergen](https://x.com/_zheergen/status/2137427268100407668),
Chinese, 12.3k followers, 882 views, 28 Dec 2026. Translated summary: a $697 indicator
sold abroad, *Squeeze Pro*, attributed to John Carter of Simpler Trading, has been
reproduced free in three Pine v5 scripts at
`SailleshPawar/squeeze-pro-tradingview-versions`. The post lists six features:
volatility compression from Bollinger plus Keltner with three compression grades;
a momentum histogram; an EMA 8/21/34 trend filter; a FIRE marker when compression
releases with trend and momentum agreeing; ATR-based pullback guidance; a status
panel. It also states plainly that this is an independent reconstruction and may
differ from the commercial algorithm.

The second post is more honest than most promotional threads — it names the licence
position (third-party reconstruction) and its own uncertainty. But it is still a
claim without a sample: no trade count, no period, no benchmark.

## 2. Prior art, read at the source

Cloning the repository rather than trusting the thread: `SqueezePro_TradingView.pine`
implements `insideKC(mult) => upperBB <= upperKC(mult) and lowerBB >= lowerKC(mult)`
with KC multipliers **1.0 / 1.5 / 2.0** for high / mid / low compression, a
`ta.linreg(src - meanPrice, length, 0)` histogram, and `launchNow = level == 0 and
level[1] > 0` for the FIRE marker. Note the direction of that multiplier: a *smaller*
multiplier is a *tighter* channel, so 1.0 is the tightest squeeze — the opposite of
what a reader might assume from the labels. The rulebook in the same repository adds
the discretionary layer the thread does not mention: enter near the mean, inside the
8/34 zone, scale out at 2 and 3 ATR, skip "messy" setups.

So the second post's real content is a compression *state machine* with a release
event and a trend filter. The first post's real content is a different compression —
of the trend's own separation, not of price around a mean. **They compress different
quantities**, and neither post asks for both. That gap is the study.

## 3. What the primary texts say

Neither family of rule is settled by the books this study was read against. Three
readings matter, and they point the same way.

**The nearest doctrinal relatives are preconditions, not triggers.** Minervini's
Volatility Contraction Pattern — contraction from left to right across 2–6
contractions, volume drying up, entry above the pivot of the tightest contraction on
expanding volume — makes compression a *precondition*; the trigger is a pivot plus
volume, not the release itself. Grimes treats compression as discretionary (inside
bars, converging ranges, a range under 25% of the prior range) and enters on the
breakout *or* early in the base. He also critiques Bollinger bands for the "balloon"
effect and prefers Keltner channels at 2.25 ATR around a 20 EMA — a direct critique of
clock two's Bollinger leg.

**On moving-average convergence specifically, the texts argue against it rather than
merely omitting it.** Nison covers the golden and dead cross, and notes that some
traders require both averages to slope the same way, but advises against trading a
moving average without candlestick confirmation. Grimes, on the exact object of post
one, says moving-average slope *"does not test out well in quantitative testing"*, and
that MA lengths are arbitrary, which makes them poor stop levels. Manning's *Proven
Chart Patterns* carries the opposite rule outright — *"Cross + Hold… Buy!"* — with
*"Cross but price doesn't hold above. Don't buy"* as the rejection case and an exit on
a trendline break *before* the averages cross. Proximity of the averages is a condition
to be confirmed by holding, not a compression to be traded on release.

**The measurement literature sets a floor this study cannot clear.** Aronson documents
the mechanical dual-moving-average crossover and warns that searching across MA
lookback pairs produces highly correlated rules whose best backtest overstates the
future; his "data miner's mistake" is explicit that data mining does not work when the
sample is too small. Bailey and López de Prado's Deflated Sharpe Ratio, Chan's
data-snooping and minimum-backtest-length sections, and López de Prado's *Advances in
Financial Machine Learning* Chapter 11 bear on the same question, and the trade-count
floors are conventional: Douglas 20 trades, Grimes 20–30 (50 before changing rules),
Vince 30 for normal-approximation limits, Chan's minimum backtest length. The hourly
book's 13 trades sit **below that floor**, which is a stronger statement than "wide
interval".

The sources also disagree in a way that matters here: Minervini refuses to widen stops
for volatile names; Grimes insists stops must respect pattern geometry and be widened
(with size cut) or they get hit by noise. A study that fixes a 20-bar time exit sits
between the two and satisfies neither.

Three momentum papers sit behind the direction leg and use no moving averages at all:
Moskowitz–Ooi–Pedersen, Jegadeesh–Titman, and George–Hwang, whose 52-week high beats
past-return momentum on its own — a single anchor outperforming a composite, which is
this study's own warning restated from the other side.

The 25-event gate was chosen as a power argument before the run and happens to match
what the measurement literature demands. It was not derived from these books.

## 4. The design

Neither post's rule can be tested as written, so the study tests the *joint* claim
neither makes, as a 2×2 factorial:

- **Clock one, trend separation.** `sep = |SMA20 − SMA200| / ATR14`, ranked against
  its own trailing 250 bars as a percentile (0 = as glued as anything in the window).
  Compressed at rank ≤ 0.20. Two readings are carried: *release* (the first bar out
  of compression) and *state* (every bar still glued), because the post says "from
  the point where they stick together" and never says "the first bar after".
- **Clock two, volatility compression.** Bollinger(20, 2, population σ) inside
  Keltner(20, 1.5 × mean true range) — the classic TTM threshold, one of the three
  grades the repository ships.
- **Direction.** Both average slopes agree in sign, and price sits on that side of
  both averages.
- **Cells.** both / trend only / volatility only / neither. Every bar's forward
  return over the horizon is signed by that bar's own direction, so a cell mean is an
  edge per event rather than long-only drift.
- **Deciding statistic.** The interaction, `mean(both) − mean(trend) − mean(vol) +
  mean(neither)`, with a circular block bootstrap of horizon-length blocks, 4,000
  replicates, seed 7. This is the only statistic that answers "is the pair worth more
  than the parts". Single-clock contrasts are reported beside it.
- **Pre-registered rules.** The literal configuration was fixed from the two posts
  before the run; a joint cell holding fewer than 25 events may not produce a
  verdict; every variant is declared so the trial count is the grid size.

## 5. What the bars said

**Gold hourly, two years.** The joint cell is 26 events out of 5,134 analysed bars —
0.5%. The interaction is −1.28 bps with an interval spanning 200 bps: the tape cannot
distinguish the claim from zero. Cell means are all positive and similar (both
+12.4, trend only +4.5, volatility only +16.0, neither +6.8 bps), which is the
signature of a directional drift rather than a compression effect. The book takes 13
trades, nets −0.81% against +36.68% for buy and hold, and the timing null — the same
13 directions placed on random dates — beats it at the 41.5th percentile, i.e. the
real dates are *typical* of random ones, not better.

**Gold daily, ten years.** 12 joint events, 5 trades, +1.83% against +216.78%. The
interaction is −11.41 bps [−270.28, +210.02]. The volatility clock alone shows
+73.88 bps [−29.97, +185.06] — not separated, but the largest single-clock number in
the study, and worth a follow-up that does not require the trend clock to fire.

**SPY daily, ten years.** 2 joint events and 1 trade. A one-trade book cannot decide
anything; the interval (+145.08 bps, [−68.57, +378.77]) is reported and the verdict
is inconclusive by the pre-registered rule.

Raw return is the wrong scoreboard here: the book holds a position for 260 of the
11,433 hourly bars in the literal reading (13 trades of 20 bars), so it *must* lose a
raw-return comparison against a fully invested benchmark. The deciding statistics are
the interaction and the Sharpe of the book, and the book's Sharpe is −0.118, 0.106 and
0.131 against buy-and-hold's 0.757, 0.755 and 0.742.

## 6. Sensitivity: nine configurations per tape

Interaction in bps, 95% bootstrap interval, joint-cell event count. Every row was
evaluated before the verdict was written; the count is in each record's trial ledger
and the whole grid is in `sensitivity.csv`.

**GC=F 1h**

| Variant | Interaction | CI | Joint events | Trades | Net | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| literal | −1.28 | [−106.68, +95.32] | 26 | 13 | −0.81% | inconclusive |
| slower (500-bar rank, 40-bar hold) | +38.34 | [−43.15, +115.53] | 54 | 18 | +11.53% | inconclusive |
| faster (120, 10) | +116.02 | [−52.61, +218.12] | 6 | 5 | +3.25% | inconclusive |
| no price-side filter | −2.12 | [−104.54, +89.10] | 27 | 14 | −1.26% | inconclusive |
| tight squeeze (KC 1.0) | −15.60 | [−174.80, +57.47] | 9 | 4 | −0.31% | inconclusive |
| wide squeeze (KC 2.0) | −14.81 | [−108.00, +67.22] | 20 | 14 | −1.53% | inconclusive |
| looser glue (rank 0.30) | −13.76 | [−111.76, +54.43] | 27 | 13 | −7.86% | inconclusive |
| releases within 3 bars | −5.84 | [−77.56, +68.10] | 58 | 21 | +2.37% | inconclusive |
| state reading | −3.73 | [−41.98, +31.59] | 178 | 52 | +5.85% | inconclusive |

**GC=F 1d**

| Variant | Interaction | CI | Joint events | Trades | Net | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| literal | −11.41 | [−270.28, +210.02] | 12 | 5 | +1.83% | inconclusive |
| slower | −545.13 | [−1548.47, −173.78] | 8 | 3 | −21.06% | inconclusive (thin) |
| faster | — | — | 0 | — | — | refused: empty joint cell |
| no price-side filter | −36.44 | [−278.32, +166.53] | 12 | 5 | +1.83% | inconclusive |
| tight squeeze | — | — | 0 | — | — | refused: empty joint cell |
| wide squeeze | −133.74 | [−302.89, +63.49] | 15 | 7 | −0.90% | inconclusive |
| looser glue | −155.24 | [−480.98, +97.13] | 9 | 5 | −6.74% | inconclusive |
| releases within 3 bars | −132.24 | [−346.87, +84.58] | 22 | 8 | +0.56% | inconclusive |
| state reading | −84.91 | [−339.48, +160.47] | 23 | 7 | −4.55% | inconclusive |

**SPY 1d**

| Variant | Interaction | CI | Joint events | Trades | Net | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| literal | +145.08 | [−68.57, +378.77] | 2 | 1 | +0.95% | inconclusive |
| slower | +349.11 | [+26.78, +776.75] | 11 | 2 | +8.90% | inconclusive (thin) |
| faster | — | — | 1 | — | — | refused: empty cell |
| no price-side filter | +130.40 | [−91.18, +358.25] | 2 | 1 | +0.95% | inconclusive |
| tight squeeze | — | — | 0 | — | — | refused: empty cells |
| wide squeeze | +326.71 | [+81.20, +587.40] | 8 | 4 | +5.95% | inconclusive (thin) |
| looser glue | −133.30 | [−267.11, +21.45] | 2 | 1 | −1.50% | inconclusive |
| releases within 3 bars | +164.20 | [−56.92, +412.96] | 4 | 1 | +0.95% | inconclusive |
| state reading | +44.13 | [−150.96, +237.42] | 23 | 8 | +16.17% | inconclusive |

Three rows in this grid have intervals that exclude zero — two positive on SPY
(11 and 8 events), one negative on gold (8 events). All three are blocked by the
pre-registered minimum of 25 joint events, and their signs disagree with each other
and with the literal readings on the same tapes. That pattern is what data-mining
bias looks like from the inside: the grid does not contain a finding, it contains a
search.

## 7. Pine versus Python on identical bars

The rule was re-implemented in Pine and run through a Pine engine on the same bar
files, with the hold matching each spec.

| Tape | Pine trades | Pine return | Pine maxDD | Python trades | Python return | Python maxDD |
| --- | --- | --- | --- | --- | --- | --- |
| GC=F 1d | 5 | +1.76% | 5.87% | 5 | +1.83% | 6.42% |
| SPY 1d | 1 | +0.95% | 0.50% | 1 | +0.95% | 1.83% |
| GC=F 1h | 14 | +1.18% | 4.30% | 13 | −0.81% | 4.31% |

Daily tapes agree trade for trade and on dates. The hourly tape does not: Pine enters
one extra trade at bar 386, before Python's 450-bar warm-up (200 for the slow SMA plus
250 for the rank window) has completed, because the engine's `ta.percentrank`
produces a value on a partial window where `rolling(250, min_periods=250)` refuses.
That single trade moves the book from −0.81% to +1.18% and flips its sign. A result
that flips on one warm-up bar is not a result; it is a warning about the size of the
book, and it is the most useful thing the parity test produced.

The drawdown differences are the same story in the other direction: Pine marks equity
bar by bar, the Python book charges costs on the entry and exit bars only.

## 8. What to ship, and what it is not

Ship the indicator as a **research tool**, not a system:

- SMA20/SMA200, ATR14, separation ranked over 250 bars, glued at rank ≤ 0.20.
- Bollinger(20, 2) inside Keltner(20, 1.5), with the 1.0 and 2.0 grades as inputs.
- Both clocks released on the same bar, both slopes agreeing, price on that side.
- Invalidation: the release bar loses price-side or slope agreement. Exit: slope
  agreement breaks, price crosses to the wrong side, or compression returns.
- A 450-bar warm-up enforced identically in Python and Pine, or the two engines will
  disagree by a trade.

What it is not: a validated edge, a reproduction of Squeeze Pro (clock two is one of
its three grades and none of its momentum or EMA logic), a rule supported by the
primary texts (they contain neither family), or a system that beat buy and hold on any
tape here.

The honest next step, if any, is the one the volatility clock alone suggests: the
gold daily record's volatility-only contrast (+73.88 bps, [−29.97, +185.06]) is the
largest single-clock number in the study and does not need the trend clock to fire.
That is a hypothesis for a new study, not a result from this one.

## 9. Limits

- Two instruments, three tapes, one decade at most. Nothing here generalises to an
  effect.
- The joint cell is rare by construction (0.5% of hourly bars, 0.5% of gold daily
  bars): the study is underpowered by design, and says so rather than widening the
  rule until it fires.
- The thresholds (0.20 rank, 5-bar release window, 20/10-bar hold, KC 1.5) were fixed
  from the posts before the run, but they are choices; the grid prices them and no
  variant survives.
- Costs are a flat 2 bps per side. Gold futures and SPY do not share a spread, and
  the hourly series is not the executable book.
- Reality Check and the Probability of Backtest Overfitting are named by the
  measurement literature and not implemented here; only the deflated Sharpe is
  computed.
- The baseline cell still contains bars sitting inside a compression that never
  released, which makes the contrast conservative rather than generous.
- Buy and hold is not a fair raw-return benchmark for a rule invested 2.3% of the
  time; the Sharpe and interaction comparisons are the ones that decide, and they
  agree with each other.
- The reference implementation reproduces the cell counts, the cell means and the
  interaction coefficient exactly, and lands within 0.15 percentage points of each
  recorded book return, because the recorded books charge costs on a bar series while
  the script charges them per trade.

## 10. Reproducing it

`code/dual_clock.py` is self-contained (numpy and pandas only) and takes a JSON bar
file with `date`, `open`, `high`, `low`, `close` keys:

```bash
python code/dual_clock.py bars_gcf_1h.json --symbol GC=F --interval 1h --horizon 20
python code/dual_clock.py bars_gcf_1d.json --symbol GC=F --interval 1d --horizon 10
python code/dual_clock.py bars_spy_1d.json --symbol SPY  --interval 1d --horizon 10
python code/make_figures.py record-gc-f-1h.json record-gc-f-1h.png
```

The bar files are Yahoo Finance series: GC=F hourly over two years (11,433 bars,
2024-12-29 to 2026-12-28), GC=F daily over ten years (2,515 bars) and SPY daily over
ten years (2,513 bars). The bootstrap interval is drawn from 4,000 circular block
replicates of horizon-length blocks with seed 7; a different generator will land
within a point or two of the published bounds, which is why the records, not the
script, are the authority.
