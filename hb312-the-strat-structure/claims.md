# Article claims — verbatim, retrieved 2026-12-15

Source: https://www.tradingview.com/script/n4uM6e4o-Hardwaybets-3-1-2-The-Strat-Structure/
Title: "Hardwaybets 3-1-2 The Strat Structure", author hardwaybets, OPEN-SOURCE, Pine v6,
670 lines, sha256 e1b5df3d7b4600982c0d619b1700598413780e01e536d96e575163b8c0470df1.

## What it claims to be

> "This indicator draws a 3-1-2 structure on a price range that you choose. You type the
> high and the low of the range. The script boxes that range as the 3."

> "It does not give buy or sell signals, and it does not pick the range for you. It is a
> drawing and measuring tool for a structure that you define."

## The Strat numbering it borrows

> "In The Strat, a 1 is an inside bar, a 2 is a bar that takes out one side of the bar
> before it, and a 3 is an outside bar that takes out both sides. A 3 is a broadening
> formation: a range with a definite highest high and lowest low."

> "The 1 is the first swing high and the first swing low that print inside the 3 after the
> 3 is complete. It plays the part of an inside bar: price is contained inside the larger
> range."

> "The 2 is a break of the 1. From there the question is whether price goes on to take out
> that side of the 3 or turns back."

## The risk-reward claim

> "Long, in the upper 2 box: the entry is the break of the 1's high, the target is the top
> of the upper 2 box (the 3's high taken out), and the stop is below the 3's low or below
> the 1's low, whichever you choose."

> "These are distances between levels on the chart and nothing more. They are not a
> forecast, a probability or a recommendation, and they leave out commissions, slippage
> and position size."

## Its own limitations, quoted

> "The 3 is your choice. The script does not judge whether the range you typed is a good
> one, and a different range gives different boxes."

> "A swing is only known once the candle after it has printed, so the 1 box appears at
> least one candle after the later of its two swings."

> "When one candle takes out both sides of the 1, the script cannot see which side went
> first, so it uses that candle's close to decide which break stands, and that can change
> until the close."

> "There are no alerts in this version."

> "This is a charting tool for study. It makes no claim about results and is not investment
> advice. Structures on past candles say nothing about future ones."

## Code reading (source.pine, v3.2)

- `input.price(0.0, "Big 3 high")` / `input.price(0.0, "Big 3 low")` — the two levels are
  hand-typed; `inputsOK = hiP > 0 and loP > 0 and hiP != loP`, so nothing draws until they
  are filled. The tool is unusable as a screen: it annotates one range the user chose.
- `brkTicks = input.int(1, ...)` — a break of the 1 is ONE TICK past its edge by default.
- Stop default `stopMode = "Past the big 3"` with `stopT3 = 1` tick: the long's stop is the
  far side of the range, one tick below the bottom. On a range of height R and a break near
  the top, risk is close to R and reward is close to zero, so the printed R:R is about
  0.2-0.4:1 — far below the 1:1 floor Minervini states.
- `snapTicks = 20` — the typed level is moved to a candle's real high or low when it lands
  in empty space within 20 ticks, and `v2.6` moves the edge to a further candle until the
  first 1 is boxed. The "3" therefore is not exactly the number typed.
- The 1 expands only when BOTH sides are taken out past `brkTicks` and each has turned;
  `evDir` is reset on expansion, so a break marked before an expansion is forgotten.
- The cycle retires the structure when `high > b3Hi` or `low < b3Lo` and re-anchors; with
  `useOne` off the new range spans the new extreme and the old opposite extreme.

## Notable gap the article does not mention

The tool prints an R:R ratio but never a hit rate, and it states that the numbers are not a
probability. The study therefore asks the only question the arithmetic raises: is the
share of breaks that reach the range edge at least the break-even share that the printed
R:R requires? That is measurable, and the script deliberately does not measure it.

## Study facts (SPY daily 2016-12-15..2026-12-14, LSE v3 export, 2,512 bars)

- 820 ranges formed, 83 produced a 1, 121 breaks of the 1, 14 expansions.
- Target share 69.4% against a break-even share of 74.2% net of 2 bps.
- Mean net R per break +0.067, 95% block-bootstrap CI [-0.10, +0.28], n=121: inconclusive.
- Longs 75.8% (n=66) against 79.0% needed; shorts 61.8% (n=55) against 68.4% needed.
- Volume overlay (Coulling): breaks on >=1.5x the 20-bar median volume reach the edge 72.0%
  of the time (n=25, mean -0.087R); on lighter volume 68.8% (n=96, mean +0.107R). The
  doctrine's "volume confirms the breakout" is not visible in the barrier outcome.
- Book, one position at a time, 24% of days in the market: +37.1% total, Sharpe 0.44,
  max DD -20.7%, 101 trades. Buy and hold SPY: +208.6%, Sharpe 0.72, max DD -33.4%.
- PSR on per-event R 0.843; DSR with N=9 readings 0.242 (López de Prado's bar is 0.95).
- Every variant (anchor 10 / 20 / 40, stop past the 1, 10 bps break, no expansion, QQQ,
  IWM) is inconclusive; none separates from zero.
- Pine parity on identical bars (LSE export dumped to JSON): 152 closed trades, +20.3%,
  max DD -23.5%, win 44.7%, PF 1.25; on the 74 entries both engines take, the entry price
  agrees to the cent and the side agrees in 98.6% of cases; the trade counts differ because
  the design skips signals while a position is open and the Pine broker can queue fills.