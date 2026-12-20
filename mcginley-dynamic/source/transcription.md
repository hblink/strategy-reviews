# The 7 Best Indicators for Trading Bots — transcription blocks

Source tweet: https://x.com/DaviddDotTech/status/2134585851741151353 (Sun 20 Dec 2026, 09:45 UTC; 639 likes, 81 reposts, 19 replies)
Source asset: an 8-page card deck, one image per page, 1613 × 2048 px each.
Transcribed from pixels by `@preset/code` (served `qwen/qwen4-35b-a3b:tee`, 8 calls, ≈ $0.0034). Text is verbatim, including the author's typos, which are marked `[sic]` and listed at the end. Nothing here is my analysis; the next stage turns these blocks into a PRD.

---

## Block 0 — cover page (page 1 of 8)

```
Bookmark this before you build your next bot

The 7 Best Indicators for Trading Bots
7 — live bots built this way

And how to turn each one into a rule a bot can trade. These are the roles every one of my
live bots is built from: one baseline, two confirmations, one volatility filter, one exit.
Each page has the code and the prompt.

[chart captions] Supertrend / McGinley baseline / Price
                 trend up, bot long | flat, bot waits | trend up, bot long
                 Illustration on sample candles

Stack index:
01  McGinley Dynamic      BASELINE. TREND         Above it, long only. Below it, short only
02  ATR                   STOP AND SIZE           Stop at 1.5x. Size the trade from it
03  ADX                   TREND STRENGTH          Under 25, no trade. Saves you the chop
04  Supertrend            CONFIRMATION. DIRECTION Must agree with the baseline
05  RSI                   CONFIRMATION. MOMENTUM  Above 50 confirms. Overbought is noise
06  Bollinger Band width  VOLATILITY FILTER       Trade when it's expanding. Sit out when it's not
07  Donchian Channel      EXIT                    The 20-bar low gets you out. Not your feelings

Rule: An indicator is only useful if it can be written as a rule and backtested.

Check yourself: Which role is each indicator on your chart playing? If two are doing the
same job, delete one.

Sources: Charts are illustrations of the indicator shape on sample candles, not a backtest.
Live results quoted are my own bots in TradingView, 2026.

Not financial advice · 1 / 8 · @DaviddDotTech
```

---

## Block 1 — McGinley Dynamic (page 2 of 8)

```
INDICATOR 1 OF 7 | BASELINE. TREND | Setting: length 14

McGinley Dynamic

A moving average that speeds up when price moves fast and slows down when it doesn't.
Fewer whipsaws than an EMA on the same length. The baseline in my McGinley trend bots.

[chart captions] EMA 14 / McGinley 14 / Price
                 price above, rising: long | below: short or flat
                 Illustration on sample candles

How a bot uses it
Two conditions, nothing else: price is above the line and the line is rising. Both true,
the bot is allowed to look for longs. Both false, shorts. Mixed, it does nothing.

That is the whole point of a baseline. It does not pick entries. It bans half the trades
before anything else runs.

Make it a rule
    md = md[1] + (close - md[1]) / (0.6 * 14 * math.pow(close / md[1], 4))
    longOK = close > md and md > md[1]
    shortOK = close < md and md < md[1]

What the data says
    SEI short bot, trades          155
    Win rate                       47.1%
    Profit factor                  1.81
    One trade, 11x, Dec 5          +125%

My McGinley trend bot on SEI: 155 trades, 47.1% win rate, profit factor 1.81. The baseline
is why it stays out of the chop that kills EMA crossovers.

Rule: The baseline doesn't find trades. It forbids the wrong half.

Try this on your next backtest
Ask the AI: Replace the EMA baseline with McGinley Dynamic 14, same rules. Report trade
count and profit factor for both.

Check yourself: Does your strategy have a baseline at all, or does it take longs and shorts
in the same hour?
```

---

## Block 2 — Average True Range (page 3 of 8)

```
INDICATOR 2 OF 7 | STOP AND SIZE | Setting: length 14, stop at 1.5x

Average True Range

How far the market moves in a normal candle. It does not tell you direction. It tells you
how far away the stop has to be so that normal noise doesn't hit it.

[chart captions] Price / Price minus 1.5 ATR / ATR 14
                 quiet: tight stop, bigger size | volatile: wide stop, smaller size
                 Illustration on sample candles

How a bot uses it
Stop = entry minus 1.5 x ATR. Same multiple on every trade, every coin. When the market
gets loud the stop widens on its own.

Then it sizes the trade from the stop. Risking 1% with a wide stop means a small position.
A tight stop means a bigger one. Risk stays at 1% either way. That is how one bot trades
BTC and SEI with the same code.

Make it a rule
    atr = ta.atr(14)
    stop = close - 1.5 * atr
    qty = (strategy.equity * 0.01) / (1.5 * atr)

What the data says
    Risk per trade, every bot       1%
    Stop distance                    1.5 ATR
    Trailing stops in my bots        0

A fixed-percent stop ignores the market. A 2% stop is nothing on a meme coin and a canyon
on BTC. ATR is the only stop that means the same thing on both.

No trailing stops. On a backtest they assume tick data the chart doesn't have. Attempt 1
showed +2,000,000% that way.

Rule: The market sets the stop. You set the risk.

Try this on your next backtest
Ask the AI: Replace every fixed-percent stop with 1.5 x ATR(14) and size each trade to risk
1% of equity. Re-run and report max drawdown before and after.

Check yourself: Is your stop a number you picked, or a number the market gave you?
```

---

## Block 3 — ADX (page 4 of 8)

```
INDICATOR 3 OF 7 | TREND STRENGTH | Setting: length 14, threshold 25

ADX

Measures how strongly price is trending, in either direction. It is the filter that keeps
a trend bot out of the sideways weeks where every signal is a loss.

[chart captions] Price / ADX 14 / 25
                 ADX under 25: bot sits out | over 25: signals allowed
                 Illustration on sample candles

How a bot uses it
One line: if ADX is under 25, do nothing. Baseline, confirmations, everything else can be
screaming buy. The bot waits.

Trend strategies lose money in ranges. Not sometimes. Always. ADX is how the bot knows it
is in one. The trades it skips are the ones you would have moved the stop on.

Make it a rule
    [diPlus, diMinus, adx] = ta.dmi(14, 14)
    trend0K = adx > 25          [sic]
    enterLong = long0K and trend0K and confirmLong    [sic]

What the data says
    ADX threshold                    25
    Trades a trend filter removes   the losers
    Trades it adds                   0

A filter never adds trades. It only removes them. So the test is simple: run with and
without. Trade count falls, profit factor should rise. If profit factor falls too, the
filter is wrong for that market.

Rule: A trend bot in a range is a donation. ADX is the no.

Try this on your next backtest
Ask the AI: Add a filter: no entries when ADX(14) is below 25. Report trade count, profit
factor and max drawdown with and without the filter.

Check yourself: How many of your losing trades last month happened in a sideways market?
ADX would have skipped them.
```

---

## Block 4 — Supertrend (page 5 of 8)

```
INDICATOR 4 OF 7 | CONFIRMATION. DIRECTION | Setting: ATR 10, multiplier 3

Supertrend

An ATR band that flips above or below price when the trend changes. It gives a clean yes
or no on direction. In an NNFX stack it is a confirmation, never the baseline.

[chart captions] Price / Supertrend 10, 3
                 shaded: Supertrend says up
                 Illustration on sample candles

How a bot uses it
The baseline says the trend is up. Supertrend has to agree. If the McGinley line is rising
but Supertrend is still above price, no trade. Two independent indicators agreeing is the
confirmation.

Supertrend on its own gets chopped to pieces in ranges. That is why it sits behind the
baseline and ADX, not in front of them.

Make it a rule
    [stLine, stDir] = ta.supertrend(3, 10)
    confirmLong  = stDir < 0   // price above the band
    confirmShort = stDir > 0

What the data says
    Indicators in my stack                 5
    That pick direction                    2
    That must agree before entry           all

Confirmation is not a second opinion from the same indicator. Two EMAs agree with each
other all day. Supertrend is built from ATR, the baseline from price speed. When those
two agree it means something.

Rule: Confirmation is a second indicator built differently, not a second setting.

Try this on your next backtest
Ask the AI: Add Supertrend(10, 3) as a confirmation that must agree with the baseline.
Report how many entries it removed and what happened to profit factor.

Check yourself: Do your indicators confirm each other, or are they three versions of the
same moving average?
```

---

## Block 5 — RSI, used properly (page 6 of 8)

```
INDICATOR 5 OF 7 | CONFIRMATION. MOMENTUM | Setting: length 14, midline 50

RSI, used properly

Everyone uses RSI to call tops and bottoms. Over 70, sell. Under 30, buy. In a trend that
is exactly backwards. A bot uses the 50 line, and nothing else.

[chart captions] Price / RSI 14 / 50
                 RSI above 50: longs confirmed | below 50: no longs
                 Illustration on sample candles

How a bot uses it
Above 50 confirms a long. Below 50 confirms a short. Overbought and oversold are not in
the code at all.

"Overbought" is what a strong trend looks like from the inside. A bot that sells at RSI 70
sells the best part of every move, then watches it go to 85. Momentum confirms. It doesn't
warn.

Make it a rule
    rsi = ta.rsi(close, 14)
    momLong  = rsi > 50
    momShort = rsi < 50
    // no 70 / 30 anywhere

What the data says
    Best bot win rate                         39.8%
    Best bot return                           +7,207%
    Trades it exited for being overbought     0

My best bot wins 39.8% of the time and is up 7,207%. It holds through overbought because
the big winners are the ones that stay overbought for weeks. Selling at 70 would have cut
every one of them.

Rule: RSI 70 isn't a top. It's a trend telling you it's working.

Try this on your next backtest
Ask the AI: Remove every overbought and oversold exit. Use RSI(14) above 50 as a long
confirmation only. Report average winner size before and after.

Check yourself: How many of your best trades did you close early because an oscillator
said overbought?
```

---

## Block 6 — Bollinger Band Width (page 7 of 8)

```
INDICATOR 6 OF 7 | VOLATILITY FILTER | Setting: 20, 2. Width vs its 20-bar average

Bollinger Band Width

Not the bands. The distance between them. When it is expanding the market is moving and a
trend bot can make money. When it is shrinking, nothing is happening and every entry is a
fee.

[chart captions] Price / Bollinger 20, 2 / Band width
                 width shrinking: bot sits out | width expanding: entries allowed
                 Illustration on sample candles

How a bot uses it
Trade only when band width is above its own 20-bar average. That is the whole filter.
Expanding volatility means the move has started.

The squeeze everyone talks about is real, but a bot does not try to predict which way it
breaks. It waits for the width to expand, then lets the baseline and confirmations say
which direction.

Make it a rule
    [mid, up, lo] = ta.bb(close, 20, 2)
    bbw = (up - lo) / mid
    vol0K = bbw > ta.sma(bbw, 20)    [sic]

What the data says
    Volatility filters per bot      1
    Entries during a squeeze        0
    Fees paid sitting out           0

Fees are 0.1% a side on every one of my backtests. A bot that trades 400 times a year in
a quiet market pays 80% of its account to the exchange and calls it bad luck. The
volatility filter is where most of that disappears.

Rule: If the market isn't moving, the best trade is no trade.

Try this on your next backtest
Ask the AI: Add a filter: only enter when Bollinger band width (20, 2) is above its 20-bar
average. Report total fees paid with and without it.

Check yourself: What did your strategy pay in fees last month during the weeks the market
went nowhere?
```

---

## Block 7 — Donchian Channel (page 8 of 8)

```
INDICATOR 7 OF 7 | EXIT | Setting: 20 bars

Donchian Channel

The highest high and lowest low of the last 20 bars. The oldest indicator on this list and
still the cleanest exit there is: long until price closes below the 20-bar low. No opinion
involved.

[chart captions] 20-bar high / 20-bar low: the ex / Price
                 close below the low: out | rides the trend until it breaks
                 Illustration on sample candles

How a bot uses it
Entry is the stack: baseline, ADX, two confirmations, volatility. Exit is one line: close
below the 20-bar low. That is it. The bot never takes profit because it feels like enough.

This is why my win rates are under 50% and the bots are still up thousands of percent. The
exit lets the winners run until the market says stop. Fixed take-profits cap the one trade
that pays for the other nine.

Make it a rule
    exitLong  = close < ta.lowest(low, 20)[1]
    exitShort = close > ta.highest(high, 20)[1]
    // plus the ATR stop from page 3

What the data says
    Live bot win rates                39.8 to 47.7%
    Best bot, 973 trades              PF 1.53
    Exits based on a feeling          0

Trendhoo: 973 trades, profit factor 1.53, up 7,207%. It has never once taken profit early.
It exits when the channel breaks, takes the next signal, and does that nine hundred times.

Rule: The entry gets you in. The exit makes the money.

Save this page
The stack: McGinley baseline, ADX over 25, Supertrend and RSI 50 agreeing, band width
expanding, ATR stop, Donchian exit. Ask the AI to build exactly that and show you the
trade count first.

Check yourself: Is your exit a rule, or a number you'd be happy with?
```

---

## Literal typos kept as printed

| Where | Printed | Likely intended |
|---|---|---|
| Block 3 code | `trend0K` | `trendOK` |
| Block 3 code | `long0K` | `longOK` |
| Block 6 code | `vol0K` | `volOK` |
| Block 7 data | `Trendhoo` | a bot name, possibly `TrendHoo` |
| Page 4 footer | `@DavidDotTech` | `@DaviddDotTech` (correct on the other seven pages) |
| Block 7 chart caption | `20-bar low: the ex` | truncated label, probably "the exit" |

## Figure-level notes for the PRD stage

- Page 1 is a cover and index; the seven indicator pages share one layout: header labels, title, one-paragraph description, chart with two or three captions, "How a bot uses it", "Make it a rule", "What the data says" (three metric rows with bar glyphs), a "Rule" callout, a red "Try this on your next backtest" prompt, and a footer.
- Every "code" block is pseudo-Pine (TradingView-flavoured): `ta.atr`, `ta.dmi`, `ta.supertrend`, `ta.rsi`, `ta.bb`, `ta.sma`, `ta.lowest`, `ta.highest`, `strategy.equity`. It is illustrative, not a compiling script.
- The performance numbers are the author's own claims about his live bots, not a backtest, and the deck says so on every page.
- Two of the seven cards (ATR, Donchian) are risk/exit mechanics rather than signals; the PRD should not treat "seven indicators" as seven signal sources.
