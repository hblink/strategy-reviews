## 1. Numbers not traceable to the record or source block

- **All run counts check out.** 517/23/4.45, 2,513/107/4.26, 730/37/5.07, controls 0 — all match `record.json`. Quoted source figures (2,933,976 ticks, 1,584 bars, 345/0, 20 examples, 300 window) match `quotedFromSource`. Truncation totals 743, 2,295, 1,099, 3,497, 10,535 all match CAUSALITY.
- **"517 hourly EURUSD bars spanning two years"** — the record gives bar counts only, no date spans. "Two years" for EURUSD and for BTCUSD is untraceable. (SPY's "ten years" is supported by the dataset name.)
- **Chan details** (N of 10–100, example N = 60, p. 67, pp. 58–59, 203–205) are external doctrine citations, not in the record. Unverifiable here — keep, but they are the one class of claims nothing in the record backs.

## 2. Overstatement / unsupported claims

- **"does not move the recorded point when the script asks for an offset, verified by markers landing on condition bars"** — the CAUSALITY block reports only `labels 0 lines 0` and value counts; it contains no evidence about marker placement. Either the verification evidence belongs in the record or the "verified" claim should be softened.
- **"The first differing tick sets the flag permanently"** and the other MT5-internals descriptions are asserted from source reading; the record only stores page/bytes. Acceptable if the author read the MQL5, but flag as unverifiable from what's shipped.
- The "read the count as a floor" framing is appropriately hedged. Good.

## 3. The disagreement explanation

Mostly correct now, but one sentence is internally inconsistent with the paragraph above it:

> "the write itself lands on the pivot bar twelve bars after that bar closed, **which no rerun can observe**"

Two paragraphs earlier the draft correctly says "a swing confirmed before the cut is written in both runs, so the overlap agrees." So a rerun *can* see the write — what it cannot see is the *change*, i.e., the earlier empty state of that bar. As written, (b) overstates: it contradicts the draft's own explanation of why the gap cut agrees. Fix: the write is present in both runs, so a rerun cannot observe that the bar ever held anything else.

Claim (a) is consistent with the causal results but its "verified by markers" evidence isn't in the record (see §2).

## 4. Verdict

**Publishable with fixes.** Required:
1. Rewrite the "no rerun can observe" sentence to say no rerun can observe the *change*, not the write.
2. Remove or source "two years" for EURUSD/BTCUSD spans.
3. Soften "verified by markers landing on condition bars" or add that evidence to the record.
