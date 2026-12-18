# Trading like a Pro, Nancy Pelosi Way

A research paper on copy-trading congressional disclosures, measured on the full record of one
household: 68 periodic transaction reports filed by Nancy Pelosi from 2014 to 2026, 216 transactions,
122 priced against daily bars and two benchmarks.

**The paper:** [paper.md](paper.md)

**Verdict:** the return the disclosure story advertises is the private-period return, earned between
execution and filing, and it is mostly growth exposure. The copyable return is inside the interval at
21 and 63 sessions and is +3.37% against the Nasdaq-100 at 126 sessions, with an interval that covers
zero. The sales beat the purchases over the same window, so the record carries no timing. The fund
built to copy her, NANC, matched the S&P 500 to three basis points a year with 22.0% volatility
against 15.5%, and the rival KRUZ fund trailed the market by 4.25 points a year.

| Horizon | Excess vs SPY | Excess vs QQQ |
| --- | --- | --- |
| Private period, execution to filing | +1.98% (CI −0.23 to +4.39) | +1.11% (CI −0.60 to +2.92) |
| Copyable, 21 sessions | +2.88% (CI −0.25 to +6.52) | +2.27% (CI −0.38 to +5.50) |
| Copyable, 63 sessions | +1.70% (CI −2.43 to +6.18) | +0.34% (CI −2.61 to +3.79) |
| Copyable, 126 sessions | +7.84% (CI +2.18 to +14.08) | +3.37% (CI −0.92 to +8.82) |
| Copy fund NANC, 2023-2026, a year | +0.03% | −6.49% |

## What is in this folder

| File | Contents |
| --- | --- |
| `paper.md` | The paper, with the three figures |
| `record.json` | Every number in the paper |
| `events.csv` | Per-transaction private and copyable returns with both benchmark excesses |
| `pelosi_trades.csv` | 216 transactions parsed from the 68 reports |
| `pelosi_filings.json` | The 85 Pelosi filings found in the House Clerk yearly indexes |
| `parse_ptr.py` | Report parser, layout text, no geometry assumptions |
| `fetch_prices.py` | Daily bar fetcher, with the FB to META and SQ to XYZ aliases |
| `analyze.py` | Study runner, writes `record.json` and `events.csv` |
| `make_figures.py` | Draws the figures |
| `make_lag_chart.mjs`, `pelosi-decay.png` | The lag and the decay in one picture, drawn with MarketView Terminal's raster renderer |
| `extract_repo.py`, `repo_extract.json` | The `@preset/free-fast` reading of `LuxAlgo/market-trackers` |
| `doctrine_congress.json` | The NotebookLM answer, including that none of the 20 sources covers Congress |
| `provenance.json` | Source commits, models, token counts, seeds |

## Reproduce

```
python3 parse_ptr.py        # House Clerk indexes and report PDFs -> pelosi_trades.csv
python3 fetch_prices.py     # London Strategic Edge daily bars -> prices/
python3 analyze.py          # -> record.json, events.csv
python3 make_figures.py     # -> the three PNGs
```

`parse_ptr.py` and `fetch_prices.py` need the network and, for prices, the London Strategic Edge key
in `LSE_API_KEY`. The bootstrap resamples filings, 4,000 iterations, seed 11.

## What the source repository does

`LuxAlgo/market-trackers` at commit `1ecfcca` ingests congressional disclosure feeds and runs one
backtest: entry at the first close on or after the filing date, exit at a fixed window, no benchmark
and no significance test. It anchors events on the filing date rather than the transaction date,
which is the correct choice for a copy strategy and is stated in its own code and tests. It ships no
price data, so the record here was rebuilt from the House Clerk.
