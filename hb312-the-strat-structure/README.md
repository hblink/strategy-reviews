# Hardwaybets 3-1-2 The Strat Structure — review and measurement

**Source status: open.** The TradingView page carries the OPEN-SOURCE badge and the body
was recovered intact on 2026-12-15 — 670 lines, Pine v6, 42,786 bytes, sha256
`e1b5df3d…70df1`, integrity check passed (version, single declaration, bracket balance, no
truncation, no NBSP). Everything below is a claim about that hash.

**Verdict in three sentences.** The script does what it says: it draws the range the trader
types, boxes the first inside swing high and low, marks every break of that box, prints the
2 box's risk-reward arithmetic, and refuses to name a trade. Measured as a rule rather than
a drawing — the range automated, the break taken at the next open, the range edge as the
target, the far side as the stop — the 2 does **not** reach the edge often enough to pay
for its own geometry on SPY daily bars: the realised 69.4% against the 74.2% the arithmetic
needs, mean **+0.07R, 95% interval −0.10 to +0.28, n = 121, verdict inconclusive**, and the
result is the same at every anchor length and on two other instruments. The tool is honest
about being a drawing tool; it is the *arithmetic it prints* that invites a claim the data
will not support.

![The chart published with the script](page.png)

## 1. What the script claims

Quoted verbatim from the page on 2026-12-15; the full claim inventory with the code reading
is in [claims.md](claims.md).

> "It does not give buy or sell signals, and it does not pick the range for you. It is a
> drawing and measuring tool for a structure that you define."

> "These are distances between levels on the chart and nothing more. They are not a
> forecast, a probability or a recommendation, and they leave out commissions, slippage
> and position size."

> "This is a charting tool for study. It makes no claim about results and is not investment
> advice."

So the author claims geometry, not edge, and names the gap himself. Two things in the
source are still worth measuring, because the script computes them and does not test them:

1. **The stop default.** `stopMode = "Past the big 3"` puts a long's stop one tick under the
   *bottom* of the range while the target is one tick over the *top*. A break of the 1's
   high happens near the top of the range, so risk ≈ the whole range and reward ≈ the
   remainder: the printed ratio comes out around **0.2–0.4 : 1**, and the hit rate the
   geometry needs is around **74%**.
2. **The absence of any filter.** One tick past the 1's edge is the only condition. No
   volume, no close-through, no time-of-day, nothing.

## 2. Against the notebook's doctrine

The doctrine source is the NotebookLM notebook **"Secrets of the Trading Pros"**
(`a37e3fda-4f93-41f3-a357-b8c2fb794299`, 19 sources: Coulling's *Complete Guide to Volume
Price Analysis*, Minervini's *Trade Like a Stock Market Wizard*, López de Prado's *Advances
in Financial Machine Learning*, the Deflated Sharpe and PBO papers, Manning's *Proven Chart
Patterns*, Chan, Hull, Natenberg). Five narrow questions were asked and their answers are
archived under [doctrine/](doctrine/); the quotes below are the notebook's, with the
chapter it names.

| Claim in the script | What the notebook says | Where |
| --- | --- | --- |
| The 2 box's printed R:R is the trade's arithmetic | "your reward/risk ratio must be greater than one to one (net of costs)" | Minervini, *TLASMW*, Ch. 13 "Risk Management Part 2" (chapter opens printed p. 291; the rules run printed pp. 295–301 / PDF pp. 310–316) |
| The same | "My goal is to maintain at least a 2:1 win/loss ratio… I shoot for 3:1" | Minervini, same chapter |
| The stop sits at the far side of the range | Minervini sets percentage stops (7%, 10% maximum) against entry, and argues against widening stops for volatility; no source places the stop at the base low | Minervini, *TLASMW*, Ch. 13; notebook answer q2 |
| A break needs nothing else | "the initial move higher up and through the ceiling level, has to be accompanied by strong and rising volume" and "A break out from such a price area on low volume, is a classic trap move by the insiders, and is often referred to as a 'fake out'" | Coulling, *VPA*, Ch. 7 "Support And Resistance Explained" (Figs 7.16 and following) |
| The tool marks a 2U/2D on a one-tick break | Coulling again requires "above average volume and a wide spread candle on the breakout from congestion" | Coulling, *VPA*, Ch. 12 "Equivolume Charts" |
| Breakouts fail often enough that the geometry must carry the edge | Minervini: timing is wrong "50 to 60 percent of the time on average"; the best pick 60–70% in a good market | Minervini, *TLASMW*, Ch. 13 |
| A measured target from range height is a probability | Manning's *Proven Chart Patterns* is seminar slides with no prose and no failure statistics; no source in the notebook gives a breakout failure rate | notebook answer q4 |
| One backtest on one instrument settles it | "Every backtest result must be reported in conjunction with all the trials involved in its production"; report N, V[SR], T, skew, kurtosis, PSR/DSR, PBO, MinBTL; "A trade count would overestimate the number of independent opportunities" | López de Prado, *AFML*, Ch. 14 §14.7.3 p. 205, Ch. 11 §11.5 p. 154, Ch. 14 §§14.3–14.6 pp. 196–202; Bailey & LdP, *Deflated Sharpe*, p. 2 and p. 8; *PBO*, §5.2 p. 23, §7 p. 29 |

Two of these bite hard. The default geometry fails the notebook's own floor (a ratio below
1:1 cannot have positive expectancy without a hit rate above 50%, and here it needs 74%);
and the one filter the doctrine insists on — volume — is absent from the script entirely.
So the volume overlay was run as a doctrine test rather than cited as an opinion.

## 3. The measurement

The published tool cannot be tested as written: it needs two typed prices and it declines to
take a position. The rule that the script *describes* can be tested. The reconstruction is
stated here in full and kept as a spec field, not a constant:

- **the 3** = the trailing 20-bar high-low range, ending one bar before the swing search
  (the script types it; sensitivity runs 10 and 40 bars);
- **the 1** = the first swing high and first swing low strictly inside that range, one
  candle on each side, a swing taken out before both are found is dropped, search only to
  the right of the range (v3.0 rule);
- **the 2** = a close through either edge of the 1, first break stands, a break of the other
  side before the range resolves replaces it, and the 1 expands when both sides are taken
  out and each has turned (v2.2 rule);
- **the trade** = entry at the next bar's open, target the range edge on the traded side,
  stop the opposite range edge (`past the 1` is a variant), time exit after 20 bars, 2 bps
  round trip, stop-first when a bar touches both.

Data: London Strategic Edge v3 export, SPY daily, 2016-12-15 to 2026-12-14, 2,512 bars,
adjusted, dataset `ab08027da3592f63`.

| Side | n | reached the edge | needed (net of costs) | mean net R |
| --- | --- | --- | --- | --- |
| 2U long | 66 | 75.8% | 79.0% | +0.165 |
| 2D short | 55 | 61.8% | 68.4% | −0.051 |
| both | 121 | 69.4% | 74.2% | **+0.067** |

**Deciding statistic:** mean net R per break **+0.07R, 95% block-bootstrap interval
[−0.10, +0.28]**, n = 121, tail share 0.57 → **inconclusive**. The interval covers zero, so
this sample neither supports nor refutes the rule; what it does refute is the idea that the
printed ratio is comfortably met — every side falls short of its own break-even rate.

![The study](study.png)

**Book vs benchmark, identical bars, same costs.** One position at a time, marked to market
daily: **+37.1%** total, Sharpe 0.44, max drawdown −20.7%, 101 trades, in the market 24% of
days. Buy and hold SPY: **+208.6%**, Sharpe 0.72, max drawdown −33.4%. The book takes a
quarter of the risk and earns a fifth of the return; the raw-return comparison is not the
question, and the Sharpe comparison — the one that respects the smaller risk budget — also
does not favour the rule.

**The volume overlay (Coulling's test).** Splitting the same 121 breaks on the volume of the
signal bar against the median of the twenty bars before it: breaks on ≥1.5× volume reach the
edge **72.0%** of the time (n = 25, mean **−0.087R**); lighter-volume breaks **68.8%**
(n = 96, mean **+0.107R**). The doctrine's confirmation filter does not survive contact with
this tape; if anything the heavy-volume breaks did worse.

**Deflation (López de Prado's requirement).** PSR on the per-event R series 0.843; **DSR with
N = 9 readings 0.242**, against the 0.95 bar. The study's own variants are the trials: at
N = 9 the best-looking reading is what a search of nine produces by chance, and this one does
not clear the bar.

**Every reading tried** ([sensitivity.csv](sensitivity.csv)):

| Variant | events | mean net R | 95% CI | verdict |
| --- | --- | --- | --- | --- |
| literal: 20-bar anchor, stop past the range | 121 | +0.067 | [−0.10, +0.28] | inconclusive |
| slower anchor: 10-bar range | 128 | +0.039 | [−0.09, +0.23] | inconclusive |
| wider anchor: 40-bar range | 108 | −0.025 | [−0.09, +0.04] | inconclusive |
| stop past the 1 | 121 | −0.010 | [−0.15, +0.15] | inconclusive |
| break 10 bps through the edge | 108 | +0.063 | [−0.12, +0.30] | inconclusive |
| the 1 never expands | 120 | +0.058 | [−0.10, +0.26] | inconclusive |
| QQQ, same dates | 138 | +0.006 | [−0.13, +0.13] | inconclusive |
| IWM, same dates | 129 | −0.040 | [−0.17, +0.08] | inconclusive |

A conclusion that survives every reading is a finding; this one does not appear in any of
them, and the sign of the point estimate flips with the anchor and the instrument. That is
the answer: **a choice, not a finding.**

## 4. What the engine computed

The published script was run through MarketView Terminal's own Pine engine on 2,513 Yahoo
SPY daily bars with the typed levels set to 480 / 440 and then with the start line on. It
parses and draws — 16 boxes, 25–29 lines, 56–69 labels, the 2U/2D marks included — so the
picture is the product's, not an approximation of it. With the default inputs (both prices
0) the engine correctly draws nothing but the note asking for prices, which is the script's
own guard working.

Because the tool takes no positions, parity was measured on a **mechanical strategy** that
implements the same state machine ([parity-strategy.pine](parity-strategy.pine)), run on the
identical bars the Python design used (LSE export dumped to JSON, 2,512 bars).

| | Python design | Pine broker |
| --- | --- | --- |
| trades | 101 | 152 |
| total return | +37.1% | +20.3% |
| max drawdown | −20.7% | −23.5% |
| win rate | 76.2% of book trades | 44.7% |
| profit factor | — | 1.25 |
| buy and hold, same bars | +208.6%, −33.4% | +208.0%, −33.4% |

On the **74 entries both engines take**, the fill price agrees to the cent and the side
agrees in 98.6% of cases — the swing, box and break detection is implemented twice and
lands in the same place. The ledgers then diverge on *which* signals become trades: the
design skips a signal that arrives while a position is open, and the Pine broker fills a
bracket intrabar and can queue a second fill for the same signal, so it takes 152 trades
where the book takes 101. Both underperform buy-and-hold by an order of magnitude, which is
the only conclusion the parity run is asked to carry.

## 5. What is not claimed

- **Not a verdict on the author's judgement.** The script never claims an edge and says so
  twice. What is measured here is the arithmetic it prints.
- **Not the tool's own range.** The 3 is typed by a human who is looking at a chart; a
  trailing high-low range is one reading of that intent, and it is the field the sensitivity
  table moves.
- **No out-of-sample test, no walk-forward, no parameter optimisation.** Every variant is
  published, which is what makes DSR at N = 9 meaningful.
- **One instrument class, daily bars, one decade.** SPY, QQQ and IWM are the same asset
  class; the result says nothing about futures, FX or intraday.
- **Fill mechanics are modelled, not measured.** A bar that touches both levels is scored a
  loss, gaps fill at the open, and 2 bps is charged per round trip; none of that is a
  simulation of queue position or impact.

## 6. Recomputing it

The record is [record.json](record.json) (checksum `b572e824ea5572e4`), validated against
the desk's schema, carrying the 121 per-event R values, their breakeven probabilities, sides
and outcomes, so the headline and the interval can be recomputed without the data or the
model. The code that produced it is [code/strat.py](code/strat.py) (detector and barrier
evaluation) and [code/run_strat312_study.py](code/run_strat312_study.py) (the runner);
both are verbatim copies of `marketview-research` at the commit that ran this study, where
the design is registered as `strat_structure_barrier`.

```bash
git clone https://github.com/hblink/marketview-research && cd marketview-research
export LSE_API_KEY=...                      # free plan, daily bars
.venv/bin/python scripts/run_strat312_study.py
```

Two cheaper checks need neither the data nor the key:

```bash
# the record's schema, its field-by-field numeric consistency, and its checksum
python -m mvr.desk.cli verify /path/to/hb312-the-strat-structure/record.json
# this folder's tests, against the copies here
python -m pytest tests -q                   # 10 passed
```

The tests hold the detector to the source's rules: the 1's high is a local high strictly
under the range top and its low a local low strictly above the bottom; every fill is the next
bar's open; a break of one tick is recorded and a turn-back replaces it; a bar that takes out
both sides is decided by its close; the round trip is charged twice over; a bar touching both
levels is scored a stop; inverted geometry yields no 2 box; the book never holds two positions;
and the published headline, interval and target share come back out of `record.json`'s own
per-event arrays.

Files: [source.pine](source.pine) · [provenance.json](provenance.json) ·
[claims.md](claims.md) · [study.md](study.md) · [study.png](study.png) ·
[record.json](record.json) · [sensitivity.csv](sensitivity.csv) ·
[parity-strategy.pine](parity-strategy.pine) · [parity.png](parity.png) ·
[parity-ledger.json](parity-ledger.json) · [doctrine/](doctrine/) · [code/](code/) ·
[tests/](tests/)
