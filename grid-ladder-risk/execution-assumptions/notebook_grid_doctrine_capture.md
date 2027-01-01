# NotebookLM doctrine capture: Grid Trading Backtest

Notebook: **Grid Trading Backtest**
Notebook ID: `dca40113-bce4-4993-a7b6-99e14ecb9b3c`
Source count: **5** (no search results were imported).
Capture date: 1 January 2027.

The marker numbers below are NotebookLM citation markers as displayed in its answer, not page numbers independently verified against the books.

## Earlier doctrine answer: captured passages

The earlier answer classified Chen, Chen and Jang’s *Dynamic Grid Trading Strategy* and Learn Price Action’s grid guide as the notebook’s direct grid sources. Chan, Kestner and Schwager were treated as general trading doctrine, not grid-specific studies. The prior capture preserved these execution-cost passages:

- Chen et al. (Sections 1.2, 4.2 and 5): models a fixed 0.08% fee (OKX Level 1 maker fee) on one-minute Binance bars, at most one trade per minute, and no slippage [3]. It concludes that fees make traditional grids likely to lose money [23]: “Investors face a high risk of losing money after taking transaction fees into consideration.” [23]
- Learn Price Action: does not mention commissions, spreads, fees, or slippage [20–29, 83].
- Chan (Chapters 2, 3 and 5): “No backtest performance is realistic without incorporating transaction costs.” [24] Costs to model include commissions, bid–ask spread, limit-order opportunity cost / missed fills, market impact (including order-size limits), and execution-delay slippage [31, 85–86, 94].
- Kestner, Chapter 7 “Dealing with Commission and Slippage”: “Although I test without including trading costs, I never become excited about performance results until I factor in commission and slippage results.” [25]. The answer says slippage “frequently outweigh[s] commission costs.” [26]
- Schwager interviews: William Eckhardt notes “The major factor that whittles down small customer accounts is… simply that they can’t beat their own transaction costs” [27]. Monroe Trout tracks slippage daily against screen price and warns higher slippage can turn systematic trading into a “money drain” [127–129].

Other earlier captured passages: Chen et al. §1.1 says a geometric grid stops outside its boundaries [6, 7]; §2 gives zero expected value for a finite grid under its stated assumptions [10]; the DGT algorithm resets its grid and holds crypto below the lower boundary [11]; the authors discuss negative expectation in trends/downward moves and the impact of fees [14, 15, 23]. Learn Price Action says ATR should inform spacing, traders must choose exits/stops [19], and advises limiting order count and calculating reversal losses [26–28].

This earlier section is an interim extract, not a verbatim full transcript of the first NotebookLM answer.

## Follow-up question submitted after measurement

> Using only the five sources already in this notebook and their citations, evaluate this measured result from the prior grid-ladder-risk rerun: across 144 matched ticker-windows, daily median return was +1.25% for close fills versus +0.56% touch/limit and +0.53% strict one-tick-through; hourly medians were +0.50%, +0.56%, and +0.53%. Daily touch fifth percentile was -6.31%, with a worst window of -37.18%. Which source-grounded failure modes do these shifts most closely indicate: close-only fill optimism, fees/slippage, boundary failure, or average-down tail risk? Does any source establish these as the likely explanations, or merely provide relevant doctrine? State what this comparison cannot establish, particularly queue priority, market impact, and whether the paper's findings transfer to these ETF OHLC bars. Cite relevant passages and NotebookLM citation markers. Do not use external sources.

## Complete post-measurement NotebookLM answer

### 1. Which failure modes these shifts most closely indicate

Measured against the five sources in this notebook, the rerun’s numbers point primarily to two failure modes—with weaker or partial signals for the other two.

**Close-only fill optimism (most directly indicated by the daily +1.25% vs. +0.56% / +0.53% gap).** Chan (*Quantitative Trading*, Chapter 3: “Does Your Strategy Use High and Low Data?”) warns that OHLC bar prices are an imperfect proxy for live fills: “For almost all daily stock data, the high and low prices are far noisier than the open and close prices. What this means is that even when you had placed a buy limit order below the recorded high of a day, it might not have been filled, and vice versa for a sell limit order” [1]. He adds that even Market-on-Close orders may fill differently from historical closing prints depending on exchange routing [2].

The rerun’s direction differs by resolution: daily close-only (+1.25%) is more than double touch/limit (+0.56%) and strict one-tick-through (+0.53%), while hourly close-only (+0.50%) is slightly below touch/limit (+0.56%) and strict (+0.53%). The answer interprets this sensitivity to bar resolution and fill convention as consistent with Chan’s warning that coarse OHLC bars hide execution reality, and says backtests without bid, ask and order-book data are unreliable [1, 3].

**Average-down tail risk (most directly indicated by the −6.31% fifth percentile and −37.18% worst window).** The DGT paper (Sections 2.2.1 and 3) says “the fundamental concept of grid trading is to buy more when the price falls” [4], which “results in a negative expected value if the price moves linearly” because the strategy trims winners on the way up and accumulates larger inventory on the way down [5]. Even with DGT’s reset mechanism, BTC had roughly 38%–50% maximum drawdowns and ETH roughly 37%–56% [6, 7]. Learn Price Action warns that reversals or whipsaws can leave multiple orders entered before price reverses into a losing position [8].

Chan (Chapter 6) warns that financial returns have fat tails / “black swan events” [9], and advocates reducing exposure on losses rather than holding or doubling down [10, 11]. Schwager’s William Eckhardt cautions that “following a countertrend strategy is almost inevitably doomed to failure” and that holding past loss points likely harms long-term performance [12]; Monroe Trout says sharp moves are more probable than standard statistical assumptions suggest [13].

**Fees / slippage (modestly indicated by touch +0.56% vs. strict +0.53%).** The strict rule trims 0.03% (3 bp) from the median in both daily and hourly tests. The answer links this to Chan’s statement that no backtest is realistic without transaction costs [14], including spreads, limit-order opportunity costs and execution-delay slippage [15, 16]; Kestner’s note that slippage can outweigh commission [17, 18]; Schwager/Trout’s warning that even half-tick vs. one-tick slippage can turn a marginal system into a “money drain” [19]; and the DGT paper’s fee-drag discussion for tight grids [20, 21]. It cautions that one-tick-through is only a partial proxy and does not explicitly model commissions, variable spreads or latency slippage.

**Boundary failure (plausible contributor to the −37.18% tail, but not isolated).** In the DGT paper (Sections 1.1.3 and 3), a traditional fixed-bound grid terminates after a lower-bound breach, converting USDT into depreciating crypto [22] and locking in zero expected value before fees [4], whereas DGT resets the grid and holds the crypto [23]. Because the rerun summary does not specify fixed vs. resetting bounds, boundary failure cannot be separated from general downward-trend / average-down tail risk.

### 2. Doctrine versus empirical proof

The five sources provide relevant doctrine; none establishes any of these failure modes as the actual cause of this rerun’s shifts. None analyzes ETF OHLC bars in this 144-ticker-window grid-ladder rerun or reports these specific figures. The sources explain mechanisms that may produce such gaps; they do not prove which mechanism drove this dataset.

### 3. What this comparison cannot establish

**Queue priority.** None of the five sources models limit-order-book queue priority (FIFO time precedence) or cancel-and-replace queue dynamics. Chan says limit orders may not execute, causing missed opportunities [15], and notes that short-term / limit execution testing needs bid, ask and last quotes, and sometimes historical order-book information [3]. A bar touching or crossing the high/low by one tick cannot show queue position or whether an order would be fully or partially filled.

**Market impact.** Chan describes market impact as price movement caused by one’s own order (“Sometimes just displaying a bid to buy a large number of shares for a stock can move the prices higher without your having bought a single share yet!”) [15], and notes that splitting large orders to reduce impact creates slippage [24]. Trout observes that selling large size into a falling market “would have amplified the decline” [25]. Historical OHLC fill rules assume price-taking infinitesimal trades that neither consume liquidity nor move prices.

**Transfer of the DGT paper to ETF bars.** The comparison cannot establish transferability. The DGT paper tested BTC/USDT and ETH/USDT from January 2021 to July 2024 [26, 27], and attributed high IRRs partly to the strong crypto price rise and ETH’s higher volatility [20]. Kestner shows performance can diverge across futures, stocks and relative-value markets [28]; Chan warns that regime and universe differences matter, citing an example where Sharpe fell from 4.47 to 0.25 when moving to S&P 500 large caps [31, 32]. DGT used one-minute Binance candlesticks, at most one trade per minute and a 0.0008 OKX maker fee [26]; daily/hourly ETF bars obscure intra-bar ordering and multiple level crossings [1]. Unless the ETF rerun reproduces DGT’s geometric spacing, boundary-reset rule, crypto-holding behavior on downward breaks and fee structure [2–5, 9], the paper’s results cannot be generalized to these ETF bars.

The notebook offered to draft a further validation checklist; no additional answer was requested or used here.
