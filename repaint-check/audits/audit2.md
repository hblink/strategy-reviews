# Fact-check: "Does it repaint?"

## 1. Numbers vs. the record

**Table (six rows):** All correct. 517/0/0%, 517/23/4.45%, 2,513/0/0%, 2,513/107/4.26%, 730/0/0%, 730/37/5.07% — all match. Window of 300, pivot depth 12 — match.

**Truncation-test figures:** 743/743, 2,295/2,295, 1,099/1,099, 3,497, 10,535 — all match the causal output.

**Errors:**

- **Tolerance: draft says 1e-10; record says 1e-9 relative.** Wrong by an order of magnitude.
- **"two years of hourly ones" — false.** The hourly datasets are 518 bars (EURUSD 1H) and 730 bars (BTCUSD 1H). That is roughly three to six *weeks* of hourly bars, not two years. The record flatly contradicts this. ("ten years of daily bars" for SPY at 2,513 daily bars is fine.)
- **"changes between four and five per cent" — not quite.** BTCUSD is 5.07%, i.e. *above* five per cent. Say "four to five per cent" or "roughly 4–5%".
- **"3,497 and 10,535 of the same" — misleading attribution.** The numbers are right, but "the same" implies both totals belong to the write-back script. Per the output, 3,497 is the *control* (1 plot over SPY) and 10,535 is the write-back (3 plots). As written, the sentence is wrong about which script produced 3,497.

**Numbers not in the record at all (unverifiable):** the MT5 author's run — 2,933,976 ticks, 1,584 closed bars, 345 changed ZigZag bars, 0 for the MA, "July to October 2026" — plus "the first twenty are kept as examples". None of these appear in the record. This matters because the draft's own subtitle claims "Every number below comes from `record.json`". That claim is false as written.

## 2. Unsupported claims and overstatements

**Not in the record or doctrine excerpts:**

- The whole description of RepaintCheck.mq5's internals: "never opens a trade", "runs in the Strategy Tester on every tick", the three numbered steps, the Journal line, the CSV, "the first twenty are kept as examples". The record's `semantics` block describes the *port*, not the original EA.
- "MT5's ZigZag repaints in two ways… revises the provisional last leg… sometimes erasing a value to empty" — nowhere in the record.
- "the delay MT5's ZigZag has before it fills its buffer" — not in the record.
- "the first differing tick sets the flag" (MT5 original behaviour) — not in the record.
- "a series normalised by its own full-sample maximum, which the truncation test catches and a stored-value test also catches but only after the fact" — the doctrine explicitly says the opposite is documented: *"The book does not state what the truncation test misses."* This example is the author's own invention presented in a doctrine-adjacent paragraph.
- "a seller who answers with a screenshot… The screenshot is worthless" — rhetoric, fine, but note it's assertion, not evidence.

**Overstatements:**

- "an indicator that rewrites a closed bar **cannot** be backtested on that bar, whatever its win rate looks like" — too strong, and the doctrine undercuts it: Chan (pp. 58–59) explicitly prescribes *lagging* as the remedy, which is precisely how you backtest such a signal honestly.
- "0… is the **proof** that the counter can count" — a zero control is evidence the harness works on that dataset, not proof.
- "The control is what makes the difference legible… the bookkeeping is sound" — a control that passes on three datasets supports, but does not establish, soundness generally.
- "In the engine I used, `ta.pivothigh(high, 12, 12)` marks the pivot bar at once" — the record says "the engine marks a pivot at once" but does not name the specific call signature; minor, but it's an embellishment beyond the record.
- "A clean repaint result is a necessary condition" — supported in spirit by the prerequisite warning (statistical tests don't catch look-ahead bias), but the doctrine never calls it a "necessary condition"; soften.

**Supported and correctly cited:** no book uses "repainting"; Chan's look-ahead definition and day's-low example (ch. 3, p. 58); López de Prado's Seven Sins and timestamp verification (ch. 11, p. 152); truncation test with N = 10–100 and cutoff = 60 at p. 67; benchmark/significance-test requirement and the fixed-cut-off selection-bias point (ch. 14, pp. 203–205).

## 3. The "Where the two methods disagree" paragraph

**Mostly sound, with one hole.**

The core logical distinction — truncation asks *which data the algorithm can reach*; RepaintCheck asks *what a bar showed at its close versus later* — is coherent and consistent with the record. The claim that "only the bars near the cut could differ" is correct in principle: a write-back confirmed before the cut appears in both runs; only pivots whose confirmation bar lies after the cut could differ, and those write back to bars within ~12 bars of the cut.

**But the explanation of the zero result is incomplete.** The draft never explains why even the deliberately-placed cut inside a confirmation gap shows 1,099/1,099 identical. The record's arithmetic does explain it: at every cut, exactly 11 values are dropped from the comparison (e.g., 129 bars × 3 plots = 387 vs. 376 reported; 370 × 3 = 1,110 vs. 1,099). The near-cut region — the only region where the write-back *could* differ — is largely excluded from the comparison. The draft should state this, because a sharp reader will ask "you cut inside the gap and *still* got zero — why?" and the current text has no answer. Without that, the "it is not wrong" defence is asserted, not demonstrated.

Also note: Chan's test compares *positions*; the draft's script compares *plotted values*. That's a legitimate adaptation, but the draft should say it is one.

## 4. Citations vs. doctrine excerpts

- Chan ch. 3 pp. 58–59, p. 67 — backed (q1, q2). ✔
- López de Prado ch. 11 p. 152 — backed (q1). ✔
- López de Prado ch. 14 pp. 203–205 — backed (q3). ✔
- mql5.com/en/code/80718, Allan Ninal — backed by the record's source block. ✔
- The full-sample-maximum example and the implied claims about what the truncation test "misses" — **not backed**; q2 explicitly says the book does not address this.
- Every MT5-author figure (2,933,976 / 1,584 / 345 / 0) — **not backed** by anything supplied.

## 5. Verdict

**Publishable with the listed fixes — but not one word sooner.** The measurement table and the truncation figures are solid and the doctrine citations mostly hold, which is more than most such posts manage. However, the draft currently violates its own stated standard ("Every number below comes from `record.json`") by carrying at least five numbers the record does not contain, it gets the tolerance wrong by 10×, and "two years of hourly ones" is flatly contradicted by 518- and 730-bar datasets. Required before publication:

1. Fix tolerance to 1e-9.
2. Delete or correct "two years of hourly ones".
3. Source or remove the MT5 author-run numbers (2,933,976 / 1,584 / 345 / 0) and the "first twenty" detail — or amend the subtitle.
4. Fix the 3,497 attribution (control, not "the same").
5. Explain the near-cut exclusion (the 11 dropped values) in the truncation paragraph.
6. Soften "cannot be backtested", "proof", and drop or clearly label the full-sample-maximum example as the author's own reasoning.
7. "Four to five per cent" → account for BTCUSD's 5.07%.

If the MT5 numbers can't be sourced, cut them entirely — the piece works without them.
