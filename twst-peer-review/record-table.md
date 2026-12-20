# TWST: the measured numbers

All figures in USD millions unless stated. Statements from SEC XBRL (FY2026 10-K filed 2026-11-16); prices as dated.

## Fiscal 2026 (year ended 2026-09-30)

| Line | FY2026 | FY2025 | Change |
|---|---|---|---|
| Revenue | 459.4 | 376.6 | +22.0% |
| Cost of revenues | 218.6 | 185.6 | +17.8% |
| Gross profit | 240.8 | 191.0 | +26.1% |
| Gross margin | 52.4% | 50.7% | +1.7pp |
| R&D | 71.8 | 80.3 | −10.5% |
| SG&A | 301.2 | 247.0 | +21.9% |
| Litigation settlement, net | 7.2 | 0.0 | — |
| Operating loss | −139.5 | −136.3 | wider by 3.2 |
| Gain on sale of business | 0.0 | 48.8 | — |
| Net loss | −130.2 | −77.7 | wider by 52.5; FY2025 clean ≈ −126.5 |
| Adjusted EBITDA | −35.9 | −46.9 | +11.0 |
| CFO | −41.4 | −47.6 | +6.2 |
| Capex | 47.6 | 28.0 | +19.6 |
| Free cash flow | −89.0 | −75.6 | −13.4 |
| Cash + short-term investments | 581.9 | 232.4 | +349.5 |
| Stockholders' equity | 888.0 | 473.0 | +415.0 |
| Diluted shares, weighted | 62.615 | 59.808 | +4.7% |
| Shares outstanding, cover | 68.179 | — | 10-K 2026-11-16 |

## Valuation

| Input | 2026-12-14 | 2026-12-18 |
|---|---|---|
| Close | 98.50 | 130.38 |
| Market cap | 6.72bn | 8.89bn |
| EV (market cap less net cash) | 6.14bn | 8.31bn |
| P/S, FY2026 revenue | 14.6x | 19.3x |
| P/S, FY2027 guidance midpoint 555m | 12.1x | 16.0x |
| P/B, equity 888.0m | 7.6x | 10.0x |
| P/E, LTM EPS −1.91 | n.m. | n.m. |
| FCF yield, FCF −89.0m | −1.32% | −1.00% |

Move over the four sessions: 98.34 → 130.38, +32.6%, volume 4.25m against a 20-day average of 2.34m.

## Peer set, priced 2026-12-14

| Ticker | Close | Market cap | P/S | P/B | Revenue growth FY | Net margin LTM | ROE LTM | Rule of 40 |
|---|---|---|---|---|---|---|---|---|
| TWST | 98.50 | 6.72bn | 14.6x | 7.6x | +22.0% | −28.3% | −14.7% | −6.3 |
| ILMN | 200.85 | 30.4bn | 7.0x | 9.7x | −0.7% | +19.6% | +27.0% | +18.9 |
| PACB | 1.31 | 0.4bn | 2.6x | n/a | +3.9% | −81.3% | n/a | −77.4 |
| TXG | 60.36 | 7.9bn | 12.4x | 9.4x | +5.2% | −10.8% | −8.0% | −5.6 |
| RGEN | 168.16 | 10.7bn | 14.1x | 5.1x | +16.4% | −1.5% | −0.6% | +14.9 |
| MRVI | 6.58 | 1.0bn | 4.8x | 5.0x | −28.3% | −30.8% | −33.5% | −59.1 |
| DNA | 6.41 | 0.4bn | 2.4x | 0.9x | −25.1% | −192.0% | −63.9% | −217.1 |
| CRSP | 39.81 | 3.9bn | 13.3x | 2.4x | n/a | −157.5% | −27.7% | −157.5 |
| NTLA | 9.25 | 1.3bn | 19.6x | 2.2x | +16.9% | −805.7% | −69.5% | −788.8 |
| **Median** | — | — | **9.7x** | **5.0x** | **+3.9%** | **−56.0%** | **−18.6%** | **−68.3** |

PACB's book equity is negative, so P/B and ROE are not meaningful. DNA, CRSP and NTLA carry margins worse than −100% because that is what a clinical-stage issuer with a small collaboration line and a large loss looks like; `peer_rank.py` now ranks them and notes the margin instead of excluding it (PR #2), so the net-margin rank and the Rule-of-40 column cover all eight peers. Net margin is LTM to the latest 10-Q — nine months to 30 September 2026 for the December filers — not the first quarter.

## Judgements

| Instrument | Result | Cost |
|---|---|---|
| `@preset/deeps` read | avoid; fair value $107–125 on 62.6m shares, $98–114 on the 68.2m cover count | $0.00097 |
| Five-lens panel (`free-fast`) | avoid 4, hold 1 (Munger 0.45) | $0.028 |
| Jev verdict | avoid at 0.71; absent datum 0.37 | tokens |
| Desk measure, vol_high, 5-day | −120.19 bps, t −2.47, CI [−301.99, +62.39], inconclusive | — |
