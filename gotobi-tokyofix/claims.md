# Claims

Each claim is marked **verified** (an independent recomputation agrees), **observed**
(read out of the artefact itself), **not reproduced** (the measurement disagrees) or
**unverified** (no reference exists here). Numbers are from `record.json`.

## From the post

| # | Claim | Status |
| --- | --- | --- |
| 1 | "Short-only USDJPY at the Tokyo fix, days 5/10/15/20/25/30 plus month end, one hour hold, 15-pip stop" | **verified** against `ForexLAB_TokyoFix_USDJPY.mq5` v1.10, including the details the post omits: weekends are skipped and never shifted, Japanese holidays are not filtered, one trade per Tokyo day |
| 2 | "Profit factor 1.77, net profit 401.28, 264 trades, max balance drawdown 6.92%" | **observed** in `metadata.json`; **not reproduced**: the same rule on H1 bars over the same 2022-01-01 to 2026-11-12 window gives 271 trades and a gross profit factor of 1.32, and −99 pips net of 2.0 pips round-trip cost |
| 3 | The screenshot's "profit factor 1.82, net 647.73, drawdown 9.88% / 10.66%" | **observed** in the post image; it is a different run from claim 2 — same 264 trades, different money — so the post and the repository are not describing one backtest |
| 4 | "The Tokyo fix creates systematic USDJPY buying pressure on those dates" | **partly supported**: Ito & Yamada (2017) find customer orders predictably biased toward buying the foreign currency into the Tokyo fix, and fixing prices biased above the window's median. The EA does not trade that flow; it enters at the fix and holds the hour after, when the pressure ends |
| 5 | "The edge is in the timing, not the indicator" | **verified in direction**: the identical rule taken long loses 3.69 pips a trade, so the short side carries the signal; **not verified in size**: 1.64 gross pips a trade is smaller than the cost of the round trip |

## From the thread

| # | Claim | Status |
| --- | --- | --- |
| 6 | "Would the result change if u add swap and commissions?" | **verified, and it decides the strategy**: breakeven is 1.64 pips of round-trip cost; at 2.0 pips the profit factor is 0.93 and ten years lose 199 pips. The repository's backtest sets commission and swap to zero |
| 7 | "Gotobi days that fall on a weekend move to the Friday" | **verified as market mechanics** (113 weekend Gotobi dates in ten years; a Tokyo-date Saturday settles on the preceding Friday), **not verified as edge**: the shift adds 213 trades, improves in-sample mean from −0.44 to −0.23 pips and makes out-of-sample worse (−0.17 to −0.75) |
| 8 | "You need an out-of-sample holdout" | **done, insufficient as validation**: 2024-2026 was held out and no variant of the sixteen is positive in both halves, but a single holdout evaluates the rule as if only one trial had been run (Bailey, Borwein, López de Prado & Zhu, 2015). Deflating for the nineteen variants actually tried gives a deflated Sharpe of 0.64 against a 0.95 threshold, and the sample needed to separate the result from selection at that trial count is 11,236 trades — see `AUDIT-NOTEBOOK.md` |
| 9 | "The logic is already available on YouTube" | **unverified** and irrelevant to the arithmetic; no source was supplied |
| 10 | "Real ticks, 99% history quality, 197 million ticks" | **unverified**: no tick archive was available, and the H1 reconstruction cannot confirm or deny tester-level fills. It also cannot explain a 1.32 to 1.77 profit factor gap on its own |

## What the repository itself concedes

`metadata.json` lists the limitations the author already knew: no out-of-sample run, all
entries short, no tick data in the package, and **zero commission and swap**. The last one
is not a limitation, it is the result. The three findings in this review that the author
did not state are: the two sets of published numbers disagree with each other; the gross
profit factor does not reproduce (1.32 against 1.77); and the weekend rule the thread
raised is correct but worthless.

## What the notebook audit changed

Claim 8 was re-marked on 2026-12-17, when the reference NotebookLM library was
re-authenticated and could be consulted. No other status moved: the audit found no
arithmetic error in the measurements, only that a t-statistic was doing work that a
deflated statistic should have done. The library also turned out to contain nothing on the
Tokyo fix, so claims 4 and 5 still rest on Ito & Yamada and the FSB report rather than on
the notebook.
