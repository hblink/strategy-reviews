1. Supported. Published 12 Dec 2026 by Mohammadjavad Manashti (AlgoNexta), @mql5com posted 20 Dec 2026; page mql5.com/en/code/80923. **record.source**: published 2026-12-12, page URL, generatedAt 2026-12-20.

2. Unsupported — overstated as a measured result. Claim: “XAUUSD H1 profit factor 1.40 over 181 plans”; record says testable only partly via GC=F futures proxy, giving 1.45 over 261 plans with gates or 1.13 over 371 signals-only. **record.claims[0]** / **record.replay.GC=F**. Fix: “On GC=F futures (a proxy, not spot XAUUSD), the plan as written produced 1.45 over 261 plans with the author’s default gates and no costs.”

3. Unsupported — same claim, wrong plan count/signals on this feed. The record gives zero GBPUSD signals and zero plans because every hourly bar carries zero tick volume; it neither confirms nor contradicts 0.75 over 158 plans. **record.claims[1]** / **record.signals.GBPUSD 1h**. Fix: “GBPUSD H1 could not be tested on this feed: all 12,319 hourly bars carry zero tick volume, so the indicator emits no signals and no profit factor can be computed.”

4. Supported. Closed bars only, no repaint; swing known 4 bars after its low or high. **record.claims[2]** / **record-table.md**: “the port reads close, high and low of closed bars only and confirms a swing 4 bars after the pivot.”

Sentences asserting something the record does not contain:
- “The Pine port carries … both scores, and the author’s thresholds as inputs.” The record lists the carried items but does not explicitly state that the Pine file exposes the score thresholds as user inputs.
- “The trade plan takes the signal at the close …” and all other plan-execution sentences (stop-first convention, thirds at 1R/2R/3R, break-even, trailing, 80-bar time stop). These belong to the Python replay of written rules (record.replay.method, record.knownLimits), not to anything executed in Pine or on the MQL5 page.
- “Delta here is an estimate of order flow, not exchange data,” and “a measured bar is never compared with an estimated bar.” These quoted phrases do not appear in the record; they are attributed to the author but are not quoted fields in record.json or record-table.md.
