#!/usr/bin/env python3
"""Does Stochastic RSI carry information inside a range, and only there?

The indicator is Chande & Kroll's (1994): StochRSI = (RSI - min RSI(n)) / (max RSI(n) - min RSI(n)),
smoothed to %K and %D and read at 20/80. Four entry definitions are tested, because "use StochRSI
for range trading" does not name one:

  cross     %K crosses %D while oversold/overbought          (the common TradingView reading)
  level     %K crosses back through 20 / 80                  (the level reading)
  band      in range AND close at the Donchian edge          (range confluence)
  trend     %K/%D cross with price above/below a 200-bar SMA (StockCharts' trend-confirmed usage)

Range is defined before any signal is counted, with no future data: ADX(14) below a threshold and
the Donchian(96) width below its own trailing 40th percentile. Outcomes are measured from the next
bar's open, in pips, with a 15-pip stop and target and a 12-bar horizon; the stop is assumed hit
first when a bar touches both, which is the conservative assumption.

Usage: python3 stochrsi_study.py --out record.json --chart stochrsi-chart.png
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

PIP = {"USDJPY": 0.01, "EURUSD": 0.0001}
DATA = Path(__file__).parent / "data"
VARIANTS = ("cross", "cross_all", "level", "band", "trend", "trend_doc")


# ---------------------------------------------------------------- indicators


def rsi_wilder(close: pd.Series, n: int = 14) -> pd.Series:
    delta = close.diff()
    up = delta.clip(lower=0.0)
    down = (-delta).clip(lower=0.0)
    au = up.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    ad = down.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = au / ad.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(50.0)


def stoch_rsi(rsi: pd.Series, n: int, k_smooth: int, d_smooth: int) -> tuple[pd.Series, pd.Series]:
    lo = rsi.rolling(n).min()
    hi = rsi.rolling(n).max()
    raw = ((rsi - lo) / (hi - lo).replace(0, np.nan) * 100).clip(0, 100)
    k = raw.rolling(k_smooth).mean()
    d = k.rolling(d_smooth).mean()
    return k, d


def adx_wilder(df: pd.DataFrame, n: int = 14) -> pd.Series:
    high, low, close = df["high"], df["low"], df["close"]
    up = high.diff()
    down = -low.diff()
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    pdi = 100 * pd.Series(plus_dm, index=df.index).ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / atr
    mdi = 100 * pd.Series(minus_dm, index=df.index).ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / atr
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def build(df: pd.DataFrame, p: dict) -> pd.DataFrame:
    d = df.copy()
    d["rsi"] = rsi_wilder(d["close"], p["rsi_len"])
    d["k"], d["d"] = stoch_rsi(d["rsi"], p["stoch_len"], p["k_smooth"], p["d_smooth"])
    d["adx"] = adx_wilder(d, p["adx_len"])
    width = (d["high"].rolling(p["donch_len"]).max() - d["low"].rolling(p["donch_len"]).min()) / d["close"]
    d["width_pct"] = width.rolling(p["width_lookback"]).rank(pct=True)
    d["in_range"] = (d["adx"] < p["adx_max"]) & (d["width_pct"] <= p["width_pct_max"])
    d["in_trend"] = d["adx"] >= p["trend_adx_min"]
    d["hh"] = d["high"].rolling(p["donch_len"]).max()
    d["ll"] = d["low"].rolling(p["donch_len"]).min()
    d["sma200"] = d["close"].rolling(200).mean()
    # ChartSchool's confirmation, on hourly bars: 10-day against 60-day mean.
    d["sma10d"] = d["close"].rolling(240).mean()
    d["sma60d"] = d["close"].rolling(1440).mean()
    return d


def signals(d: pd.DataFrame, p: dict, variant: str) -> tuple[pd.Series, pd.Series]:
    k, dd = d["k"], d["d"]
    cross_up = (k > dd) & (k.shift(1) <= dd.shift(1))
    cross_dn = (k < dd) & (k.shift(1) >= dd.shift(1))
    os_, ob_ = p["os_level"], p["ob_level"]

    if variant == "cross":
        long_ = cross_up & (k.shift(1) < os_) & d["in_range"]
        short_ = cross_dn & (k.shift(1) > ob_) & d["in_range"]
    elif variant == "cross_all":
        long_ = cross_up & (k.shift(1) < os_)
        short_ = cross_dn & (k.shift(1) > ob_)
    elif variant == "level":
        long_ = (k > os_) & (k.shift(1) <= os_) & d["in_range"]
        short_ = (k < ob_) & (k.shift(1) >= ob_) & d["in_range"]
    elif variant == "band":
        pos = (d["close"] - d["ll"]) / (d["hh"] - d["ll"]).replace(0, np.nan)
        long_ = d["in_range"] & (pos <= 0.10) & (k > os_) & (k.shift(1) <= os_)
        short_ = d["in_range"] & (pos >= 0.90) & (k < ob_) & (k.shift(1) >= ob_)
    elif variant == "trend":
        long_ = cross_up & (k.shift(1) < os_) & (d["close"] > d["sma200"])
        short_ = cross_dn & (k.shift(1) > ob_) & (d["close"] < d["sma200"])
    elif variant == "trend_doc":
        # StockCharts: oversold only when the 10-day mean is above the 60-day mean, overbought only below.
        up, dn = d["sma10d"] > d["sma60d"], d["sma10d"] < d["sma60d"]
        long_ = cross_up & (k.shift(1) < os_) & up
        short_ = cross_dn & (k.shift(1) > ob_) & dn
    else:  # pragma: no cover
        raise ValueError(variant)
    return long_.fillna(False), short_.fillna(False)


# ---------------------------------------------------------------- statistics


def boot_ci(x: np.ndarray, block: int = 24, iters: int = 4000, seed: int = 7) -> tuple[float, float]:
    if len(x) < 20:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    n = len(x)
    n_blocks = math.ceil(n / block)
    means = np.empty(iters)
    for i in range(iters):
        starts = rng.integers(0, n, n_blocks)
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
        means[i] = x[idx].mean()
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def describe(x: np.ndarray, boot: bool = True) -> dict:
    if len(x) == 0:
        return {"n": 0}
    sd = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
    t = float(np.mean(x) / (sd / math.sqrt(len(x)))) if sd > 0 else float("nan")
    lo, hi = boot_ci(x) if boot else (float("nan"), float("nan"))
    pos, neg = x[x > 0].sum(), x[x < 0].sum()
    return {
        "n": int(len(x)),
        "mean_pips": round(float(np.mean(x)), 3),
        "median_pips": round(float(np.median(x)), 3),
        "sd_pips": round(sd, 3),
        "t": round(t, 2),
        "ci95": [round(lo, 3), round(hi, 3)],
        "hit_rate": round(float(np.mean(x > 0)), 3),
        "profit_factor": round(float(pos / abs(neg)), 3) if neg < 0 else None,
    }


# ---------------------------------------------------------------- outcomes


def outcomes(d: pd.DataFrame, long_: pd.Series, short_: pd.Series, pip: float,
             horizon: int, stop: float, target: float) -> pd.DataFrame:
    o, h, lo, c = d["open"].to_numpy(), d["high"].to_numpy(), d["low"].to_numpy(), d["close"].to_numpy()
    n = len(d)
    rows = []
    for i in np.flatnonzero((long_ | short_).to_numpy()):
        side = 1 if long_.iloc[i] else -1
        if i + 1 >= n:
            continue
        entry = o[i + 1]
        end = min(i + horizon, n - 1)
        out, kind = (c[end] - entry) * side / pip, "horizon"
        for j in range(i + 1, end + 1):
            hit_stop = (lo[j] <= entry - stop * pip) if side == 1 else (h[j] >= entry + stop * pip)
            hit_tgt = (h[j] >= entry + target * pip) if side == 1 else (lo[j] <= entry - target * pip)
            if hit_stop:  # conservative: the stop wins a bar that touches both
                out, kind = -stop, "stop"
                break
            if hit_tgt:
                out, kind = target, "target"
                break
        rows.append(
            {
                "time": d.index[i],
                "side": "long" if side == 1 else "short",
                "k": round(float(d["k"].iloc[i]), 1),
                "adx": round(float(d["adx"].iloc[i]), 1),
                "in_range": bool(d["in_range"].iloc[i]),
                "in_trend": bool(d["in_trend"].iloc[i]),
                "pips": round(float(out), 2),
                "exit": kind,
            }
        )
    return pd.DataFrame(rows)


def regime_baseline(d: pd.DataFrame, pip: float, horizon: int) -> dict:
    fwd = (d["close"].shift(-horizon) - d["open"].shift(-1)) / pip
    return {
        "range": describe(fwd[d["in_range"]].dropna().to_numpy(), boot=False),
        "trend": describe(fwd[d["in_trend"]].dropna().to_numpy(), boot=False),
        "all": describe(fwd.dropna().to_numpy(), boot=False),
    }


def evaluate(d: pd.DataFrame, p: dict, variant: str, pip: float, horizon: int,
             stop: float, target: float, boot: bool = True) -> dict:
    long_, short_ = signals(d, p, variant)
    sig = outcomes(d, long_, short_, pip, horizon, stop, target)
    if sig.empty:
        empty = {"n": 0}
        return {"variant": variant, "n": 0, "pooled": empty,
                "by_regime": {"range": empty, "trend": empty},
                "long": empty, "short": empty, "exits": {}}
    res = {
        "variant": variant,
        "n": int(len(sig)),
        "pooled": describe(sig["pips"].to_numpy(), boot),
        "by_regime": {
            "range": describe(sig.loc[sig["in_range"], "pips"].to_numpy(), boot),
            "trend": describe(sig.loc[sig["in_trend"], "pips"].to_numpy(), boot),
        },
        "long": describe(sig.loc[sig["side"] == "long", "pips"].to_numpy(), boot),
        "short": describe(sig.loc[sig["side"] == "short", "pips"].to_numpy(), boot),
        "exits": sig["exit"].value_counts().to_dict() if len(sig) else {},
    }
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="record.json")
    ap.add_argument("--chart", default="stochrsi-chart.png")
    ap.add_argument("--horizon", type=int, default=12)
    ap.add_argument("--stop", type=float, default=15.0)
    ap.add_argument("--target", type=float, default=15.0)
    args = ap.parse_args()

    p = {
        "rsi_len": 14, "stoch_len": 14, "k_smooth": 3, "d_smooth": 3,
        "os_level": 20, "ob_level": 80,
        "adx_len": 14, "adx_max": 20, "trend_adx_min": 25,
        "donch_len": 96, "width_lookback": 2000, "width_pct_max": 0.40,
    }

    record = {
        "study": "Stochastic RSI for range trading",
        "formula": "StochRSI = (RSI - min RSI(n)) / (max RSI(n) - min RSI(n)), %K and %D smoothed",
        "params": p,
        "execution": {"entry": "next bar open", "horizon_bars": args.horizon,
                      "stop_pips": args.stop, "target_pips": args.target,
                      "costs": "none: this record measures signal information, not net profitability"},
        "instruments": {},
    }

    frames, sigs = {}, {}
    for symbol in ("USDJPY", "EURUSD"):
        df = pd.read_csv(DATA / f"{symbol}_1h.csv", parse_dates=["time"]).set_index("time").sort_index()
        d = build(df, p)
        pip = PIP[symbol]
        entry = {
            "bars": int(len(d)),
            "first_bar": str(d.index[0]),
            "last_bar": str(d.index[-1]),
            "regime_share": {"range": round(float(d["in_range"].mean()), 4),
                             "trend": round(float(d["in_trend"].mean()), 4)},
            "baseline_12h": regime_baseline(d, pip, args.horizon),
            "variants": {},
        }
        for v in VARIANTS:
            entry["variants"][v] = evaluate(d, p, v, pip, args.horizon, args.stop, args.target)
        record["instruments"][symbol] = entry
        frames[symbol], sigs[symbol] = d, outcomes(d, *signals(d, p, "cross"), pip, args.horizon, args.stop, args.target)

    # sensitivity on the two instruments for the literal reading
    record["sensitivity"] = {}
    for symbol in ("USDJPY", "EURUSD"):
        df = pd.read_csv(DATA / f"{symbol}_1h.csv", parse_dates=["time"]).set_index("time").sort_index()
        pip = PIP[symbol]
        rows = []
        for label, params, h, s, t in [
            ("literal 14/14/3/3, h=12", dict(p), 12, 15.0, 15.0),
            ("faster stoch 10", dict(p, stoch_len=10), 12, 15.0, 15.0),
            ("slower stoch 20", dict(p, stoch_len=20), 12, 15.0, 15.0),
            ("levels 30/70", dict(p, os_level=30, ob_level=70), 12, 15.0, 15.0),
            ("horizon 6", dict(p), 6, 15.0, 15.0),
            ("horizon 24", dict(p), 24, 15.0, 15.0),
            ("ADX ceiling 15", dict(p, adx_max=15), 12, 15.0, 15.0),
            ("ADX ceiling 25", dict(p, adx_max=25), 12, 15.0, 15.0),
            ("no range filter", dict(p, adx_max=100, width_pct_max=1.0), 12, 15.0, 15.0),
            ("no stop or target", dict(p), 12, 10_000.0, 10_000.0),
        ]:
            d = build(df, params)
            res = evaluate(d, params, "cross", pip, h, s, t, boot=False)
            rows.append({
                "variant": label,
                "range_n": res["by_regime"]["range"].get("n", 0),
                "range_mean": res["by_regime"]["range"].get("mean_pips"),
                "range_t": res["by_regime"]["range"].get("t"),
                "all_n": res["pooled"].get("n"),
                "all_mean": res["pooled"].get("mean_pips"),
            })
        record["sensitivity"][symbol] = rows

    Path(args.out).write_text(json.dumps(record, indent=2, default=str) + "\n")
    for symbol in ("USDJPY", "EURUSD"):
        sigs[symbol].to_csv(Path(args.out).with_name(f"signals-{symbol.lower()}.csv"), index=False)
    make_chart(frames["USDJPY"], sigs["USDJPY"], Path(args.chart))

    for symbol, e in record["instruments"].items():
        print(f"== {symbol}  range {e['regime_share']['range']:.1%} of bars; baseline 12h range {e['baseline_12h']['range']['mean_pips']}")
        for v, r in e["variants"].items():
            rr, tt = r["by_regime"]["range"], r["by_regime"]["trend"]
            print(f"   {v:6s} n={r['n']:5d} range n={rr.get('n',0):4d} mean={rr.get('mean_pips')} t={rr.get('t')} | trend mean={tt.get('mean_pips')} t={tt.get('t')}")
    return 0


def make_chart(d: pd.DataFrame, sig: pd.DataFrame, out: Path, bars: int = 900) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, muted, paper = "#1c1a17", "#6b655c", "#f7f4ee"
    teal, red, amber = "#0d6b5c", "#a8402c", "#8a6a1f"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "axes.labelcolor": ink,
                         "xtick.color": muted, "ytick.color": muted, "axes.edgecolor": "#1c1a1733"})

    view = d.iloc[-bars:]
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.6, 6.6), dpi=200, sharex=True,
                                  gridspec_kw={"height_ratios": [2.1, 1]})
    fig.patch.set_facecolor(paper)
    for a in (ax, ax2):
        a.set_facecolor(paper)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)

    ax.plot(view.index, view["close"], color=ink, lw=1.0)
    shade = view["in_range"].to_numpy()
    start = None
    for i, v in enumerate(shade):
        if v and start is None:
            start = view.index[i]
        if not v and start is not None:
            ax.axvspan(start, view.index[i], color=teal, alpha=0.08, lw=0)
            start = None
    if start is not None:
        ax.axvspan(start, view.index[-1], color=teal, alpha=0.08, lw=0)

    vis = sig[sig["time"] >= view.index[0]]
    for side, colour, marker in (("long", teal, "^"), ("short", red, "v")):
        s = vis[vis["side"] == side]
        ax.scatter(s["time"], view["close"].reindex(s["time"]).to_numpy(), marker=marker, s=26,
                   color=colour, zorder=5, label=f"{side} signal")
    ax.set_ylabel("price", fontsize=9)
    ax.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax.set_title("Stochastic RSI cross signals, USDJPY H1 (shaded: range regime)", fontsize=11, loc="left")
    ax.tick_params(labelsize=8)

    ax2.plot(view.index, view["k"], color=ink, lw=0.9, label="%K")
    ax2.plot(view.index, view["d"], color=amber, lw=0.9, label="%D")
    for level in (20, 80):
        ax2.axhline(level, color="#1c1a1744", lw=0.8, ls=(0, (3, 3)))
    ax2.set_ylim(-3, 103)
    ax2.set_ylabel("StochRSI", fontsize=9)
    ax2.legend(loc="upper left", frameon=False, fontsize=8, ncol=2)
    ax2.tick_params(labelsize=8)
    fig.text(0.01, 0.005, "range: ADX(14) < 20 and Donchian(96) width below its trailing 40th percentile",
             fontsize=7.5, color=muted)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out, facecolor=paper)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
