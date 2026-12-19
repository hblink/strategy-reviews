# Jev gate answers, NTRS 19 December 2026

Model `jev-1.14.0`. Thresholds: 0.70 yes, 0.30 no, middle escalates.

## Admission

| Question | Answer |
|---|---|
| priced_evidence | 0.90 |
| internal_conflict | 0.90 |
| pack_route | proceed (confidence 0.70) |

Decision **proceed_flagged**: two supplied figures disagree, name both and say which wins.

## Conformance

| Question | Answer |
|---|---|
| wrong_period | 0.08 |
| stance_overreach | 0.69 |
| names_limits | 0.99 |
| figures judged | 19 of 85 (66 matched deterministically) |
| asserted and not derivable | none |

Decision **proceed_flagged**: overreach middling at 0.69, but the read names its limits at 0.99
and invents nothing.

## Verdict

| Question | Answer |
|---|---|
| verdict | hold (0.85 probability, confidence 0.80) |
| absent_datum | 0.59 |
| panel_should_override | 0.39 |

Decision **hold**: the read's buy is overridden, and the datum that would settle it is named.

## Self-test

| Variant | Expected | Observed |
|---|---|---|
| clean read | proceed / proceed_flagged | proceed_flagged, residue clear |
| same read with `$11,480m` invented | retry | retry, figure #20 asserted and not derivable |
| fiscal-year-anchored read | flag | proceed_flagged, wrong_period only 0.21 |

## Cost

| Gate | Input tokens | Output tokens |
|---|---|---|
| admission | 7,709 | 80 |
| conformance | 12,554 | 890 |
| verdict | 9,586 | 86 |
