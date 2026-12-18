## A. Fidelity gaps vs the MQL5 original

1. **No buffer is ever read.** The whole point of the MT5 harness is `CopyBuffer(m_handle, m_buffer, ...)` on a *foreign* indicator. The port has no indicator under test; both "series under test" (`ma`, `pivSeries`) are computed inside the harness itself. Disclosed in the header, but it means the port is not a repaint *checker* — it is a self-contained demo whose outcome is decided by its own code.

2. **`liveVal` in pivot mode is the constant `0.0`.** `liveVal = isPivot ? 0.0 : ma` — nothing is "read" at the bar's close. A bar is flagged changed if and only if it later becomes a pivot, so `changedBars` = number of confirmed pivots. The measured 4–5% is the pivot *density* of `ta.pivothigh/pivotlow` with depth 12, not a measured property of anything.

3. **The control is tautological.** In control mode `laterValue(b)` returns `ma[bar_index - b]` — the same deterministic series that was stored. It cannot differ, ever. MT5's iMA control, by contrast, actually exercises `CopyBuffer`/`CopyTime` plumbing that could fail. So the port's control validates nothing, yet the header says "the control must show 0 changed bars or the harness itself is broken" — in this port the control can show nothing *but* 0.

4. **EMPTY_VALUE semantics lost.** `SameValue` treats `EMPTY_VALUE` as a value of its own; the port encodes "no swing" as `0.0` and has no na/EMPTY handling at all. If `later` or `stored` were `na`, `math.abs(na - x) > tol` evaluates to `na` and the branch silently never fires.

5. **Tolerance default changed**: `tol = input.float(1e-9, ...)` vs the source's hard-coded `1e-10`. Disclosed in the tooltip, but it is a silent default change.

6. **Report fidelity**: the CSV's four fields (bar open time, value at close, value later, "seen at" `TimeCurrent()`) are reduced to `"{0} stored {1} now {2}"` — no timestamp, no detection time. The Journal line's indicator name/buffer/period are also dropped.

7. **`ticks` no longer counts ticks** — it increments once per confirmed bar. Relabeled honestly in the plot (`"bars_checked"`), but the variable name and the header's "same bookkeeping" overstate the match.

8. **Intrabar resolution**: MT5 compares on *every tick*, so a closed bar's buffer that changes and reverts between ticks **is** caught (the flag is sticky). The port compares once per bar. This is a real capability loss — see the comment issue below.

## B. Comments that overstate or misstate

- **"A value that changes and changes back inside one bar is invisible to both tools."** False for the MT5 original: `CompareClosedBars()` runs on every tick and sets `m_changed[i]` permanently on the first differing tick, so an intrabar flip-flop on a *closed* bar is detected. The comment drags the original down to the port's level to hide the gap.
- **"store the value a live read would have returned at that bar's close"** (step 1) — no read occurs; the pivot branch is the literal `0.0`.
- **"which is exactly the value ZigZag later overwrites"** — MT5's ZigZag buffer holds `EMPTY_VALUE` (DBL_MAX) on non-extremum bars, not `0.0`. Cosmetic here, but it's a confident claim about MT5 that is wrong.
- **"The port keeps the same three steps and the same bookkeeping"** — the steps are the same shape; the substance (reading an external buffer, tick cadence, EMPTY handling, CSV) is not.
- **"the control must show 0 changed bars or the harness itself is broken"** — as noted, this control is incapable of failing, so following this instruction validates nothing.
- **"this is the ZigZag buffer as it reads now"** (on `pivSeries`) — see §C.

## C. Is pivot mode a fair analogue of MT5's ZigZag buffer?

**No — it models only one of ZigZag's two repaint mechanisms, and even that one incorrectly.**

- MT5 ZigZag repaints two ways: (a) **backfill** — a pivot is written onto a bar `Depth` bars after it closed (the port models this); and (b) **last-leg revision** — the most recent extreme is provisional and is *rewritten or erased* when a newer extreme beats it, so the same bar's value can change repeatedly, and can go price → EMPTY_VALUE. The port's `array.set(pivSeries, ...)` is write-once: a pivot, once written, never moves or disappears.
- Non-pivot bars are `0.0`, not `EMPTY_VALUE`, so "value disappears" transitions are unrepresentable.
- And critically, because the at-close value is hard-coded rather than read, the mode demonstrates its own construction rather than measuring a buffer.

**What a reader would wrongly conclude:** that ZigZag-style repainting is a one-time, delayed backfill affecting ~4–5% of bars, after which every value is stable — and that a "0 changed after confirmation" pattern would mean an indicator is safe. Real ZigZag (and most repainting indicators) keep revising the newest bar(s) indefinitely; a tool built on this pivot model would pass such an indicator as clean.

## D. Defects ranked by how badly they mislead, with smallest fixes

1. **`liveVal = isPivot ? 0.0 : ma` — the "measurement" is a hard-coded constant; the verdict is true by construction.** Fix: store an actual read of the series' current state at close, e.g. `liveVal = isPivot ? array.get(pivSeries, bar_index) : ma` (after the `array.push`), so the stored value comes from the same buffer that is later re-read.
2. **Pivot mode omits last-leg revision, so it understates what ZigZag-style repainting is.** Fix: when a new extreme exceeds the provisional pivot, overwrite/erase the previous pivot entry in `pivSeries` (and use `na` or a sentinel for "no value" instead of `0.0`), or at minimum retitle the mode "one-shot backfill demo" and delete the "this is the ZigZag buffer as it reads now" comment.
3. **The control cannot fail, yet is presented as a harness self-test.** Fix: either remove the "or the harness itself is broken" instruction, or make the control's later read go through a genuinely different code path (e.g. compare against `ta.sma(close, length)[off]` computed independently in `laterValue`) so a plumbing bug could surface.
4. **"invisible to both tools" comment is false about MT5 (tick-level sticky detection).** Fix: reword to "invisible to *this port*; the MT5 original re-reads on every tick and would catch it."
5. **No external indicator can be tested, despite the title "RepaintCheck (MT5 port)".** Fix: retitle to "RepaintCheck demo (Pine)" and state in the header that this engine cannot host the original's core function.
6. **`0.0`-vs-`EMPTY_VALUE` misstatement ("exactly the value ZigZag later overwrites").** Fix: change the comment to "stands in for EMPTY_VALUE" and ideally use `na` in `pivSeries`.
7. **No `na` handling in the comparison (`math.abs(later - stored) > tol ...` silently skips na).** Fix: mirror `SameValue`: treat `na`/sentinel mismatch as a change before the tolerance test.
8. **Tolerance default 1e-9 vs the source's 1e-10.** Fix: default `tol` to `1e-10`.
9. **Report loses bar time, detection time, and the source's formatting.** Fix: add `str.format_time(time[off])` and the current bar time to the example string; keep four fields like the CSV.
10. **`ticks` counts bars while the header claims "same bookkeeping".** Fix: rename to `barsSeen` and adjust the header sentence.
