# Execution-assumption rerun

A daily/hourly OHLC sensitivity rerun of the `grid-ladder-risk` study, inspired by arXiv 2612.42444v1. It contrasts close-triggered fills with touch/limit and strict one-tick-through bar proxies. This is not an order-book/FIFO replication.

- [Feasibility report](feasibility_report.md) — results, assumptions and limits.
- [NotebookLM doctrine capture](notebook_grid_doctrine_capture.md) — five-source “Grid Trading Backtest” review, with post-measurement answer.
- [Runner](exec_study.py) and [`data/`](data/) — copied OHLC inputs for reproducibility.
- [`out/`](out/) — daily/hourly JSON records and comparison chart.

The doctrine capture is interpretive, not statistical proof of causation. The JSON preserves the Nemotron unavailability disclosure; no Nemotron analysis is claimed.

Run with Python, NumPy and pandas installed:

```bash
python3 grid-ladder-risk/execution-assumptions/exec_study.py 1d
python3 grid-ladder-risk/execution-assumptions/exec_study.py 1h
```
