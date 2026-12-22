# Sigma Barriers — research notes (2026-12-22)

## What the market asks for

- Repeated complaints about arrow indicators that **repaint**, and an explicit 2026-07 request for
  "arrows confirmed on bar close". Source: forge.mql5.io/allanninal/range-filter-signals README
  ("Why it was built", "Non-repainting: the proof and how it was tested").
- The same project justifies itself with: closed-bar-only signals, one alert per bar, no alerts during
  history load, bar-by-bar parity across implementations, a "honest limits" section, and measured
  signal frequency rather than a profit claim.
- Review sites rank indicators by "signal accuracy and repainting" (quantzee.com/best-tradingview-indicators-2026).
- Listicles are saturated with RSI, MACD, VWAP, Bollinger, ATR, SuperTrend, Ichimoku; the most-boosted
  community scripts are LuxAlgo SMC and Lorentzian Classification (gainium.io, tradealgo.com).
- Conclusion: the crowded space is *signals*; the thin space is **risk sizing and honest evidence**.

## What the doctrine requires (NotebookLM "Secrets of the Trading Pros", id a37e3fda)

Asked: how should stops and targets be set; is MAE/MFE discussed; what are the pitfalls.

- The corpus does **not** discuss MAE/MFE as such. It does discuss how barriers should be set:
  - **AFML ch3 §3.3–3.4**: profit-taking and stop barriers are a dynamic function of estimated
    volatility (rolling EWM σ of returns) plus a vertical time barrier — the triple-barrier method.
  - **AFML ch13 §13.5–13.6**: stop/target pairs are chosen on a mesh of σ multiples (20×20, 100k paths)
    and validated out of sample; the pair is not eyeballed on the same history that judges it.
  - **Grimes, The Art and Science of Technical Analysis ch8**: fixed-percentage stops are suboptimal
    across volatility regimes; an initial stop should not sit closer than one average bar's range.
- 42 references returned for this question.

## Design review (@preset/code, qwen/qwen4-35b-a3b:tee, $0.00054)

Objections that changed the build:
1. **Overlapping windows are pseudo-replication** — N=500 with h=20 is ~25 independent blocks, so
   percentiles look far more precise than they are. Fix: non-overlapping windows by default, and report
   n as independent.
2. **`ta.stdev` is SMA-based, not EWMA** — hand-roll RiskMetrics EWMA variance once over the series and
   index it; never recompute inside the window loop. Guard completion (`e + h <= bar_index`) and report
   how many candidates were dropped for lack of history.
3. **In-sample mesh and an unstable tail** — P95 over ~25 tail observations, with k chosen on the same
   data, is the exact doctrine violation the design was meant to avoid. Fix: gate each percentile on a
   minimum n, echo k as a user input, and stamp "no out-of-sample split".
4. Minor: label levels in **one** unit (σ only); mixing EWMA-σ and ATR makes readers treat a return
   estimator and a range estimator as interchangeable.

Panel must disclose: "descriptive quantile of past excursions, not a signal, not a backtest, not a
forward probability"; n and the date range; definitions (close-to-extreme, bar highs/lows, no fees);
that P50 is exceeded half the time by construction; that k_stop/k_target are user inputs chosen on the
displayed data.

Conditioning on an entry rule: **no, for v1** — unconditional adverse excursion from arbitrary bars is
the conservative envelope for any future entry rule.

## Preset outputs

- `@preset/free-fast` returned five themes (repaint prevention, alert fidelity, parity/transparency,
  demand benchmark, community momentum) — 458 chars, usable as a checklist.
- `@preset/free-models` returned an **empty string** for the extraction prompt (nemotron streaming,
  second failure of this kind today); recorded as a failed step, not a result.

## The product

An indicator that answers "how wide should my stop be" with a measured distribution instead of a
prediction: EWMA-σ-scaled MAE/MFE quantiles over independent completed windows, a stop-inside share,
a triple-barrier count, and a panel that states its own sample size and in-sample status. No arrows.
