# An independent read of the engine comparison

The comparison of the MetaTrader 5 evidence set against this study was put to `glm-5.4`
through the OpenAI-compatible proxy (16,000 token budget, medium reasoning) on 2026-12-18, with
the five questions and the bundle's observed facts in the prompt. Its answer is reproduced
verbatim below, then annotated where it is wrong or unsupported. The study adopted its one
recommendation, the cost sweep, which is now section 6 of [paper.md](paper.md).

The prompt asked: does anything in the evidence set contradict the port's MQL5 semantics, does
the zero-cost model invalidate the pass rates, what is the epistemic status of the comparison
with the article, what single change is worth making, and are there active contradictions.

## Verbatim answer

**1. MQL5 semantics.** Nothing in the evidence set shows a port error, and nothing in it could:
the fill engine and compiler internals are black boxes. The only MQL5 semantics the port depends
on are the SplitMix64 arithmetic, reproduced via 16-bit limbs in float64 and parity-checked,
and "decide on bar i, act at bar i+1's open", which the study enforces with
`process_orders_on_close=false`. That is exactly and only "same direction on the same bar, entry
for entry". Everything else in the advisor's native behaviour lives in the tester's black box,
so the study's restricted fidelity claim is the honest maximum: unproven but plausibly correct,
and correctly scoped.

**2. The zero-cost model.** The omission does not invalidate the pass rates; it slightly
understates the study's own conclusion and overstates profitability. Every one of the 443 trades
per pass is a round trip with zero cost, and with the article's own settings each one pays a
spread plus a commission, so annualised that is a material negative carry: the best seed's
Sharpe falls further below the deflated hurdle and the DSR gap widens. Pass rates barely move
and move the same way, so the headline survives and is, if anything, conservative.

**3. Epistemic status of the article comparison.** Unproven, not wrong. The study explicitly
disclaims reproducing the article's numbers. The evidence set cannot verify that "open prices
only, symbol spread, 0.08 USD/lot" describes what the tester actually did, only that the article
reported those settings. The comparison is a labelled non-claim; there is nothing to invalidate.

**4. The one change.** Add a cost sweep: rerun the same 200 searches of 500 passes on the same
bars at three cost levels - the article's reported settings, a realistic gold spread, and a
stress multiple - and report how the three pass rates, the DSR rejection count and the best
seed's Sharpe move. If the pass rates at the higher bars collapse, sharpen the headline; if they
barely move, say so and stop carrying the "no spread term" disclaimer as a live caveat.

**5. Active contradictions.** None. The evidence set contradicts nothing in the study. It
confirms the platform facts the study leans on (EX5-only compiler, MQL5 trade APIs in the
shipped standard library, the tester as a separate binary) and is silent on everything
execution-related. Every limitation in the study is a failure of support, not a contradiction.

## Where it is wrong

**The spread arithmetic.** The answer prices a gold futures spread at 0.2 to 0.5 USD per ounce
per side across a 100-ounce contract, then carries that to "roughly 0.40 to 1.00 USD per 0.01-lot
round trip". The contract size is right and the direction is right, but a round trip crosses the
spread once, not twice: 0.01 lot is one ounce, so a 0.20 to 0.50 spread is 0.20 to 0.50 USD per
round trip, and the sweep runs 0.08 to 1.08 to cover that range and a stress multiple with room
to spare. The conclusion is unaffected; the number was double.

**"No strings for modelling modes".** The answer treats the absence of tester-mode strings in the
evidence set as informative. It is not: the resource parser leaves every payload except icon
groups opaque, so no strings were decoded from the tester agent at all, and a search for "every
tick" or "open prices" returns zero hits because the file contains no decoded strings. The
conclusion - the settings cannot be verified either way - survives, but for the reason in
[mt5-engine.md](mt5-engine.md), not for the one given.

**DSR under cost.** "The DSR gap widens" is correct and is now measured: 0.912 at the commission,
0.839 at a news-print spread, against a 0.95 bar.
