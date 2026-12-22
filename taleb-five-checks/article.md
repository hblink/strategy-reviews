# Five checks that decide whether your strategy survives, run on ten years of real bars

*In July 2021 Nassim Taleb spent three and a half hours with Stephen Wolfram at the Wolfram Summer School. The clip that circulates is the line about 52 of 53 finance PhDs. The useful part is the five questions he keeps coming back to, and none of them are about returns.*

*I answered each one with numbers from ten years of daily bars. Two of them changed how I size a position. One turned out to be mostly folklore.*

---

## 1. Size: 119 of 10,000 lives were closed

Take SVXY, an exchange-traded product that sells volatility. For 281 trading days it looked like a machine: up 49.5%, higher on six days out of ten. The average up day (+1.96%) was smaller than the average down day (−2.36%). The premium was collected in frequency, not in size.

Now take its actual daily returns and resample them into 10,000 lives of 250 bets each. The trade never changes. The odds never change. The only thing that changes is how much of the account goes in each day.

| capital at risk per day | lives closed | median outcome | 5th percentile | worst life |
|---|---|---|---|---|
| 100% | 119 | 1.08× | 0.19× | 0.003× |
| 50% | 0 | 1.06× | 0.62× | 0.21× |
| 25% | 0 | 1.04× | 0.81× | 0.48× |
| 10% | 0 | 1.02× | 0.93× | 0.77× |

![Ten thousand resampled lives of the same trade](figures/fig2-fan.png)

The trap is in the average. Across all 10,000 lives the mean outcome was *better* at full size (1.12×) than at a tenth of it (1.01×), and so was the median (1.08× against 1.02×). The ensemble prefers the size that closes 119 of its own members.

Taleb's version of this is a casino. Send 100 gamblers for one day and you learn the casino's average. Send one gambler for 100 days and you learn something else, because bankruptcy is an absorbing barrier: at zero there is no next bet, and no average to be part of. He puts it at [2:42](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=9720) and names the Kelly rule as one way to size around it at [2:43](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=9780).

## 2. The worst day, not the average day

The S&P 500 over the same ten years, 2,512 daily bars:

| | |
|---|---|
| average day | +0.054% |
| worst day | −10.94%, 16 March 2020 |
| worst day, three times worse | −32.8% |
| days worse than −3% | 34 |
| maximum drawdown | −34.1% |
| total return | +224.6% |

An average daily gain of five hundredths of a percent is a fact about 2,512 days. The −10.94% is a fact about one day, and that one day is where the account lives or dies.

Taleb's line is the river. Four feet deep on average tells you nothing about the deepest spot, and the deepest spot is where you drown. The test is not the mean. The test is the worst realised path, the worst calendar month, and the same path made three times worse. If you cannot sit through the third one, the position is too big regardless of what the backtest says.

## 3. Are you betting the crash will not come?

The same product, one session later:

![SVXY, five years of premium and one session](figures/fig1-svxy.png)

From the 5 February 2018 close to the next one, SVXY fell 82.96%. A sibling note, Credit Suisse's XIV, lost more than 90% and was liquidated. SVXY survived by halving its exposure, and it is still 79.9% below its 2018 peak. The daily return series has a skew of −9.2 and a kurtosis of 221.

That is what selling the tail looks like on a chart: a long, calm, upward line, and one vertical segment that contains the whole story.

Taleb's count: of the 53 finance and economics PhDs he tracked who went to Wall Street, one was not short volatility ([3:06](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=11160)). The rest sold the tail and blew up, then did it again in 2007 and 2008. Long-Term Capital Management is the canonical case: two Nobel laureates among its partners, $4.6bn of equity gone, and a rescue organised by the Federal Reserve in September 1998.

The check is binary. Does the profit and loss contain a day that ends the account? If the answer is yes, the strategy is not a strategy, it is a loan against a day that has not arrived yet.

## 4. How old is the edge?

This is where the folklore met the data and lost.

I took a plain trend rule on the S&P 500, 1,102 combinations of a fast and a slow moving average, and asked which pair was best in each of three windows.

| window | best pair | Sharpe there | where that pair ranked in the other two windows |
|---|---|---|---|
| 2017–2020 | 15/75 | 0.97 | 2nd percentile, then 90th |
| 2021–2023 | 21/190 | 0.82 | 27th, then 56th |
| 2024–2026 | 3/85 | 1.24 | 91st, then 42nd |

The best of 1,102 became the second percentile of 1,102, then a top-decile rule again. Nothing in the rule changed. The rank is a property of the window.

The plain 50/200 version tells a quieter story: Sharpe of 0.25, 0.26 and 0.29 across the three windows, while in the market 65%, 44% and 66% of the time. Buy-and-hold on the same bars scored 0.73, 0.57 and 0.99. Some edges do not age. They were never there.

Taleb's claim is that simple mispricings close in seconds and the dumb ones last a year or two, not decades. On these bars, the second half is the one that fails: nothing was old enough to have an age. That is the check I expected to be most useful and found to be folklore. Ask it anyway. The answer here is that the edge was never a stable object to begin with.

## 5. How did you find it?

Same 1,102 pairs, split into the first seven years and the next three.

![What a search over rules buys you](figures/fig3-search.png)

The rank correlation between a rule's Sharpe in the two halves is 0.22. Every single rule was profitable in the first half, because the index went up. The best of the 1,102 scored 0.76 in sample and 0.69 out of sample, landing at the 81st percentile of the out-of-sample distribution. It looks like a survivor. It is one draw from a distribution that mostly looks like noise.

Then the arithmetic, which is worse than the anecdote. Take a study whose *true* p-value is 0.12, meaning there is nothing there at the 5% level, and re-run it 20,000 times. The published p lands below 0.05 in 34.6% of replications, and below 0.01 in 16%. The 5% label is a promise about a procedure, not about your result. Taleb says 53% in the lecture ([1:46](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=6360)); the two-sided arithmetic I ran gives 35%. Either number is at least seven times the label.

Testing 1,102 variants and reporting the winner is not one test. It is 1,102 tests with the losers deleted.

## What the checks cannot do

They will not find an edge. They decide whether you are still solvent when one shows up.

Wolfram's contribution to the conversation is the reason to be pessimistic about the shortcut. Computational irreducibility: for a large class of systems there is no way to know the outcome except to run the computation step by step. You cannot compress it, and you cannot skip ahead. Every pitch that says a model has learned to predict the market is a claim to have skipped the running. Taleb's answer is blunt: risk management supersedes science, because you have to survive in order to do science ([1:19](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=4740)).

The one fund that kept going in his telling is Renaissance, and the reason is not a better forecast. It is market making and order flow, a small structural edge repeated thousands of times a day ([3:19](https://www.youtube.com/watch?v=_8j1XZ0N_wE&t=11940)). Nothing about that requires knowing what the market will do next week.

## The one page I keep

Five lines, filled in for the strategy in front of you. If a line cannot be filled, that is the answer.

- how many of 10,000 resampled lives end under 10% of capital, at my real bet size
- my worst day and worst month, and both made three times worse
- whether the profit comes from many small wins and one account-ending loss
- why the pattern exists, and who else can see it
- how many ideas I tested before this one, and whether it survives on data I never touched

None of these are forecasts. All of them are questions about whether the account is still there next year.

If you only ask an AI one thing about your strategy, ask it this: what is the one change that keeps me alive on my worst day. A model that cannot name one has told you something.

---

*Method: daily bars from MarketView Terminal's own market-data path (2,512 bars, 22 Dec 2016 to 21 Dec 2026); figures drawn with the terminal's chart renderer and its raster library. The ruin simulation resamples SVXY's real daily returns with replacement, 10,000 paths of 250 bets, one seed, no costs, and treats a life as closed below 10% of its starting stake. Resampling gives the February 2018 day the same chance as any other day, which understates a real crisis where bad days cluster. Concepts from the lecture were extracted from the full transcript with an OpenRouter free-model chain, then checked against the transcript. Every number quoted here is in the run's record files.*
