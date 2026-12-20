Defect 1 — Phantom swings on warm-up bars.
```
var int   startBar = 0
```
`startBar` stays 0 forever, so `prev >= startBar` never suppresses the early pivots. Then:
```
if bar_index > 3 * n
    swLow  := true
    swHigh := true
```
`swLow` / `swHigh` are only reset to true inside the guard; on earlier bars they keep their declared `false` value, but the guard also prevents them from being set to `true`, so real swings after the guard can behave inconsistently. More directly, MQL5 computes `s=i-n` and checks `s-n>=M21_start`; the Pine guard `bar_index > 3n` admits phantom pivots on warm-up bars (recorded phantom bars 7, 9, 13, 21). Fix: initialise both to `false`, and only assign `true` inside the guard, plus a `startBar`-equivalent lower bound on `prev`.

Defect 2 — Wrong offset used for the pivot price and confirmation reference.
MQL5 confirms the swing at bar `s` using `low[s]` / `high[s]`, where `s = i - n`. Pine uses `low[n]` / `high[n]` (absolute index `n`, not `bar_index - n`) and `run[n]`, `run[bar_index - prev]`, `high[n-q]`, `low[n-q]`. For example, at `bar_index = 100`, MQL5 evaluates the pivot at bar 96; Pine evaluates bar 4. Quote:
```
pNew = low[n]      // should be low[bar_index - n]
...
gain = run[n] - run[bar_index - prev]
...
far = high[n]      // should be high[bar_index - n]
for q = -n to n
    far := math.max(far, high[n - q])   // should be high[bar_index - n - q]
```
This makes divergence detection refer to the wrong bars and wrong prices.

Defect 3 — Wrong reference bar for the confirmation close.
MQL5 fires when `close[i] > high[b2]`, where `b2` is the swing bar index. Pine uses `close > high[off]` with `off = bar_index - buyB2` — a distance, not a bar index. At `bar_index = 100`, `buyB2 = 96`, `off = 4`, so it compares the current close with `high[4]` instead of `high[96]`. Same for the sell side:
```
else if close > high[off]   // wrong: should be high[buyB2]
...
else if close < low[off]    // wrong: should be low[sellB2]
```

Defect 4 — Same code path for treatment and control: yes.
Divergence and thrust both read `run`, `dlt`, `z`, `volRatio` computed once per bar, and both fire from the same bar close. No separate measurement path exists for the control case.

Defect 5 — Engine behaviour assumed rather than measured.
All statistics (profit factor, win rate, drawdown) belong to the Python replay and the trade-plan engine, which are absent from Pine. The script plots only raw signals; it never measures an outcome. The z-score yardstick also assumes `sd` computed on `dlt[1..statN]` is stable across source changes (M1 vs estimate) — an assumption, not a measurement.

No M1 signing path is reproduced by construction; the port itself admits this loss. That is an honest limitation, not a defect in what the port attempts.
