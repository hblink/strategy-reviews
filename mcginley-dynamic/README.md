# McGinley Dynamic: page 2 of a Twitter card, ported to Pine, then checked against the doctrine

The tweet ([DaviddDotTech, 20 Dec 2026](https://x.com/DaviddDotTech/status/2134585851741151353)) is an eight-page card deck called "The 7 Best Indicators for Trading Bots". Page 2 specifies a **McGinley Dynamic** as the trend baseline, length 14, with a two-condition rule: price above the line and the line rising allows longs; price below and falling allows shorts; anything mixed means the bot does nothing. This folder holds the Pine v6 port of that page, a doctrine-compliant variant, and the measurement that says whether either reading survives contact with a real series.

`@preset/free-models` wrote both scripts (served `nvidia/nemotron-3.5-super-vl:free`, $0.00000, 43.6 s for the first). MarketView Terminal's own Pine engine compiled and ran them on 1,827 daily BTC-USD bars (2021-12-20 to 2026-12-20, last close 46,838.43), and a Python implementation of the same recursion matches the engine to 3.3 × 10⁻¹⁰ absolute.

## The rule, as printed, and what had to be decided

```
md = md[1] + (close - md[1]) / (0.6 * 14 * math.pow(close / md[1], 4))
longOK = close > md and md > md[1]
shortOK = close < md and md < md[1]
```

The card prints pseudo-code, not a compiling script. Three decisions were needed:

1. **Seeding.** `md[1]` is `na` on the first bar and the divisor explodes when `md[1]` is zero, so the recursion is `md := na(md[1]) or md[1] == 0 ? src : md[1] + (src - md[1]) / (0.6 * len * math.pow(src / md[1], 4))`. This is the only place the port departs from the printed line, and it departs only where the printed line is undefined.
2. **"Rising" means `md > md[1]`**, one bar, exactly as printed — not a slope over N bars. The doctrine variant below changes this deliberately.
3. **Colour by bias.** The script colours the line and the background by the three states. The terminal's renderer paints one colour per plot, so on the PNG the bias is carried by the triangles and the tint, not by a three-colour line. That is a renderer limit, not a Pine one; in TradingView the conditional colour works as written.

The port is [pine/mcginley_dynamic.pine](pine/mcginley_dynamic.pine). On the last bar the line sits at 46,569.16 against a close of 46,838.43, and the long-bias state is on.

![McGinley Dynamic 14 on BTC-USD daily, drawn by the MarketView Terminal renderer](figures/mcginley-btc.png)

## What the notebook actually says

The check ran against NotebookLM notebook `a37e3fda…` ("Secrets of the Trading Pros"), three narrow questions, 26, 22 and 15 references, answers cached in [doctrine/](doctrine/). The doctrine is Minervini's *Trade Like a Stock Market Wizard* with Weinstein's stage analysis behind it, plus Chan's *Quantitative Trading* for exits.

- **Wrong length.** Minervini's Trend Template is anchored on the **50-, 150- and 200-day** moving averages, with the 200-day required to be rising for at least one month (Ch. 5). Weinstein's primary filter is the **30-week** average. A 14-period average is shorter than the shortest average in the template and is not the book's baseline at all.
- **Wrong tool, or at least an unmentioned one.** The notebook does not contain the McGinley Dynamic anywhere. Asked directly whether a 14-period speed-adaptive average would satisfy the doctrine, the answer was no on both counts — length and construction.
- **Short averages do appear, but not as filters.** Minervini mentions Donchian's 5/20 crossover as an influence (Ch. 1), and the 20-day average as a *discretionary* post-breakout check that he sometimes sells on (Ch. 10). Neither is a mechanical baseline.
- **Whipsaw is named as the enemy.** Minervini calls trading a stock that is trying to bottom "the most dangerous time to trade", because it "whips back and forth violently" (Ch. 10); Stage 1 oscillates around the 200-day average with no trend.
- **Exits.** Minervini raises stops rather than setting targets — move the stop to breakeven when a stock rises by three times the risk (Ch. 13) — and treats a close below the 20-day as a judgement call, not a rule. Chan (Ch. 6-7) argues a stop only helps in a trending regime and prefers exiting on the reversed entry signal rather than an arbitrary stop price. Neither book contains a channel-break exit.

So the card's McGinley-14 rule is a defensible *implementation* of "trade with the trend" and not the doctrine's *definition* of it. The interesting question is not who is right but what each reading does on the same bars.

## The doctrine variant, and the defect it exposes

The variant ([pine/mcginley_doctrine.pine](pine/mcginley_doctrine.pine)) keeps the McGinley recursion but sets the length to **200**, requires the line to be rising over **21 bars** (the book's "at least one month"), and optionally requires the **close > SMA50 > SMA150 > SMA200** ordering with SMA200 rising. That is as close as a McGinley line can be made to the Trend Template.

![The doctrine variant: McGinley 200 plus the 50/150/200 stack](figures/mcginley-doctrine-btc.png)

It does not work, and the reason is arithmetic rather than doctrine. The divisor is `0.6 · len · (price/md)⁴`. At length 14 the line tracks price; at length 200 the divisor is fourteen times larger and the fourth power does the rest, so the line barely moves. Over the last 400 bars BTC traded between 43,018 and 96,929 while the McGinley-200 line stayed inside **29,330 to 34,324** — a frozen line that reports "below" for the entire range and never confirms anything. The formula printed on the card is tuned for short lengths; scaling it to a doctrinal length breaks it. The honest conclusion is that McGinley cannot be the doctrine's baseline at all, not that the doctrine is wrong.

## What the two readings do on the same bars

State changes (entries, exits and neutral transitions together) and the 21-day forward return after each change, from [scripts/measure.py](scripts/measure.py):

| McGinley length | State changes | Long share of bars | 21-day mean after change | Median | Positive share | n |
|---|---|---|---|---|---|---|
| 14 (the card) | 230 | 54.7% | +0.68% | −0.13% | 49.3% | 227 |
| 50 | 115 | 61.7% | +1.09% | +0.17% | 51.3% | 115 |
| 150 | 25 | 80.6% | −9.20% | −9.49% | 18.2% | 22 |
| 200 | 14 | 80.5% | −7.26% | −6.60% | 21.4% | 14 |

The 14-length baseline flips **230 times in five years**, roughly once a week, and the forward return after a flip is indistinguishable from zero (mean +0.68%, median −0.13%, coin-flip hit rate). That is the whipsaw the doctrine warns about, measured rather than asserted. Lengthening the line does not rescue it: at 150 and 200 the few flips it makes cluster at major tops, so the forward return after a flip is sharply negative and the sample is tiny.

Against the doctrine's own gate — close above a rising 200-day SMA — BTC qualified on 925 of 1,827 bars (50.6%), and on the full 50 > 150 > 200 stack on 386 bars (21.1%). The McGinley-14 long state was on for 999 bars, of which **637 (63.8%)** were inside the doctrine gate: the short baseline agrees with the doctrine about two-thirds of the time and spends the rest of its long time in places the doctrine would not touch.

## What this does not show

- **No strategy, no equity curve.** These are state-change statistics on one asset, not a backtest with fills and costs. No benchmark is quoted because no strategy return is claimed.
- **Overlapping windows.** 21-day forward returns after flips overlap, so the mean is not an independent sample and the n column is the count of flips, not of independent observations.
- **The tweet's numbers are the author's.** "155 trades, 47.1% win rate, profit factor 1.81" and "+7,207%" are claims about his live TradingView bots. Nothing here reproduces them, and the card says on every page that its charts are illustrations, not a backtest.
- **One market, one regime.** BTC-USD daily, 2021-2026. A baseline that looks like noise here may behave differently on an instrument with a slower trend.

## Files and how to rerun

| Path | What it is |
|---|---|
| `pine/mcginley_dynamic.pine` | the card's rule, Pine v6, written by `@preset/free-models` |
| `pine/mcginley_doctrine.pine` | the 200-length, 21-bar, 50/150/200-stack variant |
| `figures/*.png` | both scripts rendered by the terminal's own renderer |
| `doctrine/q1_baseline.json`, `q2_short_ma.json`, `q3_exit.json` | the notebook answers with their references |
| `scripts/measure.py` | recomputes `record.json`, every number in this README |
| `scripts/run_indicator.mjs` | compiles and renders an indicator through the engine |
| `scripts/write_pine.py` | the preset prompt that produced the first script |
| `source/transcription.md` | the full eight-page transcription the port was made from |
| `data/btc-usd-1d.json` | the 1,827 bars, so the numbers can be recomputed without a feed |

```bash
cd /home/ubuntu/skills/notebooklm-marketview-research
node scripts/terminal_bars.mjs BTC-USD 1D 5y /tmp/btc.json
cd /home/ubuntu/strategy-reviews/mcginley-dynamic
node scripts/run_indicator.mjs pine/mcginley_dynamic.pine /tmp/btc.json BTC-USD 1D figures/mcginley-btc.png
python3 scripts/measure.py
```

The Pine-vs-Python agreement was measured by dumping the engine's `points` for the `McGinley Dynamic` plot and differencing it against the Python recursion: max absolute difference 3.3 × 10⁻¹⁰ at length 14 and 7.3 × 10⁻⁹ at length 200, which is double-precision noise, not a smoothing difference.

*Not investment advice. Nothing here is published anywhere; this is a working note.*
