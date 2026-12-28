You are reading a claim review of a TradingView indicator and giving an interpretive read. Be concrete and skeptical; do not invent numbers that are not given.

THE SCRIPT: "Trade the Matrix / Oracle Flow Map" by Morpheus835, TradingView, protected source (code withheld), posted 27-28 Dec 2026, 467 boosts.
What it draws: a dealer gamma exposure (GEX) map - per-strike gamma exposure in 5-minute time buckets, up to 10 strikes around price, green for positive GEX and red for negative, two dot sizes (large = >=75% of the session peak), dots below 20% of peak hidden. Levels: Max Gamma strike, Call Wall, Put Wall, Zero-Gamma Flip (only when the data has one). A "Play" row built from a bias score and the GEX regime, first match wins: FADE the wall in positive gamma; DIRECTIONAL (calls/long or puts/short) in negative gamma targeting the next wall; BUY a debit spread when bias is clear in positive gamma toward Max Gamma; SELL a credit spread / iron fly when bias is mixed in positive gamma near Max Gamma; otherwise NO PLAY.
Bias score = 3 votes: (1) price versus Zero-Gamma Flip (or versus Max Gamma when there is no flip), (2) net drift = net call premium minus net put premium, (3) flow = bullish versus bearish premium traded in that bar. All three agree = bright, two of three = dimmer, mixed = grey.
Data: "rebuilt into the script every 30 minutes on weekdays, from 10:00 AM to 3:30 PM ET. Reload the chart to see new data. Intraday charts only." Supported tickers: 29 ETFs and large caps (SPY, SPX, QQQ, NDX, IWM, DIA, NVDA, TSLA, AAPL, ...). ES/MES are mapped to SPX and NQ/MNQ to NDX with a futures basis shift. The vendor, the expiry selection, the open-interest source and the dealer sign convention are not disclosed.
Author's own caveat: "It is a decision aid, not an auto-trading system and not financial advice"; "Treating the Play row as a signal ... It is a levels-based idea, not advice."

THE DOCTRINE (NotebookLM, "Secrets of the Trading Pros" notebook, 41 references, 2 questions asked):
- The corpus has no GEX framework, no zero-gamma flip, no call/put walls, no positive-gamma-pins claim.
- Hull (Options, Futures and Other Derivatives, 9e): gamma of a long option position is always positive, identical for calls and puts; a short call has negative gamma; "financial institutions often find that their business with clients involves writing options and that as a result they accumulate negative gamma". So the sign comes from long vs short, not call vs put.
- Schwager, New Market Wizards (Jeff Yass): strike pinning at expiration comes from public speculators who are long slightly in-the-money calls selling them before expiry, which pushes the market maker to sell stock - a flow story, not a static calls-positive assumption.
- Hull: open interest does not identify who is long or short; Bouroudjian & Duffy: open interest "can also be deceptive".
- Lopez de Prado, Advances in Financial ML ch.11: "storytelling - making up a story ex-post to justify some random pattern". Aronson, Evidence-Based Technical Analysis: affirming the consequent, illusory correlation, confirmation bias, data-mining bias; Bailey & Lopez de Prado: backtest overfitting.
- Hull: at the time the bid/offer is quoted the market maker does not know whether the caller wants to buy or sell.

OUR OWN MEASUREMENT (Stooq daily bars, 2005-2026, 5,492 SPY days): expiry-day pinning, the one mechanism the doctrine supports, is not detectable in the price data. SPY distance from close to the nearest $1 strike: third Friday 0.2459 vs Tue/Thu control 0.2550 (permutation p = 0.34; uniform baseline 0.25). Intraday range: third Friday 121.0 bps vs control 126.2 bps, p = 0.47; triple witching vs other Fridays p = 0.98. QQQ looked quieter on expiry days against Tue/Thu (173.9 vs 192.2 bps, p = 0.03) but not against other Fridays (p = 0.17) - a weekday effect. The minimum detectable range difference at 2 SE is about 14 bps on SPY.

DATA FEASIBILITY: the only options chain we can reach (London Strategic Edge) returns gamma and implied volatility per contract but NO open interest, and no history of chains. GEX needs gamma x open interest, so GEX cannot be computed or audited independently here.

Give an interpretive read in about 600 words, covering:
1. What in this script is legitimate and usable as a levels tool, separate from its GEX claims.
2. What is assumed rather than measured, and how much the assumed dealer sign matters.
3. The logical defects in the three-vote bias score (are the three votes independent? is "net drift" a drift?).
4. Given that the GEX feed is a 30-minute snapshot pushed into the script and open interest only updates once a day, what happens to the dots drawn on earlier bars of the session or of past sessions.
5. Whether the Play row can be validated at all with data available to a retail researcher, and if not, what a trader should do with it.
6. The single most informative next test that could be run with index bars and public data alone.
Do not call anything validated. Do not give trading advice.
