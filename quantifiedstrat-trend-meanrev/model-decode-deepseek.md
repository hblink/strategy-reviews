## 1. Formal testable specification

The claim to be tested is that, over 2010–2026, a daily portfolio combining (i) trend following on a fixed universe of 11 ETFs and (ii) a short-term mean-reversion strategy trading QLD, with capital dynamically transferred between the two sleeves and with trading costs deducted, earns a Sharpe ratio of 0.98 without parameter optimization; the trend-only comparator earns 0.85, and adding the QLD sleeve raises CAGR from 6.43% to 8.84%.

A replicable specification needs, for each date \(t\): total returns \(r_{i,t}\) for each of the 11 ETFs and \(r_{Q,t}\) for QLD; trend signals and holding weights \(w_{i,t}\); a mean-reversion state \(m_t\in\{0,1\}\); the QLD allocation \(a_t\); trend-sleeve scaling so that allocations sum as specified; turnover and transfer costs; and the portfolio return
\[
R_{p,t}=\sum_i w_{i,t-1}r_{i,t}+a_{t-1}r_{Q,t}-\text{costs}_t-\text{financing}_t.
\]
CAGR, volatility, Sharpe, maximum drawdown and CAR/DD then need explicit formulas, annualization and risk-free convention.

The post supplies the ETF count (11), the instrument QLD, the labels “trend following” and “short-term mean reversion,” 216 mean-reversion entry signals, 7.94% mean-reversion time invested, 1.66% average capital allocated to QLD, 100.00% average total capital invested, aggregate transaction costs ($5,829 trend-only; $24,091 combined), “capital transfer costs” of $16,458, initial capital of $100,000, the 25% label on the combined line, the approximate 2010–2026 window and the printed performance statistics. It does not name the 11 ETFs or fix survivorship, vendor, dividend adjustment or corporate-action treatment; the count is supplied and the universe is omitted.

The trend signal is omitted: there is no statement of moving-average crossover, breakout, slope or other rule; no lookback, entry band, exit band, long-only versus long/short choice, stop, maximum holding period, signal evaluation time or lag. Rebalance frequency is omitted. Position sizing per ETF is omitted: equal weight, inverse volatility, risk parity, capped concentration, gross and net exposure, leverage and cash treatment are all unspecified. “Average total capital invested 100.00%” implies a fully invested average but does not establish that gross exposure was always 100%, nor does it exclude offsetting cash or leverage.

For QLD mean reversion, the entry trigger is omitted; “short-term” fixes no lookback or threshold. Exit is omitted. Holding period is not supplied; if the 216 entries are non-overlapping, 7.94% of 17 years times 252 trading days gives about 340 active days, or roughly 1.57 trading days per entry—this is only an implication and overlapping positions would change it. The 25% in the line label is supplied as a number but its meaning—initial allocation, maximum, conditional allocation, notional cap or average target—is omitted. The dynamic allocation rule is omitted, as is whether the QLD allocation takes priority, changes with volatility or signals, or is fixed whenever a signal is active. The transfer mechanism between sleeves is omitted except that transfer costs exist; which ETF is sold, in what amount, at what time, with what partial or whole-position rule, is not stated. Average QLD allocation of 1.66% and total invested of 100% imply that the trend sleeve was scaled down when QLD was on, but the implementation is omitted.

The cost model is only partly supplied. Dollar totals for transaction costs and transfers are printed; commission per trade, bid-ask spread, slippage, market impact, ETF expense ratios, borrow or financing cost, dividend withholding, taxes and the timing of the transfer cost relative to signal execution are omitted. The return convention is partly implied by “CAGR” but otherwise omitted: whether returns are total returns with dividends reinvested, whether Sharpe uses arithmetic mean excess return or CAGR over volatility, what risk-free rate is used, whether returns are daily and annualized at 252, and whether transaction costs are already deducted from the printed CAGR and final equity. The final equity figures are printed, but the stated 17-year CAGR and final capital are not mutually consistent, as shown below.

## 2. Arithmetic audit

Taking CAGR divided by printed Sharpe as the stated implied volatility gives:

- Trend-only: \(0.0643/0.85=0.07565\), or 7.56% annualized volatility.
- Combined: \(0.0884/0.98=0.09020\), or 9.02% annualized volatility.

Strictly, Sharpe uses arithmetic mean excess return, not geometric CAGR, so these are nominal ratios rather than exact volatility reconstruction. At face value they imply that adding the QLD sleeve raises volatility by about 1.46 percentage points. The drawdown-to-return checks work arithmetically: \(6.43/13.71=0.47\) and \(8.84/15.00=0.59\), matching the printed CAR/DD figures. A 7.6%–9.0% volatility portfolio with 13.7%–15.0% maximum drawdowns over 17 years is not arithmetically unusual.

The incremental CAGR from the printed figures is
\[
8.84\%-6.43\%=2.41\text{ percentage points per year}.
\]
That raw incremental magnitude is small enough to appear plausible in isolation. However, the printed final equities do not match the printed CAGRs over 17 years. At 6.43%, $100,000 compounds to
\[
100{,}000(1.0643)^{17}\approx \$288{,}500,
\]
not $320,088. The CAGR implied by $320,088 is
\[
(3.20088)^{1/17}-1\approx 7.08\%.
\]
At 8.84%, $100,000 compounds to
\[
100{,}000(1.0884)^{17}\approx \$422{,}100,
\]
not $552,967. The CAGR implied by $552,967 is
\[
(5.52967)^{1/17}-1\approx 10.58\%.
\]
Using the final-equity growth rates would make the incremental CAGR about \(10.58-7.08=3.50\) percentage points, not 2.41. All of the printed return figures therefore cannot hold simultaneously under standard 17-year compound growth and $100,000 initial capital.

Now take the printed 2.41-point increment at face value. The wording “averaged 1.66% of capital” most naturally means an unconditional time average across the whole backtest. Dividing the annual portfolio contribution by that average allocated capital gives
\[
0.0241/0.0166=1.4518,
\]
or a required 145.2% annualized return per unit of average allocated QLD capital, measured over the time the strategy is active. The conditional allocation while invested is
\[
0.0166/0.0794=0.2091,
\]
or 20.91% of portfolio capital. There are about \(17\times252=4{,}284\) trading days, of which 7.94%, or 340 days, are invested; with 216 entries that is about 1.57 active trading days per entry if entries do not overlap. A 145.2% active-time annual rate is equivalent, under simple linear scaling, to about
\[
1.4518/252=0.576\%\text{ per active trading day},
\]
or roughly 0.91% per entry over 1.57 days. If the annual figure is treated geometrically rather than linearly, the required daily compounding rate is lower, about 0.356% per active day, but the required average trade return remains in the same high single-digit-tenths-of-a-percent range.

The costs make the requirement larger if the printed metrics are already net of costs, as the cost lines imply. The combined line reports $24,091 of transaction costs versus $5,829 for trend-only, a difference of $18,262, of which $16,458 is explicitly attributed to capital transfers. Spread over 17 years on $100,000, the additional cost is
\[
18{,}262/(17\times100{,}000)=1.074\%
\]
of portfolio capital per year. Relative to average QLD allocation of 1.66%, that additional cost is about 64.7% per dollar-year of average allocated QLD capital. The QLD sleeve would therefore need to earn roughly
\[
(0.0241+0.01074)/0.0166=2.099,
\]
or about 210% gross annualized while active, equivalent to about 0.83% per active day, just to produce the printed 2.41-point net increment. If the final-equity CAGR of 3.50 points were used instead, the net requirement would be about 211% and the gross requirement still higher. If “1.66%” were instead intended as a conditional allocation only while invested, the required active annualized return would become
\[
0.0241/(0.0794\times0.0166)=18.28,
\]
or about 1,829% annualized, which is not remotely compatible with ordinary QLD returns.

QLD buy-and-hold over the measured window has CAGR 29.61%, volatility 41.64%, Sharpe 0.83 and maximum drawdown -63.79%; it is a daily-reset 2x Nasdaq-100 product. Its daily volatility is approximately
\[
41.64\%/\sqrt{252}=2.62\%.
\]
The required QLD timing return of 0.576% per active day net is about 0.22 daily standard deviations on every average active day; gross of the extra costs it is about 0.83%, or 0.32 daily standard deviations. Annualized over active time, it is a Sharpe-like ratio of roughly \(145.2/41.64=3.5\) net, or about 5.0 gross, versus 0.83 for buy-and-hold QLD. Because holding periods are only about 1.57 days, this is predominantly a claim of very large short-horizon timing alpha rather than a QLD long-run compounding effect.

The 7.56% and 9.02% implied volatilities, the CAR/DD ratios, and even the raw 2.41-point increment are arithmetically plausible in magnitude. A 145% active-time annualized return from QLD timing is not a QLD beta effect and is not plausible merely from owning a 2x Nasdaq-100 fund; it requires an unusually strong, well-timed short-horizon reversal edge over the 216 entries. The 210% gross-of-additional-cost figure requires more still. For those figures to hold, a reader has to assume that 1.66% is a true unconditional time-average, that the 2.41-point increment is a true net contribution after all costs, that no omitted leverage, financing, cash return, other instrument or accounting convention supplies part of it, that the 216 entries all execute at the recorded prices, and that the final-equity/CAGR inconsistency is resolved without lowering the incremental return. Under the alternative reading of 1.66% as conditional, the required 1,829% active annualized rate would require assumptions far outside the behavior of QLD.

## 3. The phrase “without optimization”

For “without optimization” to be literally correct, every numeric choice in the rule must have been fixed before inspecting the 2010–2026 results and not selected by comparing outcomes on that sample. That includes the 25% allocation itself. Only two allocations are visible—0% in the trend-only line and 25% in the combined line—so the presentation does not show whether 25% was chosen ex ante, imposed by a rule, or selected because neighboring allocations performed worse. A single displayed allocation does not demonstrate absence of optimization; it only displays the chosen point.

The free choices in construction include the 11-ETF universe and the exclusion of other ETFs; the start and end dates; the trend rule and every lookback, entry and exit threshold; rebalance frequency and execution lag; per-ETF sizing, volatility scaling, exposure caps and leverage; long-only versus long/short treatment; the QLD mean-reversion indicator, lookback, threshold, exit, stop and maximum holding period; whether entries can overlap and how position size scales; the definition of “short-term”; the allocation parameter 25% and whether it is a cap or conditional weight; the dynamic allocation formula and priority between sleeves; which trend holdings fund QLD and how partial positions are handled; transfer timing; commission, spread, slippage and market-impact assumptions; QLD financing or borrow cost if short or margined; dividend and expense-ratio treatment; the risk-free rate; and the exact sample window and data vintage. Each of these can be varied without changing the verbal description of the strategy. Literal non-optimization would require a dated pre-sample or pre-registered configuration, a fixed rule for every one of those choices, and no selection among the 11-ETF universes, lookbacks, thresholds or allocation percentages using the reported results.

## 4. Statistical power

The printed 17-year window provides 17 annual observations, or about 4,284 daily observations for the combined portfolio. The daily observations are not 4,284 independent bets: trend positions persist across days, volatility clusters, and the two lines share the same trend sleeve. The QLD sleeve contributes only 216 entry episodes and about 340 active trading days, or 1.35 years of active exposure. Thus 216 is an upper bound on the number of independent QLD trade outcomes; overlapping signals, repeated signals in the same market episode and common Nasdaq exposure reduce the effective count. For the overall portfolio Sharpe, the useful independent frequency is closer to the 17 annual returns than to 4,284 daily returns.

With a standard error of about 0.28 on a 17-year Sharpe estimate, a point estimate of 0.98 has an approximate 95% interval of \(0.98\pm1.96(0.28)=[0.43,1.53]\), and 0.85 has roughly \([0.30,1.40]\). The observed difference is 0.13. If the two estimates were independent, the standard error of the difference would be about
\[
\sqrt{0.28^2+0.28^2}=0.396,
\]
making the difference only about 0.33 standard errors with an enormous confidence interval. The two strategies are nested and share the trend component, so the paired difference can be much less noisy than that; the exact paired standard error cannot be derived without the daily return series. For the difference to be statistically distinguishable at conventional levels would require a very high correlation between the two return series and a much smaller paired standard error than the unpaired calculation.

The 216 entry signals provide more event-level evidence than 17 annual returns for testing the QLD sleeve itself, but only as an upper bound: they are short, may cluster and may overlap, and their returns depend on the unknown allocation and exit rule. The 7.94% time invested means the sleeve has only about 340 daily observations, so an annualized Sharpe measured only over active time has a theoretical standard error on the order of \(1/\sqrt{1.35}\approx0.86\) even under independent daily returns. The 17 annual observations are sufficient to show that a point estimate is above zero by roughly three to three-and-a-half nominal standard errors if one accepts the 0.28 figure, but they are not sufficient to conclude that 0.98 is distinguishable from 0.85, that the incremental 0.13 is positive, or that the strategy’s out-of-sample Sharpe is near either estimate. The daily and trade-level data needed to estimate autocorrelation, clustering and the paired difference are absent.

## 5. What would settle it

The shortest decisive set is four artefacts. First, the complete code and configuration, including the named 11 ETFs, data source and adjustment convention, exact signal formulas and every parameter, execution lag, allocation formula, cost function and metric definitions. This resolves the omitted universe, signals, sizing, entry and exit, holding rule, dynamic allocation, transfer mechanism, return convention and risk-free assumption, and allows checks for look-ahead and incorrect signal timing.

Second, a timestamped trade and position log for both lines: every entry and exit, instrument, price, quantity, portfolio weight before and after execution, cash balance, which ETF funded each QLD transfer, every cost, and a daily mark-to-market equity series. This resolves the mismatch between the printed CAGRs and final equities, verifies 216 signals and 7.94% active time, verifies the 1.66% average allocation, reconciles the $5,829, $24,091 and $16,458 cost figures, and permits independent recalculation of CAGR, volatility, Sharpe and drawdown.

Third, an allocation sweep and parameter sensitivity run holding all other rules fixed—at minimum 0%, 5%, 10%, 15%, 20%, 25% and nearby values, together with plausible perturbations of the trend and mean-reversion lookbacks and thresholds, reported both in-sample and on a pre-specified out-of-sample split or walk-forward basis. This resolves whether 25% was selected from the results, whether “without optimization” is literal, and whether the reported combination depends on exact parameter values.

Fourth, a daily benchmark-relative equity and return series for trend-only, combined, QQQ, SPY and QLD, net and gross of costs, with beta, alpha, tracking error, drawdown and rolling Sharpe statistics. This resolves whether the QLD sleeve supplied timing alpha or ordinary leveraged-Nasdaq exposure, identifies the dates and positions responsible for the increment, permits paired tests of the 0.98 versus 0.85 difference and bootstrap or block-bootstrap standard errors accounting for autocorrelation, and exposes whether the 17-year and 216-signal evidence is driven by a small number of episodes.