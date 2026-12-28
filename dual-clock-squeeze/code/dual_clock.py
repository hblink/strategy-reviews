"""Dual-clock squeeze: the reference measurement, standalone.

Reads a JSON bar file, builds the two clocks, and prints the 2x2 cell counts, the
interaction with its block-bootstrap interval, and the trade book. numpy and pandas
only, so the folder stands alone.

    python dual_clock.py bars.json --symbol GC=F --interval 1h --horizon 20

Bars are a list of {time, open, high, low, close} with `time` in epoch seconds, or a
{"bars": [...]} envelope around the same list.

The rule, stated once:

  clock one (trend separation)
      separation = |SMA(fast) - SMA(slow)| / ATR(atr_len)
      rank       = share of the trailing `sep_lookback` bars at or below today's value
      compressed = rank <= sep_pct
      release    = compressed at some point in the last `lookback_bars` and not now

  clock two (volatility)
      squeeze    = upper Bollinger <= upper Keltner and lower Bollinger >= lower Keltner
      release    = squeeze at some point in the last `lookback_bars` and not now

  direction
      both average slopes agree in sign, and (optionally) price sits on that side

  cells        both / trend only / volatility only / neither, every bar signed by its
               own direction so a cell mean is an edge per event, not long-only drift

  interaction  mean(both) - mean(trend) - mean(vol) + mean(neither)

Nothing is read before it is closed: a value at bar t uses bars <= t only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

CELLS = {"neither": 0, "trend_only": 1, "vol_only": 2, "both": 3}


def load_bars(path: Path) -> pd.DataFrame:
    raw = json.loads(Path(path).read_text())
    rows = raw["bars"] if isinstance(raw, dict) else raw
    frame = pd.DataFrame(rows)
    frame["time"] = pd.to_datetime(frame["time"], unit="s", utc=True)
    frame = frame.set_index("time").sort_index()
    keep = [c for c in ("open", "high", "low", "close", "volume") if c in frame.columns]
    return frame[keep].dropna(subset=["open", "high", "low", "close"])


def frame_for(bars: pd.DataFrame, *, ma_fast=20, ma_slow=200, atr_len=14,
              sep_lookback=250, sep_pct=0.20, bb_len=20, bb_mult=2.0, kc_mult=1.5,
              lookback_bars=5, require_price_side=True) -> pd.DataFrame:
    close, high, low = bars["close"], bars["high"], bars["low"]
    prev_close = close.shift(1)
    true_range = pd.concat([high - low, (high - prev_close).abs(),
                            (low - prev_close).abs()], axis=1).max(axis=1)
    atr = true_range.rolling(atr_len, min_periods=atr_len).mean()

    sma_fast = close.rolling(ma_fast, min_periods=ma_fast).mean()
    sma_slow = close.rolling(ma_slow, min_periods=ma_slow).mean()
    separation = (sma_fast - sma_slow).abs() / atr.where(atr > 0)
    sep_rank = separation.rolling(sep_lookback, min_periods=sep_lookback).apply(
        lambda w: float((w <= w[-1]).mean()), raw=True)

    basis = close.rolling(bb_len, min_periods=bb_len).mean()
    # population deviation, matching Pine's ta.stdev
    deviation = close.rolling(bb_len, min_periods=bb_len).std(ddof=0) * bb_mult
    range_ma = true_range.rolling(bb_len, min_periods=bb_len).mean()
    squeeze_on = (((basis + deviation) <= basis + range_ma * kc_mult)
                  & ((basis - deviation) >= basis - range_ma * kc_mult))

    slope_fast = sma_fast - sma_fast.shift(1)
    slope_slow = sma_slow - sma_slow.shift(1)
    direction = pd.Series(0, index=bars.index, dtype=int)
    direction[(slope_fast > 0) & (slope_slow > 0)] = 1
    direction[(slope_fast < 0) & (slope_slow < 0)] = -1
    if require_price_side:
        long_ok = (direction == 1) & (close > sma_fast) & (close > sma_slow)
        short_ok = (direction == -1) & (close < sma_fast) & (close < sma_slow)
        direction = direction.where(long_ok | short_ok, 0)

    compressed = (sep_rank <= sep_pct).fillna(False)
    recent_compression = compressed.rolling(lookback_bars, min_periods=1).max().astype(bool)
    squeeze_clean = squeeze_on.fillna(False)
    recent_squeeze = squeeze_clean.rolling(lookback_bars, min_periods=1).max().astype(bool)
    trend_release = recent_compression & ~compressed
    vol_release = recent_squeeze & ~squeeze_clean

    tradable = direction != 0
    both = trend_release & vol_release & tradable
    cells = pd.Series(CELLS["neither"], index=bars.index, dtype=int)
    cells[vol_release & tradable & ~both] = CELLS["vol_only"]
    cells[trend_release & tradable & ~both] = CELLS["trend_only"]
    cells[both] = CELLS["both"]
    undefined = sep_rank.isna() | squeeze_on.isna() | atr.isna()
    cells = cells.where(~undefined, -1)

    return pd.DataFrame({"close": close, "sma_fast": sma_fast, "sma_slow": sma_slow,
                         "separation": separation, "sep_rank": sep_rank,
                         "squeeze_on": squeeze_on, "trend_release": trend_release,
                         "vol_release": vol_release, "direction": direction,
                         "cells": cells})


def interaction(frame: pd.DataFrame, horizon: int) -> dict:
    """Cell means of the signed forward return, and the difference of differences."""
    forward = frame["close"].shift(-horizon) / frame["close"] - 1.0
    signed = (forward * frame["direction"]).where((frame["cells"] >= 0)
                                                  & (frame["direction"] != 0))
    means, counts = {}, {}
    for name, code in CELLS.items():
        col = signed.where(frame["cells"] == code)
        means[name] = float(col.mean()) if col.notna().any() else float("nan")
        counts[name] = int(col.notna().sum())
    value = means["both"] - means["trend_only"] - means["vol_only"] + means["neither"]
    return {"means_bps": {k: round(v * 1e4, 2) for k, v in means.items()},
            "counts": counts, "interaction_bps": round(value * 1e4, 2)}


def block_bootstrap(frame: pd.DataFrame, horizon: int, *, reps=4000, seed=7) -> tuple:
    """Circular block bootstrap over horizon-length blocks; the deciding interval."""
    forward = frame["close"].shift(-horizon) / frame["close"] - 1.0
    signed = (forward * frame["direction"]).where((frame["cells"] >= 0)
                                                  & (frame["direction"] != 0))
    codes = frame["cells"].to_numpy()
    values = signed.to_numpy(dtype=float)
    ok = ~np.isnan(values)
    values, codes = np.where(ok, values, 0.0), codes.copy()

    n, block = len(values), max(1, horizon)
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block))
    offsets = np.arange(block)
    draws = np.empty(reps)
    for r in range(reps):
        starts = rng.integers(0, n, n_blocks)[:, None]
        take = ((starts + offsets[None, :]) % n).ravel()[:n]
        v, c = values[take], codes[take]
        m = {}
        for name, code in CELLS.items():
            sel = c == code
            m[name] = v[sel].mean() if sel.any() else np.nan
        draws[r] = m["both"] - m["trend_only"] - m["vol_only"] + m["neither"]
    draws = draws[~np.isnan(draws)]
    return float(np.percentile(draws, 2.5) * 1e4), float(np.percentile(draws, 97.5) * 1e4)


def book(frame: pd.DataFrame, horizon: int, cost_bps: float = 2.0) -> dict:
    """Enter on the bar both clocks release and direction is non-zero; time exit."""
    entries = frame.index[(frame["cells"] == CELLS["both"]) & (frame["direction"] != 0)]
    trades, last_exit = [], None
    for ts in entries:
        if last_exit is not None and ts <= last_exit:
            continue                      # one position at a time
        i = frame.index.get_loc(ts)
        if i >= len(frame) - 1:
            break
        side = int(frame["direction"].iloc[i])
        j = min(i + horizon, len(frame) - 1)
        entry, exit_ = frame["close"].iloc[i], frame["close"].iloc[j]
        trades.append({"entry": str(ts), "exit": str(frame.index[j]), "side": side,
                       "gross_pct": round(side * (exit_ / entry - 1.0) * 100, 3)})
        last_exit = frame.index[j]
    equity = 1.0
    for t in trades:
        t["net_pct"] = round(t["gross_pct"] - 2 * cost_bps / 100, 3)
        equity *= 1 + t["net_pct"] / 100
    return {"trades": len(trades), "net_pct": round((equity - 1) * 100, 2),
            "ledger": trades}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("bars")
    ap.add_argument("--symbol", default="")
    ap.add_argument("--interval", default="1h")
    ap.add_argument("--horizon", type=int, default=20)
    ap.add_argument("--cost-bps", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    bars = load_bars(Path(args.bars))
    frame = frame_for(bars)
    stats = interaction(frame, args.horizon)
    lo, hi = block_bootstrap(frame, args.horizon)
    stats["interaction_ci"] = [round(lo, 2), round(hi, 2)]
    stats["book"] = book(frame, args.horizon, args.cost_bps)
    stats["bars"] = int(len(bars))
    stats["analysed"] = int((frame["cells"] >= 0).sum())
    stats["tape"] = f"{args.symbol} {args.interval}".strip()

    if args.json:
        print(json.dumps(stats, indent=2))
    else:
        print(f"{stats['tape']}: {stats['bars']} bars, {stats['analysed']} analysed")
        print("cells:", stats["counts"])
        print("cell means bps:", stats["means_bps"])
        print(f"interaction {stats['interaction_bps']:+.2f} bps "
              f"[{stats['interaction_ci'][0]:+.2f}, {stats['interaction_ci'][1]:+.2f}]")
        print(f"book: {stats['book']['trades']} trades, {stats['book']['net_pct']:+.2f}% net")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
