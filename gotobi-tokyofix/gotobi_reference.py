#!/usr/bin/env python3
"""Independent reference for the Gotobi / Tokyo-fix USDJPY short.

Recomputes the EA's rule in plain Python from the same H1 bars the Pine engine was
given, so the two ledgers can be compared trade by trade. No engine code is imported.

Rule (ForexLAB_TokyoFix_USDJPY.mq5 v1.10):
  * short only, one trade per Tokyo calendar day
  * Tokyo date from UTC+9; eligible day-of-month in {5,10,15,20,25,30} or last of month
  * Sat/Sun skipped without rescheduling
  * entry at the first tick of 00:55-01:10 UTC  -> close of the 00:00 UTC H1 bar
  * exit at the first tick at/after 02:00 UTC   -> close of the 01:00 UTC H1 bar
  * mandatory stop 15 pips above the entry price, live for the whole hour
  * optional enhancements: weekend shift to Friday, New-Year skip, SMA200 trend
    filter, ATR ceiling

Usage:
  python3 gotobi_reference.py --bars usdjpy_1h.csv --slice 20000 --mode faithful --json out.json
  python3 gotobi_reference.py --bars usdjpy_1h.csv --mode enhanced --grid
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

PIP = 0.01
SL_PIPS = 15.0
GOTOBI_DOMS = (5, 10, 15, 20, 25, 30)


@dataclass
class Config:
    shift_weekend: bool = False
    skip_new_year: bool = False
    trend_filter: bool = False
    atr_cap: float | None = None      # pips
    trend_len: int = 200
    atr_len: int = 24
    direction: str = "short"
    hold_bars: int = 1                # 1 = exit on the 01:00 bar close
    sl_pips: float = SL_PIPS
    costs_pips: float = 0.0           # round-trip cost charged per trade
    label: str = "faithful"


@dataclass
class Result:
    config: Config
    trades: list[dict] = field(default_factory=list)

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.trades)


def tokyo_calendar(ts: pd.Series) -> pd.DataFrame:
    """Tokyo date attributes for the *close* of each UTC bar."""
    tok = (ts + pd.Timedelta(hours=1) + pd.Timedelta(hours=9)).dt.tz_convert(None)
    dom = tok.dt.day
    nxt = (tok + pd.Timedelta(days=1)).dt.day
    out = pd.DataFrame(
        {
            "tokyo_date": tok.dt.normalize().dt.date,
            "dom": dom,
            "dow": tok.dt.day_of_week,           # Monday=0 ... Sunday=6
            "month": tok.dt.month,
            "last_of_month": nxt != dom + 1,
        }
    )
    return out


def gotobi_flags(cal: pd.DataFrame, cfg: Config) -> pd.Series:
    """Eligible Gotobi days, evaluated once per Tokyo date and mapped back to bars.

    The calendar has to advance by whole days, not by rows: an hourly frame shifts
    by hours, which is how a first version silently disabled the weekend rule.
    """
    days = (
        cal.drop_duplicates("tokyo_date")[["tokyo_date", "dom", "dow", "last_of_month"]]
        .reset_index(drop=True)
        .copy()
    )
    days["n1_dom"] = days["dom"].shift(-1)
    days["n1_last"] = days["last_of_month"].shift(-1).fillna(False)
    days["n2_dom"] = days["dom"].shift(-2)
    days["n2_last"] = days["last_of_month"].shift(-2).fillna(False)

    base = days["dom"].isin(GOTOBI_DOMS) | days["last_of_month"]
    on_weekday = base & ~days["dow"].isin([5, 6])
    if not cfg.shift_weekend:
        flag = on_weekday
    else:
        # A Gotobi day landing on Sat/Sun is traded on the Friday before it.
        weekend_ahead = (
            (days["n1_dom"].isin(GOTOBI_DOMS) | days["n1_last"])
            | (days["n2_dom"].isin(GOTOBI_DOMS) | days["n2_last"])
        )
        flag = on_weekday | ((days["dow"] == 4) & weekend_ahead)
    lookup = dict(zip(days["tokyo_date"], flag))
    return cal["tokyo_date"].map(lookup).fillna(False).astype(bool)


def run(bars: pd.DataFrame, cfg: Config) -> Result:
    df = bars.reset_index(drop=True).copy()
    df["hour"] = df["time"].dt.hour
    cal = tokyo_calendar(df["time"])
    df = pd.concat([df, cal], axis=1)

    df["gotobi"] = gotobi_flags(cal, cfg)
    if cfg.skip_new_year:
        new_year = (df["dom"] <= 3) | ((df["month"] == 12) & (df["dom"] == 31))
        df["gotobi"] &= ~new_year
    if cfg.trend_filter:
        df["gotobi"] &= df["close"] < df["close"].rolling(cfg.trend_len).mean()
    if cfg.atr_cap is not None:
        tr = pd.concat(
            [
                df["high"] - df["low"],
                (df["high"] - df["close"].shift()).abs(),
                (df["low"] - df["close"].shift()).abs(),
            ],
            axis=1,
        ).max(axis=1)
        atr = tr.rolling(cfg.atr_len).mean() / PIP
        df["gotobi"] &= atr.isna() | (atr <= cfg.atr_cap)

    n = len(df)
    high = df["high"].to_numpy()
    low = df["low"].to_numpy()
    open_ = df["open"].to_numpy()
    close = df["close"].to_numpy()
    epoch = pd.Timestamp("1970-01-01", tz="UTC")
    times = ((df["time"] - epoch) // pd.Timedelta(seconds=1)).to_numpy().astype("int64")
    days = df["tokyo_date"].to_numpy()
    doms = df["dom"].to_numpy()
    candidates = np.flatnonzero(((df["hour"] == 0) & df["gotobi"]).to_numpy())

    trades: list[dict] = []
    last_day = None
    for i in candidates:
        if last_day == days[i]:                # one trade per Tokyo day
            continue
        j = i + cfg.hold_bars
        if j >= n:
            break
        last_day = days[i]
        entry = float(close[i])
        sign = -1.0 if cfg.direction == "short" else 1.0
        stop = entry - sign * cfg.sl_pips * PIP

        exit_price = float(close[j])
        exit_reason = "time"
        # Walk the holding bars for a stop touch, worst case first.
        for k in range(i + 1, j + 1):
            touched = high[k] >= stop if sign < 0 else low[k] <= stop
            if touched:
                # A gap through the stop fills at the open, not at the stop price.
                gapped = open_[k] >= stop if sign < 0 else open_[k] <= stop
                exit_price = float(open_[k]) if gapped else stop
                exit_reason = "stop"
                j = k
                break

        gross_pips = sign * (exit_price - entry) / PIP
        trades.append(
            {
                "entry_time": int(times[i]),
                "exit_time": int(times[j]),
                "entry": round(entry, 3),
                "exit": round(exit_price, 3),
                "stop": round(stop, 3),
                "reason": exit_reason,
                "gross_pips": round(gross_pips, 4),
                "net_pips": round(gross_pips - cfg.costs_pips, 4),
                "tokyo_date": str(days[i]),
                "dom": int(doms[i]),
            }
        )
    return Result(cfg, trades)


def stats(pips: np.ndarray, label: str = "") -> dict:
    if len(pips) == 0:
        return {"label": label, "n": 0}
    wins = pips[pips > 0]
    losses = pips[pips < 0]
    mean = float(pips.mean())
    sd = float(pips.std(ddof=1)) if len(pips) > 1 else 0.0
    t = mean / (sd / math.sqrt(len(pips))) if sd else float("nan")
    return {
        "label": label,
        "n": int(len(pips)),
        "win_rate": round(float((pips > 0).mean()), 4),
        "mean_pips": round(mean, 4),
        "median_pips": round(float(np.median(pips)), 4),
        "sd_pips": round(sd, 4),
        "total_pips": round(float(pips.sum()), 2),
        "profit_factor": round(float(wins.sum() / -losses.sum()), 3) if len(losses) and losses.sum() else None,
        "t_stat": round(t, 3) if t == t else None,
        "max_dd_pips": round(float(np.max(np.maximum.accumulate(np.cumsum(pips)) - np.cumsum(pips))), 2),
    }


def bootstrap_ci(pips: np.ndarray, reps: int = 4000, seed: int = 7) -> list[float]:
    rng = np.random.default_rng(seed)
    means = rng.choice(pips, size=(reps, len(pips)), replace=True).mean(axis=1)
    return [round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4)]


def load(path: str, last_n: int | None) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["time"])
    if df["time"].dt.tz is None:
        df["time"] = df["time"].dt.tz_localize("UTC")
    else:
        df["time"] = df["time"].dt.tz_convert("UTC")
    df = df.sort_values("time").drop_duplicates("time").reset_index(drop=True)
    if last_n:
        df = df.iloc[-last_n:].reset_index(drop=True)
    return df


def split_report(trades: list[dict], cfg: Config) -> dict:
    df = pd.DataFrame(trades)
    if df.empty:
        return {"label": cfg.label, "n": 0}
    df["year"] = pd.to_datetime(df["entry_time"], unit="s", utc=True).dt.year
    is_mask = df["year"] <= 2023
    out = {"label": cfg.label, "config": cfg.__dict__.copy()}
    for name, mask in (("in_sample_2017_2023", is_mask), ("out_of_sample_2024_2026", ~is_mask), ("all", slice(None))):
        sub = df.loc[mask] if not isinstance(mask, slice) else df
        pips = sub["net_pips"].to_numpy()
        s = stats(pips, name)
        if s["n"] > 1:
            s["mean_ci95"] = bootstrap_ci(pips)
        out[name] = s
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--slice", type=int, default=0)
    ap.add_argument("--mode", default="faithful", choices=["faithful", "enhanced"])
    ap.add_argument("--costs", type=float, default=0.0)
    ap.add_argument("--direction", default="short", choices=["short", "long"])
    ap.add_argument("--json", default="")
    ap.add_argument("--grid", action="store_true")
    args = ap.parse_args()

    bars = load(args.bars, args.slice or None)

    if args.grid:
        variants = []
        for shift in (False, True):
            for ny in (False, True):
                for trend in (False, True):
                    for cap in (None, 60.0):
                        cfg = Config(shift, ny, trend, cap, costs_pips=args.costs,
                                     label=f"shift={int(shift)} ny={int(ny)} trend={int(trend)} atr={cap or 0:g}")
                        variants.append(split_report(run(bars, cfg).trades, cfg))
        for hold in (2, 3):
            cfg = Config(True, True, True, 60.0, hold_bars=hold, costs_pips=args.costs, label=f"enhanced hold={hold}h")
            variants.append(split_report(run(bars, cfg).trades, cfg))
        cfg = Config(costs_pips=args.costs, direction="long", label="faithful long (control)")
        variants.append(split_report(run(bars, cfg).trades, cfg))
        print(json.dumps({"bars": len(bars), "grid": variants}, indent=1))
        return

    cfg = Config(costs_pips=args.costs, direction=args.direction)
    if args.mode == "enhanced":
        cfg = Config(True, True, True, 60.0, costs_pips=args.costs, label="enhanced")
    res = run(bars, cfg)
    pips = np.array([t["net_pips"] for t in res.trades])
    report = {"label": cfg.label, "bars": len(bars), "stats": stats(pips, cfg.label), "trades": res.trades}
    print(json.dumps({k: report[k] for k in ("label", "bars", "stats")}, indent=1))
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(report, fh, indent=1)
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()
