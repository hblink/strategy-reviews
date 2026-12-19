# Jev gates for the ticker deep dive

Three decisions in the NTRS review used to be settled in prose: whether the pack was worth
spending on, whether the read obeyed its own rules, and whether the stance could be published.
They are now answered by TypeSafe Jev (`jev-1.14.0`), which returns calibrated probabilities, and
turned into decisions by thresholds in `scripts/jev_gates.py`.

| Gate | Asked | Decision on the NTRS pack |
|---|---|---|
| admission | is the pack sufficient, is anything inside it contradictory | proceed_flagged — contradiction 0.90 (trailing EPS tag 9.55 against computed 13.25) |
| conformance | is any asserted figure not derivable, does the call exceed its evidence | proceed_flagged — period 0.08, overreach 0.69, limits named 0.99 |
| verdict | which stance is publishable, does it need an absent datum | hold — 0.85 at confidence 0.80, absent datum 0.59 |

The verdict gate reached the same stance as the five-lens risk desk, which had synthesised hold
at 0.60 from the same evidence. Two instruments, same answer.

## Why the matcher matters more than the prompts

The first conformance gate asked a small model to audit forty figures in a 3,000-word read and
scored a fully sourced read **0.78 for fabrication**, because the read's arithmetic (14.3×,
15.1%, 32% payout) is not literally in the filings. `scripts/figure_residue.py` now does the
checkable part: 85 numbers extracted, 66 matched against the pack including quarter sums and
adjacent growth, 19 sent to Jev with two questions each — asserted as fact, derivable from the
supplied figures. Fabrication is the conjunction. `--self-test` proves it on a clean read, the
same read with an invented figure, and a wrong-period read.

## Limits

Jev judges derivability, it does not redo the arithmetic; a plausible wrong sum passes. Period
anchoring is flagged, never vetoed — a deliberately fiscal-year-anchored read scored only 0.21 on
that question, so that failure mode stays a human read of stage one. Cost is billed in tokens,
with no public price list: roughly 8–13k input tokens per gate, about 30k for the set, against
$0.0043 for the model pass it guards.

## Reproduce

```bash
python3 scripts/jev_gates.py admission   --pack <pack.json> --out gates/admission.json
python3 scripts/jev_gates.py conformance --pack <pack.json> --read <read.txt> --self-test
python3 scripts/jev_gates.py verdict     --pack <pack.json> --read <read.txt> --panel <panel.json>
```

`record.json` holds the numbers, `audits/` the three gate outputs and the design note,
`provenance.json` the input hashes and endpoints. The draft article is `draft-article.md` and is
not published.
