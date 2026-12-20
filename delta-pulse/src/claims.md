# Claims on the source page, quoted

Page: https://www.mql5.com/en/code/80923, published 12 December 2026. File
`delta_pulse.mq5`, 74.71 KB, 1,612 lines, sha256 `e5a57f79…f3af6e3`.

## Measurement

> "Spot charts carry tick volume only. Where M1 history covers a chart bar, the tick volume of
> each M1 bar is signed by its direction (a flat minute is split by where it closed) and summed.
> Elsewhere the bar shape is used: buy volume = tick volume x (close - low) / (high - low)"

> "Delta here is an estimate of order flow, not exchange data"

> "A measured bar is never compared with an estimated bar"

## Rules

> "Divergence buy: a confirmed swing low (4 bars on each side) below the previous swing low, at
> most 60 bars apart, while the cumulative delta between the two swings rose. Both swings must
> use the same delta source."

> "The divergence fires when a bar closes above the high of the second swing bar within 3 bars.
> It is cancelled if price trades below the swing low first"

> "Delta thrust: bar delta at least 2.5 standard deviations of the previous 50 bars, close in the
> outer 25% of the bar, and a close beyond the high (low) of the previous 10 bars"

## Statistics

> "Measured on MetaQuotes demo history, no costs: XAUUSD H1 profit factor 1.40 over 181 plans. It
> was weak on GBPUSD H1: profit factor 0.75 over 158 plans."

> "Plans close in thirds at the three targets. If one bar touches both stop and target, the stop
> counts first."

## Repaint

> "Closed bars only, no repaint. A swing is known 4 bars after its low or high"

## What this study can and cannot test

The statistics are the load-bearing claim, and they rest on tick volume. The hourly feed this
study can reach carries **zero volume on every GBPUSD bar** and zero on 416 of 11,432 gold bars,
so the FX statistic cannot be recomputed here at all: delta is identically zero when volume is
zero, and the indicator has nothing to measure. The gold series available is GC=F futures, not
the XAUUSD spot series the page quotes. Both substitutions are stated wherever a number appears.
