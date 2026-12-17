"""Measure what is copyable in Pelosi's disclosed trades.

Two different numbers live in this record and the paper keeps them apart:

- the private-period return: transacted date -> filing date, i.e. what the household earned
  before anyone could see the trade. It is the number the trackers advertise and it is
  unattainable by a copier.
- the copyable return: filing date -> N sessions later, i.e. what a reader of the disclosure
  could have earned, measured against SPY (the market) and QQQ (the growth beta her book is
  made of).

A timing statistic falls out of the same table: if buys and sells both beat the benchmark,
the excess is exposure, not information. Confidence intervals are cluster-bootstrapped by
filing document, because every trade inside one PTR became public on the same day.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
HORIZONS = (21, 63, 126)
BENCHES = ("SPY", "QQQ")
ALIAS = {"FB": "META", "SQ": "XYZ"}
SEARCH_FORWARD = 7
ITERS, SEED = 4000, 11


def load_prices() -> dict[str, pd.Series]:
    out = {}
    for f in (HERE / "prices").glob("*.csv"):
        d = pd.read_csv(f)
        d["date"] = pd.to_datetime(d["date"]).dt.date
        out[f.stem] = d.set_index("date")["close"].astype(float).sort_index()
    return out


def close_on_or_after(s: pd.Series, day, forward: int = SEARCH_FORWARD):
    if s is None or s.empty:
        return None, None
    win = s[(s.index >= day) & (s.index <= day + pd.Timedelta(days=forward).to_pytimedelta())]
    if win.empty:
        return None, None
    return float(win.iloc[0]), win.index[0]


def sessions_after(s: pd.Series, day, n: int):
    idx = s.index.searchsorted(day, side="left")
    j = idx + n
    if j >= len(s.index):
        return None, None
    return float(s.iloc[j]), s.index[j]


def window_return(s: pd.Series, start_day, n: int):
    a, _ = close_on_or_after(s, start_day)
    b, _ = sessions_after(s, start_day, n)
    return None if a is None or b is None else b / a - 1


def boot_ci(x: np.ndarray, groups: np.ndarray, iters: int = ITERS, seed: int = SEED):
    rng = np.random.default_rng(seed)
    uniq = np.unique(groups)
    by_group = {g: x[groups == g] for g in uniq}
    means = []
    for _ in range(iters):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        sample = np.concatenate([by_group[g] for g in pick])
        if sample.size:
            means.append(sample.mean())
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def describe(x: pd.Series, groups: pd.Series) -> dict:
    x = x.dropna()
    if x.empty:
        return {"n": 0}
    g = groups.loc[x.index]
    lo, hi = boot_ci(x.to_numpy(), g.to_numpy())
    return {
        "n": int(x.size),
        "mean": round(float(x.mean()), 5),
        "median": round(float(x.median()), 5),
        "sd": round(float(x.std()), 5),
        "t": round(float(x.mean() / (x.std() / np.sqrt(x.size))), 2) if x.std() > 0 else None,
        "ci95": [round(lo, 5), round(hi, 5)],
        "share_positive": round(float((x > 0).mean()), 4),
    }


def timing(priced: pd.DataFrame, col: str) -> dict:
    """Mean excess of buys minus mean excess of sells, bootstrapped over filings."""
    b = priced[priced["side"] == "P"][["doc", col]].dropna()
    s = priced[priced["side"] == "S"][["doc", col]].dropna()
    if b.empty or s.empty:
        return {"n": 0}
    rng = np.random.default_rng(SEED)
    docs = np.unique(np.concatenate([b["doc"].unique(), s["doc"].unique()]))
    bmap = {d: g[col].to_numpy() for d, g in b.groupby("doc")}
    smap = {d: g[col].to_numpy() for d, g in s.groupby("doc")}
    diffs = []
    for _ in range(ITERS):
        pick = rng.choice(docs, size=len(docs), replace=True)
        bb = np.concatenate([bmap[d] for d in pick if d in bmap] or [np.array([])])
        ss = np.concatenate([smap[d] for d in pick if d in smap] or [np.array([])])
        if bb.size and ss.size:
            diffs.append(bb.mean() - ss.mean())
    return {
        "n_buys": int(len(b)),
        "n_sells": int(len(s)),
        "buys_mean": round(float(b[col].mean()), 5),
        "sells_mean": round(float(s[col].mean()), 5),
        "difference": round(float(b[col].mean() - s[col].mean()), 5),
        "ci95": [round(float(np.percentile(diffs, 2.5)), 5), round(float(np.percentile(diffs, 97.5)), 5)],
    }


def non_overlapping(priced: pd.DataFrame, col: str, gap_days: int = 182) -> dict:
    """One observation per half-year: the earliest trade, then the next at least gap_days later."""
    sub = priced[["filed", col]].dropna().copy()
    sub["filed"] = pd.to_datetime(sub["filed"])
    sub = sub.sort_values("filed")
    keep, last = [], None
    for row in sub.itertuples():
        if last is None or (row.filed - last).days >= gap_days:
            keep.append(row.Index)
            last = row.filed
    x = priced.loc[keep, col]
    return {"n": int(len(x)), "mean": round(float(x.mean()), 5), "median": round(float(x.median()), 5)}


def main() -> None:
    trades = pd.read_csv(HERE / "pelosi_trades.csv")
    trades["ticker"] = trades["ticker"].map(lambda t: ALIAS.get(t, t) if isinstance(t, str) else t)
    trades["transacted"] = pd.to_datetime(trades["transacted"]).dt.date
    trades["filing"] = pd.to_datetime(trades["filing_date"]).dt.date
    trades["lag_days"] = (pd.to_datetime(trades["filing"]) - pd.to_datetime(trades["transacted"])).dt.days
    before = len(trades)
    trades = trades.drop_duplicates(subset=["doc", "ticker", "transacted", "type", "amount_min"]).reset_index(drop=True)

    prices = load_prices()
    spy, qqq = prices.get("SPY"), prices.get("QQQ")
    rows = []
    for t in trades.itertuples():
        s = prices.get(t.ticker)
        base, base_day = close_on_or_after(s, t.transacted)
        filed, filed_day = close_on_or_after(s, t.filing)
        rec = {
            "doc": t.doc,
            "ticker": t.ticker,
            "side": t.type,
            "transacted": str(t.transacted),
            "filed": str(t.filing),
            "lag_days": int(t.lag_days),
            "amount_mid": (t.amount_min + t.amount_max) / 2
            if pd.notna(t.amount_min) and pd.notna(t.amount_max)
            else None,
            "priced": bool(base is not None and filed is not None),
        }
        if rec["priced"]:
            rec["private_ret"] = filed / base - 1
            held = max(len(spy.loc[base_day:filed_day]) - 1, 1)
            for bench_name, bench in (("spy", spy), ("qqq", qqq)):
                b = window_return(bench, base_day, held)
                rec[f"private_excess_{bench_name}"] = rec["private_ret"] - b if b is not None else None
            for h in HORIZONS:
                px, _ = sessions_after(s, filed_day, h)
                rec[f"copy_{h}"] = (px / filed - 1) if px else None
                for bench_name, bench in (("spy", spy), ("qqq", qqq)):
                    b = window_return(bench, filed_day, h)
                    rec[f"copy_{h}_excess_{bench_name}"] = (
                        rec[f"copy_{h}"] - b if (rec[f"copy_{h}"] is not None and b is not None) else None
                    )
        rows.append(rec)
    ev = pd.DataFrame(rows)
    priced = ev[ev["priced"]].copy()

    record = {
        "study": "Trading like a Pro, Nancy Pelosi way",
        "definition": {
            "private_period": "transacted date close -> filing date close: what the household earned before disclosure",
            "copyable_period": "filing date close -> N sessions later: what a reader of the disclosure could have earned",
            "benchmarks": "SPY (the market) and QQQ (the growth beta the book is concentrated in)",
        },
        "sample": {
            "filings": int(trades["doc"].nunique()),
            "transactions_parsed": int(before),
            "transactions": int(len(trades)),
            "with_ticker": int(trades["ticker"].notna().sum()),
            "priced": int(len(priced)),
            "unique_tickers": int(trades["ticker"].nunique()),
            "first_transaction": str(trades["transacted"].min()),
            "last_transaction": str(trades["transacted"].max()),
        },
        "disclosure_lag_days": {
            "n": int(trades["lag_days"].notna().sum()),
            "median": float(trades["lag_days"].median()),
            "mean": round(float(trades["lag_days"].mean()), 2),
            "p90": float(trades["lag_days"].quantile(0.90)),
            "share_over_45_days": round(float((trades["lag_days"] > 45).mean()), 4),
            "max": int(trades["lag_days"].max()),
        },
        "private_period": {
            "raw": describe(priced["private_ret"], priced["doc"]),
            "excess_vs_spy": describe(priced["private_excess_spy"], priced["doc"]),
            "excess_vs_qqq": describe(priced["private_excess_qqq"], priced["doc"]),
        },
        "copyable_period": {},
        "by_side": {},
        "timing": {},
        "non_overlapping_126": {},
        "dollar_weighted": {},
    }
    for h in HORIZONS:
        record["copyable_period"][f"{h}_sessions"] = {
            "raw": describe(priced[f"copy_{h}"], priced["doc"]),
            "excess_vs_spy": describe(priced[f"copy_{h}_excess_spy"], priced["doc"]),
            "excess_vs_qqq": describe(priced[f"copy_{h}_excess_qqq"], priced["doc"]),
        }
        for side in ("P", "S"):
            sub = priced[priced["side"] == side]
            record["by_side"][f"{side}_{h}"] = {
                "raw": describe(sub[f"copy_{h}"], sub["doc"]),
                "excess_vs_spy": describe(sub[f"copy_{h}_excess_spy"], sub["doc"]),
                "excess_vs_qqq": describe(sub[f"copy_{h}_excess_qqq"], sub["doc"]),
            }
        for bench in ("spy", "qqq"):
            record["timing"][f"{h}_{bench}"] = timing(priced, f"copy_{h}_excess_{bench}")
        record["non_overlapping_126"][f"excess_vs_spy_{h}"] = non_overlapping(priced, f"copy_{h}_excess_spy")
        sub = priced[(priced["side"] == "P") & priced[f"copy_{h}_excess_spy"].notna() & priced["amount_mid"].notna()]
        if len(sub):
            w = sub["amount_mid"]
            record["dollar_weighted"][f"buys_{h}"] = {
                "n": int(len(sub)),
                "weighted_mean_excess_vs_spy": round(float(np.average(sub[f"copy_{h}_excess_spy"], weights=w)), 5),
                "unweighted_mean_excess_vs_spy": round(float(sub[f"copy_{h}_excess_spy"].mean()), 5),
            }

    etf = {}
    for sym in ("NANC", "KRUZ", "SPY", "QQQ"):
        s = prices.get(sym)
        if s is None:
            continue
        s = s[s.index >= pd.Timestamp("2023-02-07").date()]
        r = s.pct_change().dropna()
        years = (s.index[-1] - s.index[0]).days / 365.25
        etf[sym] = {
            "start": str(s.index[0]),
            "end": str(s.index[-1]),
            "total_return": round(float(s.iloc[-1] / s.iloc[0] - 1), 4),
            "cagr": round(float((s.iloc[-1] / s.iloc[0]) ** (1 / years) - 1), 4),
            "ann_vol": round(float(r.std() * np.sqrt(252)), 4),
            "sharpe_rf0": round(float(r.mean() / r.std() * np.sqrt(252)), 2),
            "max_drawdown": round(float((s / s.cummax() - 1).min()), 4),
        }
    for sym in ("NANC", "KRUZ"):
        if sym in etf and "SPY" in etf:
            a = prices[sym].pct_change().dropna()
            for bench in ("SPY", "QQQ"):
                b = prices[bench].pct_change().dropna()
                j = pd.concat([a, b], axis=1, join="inner").dropna()
                etf[sym][f"beta_to_{bench.lower()}"] = round(
                    float(np.cov(j.iloc[:, 0], j.iloc[:, 1])[0, 1] / np.var(j.iloc[:, 1])), 3
                )
            etf[sym]["ann_excess_vs_spy"] = round(etf[sym]["cagr"] - etf["SPY"]["cagr"], 4)
    record["copy_etfs"] = etf

    (HERE / "record.json").write_text(json.dumps(record, indent=2, default=str) + "\n")
    ev.to_csv(HERE / "events.csv", index=False)

    print(json.dumps({k: record[k] for k in ("sample", "disclosure_lag_days")}, indent=1))
    print("private", json.dumps(record["private_period"], indent=1))
    for h in HORIZONS:
        c = record["copyable_period"][f"{h}_sessions"]
        print(h, "raw", c["raw"]["mean"], "vsSPY", c["excess_vs_spy"]["mean"], c["excess_vs_spy"]["ci95"],
              "vsQQQ", c["excess_vs_qqq"]["mean"], c["excess_vs_qqq"]["ci95"])
    print("timing", json.dumps(record["timing"], indent=1))
    print("non-overlap", record["non_overlapping_126"])
    print(json.dumps(record["copy_etfs"], indent=1))


if __name__ == "__main__":
    main()
