#!/usr/bin/env python3
"""Residual statistical arbitrage (#18 on quantleak.zip/strategies) — a measured review.

Rule source: Avellaneda & Lee (2009), "Statistical Arbitrage in the U.S. Equities
Market" (working paper, 15 June 2009):
  factor model -> residual e_i(t) -> OU fit on a 60-day trailing window ->
  equilibrium sd sigma_eq -> s-score = (e - m) / sigma_eq ->
  open long s < -1.25, open short s > +1.25,
  close long s > -0.50, close short s < +0.75,
  drop names with kappa <= 8.4 per year (half-life above ~21 days).

Two factor models, both published:
  pca : eigenportfolios of the 252-day correlation matrix, eigenvectors to 55% of trace
  mkt : the cross-sectional mean return (the market) as the single factor (null model)

Execution conventions, both published:
  paper : signal at the close of day t, fill at that close (the paper's convention)
  t+1   : signal at close of t, fill at the close of t+1 (what a trader can do)

Outputs: out/record-<model>-<exec>.json, out/summary.json, out/yearly.csv
"""
from __future__ import annotations

import argparse, json, math, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent          # case-18/
DATA = ROOT / "data"
OUT = ROOT / "out"

# pre-registered design constants (freeze before running)
ENTRY = 1.25
EXIT_LONG = -0.50
EXIT_SHORT = 0.75
WINDOW = 60
PCA_WINDOW = 252
PCA_TRACE = 0.55
KAPPA_MIN = 252.0 / 30.0       # 8.4 per year
SLOTS = 50                     # positions per side; weight 1/50 of equity each -> 2x gross
COST_BPS = 5.0                 # per side, charged on turnover
START = 2000                    # first signal year (needs 252+60 days of history)
ERA_SPLIT = 2008                # 2000-2007 replicates the paper; 2008-2026 is the extension


def load():
    if _LOAD_CACHE:
        return _LOAD_CACHE[0]
    syms = json.load(open(DATA / "universe.json"))
    series = {}
    dropped = {}
    for s in syms:
        p = DATA / "bars" / (s + ".json")
        if not p.exists():
            continue
        d = json.load(open(p))
        px = np.array(d["adjclose"], dtype=float)
        # data sanity, applied before anything else: a negative or zero adjusted
        # close is a broken Yahoo factor (DEC carried -3.5e-9 and one day's
        # return of 182,242,516x). A name that moves more than 300% in a day is
        # not a tradable US common stock on this feed. Drop the name, say so.
        if px.min() <= 0:
            dropped[s] = "non-positive adjusted close (min %.3g)" % px.min()
            continue
        r1 = px[1:] / px[:-1] - 1.0
        if np.abs(r1).max() > 3.0:
            dropped[s] = "daily move of %.1fx" % (1 + np.abs(r1).max())
            continue
        series[s] = (np.array(d["time"]), px)
    print("universe: %d fetched, %d dropped for data faults: %s" % (
        len(syms), len(dropped), json.dumps(dropped)))
    json.dump(dropped, open(DATA / "dropped.json", "w"), indent=1)
    cal = np.array(sorted({int(t) for s in series for t in series[s][0]}))
    idx = {int(t): i for i, t in enumerate(cal)}
    names = sorted(series)
    P = np.full((len(cal), len(names)), np.nan)
    for j, s in enumerate(names):
        for t, c in zip(series[s][0], series[s][1]):
            P[idx[int(t)], j] = c
    # presence mask BEFORE filling: a name only has a real return on a day when
    # it printed on that day and the day before. Thin names backfilled across
    # nine-day gaps turned a 400% move into one day's return (2023-11-29).
    M = ~np.isnan(P)
    # forward fill (a name not trading keeps its last price -> zero return that day)
    for j in range(P.shape[1]):
        col = P[:, j]
        last = np.nan
        for i in range(len(col)):
            if np.isnan(col[i]):
                col[i] = last
            else:
                last = col[i]
    _LOAD_CACHE.append((cal, names, P, M))
    return cal, names, P, M


_LOAD_CACHE: list = []


_SCORE_CACHE = {}


def _compute_scores(model, window, R, mkt, start, T, N):
    """s-score and kappa matrices for one (model, window) pair, and the factor count."""
    S = np.full((T, N), np.nan)
    KAP = np.full((T, N), np.nan)
    nfac = np.zeros(T, dtype=int)
    t0 = time.time()
    for t in range(start, T):
        w0 = t - window
        if w0 < PCA_WINDOW:
            continue
        rwin = R[w0:t + 1, :]
        ok = np.isfinite(rwin).all(axis=0)
        if ok.sum() < 20:
            continue
        if model == "pca":
            hist = R[t - PCA_WINDOW:t, :][:, ok]
            hist = hist[np.isfinite(hist).all(axis=1)]
            if hist.shape[0] < 60:
                continue
            sd = hist.std(axis=0, ddof=1)
            good = sd > 1e-12
            ids = np.where(ok)[0][good]
            if len(ids) < 20:
                continue
            Z = (hist[:, good] - hist[:, good].mean(0)) / sd[good]
            C = np.nan_to_num(np.corrcoef(Z, rowvar=False))
            w, v = np.linalg.eigh(C)
            o = np.argsort(w)[::-1]
            w, v = w[o], v[:, o]
            k = int(np.searchsorted(np.cumsum(w) / w.sum(), PCA_TRACE) + 1)
            k = max(1, min(k, 20, v.shape[1] - 1))
            nfac[t] = k
            W = v[:, :k] / sd[good][:, None]
            W = W / W.sum(axis=0, keepdims=True)
            F = rwin[:, ids] @ W
            A = np.column_stack([np.ones(window + 1), F])
            X = rwin[:, ids]
        else:
            nfac[t] = 1
            ids = np.where(ok)[0]
            A = np.column_stack([np.ones(window + 1), mkt[w0:t + 1]])
            X = rwin[:, ids]
        coef, *_ = np.linalg.lstsq(A, X, rcond=None)
        resid = X - A @ coef
        y, x = resid[1:], resid[:-1]
        mx, my = x.mean(0), y.mean(0)
        den = ((x - mx) ** 2).sum(0)
        b = np.where(den > 1e-30, ((x - mx) * (y - my)).sum(0) / np.where(den > 1e-30, den, 1), np.nan)
        a = my - b * mx
        eps = y - (a + b * x)
        s2 = (eps ** 2).sum(0) / max(1, y.shape[0] - 2)
        valid = (b > 0) & (b < 1)
        theta = np.where(valid, -np.log(np.clip(b, 1e-12, 1 - 1e-12)), np.nan)
        statvar = np.where(valid, s2 / np.where(valid, 1 - b ** 2, 1), np.nan)
        sigma_eq = np.sqrt(np.maximum(2 * theta * statvar, 1e-300))
        mu = np.where(valid, a / (1 - b), np.nan)
        S[t, ids] = (resid[-1] - mu) / sigma_eq
        KAP[t, ids] = theta * 252.0
    print("  scores %s w%d in %.0fs" % (model, window, time.time() - t0), flush=True)
    return S, KAP, nfac


def run(model: str, exec_lag: int = 0, entry=ENTRY, window=WINDOW, cost_bps=COST_BPS,
        exit_long=EXIT_LONG, exit_short=EXIT_SHORT):
    cal, names, P, M = load()
    T, N = P.shape
    # return only where the name traded both days; else NaN (not a 0 placeholder,
    # so a gap cannot be mistaken for a flat day in the signal window)
    R = np.full_like(P, np.nan)
    R[1:] = np.where(M[1:] & M[:-1], P[1:] / P[:-1] - 1.0, np.nan)
    mkt = np.nanmean(R, axis=1)          # equal-weight cross-sectional mean

    start = int(np.searchsorted(cal, np.datetime64("%d-01-01" % START, "s").astype(int)))

    # the s-scores depend only on the model and the fit window, not on the entry
    # threshold or the cost; cache them so a grid costs one score pass per window
    ck = (model, window)
    if ck in _SCORE_CACHE:
        S, KAP, nfac = _SCORE_CACHE[ck]
    else:
        S, KAP, nfac = _compute_scores(model, window, R, mkt, start, T, N)
        _SCORE_CACHE[ck] = (S, KAP, nfac)
    print("%s w%d: mean factors %.1f, signal days %d" % (
        model, window, nfac[start:].mean(), (np.isfinite(S[start:]).any(1)).sum()))

    # ---- book --------------------------------------------------------------
    w = 1.0 / SLOTS
    state = np.zeros(N, dtype=int)
    eq = 1.0
    peak = 1.0
    maxdd = 0.0
    rets, dates, expos = [], [], []
    trades = 0
    holds = np.zeros(N)
    hold_log = []
    turn = 0.0
    for t in range(start, T - 1 - exec_lag):
        s, kap = S[t], KAP[t]
        new_state = state.copy()
        for i in range(N):
            if state[i] == 1 and np.isfinite(s[i]) and s[i] > exit_long:
                hold_log.append(holds[i]); holds[i] = 0; new_state[i] = 0
            elif state[i] == -1 and np.isfinite(s[i]) and s[i] < exit_short:
                hold_log.append(holds[i]); holds[i] = 0; new_state[i] = 0
        nl = int((new_state == 1).sum()); ns = int((new_state == -1).sum())
        cand = np.where(np.isfinite(s) & (kap > KAPPA_MIN) & (new_state == 0))[0]
        for i in sorted(cand, key=lambda i: -abs(s[i])):
            if s[i] < -entry and nl < SLOTS:
                new_state[i] = 1; nl += 1; trades += 1; holds[i] = 0
            elif s[i] > entry and ns < SLOTS:
                new_state[i] = -1; ns += 1; trades += 1; holds[i] = 0
        d = int((new_state != state).sum())
        # cost: opening or closing one slot costs COST_BPS on that slot's weight
        cost = d * w * (cost_bps / 1e4)
        turn += d * w
        state = new_state
        # Signal s[t] is built from the window ending at close t, so the first
        # return the book can earn is close t -> close t+1 (the paper's own
        # convention: "all trades are done at the closing price of that day").
        # exec_lag=1 fills a day later, so the first return is t+1 -> t+2.
        # Charging R[t] here would count the day the signal was read from: look-ahead.
        pnl_idx = t + 1 + exec_lag
        pnl = 0.0
        if pnl_idx < T:
            # daily contribution: sum of (weight x return) over open slots, minus cost
            pnl = float(np.dot(state, np.nan_to_num(R[pnl_idx], nan=0.0)) * w) - cost
        eq *= (1 + pnl)
        peak = max(peak, eq)
        maxdd = min(maxdd, eq / peak - 1)
        rets.append(pnl); dates.append(int(cal[t])); expos.append(int((state != 0).sum()))
        for i in np.where(state != 0)[0]:
            holds[i] += 1

    r = np.array(rets); E = np.cumprod(1 + r)
    ann = 252.0
    n = len(r)
    sharpe = float(r.mean() / r.std(ddof=1) * math.sqrt(ann)) if r.std(ddof=1) > 0 else 0.0
    vol = float(r.std(ddof=1) * math.sqrt(ann))
    cagr = float(E[-1] ** (ann / n) - 1) if n else 0.0
    # era split
    yrs = np.array([int(str(np.datetime64(int(d), "s"))[:4]) for d in dates])
    era = {}
    for label, lo, hi in (("2000-2007", 2000, 2007), ("2008-2026", 2008, 2100)):
        m = (yrs >= lo) & (yrs <= hi)
        if m.sum() > 20 and r[m].std(ddof=1) > 0:
            era[label] = dict(days=int(m.sum()),
                              sharpe=round(float(r[m].mean() / r[m].std(ddof=1) * math.sqrt(ann)), 3),
                              cagr=round(float(np.prod(1 + r[m]) ** (ann / m.sum()) - 1), 4),
                              vol=round(float(r[m].std(ddof=1) * math.sqrt(ann)), 4))
    out = dict(model=model, exec_lag=exec_lag, days=n, trades=trades,
               sharpe=round(sharpe, 3), vol=round(vol, 4), cagr=round(cagr, 4),
               maxdd=round(float(maxdd), 4), final_equity=round(float(E[-1]) if n else 1.0, 4),
               avg_open=round(float(np.mean(expos)), 1),
               avg_hold=round(float(np.mean(hold_log)), 1) if hold_log else None,
               turnover_daily=round(turn / max(1, n), 4),
               era=era, dates=dates, equity=[float(x) for x in E], rets=[float(x) for x in r])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="pca,mkt")
    ap.add_argument("--exec-lag", type=int, nargs="+", default=[0, 1])
    ap.add_argument("--grid", action="store_true",
                    help="write out/sensitivity.csv over entry x window x cost (lag 0)")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    if a.grid:
        # every cell is a trial and is published, per the notebook's evidence
        # standard (report every rule tested). lag 0 (paper convention) only.
        import csv
        rows = []
        for model in ("pca", "mkt"):
            for entry in (1.0, 1.25, 1.5, 2.0):
                for window in (30, 60, 90, 120):
                    for cost in (0.0, 5.0, 10.0):
                        o = run(model, 0, entry=entry, window=window, cost_bps=cost)
                        rows.append(dict(model=model, entry=entry, window=window, cost_bps=cost,
                                         sharpe=o["sharpe"], cagr=o["cagr"], vol=o["vol"],
                                         maxdd=o["maxdd"], trades=o["trades"],
                                         era_2000_2007=o["era"].get("2000-2007", {}).get("sharpe"),
                                         era_2008_2026=o["era"].get("2008-2026", {}).get("sharpe")))
        with open(OUT / "sensitivity.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
        print("grid: %d cells -> out/sensitivity.csv" % len(rows))
        json.dump(rows, open(OUT / "sensitivity.json", "w"), indent=1)
        best = max(rows, key=lambda x: x["sharpe"])
        print("best cell:", best)
        sys.exit(0)

    summary = {}
    for m in a.models.split(","):
        for lag in a.exec_lag:
            o = run(m, lag)
            key = "%s-lag%d" % (m, lag)
            summary[key] = {k: v for k, v in o.items() if k not in ("dates", "equity", "rets")}
            json.dump(o, open(OUT / ("record-%s.json" % key), "w"))
            print(key, json.dumps(summary[key]))
    json.dump(summary, open(OUT / "summary.json", "w"), indent=1)
