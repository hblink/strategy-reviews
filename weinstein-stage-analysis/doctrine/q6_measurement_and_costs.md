# q6_measurement_and_costs

**Question.** For a single-instrument timing rule tested on a few hundred trades, what must the report contain to avoid overfitting - deflated Sharpe ratio inputs, number of trials, purged or out-of-sample splits - and what do the sources say about realistic spread and market impact costs for liquid US equities? Quote with references.

**Notebook.** a37e3fda-4f93-41f3-a357-b8c2fb794299

## Answer

### 1. What the Report Must Contain to Avoid Overfitting

Before looking at metrics, two structural caveats in the sources apply directly to a **single-instrument timing rule tested on a few hundred trades**:
* **Single-instrument risk:** In *Advances in Financial Machine Learning* (Chapter 11, Section 11.4), López de Prado recommends: *"Develop models for entire asset classes or investment universes, rather than for specific securities (Chapter 8). Investors diversify, hence they do not make mistake X only on security Y. If you find mistake X only on security Y, no matter how apparently profitable, it is likely a false discovery"* [1].
* **Parameter budget with limited independent data:** In *Quantitative Trading* ("Data-Snooping Bias"), Ernest P. Chan warns that *"The less independent data you have, the fewer adjustable parameters you should employ in your trading model"* [2]. He offers a discretionary rule of thumb rather than a mechanical law: *"As a rule of thumb, I would not employ more than five parameters, including quantities such as entry and exit thresholds, holding period, or the lookback period, in computing moving averages"* [2]. He also notes that qualitative choices (such as entering at the open vs. close or holding overnight) act as tweaks that inflate backtest performance [2].

To guard against backtest overfitting, the sources require the report to include the following:

#### A. Deflated Sharpe Ratio (DSR) Inputs and Threshold
In *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality* (Bailey & López de Prado, 2014, "The Deflated Sharpe Ratio" and "A Numerical Example") and *Advances in Financial Machine Learning* (Chapter 14, Section 14.7.3), DSR adjusts the Probabilistic Sharpe Ratio (PSR) for both non-normal returns and multiple testing [3-5]. Whereas a standard Sharpe ratio uses only mean and standard deviation, **DSR requires five additional inputs** (seven total) [6]:
1. **Estimated Sharpe ratio (\\(\widehat{SR}\\)):** Computed in the original (non-annualized) sampling frequency [4, 7].
2. **Sample length (\\(T\\)):** The number of observed returns [4, 6, 7].
3. **Skewness (\\(\hat{\gamma}_3\\))** of the strategy's returns distribution [4, 6, 7].
4. **Kurtosis (\\(\hat{\gamma}_4\\))** of the strategy's returns distribution (\\(\gamma_4 = 3\\) for Gaussian returns) [4, 6, 7].
5. **Number of independent trials (\\(N\\))** conducted during strategy selection [4, 6, 8].
6. **Variance of the estimated Sharpe ratios across trials (\\(V[\{\widehat{SR}_n\}]\\))** [4, 6, 8].

As Bailey & López de Prado (2014, "A Numerical Example") state: *"The investor, who is familiar with a paper recently published by the Journal of Portfolio Management, asks the strategist to disclose: i) The number of independent trials carried out (\\(N\\)); ii) the variance of the backtest results (\\(V[\{\widehat{SR}_n\}]\\)); iii) the sample length (\\(T\\)); and iv) the skewness and kurtosis of the returns (\\(\hat{\gamma}_3, \hat{\gamma}_4\\))"* [9]. In *Advances in Financial Machine Learning* (Chapter 14, Section 14.7.4), López de Prado specifies that DSR *"should exceed 0.95, for the standard significance level of 5%"* [10].

#### B. Complete Record of the Number of Trials
Both the paper and book emphasize that hiding failed configurations invalidates overfitting tests:
* In *Advances in Financial Machine Learning* (Chapter 11, Section 11.4), López de Prado instructs: *"Record every backtest conducted on a dataset so that the probability of backtest overfitting may be estimated on the final selected result (see Bailey, Borwein, López de Prado, and Zhu [2017a] and Chapter 14), and the Sharpe ratio may be properly deflated by the number of trials carried out (Bailey and López de Prado [2014b])"* [1].
* In Chapter 12, Section 12.5, he adds: *"That is the reason it is imperative to control for the number of trials (\\(I\\)) in the context of WF backtesting. Without this information, it is not possible to determine the Family-Wise Error Rate (FWER), False Discovery Rate (FDR), Probability of Backtest Overfitting (PBO, see Chapter 11) or similar model assessment statistic"* [11].
* In *The Probability of Backtest Overfitting* (Bailey, Borwein, López de Prado & Zhu, 2015, Section 5.2), the authors write: *"First, the researcher must provide full information regarding the actual trials conducted, to avoid the file drawer problem (the test is only as good as the completeness of the underlying information), and should test as many strategy configurations as is reasonable and feasible. Hiding trials will lead to an underestimation of the overfit..."* [12].

#### C. Purged, Embargoed, and Combinatorial Out-of-Sample (OOS) Splits
The sources explain why a single hold-out split or standard walk-forward (WF) test is insufficient, and what should replace them:
* **Why hold-out and walk-forward fall short:**
  * *The Probability of Backtest Overfitting* (Bailey et al., 2015, Abstract) states: *"Standard statistical techniques designed to prevent regression overfitting, such as hold-out, tend to be unreliable and inaccurate in the context of investment backtests"* [13].
  * *Advances in Financial Machine Learning* (Chapter 11, Section 11.6) explains that *"One disadvantage of the walk-forward method is that it can be easily overfit. The reason is that without random sampling, there is a single path of testing that can be repeated over and over until a false positive appears"* [14]. In Chapter 12, Section 12.5, López de Prado also notes that WF backtests exhibit high variance because a large share of decisions can depend on a small portion of the dataset [11].
* **Purging and Embargoing:** In *Advances in Financial Machine Learning* (Chapter 7, Section 7.4), López de Prado defines two mandatory leakage controls for cross-validation on financial time series:
  * **Purging:** *"One way to reduce leakage is to purge from the training set all observations whose labels overlapped in time with those labels included in the testing set"* [15].
  * **Embargoing:** *"In addition, since financial features often incorporate series that exhibit serial correlation (like ARMA processes), we should eliminate from the training set observations that immediately follow an observation in the testing set. I call this process 'embargo'"* [15].
* **Combinatorial Purged Cross-Validation (CPCV) and CSCV / PBO:**
  * *Advances in Financial Machine Learning* (Chapter 12, Section 12.4.2 & Section 12.5) specifies **CPCV**, which partitions \\(T\\) observations into \\(N\\) groups, computes all training/testing splits of size \\(N-k\\) and \\(k\\), applies purging and embargoing, and derives a **distribution of Sharpe ratios across multiple paths** rather than relying on a single historical path [16, 17].
  * *The Probability of Backtest Overfitting* (Bailey et al., 2015, Section 2 & Section 4) uses **Combinatorially Symmetric Cross-Validation (CSCV)** to form equal-sized (\\(T/2\\)) training and testing sets across all \\(\binom{S}{S/2}\\) combinations of \\(S\\) time slices, reporting the **Probability of Backtest Overfitting (PBO)**, the **logit distribution \\(f(\lambda)\\)**, the **OOS performance degradation (\\(\text{SR}_{\text{OOS}}\\) vs. \\(\text{SR}_{\text{IS}}\\))**, and the proportion of negative OOS combinations (\\(\text{Prob}[R_{n^*} < 0]\\)) [63, 64, 67, 257–259].

---

### 2. Realistic Spread and Market Impact Costs for Liquid US Equities

#### A. Bid-Ask Spread and Baseline Transaction Costs
In *Quantitative Trading* ("How Will Transaction Costs Affect the Strategy?" and "Transaction Costs"), Ernest P. Chan provides concrete baseline figures for large-cap liquid US equities (S&P 500 stocks):
* *"You can typically estimate it by taking half the average bid–ask spread of a security and then adding the commission if your order size is not much bigger than the average sizes of the best bid and offer. If you are trading S&P 500 stocks, for example, the average transaction cost (excluding commissions, which depend on your brokerage) would be about 5 basis points (that is, five-hundredths of a percent). Note that I count a round-trip transaction of a buy and then a sell as two transactions—hence, a round trip will cost 10 basis points in this example"* [18].
* In Example 3.7 ("Transaction Costs"), Chan applies this *"standard 5-basis-point-per-trade transaction cost"* (`onewaytcost=0.0005`) to an S&P 500 universe backtest, demonstrating that deducting 5 bps per one-way trade can turn a positive gross Sharpe ratio sharply negative [19-21].
* In *Quantitative Trading* ("Minimizing Transaction Costs"), Chan also notes that institutional traders typically avoid stocks priced below \$5 because *"percentage-wise they also have a wider bid–ask spread and therefore increase your total liquidity costs"* [22].

In *Trading And Exchanges* (Larry Harris, Chapter 14 & Chapter 21), the book summarizes bid-ask spreads as *"the price impatient traders pay for immediacy"* (buying at the ask and selling at the bid) [23] and emphasizes that traders must track explicit costs (commissions, fees), implicit costs (bid-ask spreads and price impacts), and missed-trade opportunity costs [24, 25].

#### B. Market Impact, Slippage, and Order Sizing
* **Definition and order-size threshold:** In *Quantitative Trading* ("How Will Transaction Costs Affect the Strategy?"), Chan defines market impact: *"when you buy or sell a large chunk of securities, you will not be able to complete the transaction without impacting the prices at which this transaction is done. (Sometimes just displaying a bid to buy a large number of shares for a stock can move the prices higher without your having bought a single share yet!) This effect on the market prices due to your own order is called market impact, and it can contribute to a large part of the total transaction cost when the security is not very liquid"* [26].
* **1% ADV rule of thumb:** In *Quantitative Trading* ("Minimizing Transaction Costs"), Chan gives a discretionary sizing guideline: *"As a rule of thumb, each order should not exceed 1 percent of the average daily volume. As an independent trader, you may think that it is not easy to reach this 1 percent threshold, and you would be right when the stock in question is a large-cap stock belonging to the S&P 500"* [27]. He adds that slicing large orders over time reduces market impact but increases **slippage** (the difference between the signal-trigger price and average execution price) [28].
* **Implementation shortfall and estimation models:** In *Advances in Financial Machine Learning* (Chapter 14, Section 14.6), López de Prado states that backtests must report **broker fees per turnover** and **average slippage per turnover** (for example, filling above the mid-price at order submission) [29]. In Chapter 19 (Sections 19.3.2 and 19.4.1), he describes estimating effective spreads via the Roll (1984) model and estimating **market impact** via **Kyle's lambda** (\\(\Delta p_t = \lambda (b_t V_t) + \varepsilon_t\\)) and **Hasbrouck's lambda** (regressing log price changes on signed square-root dollar volume) [30-32].

**What the sources do not contain:** Aside from Chan's 5 bps one-way (10 bps round-trip) estimate for S&P 500 stocks when order size is near the best bid/offer [18] and his 1% ADV order-size rule of thumb [27], the sources in this notebook **do not provide a specific fixed basis-point or cents-per-share numerical estimate for market impact** in liquid US equities—instead, they treat market impact as a function of order size, liquidity, and order-flow imbalance (such as Kyle's or Hasbrouck's lambda) [26, 27, 31, 32].

🔍 If you'd like, I can check whether your own Pine Script or markdown notes in this notebook (such as your asset-growth backtest) use different cost assumptions, or I can research empirical US equity market-impact benchmarks on the web for you to review.

## References (32)

- [1] source 3170bf10 — Develop models for entire asset classes or investment universes, rather than for specific securities (Chapter 8). Investors diversify, hence they do not make mistakeXonly on securityY.If you find mist
- [2] source 919c161d — are really suitable for building predictive model. Furthermore, as discussed in Chapter 2, regime shifts may render even data that are just a few years old obsolete for backtesting purposes. The less 
- [3] source 3170bf10 — FIGURE 14.2 PSR as a function of skewness and sample lengthtails ( ). Figure 14.2 plots P̂SR for = 3, ŜR = 1.5 and SR∗ = 1.0 as a function of4 43 and T.14.7.3 The Deflated Sharpe RatioThe deflated Sh
- [4] source 24629bae — Our earlier analysis has shown a second source of inflation, caused by selection bias. Both sources of inflation, when conflated, can lead to extremely high estimated values ̂ , even when the true SR 
- [5] source 24629bae — the skewness of the returns distribution and ̂ is the kurtosis of the returns distribution for the selected strategy. Z is the cumulative function of the standard Normal distribution.Essentially, DSR 
- [6] source 24629bae — Note that the standard ̂ is computed as a function of two estimates: Mean and standard deviation of returns. DSR deflates SR by taking into consideration five additional variables: The non-Normality o