# Validity Review: @QuantifiedStrat, 28 Dec 2026

## A. Headline verdict

The post's headline number (Sharpe 1) is internally consistent with its own chart but is not supported as an edge: it sits within one standard error (0.28) of buy-and-hold QQQ's measured Sharpe of 0.86, with no methodology, code, or link to test it.

**Confidence: medium.** The arithmetic on the printed figures is checkable, and the benchmark comparison is decisive against the "worth running" reading; but with no methodology, the accuracy of the backtest itself cannot be assessed in either direction.

## B. Claim-by-claim

| Claim | Verdict | Reason |
|---|---|---|
| "Sharpe ratio of 1" | Unverifiable on this evidence | Chart prints 0.98, which rounds to 1 — internally consistent. But 0.98 vs QQQ's 0.86 is a gap of 0.12, well inside one standard error of 0.28; the figure is not distinguishable from passive equity exposure, and nothing is disclosed to reproduce it. |
| "Without optimization" | Unverifiable on this evidence | The 25% weight on the mean-reversion sleeve is itself a parameter. Per Chan ch. 6, the Kelly-consistent allocation is f = m/s² for each sleeve; a round 25% is a choice with no stated basis. Only two sleeves are shown — the 0% and the 25% version — so we cannot see whether 25% was selected after looking at others. |
| Trend and mean reversion are "almost polar opposites" so they combine well | Unsupported | Chan ch. 7 directly contradicts the framing: trending vs mean-reverting is horizon-dependent, not a fixed opposition, so "opposite" is the wrong model. And empirically the diversification gain is small: Sharpe moves 0.85 → 0.98 (0.13, less than half a standard error) while max DD worsens from -13.71% to -15.00%. |
| "Dynamic allocation of capital between the strategies" | Unverifiable on this evidence | No rule for the dynamics is given. The chart shows an average of 1.66% capital in QLD and 7.94% time invested — the "dynamic" mechanism is a black box. The $16,458 in capital transfer costs shows reallocation happened, but not how or why. |
| "Diversification across strategies matters (normally) more than across assets" | Unverifiable on this evidence | No source in the library tests a combined trend + short-horizon mean-reversion rule, so nothing here or in the library supports the ranking. The post's own chart is not a test of it: it never shows an assets-only diversified benchmark (e.g., the 11 ETFs held passively) for comparison. |
| Implicit: the combination beats what a reader could buy | Unsupported | QQQ delivered CAGR 17.15% at Sharpe 0.86 and QLD 29.61% at Sharpe 0.83 over the identical window, versus the strategy's 8.84% at Sharpe 0.98. The strategy's only advantage is max DD: -15.00% vs -35.62% (QQQ). Even scaled: QQQ at 15/35.62 ≈ 42% exposure would target the same drawdown with roughly 0.42 × 17.15 ≈ 7.3% CAGR at Sharpe ≈ 0.86 — close to the strategy's 8.84% at 0.98, a gap within noise. The return advantage is entirely a risk-scale illusion. |

## C. Three strongest objections, ranked

1. **The Sharpe "improvement" is statistically indistinguishable from doing nothing.** 0.98 − 0.86 = 0.12 against a standard error of 0.28 per series. The entire headline rests on a difference smaller than half a standard error.
2. **The absolute performance is dominated by a simple purchase.** QQQ compounded at 17.15% vs the strategy's 8.84% over 17 years; the strategy's edge is only drawdown, and drawdown-matched QQQ exposure (≈42%) delivers comparable CAGR at comparable Sharpe, with no code, no 216 signals, and no $24,091 in costs.
3. **The mechanism contradicts the cited literature and the chart's own diversification math.** Chan: trending vs mean-reverting is horizon-dependent, not polar opposition; Grimes: fade trades carry far higher transaction intensity — visible here as costs rising from $5,829 to $24,091 (a 4.1× increase) for 216 signals occupying 7.94% of the time and 1.66% of capital, while max DD worsened by 1.29 points.

## D. What would move this from unverifiable to supported

- The full backtest link (promised, absent), with code and data sources for both sleeves and the dynamic allocation rule.
- The signal definition, holding-period rule (per Chan, an OU half-life rather than a fixed setting), and stop-loss treatment for the mean-reversion sleeve.
- How the 25% weight and all other parameters were chosen, with evidence they were set before, not after, seeing results (or a sensitivity table across weights).
- Out-of-sample or walk-forward results, since 216 trades is a small sample for a Sharpe claim.
- An assets-only diversified benchmark (e.g., equal-weight the same 11 ETFs) to test the "strategies > assets" diversification claim directly.

## E. What a reader can take from this

The reasonable takeaway is narrow: a chart from an anonymous account printing Sharpe 0.98, CAGR 8.84%, and max DD -15.00% is a hypothesis, not a result — and even taken at face value, it does not beat risk-scaled QQQ (17.15% CAGR at Sharpe 0.86, rescaled to ≈42% exposure for a comparable drawdown) by more than noise, while incurring 4× the transaction costs of its own trend-only variant for a Sharpe gain of 0.13. The claim that strategy diversification beats asset diversification is untested here and uncorroborated in the literature, and the "polar opposites" framing is contradicted by Chan's horizon-dependence point. A reader should neither replicate this nor dismiss trend/mean-reversion combination research generally on its basis; the actionable item is the disclosure list in section D — if the author supplies it, the claim becomes testable, and until then the only defensible reading is that an undisclosed rule roughly matched a leveraged-ETF benchmark's risk-adjusted return.