# Weinstein Stage Analysis — review and v2

**Script:** [Weinstein Stage Analysis](https://www.tradingview.com/script/FliTL63W-Weinstein-Stage-Analysis/), © iLanat8, MPL-2.0, open source, Pine v6.
**Read:** 2026-12-16. **Source sha256:** `69b7a7a0ac649578652b009833a81c41435b38e80fa2054bbcfc96931a77a00f` (110 lines, 6,431 bytes). Every claim below is a claim about that hash; the author may edit the script tomorrow.
**Doctrine:** NotebookLM notebook `a37e3fda-4f93-41f3-a357-b8c2fb794299`, "Secrets of the Trading Pros", 19 sources. Six narrow questions, answers archived in `doctrine/` exactly as returned.

**The original source is not redistributed in this folder.** The review cites it by line number and hash; `weinstein-stage-analysis-v2.pine` is the derivative and carries the MPL-2.0 notice.

## The honest summary

This is a careful piece of work by someone who knows what he did not build. The article discloses the lookahead, discloses that stages 1 and 3 are residual states rather than Weinstein's phases, and lists seven things the script does not compute. A review that "exposes" those would be reviewing the description, not the code.

What the code does not do is implement the stage definitions its own citations point at. Weinstein's book is not in the notebook — the notebook's authority for these stages is Minervini, who adopts Weinstein's four stages and gives Stage 2 a mechanical qualifier (the Trend Template) and, crucially, defines Stage 1 and Stage 3 as price behaviour around a **flattening** 40-week average. The script tests neither flattening nor range. Its stage 1 is "not stage 4", its stage 3 is "not stage 2", and a pullback inside a healthy advance is labelled distribution.

The v2 script fixes the repainting, implements the stages as the doctrine defines them, and adds the two missing context measures the sources actually quantify. It does not turn the indicator into a trading system, and nothing here measures an edge.

## What the author claims, and what the code does

| Claim, quoted | Verdict |
|---|---|
| "Stage 2 is confirmed when the entire candle body is above the moving average plus the selected percentage band, and the moving average is rising" | **True of the code.** Line 60. Note this is stricter than the doctrine, which asks for price above the average, not a body clear of a band. |
| "bars that no longer satisfy the Stage 2 condition are classified as Stage 3 until a qualifying Stage 4 condition occurs" | **True, and the central defect.** Lines 66–67. Minervini's Stage 3 requires the average to lose momentum and roll over; the script's requires only that the last strict test failed. |
| "In this implementation, Stage 3 represents the transitional state following an advancing phase. It does not independently prove institutional distribution" | **True and unusually candid.** The author knows. It still mislabels a Stage 2 base as distribution, which the doctrine explicitly forbids. |
| "This version requests higher-timeframe values using lookahead enabled" | **True.** Line 75, `lookahead = barmerge.lookahead_on` on the current value, not the previous one. |
| "historical stage transitions must not be interpreted as confirmed, non-repainting entry or exit signals" | **True, and it is a property of the code, not a caveat about the market.** |
| "does not calculate or confirm: relative strength… breakout or breakdown levels… volume expansion" | **True.** None of the three appears in the 110 lines. |

## Findings

**F1 — the mapping repaints, and the disclosure is accurate.** Line 75 requests `calcWeinstein()` with `lookahead_on` and no offset. On a daily chart every bar inside a week sees that week's final close, open and average, so Monday's colour is Friday's information. The v2 script requests the previous completed stage bar (`close[1]` inside the security expression, `lookahead_on`), which is the pattern that makes history and real time identical.

**F2 — stages 1 and 3 are not the doctrine's stages.** Lines 66–69 make each the complement of the other. Minervini, *Trade Like a Stock Market Wizard*, ch. 5:

> "During stage 1, the stock price will move in a sideways fashion with a lack of any sustained price movement up or down. The stock price will oscillate around its 200-day (or 40-week) moving average. During that oscillation, it lacks any real trend, upward or downward."

> "Price volatility around the 200-day (40-week) moving average line is common as many stocks in stage 3 bounce below and above the 200-day average several times while topping out. The 200-day moving average will lose upside momentum, flatten out, and then roll over into a downtrend."

Two tests are missing from the original: the average is **flat** (not rising, not falling), and price is **near** it. v2 adds both, with the band and a slope tolerance as inputs.

**F3 — a pullback inside Stage 2 is labelled Stage 3.** Once `trend == "upward"` (line 61), every bar that fails the strict body-above-band test becomes 3 until Stage 4 fires. Minervini names this case and rejects it:

> "During these basing periods, the stock will basically go sideways for a while, as if it's catching its breath before making the next push higher. This sideways price is not to be confused with a stage 1 phase. The stock is now in a stage 2 uptrend, stair-stepping higher from base to base."

If it is not stage 1, it is not stage 3 either. v2 keeps the state at 2 while the slow average is still rising and price has not lost it.

**F4 — body-above-band delays Stage 2 by construction.** The doctrine's criterion is the close above the average with the average rising. Requiring the whole body to clear average-plus-5% means a stock must already be 5% above an average that has already turned. This is a defensible conservatism, but it is the script's choice, not Weinstein's, and the article presents it as the rule. v2 keeps the band for stages 1 and 3 (where tolerance is the point) and uses the close for stages 2 and 4, with `stageModel = "legacy"` to reproduce the original exactly for comparison.

**F5 — the two measures the sources actually quantify are absent.** Volume and relative strength are named in the article's limitations. The doctrine is more specific than the article admits, and less numeric than a coder would like:

- Minervini's Trend Template gives exact thresholds: price above the 150-day and 200-day averages, the 150 above the 200, the 200 rising for at least a month, price above the 50-day, at least 30% above the 52-week low, within 25% of the 52-week high, and an IBD relative strength rank of at least 70.
- Neither Minervini nor Coulling gives a numeric volume threshold. Coulling is explicit that VPA is "an art and not a science"; Minervini asks for expanding volume at a pivot without a percentage, and measures base contraction against a 50-day average.
- The IBD rank is licensed data. A benchmark ratio is a proxy, and v2 labels it as one.

v2 implements the six bar-computable Trend Template checks as a 0–6 score in the Data Window (0–7 with the RS proxy on), and volume expansion as a separate boolean. The multiplier defaults to 1.0 — "above average" — because that is as far as the sources can be quoted.

**F6 — `trend` is never reset, so the state is sticky by accident.** Line 57 declares it empty and only ever assigns it inside the two confirmation branches. That is what makes F3 systematic rather than occasional.

**F7 — minor rendering defect.** Line 95 passes real `high`, `low` and `close` with an `na` open when bar colouring is off. v2 passes `na` for all four.

## What v2 changes, in order of importance

1. Non-repainting higher-timeframe mapping (F1).
2. Stage 1 and 3 require a flat average and proximity to it (F2).
3. A pullback inside an advance stays Stage 2 (F3).
4. Close-based stage 2/4 confirmation, with `legacy` mode retained (F4).
5. Trend Template score, volume context, optional RS proxy (F5).
6. Labels and alerts gated on `barstate.isconfirmed`; a score-threshold alert.

## Measured, in the terminal's own engine

The script was run through MarketView Terminal's Pine engine (`server/pine.mjs`), not read and guessed at. Two questions, two answers, both on 2,511 daily bars from Yahoo via the terminal's data path, AAPL and NTRS, 2016-12-16 to 2026-12-16. Numbers in `parity.json`.

**Is `legacy` a faithful reproduction?** Yes, exactly. With `stageModel = "legacy"`, `slowLen = 30` and the band at 5%, v2's stage series is identical to the original's on **2,511 of 2,511 bars, on both symbols**. The reproduction is not approximate, which is what makes the next comparison meaningful: any difference below is the doctrine model, not a transcription error.

**What does the doctrine model change?** Same slow average (40 stage bars), same band, only the stage logic differs:

| | AAPL | NTRS |
|---|---|---|
| Bars where the two models disagree | 666 (26.5%) | 859 (34.2%) |
| … doctrine says 2, original says 3 | 373 | 401 |
| … doctrine says 3, original says 2 | 0 | 0 |
| Stage 3 bars, original | 669 | 663 |
| Stage 3 bars, doctrine | 82 | 58 |
| Stage transitions, original | 72 | 79 |
| Stage transitions, doctrine | 26 | 18 |

The asymmetry is the finding. Every disagreement runs one way: the original calls an advance "distribution", never the reverse, because its stage 3 is the complement of its stage 2. On AAPL that is 373 sessions — fifteen months of trading — painted as a topping phase while the 40-week average was still rising. The original also changes state 2.8× more often on AAPL and 4.4× more often on NTRS, which is the whipsaw the residual-state design produces and the doctrine's flat-average test suppresses.

![AAPL, doctrine model, last 180 daily bars](doctrine-aapl.png)

What this does **not** say: nothing here measures returns. Fewer stage-3 labels is not a better signal, and no backtest was run. The claim is narrow and checkable — the original's stage 3 is not the phase its citation describes, and the difference is large enough to see on a chart.

## The book arrived — and it is a summary

The notebook now holds a 20th source, *Stan Weinstein's Secrets For Profiting In Bull and Bear Markets*. It is a **Bookey summary**, not the book: the notebook's own answer says so, and the citations come back as "Chapter 4 | Quotes From Pages -187", which is the summary's format. That matters for what follows. A summary can be quoted; it cannot be checked against Weinstein's own sentences, and the page numbers it gives are the summary's.

What it does pin down, and the previous review could not:

- "Eschew stocks below their 30-week moving averages."
- "Do not trust lackluster volume on breakouts."
- "A substantial increase in volume is essential, ideally more than double the previous average trading levels."
- Buying a breakout above a base while the stock is "still below its declining 30-week MA" is named as a common amateur mistake.

So the operative average is Weinstein's **30-week**, not the 40-week line Minervini adds, and stage 2 is a **breakout**, not merely a position above a rising average. v2 now has a third model, `weinstein`, that requires the close to clear the prior base's high (`baseLen`, default 30 stage bars) while the 30-week average rises, with the volume rule as a switch.

### Three models, same bars, same engine

Share of bars in each stage, AAPL and NTRS, 2,511 daily bars:

| Model | AAPL s2 | AAPL s3 | NTRS s2 | NTRS s3 | Transitions AAPL / NTRS |
|---|---|---|---|---|---|
| Original | 48.4% | 26.6% | 31.7% | 26.4% | 72 / 79 |
| doctrine (Minervini, 40w) | 69.9% | 3.3% | 53.1% | 2.3% | 26 / 18 |
| weinstein structural (30w + breakout) | 64.6% | 3.0% | 51.4% | 4.5% | 23 / 20 |
| weinstein + 2× volume (50-bar avg) | 7.4% | 0.6% | 14.1% | 0.8% | 15 / 13 |
| weinstein + 2× volume (10-bar avg) | 0.0% | 0.0% | 14.1% | 0.8% | 13 / 13 |

Two findings, and the second is the one worth keeping.

**The structural reading agrees with Minervini.** Add the breakout and drop the average to 30 weeks, and stage 2 lands within 5 points of the doctrine model on both symbols, while stage 3 stays near 3%. The two authorities are describing the same object, as Minervini says he is.

**The numeric volume rule does not survive contact with weekly bars.** Taken literally — "more than double the previous average" — AAPL has **no stage 2 at all in ten years** against a 10-bar volume average, and 7.4% against a 50-bar one; stage 1, the "basing" label, swells to 59–67% of the sample. NTRS keeps 14%. A rule that turns a decade-long uptrend into a permanent base is not a rule that can be applied as written, and the summary gives no window, no reference period, and no definition of "average". The script therefore makes volume a switch (`requireVolForStage2`), reports it as evidence, and this table is the argument for leaving it off by default.

Full numbers: `parity-three-models.json`, `sensitivity.json`.

## What this review does not establish

- **No strategy backtest.** The indicator was compiled and run (see above), which settles whether it loads and what it labels. It does not settle whether trading stage 2 beats holding, and no such test was run.
- **No measured edge.** No backtest was run. Nothing here says stage 2 outperforms stage 4, and the notebook's own measurement sources (Bailey & López de Prado on deflated Sharpe and PBO) are the reason not to assert it from a chart.
- **The RS proxy is not the IBD rating.** It is a benchmark ratio above its own 52-bar average, closer to Mansfield than to Minervini's criterion 8.
- **The Weinstein source is a summary, not the book.** The corpus now holds a Bookey summary of *Secrets for Profiting in Bull and Bear Markets*. Its rules can be quoted and implemented, but nothing here checks Weinstein's own sentences or page numbers, and the volume rule in particular is the summary's paraphrase.

## Doctrine questions

| File | Question | Answer | Citations |
|---|---|---|---|
| `q1_stage_definitions.json` | Lifecycle stages, criteria per stage, and whether any source defines basing/topping as a range around a flattening average | 11,237 chars | 34 |
| `q2_trend_template.json` | Minervini's Trend Template, thresholds and order | 3,306 chars | 8 |
| `q3_volume_confirmation.json` | Volume behaviour on a breakout, with thresholds | 7,741 chars | 38 |
| `q4_relative_strength.json` | RS criteria; George & Hwang and Jegadeesh & Titman evidence | 10,543 chars | 36 |
| `q5_false_breakouts.json` | Failure rates, false breaks, confirmation delays | 9,081 chars | 30 |
| `q6_measurement_and_costs.json` | What a small-sample test must report; realistic equity costs | 11,974 chars | 32 |
| `q7_weinstein_stages.json` | Weinstein's stage criteria, from the book now in the notebook | 13,000 chars | 20 |
| `q8_weinstein_breakout.json` | His stage 2 buy rules: base, resistance, volume, RS, stop | 14,000 chars | 24 |
| `q9_weinstein_ma_volume.json` | The 30-week average's slope, and volume in stage 1 vs the breakout | 13,000 chars | 22 |

Each JSON carries the answer, the question as asked, and the notebook's own `cited_text` with source ids, so a quotation here can be traced to the page without trusting this repository.

## Files

- `weinstein-stage-analysis-v2.pine` — the derivative, MPL-2.0, header lists every change.
- `claims.md` — the article's claims quoted with verdicts, one line of evidence each.
- `provenance.json` — retrieval record and both hashes.
- `doctrine/` — six answers as returned, plus readable `.md` renderings.
- `parity.json` — engine output for both symbols: parity check, stage counts, transitions, disagreement.
- `doctrine-aapl.png` — the v2 doctrine model rendered by the terminal's own chart engine.
- `parity-three-models.json`, `sensitivity.json` — the three-model comparison and the volume-rule sensitivity behind the tables above.
