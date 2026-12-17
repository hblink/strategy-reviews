# Gotobi / Tokyo-fix USDJPY short

A short-only USDJPY rule that sells at the 09:55 JST Tokyo fix on the Japanese
settlement dates (5th, 10th, 15th, 20th, 25th, 30th and month end) and buys back an
hour later. It arrived as an MQL5 expert advisor posted to r/ai_trading on 2026-12-17
by u/EAForexLab, in a repository that ships no TradingView script at all.

Two things follow from that. The Pine in this folder is a **reconstruction written from
the MQL5**, not a port of published Pine, and every number below comes from bars I
measured myself rather than from the author's screenshots. The rule is real and the
gross effect is real; the round-trip cost on USDJPY is the same size as the effect, and
that is where the published profit factor goes.

## What the code actually does

Read from `source/ForexLAB_TokyoFix_USDJPY.mq5` (716 lines, v1.10), not from the README:

| Element | Value |
| --- | --- |
| Instrument | USDJPY, short only, one position |
| Tokyo date | UTC+9 calendar date |
| Eligible days | day-of-month 5, 10, 15, 20, 25, 30 or the last day of the month |
| Weekends | skipped, never rescheduled (`IsTradingDay` returns false on Sat/Sun) |
| Japanese holidays | **not** filtered |
| Entry | first tick 00:55–01:10 UTC with spread ≤ 2.0 pips |
| Exit | first tick at/after 02:00 UTC, one hour later |
| Stop | 15 pips above entry bid, mandatory, no target |
| Size | 0.5% of equity on that stop, lot cap 1.0, margin cap 30% |

The Tokyo fix is struck at 09:55 JST, which is 00:55 UTC, so the entry window *is* the
fix and the exit is the hour after it. On H1 bars that collapses to: enter at the close
of the 00:00 UTC bar, exit at the close of the 01:00 UTC bar, 15-pip stop live in between.

## Doctrine

The reference library for this series is a NotebookLM notebook, *Secrets of the Trading Pros*,
twenty sources. It was re-authenticated on 17 December 2026 and **contains nothing on the Tokyo
fix or Gotobi**: asked directly it returns no citations, and its Harris volume is a summary
that never reaches benchmark mechanics. The doctrine below is therefore cited from the primary
papers — not because the library was unreachable, as an earlier draft of this section said, but
because it is silent on this instrument. What it did supply is the multiple-testing standard
applied in [AUDIT-NOTEBOOK.md](AUDIT-NOTEBOOK.md), which is harsher on the headline than the
cost test is.

- Ito & Yamada, *Puzzles in the Tokyo fixing in the forex market: order imbalances and
  bank pricing*, Journal of International Economics 109 (2017) 214–234, NBER WP 22820.
  Three findings matter for this rule: Tokyo fix price spikes are more frequent than at
  the London fix; **customer orders are predictably biased toward buying the foreign
  currency** into the fix; and announced fixing prices sit above the median transaction
  price in the window, i.e. the fix is not a fair sample of the hour around it. The paper
  also reports that calendar effects matter for the fixing rate and the price path around
  it, which is the academic form of the gotobi claim.
- FSB, *Foreign Exchange Benchmarks*, final report, 30 September 2014 — the window and
  fixing mechanics the rule is trading.

Read together, the flow into 09:55 JST is dollar-buying; the rule does not trade that
flow, it trades the hour after it, when the pressure stops. The measured asymmetry
supports the direction: the same rule taken long loses 3.69 pips per trade (in-sample
t = −5.97, out-of-sample t = −4.20) while the short side earns 1.64 gross.

## What the bars say

USDJPY H1, 62,192 bars, 2016-12-18 to 2026-12-17, UTC, from London Strategic Edge.
558 trades, one per eligible Tokyo day, 15-pip stop, no costs:

| | Gross | Net, 2.0 pips round trip |
| --- | --- | --- |
| Trades | 558 | 558 |
| Win rate | 52.9% | 44.3% |
| Mean per trade | **+1.64 pips** | **−0.36 pips** |
| t-statistic | 3.06 | −0.67 |
| Total | +917 pips | −199 pips |
| Profit factor | 1.42 | 0.93 |
| Max drawdown | 135 pips | 368 pips |

The gross edge is not noise: +1.64 pips a trade with a t of 3.06 over ten years, and it is
positive in nine of the eleven calendar years (2016 is a two-trade partial year). But the
breakeven round-trip cost is
**1.64 pips**, and a one-hour USDJPY round trip on an ECN account costs about 1.0 pip of
commission (7 USD per 100k per side), 0.6 of spread and 0.2–0.4 of slippage at 01:00 UTC
— 1.8 to 2.0 pips. Above 1.5 pips of cost the rule is a losing system, and at the cost a
retail account actually pays it loses 199 pips over ten years.

The intervals say the same thing less dramatically. Bootstrap 95% on the gross mean is
[+0.63, +2.69] pips, which excludes zero; on the net mean at 2.0 pips it is [−1.37, +0.69],
which does not. The defensible claim is therefore that the gross effect is real and the
net result is indistinguishable from zero — not that the strategy is proven to lose.

One qualification, added after the library was re-authenticated. A t-statistic asks whether
the mean is positive, not whether it is the best of nineteen attempts. Deflating the same
result for the nineteen variants in the grid gives a deflated Sharpe of **0.64** against the
0.95 threshold Bailey and López de Prado use, and the sample that would separate it from
selection at that trial count is **11,236 trades** against the 558 available. The gross edge
clears the cost test; it does not clear the selection test. `audit/dsr.py` recomputes both.

![Cumulative pips, gross and net](gotobi-equity.png)

## The repository's own numbers do not line up

`metadata.json` records net profit 401.28, profit factor 1.77, 264 trades, max balance
drawdown 6.92%, on a 2022-01-01 to 2026-11-12 run with **zero commission and zero swap**.
The screenshot in the Reddit post shows profit factor 1.82, net 647.73, the same 264
trades, and drawdowns of 9.88% (balance) and 10.66% (equity). Two different runs are being
described as one result, and the difference is larger than any rounding.

Running the same rule on H1 bars over exactly their window gives **271 trades** against
their 264 — the entry timing agrees — but a gross profit factor of **1.32**, not 1.77, and
−99 pips once 2.0 pips of cost is charged. The gap between 1.32 and 1.77 is the part their
tick-level tester and broker fills add and my H1 approximation cannot reproduce; the part
their backtest leaves out is the cost, and the cost is larger.

## Enhancements: what the thread asked for, measured

The thread's critique was better than the post. Each request was implemented in both the
Pine and the Python reference and measured on a 2017–2023 in-sample window with 2024–2026
held out, all at 2.0 pips of cost:

| Variant | In-sample mean | t | Out-of-sample mean | t |
| --- | --- | --- | --- | --- |
| Faithful (EA as written) | −0.44 | −0.76 | −0.17 | −0.14 |
| + weekend shift to Friday | −0.23 | −0.46 | −0.75 | −0.70 |
| + New Year skip | −0.44 | −0.76 | −0.27 | −0.23 |
| + 200-hour trend filter | −0.51 | −0.58 | −0.95 | −0.42 |
| + ATR ceiling 60 pips | −0.35 | −0.62 | +0.04 | 0.03 |
| All four ("Enhanced") | −0.16 | −0.20 | −1.19 | −0.56 |
| All four, holding three hours | +0.64 | 0.53 | −0.07 | −0.02 |
| Faithful, taken long (control) | −3.42 | −5.97 | −4.33 | −4.20 |

Sixteen filter combinations were run; **not one is positive in both halves**. The variants
that look best in sample are the ones that look worst out of sample, which is the usual
signature of fitting noise. The weekend shift the thread asked for is mechanically right —
a Gotobi day on a Saturday is settled on the Friday — and it adds 213 trades, but it does
not add edge. What does survive is the direction: long is decisively negative in both
halves, so the short side is carrying whatever signal exists.

The honest verdict is therefore **not** "the strategy is fake". The anomaly is measurable
at +1.64 gross pips a trade; it is simply smaller than the cost of harvesting it at retail,
and no filter tested here changes that. It becomes interesting only for someone paying less
than about 1.2 pips round trip, or trading it in size against a flow they can see.

## Engine accuracy

The Pine was run through MarketView Terminal's own Pine broker on the last 20,000 H1 bars
(2023-09-28 to 2026-12-17) and checked against the independent Python reference:
178 of 178 entries identical in timestamp and price, 131 of 178 exits identical, and the
47 that differ are all cases where the engine ignores a stop that was touched inside the
bar. That overstates the run by 34.7%. Four engine defects, each with a minimal repro, are
in [ACCURACY-REPORT.md](ACCURACY-REPORT.md).

![Pine broker run, last 180 bars](gotobi-pine-h1.png)

## Files

| File | What it is |
| --- | --- |
| `gotobi-tokyofix.pine` | Pine v6 reconstruction: faithful mode plus the enhanced toggles |
| `gotobi_reference.py` | independent Python recomputation, cost and enhancement grid |
| `trades.csv` | 558 trades, 10 years, gross and net pips, stop or time exit |
| `record.json` | every number quoted here, with the windows and the intervals |
| `claims.md` | the post and thread claims, each marked verified, observed or unverified |
| `provenance.json` | repository revision, EA hash, bar source and window, engine revision |
| `ACCURACY-REPORT.md` | the Pine broker parity run and the four defects |
| `AUDIT-NOTEBOOK.md` | the review checked against the NotebookLM library, and the deflated Sharpe |
| `audit/dsr.py` | deflated Sharpe and minimum track record, read from `record.json` |
| `reddit-reply.md` | the reply written for the thread, with the numbers it quotes |
| `gotobi-cost-ladder.png` | the cost ladder figure used as the post image |
| `plot_post.py` | renders that figure from `record.json` |
| `causality.json` | prefix runs at 82%, 93%, 97% — 147/147, 166/166, 173/173 entries identical |
| `bars-usdjpy-1h-20k.json.gz` | the 20,000-bar slice the engine was given |

Reproduce: `python3 gotobi_reference.py --bars usdjpy_1h.csv --mode faithful --costs 2.0`,
then `node scripts/pine-strategy.mjs gotobi-tokyofix.pine bars.json USDJPY 1h out.png`
from the terminal repository.
