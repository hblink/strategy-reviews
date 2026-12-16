# Claims, in his words, and what each one measured

Source: @algojan, X post 2133185374495092767, 16 Dec 2026 13:00 UTC. English; no translation
needed. The thread is two tweets; the second is a bare RoboQuant link. There is no TradingView
link anywhere in the thread, the five replies, or his 22 most recent posts.

## C1 — the rule

> "When the EMA 11 is above the VWAP and a candle closes above the EMA, it buys. Below the VWAP
> with a close below, it sells. A close back through the EMA gets you out, and after one winner
> it's done for the day."

**Implemented:** EMA(11), anchored VWAP (anchor is an input), entry on the close through the EMA
filtered by EMA vs VWAP, exit on the close back through the EMA, one winning trade per day
enforced on the broker's own closed-trade profit.

**Result:** 213 trades on ES 5-minute bars over ten weeks, 27.2% win rate, profit factor 1.095,
−$820 after $5 per round trip. On SPY: 173 trades, 28.3%, PF 1.183, +$15.

## C2 — "396 trades"

> "I backtested it on RoboQuant on MES since 2023. 396 trades..."

**Tested:** trades per week the stated rule actually produces, measured from the engine's ledger.

**Result:** 21.2 trades/week on ES, 14.4 on SPY. Over the 2023-2026 span that implies roughly
4,300 trades, an order of magnitude more than 396. **Inconsistent with the stated rule** unless
his chart is slower than 5 minutes or he applies filters the post omits — which is the more
likely reading, and which means the post does not describe the thing he backtested.

## C3 — "56.6% win rate"

**Result:** 27.2% (ES), 28.3% (SPY). **Not reproduced.** The shape is expected: exiting on the
first close back through an 11-period EMA caps winners at a bar or two, so most trades lose
small and the profit factor, not the hit rate, carries the edge.

## C4 — "1.92 profit factor"

**Result:** 1.095 (ES), 1.183 (SPY). **Not reproduced.** The ES figure is barely above 1 and is
then wiped out by costs.

## C5 — "+$31,822"

**Result:** −$820 on ES over the ten weeks available. **Not testable on his window** — Yahoo's
5-minute history stops at 60 days and this LSE plan carries no intraday — so the claim is
neither confirmed nor refuted; only the sign on the available window is reported.

## C6 — "one of the best strategies out there"

**Result:** the gross edge is positive (+49.0 points, +$245 on MES economics) and the costs of
harvesting it are $1,065 over the same 213 trades. The strategy is a real but sub-cost signal on
this sample. Best of 24 settings: −$579. Zero of 24 ES settings profitable.

## C7 — what is *not* claimed

No statement about his own bot, his track record, or his RoboQuant parameters: the post does not
publish them, and the strategy measured here is the rule in the text, not the bot behind it.
