# q4_relative_strength

**Question.** What do the sources say about relative strength as a selection criterion - an RS rating or percentile, proximity to the 52-week high, and the evidence in George & Hwang (2004) and Jegadeesh & Titman (1993) for why proximity to the high predicts returns. Quote the specific numbers.

**Notebook.** a37e3fda-4f93-41f3-a357-b8c2fb794299

## Answer

### 1. Relative Strength (RS) Rating / Percentile and 52-Week High Proximity

#### Mark Minervini, *Trade Like a Stock Market Wizard*
In the **"How to Pinpoint Stage 2"** section (printed p. 79 / PDF p. 94), Minervini defines an eight-point **Trend Template** as a strict qualifier: a stock must meet all eight criteria to be considered in a confirmed Stage 2 uptrend [1-3]:
* **Relative strength ranking (Criterion 8):** The relative strength ranking (as reported in *Investor’s Business Daily*) must be **no less than 70**, and **preferably in the 80s or 90s** for better selections [4].
* **Proximity to the 52-week high (Criterion 7):** The current stock price must be **within at least 25 percent of its 52-week high** (*"the closer to a new high the better"*) [4].
* **Distance from the 52-week low (Criterion 6):** The current stock price must be **at least 30 percent above its 52-week low**, with Minervini noting that many top selections are **100 percent, 300 percent, or greater** above their 52-week low before emerging from a consolidation [4].
* **Supporting sample statistics:** Minervini claims that **99 percent** of superperformance stocks in his sample traded above their 200-day moving average before their big advance, and **96 percent** traded above their 50-day moving average [3].

**Mechanical vs. discretionary:** While passing all eight Trend Template criteria is a hard, mechanical **qualifier** [2], Minervini explicitly treats **entry selection and timing as discretionary rather than purely mechanical**. In **"Riding the Tide; Timing the Waves"** and **"Look for Consolidation Periods"**, he notes that you do not buy a stock merely because it is in a Stage 2 uptrend [5]; instead, you look for the strongest leaders—those with the best earnings/sales, closest to a new high, and showing the greatest relative strength (**"The Best Stocks Make Their Lows First"**)—and evaluate *"various nuances"* over 3 to 60 weeks of price history to make an *"educated decision"* on whether a consolidation base is constructive [6, 7].

#### `MINERVINI-RULESET.md` (Document We Wrote Ourselves)
This document is our own engineering contract implementing Minervini's ruleset from *Trade Like a Stock Market Wizard* [8].
* **Section 1 ("Trend Template (the qualifier)")** records Minervini's thresholds (`<= 25% below` the 52-week high requiring `252+` daily bars; RS ranking `>= 70`, preferably `80s-90s`) and explicitly flags that his **99%** and **96%** moving-average figures are *"his claim about his sample, not a law of markets"* [1, 9].
* **Section 4 ("Relative strength: our number, not IBD's")** notes that Minervini's Criterion 8 relies on the **IBD Relative Strength rating** (a **1–99 percentile** of price performance against the whole market), which we do not license [10]. Instead, our own system computes a **percentile rank of a 12-month weighted price return** (weighting the most recent quarter heaviest) across a stated universe of symbols, labeled **"MVRS"** rather than "RS rating," and treats **70** against our own percentile as **our own threshold, not his** [10].

---

### 2. George & Hwang (2004), *"The 52-Week High and Momentum Investing"*

#### Why Proximity to the 52-Week High Predicts Returns
In the **Introduction** and **Section II.D ("Models with Anchors")**, George & Hwang argue that **price levels** are more important determinants of momentum than past price changes [11, 12]. They propose a behavioral **anchoring (reference-point)** mechanism:
* Traders use the **52-week high** as a reference point against which they evaluate incoming news [11].
* When good news pushes a stock **near or to a new 52-week high**, traders are **reluctant to bid the price higher** even when the news warrants it; the information eventually prevails, pushing the price up in a continuation [11].
* When bad news pushes a stock **far from its 52-week high**, traders are initially **unwilling to sell** at prices as low as the information implies; the information eventually prevails and the price falls [11].
* Traders' reluctance to update their priors is **price-level dependent**, peaking near and far from the 52-week high, while adjusting more quickly at intermediate price levels [11].

#### Specific Numbers (CRSP Stocks, July 1963 – December 2001)
Comparing top-30% winner minus bottom-30% loser portfolios held for 6 months—`(6, 6)` strategies—for Jegadeesh–Titman (JT) individual momentum, Moskowitz–Grinblatt (MG) industry momentum, and the 52-week high ratio (\\(P_{i,t-1} / \text{high}_{i,t-1}\\)) [13, 14]:

* **Table I (Unconditional raw returns, all months):**
  * **JT individual momentum:** Winner **1.53%**, Loser **1.05%**, Winner − Loser = **0.48% per month** (*t* = **2.35**) [15].
  * **MG industry momentum:** Winner **1.48%**, Loser **1.03%**, Winner − Loser = **0.45% per month** (*t* = **3.43**) [15].
  * **52-week high:** Winner **1.51%**, Loser **1.06%**, Winner − Loser = **0.45% per month** (*t* = **2.00**) [15].
* **Table II (Seasonality — Panel A excluding January / Panel B January only):**
  * Excluding January, the 52-week high strategy earns **1.23% per month** (*t* = **7.06**; Winner **1.30%**, Loser **0.07%**), outperforming JT (**1.07%**, *t* = **6.97**) and MG (**0.50%**, *t* = **3.92**) [16].
  * In January only, the 52-week high strategy loses **−8.27%** (*t* = **−5.49**) and JT loses **−6.29%** (*t* = **−4.48**) due to sharp January loser rebounds (**12.11%** for 52-week high losers; **11.2%** for JT losers) [16].
* **Table III (Pairwise comparisons):**
  * Within JT's **middle** portfolio (stocks without extreme past 6-month returns), the 52-week high strategy still earns **0.26% per month** (*t* = **1.33**) overall and **0.86% per month** (*t* = **6.28**) excluding January [17, 18].
  * Within the 52-week high **middle** portfolio, JT's strategy earns **0.27%** (*t* = **2.12**) overall and **0.30%** (*t* = **2.35**) excluding January—roughly one-third of the 52-week high non-January return [17, 18].
* **Table V (Cross-sectional regressions controlling for size, prior-month return / bid-ask bounce, and all three strategies jointly):**
  * For **(6, 6) raw returns**, the 52-week high strategy yields **0.65% per month** (*t* = **4.08**), compared to **0.38%** (*t* = **3.71**) for JT and **0.25%** (*t* = **2.83**) for MG [19, 20].
  * **Excluding January**, the 52-week high raw return is **1.06% per month** (*t* = **7.64**), versus **0.46%** (*t* = **4.39**) for JT and **0.22%** (*t* = **2.45**) for MG [19, 20].
  * On a **Fama–French risk-adjusted** basis for **(6, 6)**, 52-week high earns **0.86% per month** (*t* = **7.29**) all months and **1.13%** (*t* = **11.35**) excluding January (versus **0.38%** and **0.46%** for JT) [20, 21].
* **Table VI (Long-term reversals):**
  * While JT's `(6, 12)` strategy earns **0.24% per month** in the first 12 months (Table V) and reverses to **−0.13% per month** (*t* = **−2.65**) in the subsequent 12 months (`(6, ~12, 12)`), the **52-week high strategy shows no reversals** (**−0.02%** all months, *t* = **−0.23**; **0.16%** excluding January, *t* = **1.93**) [22-24]. George & Hwang conclude that returns predicted by the 52-week high are **permanent** [24].

---

### 3. Jegadeesh & Titman (1993), *"Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency"*

**Note on scope:** Jegadeesh & Titman (1993) **do not test proximity to the 52-week high**; their paper tests relative strength strategies formed on **J-month lagged returns** (buying the top decile of past winners and selling the bottom decile of past losers, held for K months) [25].

#### Why Relative Strength Predicts Returns
* **Not systematic risk or factor lead-lag:** In **Section IV (Table III)**, risk-adjusted returns slightly exceed raw returns because the zero-cost portfolios have negative betas [26]. In **Section III ("Sources of Relative Strength Profits")**, regressing 6-month/6-month profits on lagged squared market returns yields a negative coefficient (\\(\theta = -2.29\\), \\(t = -1.74\\); first half \\(-2.55\\), second half \\(-1.83\\)), ruling out lead-lag effects to common factors [27].
* **Delayed reaction to firm-specific information:** In **Section III** and **Section IX ("Conclusions")**, Jegadeesh & Titman conclude the profits are consistent with **market underreaction (delayed price reactions) to firm-specific information** [27, 28].
* **Earnings announcement evidence (Section VIII):** In the **first 6 months** after portfolio formation, past winners' quarterly earnings-announcement returns exceed past losers' by **over 0.7% on average** (accounting for roughly **25%** of the zero-cost portfolio return over that holding period) [29]. However, in **months 8 to 20** (and around earnings announcements in months 11–18), past losers realize higher announcement returns than past winners [30, 31].
* **Partial long-term dissipation (Section VI, Table VII):** The 6-month formation strategy's cumulative return reaches **9.5%** at month 12, then declines to about **4%** by month 36—losing **more than half** of its first-year excess return over the following two years (though the 2-year reversal *t*-statistic is **−1.27**, not statistically significant) [31-33].

#### Specific Numbers (Table I, CRSP Stocks, January 1965 – December 1989)
Across **32 strategies** (\\(J, K \in \{3, 6, 9, 12\}\\) months), all zero-cost (`Buy − Sell`) portfolios earn positive monthly returns, and all are statistically significant except the 3-month/3-month strategy without a 1-week lag (**0.32% per month**, *t* = **1.10**) [34, 35]:
* **Representative 6-month / 6-month strategy (Panel A, no lag):** Buy = **1.74%** (*t* = **4.33**), Sell = **0.79%** (*t* = **1.56**), **Buy − Sell = 0.95% per month** (*t* = **3.07**) [35], which **Section IX** reports as a **compounded excess return of 12.01% per year** on average [28]. With a 1-week lag (**Panel B**), **Buy − Sell = 1.10% per month** (*t* = **3.61**) [35].
* **Best-performing strategy (12-month formation, 3-month holding):** Yields **1.31% per month** (*t* = **3.74**) with no lag (Panel A: Buy **1.92%**, Sell **0.60%**) and **1.49% per month** (*t* = **4.28**) with a 1-week lag (Panel B: Buy **1.96%**, Sell **0.48%**) [35, 36].

📊 I could pull together a side-by-side comparison table of the exact `(6, 6)` and `(6, 12)` monthly returns and *t*-statistics across Minervini's qualifier thresholds, Jegadeesh & Titman (1993), and George & Hwang (2004) if you'd like to compare them at a glance.

## References (36)

- [1] source 55615bba — Why this file existsA rule that cannot be traced to a page is an opinion. Every check below names its source, and every check states what data it needs, so a criterion we cannot compute is visible as 
- [2] source fbf166b5 — I apply the Trend Template criteria (see below) to every single stock I’m considering. The Trend Template is a qualifier. If a stock doesn’t meet the Trend Template criteria, I don’t consider it. Even
- [3] source fbf166b5 — Novell topped in 1993. With the exception of a bear trap rally in 1995, the stock price spent the next five years in a stage 4 decline, falling more than 80 percent.Figure 5.10 Novell (NOVL) 1994–1996
- [4] source fbf166b5 — Trend TemplateThe current stock price is above both the 150-day (30-week) and the 200-day (40-week) moving average price lines.The 150-day moving average is above the 200-day moving average.The 200-da
- [5] source fbf166b5 — Riding the Tide; Timing the WavesBy using the Trend Template criteria, you will be able to immediately iden- tify companies that are in a stage 2 uptrend; there will be no guesswork involved. However,
- [6] source fbf166b5 — The top relative strength leaders in these groups typically lead their group’s advance from the beginning and are likely to show the greatest appreciation. When you see a growing number of names in a 