# Audit notes

Model: `@preset/free-fast` through OpenRouter, resolved to `nvidia/nemotron-3.5-super-vl:free`.
Prompts sit beside the answers: `audit1-fidelity-prompt.txt`, `audit2-claims-prompt.txt`.
Pass 3 over the corrected draft: `audit3-final.md`.

## Pass 1, port fidelity

Five findings, two accepted, two rejected as misreadings of Pine's history operator, one is a
limitation the port states.

**Accepted, and already fixed before the audit ran.** The warm-up defect: the swing flags were
initialised `true` and only falsified inside the `bar_index > 3 * n` guard, so bars 7, 9, 13 and 21
carried swings that do not exist and produced four phantom divergences. The Pine now initialises both
`false` and sets them inside the guard; the run drops from 405 signals to 401, matching the replay.
The auditor's remark that `startBar` stays 0 is correct and harmless: `lastLow` and `lastHigh` start
at -1, so the first pair test is blocked until a real swing exists.

**Accepted as a limitation.** The port plots signals and never measures an outcome; every profit
factor in the study belongs to `scripts/replay.py`. That is stated in the Pine header, in the README
fidelity table and in the draft's port section.

**Rejected, defect 2.** The audit reads `low[n]` as an absolute index and concludes the pivot is
evaluated at bar 4 when `bar_index` is 100. In Pine, `series[n]` is the value `n` bars back, so
`low[n]` is exactly the pivot at `bar_index - n`, which is what the source computes as `low[s]` with
`s = i - n`. The same misreading produces the claim that `high[n - q]` is wrong; it is the bar
`n - q` bars back, i.e. the pivot neighbourhood.

**Rejected, defect 3.** The audit says `off = bar_index - buyB2` then `high[off]` compares against
`high[4]` instead of `high[96]`. It does not: `high[off]` is the high `off` bars back, which is bar
`buyB2`. This is the same absolute-versus-relative confusion, and it is worth recording because a
reviewer who does not use Pine will make it too.

**Note on the control question.** The audit asks whether the control sits on the same code path as the
treatment. In this study the control is the second implementation, not a switch inside one script:
the replay reads the same rules from `plan.json` and `scripts/replay.py` and agrees signal for signal
after the fix. That is a stronger control than a flag, and it is the one that found the defect.

## Pass 2, claim level

Four numbered claims, two supported, two flagged as overstated, and three sentences the record did
not carry at the time.

**Fixed.** The record now holds the author's own sentences under `quotedFromSource` and the replay's
rules under `planEngine`, so the plan-execution sentences and the two measurement quotes are backed by
a record field rather than by the draft alone.

**Fixed in the draft.** The measurement paragraph now says the replay is on GC=F futures, a proxy for
the spot series the page measured, rather than "a different gold series". The page's 1.40 is quoted
verbatim in the claim section, as the article structure requires, and the measurement section states
what this study actually produced.

**Not changed.** The audit calls the GBPUSD paragraph unsupported. It is a negative result, not a
claim: the draft says the 0.75 is neither confirmed nor contradicted because every bar carries zero
volume, which is exactly what `record.signals.GBPUSD 1h` contains.
