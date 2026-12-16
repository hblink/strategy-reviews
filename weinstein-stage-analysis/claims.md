# Claims, quoted, with one line of evidence each

Article text read 2026-12-16 from https://www.tradingview.com/script/FliTL63W-Weinstein-Stage-Analysis/.
Source sha256 `69b7a7a0…a77a00f`, 110 lines. Line numbers refer to that capture.
Verdict vocabulary: **holds** (the code does what the sentence says), **holds but narrow** (true, and weaker than it reads), **contradicted** (the doctrine or the code says otherwise).

| # | Claim, verbatim | Verdict | Evidence |
|---|---|---|---|
| 1 | "Stage 2 is confirmed when the entire candle body is above the moving average plus the selected percentage band, and the moving average is rising compared with its previous value." | holds | L60: `bodyLow > ma + band and ma[1] < ma`. |
| 2 | "After Stage 2 has been established, bars that no longer satisfy the Stage 2 condition are classified as Stage 3 until a qualifying Stage 4 condition occurs." | holds but narrow | L66–67. The complement rule is exactly what makes a Stage 2 base read as distribution. |
| 3 | "In this implementation, Stage 3 represents the transitional state following an advancing phase. It does not independently prove institutional distribution or predict an imminent decline." | holds | The author states the limitation accurately. It is still a mislabel against Minervini ch. 5. |
| 4 | "After Stage 4 has been established, bars that no longer satisfy the Stage 4 condition are classified as Stage 1 until a qualifying Stage 2 condition occurs." | holds but narrow | L68–69. Stage 1 becomes "not stage 4", without the flat-average or range test the doctrine requires. |
| 5 | "The indicator uses a persistent state machine." | holds | L57 `var string trend`, L58 `int stage`. |
| 6 | "This version requests higher-timeframe values using lookahead enabled." | holds | L75 `lookahead = barmerge.lookahead_on`, on the current value with no offset. |
| 7 | "historical stage colours, labels, and transitions may appear earlier within that period than the information would have been confirmed in real time" | holds | Direct consequence of claim 6. Not a market caveat: a property of the code. |
| 8 | "historical stage transitions must not be interpreted as confirmed, non-repainting entry or exit signals" | holds | Same. v2 removes the cause rather than the warning. |
| 9 | "The script uses the candle body, rather than the full high-to-low range, to test whether price is above or below the moving-average band." | holds | L55–56, L60, L63. |
| 10 | "Stage 2 requires the entire candle body to be above the upper boundary while the average is rising." | holds but narrow | The doctrine asks for price above the average; the body-and-band test is stricter and later. |
| 11 | "The percentage band is calculated from the moving-average value, so its absolute width changes with price level." | holds | L54. |
| 12 | "it does not calculate or confirm: Relative strength against a benchmark / Breakout or breakdown levels / Volume expansion or contraction patterns / Support and resistance quality / Base depth or duration" | holds | None of the 110 lines references volume, a benchmark, or a pivot. `volume` appears only in the VWMA branch, L40. |
| 13 | "The stage classification should be combined with independent analysis." | holds | Advice, not a claim about the code. |
| 14 | "Alerts should be configured with careful attention to the selected stage timeframe, alert frequency, and higher-timeframe confirmation behaviour." | holds but narrow | L106–109 compare `stageId` with `stageId[1]` on the chart bar; under claim 6 that comparison is between two provisional values. |
| 15 | "The analysis is performed on a user-selected stage timeframe and mapped onto the active chart." | holds | L75 `request.security(syminfo.tickerid, htf, …)`. |
| 16 | "The Pine Script code is made available under the Mozilla Public License 2.0" | holds | L1. The v2 derivative keeps the notice and names the original. |

## Claims the article makes about the doctrine, not the code

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 17 | "inspired by Stan Weinstein's four-stage market framework" | holds but narrow | The four names are Weinstein's; the tests are not. Weinstein's book is absent from the notebook corpus, so this review cannot check the primary text — only Minervini's restatement, which requires a flattening 40-week average for stages 1 and 3. |
| 18 | "Weinstein's original method uses a 30-week SMA" | holds | Consistent with Minervini ch. 5, which also requires a 40-week line for the slow test the script does not run. |
| 19 | "Weinstein's broader methodology commonly considers factors beyond a moving average, including price structure, support and resistance, breakout quality, volume, and relative strength." | holds | The notebook's Minervini and Coulling answers agree, and give thresholds for some of them: 25% of the 52-week high, 30% above the 52-week low, RS rank ≥ 70. |
