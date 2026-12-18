# Fidelity audit of the port and the write-up

Model: glm-5.4 through the OpenAI-compatible proxy (`audits/prompt-audit1.txt` is the
exact prompt). The audit was asked to read the MQL5 source, the Pine port and the
record, and to list every claim the evidence does not support. It refused ten. Each
is listed here with what was changed in response, because a study that only reports
the claims it kept is not an audit.

| # | Refused claim | Why it fails | What was changed |
|---|---|---|---|
| 1 | "The M5 row disagrees too" | The M5 row reads the chart's own bar in both readings, so it is identical by construction and cannot disagree. | M5 is excluded from every disagreement count; the counters now cover M15..D1 only, and `record.json` states the denominator. |
| 2 | "Rows differ on 41-47% of bars" | That counted any change in a row's score, including a +1 move that leaves the verdict unchanged. The panel shows verdicts, not scores. | The record now reports two row-level numbers: score differs (41-47%) and any row's verdict differs (18-22%). |
| 3 | "The rating disagrees on 8-11% of bars, so the panel is wrong one bar in ten" | The rating is the port's own bottom line, not something the MQL5 panel prints as a number. | The rating is described as the port's summary of six rows, and the sentence no longer calls it the panel's verdict. |
| 4 | "The Python cross-check proves the port matches the original" | It compares the port against a Python reimplementation of the same two readings. It validates construction, not fidelity to MT5. | The cross-check is described as a construction check in `record.json`, the README and the draft. |
| 5 | "request.security gives you the developing higher-timeframe bar" | Measured: on a higher timeframe it returns the last completed bucket (6,903 of 10,561); only on the chart's own timeframe does it return the current bar. | The engine facts are stated with the measurement behind them, and the realtime caveat is stated separately. |
| 6 | "The panel refreshes every 5 seconds, so the disagreement rate is measured" | The MQL5 timer samples intra-bar; the Pine run evaluates once per bar. Intra-bar sampling can only add differences. | Every rate is labelled a lower bound, and the unmeasured part is named. |
| 7 | "Warm-up is handled the same way as MT5" | The port's warm-up is the engine's `ta.ema` and Wilder RSI warm-up, not MT5's depth check; the D1 row is mostly empty on 60 days of 5-minute bars. | The warm-up is described as a limitation, and the D1 result is qualified rather than quoted as a rate. |
| 8 | "The port can be used on any chart" | It reads higher timeframes than the chart, and a chart above M5 would fold its own bar into a bucket the original never sees. | The ledger and the table print the chart timeframe; the port is documented as valid on charts at or below M5. |
| 9 | "Alerts fire once per bar" | The download contains no Alert, SendNotification or PlaySound call. | The sentence is quoted as the page's claim and then marked absent from the code; it is never repeated as fact. |
| 10 | "Measuring the difference tells us the panel's edge" | No trade rule, no costs, no out-of-sample test: a difference in a display is not an expectancy. | The draft states that nothing here is a backtest and that the numbers describe a display, not a strategy. |

Two further points the audit raised, which the draft states in its own words rather
than as findings:

- The qualitative result - that the page's closed-bar sentence contradicts the code -
  is established by reading the code, not by the measurement. The measurement only
  sizes the consequence.
- The port's table and counters are instrumentation added for this study. The
  original panel prints six rows and a summary line; the counters exist so a reader
  can recompute the rates from `runs.json`.
