#!/usr/bin/env python3
"""Replay Delta Pulse's trade plan on the same bars and score it in R.

The page's load-bearing claim is a profit factor: 1.40 on XAUUSD H1 over 181
plans, 0.75 on GBPUSD H1 over 158. Those numbers belong to the plan, not to the
signals, so they need a plan. This script reimplements the signal rules from the
Pine port (and is checked against the port's own counts) and then applies the
plan the page describes:

  entry at the close of the signal bar
  stop behind the second swing (divergence) or the signal bar's extreme (thrust),
       plus 0.25 ATR
  targets at 1R, 2R and 3R, each closing one third of the position
  after target 1 the stop moves to entry, after target 2 to target 1
  if one bar touches both stop and target, the stop counts first
  time stop after 80 bars, remaining thirds closed at that bar's close
  no costs, no spread, no slippage

Two modes are reported: raw signals, and signals after the two gates the source
has on by default that this data can support (H4 EMA50 trend, ATR band).
The room and close-strength gates are not reproduced, and the report says so.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent

SWING = 4
CONF = 3
GAP = 60
STAT = 50
BREAK = 10
VOLN = 20
ATRLEN = 14
THRUST_SIG = 2.5
TP = (1.0, 2.0, 3.0)
MAX_BARS = 80
ATR_BUF = 0.25
MAX_STOP_ATR = 4.0
VOL_MIN, VOL_MAX = 0.60, 2.80


def atr_series(bars):
    tr = [0.0] * len(bars)
    atr = [0.0] * len(bars)
    avg = [0.0] * len(bars)
    for i, b in enumerate(bars):
        if i == 0:
            tr[i] = b["high"] - b["low"]
            atr[i] = tr[i]
            avg[i] = atr[i]
            continue
        pc = bars[i - 1]["close"]
        tr[i] = max(b["high"], pc) - min(b["low"], pc)
        atr[i] = (atr[i - 1] * (ATRLEN - 1) + tr[i]) / ATRLEN if atr[i - 1] > 0 else tr[i]
        avg[i] = avg[i - 1] + (atr[i] - avg[i - 1]) * 2.0 / 101.0 if avg[i - 1] > 0 else atr[i]
    return atr, avg


def signals(bars):
    """Mirror of pine/delta-pulse.pine. Returns a list of dicts in bar order."""
    atr, atr_avg = atr_series(bars)
    n = len(bars)
    delta = [0.0] * n
    run = [0.0] * n
    ses = [0.0] * n
    z = [0.0] * n
    volpts = [0] * n
    for i, b in enumerate(bars):
        rng = b["high"] - b["low"]
        share = (b["close"] - b["low"]) / rng if rng > 0 else 0.5
        tv = b.get("volume") or 0
        delta[i] = tv * (2.0 * share - 1.0)
        run[i] = (run[i - 1] if i else 0.0) + delta[i]
        new_day = i == 0 or b["day"] != bars[i - 1]["day"]
        ses[i] = (0.0 if new_day else ses[i - 1]) + delta[i]
        if i >= STAT:
            xs = delta[i - STAT:i]
            mean = sum(xs) / STAT
            sd = max(0.0, sum(x * x for x in xs) / STAT - mean * mean) ** 0.5
            z[i] = delta[i] / sd if sd > 0 else 0.0
            if i > VOLN:
                av = sum((x.get("volume") or 0) for x in bars[i - VOLN:i]) / VOLN
                ratio = (tv / av) if av > 0 else 1.0
                volpts[i] = 7 if ratio >= 1.8 else 5 if ratio >= 1.3 else 3 if ratio >= 1.0 else 0

    def swing(offset, want_low):
        s = offset
        for q in range(1, SWING + 1):
            if want_low:
                if bars[s - q]["low"] <= bars[s]["low"] or bars[s + q]["low"] < bars[s]["low"]:
                    return False
            else:
                if bars[s - q]["high"] >= bars[s]["high"] or bars[s + q]["high"] > bars[s]["high"]:
                    return False
        return True

    out = []
    last_low, last_high = -1, -1
    buy = sell = None
    for i in range(3 * SWING, n):
        s = i - SWING
        if swing(s, True):
            prev = last_low
            last_low = s
            if prev >= 0 and s - prev <= GAP:
                p_new, p_old = bars[s]["low"], bars[prev]["low"]
                if p_new < p_old and run[s] - run[prev] > 0:
                    gross = sum(abs(delta[q]) for q in range(prev + 1, s + 1))
                    far = max(bars[q]["high"] for q in range(s - SWING, s + SWING + 1))
                    buy = {"b2": s, "p2": p_new, "until": i + CONF - 1,
                           "share": (run[s] - run[prev]) / gross if gross > 0 else 0.0,
                           "prom": abs(far - p_new) / atr[i] if atr[i] > 0 else 0.0}
        if swing(s, False):
            prev = last_high
            last_high = s
            if prev >= 0 and s - prev <= GAP:
                p_new, p_old = bars[s]["high"], bars[prev]["high"]
                if p_new > p_old and run[prev] - run[s] > 0:
                    gross = sum(abs(delta[q]) for q in range(prev + 1, s + 1))
                    far = min(bars[q]["low"] for q in range(s - SWING, s + SWING + 1))
                    sell = {"b2": s, "p2": p_new, "until": i + CONF - 1,
                            "share": (run[prev] - run[s]) / gross if gross > 0 else 0.0,
                            "prom": abs(far - p_new) / atr[i] if atr[i] > 0 else 0.0}

        fired = 0
        if buy:
            if bars[i]["low"] < buy["p2"]:
                buy = None
            elif bars[i]["close"] > bars[buy["b2"]]["high"]:
                score = (12 if buy["share"] >= 0.15 else 8 if buy["share"] >= 0.08 else 5 if buy["share"] >= 0.03 else 2)
                score += 8 if z[i] >= 2.0 else 5 if z[i] >= 1.0 else 3 if z[i] >= 0.5 else 0
                score += volpts[i]
                score += 7 if buy["prom"] >= 2.5 else 5 if buy["prom"] >= 1.5 else 3 if buy["prom"] >= 1.0 else 0
                score += 3 if run[i] - run[i - 5] > 0 else 0
                score += 3 if run[i] - run[buy["b2"]] > 0 else 0
                out.append({"i": i, "dir": 1, "kind": "div", "score": score,
                            "struct": bars[buy["b2"]]["low"]})
                fired = 1
                buy = None
            elif i > buy["until"]:
                buy = None
        if sell:
            if bars[i]["high"] > sell["p2"]:
                sell = None
            elif bars[i]["close"] < bars[sell["b2"]]["low"]:
                score = (12 if sell["share"] >= 0.15 else 8 if sell["share"] >= 0.08 else 5 if sell["share"] >= 0.03 else 2)
                score += 8 if z[i] <= -2.0 else 5 if z[i] <= -1.0 else 3 if z[i] <= -0.5 else 0
                score += volpts[i]
                score += 7 if sell["prom"] >= 2.5 else 5 if sell["prom"] >= 1.5 else 3 if sell["prom"] >= 1.0 else 0
                score += 3 if run[i] - run[i - 5] < 0 else 0
                score += 3 if run[i] - run[sell["b2"]] < 0 else 0
                out.append({"i": i, "dir": -1, "kind": "div", "score": score,
                            "struct": bars[sell["b2"]]["high"]})
                fired = -1
                sell = None

        if fired or abs(z[i]) < max(1.0, THRUST_SIG) or atr[i] <= 0:
            continue
        b = bars[i]
        rng = b["high"] - b["low"]
        if rng <= 0:
            continue
        td = 1 if delta[i] > 0 else -1
        edge = (b["high"] - b["close"]) / rng if td > 0 else (b["close"] - b["low"]) / rng
        hh = max(x["high"] for x in bars[i - BREAK:i])
        ll = min(x["low"] for x in bars[i - BREAK:i])
        margin = (b["close"] - hh) / atr[i] if td > 0 else (ll - b["close"]) / atr[i]
        if edge <= 0.25 and margin > 0:
            az = abs(z[i])
            score = 12 if az >= 4.0 else 9 if az >= 3.2 else 6
            score += 8 if edge <= 0.08 else 5 if edge <= 0.15 else 3
            score += volpts[i]
            score += 7 if margin >= 0.6 else 5 if margin >= 0.3 else 3 if margin >= 0.1 else 1
            score += 3 if (run[i] - run[i - 5]) * td > 0 else 0
            score += 3 if ses[i] * td > 0 else 0
            out.append({"i": i, "dir": td, "kind": "thrust", "score": score,
                        "struct": b["low"] if td > 0 else b["high"]})
    return out, atr, atr_avg


def htf_trend(bars):
    """H4 EMA50 trend per H1 bar, from the same series: +1 close above, -1 below."""
    h4 = []
    for b in bars:
        key = b["time"] // 14400
        if not h4 or h4[-1]["key"] != key:
            h4.append({"key": key, "close": b["close"], "start": b["time"]})
        else:
            h4[-1]["close"] = b["close"]
    ema, k = None, 2 / 51
    trend = {}
    for h in h4:
        ema = h["close"] if ema is None else ema + k * (h["close"] - ema)
        trend[h["key"]] = 1 if h["close"] > ema else -1
    return [trend[b["time"] // 14400] for b in bars]


def run_plan(bars, sigs, atr, atr_avg, trend=None, vol_gate=False, htf_gate=False):
    plans = []
    n = len(bars)
    for sg in sigs:
        i = sg["i"]
        if htf_gate and trend and trend[i] != sg["dir"]:
            continue
        if vol_gate and atr_avg[i] > 0:
            ratio = atr[i] / atr_avg[i]
            if not (VOL_MIN <= ratio <= VOL_MAX):
                continue
        entry = bars[i]["close"]
        risk = abs(entry - (sg["struct"] + (-ATR_BUF if sg["dir"] > 0 else ATR_BUF) * atr[i]))
        if risk <= 0 or risk > MAX_STOP_ATR * atr[i]:
            continue
        stop = entry - sg["dir"] * risk
        targets = [entry + sg["dir"] * r * risk for r in TP]
        open_thirds = [0, 1, 2]
        realized = 0.0
        for j in range(i + 1, min(i + 1 + MAX_BARS, n)):
            b = bars[j]
            hit_stop = (b["low"] <= stop) if sg["dir"] > 0 else (b["high"] >= stop)
            hit = [k for k in open_thirds
                   if ((b["high"] >= targets[k]) if sg["dir"] > 0 else (b["low"] <= targets[k]))]
            if hit_stop:
                r = (stop - entry) * sg["dir"] / risk
                realized += r * len(open_thirds) / 3.0
                open_thirds = []
                break
            for k in hit:
                realized += (k + 1) * 1.0 / 3.0
                open_thirds.remove(k)
                if k == 0:
                    stop = entry
                elif k == 1:
                    stop = targets[0]
            if not open_thirds:
                break
        if open_thirds:
            b = bars[min(i + MAX_BARS, n - 1)]
            r = (b["close"] - entry) * sg["dir"] / risk
            realized += r * len(open_thirds) / 3.0
        plans.append({"i": i, "dir": sg["dir"], "kind": sg["kind"], "r": realized})
    return plans


def pf(plans):
    wins = sum(p["r"] for p in plans if p["r"] > 0)
    losses = -sum(p["r"] for p in plans if p["r"] < 0)
    return (wins / losses) if losses > 0 else float("inf")


def report(name, bars, sigs, atr, atr_avg, trend):
    rows = []
    for label, kw in (("signals only", {}),
                      ("default gates", {"htf_gate": True, "vol_gate": True})):
        plans = run_plan(bars, sigs, atr, atr_avg, trend, **kw)
        if not plans:
            rows.append({"mode": label, "plans": 0})
            continue
        rs = [p["r"] for p in plans]
        rows.append({"mode": label, "plans": len(plans), "pf": round(pf(plans), 2),
                     "win_pct": round(100 * sum(1 for r in rs if r > 0) / len(rs), 1),
                     "mean_r": round(statistics.mean(rs), 3),
                     "net_r": round(sum(rs), 1)})
    return {"symbol": name, "rows": rows}


def main():
    out = []
    for f, sym in (("data/gc_1h.json", "GC=F"), ("data/gbpusd_1h.json", "GBPUSD")):
        bars = json.loads((STUDY / f).read_text())["bars"]
        for b in bars:
            b["day"] = b["time"] // 86400
        sigs, atr, atr_avg = signals(bars)
        trend = htf_trend(bars)
        rep = report(sym, bars, sigs, atr, atr_avg, trend)
        rep["raw_signals"] = len(sigs)
        rep["div"] = sum(1 for s in sigs if s["kind"] == "div")
        rep["thrust"] = sum(1 for s in sigs if s["kind"] == "thrust")
        out.append(rep)
        print(f"{sym}: {len(sigs)} raw signals ({rep['div']} divergence, {rep['thrust']} thrust)")
        for r in rep["rows"]:
            if r["plans"] == 0:
                print(f"   {r['mode']:14s} no plans (no volume, or every signal gated out)")
            else:
                print(f"   {r['mode']:14s} plans {r['plans']:3d}  PF {r['pf']:.2f}  "
                      f"win {r['win_pct']:.1f}%  mean {r['mean_r']:+.3f}R  net {r['net_r']:+.1f}R")
    (STUDY / "record-replay.json").write_text(json.dumps({"generatedAt": "2026-12-20", "runs": out}, indent=1))
    print("wrote record-replay.json")


if __name__ == "__main__":
    main()
