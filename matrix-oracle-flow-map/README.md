# Trade the Matrix / Oracle Flow Map (Morpheus835) — claim review

Reviewed 28 December 2026. Script page: https://www.tradingview.com/script/kkIbfLHi-Trade-the-Matrix-Oracle-Flow-Map/ (retrieved 28 Dec 2026, 20:11 UTC; 476 boosts, "yesterday").

## 1. What it is, and why this is a claim review and not a reconstruction

The script is a **PROTECTED SOURCE SCRIPT**: the Pine code is withheld, so nothing can be reconstructed, re-run or checked line by line. That alone would not stop a review. What does stop measurement is the second fact: the script does not compute gamma exposure from price. Its GEX map, walls, flip and Play row are built from **data pushed into the script from an outside vendor**:

> "The GEX source data is rebuilt into the script every 30 minutes on weekdays, from 10:00 AM to 3:30 PM ET. Reload the chart to see new data. Intraday charts only."

The vendor, the expiry selection, the open-interest source and the dealer sign convention are not disclosed anywhere in the description. Without those, the numbers on the chart cannot be recomputed, and no backtest of the Play row can be built from bars. So the deliverable is a review of the claims, a doctrine check, and one measurement of the mechanism the doctrine actually supports. That is also what the TradingView recovery protocol says to do when the source is withheld and the output depends on an external data feed.

## 2. The claims, verbatim

| # | Claim (quoted from the description) |
|---|---|
| C1 | "In positive gamma, dealer hedging tends to lean against price, so price can pin. In negative gamma, hedging tends to lean with price, so moves can expand." |
| C2 | "a grid of dots that shows where gamma exposure sits at each strike, and how it changes through the session" |
| C3 | "Green dots are positive gamma exposure. Red dots are negative gamma exposure." … "Up to 10 strikes around price are shown, including the session's peak strike." … "Dots under Min strength (20% by default) are hidden." |
| C4 | Levels: "Max Gamma Strike (MG) … Call Wall (CW) … Put Wall (PW) … Zero-Gamma Flip, cyan dashed, **when the data has one**"; only levels within "Max distance of price (2% by default, or a Daily ATR multiple)" are drawn |
| C5 | Hot strikes: "the top 3 strikes by \|GEX\|, plus any strike whose \|GEX\| grew 25% or more over the last 3 five-minute buckets" |
| C6 | Play row: "FADE wall … DIRECTIONAL … BUY debit spread … SELL credit spread or SELL premium (credit spread / iron fly) … NO PLAY", built from "the bias score and the GEX regime, first match wins" |
| C7 | Bias candles, a "3-vote score": "(1) GEX positioning: price versus the Zero-Gamma Flip, or versus Max Gamma if there is no flip. (2) Net drift: net call premium minus net put premium. (3) Flow: bullish versus bearish premium in that bar." |
| C8 | Playbook: "Pinned (positive gamma, near Max Gamma): ideas lean toward fading the walls, or selling premium near Max Gamma. Expansion (negative gamma): a clear bias leans directional, toward the next wall." |
| C9 | Status badge "LIVE with the data time, STALE with the date, or NO DATA"; "the status badge says STALE only when the data is from another day" |

The author makes **no performance claim**: no win rate, no return, no backtest, no sample. The description ends with "It is a decision aid, not an auto-trading system and not financial advice" and lists "Treating the Play row as a signal" under Common Mistakes. That is worth saying plainly, because most reviewed scripts in this series did make a claim; this one does not, and the criticism below is of the reasoning, not of a fabricated number.

## 3. What the numbers have to be

The public GEX formula, confirmed in the MQL5 article "Mapping Dealer Gamma Exposure (GEX) in MetaTrader 5" (Qamar, 22 Jul 2026) and in the open-source TradingView script "GEX Levels – Dealer Gamma Exposure" (datanalyste):

    per-strike GEX = gamma x open interest x 100 x spot^2 x 0.01,   calls positive, puts negative

The sign is a convention, not a measurement. Both sources say so. The MQL5 article: the dealer sign "is an assumption, not a measured fact, and we say so plainly later". The TradingView script: "the standard 'naive' dealer positioning convention (dealers long calls, short puts)".

Three consequences the script does not state:

- **The sign assumption is the map.** Hull (Options, Futures and Other Derivatives, 9e, ch. 19) is explicit that a long option position has positive gamma whether it is a call or a put, and that gamma sign comes from being long or short, not from call versus put. Hull also notes that dealers who write options to clients "accumulate negative gamma". If customers are net sellers of calls (covered-call and overwriting flow is large on SPY and on single names), the call-side contribution flips sign and the whole regime classification inverts. The script colours "positive GEX" green and "negative" red without saying whose gamma it is.
- **Open interest is settled overnight.** The open-source GEX script states it directly: "Open interest is static intraday, so gamma levels are constant for the session." So the only part of GEX that moves during a session is the gamma term (through spot and implied vol). The script's claim that the grid shows "how it changes through the session" is therefore a statement about the spot term, not about positioning, and the "hot strike grows 25% over the last three five-minute buckets" signal is mechanically driven by price approaching a strike. That is a property of the gamma curve, not new information about dealers.
- **Open interest does not say who is long.** Hull (ch. 2): open interest is the number of contracts outstanding, nothing more; Bouroudjian and Duffy (Secrets of the Trading Pros) call it "deceptive". Premium flow is not positioning either: Hull notes the market maker "does not know whether the trader who asked for the quotes wants to buy or sell" when quoting.

## 4. Doctrine check (NotebookLM "Secrets of the Trading Pros", id a37e3fda-4f93-41f3-a357-b8c2fb794299)

Two questions were put to the notebook (with the added reference books), returning 21 and 41 references.

**Question 1: does the corpus cover the GEX framework, zero-gamma flip, walls, or the positive-gamma-pins claim?** No. None of the sources mention GEX, the zero-gamma flip, call walls or put walls, and none endorses the claim. What the corpus does support:

- Hull ch. 19 and 22.5: gamma of a long call or long put is identical and positive; a short call has negative gamma; gamma sign is a long/short property.
- Hull, Business Snapshot 19.1: institutions that write options to clients "accumulate negative gamma and vega" and must rebalance delta-neutral, often at least daily.
- Vince (Mathematics of Money Management, ch. 5): dynamic delta hedging as a continuous rebalancing problem.
- Schwager, The New Market Wizards (Jeff Yass): strike pinning at expiration is a **flow** story. Public speculators are long slightly in-the-money calls, sell them before expiry, and the market maker who is on the other side sells stock, which "tends to push the price of the stock toward the nearest strike price at expiration". The quoted statistic is that a stock is about twice as likely to finish within a quarter point of the strike at expiry.
- Voit (Statistical Mechanics of Financial Markets, 4.5.5): gamma divergence near expiry.
- Bouroudjian and Duffy: open interest "can also be deceptive".

**Question 2: which named failure modes does the script's reasoning resemble, and what do the books say about inferring dealer positioning from public premium flow and open interest?** The answer names:

- **Storytelling / ex-post rationalisation** — López de Prado, Advances in Financial Machine Learning, ch. 11.5: "making up a story ex-post to justify some random pattern".
- **Affirming the consequent** — Aronson, Evidence-Based Technical Analysis, ch. 3: from "if dealers are long gamma then price pins" and "price pinned" one cannot conclude "dealers are long gamma"; other mechanisms produce the same price behaviour.
- **Illusory correlation and confirmation bias** — Aronson, ch. 2: methods with an elaborate causal story, high retrofit power and no falsifiable prediction are the ones most prone to it. That is a fair description of a colour-coded map with a narrative for every regime.
- **Data-mining bias** — Aronson ch. 6; Chan, Quantitative Trading ch. 3; Bailey and López de Prado on backtest overfitting. The thresholds (75% of peak for a large dot, 20% minimum strength, 25% growth in three buckets, 2% max distance, 2-of-3 votes) are tuning choices with no stated basis.
- **Position bias** — Aronson ch. 1: the Play row's branches are not symmetric; the "pinned" regime offers two selling plays and the "expansion" regime one directional play.
- On positioning: Harris (Trading and Exchanges, ch. 16) — dealers infer from order flow and are routinely wrong about who is informed; López de Prado ch. 19.6.4, citing Muravyev et al. (2013) — option quotes carry little information, option trades do; Yass — an institution offering calls is often not expressing the simple story you assume.

## 5. Our own measurement: does expiry pinning show up in the bars?

The only part of the claim chain the corpus supports with a number is the pinning mechanism (Yass). That is testable with data we already hold: Stooq U.S. daily bars, 2005–2026 for SPY, IWM, DIA, 1999–2026 for QQQ, 1984–2026 for AAPL. If dealer hedging pins price at expiry, then on expiry days the close should sit nearer a round strike and the day should be quieter than on ordinary days.

Design: third-Friday monthly expiry against two controls — Tue/Thu (never an SPY expiry day) and **other Fridays** (weekly expiries, so the Friday effect is differenced out). Two-sided permutation test, 20,000 draws. Metrics: distance from close to the nearest $1 strike (the SPY/QQQ/IWM strike grid; uniform mean 0.25), distance to the nearest $5 strike and a placebo grid shifted by $2.50, and the day's range and |open-to-close| in bps.

| Symbol | Metric | 3rd Friday | Other Fridays | Tue/Thu | p (vs other Fri) | p (vs Tue/Thu) |
|---|---|---|---|---|---|---|
| SPY | distance to nearest $1 | 0.2459 | 0.2389 | 0.2550 | 0.50 | 0.34 |
| SPY | daily range, bps | 121.0 | 123.1 | 126.2 | 0.78 | 0.47 |
| SPY | \|open-to-close\|, bps | 57.1 | 60.4 | 63.1 | 0.45 | 0.20 |
| QQQ | daily range, bps | 173.9 | 186.3 | 192.2 | 0.17 | 0.03 |
| QQQ | \|open-to-close\|, bps | 84.4 | 94.8 | 98.7 | 0.09 | 0.02 |
| QQQ | distance to nearest $1 | 0.2489 | 0.2413 | 0.2474 | 0.41 | 0.86 |
| IWM | distance to nearest $1 | 0.2379 | 0.2405 | 0.2469 | 0.80 | 0.34 |

On the distance measure the sign is wrong for pinning: third Fridays sit slightly *farther* from the round strike than other Fridays (SPY +0.007, p = 0.50), and the only contrast with a smaller distance is against Tue/Thu, which the Friday control removes.

Triple witching against other Fridays: SPY range p = 0.98, |open-to-close| p = 0.99; QQQ range p = 0.31. Distance to the nearest $5 strike and the placebo $2.50 grid showed nothing (all p > 0.28).

Reading it:

- The one result that reached p < 0.05 (QQQ quieter on third Fridays than on Tue/Thu) falls to p = 0.17 once the comparison is Friday against Friday. It was a weekday effect.
- Power: with 256 third Fridays against 2,233 control days, the smallest SPY range difference detectable at 2 SE is about 14 bps against a mean of 121 bps. For the close-to-strike measure the detectable shift is about 0.019 against a baseline of 0.25.
- The doctrine's quoted effect — a stock about twice as likely to finish within a quarter point of the strike — would be enormous on SPY, where strikes are $1 apart and the baseline probability of closing within $0.25 of a strike is already 50%. On SPY the observed third-Friday hit rate is 51.2% against 47.9% on Tue/Thu (p = 0.35). An effect of the quoted size (roughly 50% → 75%) is excluded by this sample; a small effect is not.

So the mechanism the books do support is **not detectable** in 21 years of index ETF closes. That does not prove pinning never happens — the test is a coarse, close-based proxy and cannot see intraday pinning at a particular high-open-interest strike — but it means the script's headline mechanism has no support in either the corpus or our own data.

![Expiry-day pinning test](pin_test.png)

## 6. Can GEX be computed here at all?

No. The only options chain we can reach is London Strategic Edge `/v3/options/chain`. Probed today for SPY: 13,116 contracts, per-contract `delta`, `gamma`, `iv`, `theta`, `vega`, `volume_today`, `last_price` — and **no open interest field at all**, and no history of chains (the response carries a single `greeks_as_of` timestamp). GEX needs gamma × open interest, so the profile cannot be rebuilt independently. EODHD's fundamentals endpoint is blocked on the free plan. There is therefore no path here to an independent GEX series, which is the binding constraint on testing C1, C4, C5, C6 and C8.

## 7. Prior art

Saved to `research/community.json` in the marketview-research repo (11 entries). In short: the GEX-levels indicator is a crowded genre on TradingView — nine scripts returned by the search, four of them open source, several protected with undisclosed feeds like this one. The open-source ones do not compute GEX from price either: they take a pasted string from an outside provider, which is the same dependency this script has, just made visible. On MQL5 there is an article that builds the profile from a chain with code, and three commercial GEX products. Nothing in the prior art makes a validated performance claim either.

The one design difference worth noting in the script's favour: it publishes a status badge (LIVE with data time / STALE with date / NO DATA), which most of the genre omits.

## 8. Defects and logical problems

1. **The dealer sign is assumed and not disclosed** (section 3). Everything downstream — colour, regime, flip, Play branch — inherits the assumption.
2. **Two of the three bias votes are the same data.** Vote 2 is net call premium minus net put premium; vote 3 is bullish versus bearish premium in the bar. A heavy bullish bar moves both. "All 3 agree" therefore overstates confidence: the score is one price-versus-level vote plus one flow vote counted twice.
3. **"Net drift" is not drift.** It is a premium differential, a flow tally. Drift is a property of the price process. Naming it drift invites the reader to see it as trend confirmation.
4. **Vote 1 is not independent of the assumption either**: the Zero-Gamma Flip is itself derived from the same assumed sign, so a wrong sign inverts vote 1 and the regime at once.
5. **The map is a snapshot painted over history.** The data is rebuilt every 30 minutes and reloaded on the chart; the dots drawn over earlier buckets of the session, and over past sessions, are the latest snapshot, not what the map showed then. The open-source GEX script calls its pasted pre-session snapshot "repaint-free, lookahead-free" precisely because it does not redraw; this script does the opposite, and the instruction "Reload the chart to see new data" confirms the picture depends on when you loaded it. Reading the grid historically as "the map saw the move coming" is an artifact.
6. **STALE only when the data is from another day.** A snapshot from 10:00 read at 15:00 mid-session shows LIVE. The author's own Common Mistakes note tells the user to "also check the LIVE time", which is an admission that the badge does not mean fresh.
7. **Coverage is 29 tickers, and ES/MES and NQ/MNQ are mapped onto SPX and NDX with a basis shift the user can set manually.** A manual basis is a free parameter the user can fit.
8. **Thresholds with no stated basis**: 75% of peak, 20% minimum strength, 25% growth over three buckets, 2% max distance, 2-of-3 votes, up to 10 strikes.

Credit where due: the script does not claim returns, publishes a data-status badge, marks far levels as "off" rather than stretching the chart, and its own disclaimer is accurate ("a levels-based idea, not advice").

## 9. Second read (Surplus, deepseek-v4.1-flash-1214)

Asked for an interpretive read of the above, the model's conclusions agreed and added one framing: strip the GEX theory and what remains is "a levels overlay with an opinion attached, not an exposure map". It put the load-bearing assumption as the dealer sign ("the sign assumption is not a detail — it is the map"), judged the Play row "an untestable claim dressed as a signal" given the data gap, and proposed the single most informative next test with public data alone: test whether **distance to the nearest high-open-interest strike** predicts intraday mean reversion or continuation, holding weekday and volatility regime constant. That isolates the one part of the script — strike proximity — that does not depend on the undisclosed sign convention. Its full answer is in `surplus_read.md`.

## 10. Verdict

- **Not reconstructable**: protected source plus a vendor data feed. Tier B.
- **Not supported by doctrine**: the corpus has no GEX framework, and its one relevant statement (Hull) contradicts the call-positive/put-negative convention the genre uses.
- **Not detected in our own data**: expiry pinning, the mechanism the books do support, is absent from 21 years of index ETF closes at the resolution we can test.
- **Usable only as** a levels overlay with a stated opinion, not as an exposure map, and not as a signal. Anyone using it should treat the Play row as the author's own disclaimer does.

What would change the verdict: an independent GEX series with history (per-strike gamma and open interest by date) and a pre-registered test of C1 on it. Failing that, the next test we can actually run is the one in section 9.

## Provenance

Working copies of the raw inputs (page text, notebook JSON, LSE chain probe, prior-art page titles) stay in `/home/ubuntu/work/tv/matrix-oracle/` on the sandbox; the artefacts needed to recompute the numbers are in this folder.

- Script page text: `page_text.txt`; provenance: `provenance.json`; screenshot: `page.png`.
- Notebook answers: `doctrine1_raw.json` (21 refs), `doctrine2_raw.json` / `doctrine2_answer.md` (41 refs).
- Pinning tests: `pin_test.py` (close-to-strike), `pin_test2.py` (volatility vs Tue/Thu), `pin_test3.py` (Friday-vs-Friday control), results in `pin_test.json`, `pin_test2.json`, figure `pin_test.png`.
- LSE chain probe: `lse_chain.json`.
- Prior art: `prior_art_tv.json`; repo record `/home/ubuntu/marketview-research/research/community.json`.
- Surplus read: `surplus_prompt.md`, `surplus_read.md` (deepseek-v4.1-flash-1214, 1,255 tokens in / 1,086 out).
- Data: Stooq U.S. daily archive pulled 27 Dec 2026 (`/home/ubuntu/work/vr/us_daily/`).

---

## Reproducing this folder

| File | What it is |
| --- | --- |
| `pin_test.py` | close-to-strike pinning test on Stooq daily bars; writes `pin_test.json` |
| `pin_test2.py` | expiry-day range and \|open-to-close\| against Tue/Thu; writes `pin_test2.json` |
| `pin_test3.py` | Friday-vs-Friday control and triple witching contrast |
| `pin_test.json`, `pin_test2.json` | the measured statistics behind the table in section 5 |
| `pin_test.png` | the figure: distance to strike, range and \|open-to-close\| for third Fridays, other Fridays and Tue/Thu |
| `doctrine.md` | NotebookLM question 1 (21 references): the corpus has no GEX framework; what it does say about gamma sign and pinning |
| `doctrine2_answer.md` | NotebookLM question 2 (41 references): failure modes the reasoning resembles, and what the books say about inferring positioning from premium flow and open interest |
| `surplus_prompt.md` | the brief given to the Surplus model |
| `surplus_read.md` | Surplus `deepseek-v4.1-flash-1214` interpretive read |
| `community.json` | prior art: nine TradingView GEX scripts (four open source), the MQL5 article on the GEX formula, one MQL5 market listing |
| `provenance.json` | source metadata, data used, doctrine and model record |

The scripts read the Stooq U.S. daily files under `/home/ubuntu/work/vr/us_daily/data/daily/us/` (SPY, QQQ, IWM, DIA, AAPL); the bars themselves are not committed. No study record and no desk registration accompany this folder: the script's GEX feed cannot be rebuilt from accessible data, so there is no testable design to register.
