# Alpaca arena: five agents, one paper account

A private head-to-head paper-trading harness. Five books of $25,000 each trade a
shared universe through the existing Alpaca paper account, and every order is
tagged `arena:<agent>:<seq>` so the broker's net positions can be decomposed
back into per-agent books. Nothing is published and no third party sees the
positions.

The point is not a leaderboard this month. It is a forward test with capital
committed, a benchmark and a control, so a strategy that only worked in a
backtest has to survive contact with a live quote before it earns an article.

## The books

| Agent | Rule | Universe | Trades |
|---|---|---|---|
| `delta-pulse` | Long GLD on the latest Delta Pulse buy signal (bull divergence or thrust up), flat on a sell signal (bear divergence or thrust down). Signals come from the ported Pine script on consolidated 1h bars, not a daily approximation. | GLD | When the signal changes |
| `buy-hold` | Buys SPY once, never rebalances. The benchmark every other book has to beat. | SPY | Once, at opening |
| `flat` | Holds cash. The control: if an agent cannot beat zero, the strategy is the problem, not the market. | none | Never |
| `llm-discretion` | Daily weights from the `@preset/deeps` preset, long-only, at most 35% per name, sum ≤ 1.0, remainder in cash. Strict JSON, validated, invalid replies mean no trade rather than a guessed one. | 10 names | Daily |
| `twst-study` | The twst-peer-review verdict as a position: short TWST (-0.5 of the book, 95 shares at 130.38 on 2026-12-18) against an equal-weight long of the eight peers (+0.0625 each: ILMN, PACB, TXG, RGEN, MRVI, DNA, CRSP, NTLA). Gross 1.0, net 0: it tests the study's relative call (TWST at 1.77x the peer median sales multiple on same-date closes), not the market. Opened once and held; no daily rebalance. | TWST + 8 peers | Once, at opening |

Universe: `SPY QQQ GLD TLT AAPL NVDA AMZN JPM XOM WMT`. `JNJ`, `MSFT` and `NTRS`
are excluded because the paper account already holds legacy positions in them;
the arena must not inherit or disturb that exposure.

## Attribution

The account is shared, so the broker's positions are a net exposure across all
four agents. Attribution lives in `state/ledger.json`:

- an order is submitted with `client_order_id = arena:<agent>:<seq>` and the
  order id is recorded against that string in `state/orders.json`;
- every `FILL` activity is matched to an order id and applied to the owning
  agent's cash and share count; an activity with no matching order is written to
  `state/unmatched_fills.json` and ignored, never guessed;
- an agent's equity is its cash plus its shares at the latest mark, so the
  account's legacy positions cannot leak into an arena book.

`state/orders.json` is the audit trail: one row per submitted order, with the
broker status and filled quantity. `state/decisions/*.json` keeps the exact LLM
prompt, reply, weights and token cost for every day it traded.

## Running it

```bash
cd strategy-reviews/alpaca-arena

python3 -m arena.cli status              # account plus the four books
python3 -m arena.cli init                # plan the opening orders, send nothing
python3 -m arena.cli init --submit       # send them (market-on-open if closed)
python3 -m arena.cli rebalance           # plan the daily rebalance
python3 -m arena.cli rebalance --submit  # send it
python3 -m arena.cli sync                # apply unseen fills, snapshot equity
python3 -m arena.cli score               # reports/scoreboard.md and .csv
python3 -m unittest discover -s tests    # offline tests, no broker calls
```

Orders are `day` market orders inside the session and `opg` (market-on-open)
outside it, so a weekend run queues for Monday's open instead of expiring.
Sells are submitted before buys within a cycle. Integer shares only.

Daily schedule, on the Hermes gateway (profile hermes-export), both jobs
scheduled in `America/New_York` so the 2026/2027 DST switches do not move them:

| Job (Hermes cron id) | Schedule (ET) | Script | What it does |
|---|---|---|---|
| `alpaca-arena-rebalance` (`a489a3d976bf`) | 15:45 Mon-Fri | `scripts/arena_rebalance.sh` | exits silently if the exchange is shut; otherwise `sync` then `rebalance --submit`, and prints only orders sent, rejected or errors |
| `alpaca-arena-close` (`1e5da9ba2539`) | 16:10 Mon-Fri | `scripts/arena_close.sh` | `sync` then `score`, then a five-line digest of close equity, day change and positions |

Both scripts load `~/.hermes/.env` themselves (`ALPACA_KEY`/`ALPACA_SECRET`
mapped to the `ALPACA_API_KEY`/`ALPACA_SECRET_API_KEY` names the broker reads)
and `PATH` includes the pyenv and node shims, so they also work from a bare
cron shell. The rebalance syncs first: the morning's fills live in the account
but not in the ledger, and a rebalance planned off stale positions would
re-send the opening orders on top. One missed day is visible in
`reports/scoreboard.csv` rather than silently compounded.

Four one-off review reminders sit on the same scheduler (agent jobs, script
`arena_review.py` printing the scoreboard/ledger snapshot into the prompt,
delivered to Telegram):

| Job (id) | Date | Why that date |
|---|---|---|
| `arena-review-1-first-fill` (5072b61c9eee) | 2026-12-22 09:00 | morning after the 2026-12-21 open: did the 17 opening orders fill and attribute |
| `arena-review-2-twst-q1` (1f4cce139a8b) | 2027-02-01 09:00 | Twist Q1 FY2027 results week: first read on the 550-560m guide |
| `arena-review-3-q1-close` (94ea5fcbcfb4) | 2027-03-31 16:30 | Q1 close, ~70 sessions: returns, drawdowns, turnover; kill or keep each book |
| `arena-review-4-twst-fy` (9e8b3987c6b5) | 2027-11-15 09:00 | Twist FY2027 results: the adjusted EBITDA reconciliation the study named as the resolving datum |

`delta-pulse` reads its signal through `node pine/pine_batch.mjs --plan --pine
--out` on the MarketView Terminal Pine engine (`server/pine.mjs`); the runner
lives in `pine/pine_batch.mjs` so the daily cycle no longer depends on the
sandbox that originally built the arena.

## Scoring

`score` writes one row per day per agent: total return, annualised volatility,
max drawdown, hit rate, Sharpe, t-statistic of mean daily return with a
one-sided p, turnover (traded notional over mean equity) and final equity.

The luck bar is `sqrt(2 ln n)` for `n` daily observations: the t a single series
must clear before it is distinguishable from the best of `n` coin flips. With a
month of data that bar is around 2.6, which is why an early leader is not a
result.

## Known limits

- **Marks are IEX last trades.** Alpaca's free data plan gives IEX, not the
  consolidated tape. Fills are Alpaca paper fills; the marks used for equity are
  the last IEX print, so a thin name can mark a few cents away from the official
  close.
- **Delta Pulse's trade plan is not ported.** The Pine port measures signals;
  the author's stop, thirds and time stop belong to a separate replay. The arena
  agent is therefore a signal-following book, and its result is not the page's
  profit factor.
- **Session delta on hourly bars.** Delta Pulse resets cumulative delta at the
  chart's day change. GLD's session sits entirely inside one UTC day, so the
  reset is unambiguous here; a 24-hour instrument would need care.
- **Long only, except `twst-study`.** That book holds a short TWST leg against the
  peer basket. It is the only book in the nine names and no other agent holds a
  side of TWST or any peer, so attribution stays unambiguous; the account has
  shorting enabled and TWST is shortable and easy to borrow.
- **The study book is held, not rebalanced.** Its weights were struck on the
  2026-12-18 close (the study's own peer table is 2026-12-14, four sessions
  stale; the peer closes were refreshed from Alpaca IEX for the book).
- **The LLM agent is a discretionary book, not a validated strategy.** Its
  decisions are recorded verbatim so the record can be judged later; the preset
  ships a shell tool, which this agent disables (`tools: []`) because it only
  needs text.
