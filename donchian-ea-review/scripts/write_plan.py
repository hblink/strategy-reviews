import json
plan = {
 "study": "donchian-ea",
 "title": "The Channel Breakout EA that only reads closed bars is the one whose break-even rule is not what the page says",
 "source": {
  "tool": "Channel Breakout EA (ChannelBreakoutEA.mq5) by alikantar (Bolot Aliev)",
  "page": "https://www.mql5.com/en/code/78886",
  "download": "https://www.mql5.com/en/code/download/78886.zip",
  "bytes": 7093, "lines": 153,
  "sha256": "7bd02db486543091b66632b24b182d5c03a3a193e765921d6df69b4605e23b0a",
  "published": "2026-12-01"
 },
 "claims_to_test": [
  "Signals are calculated once per bar on the closed bar, so Open prices only and Every tick give the same entries (page). Code reading: true by construction; the port reads only closed-bar values.",
  "Stop moves to break-even after the price closes +R in profit, R = the initial stop distance (page). Code reading: line 115 recomputes risk from the latest closed bar's ATR every bar, so the threshold drifts with volatility. Two modes measured.",
  "ATR trailing stop follows the bar close and only moves in the trade's favour (page). Code reading: true (MathMax/MathMin).",
  "Example: XAUUSD H1 Jan 2024 - Oct 2026, default inputs, 0.5% risk: 428 trades, PF 1.40, max DD 7.8% (page). Measured on GC=F (the exchange symbol for gold) 1H 2 years, the longest H1 window the feed carries; XAUUSD itself is not in the feed and H1 does not reach back to Jan 2024.",
  "Lots from risk percent of balance, rounded down to volume step, skipped if below minimum lot (page). Ported as risk-% of equity with no lot grid; noted in the fidelity ledger."
 ],
 "datasets": ["GC=F_1h 2y", "GC=F_1D 10y", "NQ=F_1h 2y", "SPY_1D 10y", "BTC-USD_1h 2y", "EURUSD=X_1h 2y"],
 "method": "port to Pine v6 strategy() in pine/channel-breakout.pine; run through the terminal's native broker (evaluatePine allowStrategy); cross-check the ledger with an independent Python model of the EA (scripts/crosscheck.py)",
 "doctrine": "notebook Secrets of the Trading Pros, three questions: breakouts, break-even/trailing, evidence standard",
 "deliverables": ["record.json", "record-table.md", "figures/fig1-gold-1h-port.png", "figures/fig2-equity-gold-1h.png", "figures/fig3-pf-by-market.png", "draft-article.md", "docs/promo/linkedin-article-donchian.md", "docs/promo/donchian-cover-*.png", "linkedin article + share post"]
}
json.dump(plan, open('plan.json','w'), indent=1)
print('plan written')
