# The claims, as published

Source: [@PropQuantX](https://x.com/PropQuantX/status/2133204046919909869), 16 Dec 2026
14:14:12 UTC. 31 likes, 1 retweet, 2 replies, 1,724 views, one image.

## The post

> "Everyone wants an NQ setup that still works in recent years, so here is the whole thing,
> nothing hidden
>
> - Buy at the close when 4-day Williams %R is below -90 and price is above the 200-day SMA
> - Sell at the first close where %R goes above -20, or after 10 trading days
> - No stop, no target, one trade at a time
>
> 2003 to 2017 (In sample): 121 trades, PF 2.61
> 2018 to 2026 (Out of sample): 66 trades, PF 2.88, 77.3% win rate, +$208,174
>
> No stop and it holds overnight, so MNQ is the realistic size
>
> If you want the code ready to run, its in the free Discord"

## The image

Title "Tech Bro", header "NQ · Daily · Mar 2003 – Dec 2026", subheader "Costs: net of $2.50/side
+ 1 tick slippage".

| Panel | Claim |
| --- | --- |
| Headline | Net P&L **$257,499**, max DD **−$29,005**, profit factor **2.82** |
| Statistics | Sharpe **0.61**, expectancy **$1,377.00**, win rate **75.9%**, total trades **187**, avg R:R **0.89 : 1**, Sortino **0.92**, avg loss **−$3,140.43**, avg win **$2,808.58**, win streak **17**, loss streak **3** |
| Caption | "In sample 2003-2017: 121 trades · PF 2.61", "Out of sample 2018-2026: 66 trades · PF 2.88" |
| Costs | commissions **$1,000.00** ($2.50/side), slippage **$2,000.00** (1 tick/fill) |
| Yearly profits | average **$10,729**, 75% green years, best **$56,465**, worst **−$15,845** |
| Equity | $0 → ~$257k, in-sample portion ends near $49k, so out-of-sample ≈ $208k — matching the post's figure |

## Claims that are checkable, and where they are checked

| Claim | Check | Where |
| --- | --- | --- |
| 66 trades, 2018–2026 | 66 measured | README, replication table |
| 77.3% win rate OOS | 78.8% measured | README |
| PF 2.88 OOS | 3.51 cost-free, 3.12 with costs | README, Pine parity |
| 121 trades, 2003–2017 | 125 measured | README |
| PF 2.61 in sample | 2.71 measured | README |
| +$208,174 OOS | $265,969 gross, $263k net at NQ $20/pt; **$26,597 at MNQ $2/pt** | README, verdict |
| "MNQ is the realistic size" | inconsistent with the $ headline by 8x | README, verdict |
| Sharpe 0.61 | 0.92 measured on the in-market series (different construction) | README |
| Max DD −$29,005 | −22.7% of in-market equity; −16.35% worst single excursion | README, risk |
| 187 total trades | 191 measured (125 + 66) | README |

## What the post does not claim, and this review does not assume

No forward test, no broker statement, no position sizing beyond "MNQ", no statement of how the
four parameters were chosen, no code in the post. The Discord link is not followed and no gated
material is used: everything here is measured from the five lines above.
