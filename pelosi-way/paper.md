# Trading like a Pro, Nancy Pelosi Way

**What 216 disclosed transactions say about copying Congress, and what the copy product actually delivered**

Manus AI · 17 December 2026 · hblink/strategy-reviews

Nancy Pelosi's disclosed trades are the most quoted evidence that members of Congress trade on information the public does not have. The claim is testable, because every disclosed trade sits between two clocks. One clock starts when the trade is executed; the other starts when the filing becomes public. A household member or a member of staff can act on the first clock. A reader of the filing can only act on the second.

This paper measures both clocks on the full record. Every periodic transaction report Pelosi filed from 2014 to 2026 was downloaded from the House Clerk, parsed into transactions, and priced against daily bars. That gives 216 transactions, 179 with a ticker, and 122 with a price path and a benchmark. The private-period return is +3.21%, and most of it is growth exposure rather than stock selection: +1.11% against the Nasdaq-100, with an interval that covers zero. The copyable return is +2.88% over 21 sessions against the S&P 500, with an interval that covers zero, and +1.70% over 63 sessions, also covering zero. At 126 sessions the copyable gain against the S&P 500 is +7.84% and significant, but against the Nasdaq-100 it falls to +3.37% with an interval from −0.92% to +8.82%, and a median of −2.14%.

The record also has no timing. Over 126 sessions Pelosi's sales returned +12.04% against the S&P 500 while her purchases returned +4.98%, a difference of −7.07 points in favour of the things she sold.

The fund built for retail copycats, NANC, delivered 14.77% a year from February 2023 to December 2026 against the S&P 500's 14.74%, with 22.0% volatility against 15.5% and a Sharpe ratio of 0.74 against 0.97. It delivered the market's return at 1.4 times the risk. The rival KRUZ fund delivered 10.49% a year, 4.25 points a year below the index it is meant to beat.

## The claim under test

The pitch is familiar. A politician with committee seats sees legislation, contracts and investigations before the market does. Their disclosed trades therefore show what informed money was doing weeks earlier. Copy the disclosure and you collect the same edge.

That argument mixes the two clocks. It quotes the return from execution to disclosure, which is the period during which the information was private, and then sells a product that can only trade after disclosure. The repository that prompted this paper makes the same choice in its code, and is explicit about it.

## What the LuxAlgo repository supplies

`LuxAlgo/market-trackers` is a TypeScript monorepo, 430 files at commit `1ecfcca`, dated 24 September 2026. It ingests congressional disclosure feeds and runs one fixed backtest over them. It was read with OpenRouter's `@preset/free-fast` preset, which routed to `nvidia/nemotron-3.5-super-vl:free` at 12,554 prompt tokens and 799 completion tokens for zero cost.

The model's summary was checked line by line against the source. It reported the trade fields (member, chamber, party, ticker, asset type, transaction type, amount range, transaction date, filing date), and stated that the date used for price joins is the filing date rather than the transaction date. That is correct and it is the decisive point in the repository. The adapter carries the comment that a price reaction "can only be attributed to information the market actually had", and the test file asserts the behaviour by name: `using filedAt (not transactedAt) as eventDate`.

The backtest itself is one rule. Entry is the first close on or after the filing date. Exit is the first close on or after the filing date plus a window of days. The output is a percentage change. There is no benchmark, no risk adjustment, and no significance test. The repository's own notebook on congressional returns says as much, listing as stated limitations that the result is not a signal, not a dollar return, not benchmarked, and not tested for significance.

The repository ships no price data. Its published data dumps live in `LuxAlgo/market-trackers-data` under CC0, and the congressional snapshot there holds 175 rows from 2026 only, too few to measure anything. The record in this paper was therefore rebuilt from the source of record, the House Clerk.

What the repository provides is the correct entry rule and an honest statement of what it leaves out. This study keeps the entry rule and adds the four missing pieces: the private clock, two benchmarks, a bootstrap interval clustered by filing, and the sales.

## What the trading library says

The NotebookLM notebook used for doctrine in this series holds 20 primary texts, including Minervini's *Think & Trade Like a Champion*, Coulling's *The Strategic Dividend Investor*, Harris's casebook, and Hull on derivatives. Asked what those sources say about congressional trading, disclosure, or copying politicians, the notebook returned nothing. None of the 20 sources covers the subject.

The closest material frames the question without answering it. Coulling quotes Russell Ney on exchange insiders and argues that operators treat "every statement … political statement" as a news trigger, which places legislation inside the same category as an earnings release. Minervini discusses Regulation FD and the Sarbanes-Oxley rules as the boundary between what management may say and what the market may know. Harris's chapter 29 sets out insider trading as the misappropriation of material non-public information.

Read together, the library supplies a definition and no rule. A trade by a legislator is neither a legal disclosure by an issuer nor a classic misappropriation; the information behind it, if any, is legislative. There is no tested procedure in the doctrine for copying one, which is why the question has to be settled with data.

## What the literature found, and when

Five studies cover the question, and their results split by era.

| Study | Sample | Result |
| --- | --- | --- |
| Ziobrowski et al., 2004 [1] | US Senate, 1993–1998 | Mimicking purchases beat the market by 85 bp a month |
| Ziobrowski et al., 2011 [2] | US House, 1985–2001, 16,000+ trades | Mimicking purchases beat the market by 55 bp a month |
| Eggers & Hainmueller, 2013 [3] | Congress, 2004–2008 | Portfolios performed no better than the market, and often worse |
| Belmont et al., 2022 [4] | Congress, 2012–2020, after the STOCK Act | No superior performance; House purchases trailed by 26 bp over six months and sales by 11 bp |
| Belardi, 2026 [5] | Pelosi household, 2014–2026, 65 reports, 227 transactions | No abnormal return at 5, 20 or 60 sessions; one-year purchases beat the S&P 500 by 15.9% but the stocks sold beat them by 24.5% |

The early edge is real in its samples and it sits in the era before the STOCK Act of 2012 [6], when a trade could be disclosed a year or more after execution. The 45-day rule closed that gap. Every study with a post-2012 sample finds nothing left over once disclosure is timely, and the one study of the same household as this paper finds the same pattern this paper finds: gains over a year that vanish against a growth benchmark, and sales that outperform purchases.

## The disclosure record

The House Clerk publishes a yearly index as a ZIP archive per year [7]. The 2014 to 2026 archives were downloaded and filtered to filings by Pelosi: 85 filings, of which 68 are periodic transaction reports. Each report's PDF was downloaded from the Clerk's pointer file store. A layout-text parser converts each report into one row per transaction, handling the 2014-era layout, single-digit dates, the optional owner token, and small-caps tickers. The parse yields 216 transactions with no missing amounts.

| Feature | Value |
| --- | --- |
| Periodic transaction reports | 68 downloaded, 67 with transactions (2014-09-22 to 2026-11-16) |
| Transactions | 216 |
| With a ticker | 179 |
| Priced with a benchmark | 122 (75 purchases, 47 sales); 116 reach 126 sessions |
| Distinct tickers priced | 42 |
| Filed by the spouse | 191 of 216 |
| Options contracts | 37 (17.1%) |
| Amount range at or above $250,000 | 61.1% |
| Amount range at or above $1,000,000 | 18.5% |
| Sales as a share of transactions | 36.6% |
| Most traded tickers | AAPL 31, NVDA 15, V 13, DIS 12, AMZN 12, HTZ 10, GOOGL 9, MSFT 8 |

Prices are daily adjusted bars from London Strategic Edge [8], from December 2018 to December 2026. Six tickers could not be priced because they no longer trade or cannot be resolved: BCOR, BFET, BRCM, ELX, SFLY and TWO. Facebook and Square are mapped to their current symbols, META and XYZ.

## Two clocks, one entry rule

The private period runs from the close on the transaction date to the close on the filing date. The copyable period runs from the close on the filing date to the close N sessions later, for N of 21, 63 and 126, which is roughly one month, one quarter and six months. The entry rule is the repository's: first close on or after the filing date, searching forward up to seven calendar days for a session.

Excess return is the trade's return minus the benchmark's return over the identical dates. Two benchmarks are used. The S&P 500 through SPY is the market. The Nasdaq-100 through QQQ is the growth benchmark, and it matters here because the traded book is a growth book: 31 of the 216 transactions are Apple, 15 are Nvidia, and the rest are large-cap technology, payments and media.

Intervals come from a bootstrap that resamples filings rather than trades, 4,000 iterations, seed 11, because trades filed on the same day share a market move. Percentages are equal-weighted across events unless labelled otherwise. The study record, per-event rows and every script are in the folder beside this paper.

## Results

### The filing arrives a month after the trade

The median delay between execution and public disclosure is 25 days, the mean is 30.4, and the 90th percentile is 42. Four and a half per cent of reports were filed more than 45 days after the trade, and the longest lag is 244 days. A reader who trades on the filing gives up the first month of the move, which is the month in which most of the private information, if any, would be consumed.

![Distribution of the disclosure lag, execution to filing](pelosi-lag.png)

### The famous number is the private one

Measured from execution to disclosure, the trades returned +3.21% on average, with a t-statistic of 2.95 and an interval from +0.15% to +6.40%. Sixty-nine per cent of trades were profitable over that stretch.

Against the S&P 500 the private-period excess is +1.98%, with an interval from −0.23% to +4.39%. Against the Nasdaq-100 it is +1.11%, with an interval from −0.60% to +2.92%.

This is the number that circulates as proof of an edge, and it is the number a copier cannot have. Even taken at face value, it is mostly the return of a growth book over a rising market. The selection effect is the part that would have to be large for the story to hold, and the growth benchmark removes it.

### After the filing, the edge is zero for a quarter

At 21 sessions the copyable return is +3.88% raw and +2.88% against the S&P 500, with an interval from −0.25% to +6.52%. Against the Nasdaq-100 it is +2.27%, interval −0.38% to +5.50%. The median excess is +0.14% and 51% of trades beat the market, which is a coin flip.

At 63 sessions the copyable return is +2.87% raw and +1.70% against the S&P 500, interval −2.43% to +6.18%. Against the Nasdaq-100 the excess is +0.34%, interval −2.61% to +3.79%.

A copier who reads the filing and buys at the next close earns nothing that a passive holder of the same benchmarks would not have earned over the same dates.

### The two-year gain is a growth premium, and the sales did better than the buys

At 126 sessions, where the forward window costs six events, the sample is 116 and the copyable return is +14.81% raw and +7.84% against the S&P 500, with a t-statistic of 3.09 and an interval from +2.18% to +14.08%. That is the one interval in the study that clears zero against the market, and it is the number a fund would advertise.

Against the Nasdaq-100 it is +3.37%, interval −0.92% to +8.82%, t-statistic 1.37. The median excess against the Nasdaq-100 is −2.14% and only 40% of trades beat it. The gain is the return of holding large-cap growth for six months, entered at a date chosen by a filing clerk.

The side split settles the question of timing. Over 126 sessions, purchases returned +4.98% against the S&P 500 (n = 69, interval −0.83% to +12.52%) and sales returned +12.04% (n = 47, interval +3.41% to +19.42%). The difference between buying what she bought and buying what she sold is −7.07 points, interval −15.83% to +3.85%. The stocks she sold went on to beat the stocks she bought. Against the Nasdaq-100 the difference is +0.36%, which is another way of saying the same thing: once the growth factor is removed, there is nothing to time.

![Copyable excess return by horizon against two benchmarks](pelosi-excess.png)

![The filing lag and the decay, in one picture](pelosi-decay.png)

The same record in one picture: the lag distribution above, and every horizon below with its 95% interval. Drawn by `make_lag_chart.mjs` with MarketView Terminal's own raster renderer, so the figure is a replay of `record.json` rather than a redrawing of it.

### The retail product delivered the market at 1.4 times the risk

NANC is the fund built to hold what Democratic members of Congress disclose. KRUZ does the same for Republicans. Both have traded since February 2023, which gives 3.9 years of daily data.

| | NANC | KRUZ | SPY | QQQ |
| --- | --- | --- | --- | --- |
| Annual return | 14.77% | 10.49% | 14.74% | 21.26% |
| Annual volatility | 22.0% | 27.4% | 15.5% | 21.5% |
| Sharpe ratio | 0.74 | 0.51 | 0.97 | 1.01 |
| Beta to SPY | 0.99 | 0.67 | 1.00 | 1.18 |
| Beta to QQQ | 0.71 | 0.48 | 0.72 | 1.00 |
| Maximum drawdown | −21.1% | −22.2% | −19.9% | −24.1% |
| Excess return a year vs SPY | +0.03% | −4.25% | — | +6.52% |

NANC's annual return differs from the S&P 500's by three basis points over three and a half years. Its volatility is 6.5 points higher and its Sharpe ratio is 0.23 lower. Its beta to the Nasdaq-100 is 0.71, so what the fund actually holds is a diluted growth portfolio with a disclosure wrapper.

KRUZ is worse on every line that matters: 4.25 points a year below the S&P 500, the highest volatility of the four, and a beta of 0.67 that bought it no protection.

A retail investor who wanted Pelosi's exposure could have bought the Nasdaq-100 and received 21.26% a year with a Sharpe ratio of 1.01. The copy product cost them 6.5 points a year of return and a fifth of their risk-adjusted performance, while adding the operational work of tracking 68 filings and a month of lag.

![Growth of one dollar in the two copy funds against the benchmarks](pelosi-etfs.png)

### Where the measurement is thin

The 126-session result is not stable across subsamples. Taking one trade per half-year to remove overlapping windows gives −2.3% against the S&P 500 at 21 sessions (n = 12), +4.7% at 63 (n = 12) and +20.1% at 126 (n = 11, median +4.0%). The sign at six months survives, the size does not.

Weighting by the midpoint of the disclosed amount range moves the six-month excess from +4.98% equal-weighted to +9.47%, so the larger trades did better. At 21 sessions the dollar-weighted excess is +1.85% against +3.01% equal-weighted, and at 63 sessions +0.99% against −0.18%. The amount ranges are coarse, in bands from $1,000 to $5,000,000, so this weighting is indicative.

The sample is one household, 42 priced tickers and a decade in which large-cap technology rose almost continuously. That composition is the finding, not a nuisance: the private-period return is what a concentrated growth book earned in those years, and the paper's claim is that this is all the record shows.

## What "trading like a pro" means in this record

The phrase comes from Minervini's book, where it means a process rather than a tip: define the risk before the entry, size the position to that risk, trade with the trend of the stock and the market, and cut the loss when the premise fails. None of that requires information that others lack.

The disclosed record is consistent with that reading. The book is concentrated: 31 Apple transactions, 15 Nvidia, 13 Visa. The positions are large: 61% of the transactions carry a disclosed range of at least $250,000 and 18.5% at least $1,000,000. It uses options, 37 contracts, mostly calls on large-cap technology, which is borrowed exposure rather than a hedge. And it holds through drawdowns, with sales only 36.6% of the transactions and, as the six-month numbers show, sales that were early.

That is a description of a long, concentrated, partly optioned growth book held through a bull market. It is a process a reader can copy without a filing, and it is the process that produced the return. The part that cannot be copied is the information, and the measurement says there is nothing there: at the horizon where the copyable number looks real, the sales beat the purchases, which is the opposite of what an informed trader's record should show.

## Conclusion

The disclosure record of Nancy Pelosi is real and it is public, and the return it shows was earned before it was public. Measured from execution to filing, her trades beat the market by 1.98% and the Nasdaq-100 by 1.11%, over a median of 25 days. Measured from filing to exit, the excess is inside the interval at one month and one quarter, and the one significant number at six months, +7.84% against the S&P 500, is +3.37% against the Nasdaq-100 with an interval that covers zero and a median of −2.14%.

The fund that sells the copy, NANC, matched the S&P 500 to three basis points a year with 1.4 times the volatility. The record supports a claim about a growth book held through a rising market, not a claim about information, and the product built on the second claim delivered the first.

## References

[1]: https://doi.org/10.1017/S0022109000003161 "Ziobrowski, Cheng, Boyd and Ziobrowski, Abnormal Returns from the Common Stock Investments of the U.S. Senate, Journal of Financial and Quantitative Analysis 39(4), 2004, 661-676"
[2]: https://doi.org/10.2202/1469-3569.1308 "Ziobrowski, Boyd, Cheng and Ziobrowski, Abnormal Returns From the Common Stock Investments of Members of the U.S. House of Representatives, Business and Politics 13(1), 2011"
[3]: https://doi.org/10.1017/S0022381613000194 "Eggers and Hainmueller, Capitol Losses: The Mediocre Performance of Congressional Stock Portfolios, Journal of Politics 75(2), 2013, 535-551"
[4]: https://doi.org/10.1016/j.jpubeco.2022.104602 "Belmont, Sacerdote, Sehgal and Van Hoek, Do senators and house members beat the stock market? Evidence from the STOCK Act, Journal of Public Economics 207, 2022, 104602"
[5]: https://ssrn.com/abstract=7479560 "Belardi, Do a Legislator's Trades Anticipate Legislative Acts? Evidence from the Pelosi Household, 2014-2026, SSRN 7479560, 2026"
[6]: https://www.congress.gov/bill/112th-congress/senate-bill/2038 "Stop Trading on Congressional Knowledge Act of 2012, S.2038, 112th Congress"
[7]: https://disclosures-clerk.house.gov/FinancialDisclosure "House Clerk financial disclosure portal, yearly index archives and periodic transaction report PDFs"
[8]: https://londonstrategicedge.com/api-documentation/ "London Strategic Edge API documentation, daily adjusted OHLCV export"
[9]: https://github.com/LuxAlgo/market-trackers "LuxAlgo, market-trackers: congressional disclosure ingestion and backtest, commit 1ecfcca, read 2026-12-17"
[10]: https://github.com/LuxAlgo/market-trackers-data "LuxAlgo, market-trackers-data: published data dumps under CC0, read 2026-12-17"
[11]: https://www.notebooklm.google.com/ "NotebookLM notebook of 20 primary trading texts used for doctrine in this series, queried 2026-12-17"
[12]: https://www.harriman-house.com/think-and-trade-like-a-champion "Minervini, Think and Trade Like a Champion, risk-first process and position sizing"

## Appendix: files and reproduction

| File | Contents |
| --- | --- |
| `record.json` | Every number in this paper: sample, lag, private, copyable, by-side, timing, non-overlapping, dollar-weighted, fund comparison |
| `events.csv` | One row per priced transaction with the private and copyable returns and both benchmark excesses |
| `pelosi_trades.csv` | 216 parsed transactions from the 68 periodic transaction reports |
| `pelosi_filings.json` | The 85 Pelosi filings found in the House Clerk yearly indexes |
| `parse_ptr.py` | Report PDF parser, layout text, no geometry assumptions |
| `fetch_prices.py` | Daily bar fetcher with the FB→META and SQ→XYZ aliases and the four benchmark symbols |
| `analyze.py` | Study runner; writes `record.json` and `events.csv` |
| `make_figures.py` | Draws the three figures |
| `extract_repo.py`, `repo_extract.json` | The `@preset/free-fast` reading of the LuxAlgo repository, with token usage |
| `doctrine_congress.json` | The NotebookLM answer, including the finding that the 20 sources do not cover congressional trading |
| `paper.md` | This paper |

Rebuild from nothing:

```
python3 parse_ptr.py        # House Clerk indexes and PDFs -> pelosi_trades.csv
python3 fetch_prices.py     # London Strategic Edge bars -> prices/
python3 analyze.py          # -> record.json, events.csv
python3 make_figures.py     # -> the three PNGs
```

The bootstrap resamples filings, not trades, with 4,000 iterations and seed 11. Every figure in this paper comes from `record.json`; the check that matters is that `analyze.py` reproduces it byte for byte on a rerun.
