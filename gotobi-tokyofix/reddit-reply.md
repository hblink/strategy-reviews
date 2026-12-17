I rebuilt this from your MQL5 rather than from the post, because the repo ships no Pine at all, and measured it on 62,192 USDJPY H1 bars from 2017 to 2026. The anomaly is real. The profit factor is not, and the difference is the cost line.

**What the rule earns before costs**

558 trades, one per eligible Tokyo day, 15-pip stop, no commission and no swap — the same assumptions as your `metadata.json`:

| | Gross, zero cost | Net, 2.0 pips |
| --- | --- | --- |
| Mean per trade | **+1.64 pips** | −0.36 pips |
| t-statistic | 3.06 | −0.67 |
| Total | +917 pips | −199 pips |
| Profit factor | 1.42 | 0.93 |

A t of 3.06 over ten years is not noise, and the direction is the strongest part of the idea: take the identical rule long and it loses 3.42 pips a trade in sample and 4.33 out of sample. The short side is carrying something real.

**Where 1.77 goes**

Breakeven is 1.64 pips of round-trip cost. A one-hour USDJPY round trip is roughly 1.0 pip of commission, 0.6 of spread and 0.2–0.4 of slippage at 01:00 UTC, so 1.8 to 2.0 all in. Your backtest sets commission and swap to zero, which is exactly the gap.

Two other things don't reconcile. `metadata.json` says 1.77 and 401.28; the screenshot says 1.82 and 647.73 on the same 264 trades. Those are two different runs presented as one result. And over your 2022-01-01 to 2026-11-12 window I get 271 trades — the entry timing agrees — but a gross profit factor of 1.32, not 1.77.

**The uncomfortable part**

A t-test asks whether the mean is positive, not whether it is the best of nineteen attempts. Deflating for the sixteen filter combinations plus the variants gives a deflated Sharpe of 0.64 against the 0.95 threshold, and separating this result from selection at that trial count would need about 11,000 trades. So even the gross edge is not yet proven. That applies to my number as much as yours.

**If anyone ports this to TradingView**

I ran a Pine reconstruction through a non-TradingView engine and checked it against an independent pandas reference on 20,000 bars: 178 of 178 entries identical, 131 of 178 exits identical. Every divergence is a bar where the engine evaluated the stop on the close and filled at the close, ignoring a stop that was touched inside the bar. That overstates the run by 34.7%. Worth knowing before trusting any Pine version of this, mine included.

**Also tested, since the thread asked**

Weekend Gotobi days moved to the Friday is mechanically correct and adds 213 trades, but it makes the out-of-sample mean worse (−0.17 to −0.75). None of the sixteen combinations is positive in both halves at two pips. The filters don't rescue it; only a cheaper broker does.

Everything is reproducible and nothing is behind a paywall: trade log, the record with every number and interval, the reference script, and a claims ledger where each of your statements is marked verified, observed or not reproduced.

https://github.com/hblink/strategy-reviews/tree/main/gotobi-tokyofix

Corrections welcome, especially on the 1.32 to 1.77 gap — that is the part your tick-level tester can see and my H1 bars cannot.
