# The model was writing our vetoes. We replaced them with probabilities.

*Draft for review — not published. Figures come from `record.json` and the gate outputs in `audits/`, written by the scripts in `scripts/` on 19 December 2026.*

Two runs of the same stock review disagreed with themselves. Same filings, same five analyst lenses, same prompt. The Graham lens read the pack as `avoid` on the first run and `buy` on the second, citing five valid fields both times. The second full pass cost $0.112 and returned a panel with a lens silently missing, because a bracket in a citation path broke my resolver.

The analysis was fine. The problem was the part around it. Every place where the pipeline had to decide something — is this read anchored on the wrong period, is this stance justified, should we spend anything at all — a language model answered in prose, and I argued with the prose.

## What we were doing before

The loop looked reasonable. Pull the filings, ask a preset for a read, attack the read with five rubric-bound lenses, rank it against peers, draw the chart, measure one thing the chart cannot show. Each stage produced text, and each judgement was another paragraph of text.

That works until you need to know whether to act. "The recommendation is stronger than the evidence" is a sentence you can disagree with forever. It has no threshold, no audit trail, and no way to fail loudly. When the free preset changed its mind between runs, nothing in the pipeline noticed.

## What changed

Three decisions moved out of prose and into a calibrated model with a threshold attached. TypeSafe's Jev answers a fixed question about a supplied state and returns a probability, so the decision becomes arithmetic in code rather than a paragraph to weigh.

| Gate | Runs | The question | The rule |
|---|---|---|---|
| admission | before spending | is the pack sufficient, is anything inside it contradictory | abort under 0.30 evidence, fetch a missing datum, otherwise proceed and flag contradictions |
| conformance | after the read | is any figure asserted that the pack cannot derive, does the call exceed its evidence | retry on an invented figure, or on overreach with no stated limits |
| verdict | after the panel | which stance is publishable, does it need an absent datum, should the lenses override | escalate under 0.50 confidence, hold when the panel overrides a buy |

The thresholds are 0.70 for yes and 0.30 for no. A value in between is escalated to a human, never rounded to yes. That single rule is most of the value: a calibrated model is allowed to say "I don't know", and the pipeline has somewhere to put that answer.

## Before and after, on the same ticker

|  | Before | After |
|---|---|---|
| who decides a figure is supported | a preset, in prose | Python matches 85 numbers, Jev judges the 19 that survive |
| who decides the stance is publishable | me, reading the panel | a choice and a confidence, gated in code |
| what a disagreement looks like | two paragraphs | a probability and a decision |
| repeatability | Graham flipped avoid to buy on identical input | two runs, five lenses, zero flips |
| cost of a full review | $0.064, then $0.112 | $0.0043, plus about 30k Jev tokens |

![Cost of the same review across three passes](figures/cost-per-pass.png)

The cost column is not really about Jev. It is about what happened once the preset was pinned to a reasoning model instead of a free router. But the gates are what made the cheaper pass usable: with a decision recorded as a probability, I could tell a real disagreement from noise.

## What the gates caught that I had missed

On the first run of the new setup, the admission gate scored an internal contradiction at **0.90** without being told where to look. It was right. The filings tag trailing EPS at 9.55 while the four reported quarters compute to 13.25, and the review had quoted the computed figure without naming the conflict. The gate's decision was to proceed and name both.

The verdict gate, given the read's buy and the panel's refusal, returned **hold at 0.85 probability, confidence 0.80**. The five-lens risk desk had synthesised hold at 0.60 from the same evidence. Two different instruments, same answer, and the gap between 0.60 and 0.85 is itself informative: the lenses were less sure than the gate.

## What it got wrong

The first version of the conformance gate asked "does this analysis state a figure that is neither present in the facts nor computable from them?" It scored a fully sourced read **0.78 for fabrication**, because the read's arithmetic — a 14.3× multiple, a 15.1% return on equity, a 32% payout — is not literally in the filings. A small model cannot audit forty numbers in a 3,000-word document, and asking it to was my mistake.

The fix was not a better prompt. It was moving the checkable part into Python: extract every number, match it against the pack including sums of quarters and growth rates, and hand Jev only the survivors, with two questions each — is this asserted as a fact, and can it be derived from the supplied figures. Fabrication is the conjunction. A self-test now runs a clean read, the same read with an invented figure, and a wrong-period read, and prints pass or fail for each. The invented figure is caught by number.

Three smaller failures were mine, and worth naming because they are the kind you only find by testing the test: the number parser read `9M26` as nine million and a heading `1. B` as a billion, because it matched units case-insensitively; the residue list was capped at exactly the clean count, which hid the injected figures behind the cap; and a percentage-only match let an invented revenue collide with a meaningless quotient until I removed ratio pairs from the matcher.

## One figure, three outcomes

Take the trailing revenue in the read: $9,321.2m. Python fails it. The pack stores no
twelve-month field at all — only fiscal-year rows and an interleaved quarterly series — so the
number is not in the facts. It is a derivation: fiscal 2025 of $8,086.4m, plus nine months of
2026 at $7,198.1m, minus nine months of 2025 at $5,963.3m. A matcher comparing strings cannot
know that, so the figure drops into the residue and Jev is asked two things about it: is it
asserted as a fact, and can it be derived from the supplied figures.

| Figure | Asserted as fact | Derivable from the facts | Outcome |
|---|---|---|---|
| $9,321.2m, trailing revenue | 0.96 | 0.78 | passes |
| $550m, the read's own bull-case trigger | 0.03 | 0.67 | not a claim: a threshold it set for itself |
| $2,940m free cash flow, invented in the self-test | 0.89 | 0.11 | retry, reported as figure #20 |
| $11,480m revenue, invented in the same test | 0.89 | 0.39 | flagged, not vetoed: a middle value goes to a human |

The last row is the rule working rather than the model being clever. 0.39 is neither a pass nor a
veto, so the gate escalates it and names the figure to check, instead of a paragraph asserting
that the whole analysis is suspect. Two invented numbers, one refused outright and one sent for
review, and the real number the matcher could not see passed because it was derivable.

Compare that with the prose version, which is what this pipeline used to run. Asked whether the
same read stated anything unsupported, the model answered 0.78 for fabrication — a verdict on
the document, with nothing to check and no way to appeal. The gate gives the veto an index, two
numbers, and a rule in the file.

## What stays human

Period anchoring is flagged, never vetoed. A deliberately fiscal-year-anchored read scored 0.21 on that question. A small model cannot reliably separate "the fiscal year used as if current" from "the fiscal year correctly labelled", and a veto that fires at random is worse than a flag. That failure mode still needs a person reading the first stage.

Jev also does not redo arithmetic. It judges whether a figure can be derived from the supplied figures, not whether the derivation is right. The gate bounds fabrication, not error.

## The part I would keep

A generative model is good at reading a filing and writing what it means. It is bad at being the thing that decides whether to act, because its answer arrives as prose with no scale, and prose cannot be gated. The useful split turned out to be: deterministic code for whatever is checkable, a calibrated probability for whatever is a judgement, and a threshold in the file that says what happens at 0.69.

The skill, the scripts and the gate outputs are in the [strategy-reviews](https://github.com/hblink/strategy-reviews) repository, in `jev-gates/`.
