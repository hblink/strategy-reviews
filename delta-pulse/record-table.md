# Delta Pulse, measured numbers

Source: [mql5.com/en/code/80923](https://www.mql5.com/en/code/80923), `delta_pulse.mq5`, 1,612 lines,
sha256 `e5a57f79ad2681bc732691e41f78a17dbc7b296faf3c2434dde2c6a26f3af6e3`. Port: `pine/delta-pulse.pine`,
Pine v6, estimate path only. All runs 2026-12-20.

## Signals in the Pine engine

| Symbol | Bars | Window | Zero-volume bars | Divergence | Thrust | Total | Mean score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GC=F 1h | 11,432 | 2024-12-20..2026-12-18 | 416 (3.6%) | 169 (95 buy, 74 sell) | 232 (127 up, 105 down) | 401 | 24.7 / 33.7 |
| GBPUSD 1h | 12,319 | 2024-12-19..2026-12-18 | 12,319 (100%) | 0 | 0 | 0 | — |

GBPUSD carries no tick volume on this feed, so `delta = tick volume x (2 x share - 1)` is identically
zero and the indicator has nothing to measure. That is a property of the feed, not of the script.

## Replay of the written trade plan

No costs, no spread, stop counted first when a bar touches both stop and target, thirds at 1R/2R/3R,
break-even after TP1, TP1 stop after TP2, 80-bar time stop.

| Symbol | Mode | Plans | Profit factor | Win rate | Mean R | Net R |
| --- | --- | --- | --- | --- | --- | --- |
| GC=F 1h | signals only | 371 | 1.13 | 52.0% | +0.062 | +23.2 |
| GC=F 1h | default gates | 261 | 1.45 | 57.1% | +0.193 | +50.4 |
| GBPUSD 1h | signals only | 0 | — | — | — | — |
| GBPUSD 1h | default gates | 0 | — | — | — | — |

The default gates are the author's own: H4 EMA50 trend filter and an ATR band of 0.6 to 2.8.

## Page claim against this replay

| Claim | Plans claimed | PF claimed | Plans here | PF here | Verdict |
| --- | --- | --- | --- | --- | --- |
| XAUUSD H1 | 181 | 1.40 | 261 (gated, GC=F) | 1.45 | in the same neighbourhood on a different gold series |
| GBPUSD H1 | 158 | 0.75 | 0 | — | untestable: zero volume on every bar |

## Port defect found by the cross-check

First Pine run: 405 signals. Replay: 401. The four extra sat at bars 7, 9, 13 and 21, all
divergences. `swLow` and `swHigh` were initialised `true` and only falsified inside the
`bar_index > 3 * n` guard, so warm-up bars produced swings that do not exist. Initialising both
`false` and setting them inside the guard brings the Pine count to 401, matching the replay
signal by signal.
