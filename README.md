# strategy-reviews

Reviews of published TradingView scripts: the source recovered and checked for integrity,
the claims read against a doctrine corpus, the rule measured on real bars, and the figures
and record that let a reader recompute the verdict. One folder per script.

| Review | Author / script | Verdict | Folder |
| --- | --- | --- | --- |
| Residual statistical arbitrage (#18) | quantleak.zip/strategies entry 18, a formula with no numbers, read against Avellaneda & Lee (2009) and measured on 152 US stocks 2000-2026 | refuted on this operationalisation: PCA residual book Sharpe −0.18 (2000-2007 −0.11 against the paper's 1.44; 2008-2026 −0.21), market-only null −0.03, 96-cell grid finds no cell above 0.5, deflated Sharpe 0.000 at 96 trials; data-fault screen drops 5 of 157 names | [residual-statarb-18](residual-statarb-18/) |
| Grid ladder risk | community prior art (MQL5 21833, TradingView grid scripts, OANDA) against Grimes Ch 5/8 and Minervini Ch 13, measured on 144 one-year grid windows | the bomb did not go off and that is the worse answer: median +1.2% a year against buy-and-hold's +24.5% over the same 144 windows, correlation −0.22, worst window −6.6%, and a −20% hard stop that never fired because the 2% exit kept recycling the book — a 70% ARKK collapse cost the grid 3.1%. The tail is structural (10 levels × 10% is 100% of equity at −20%) and cannot appear in a daily-close sample, so the strategy carries a whole-account loss for a one percent coupon | [grid-ladder-risk](grid-ladder-risk/) |
| Hardwaybets 3-1-2 The Strat Structure | hardwaybets, open source, Pine v6, read 2026-12-15 | inconclusive: mean +0.07R per break, 95% CI −0.10 to +0.28, n = 121; realised 69.4% against the 74.2% its own geometry needs | [hb312-the-strat-structure](hb312-the-strat-structure/) |
| Weinstein Stage Analysis | iLanat8, open source, Pine v6, read 2026-12-16 | not measured — code review and rewrite: the original maps the higher timeframe with lookahead and calls every pullback inside an advance Stage 3; v2 removes the repaint, implements stages 1 and 3 as a flat average with price near it, and adds a Trend Template score | [weinstein-stage-analysis](weinstein-stage-analysis/) |
| Arnaud Legoux Moving Average | Legoux & Kouzis-Loukas, 2009; our own Pine v6 implementation, written 2026-12-16 | parity: worst 5.27e-9 against TA-Lib's reference output on 244 bars, 0 warm-up violations; lag 2 bars against the SMA's 4 on a step; noise 1.43x the SMA's, not the 2x its description claims; a smoother, no strategy claim | [alma](alma/) |
| EMA 11 + VWAP (algojan) | @algojan, described rule, reimplemented Pine v6, read 2026-12-16 | negative on ES: 213 trades, 27.2% win rate, PF 1.095, gross +$245 against $1,065 of costs, net -$820; SPY +$15 over 173 trades; 0 of 24 settings profitable on ES; the stated 56.6% win rate and 396 trades do not reproduce | [algojan-emavwap](algojan-emavwap/) |
| Gotobi / Tokyo-fix USDJPY short | u/EAForexLab, MQL5 expert advisor (MIT), Pine v6 reconstruction written 2026-12-17 | gross edge real, net edge absent: 558 trades over ten years, +1.64 pips a trade gross (t = 3.06), breakeven at 1.55 pips of round-trip cost, profit factor 0.93 and −199 pips at 2.0; the repository's 1.77 is a zero-cost tick run and reproduces at 1.32 gross on H1; no filter survives out of sample | [gotobi-tokyofix](gotobi-tokyofix/) |
| Stochastic RSI, range gated | our own Pine v6 indicator, written 2026-12-17 | no positive expectancy on USDJPY or EURUSD H1 2017-26: the range gate halves the USDJPY loss (−0.85 → −0.42 pips a signal) without creating an edge, the trend-confirmed reading is flat at best, and the band setup fires 31 times in ten years | [stochrsi-range](stochrsi-range/) |
| Trading like a Pro, Nancy Pelosi way | LuxAlgo/market-trackers at 1ecfcca, read 2026-12-17 with @preset/free-fast; study written 2026-12-17 | the advertised return is the private one: +1.98% vs SPY and +1.11% vs QQQ from execution to filing, over a median 25-day lag; after the filing, +2.88% vs SPY at 21 sessions (CI −0.25 to +6.52) and +1.70% at 63, with the six-month +7.84% falling to +3.37% vs QQQ (CI −0.92 to +8.82); sales beat purchases by 7.07 points, so no timing; the copy fund NANC matched SPY to 3 bp a year at 1.4x the volatility | [pelosi-way](pelosi-way/) |
| Volume Order Blocks [BigBeluga] | BigBeluga, open source, Pine v6, read 2026-12-16; brought up by @FxTraderCourse | negative on the four claims in that post: a touched bullish zone held 24 bars 41.6% of the time against 52.8% for a geometry-matched band on ES (z = -2.84, p = 0.0045) and 30.9% against 47.6% on SPY (p = 0.027); the green/purple cloud separates 24-bar returns by 1.44 bps (CI -2.34 to +5.11); the dip-buy flip returns -23.65 bps on SPY with a CI that excludes zero; the engine renders the script faithfully but keeps 26 na-price "NaN%" ghost labels | [vob-bigbeluga](vob-bigbeluga/) |
| NQ 4-day Williams %R dip | @PropQuantX, described rule, reimplemented Pine v6, read 2026-12-16 | reproduces: 191 trades, 78.0% win rate, PF 3.33 gross and 3.12 with costs, +1.01% per trade (CI +0.64 to +1.36), no out-of-sample decay, deflated Sharpe 0.87 at 2,000 trials; the +$208,174 headline is full-size NQ while the post recommends MNQ, which pays about $26,600 | [propquantx-nq-wr4](propquantx-nq-wr4/) |
| MQL5 compiler against the Pine engine | MetaQuotes MetaTrader 5 toolchain, closed, against a local Pine engine at 434ae82, read 2026-12-17 with REA | the container is recoverable and the bytecode is not: identical build constants in both headers, 16 and 32 bytes of per-file salt, a compile timestamp, and one high-entropy run at 7.97 bits per byte with no identifier surviving; the Pine side is a source-to-source transpile to JavaScript, so it fails with a line and a column; mechanical translation maps 71.7% and 82.1% of two real advisors and neither compiles, which is why the working route is a rewrite, as the Gotobi port already showed | [mql5-to-pine](mql5-to-pine/) |
| CoinFlip, a luck-only expert advisor | Robit Napit, MQL5 expert advisor at mql5.com/en/code/81034, Pine v6 port written 2026-12-17 | exact port: 477 closed trades per seed, 60 seeds run in the engine with the engine's t equal to the replay's to 1e-6, and every direction matching the advisor's SplitMix64 sequence on seeds 1, 2 and 7; the experiment reproduces on 10,656 hourly gold bars, 200 searches of 500 seeds: all 200 clear t = 1.96, the luck bar 3.53 lets 6.5% through (article 4.5%), the Bonferroni bar 3.72 lets 4.0% (1.5%); the readable Lehmer port shipped alongside passes the luck bar twice as often, 14.0%, because its per-pass tail is twice as heavy (30 of 100,000 passes clear 3.53 against 15); with the Deflated Sharpe Ratio no search of either coin survives deflation, 0 of 200 above 0.95; the rerun charges the commission and no spread, so the cost sweep runs 0.08 to 1.08 USD per round trip and shows cost cannot manufacture a pass - the textbook bar stays at 200 of 200, the luck bar falls 6.5% to 3.0%, the Bonferroni bar 4.0% to 1.5%, the highest deflated Sharpe 0.912 to 0.839 | [coinflip-luck](coinflip-luck/) |
| Gianluca's five-step system, a post | @LabSpeculation on X, x.com/LabSpeculation/status/2133384491754512747, Pine v6 strategy written 2026-12-17 | ported and measured on QQQ hourly, 8,271 bars, 27 trades: net -1.41%, profit factor 0.84, win 37.0% against a 41.3% break-even, max drawdown -4.59% against +36.4% buy-and-hold; flat on NQ=F (64 trades, PF 1.016, +0.17%); the change-point filter and the tick margin never bind, and the 51-75 volatility bucket the post recommends is the worst of the three | [gianluca-state-machine](gianluca-state-machine/) |
| RepaintCheck, a repaint test | Allan Ninal, MQL5 expert advisor at mql5.com/en/code/80718, Pine v6 port written 2026-12-18 | the port reproduces the original's verdict and states its floor: the control reads 0 changed bars on all three markets (517, 2,513 and 730 closed bars), the ZigZag-style write-back changes 23 (4.45%), 107 (4.26%) and 37 (5.07%) of them, and the count is a lower bound because the provisional leg, the erasure and the intra-bar flip are not modelled; the repository's truncation measure reports every shared value identical on the same data (743/743, 2,295/2,295, 1,099/1,099 inside a confirmation gap, 3,497 and 10,535 on SPY), which is why the two methods are complementary rather than redundant | [repaint-check](repaint-check/) |
| MTF Trend Dashboard | Deian Ivanov, MQL5 indicator at mql5.com/en/code/80666, Pine v6 port written 2026-12-18 | the page says signals are calculated on closed bars and that alerts fire once per bar; the code reads index 0 on every row, so each timeframe is read while its bar is still forming, and no alert call exists in the file. Ported with both readings and measured on 5-minute bars: at least one of the five higher-timeframe rows changes its BUY/SELL/FLAT verdict on 19.8% of 10,561 SPY bars, 21.7% of 13,464 GC=F bars and 17.8% of 17,197 BTC-USD bars, and the summary line changes on 9.9%, 10.6% and 7.9%; score-level changes run 41-47% but mostly inside a band. Rates are floors - the original redraws inside the bar and the Pine run evaluates once per bar - and nothing here is a backtest | [mtf-dashboard-review](mtf-dashboard-review/) |
| Jev gates for the ticker deep dive | TypeSafe Jev `jev-1.14.0`, wired into the NTRS review of 2026-12-19 | three decisions moved from prose into calibrated probabilities: admission found the trailing-EPS conflict at 0.90 without being told where to look, conformance clears the read after matching 66 of 85 numbers deterministically and judging the 19 that survive, and the verdict gate returned hold at 0.85 confidence 0.80 against the five-lens risk desk's hold 0.60; the first conformance phrasing scored a fully sourced read 0.78 for fabrication and was replaced by the matcher, and period anchoring is flagged rather than vetoed because the model scored a deliberately misdated read only 0.21 | [jev-gates](jev-gates/) |
| Delta Pulse, a divergence indicator | Mohammadjavad Manashti (AlgoNexta), MQL5 indicator at mql5.com/en/code/80923, Pine v6 port written 2026-12-20 | the event logic reproduces exactly once a warm-up defect is fixed: the first Pine run reported 405 signals against the replay's 401, and the four extras were phantom swings at bars 7, 9, 13 and 21 because the swing flags were initialised true; after the fix 169 divergences and 232 thrusts match signal for signal. On GC=F hourly, 11,432 bars, the written plan clears break-even at profit factor 1.13 over 371 plans signals-only and 1.45 over 261 with the author's gates, against the page's 1.40 over 181 on spot XAUUSD; the page's second statistic, GBPUSD H1 at 0.75, cannot be tested on this feed because all 12,319 hourly bars carry zero tick volume, so delta is identically zero and no signal fires | [delta-pulse](delta-pulse/) |
| stock-skill (kline-structure-chart) on NVDA.US | xiongcp/stock-skill at 176a67c, Apache-2.0, installed and run 2026-12-20 | installs clean (8 of 9 doctor checks, the failure is Yahoo, unreachable from this sandbox) and runs end to end; 17 of 17 dated levels reproduce exactly from the same bars, ADX 43.98 and the EMA distances to the basis point, and the only apparent disagreements are definitional: its atr_pct is a 20-bar mean TR (8.88%) not ATR14/close (6.76%), and its 60-bar sigma 5.243%/day is 1.51x our long-run 3.46%/day, which widens the 15-day 80% band from 119-168 to 104-180. The run's risk veto comes from offline mode having no benchmark, not from the stock. It also found a bug in our pack, now fixed: high_52w and low_52w came from closes and missed the intrabar extremes by 1.8-1.9%, so NVDA moves from 238.86 / 119.22 to 242.98 / 118.25 and the drawdown from -40.9% to -41.9% | [stock-skill-nvda](stock-skill-nvda/) |
| Private Alpaca arena | five books of $25,000 each on paper account PA3L315T4, opened 2026-12-20 | no result yet: seventeen market-on-open orders queued for the 2026-12-21 open (the fifth book, twst-study, is the twst-peer-review verdict: short TWST -0.5 against the eight peers +0.0625 each), attribution by client_order_id, scoreboard empty until the first close | [alpaca-arena](alpaca-arena/) |
| Twist Bioscience against the tools set | TWST FY2026 10-K and 12 November release; eight peers chosen by the analyst and priced on the LSE feed, read 2026-12-20 | revenue $459.4m (+22.0%), gross margin 52.4%, adjusted EBITDA -$35.9m and +$2.2m in Q4, cash $581.9m; priced at 19.3x FY2026 sales against a 9.7x peer median after a 32.6% four-session run to $130.38, with a Rule of 40 of -6.3 against RGEN +23.1 and ILMN +18.9. The preset and four of five lenses say avoid; Jev publishes avoid at 0.71. The FY2027 EBITDA turn is the entire thesis. Reading it exposed two pack bugs for September year-end filers - no revenue tag and no annual rows - now fixed | [twst-peer-review](twst-peer-review/) |
| McGinley Dynamic as a trend baseline | page 2 of the @DaviddDotTech seven-indicator card (2026-12-20); Pine v6 written by @preset/free-models, run on daily bars | the printed rule ports cleanly (the engine matches a Python recursion to 3.3e-10) and flips 230 times in five years on BTC-USD daily, with a 21-day forward return after a flip of +0.68% mean, -0.13% median and a 49.3% positive share - the whipsaw the doctrine warns about. The Minervini/Weinstein reading of the primary texts anchors the baseline on the 50/150/200-day averages, not a 14-period line, and the doctrine variant fails arithmetically rather than doctrinally: at length 200 the McGinley divisor freezes the line inside 29,330-34,324 while BTC traded 43,018-96,929 | [mcginley-dynamic](mcginley-dynamic/) |
| Gann Time Terminal Pro, from a tweet prompt | @learner_air prompt of 2026-12-20, built as Pine v6 by @preset/code and run on RELIANCE.NS | the tweet is a prompt, not a strategy: nine preset calls were needed because one-pass requests truncate with reasoning and no content, and the runnable 252-line script needed five fixes (v6 alertcondition, an empty-array read, a fan slope that flattened the candles, unicode escapes, tag collisions). It runs clean on 2,472 bars and its table reports C-Sol starred, T1 48.0% on 24/50, PF 0.71 against +70.3R - unreconciled. The doctrine check is the finding: the notebook has no Gann material at all, while the confluence and relative-volume parts match Weinstein's Triple Confirmation and Coulling, and the fixed 1R-4R ladder is the one clause Minervini, Chan and Lopez de Prado all argue against | [gann-time-terminal](gann-time-terminal/) |
| A Discount Is Not a Setup, a five-slide deck | @pdicarlotrader, five images on X, x.com/pdicarlotrader/status/2134332118474104885, read 2026-12-21; article written by @preset/code from a @preset/free-models outline | a process note, not a script, and neither formula is published: the band's period and width and BX's internals are unstated, so the measurement is of stated proxies (SMA20 middle line, edges at 1.5 ATR, monthly RSI(14) against its own 14-SMA). On 261 SPY weekly bars the rule gave 9 entries and 9 skips, 7 of 9 higher after 13 weeks at a +7.2% median and all 8 measured higher after 26 at +12.9%; the 9 skips all fall between late July 2022 and late February 2023 and no entry fired until 27 March 2023, which is the deck's 2022 lesson appearing as an absence of trades rather than as a win rate. Nine entries decide nothing | [bx-discount-not-a-setup](bx-discount-not-a-setup/) |
| Five checks from the Taleb × Wolfram lecture | Nassim Nicholas Taleb and Stephen Wolfram, Wolfram Summer School, 30 July 2021, 3 h 31 min; measured on daily bars, 2,512 per symbol, 22 Dec 2016 to 21 Dec 2026 | sizing decides survival and nothing else does: 119 of 10,000 resampled lives of a short-vol ETP closed below 10% of capital at full size, 0 closed at half size, and the mean outcome was better at full size (1.12× against 1.01×); the index's worst day was −10.94% against a +0.054% average, and three times worse is −32.8%. The product lost 82.96% between the 5 and 6 February 2018 closes after 281 days of +49.5%. The age check fails as stated - the best of 1,102 moving-average pairs fell to the 2nd percentile of the same 1,102 in the next window, then to the 90th in the one after - while the search check holds at a lower number than the lecture's: rank correlation 0.22 between halves, and a true p of 0.12 publishes under 0.05 in 34.6% of 20,000 replications, not 53% | [taleb-five-checks](taleb-five-checks/) |
| Dual-clock squeeze, from two posts | @DEMOCRACIAVST (the SMA20/SMA200 kiss on XAUUSD 1H, 2026-12-27) and @_zheergen (a free Squeeze Pro reproduction, 2026-12-28), read 2026-12-28; Pine v5 written from the two descriptions | inconclusive on three tapes: the joint cell is 26 events in 11,433 gold hours, 12 in ten years of gold daily and 2 in SPY, and the interaction is −1.28 bps [−106.68, +95.32], −11.41 [−270.28, +210.02] and +145.08 [−68.57, +378.77] — every interval spans zero. The hourly book is 13 trades and −0.81% against +36.68% for buy and hold, and the same directions placed on random dates beat the real ones at the 41.5th percentile; the three grid rows whose intervals exclude zero all sit below the 25-event floor and disagree in sign. Pine enters one extra trade inside the warm-up and flips the hourly book to +1.18%, which is the most useful number the parity run produced | [dual-clock-squeeze](dual-clock-squeeze/) |
| Trend following plus QLD mean reversion, a Sharpe of 1 "without optimization" | @QuantifiedStrat, x.com/QuantifiedStrat/status/2137498174826627471, 2026-12-28; no code, no link, one chart | the Sharpe is probably real and the edge is not there: at the 9.0% volatility its own CAGR and Sharpe imply, QQQ held at 43% of capital returned 8.05% a year at Sharpe 0.90 and −16.2% drawdown against the published 8.84%, 0.98 and −15.0%, so eleven ETFs, 216 signals and $40,549 of costs bought 0.79pp of CAGR and 0.08 of Sharpe, a third of one standard error; the trend sleeve alone came in below a 36% QQQ position on CAGR, Sharpe and drawdown at once; and the printed CAGRs reconcile with the printed terminal equities only over 19.5 years, not the 17-year axis on the chart | [quantifiedstrat-trend-meanrev](quantifiedstrat-trend-meanrev/) |

The QuantifiedStrat folder is the first review where the thing under review cannot be run at all: the
post promises a full backtest and links nothing, so there is no code to port, no record to re-derive
and no parameters to sweep. What can be measured is the shape of the claim, and it turns out to be
decisive. A Sharpe of 0.98 at 8.84% CAGR implies 9.0% volatility, which is a 43% QQQ position in
risk terms; that position returned 8.05% at Sharpe 0.90 and −16.2% over the same seventeen years,
free. The entire apparatus — eleven ETFs, 216 signals, a dynamic allocation layer, $40,549 of costs
— bought 0.79 percentage points of CAGR and 0.08 of Sharpe, a third of one standard error. The
folder's second finding is that the post's own arithmetic does not close: its CAGRs and its terminal
equities agree only over 19.5 years, not the 17 the chart draws. The general lesson is the one the
Taleb folder states from the other direction — a number can survive the data-mining test and still
fail the only comparison that matters, which is what the reader could have bought instead.

The Pelosi folder is the first study of a claim rather than a script: the repository it reviews is an
ingestion and backtest engine for congressional disclosures, and what it measures is the return after
the filing. The paper adds the clock the repository leaves out - execution to filing, the period when
the information was private - and the two benchmarks that decide the question. Its deciding statistic
is not a win rate but the side split: over six months the stocks sold returned 12.04% against the
S&P 500 while the stocks bought returned 4.98%, which is what a growth book looks like and not what
an informed trader's record looks like.

The Gotobi folder is the first review of a source that is not a TradingView script at all: the
repository ships MQL5, so the Pine was written from the expert advisor and every number comes from
bars measured here rather than from the author's screenshots. It is also the first where the deciding
statistic is a cost: the gross effect is three standard errors from zero and still smaller than the
round trip needed to collect it.

The MQL5 folder is the first study of a toolchain rather than of a script, and its finding is an
asymmetry: the MetaTrader compiler is a packed, signed Windows binary whose output is a salted
container with no readable identifier left in it, while the Pine engine this repository runs is a
transpiler whose every stage can be read. That decides the conversion question. A translator can
carry most lines across - 71.7% and 82.1% on the two advisors here - and still not produce a program,
because the position model, the persistence and the deal history have no Pine counterpart. The
working route is the one the Gotobi folder already used: read the expert advisor, restate its intent,
and measure the result.

The CoinFlip folder is the first port of a complete advisor rather than a study of one, and the
first where the conversion itself is the measurement. The advisor is a seeded coin flip with no
edge by construction, published to show how often a luck-only pass clears a significance rule; the
port reproduces its SplitMix64 sequence draw for draw, and the experiment rerun here reproduces the
published pass rates within the width of their intervals. It also finds something the article could
not: the coin is not innocent. The readable Lehmer generator shipped as the default file clears the
luck bar twice as often as the advisor's hash, because its per-pass tail is twice as heavy - 30 of
its 100,000 passes clear 3.53 against 15 of the exact port's - and the maximum over 500 seeds
multiplies that difference by 500. Put against the Deflated Sharpe Ratio the notebook's sources
prefer, neither coin survives: no search of either reaches 0.95, and the winner's Sharpe sits below
the deflated hurdle on average.

The BX folder is the first review of a method that arrives as images rather than as code, and the first where the deciding limitation is the source itself: the deck describes its band and names its indicator without giving either formula, so a reader cannot reproduce the author's version and this study can only state its own proxies and measure those. What survives the substitution is the shape of the rule - one filter, checked once, at entry - and that shape is what the SPY run tests. The number that matters is not the 12.9% median but the nine skips in a row through the 2022 downtrend.

The Taleb folder is the first review of a lecture rather than a script, and the first where the
subject is a list of questions rather than a rule. Nothing here can be ported, so the method
changes: each question is turned into a statistic that can be computed on the terminal's own bars,
and the question is judged by whether that statistic means what the lecture says it means. Two do.
The size question is arithmetic and the worst-day question is arithmetic, and both survive being
written down. The crash-bet question turns out to be a description of a payoff rather than a test,
which is why it is the one that names a product and a fund. The age question fails: on ten years of
SPY the ranking it asks you to trust moves with the window, and the rule that was best of 1,102
became the second percentile of the same 1,102 two years later. The search question holds, at a
lower number than the lecture gives - 34.6% of replications publish under 0.05 when the truth is
0.12, against the 53% quoted - and the gap is the useful part, because it is the difference between
a figure recalled from a talk and a figure computed from a test.

The dual-clock folder is the first review of a claim that arrives as two posts and no code, and the first where the studied rule belongs to neither author: one post compresses the separation of two moving averages, the other compresses price inside a band, and the study tests the intersection neither asks for. That choice is what makes the null readable. The joint cell fires 26 times in two years of gold hours and twice in ten years of SPY, so the interval on the interaction is wide enough to hide any effect the pair might carry, and the sensitivity grid shows the same width everywhere: three rows exclude zero, and they disagree with each other in sign and with the literal reading on their own tape. The number worth carrying forward is not the joint cell but the volatility clock alone on gold daily, +73.88 bps [−29.97, +185.06], which needs no help from the trend clock to fire.

## What a review contains

Each folder holds the article's claims in its own words, a report that reads those claims
against the doctrine sources and against measured outcomes, and the provenance and hash of
the source that was read. Where a review measures, it also holds the study record with the
per-event numbers behind the headline, the sensitivity table of every variant tried, the
figure drawn from the record, the Pine parity run on identical bars, and the code and tests
needed to reproduce the measurement.

The Weinstein review is the first that does not redistribute the recovered source: the body
is cited by line number and hash, and only the derivative script is stored, under the
licence it inherits.

The ALMA folder is the first with no third-party script to review at all: the indicator is
written from the published formula, and the check is against TA-Lib's reference output for the
same function - the input bars and the expected line published beside each other - rather than
against a claim in a description.

The verdicts are not ratings. A script can be a good drawing tool and a poor rule at once;
"inconclusive" means the interval on the deciding statistic covers zero on the sample
measured, not that the script is worthless. Where a review says a claim fails, the failure is
arithmetic — the realised hit rate against the break-even rate its own printed ratio requires
— not an opinion about the author.

## Method in one paragraph

A script is taken at its highest available tier: open source is read, closed source is
rebuilt from the description and labelled as a reconstruction. Claims are quoted with the
date they were read, and read against the primary texts themselves — Minervini, Grimes,
Aronson, Chan, López de Prado and the rest — cited at chapter level and never asserted from
memory. The rule is then stated as a spec — range, signal, entry, stop, target, costs — and run on
adjusted daily bars from London Strategic Edge, with fills at the next open, a stop-first
reading when a bar touches both levels, and a block-bootstrap interval as the deciding
statistic. Every variant tried is published, and the deflated Sharpe ratio is computed over
that count of trials. A record that fails its checksum or its numeric consistency is not
published.

## Provenance

Each study is validated against a record schema that stamps a checksum over its provenance;
the code that ran a study is copied into the review folder so the folder stands alone.
TradingView sources are recovered and their integrity checked before use; Pine is executed
in a local Pine engine for the parity runs.
