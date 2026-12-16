#!/usr/bin/env python3
"""Measure @PropQuantX's NQ 4-day Williams %R dip rule on daily bars.

    python3 nq_rule_check.py                 # fetch bars, measure, write the record
    python3 nq_rule_check.py --bars nq.csv    # reuse a cached bar file
    python3 nq_rule_check.py --no-figure      # skip the PNG

Bars come from the Yahoo chart endpoint, the upstream MarketView Terminal's chart
route reads; `nq-wr4-pine.png` is the same rule run through that terminal's own
Pine broker, so the ledger beside this record was produced by a second engine.

Outputs: record.json, trades.csv, nq-rule-equity.png (beside this script).
Inference uses marketview-research's `mvr.metrics` when it is importable —
circular block bootstrap, PSR/DSR — and says so when it is not.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SYMBOL = "NQ%3DF"          # Yahoo's front-month Nasdaq-100 future
NDX = "%5ENDX"             # cash index, for the data-source check
START = "2002-01-01"

ENTRY, EXIT, LEN, SMA, HOLD = -90.0, -20.0, 4, 200, 10


def fetch(symbol: str, start: str = START) -> pd.DataFrame:
    now, begin = int(time.time()), int(time.mktime(time.strptime(start, "%Y-%m-%d")))
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
           f"?period1={begin}&period2={now}&interval=1d&events=div%2Csplit")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    result = json.load(urllib.request.urlopen(req, timeout=60))["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    frame = pd.DataFrame({
        "date": [time.strftime("%Y-%m-%d", time.gmtime(t)) for t in result["timestamp"]],
        "high": quote["high"], "low": quote["low"], "close": quote["close"],
    }).dropna().reset_index(drop=True)
    return frame.iloc[:-1]        # today's session has not closed yet


def prepare(frame: pd.DataFrame, mode: str = "hl") -> pd.DataFrame:
    frame = frame.copy()
    frame["sma"] = frame["close"].rolling(SMA).mean()
    high = frame["high"] if mode == "hl" else frame["close"]
    low = frame["low"] if mode == "hl" else frame["close"]
    hh, ll = high.rolling(LEN).max(), low.rolling(LEN).min()
    frame["wr"] = (hh - frame["close"]) / (hh - ll) * -100.0
    frame["fwd5"] = frame["close"].shift(-5) / frame["close"] - 1.0
    frame["signal"] = (frame["wr"] < ENTRY) & (frame["close"] > frame["sma"])
    return frame


def trades(frame: pd.DataFrame, entry: float = ENTRY, exit_: float = EXIT,
           hold: int = HOLD) -> pd.DataFrame:
    """One position at a time, bought at the close of the signal bar."""
    cond = (frame["wr"] < entry) & (frame["close"] > frame["sma"])
    rows, i, n = [], 0, len(frame)
    while i < n:
        if cond.iloc[i]:
            hit = next((j for j in range(i + 1, min(i + hold, n - 1) + 1)
                        if frame["wr"].iloc[j] > exit_), None)
            j = hit if hit is not None else min(i + hold, n - 1)
            rows.append({
                "entry": i, "exit": j,
                "entry_date": frame["date"].iloc[i], "exit_date": frame["date"].iloc[j],
                "bars": j - i, "entry_close": frame["close"].iloc[i],
                "exit_close": frame["close"].iloc[j],
                "points": frame["close"].iloc[j] - frame["close"].iloc[i],
                "ret": frame["close"].iloc[j] / frame["close"].iloc[i] - 1.0,
                "wr_entry": frame["wr"].iloc[i],
                "reason": "signal" if hit is not None else "time",
            })
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(rows)


def in_market(frame: pd.DataFrame, table: pd.DataFrame) -> pd.Series:
    mask = np.zeros(len(frame), dtype=bool)
    for a, b in zip(table["entry"], table["exit"]):
        mask[a + 1:b + 1] = True          # bought at the entry close
    return pd.Series(frame["close"].pct_change().fillna(0.0).to_numpy() * mask)


def summarise(table: pd.DataFrame, frame: pd.DataFrame, label: str,
              window: pd.Series | None = None) -> dict:
    """PF is on points, the way a money profit factor is computed; Sharpe is on the
    in-market return series restricted to the window, zeros while flat included."""
    if table.empty:
        return {"label": label, "trades": 0}
    gains = table.loc[table.ret > 0, "points"].sum()
    losses = -table.loc[table.ret <= 0, "points"].sum()
    series = in_market(frame, table)
    if window is not None:
        series = series.where(window.to_numpy(), 0.0)
    return {
        "label": label,
        "trades": int(len(table)),
        "win_rate": round(float((table.ret > 0).mean()), 4),
        "profit_factor": round(float(gains / losses), 3) if losses > 0 else None,
        "mean_ret": round(float(table.ret.mean()), 5),
        "median_ret": round(float(table.ret.median()), 5),
        "total_points": round(float(table.points.sum()), 2),
        "avg_bars": round(float(table.bars.mean()), 2),
        "signal_exits": int((table.reason == "signal").sum()),
        "sharpe": round(float(series.mean() / series.std() * np.sqrt(252)), 3),
        "usd_at_20_per_point": round(float(table.points.sum() * 20), 2),
        "usd_at_2_per_point": round(float(table.points.sum() * 2), 2),
    }


def bootstrap_mean(values: np.ndarray, reps: int = 4000, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    draws = np.array([rng.choice(values, len(values)).mean() for _ in range(reps)])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"mean": float(values.mean()), "ci": [float(lo), float(hi)],
            "t": float(values.mean() / (values.std(ddof=1) / np.sqrt(len(values)))),
            "n": int(len(values)), "reps": reps, "seed": seed}


def figure(frame: pd.DataFrame, table: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    series = in_market(frame, table)
    equity = (1 + series).cumprod()
    drawdown = equity / equity.cummax() - 1
    index = pd.to_datetime(frame["date"])
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True,
                             gridspec_kw={"height_ratios": [2.2, 1]})
    axes[0].plot(index, equity, color="#1f6feb", lw=1.6, label="rule, 1x notional while in market")
    axes[0].plot(index, frame["close"] / frame["close"].iloc[0], color="#888", lw=1.1,
                 ls="--", label="buy & hold NQ")
    axes[0].axvline(pd.Timestamp("2018-01-01"), color="#c0392b", lw=1)
    axes[0].text(pd.Timestamp("2012-06-01"), equity.max() * 0.93, "in sample 2003-2017",
                 color="#c0392b", fontsize=9)
    axes[0].text(pd.Timestamp("2018-06-01"), equity.max() * 0.93, "out of sample 2018-2026",
                 color="#c0392b", fontsize=9)
    axes[0].set_ylabel("growth of 1.0")
    axes[0].legend(loc="upper left", fontsize=9)
    axes[0].set_title(f"NQ 4-day Williams %R dip rule — {len(table)} trades, "
                      f"{series.ne(0).mean()*100:.1f}% of bars in market", fontsize=12)
    axes[1].fill_between(index, drawdown * 100, 0, color="#c0392b", alpha=0.45)
    axes[1].set_ylabel("drawdown %")
    for axis in axes:
        axis.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bars", help="cached CSV with date,high,low,close")
    parser.add_argument("--symbol", default=SYMBOL)
    parser.add_argument("--mode", default="hl", choices=["hl", "close"])
    parser.add_argument("--no-figure", action="store_true")
    args = parser.parse_args()

    frame = pd.read_csv(args.bars) if args.bars else fetch(args.symbol)
    frame = prepare(frame, args.mode)
    table = trades(frame)
    table.to_csv(HERE / "trades.csv", index=False)

    record = {
        "subject": "@PropQuantX NQ 4-day Williams %R dip rule",
        "rule": {"entry": f"close > SMA{SMA} and Williams %R({LEN}) < {ENTRY}",
                 "exit": f"first close with %R > {EXIT}, else {HOLD} bars",
                 "sizing": "one position at a time, no stop, fills at the close"},
        "data": {"symbol": args.symbol, "interval": "1d", "bars": int(len(frame)),
                 "from": frame.date.iloc[0], "to": frame.date.iloc[-1],
                 "wr_mode": args.mode,
                 "sha256": hashlib.sha256(
                     frame.to_csv(index=False).encode()).hexdigest()[:16]},
        "windows": {},
    }
    for lo, hi, label in [(2003, 2017, "2003-2017"), (2018, 2026, "2018-2026"),
                          (2003, 2026, "2003-2026")]:
        years = frame.date.str[:4].astype(int)
        sub = table[(table.entry_date.str[:4].astype(int) >= lo)
                    & (table.entry_date.str[:4].astype(int) <= hi)]
        record["windows"][label] = summarise(sub, frame, label, years.between(lo, hi))

    record["per_trade"] = bootstrap_mean(table.ret.to_numpy())
    record["exposure"] = round(float(in_market(frame, table).ne(0).mean()), 4)
    record["benchmark"] = {
        "buy_hold_sharpe": round(float(frame.close.pct_change().mean()
                                      / frame.close.pct_change().std() * np.sqrt(252)), 3),
        "buy_hold_cagr": round(float((frame.close.iloc[-1] / frame.close.iloc[0])
                                   ** (252 / len(frame)) - 1), 4),
    }

    try:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "marketview-research"))
        from mvr import metrics
        flags = np.where(frame.signal.to_numpy(), 1.0, -1.0)
        valid = frame.fwd5.notna().to_numpy()
        ci = metrics.block_mean_diff_ci(frame.fwd5.to_numpy()[valid], flags[valid], block=21)
        record["conditional"] = {"point": ci["point"], "ci_low": ci["ci_low"],
                                  "ci_high": ci["ci_high"], "p_value": ci["p_value"],
                                  "n": ci["n"], "block": ci["block"], "reps": ci["reps"]}
        series = in_market(frame, table)
        record["significance"] = {k: metrics.significance(series, n_trials=n, freq=252)[k]
                                  for k in ("sharpe", "sharpe_t", "psr", "dsr",
                                            "benchmark_sharpe", "min_track_record_years")
                                  for n in (200,)}
        record["significance"]["dsr_at_2000_trials"] = metrics.significance(
            series, n_trials=2000, freq=252)["dsr"]
        record["max_drawdown"] = round(float(metrics.drawdown(
            (1 + series).cumprod()).min()), 4)
    except Exception as error:                      # noqa: BLE001
        record["conditional"] = {"error": f"desk metrics unavailable: {error}"}

    worst = table.loc[table.ret.idxmin()]
    record["tail"] = {"worst_trade": round(float(worst.ret), 4),
                      "worst_trade_dates": [worst.entry_date, worst.exit_date],
                      "longest_losing_streak": int(max(
                          (len(s) for s in "".join("1" if v else "0"
                                                   for v in (table.ret > 0)).split("1")), default=0))}
    excursions = [frame.low.iloc[a + 1:b + 1].min() / frame.close.iloc[a] - 1
                  for a, b in zip(table.entry, table.exit)]
    record["tail"]["worst_intratrade_excursion"] = round(float(min(excursions)), 4)
    record["tail"]["trades_3pct_underwater"] = int(sum(1 for x in excursions if x < -0.03))

    record["sensitivity"] = {}
    for entry in (-85, -90, -95):
        for hold in (5, 10, 15):
            variant = trades(frame, entry=entry, hold=hold)
            gains = variant.loc[variant.ret > 0, "ret"].sum()
            losses = -variant.loc[variant.ret <= 0, "ret"].sum()
            record["sensitivity"][f"entry {entry} hold {hold}"] = {
                "trades": int(len(variant)), "mean_ret": round(float(variant.ret.mean()), 5),
                "profit_factor": round(float(gains / losses), 3)}

    (HERE / "record.json").write_text(json.dumps(record, indent=2) + "\n")

    if not args.no_figure:
        figure(frame, table, HERE / "nq-rule-equity.png")

    print(f"{len(frame)} bars {frame.date.iloc[0]}..{frame.date.iloc[-1]}  "
          f"{len(table)} trades  exposure {record['exposure']*100:.1f}%")
    for label, row in record["windows"].items():
        print(f"  {label}: {row['trades']} trades  PF {row['profit_factor']}  "
              f"win {row['win_rate']*100:.1f}%  mean {row['mean_ret']*100:+.2f}%  "
              f"sharpe {row['sharpe']}")
    print(f"  per-trade {record['per_trade']['mean']*100:+.2f}% "
          f"CI [{record['per_trade']['ci'][0]*100:+.2f}, {record['per_trade']['ci'][1]*100:+.2f}] "
          f"t {record['per_trade']['t']:.2f}")
    if "point" in record.get("conditional", {}):
        print(f"  5-bar fwd on signal vs rest {record['conditional']['point']:+.1f} bps "
              f"CI [{record['conditional']['ci_low']:+.1f}, "
              f"{record['conditional']['ci_high']:+.1f}] "
              f"p {record['conditional']['p_value']:.4f}")
    print(f"  record.json, trades.csv, nq-rule-equity.png written to {HERE}")


if __name__ == "__main__":
    main()
