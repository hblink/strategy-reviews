# Independent check of the comparison, glm-5.4

Before the comparison note was written, the numbers behind it were sent to an independent model
for a consistency review: `glm-5.4`, 16,000 token budget, reasoning effort medium, through the
OpenRouter-compatible proxy, 2026-12-17. The prompt listed the two grids, the nominal rates, the
correlation and effective-trial figures, the Deflated Sharpe results and the engine parity, and
asked four questions: whether the pass counts are arithmetically coherent with the nominal rates,
whether the proposed explanation of the gap between the coins holds, whether the DSR construction
is defensible, and which parts of the intended claim the numbers support.

Two corrections were adopted from the review and are visible in
[comparison.md](comparison.md): the claim that the plain coin's higher pass rate is explained by a
wider shoulder outweighing a smaller effective trial count was dropped, and so was the sentence
calling the article's 3 of 200 a fluke of its generator and its spot data. The reviewer's point
that the *difference* between the coins is the anomaly, not either coin's marginals, is what led
to measuring the per-pass tails over all 100,000 passes and to the out-of-sample half-split test.

The answer follows verbatim.

---

**1. Arithmetic vs nominal rates** (two-sigma binomial bands, sd = sqrt(200p(1−p))):

- A at 3.53: 13 vs 10% → mean 20.0, sd 4.24, band [11.5, 28.5]. **Inside** (13 is 1.65σ low).
- B at 3.53: 28 vs 10% → same band. **Inside**, barely (28 is 1.9σ high; 28.5 is the edge).
- A at 3.72: 8 vs 4.9% → mean 9.8, sd 3.05, band [3.7, 15.9]. **Inside** (0.6σ low).
- B at 3.72: 14 vs 4.9% → same band. **Inside** (1.4σ high).

All four are individually compatible with the nominal rates, so nothing is arithmetically broken — but note the coins differ significantly from each other at 3.53: 13 vs 28 is a ~2.3σ two-sample difference. That is the anomaly, not the marginals.

**2. Your proposed explanation does not hold.** Widen the shoulder: at sd 0.995 vs 1.026, the standardized bars are 3.548 vs 3.441, right-tail ≈ 0.00019 vs 0.00029 — a factor ~1.5. Shrink effective trials: 1−(1−p)^N_eff gives ≈5.4% (A, N_eff 292) vs ≈1.8% (B, N_eff 62) — a factor ~3 the other way. Net prediction: B should clear *less* than half as often as A, not twice as often. The numbers themselves also disagree internally: B's measured per-pass tail (0.10% over 3,000 seeds) combined with N_eff = 62 predicts ~6% per search (~12/200), not 14%. What reconciles it: the mean pairwise correlation (and hence N_eff) is a poor summary of the dependence structure — B likely has clustered/tail-dependent seeds (a subset of near-duplicate direction vectors that are jointly extreme), so the max behaves closer to the iid-500 case than N_eff = 62 implies. Alternatively, some of B's 0.10%/1.026 comes from a fat right tail (skew) that sd understates. Don't publish the "shoulder outweighs N_eff" line.

**3. DSR construction.** Mostly defensible, with two flags. (a) Using N = 500 while the trials are dependent overstates the expected-max benchmark E[max SR] ≈ sqrt(2 ln N) for B; with N_eff = 62 the hurdle SR* drops and PSR/DSR would rise somewhat. Given median 0.46 and max 0.92, the "0 of 200 above 0.95" verdict almost certainly survives, but the reported DSR values are biased downward, more for B than A. (b) V[SR_n] measured across trials is fine, but the expected-max formula assumes independence — same caveat. Minor: sqrt(443−1) vs sqrt(443) is a 0.11% change in SR, immaterial; winner's own skew/kurtosis is standard Bailey–López de Prado. Also state that 0.95 is a convention, not a calibrated test level under dependence.

**4. The publishable sentence.** Supported: (i) A clears 3.72 in 4.0% (CI 2.0–7.7, includes the 4.9% chance rate); (ii) no search of either coin reaches DSR 0.95 (max 0.912/0.924). Not supported: (iii) "the article's 3/200 is a fluke." 3/200 = 1.5% vs an expected ~4.9% is itself ~2σ low (band [3.7, 15.9] at 3.72-equivalent rates; 3 is below it) — but that's a statement about the article's *outcome*, and you cannot decompose it into "its generator" vs "its spot data" from these runs; you didn't run the article's generator on its data or your generator on its data. Worse, your own results show generator structure materially changes pass rates (4.0% vs 7.0% at 3.72; 6.5% vs 14% at 3.53, ~2.3σ apart), which cuts against dismissing generator effects as flukes. Drop "fluke of its generator and its spot data" and "more honest"; what the data support is: "under both coins the winner clears 3.72 at roughly the chance rate (4–7%) and never survives deflation; the article's 3/200 is at the low edge of the chance range and is not evidence of a superior coin."
