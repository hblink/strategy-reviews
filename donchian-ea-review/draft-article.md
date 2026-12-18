# LinkedIn article draft: Channel Breakout EA (MQL5 code 78886)

## The Donchian breakout EA that promises break-even at 1R is the one that recalculates R every bar

Bolot Aliev's Channel Breakout EA (mql5.com/en/code/78886, published 1 December 2026) is 153 lines and 6.93 KB. It is a clean Donchian channel breakout: a trade opens when a bar closes above the highest high, or below the lowest low, of the previous 20 bars; an optional 200-period EMA filter allows longs only above the EMA and shorts only below it; the initial stop is 1.5 times the 14-period ATR and is sent with the order; the stop moves to break-even after +1R; a trailing stop follows the bar close at 3 times ATR; the lot size is set so that a stop-out costs 0.5 per cent of the balance; one position per symbol and magic number. No take-profit, no time exit, no opposite-signal exit. Every trade leaves through its stop.

The page makes four statements a reader can check against the file. Three hold. One does not.

### What the source does

The first statement is the one that usually fails in code of this kind: "Signals are calculated once per bar on the closed bar, so testing with Open prices only and Every tick gives the same entries." It is true here. OnTick returns unless iTime(_Symbol, _Period, 0) has changed, and every value it reads is on shift 1 or shift 2: iClose at shift 1, the ATR and EMA at shift 1, and iHighest / iLowest with start = 2 over InpChannel bars, which is the N bars before the signal bar. Nothing reads the bar in progress and no tick price reaches a decision; the ask and bid are only the execution price. The sentence survives a line-by-line read, which is not something the last few MQL5 tools in this series could say.

The second statement is about the stop: "The initial stop-loss is k x ATR and is sent together with the order." True. risk = InpStopATR * atr with the ATR of the closed bar, and the trade call carries ask - risk (long) or bid + risk (short) as its stop-loss.

The third is the trailing stop: "follows the bar close and only moves in the trade's favour." True. newSL starts at the current stop, takes MathMax with close[1] - 3 x ATR for a long (MathMin for a short), and the position is modified only when the new level beats the old one by a point. The break-even line does the same with openPrice.

The fourth is the break-even sentence: "The stop moves to break-even after the price closes +R in profit (R = the initial stop distance)." That one is not what the code does. Here is line 115, and the two lines that use it:

    double risk = InpStopATR * atr;      // 1R used for break-even (survives restarts)
    ...
    if(InpBE_R > 0 && close1 - openPrice >= InpBE_R * risk) newSL = MathMax(newSL, openPrice);

atr is Buf(hATR, 1), the ATR of the bar that just closed, re-read on every new bar. So the "1R" the break-even test compares against is 1.5 times the ATR of the moment, not the stop distance that was sent with the order. If volatility has fallen since entry, break-even is tested against a smaller number than the risk actually taken; if it has risen, against a larger one. The comment says the author knows the line is a recomputation. The page describes a different rule.

The lot-sizing and single-position statements hold as written: LotsByRisk divides the risk money by the stop distance converted through tick value, floors to the volume step, and skips the trade if the result is under the minimum lot; HasPosition matches on symbol and magic and OnTick manages the stop and returns before any entry check.

### Porting it, and measuring the gap

I ported the EA to Pine v6 for MarketView Terminal's native strategy broker with the two break-even readings as a switch. "As written" follows line 115: R is InpStopATR times the ATR of the latest closed bar. "As described" freezes R at the stop distance sent with the entry, which is what the page says. Everything else is the same in both: the channel of the N bars before the signal bar, the EMA filter, the tick-rounded initial stop, the 3 x ATR trail, and the risk-percent sizing.

The timing is worth a note because it is where ports of EAs usually drift. The EA reads the closed bar on the first tick of the new bar, and its stop update happens there. The Pine port evaluates at the bar close on the same closed bar, fills at the next open, attaches the initial stop as a tick loss so it is live during the fill bar, and re-issues the break-even or trail level on every bar from the bar after entry. An exit level computed on bar i is live from bar i+1, which is the same one-bar timing as the EA's own first-tick update.

To make sure the port is not just self-consistent, an independent Python model of the EA (Wilder ATR, EMA, channel, next-open fill, tick-rounded stop, break-even, trail, risk sizing) was run on the same bars and compared trade by trade with the ledger the terminal's broker printed: GC=F 1H 286 of 286, GC=F 1D 62 of 62, NQ=F 1H 322 of 322, SPY 1D 74 of 74, BTC-USD 1H 494 of 494, EURUSD 1H 362 of 364. The two EURUSD trades differ on a four-decimal tick boundary. The comparison validates the port's construction, not its fidelity to MT5's own tick engine, which is not available here.

Then the two readings of the same EA, on default inputs, 0.5 per cent risk per trade, no commission:

- GC=F 1H, 11,496 bars, 18 Dec 2024 to 18 Dec 2026: as written 286 trades, profit factor 1.32, +28.5 per cent, max drawdown 9.8 per cent. As described 285 trades, profit factor 1.33, +28.9 per cent, max drawdown 9.3 per cent.
- GC=F 1D, 2,516 bars, ten years: as written 62 trades, profit factor 2.19, max drawdown 5.3 per cent. As described 62 trades, profit factor 2.26, max drawdown 4.8 per cent.
- NQ=F 1H, two years: 322 trades, profit factor 1.00, as described 318 trades, 1.01.
- SPY 1D, ten years: 74 trades, 1.37, as described 75 trades, 1.29.
- BTC-USD 1H, two years: 494 trades, 1.37, as described 496 trades, 1.37.
- EURUSD 1H, two years: 364 trades, 0.83, as described 361 trades, 0.86.

So the discrepancy is real in the code and small in the results. One trade in 286 on gold H1, none on gold daily, four on the Nasdaq, two on Bitcoin. The wrong sentence is a wording error, not a broken rule: the author recomputes R from the latest ATR, and that changes the break-even threshold a little, which moves the odd trade to a different bar. Anyone implementing from the page and anyone implementing from the file end up with tables that look alike.

### What the backtest says

The page gives its own example result: XAUUSD H1, January 2024 to October 2026, default inputs, 0.5 per cent risk per trade: 428 trades, profit factor 1.40, maximum equity drawdown 7.8 per cent, with the honest caveat that a large part of the result comes from the 2024-2026 gold rally.

The terminal's feed does not carry XAUUSD, so the gold proxy is GC=F, and its H1 history reaches back two years, not the 34 months of the example. The comparison window here is therefore 18 December 2024 to 18 December 2026.

On that window the EA does what the example looks like it does: 286 trades, 30.1 per cent winners, profit factor 1.32, +28.5 per cent on a 10,000 starting balance at 0.5 per cent risk per trade, max drawdown 9.8 per cent. Of the 286 trades, 163 were long and 123 short. Forty-three trades, 15 per cent, came out exactly at the entry price: that is the break-even stop being hit. The average winner made 136 and the average loser lost 56.

![The Channel Breakout EA ported to MarketView Terminal, GC=F 1H, last 420 bars: entries, exits, the 20-bar channel, the EMA filter and the moving stop](figures/fig1-gold-1h-port.png)

GC=F, 1H, 420 bars. The port on the terminal's native broker: teal line the 20-bar channel high, red the channel low, orange the 200-EMA filter, red step the stop the EA carries. Triangles are entries, crosses exits.

![Equity curve of the Channel Breakout EA on GC=F 1H over the two-year window: 10,000 to 12,852, 286 trades, profit factor 1.32, max drawdown 9.8 per cent](figures/fig2-equity-gold-1h.png)

GC=F, 1H, 18 Dec 2024 to 18 Dec 2026. The equity curve of the as-written port at 0.5 per cent risk per trade.

The comparison that matters is the one the author flags himself. Over the same two years, buying GC=F at the start and holding it returned 40.8 per cent, with a maximum drawdown of 37.9 per cent. The EA returned 28.5 per cent with a 9.8 per cent drawdown. It made less money and took roughly a quarter of the pain, which is what a trend follower with a small risk per trade should do in a strong rally: it is capital-light and stops out of the noise. The example's 1.40 is not an all-weather edge; it is a gold trend with a stop on it.

Six markets, default inputs, 0.5 per cent risk per trade:

![Profit factor by market for the Channel Breakout EA, both break-even readings](figures/fig3-pf-by-market.png)

GC=F 1H and 1D, NQ=F 1H, SPY 1D, BTC-USD 1H and EURUSD 1H. Amber, as written; blue, as described; grey line, profit factor 1.00.

Gold daily and BTC did the heavy lifting; SPY daily edged a profit factor of 1.37 with 74 trades over ten years; the Nasdaq 1H ended flat over 322 trades; EURUSD 1H lost 16.9 per cent over 364 trades with a 22.2 per cent drawdown. The rule is a trend follower: it does well where price trends in long runs and pays the spread in ranges.

### What the books say about it

The notebook behind this series, Secrets of the Trading Pros, has no source that describes an N-bar Donchian breakout or defines the channel. Two books mention Richard Donchian by name: Minervini, in the section "The Melting Pot", credits him as the creator of the managed futures industry and a pioneer of rule-based trend following but describes a 5/20 moving-average crossover rule; Chan lists the Donchian Channel only as one of seven technical indicators used as machine-learning features on GLD and GDX. The corpus therefore has nothing to say about the specific rule, and this article does not claim otherwise.

What the notebook does say about break-even is instructive. Minervini is the only source that describes moving a stop to break-even. His guideline, chapter 13, p.308, is to move the stop up "when the price of a stock I own rises by three times my risk", with the worked example of a 50 dollar stock, a 2.50 stop and a move to 57.50 moving the stop to at least 50, and the general phrasing "two or three times your risk". Chapter 12 (p.296) allows the move once the gain is "a multiple of your initial stop loss". The EA does it at one R, three times sooner than the books' own guideline. No source in the notebook mentions ATR or an ATR-based trailing stop at all: the volatility-scaled stops in the corpus use an exponentially weighted standard deviation of returns (López de Prado, Advances in Financial Machine Learning, ch.3 section 3.3) or a multiple of standard deviation (Bailey et al., The Probability of Backtest Overfitting, section 6), not ATR. ATR stops are industry practice, not corpus doctrine.

On the evidence, the notebook sets no pass mark for a profit factor or a drawdown, but it is precise about sample size. Chan, Quantitative Trading, chapter 3, pp.69-71: to be 95 per cent confident that a true Sharpe ratio is above zero you need a backtest Sharpe of 1.0 over 681 daily observations, 2.71 years; to certify a true Sharpe ratio of at least 1.0 you need a backtest Sharpe of 1.5 over 2,739 observations, 10.87 years; and no more than about five parameters. López de Prado, chapter 14, wants a probabilistic Sharpe ratio above 0.95 and a backtest that covers several market regimes (section 14.3, p.196), and chapter 11, section 11.2 is blunt that repeated trials, counted or not, inflate what looks significant. The gold H1 run here has a Sharpe of 0.24 over two years and the inputs were chosen by the author, not by me. On the notebook's own standard this is a description of a backtest, not evidence of an edge. The author says as much himself.

### What this means if you use it

The EA is better made than most. The closed-bar claim is true, the single-position bookkeeping is clean, the initial stop is attached at the order and the trail only ratchets. The break-even sentence on the page is not the rule in the file, and the port shows that knowing which is which is worth one trade in 286. Read line 115 before you trust a description of it.

The example numbers reproduce in shape on the data available here: 286 trades, profit factor 1.32, drawdown 9.8 per cent on gold H1 over two years, against the author's 428 trades, 1.40 and 7.8 per cent on XAUUSD over 34 months. That is the same animal in a slightly shorter window and a futures proxy. It does not reproduce on the Nasdaq H1 (profit factor 1.00 over 322 trades) or on EURUSD H1 (0.83 over 364), which is the author's own warning about "trending instruments". Gold and Bitcoin over the last two years were the trade; the 20-bar channel is a reasonable way to hold a trend and a poor way to predict one.

Two things the numbers here do not include: commission and spread. The native ledger ran at zero cost, and the broker's spread on XAUUSD is one to two points on some brokers, which over 286 round trips is not zero. The source is an MQL5 CodeBase entry and the file downloads from mql5.com/en/code/78886.

marketview-terminal.uk

---

Port, record, figures and the cross-check: hblink/strategy-reviews/donchian-ea-review. Source tool: Bolot Aliev (alikantar), Channel Breakout EA, mql5.com/en/code/78886. Bars and charts: MarketView Terminal. Doctrine: notebook "Secrets of the Trading Pros"; Minervini, Trade Like a Stock Market Wizard, ch.12 p.296 and ch.13 p.308; Chan, Quantitative Trading, ch.3 pp.69-71; Lopez de Prado, Advances in Financial Machine Learning, ch.3 section 3.3, ch.11 section 11.2 and ch.14 section 14.3; Bailey, Borwein, Lopez de Prado and Zhu, The Probability of Backtest Overfitting, section 6.
