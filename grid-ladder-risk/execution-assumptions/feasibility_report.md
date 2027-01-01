# Execution assumptions move the grid study’s result

The execution correction lowers the one-year daily-grid median from **+1.25%** under the repository’s close-triggered model to **+0.56%** under the paper-inspired touch/limit proxy; the strict proxy returns **+0.53%**. That is a reduction of **0.69 percentage points** on the same **144 ticker-windows**. The lower-tail result also worsens: the fifth percentile changes from **−0.27%** to **−6.31%**, and the worst window from **−6.61%** to **−37.18%**. These figures come from the one-year daily rerun record [daily JSON](./out/exec_study_1d.json).

This is evidence that execution assumptions can dominate a small reported grid edge in this study. It is not a reproduction of the paper’s CME order-book experiment: the repo has daily and hourly OHLC bars, not market-by-order messages or order IDs. NotebookLM doctrine has now been checked against the user-selected five-source “Grid Trading Backtest” notebook; it informs interpretation but does not establish causation.

## Selected prior study and baseline

I selected `grid-ladder-risk` from `hblink/strategy-reviews` [2]. It is the closest match among the surveyed repo studies because it tests a long-only grid ladder, the strategy class the paper identifies as especially exposed to favourable phantom fills [1]. Its earlier record reports **+1.2%** median return across **144 one-year windows**, with a **−0.3%** fifth percentile and **−6.6%** worst window for the fixed-spacing grid. The rerun’s close model reproduces those figures to rounding: **+1.25%**, **−0.27%**, and **−6.61%**. The runner was checked against the original study implementation on matched windows; the per-window returns matched exactly for the sampled TQQQ and ARKK checks.

The source study uses four instruments: TQQQ, SOXL, ARKK and SPY. I pulled **2,509 daily bars per ticker** from 3 January 2017 to 24 December 2026. I also pulled **34,383–47,009 hourly bars per ticker** for a second, finer OHLC pass. Source and parameters are documented in each JSON record; the data provider is London Strategic Edge [API documentation][3].

## What changed in the rerun

All model variants retain the source study’s **2%** grid spacing, **10% of starting equity** per tranche, **5 bp per-side** transaction costs, and the same quarterly-spaced, one-year windows. The capped variant keeps its **20%** hard stop; the adaptive variant retains the source ATR-spacing rule. The account begins with **$100,000**. The benchmark is buy-and-hold across the same ticker and window, fully invested from the first close to the final close, with the same **5 bp** cost on entry and exit.

The daily comparison isolates four fill interpretations. `close` is the published backtest convention: trigger on a close crossing and fill at that close. `touch_close` requires the day’s range to touch the level but still fills at the close. `touch` fills at the resting level on a touch, or at the day’s open when the market gaps through it. `strict` requires a one-cent trade-through and applies the same gap-at-open rule. The gap treatment avoids awarding an order a resting-price fill when the bar opens beyond its limit. Each model permits at most one ladder action per bar.

| Daily execution model | Median return | Fifth percentile | Worst window | Median less matched buy-and-hold |
|---|---:|---:|---:|---:|
| Close-triggered source model | +1.25% | −0.27% | −6.61% | −23.77 pp |
| Touched, filled at close | +1.35% | −17.50% | −65.93% | −23.64 pp |
| Touch/limit with gap-at-open | +0.56% | −6.31% | −37.18% | −24.19 pp |
| Strict one-tick trade-through | +0.53% | −6.31% | −37.18% | −24.19 pp |
| Same-window buy-and-hold | +24.40% | — | — | — |

The table uses the per-window returns in the [daily record](./out/exec_study_1d.json). Buy-and-hold’s median is **+24.40%** after the same two-sided costs. The matched median excess return for the corrected touch model is **−24.19 percentage points**. The ladder’s positive absolute median is therefore not a relative-return advantage in this sample.

The `touch_close` row is deliberately shown as a diagnostic, not as a credible resting-limit fill. Requiring an intraday touch while retaining the close as the fill price creates a very different tail. It records a **−65.93%** worst window, compared with **−37.18%** for touch/limit at the level or gap-open. That contrast is one reason to state both the trigger and fill price explicitly.

The execution-model spread, measured as the median absolute per-window difference between close and touch returns, is **0.92 percentage points**. The fixed-versus-adaptive strategy spread under the close model is **0.40 percentage points**. The close and touch models also disagree on return sign in **20 of 144 windows**. Those measures support the paper’s central caution: measured performance can move more with fill assumptions than with a nearby strategy variation. They do not confirm its reported ES-specific fill frequency or queue-price effect.

## Hourly OHLC check and fill diagnostics

On the same calendar windows using hourly OHLC bars, the close model has a **+0.50%** median and the touch/limit proxy has **+0.56%**. The strict proxy has **+0.53%**. The hourly median model spread is **0.40 percentage points**, close to the **0.36 percentage-point** fixed-versus-adaptive strategy spread. The close and touch models differ in sign in **18 of 144 windows**. Hourly buy-and-hold has a **+25.25%** median after costs. These figures are in the [hourly record](./out/exec_study_1h.json).

The daily touch model produced **3,320 fills**, or **23.06 fills per window**. **57.3%** of those fills occurred on bars whose open had already crossed the resting level, and the proxy charged those at the open. Its signed one-bar markout averaged **−21.62 bp**, with a **33.36 bp day-clustered standard error**. The corresponding hourly touch model produced **4,964 fills**; its signed one-bar markout averaged **+10.00 bp**, with a **9.84 bp day-clustered standard error**. These OHLC markouts are noisy and do not establish a statistically reliable edge. The complete horizons, directional splits, fill counts and standard errors are recorded in the JSON files.

## Feasibility and remaining limits

The paper’s central *concept* is feasible to test with OHLC: compare a close-based backtest with a resting-price touch rule, charge gap-throughs at the open, and report strict and default-like readings. That transplant changes the daily median by **−0.69 percentage points** and makes the lower tail materially worse than the original close-model record.

The paper’s specific mechanism is not testable on this dataset [1]. It concerns Databento CME ES MBO events and FIFO queue position, including a feed-specific fill record that can appear before an aggressing order is removed from its prior resting price. Aggregated equity OHLC bars cannot identify order priority, queue ahead, the sequence of trades and cancels, or that event ordering. The one-action-per-bar restriction also prevents multiple levels from filling inside one bar. Results should be read as a bar-data sensitivity analysis, not as a calibrated simulation of the paper’s order-book rule.

## NotebookLM doctrine and research gates

The requested doctrine check was completed in the five-source **Grid Trading Backtest** notebook (`dca40113-bce4-4993-a7b6-99e14ecb9b3c`). No source-discovery search results were imported. NotebookLM judged **close-only fill optimism** the most direct interpretation of the daily close-vs-touch gap and **average-down tail risk** the most direct doctrine match for the −6.31% fifth percentile and −37.18% worst touch window. It treated the 3 bp touch-vs-strict median gap as only a modest signal consistent with fee/slippage concerns, and boundary failure as a plausible but unisolated contributor. It explicitly said the sources offer relevant doctrine, not empirical evidence that any mechanism caused these measured changes. The answer and its citations are captured in [the NotebookLM record](./notebook_grid_doctrine_capture.md).

The same answer cautions that these OHLC variants cannot establish queue priority, FIFO position, partial fills, or market impact. The paper’s minute-level Binance BTC/ETH experiment does not establish transfer to these ETF daily/hourly bars: asset class, regime, bar resolution, strategy details and costs differ. The notebook is an interpretive doctrine source, not a statistical test of the measured rerun.

The requested `nvidia/nemotron-3-super-120b-a12b` model was not available for analysis. OpenRouter returned HTTP 402 for insufficient credits, including on a minimal prompt. No model-written conclusions or numbers were used. This is also recorded in the JSON records.

The execution assumption changes the answer enough to justify a more precise test with tick or order-book data. This run establishes the feasibility of the *sensitivity analysis*, not the paper’s queue correction itself.

## Reproducibility files

- [Daily execution-model record](./out/exec_study_1d.json)
- [Hourly execution-model record](./out/exec_study_1h.json)
- [Comparison figure](./out/execution_model_comparison.png)
- [NotebookLM doctrine capture](./notebook_grid_doctrine_capture.md)
- Runner: `exec_study.py` (run as `python3 exec_study.py 1d` or `python3 exec_study.py 1h`).

## References

[1]: https://arxiv.org/abs/2612.42444 "When Backtests Lie: Execution Assumptions in Learned Market Making"
[2]: https://github.com/hblink/strategy-reviews/tree/main/grid-ladder-risk "Grid ladder risk study"
[3]: https://londonstrategicedge.com/api-documentation/ "London Strategic Edge API documentation"
