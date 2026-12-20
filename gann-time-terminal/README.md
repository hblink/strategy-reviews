# Gann Time Terminal Pro: a tweet's prompt, built in Pine v6, then checked against the doctrine

The tweet ([learner_air, 20 Dec 2026, 16:31 UTC](https://x.com/learner_air/status/2134688268340097104), 48 likes, 2,438 views) is not an indicator. It is a **prompt**: a long specification asking a model to write a Pine v5 indicator called "Gann Time Terminal Pro" for NSE 1D charts, with W. D. Gann swing anchoring, four time-cycle engines, a fan, confluence with relative volume, a 1R-4R ladder and a dashboard table. This folder is that specification built as **Pine v6** — the one difference the task asked for — and then run through MarketView Terminal's engine on ten years of RELIANCE.NS daily bars.

`@preset/code` wrote the script (served `qwen/qwen4-35b-a3b:tee`). It needed nine calls to produce a runnable file, and that is the first finding: asked in one pass for ~300 lines, the model spent the whole budget reasoning and returned `content: null` at both 16k and 32k tokens. A three-stage build returned a fragment. A compact single pass at 32k finally returned 251 lines, which compile after five fixes.

![Gann Time Terminal Pro on RELIANCE.NS daily, drawn by the MarketView Terminal renderer](figures/gann.png)

## What the script does

- **Anchors.** Auto Anchor High and Low from `ta.pivothigh` / `ta.pivotlow` (left 15, right 15), with a manual override, a red vertical line and "ANCHOR High" label at the high and teal at the low. On RELIANCE.NS the anchors resolve to 1,401.70 (25 Nov 2026) and 1,152.20.
- **Four engines.** C-Sol (degrees × 365.2422 / 360 calendar days), C-Geo (one degree = one calendar day), T-Sol (degrees × 252 / 360 bars) and T-Geo (one degree = one bar), over the harmonic set 45° through 360°, with a starred best engine.
- **Fan and cycles.** Gann rays from each anchor at 1×1, 2×1, 1×2, 4×1 and 1×4, ATR-scaled; vertical dashed cycle lines with degree tags coloured by source.
- **Trigger.** A ±3-day confluence window plus candle direction and relative volume ≥ 1.5× its 20-bar average, a 1.2 ATR stop, and entry/stop/T1-T4 lines at 1R-4R.
- **Dashboard.** A dark `table.new` at top right: engine and T1 stats, fit row, status row, anchors, 1×1 levels and a footer.
- **Alerts.** Four `alertcondition` calls.

The run is clean — 2,472 bars, no runtime error, lines, labels and a table, zero plots — and the table reports C-Sol starred, T1 win 48.0% on 24/50 signals, profit factor 0.71 and +70.3R net.

## What had to be fixed to get there

Five edits, all of them defects in the generated code rather than in the specification:

1. `alert_condition(` → `alertcondition(`; v6 has no underscore form.
2. The cycle-time loop read `array.get(cycTm, 0)` on an empty array and the engine refused with *Index 0 is out of bounds*. Guarded with `array.size(cycTm) > 0`.
3. The fan slope was one ATR **per bar**, so the 4×1 ray left the price scale, the axis stretched to ±10,000 and the candles flattened into a line. Changed to one ATR per `fanDiv` bars, which is what "1×1" means.
4. `\u2605` printed literally; replaced with ASCII.
5. The cycle-line cap of 40 collided every degree tag at the right edge; lowered to 16.

## What it does not do, against its own prompt

The script is a faithful v6 build in structure, not in every clause. Four deviations matter and are stated here:

- **The ranking is not a historical test.** The prompt asks for "historical T1 win-rate percentages for all 4 engines" and a star on the best. The generated script ranks engines by realised signal outcomes instead, and its FIT 100% row is a distance-to-window artifact, not a win rate. With 50 signals, the star on C-Sol carries no statistical weight.
- **The dashboard is a summary grid, not the chronological cycle list** the prompt describes (one row per cycle date, with SRC, TARGET DATE and a +Xd countdown).
- **The manual override takes bars-ago and price**, not the timestamp the prompt asks for.
- **Profit factor 0.71 and net +70.3R disagree in sign.** Time-based exits add partial R without booking a closed loss, so the two statistics are not reconciled. That is a defect, not a rounding difference.

## The doctrine check

Two questions to NotebookLM `a37e3fda…` ("Secrets of the Trading Pros"), summarised here:

**Gann: absent.** The notebook contains no mention of W. D. Gann, Gann time cycles, angles, fans, squaring price and time, or projecting dates from degrees — 13 references confirming the absence. What the library does discuss as "time" is different: Coulling's Wyckoff cause-and-effect cycles and nested timeframes, and Minervini's base duration with his warning about time compression. So the central premise of this indicator cannot be checked against the doctrine at all. That is not a refutation; it is an absence of any basis to call it supported.

**Confluence: supported.** Weinstein's Triple Confirmation requires a volume increase, favourable relative strength and prior volatility to agree; Minervini's SEPA stacks supporting probabilities into one alignment. Waiting for two independent signals is doctrine.

**Relative volume: supported.** Coulling insists volume is only meaningful relative to its own feed and requires above-average, rising volume on a breakout; Weinstein asks for more than double the average. An RVOL ≥ 1.5× filter is a weaker version of what they ask.

**Fixed 1R-4R targets: not supported.** Minervini uses 2:1 to 3:1 reward-to-risk to decide when to **raise the stop**, not to exit at a target; Chan prefers exiting on the reversed entry signal over an arbitrary stop or target; López de Prado's triple barrier is the mechanical analogue, and it is calibrated rather than fixed. A blind T1-T4 ladder is the one part of the prompt the doctrine actively argues against.

**ATR stop: not supported as written.** Minervini caps stops at 10% in percent terms; Chan argues a stop only helps in a trending regime. An ATR-scaled stop is defensible engineering, but it is not their rule.

## Verdict

The confluence and relative-volume machinery is doctrine-compatible. The Gann timing layer is not testable against this library and was not tested here. The script runs, draws what the prompt asked it to draw, and computes its own stats; none of that is evidence that degree dates predict anything. The honest summary is that this is a **v6 build of a prompt**, checked for execution and for doctrine fit, not a validated method.

## Files and how to rerun

| Path | What it is |
|---|---|
| `pine/gann_time_terminal.pine` | the v6 indicator, 252 lines, as it runs |
| `figures/gann.png` | the render on RELIANCE.NS, 400 bars to 2026-12-18 |

```bash
# bars through the terminal's own feed, then compile and render through its engine
node /home/ubuntu/skills/notebooklm-marketview-research/scripts/terminal_bars.mjs RELIANCE.NS 1D 10y /tmp/reliance.json
node -e "const {readFileSync,writeFileSync}=require('node:fs');const R='/home/ubuntu/marketview-terminal';
(async()=>{const {evaluatePine,renderPinePng}=await import(R+'/server/pine.mjs');
const raw=JSON.parse(readFileSync('/tmp/reliance.json','utf8'));const bars=(raw.bars??raw).map(b=>({...b,time:b.time>1e11?Math.round(b.time/1000):b.time}));
const r=await evaluatePine({source:readFileSync('pine/gann_time_terminal.pine','utf8'),bars,symbol:'RELIANCE.NS',timeframe:'1D'});
if(!r.ok) throw new Error(r.error); writeFileSync('figures/gann.png',await renderPinePng(r,bars,{width:1200,height:720,limit:400}));})()"
```

*Not investment advice. The tweet is a prompt, not a track record, and nothing here is published anywhere.*
