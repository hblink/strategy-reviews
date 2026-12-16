# Claims

Two sources make claims about this indicator: the X post that sent us to it, and the
author's own TradingView description. Both are quoted here with the date they were read,
because a script's page is edited in place and the post is a fixed artefact.

## The post

- Author: @FxTraderCourse, 80,606 followers
- URL: https://x.com/FxTraderCourse/status/2132834263716499624
- Posted: Tue Dec 15 13:44:49 +0000 2026
- Language: Japanese. Quoted below in the original, with our translation.
- Engagement when read: 375 likes, 20 reposts, 8 replies

> ちょっと面白いインジケーターを見つけた。
>
> その名前は
>
> Volume Order Blocks [BigBeluga]
>
> これって
> トレンド相場とレンジ相場の判断が苦手な人にはかなり使いやすいかもしれんのよ
>
> 画像にも書いといたけど
>
> ・緑のゾーン→買いが入りやすい
> ・紫のゾーン→売りが入りやすい
> ・緑の雲 → 上昇傾向
> ・紫の雲 → 下降傾向
> ・雲が厚くなる → トレンドの勢いが強まる
> ・雲が薄くなる → トレンドの勢いが弱まる
>
> さらに、反発が意識される価格帯まで自動で表示してくれる。
>
> 一目均衡表とゾーンの良いとこ取りやね！
>
> そして特に面白いのが、
> 上昇トレンド中に一度紫色になった雲が、再び緑色に切り替わるタイミング。
>
> 押し目買いを狙う際の判断材料として使えそうなんよね
>
> 設定方法とか詳しい使い方を知りたい人が多ければ、続きを公開するわ👍

Our translation (the report works from this, not from the Japanese):

> I found a rather interesting indicator.
>
> Its name is
>
> Volume Order Blocks [BigBeluga]
>
> For people who struggle to judge trending versus ranging markets, this might be quite easy to use.
>
> I wrote it in the image too, but
>
> - Green zone → buyers are likely to step in
> - Purple zone → sellers are likely to step in
> - Green cloud → uptrend
> - Purple cloud → downtrend
> - Thicker cloud → trend momentum strengthens
> - Thinner cloud → trend momentum weakens
>
> On top of that, it automatically shows the price bands where a rejection would be expected.
>
> It takes the best of Ichimoku and of zones!
>
> And the especially interesting part:
> during an uptrend, the timing when a cloud that once turned purple switches back to green.
>
> That looks usable as a decision input when hunting for a dip to buy.

Note what the post does not claim: no win rate, no trade count, no instrument, no timeframe,
no backtest. It is a description of a chart and a suggestion about how to read it.

## The script's own description

- URL: https://www.tradingview.com/script/5CpArShF-Volume-Order-Blocks-BigBeluga/
- Author: BigBeluga
- Published: Mar 21, 2025; open source, badge read 2026-12-16
- Licence: CC BY-NC-SA 4.0 (stated in the source header)

> **Volume Order Blocks [BigBeluga]** is a powerful indicator that identifies significant
> order blocks based on price structure, helping traders spot key supply and demand zones.
> The tool leverages EMA crossovers to determine the formation of bullish and bearish order
> blocks while visualizing their associated volume and relative strength.

> **Order Block Detection via EMA Crossovers:**
> * Plots bullish order blocks at recent lows when the short EMA crosses above the long EMA.
> * Plots bearish order blocks at recent highs when the short EMA crosses below the long EMA.
> * Uses customizable sensitivity through the "Sensitivity Detection" setting to fine-tune
>   block formation.

> **Order Block Removal Conditions:**
> * Bullish order blocks are removed when the price closes below the bottom of the block.
> * Bearish order blocks are removed when the price closes above the top of the block.
> * Helps maintain chart clarity by only displaying relevant and active levels.

> **Shadow Trend:** Shadow Trend dynamically visualizes trend strength and direction by
> adapting its color intensity based on price movement.

The description is accurate about the mechanism, and it makes no predictive claim: it says
what is drawn, not what follows. The post supplies the prediction ("buyers step in",
"usable for dip buying"); the author supplies the machinery. That split matters, because the
measurement below can only test the prediction.

## Claims as testable statements

| # | Claim (source) | Testable form | Where measured |
| --- | --- | --- | --- |
| C1 | Green cloud = uptrend, purple = downtrend (post) | Forward return after a bar with EMA5 above EMA18 exceeds the return after a bar with EMA5 below it | `measure_es.json` / `measure_spy.json`, `cloud` |
| C2 | Thicker cloud = stronger momentum (post) | Direction-aligned forward return rises with \|EMA18 − EMA5\| terciles | `thickness` |
| C3 | Green zones are where buyers step in (post) | A touched bullish zone survives 24 bars more often than a geometry-matched band with no EMA-cross condition | `zones` |
| C4 | A purple cloud turning green inside an uptrend is a dip-buy trigger (post) | Forward return after such a flip, filtered to price above its 200-bar mean, beats the unconditional return | `flip` |

C1–C4 are the post's claims. Nothing here tests the description's drawing claims, which the
source code settles directly: the code plots exactly what the description says, at
`sensitivity = 5`, with zones capped at 15 per side.
