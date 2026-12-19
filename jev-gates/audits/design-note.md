# Adding Jev to the ticker deep dive

Jev is a System One model: it answers a fixed question about a supplied state with a calibrated
probability, and nothing else. That constraint is the point. Three places in this loop were
making judgements in prose that would be better made by a number with a threshold attached, and
one place — auditing forty figures in a 3,000-word read — where a small model is simply the
wrong tool and deterministic matching is the right one.

## The three gates

| Gate | Runs | Question | Decision rule |
|---|---|---|---|
| **admission** | before any spend | is the pack sufficient, is it internally contradictory, what next | abort under 0.30 evidence; fetch a missing datum; otherwise proceed, flagged if two supplied figures disagree |
| **conformance** | after the read, before the panel | is any asserted figure non-derivable, does the call exceed its evidence, are limits named | retry on an asserted non-derivable figure, or overreach with no stated limits |
| **verdict** | after the panel | which stance is publishable, does it need an absent datum, should the panel override | escalate under 0.50 confidence; hold if the panel overrides a buy or a datum is absent; else the choice at 0.70+ |

Thresholds follow TypeSafe's documented starting points: 0.70 for yes, 0.30 for no, and a middle
value is escalated rather than rounded. On NTRS the whole set cost about 30k input tokens.

## What NTRS showed

**Admission found the conflict without being told about it.** `internal_conflict` 0.90, and the
route still `proceed` at 0.80 — the gate's own read of the situation, which is what the record
then had to say: two figures disagree (`eps_tag_ltm` 9.55 against the computed 13.25), the
computed one wins, both are disclosed. That is a gate doing its job on a real pack.

**The verdict gate independently reached the panel's answer.** Given the read's BUY and the five
lenses' refusal, it returned **hold 0.85** at confidence 0.80, with `absent_datum` 0.59 — the
same conclusion the risk desk synthesised at 0.60, from a different instrument. Two independent
methods agreeing on "hold, and here is the datum that would settle it" is worth more than either
alone.

**Conformance is where the design had to change twice.** The first version asked "does this
analysis state a figure that is neither present in the facts nor computable from them?" and
scored a fully sourced read **0.78 for fabrication**, because the read's arithmetic (14.3×,
15.1%, 32% payout) is not literally in the pack. The second version replaced the scan with a
matcher: 85 numbers extracted, 66 matched outright, 19 sent to Jev with two questions each —
asserted as fact, and derivable from the supplied figures. Fabrication is the conjunction. On
the self-test, a clean read proceeds, the same read with `$11,480m` invented is caught by figure
number, and a wrong-period read is flagged.

Two of those fixes were mine, not the model's: the residue list was capped at exactly the clean
count, which hid the injected figures behind the cap, and the number parser read `9M26` as nine
million and `1. B` as a billion, because it was matching units case-insensitively.

## The limit worth stating

**Period anchoring is flagged, never vetoed.** On a deliberately FY-anchored read the gate scored
`wrong_period` 0.21 — a small model cannot reliably separate "FY2025 used as if current" from
"FY2025 correctly labelled", and pretending otherwise would have put a veto in the pipeline that
fires at random. That failure mode stays a human read of stage 1, and the skill says so.

Jev also does not redo arithmetic. It judges whether a figure *can* be derived from supplied
figures; a plausible wrong sum passes. The gate bounds fabrication, not error.

## Where it plugs in

`scripts/jev_gates.py` (gates, thresholds, decisions, cache) and `scripts/figure_residue.py`
(deterministic matcher). `--self-test` must pass before the conformance gate is trusted on a new
issuer, and the skill's traps table carries both failure modes. Cached by request hash in
`.jev-cache`, so re-running a gate on the same pack and read costs nothing.
