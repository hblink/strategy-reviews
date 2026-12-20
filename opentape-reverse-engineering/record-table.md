# OpenTape, measured numbers

Source: [opentape-nekt0.vercel.app](https://opentape-nekt0.vercel.app/), repository `nekt0/free-trading-apis`
at commit `fa9155f`, MIT. Reviewed 2026-12-20. There is no PineScript in the source; `pine/` holds our
transcription of the six JavaScript signal functions.

## Six bots on their bundled candles

1,095 days to 2026-12-19, $10,000, 10 bps fee, 5 bps slippage, 50% allocation, 8% close stop, 5% target
with a 75% trim, one long position at a time.

| Bot | Market | Net, costs included | Buy and hold | Max drawdown | Win / trades | Costs |
| --- | --- | --- | --- | --- | --- | --- |
| Meridian | BTC | +8.67% | +7.40% | 10.95% | 16 / 36 | $575 |
| Horizon | ETH | +10.56% | −29.23% | 7.66% | 6 / 8 | $127 |
| Nightweave | SOL | +6.88% | −26.96% | 7.30% | 6 / 9 | $139 |
| Orbit | BTC | +4.37% | +7.40% | 18.71% | 8 / 14 | $215 |
| Pulse | XRP | +22.22% | +28.16% | 15.38% | 9 / 16 | $276 |
| Vector | ETH | +11.96% | −29.23% | 9.38% | 17 / 39 | $623 |

Four of six beat holding their own market. Pulse does not, and Orbit does not; the ETH and SOL results are
mostly a statement about holding ETH and SOL.

## Pine port against the JavaScript backtester

The Meridian feature at the last XRP bar: JavaScript `−0.092832169018`, Pine `−0.09283216910056086`,
a difference of 8×10⁻¹¹. The broker runs:

| Bot | Pine total profit | JS total profit | Pine trades | JS trades |
| --- | --- | --- | --- | --- |
| Meridian BTC | $885.71 | $867.00 | 48 | 36 |
| Orbit BTC | $449.08 | $437.25 | 20 | 14 |
| Pulse XRP | $2,871.57 | $2,221.94 | 24 | 16 |

The profit gap is commission treatment. The trade-count gap is the broker booking the 75% partial exit as
a closed trade of its own; OpenTape keeps one position with a quantity-weighted exit price and counts a
win once. Signals agree; ledgers do not.

## Chart primitives, by the numbers

| Element | Size | Mapping | Accessibility |
| --- | --- | --- | --- |
| Candle chart | 640×260 viewBox | y = 215 − 192·(v−low)/(high−low), dx = 550/bars | `<title>` per candle, `aria-label` on the svg |
| Sparkline | 102×40, `preserveAspectRatio="none"` | y = 33 − 28·(p−low)/(high−low) | `aria-hidden`, value read from the tile text |
| Projection | width ≥ 260, height 234/285 | history 55% of the right edge, fan to the right | pointer plus ArrowLeft/ArrowRight, clamped tooltip |
| Equity | 340×80 | 71 − 64·(v−bottom)/(top−bottom) | `aria-label` naming low and high |
