# Claims, quoted

Two posts, read 2026-12-28. Engagement figures are as returned by the X API at the time
of reading and move afterwards.

## Post one — @DEMOCRACIAVST, 27 Dec 2026

<https://x.com/DEMOCRACIAVST/status/2137187565832950090>

Japanese. 132 followers, 2,815 views, 45 bookmarks at the time of reading. One image
attached: XAUUSD 1H.

> 何回も言いますが、この形が一番強いです📝
>
> 狙い方は簡単です。
> SMAを2本出して、期間を200と20にするだけ。
>
> 2本がくっついた所から
> 同じ方向に動き出した時が、大きく取れるチャンスです。

Translation:

> I keep saying it, but this shape is the strongest.
>
> The way to play it is simple.
> Put out two SMAs and set the periods to 200 and 20.
>
> From the point where the two stick together,
> the moment they start moving in the same direction is the chance to take a big move.

The chart shows SMA200 in blue and SMA20 in orange, an ellipse drawn around the section
where the two averages converge near 4,375, and a purple arrow down labelled
約$124下落 — roughly a $124 fall.

**Supplies:** a state (the two averages glued together), a direction rule (both slopes
agree), a claimed consequence (a large move follows), and one worked example.

**Omits:** which bar to enter on, whether "stick together" means a distance, a duration
or a percentile, what invalidates the setup, where the stop and target go, and any
sample beyond the one charted move. The implicit claim — that convergence carries
information about the *size* of the next move — is never stated, which is why the study
tests it as a factorial rather than as a signal.

## Post two — @_zheergen, 28 Dec 2026

<https://x.com/_zheergen/status/2137427268100407668>

Chinese. 12.3k followers, 882 views at the time of reading. Two images: a chart with the
indicator drawn on it, and a feature list. Opening lines verbatim:

> 我去！国外卖 697 美元的 Squeeze Pro 指标，有人研究完它的交易逻辑后，直接写了 3 个免费的
> TradingView 脚本！
>
> 这个指标来自美国知名交易员 John Carter，专门研究市场在大幅波动前的压缩状态。

Translated summary:

> A $697 indicator sold abroad, *Squeeze Pro*, attributed to John Carter of Simpler
> Trading, has been reproduced free. Three Pine v5 scripts are published at
> `SailleshPawar/squeeze-pro-tradingview-versions`. Six features: volatility compression
> from Bollinger plus Keltner with three compression grades; a momentum histogram; an
> EMA 8/21/34 trend filter; a FIRE marker when compression releases with trend and
> momentum agreeing; ATR-based pullback guidance; a status panel. This is an independent
> reconstruction and may differ from the commercial algorithm.

**Supplies:** a named method, a public repository, a feature inventory, and — unusually
for this genre — an explicit statement that the reconstruction may not match the
commercial product.

**Omits:** a trade count, a period, a benchmark, costs, and any statement about whether
the rule makes money. The thread is a distribution claim, not a performance claim.

## What the repository actually contains

Cloned at read time and read line by line rather than taken from the thread:

- `insideKC(mult) => upperBB <= upperKC(mult) and lowerBB >= lowerKC(mult)`, with the
  multipliers **1.0 / 1.5 / 2.0** for high / mid / low compression. A *smaller*
  multiplier is a *tighter* channel, so 1.0 is the tightest squeeze — the opposite of
  what the grade labels suggest at a glance.
- Momentum as `ta.linreg(src - meanPrice, length, 0)`, the TTM histogram.
- `launchNow = level == 0 and level[1] > 0` — the release marker, fired on the bar the
  squeeze ends, with no requirement that momentum or trend agree.
- A rulebook that adds what the thread leaves out: enter near the mean, inside the 8/34
  zone, scale out at 2 and 3 ATR, skip "messy" setups.

So the second post's real content is a compression **state machine** with a release
event and a trend filter — not a strategy, and not the six-feature system the thread
lists, three of which (the panel, the pullback guidance, the graded colours) are display
rather than decision logic.

## Where the two claims meet

| | post one | post two |
| --- | --- | --- |
| what is compressed | separation of SMA20 and SMA200 | price inside Bollinger relative to Keltner |
| trigger | slopes start agreeing after convergence | compression ends |
| direction | both slopes | EMA 8/21/34 plus momentum histogram |
| exit | not stated | 2 and 3 ATR scale-out in the rulebook |
| sample | one chart | none |

They compress different quantities, so neither post tests the other, and neither asks for
both. That intersection — a trend-separation compression *and* a volatility compression,
released on the same bar, with a direction gate — is the specification measured in
[study.md](study.md), and it belongs to neither author.
