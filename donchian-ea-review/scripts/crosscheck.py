#!/usr/bin/env python3
"""Independent reference model of ChannelBreakoutEA.mq5, compared to the Pine ledger.

    python3 scripts/crosscheck.py <bars.json> <ledger.json> [--mode written|described]

The reference is written from the MQL5 source (153 lines) and the published
page, not from the Pine port: it recomputes EMA(200), ATR(14, Wilder), the
N-bar channel, the entry fill at the next open, the tick-rounded stop distance,
break-even, the 3xATR trail and the risk-% sizing on the same bars, then
compares trade by trade against the ledger the terminal's native broker printed.
"""
import argparse
import json
import math


def ema(vals, n):
    out = [None] * len(vals)
    if len(vals) < n:
        return out
    a = 2.0 / (n + 1.0)
    s = sum(vals[:n]) / n
    out[n - 1] = s
    for i in range(n, len(vals)):
        out[i] = a * vals[i] + (1 - a) * out[i - 1]
    return out


def rma(vals, n):
    out = [None] * len(vals)
    if len(vals) < n:
        return out
    s = sum(vals[:n]) / n
    out[n - 1] = s
    for i in range(n, len(vals)):
        out[i] = (out[i - 1] * (n - 1) + vals[i]) / n
    return out


def atr_wilder(bars, n):
    tr = []
    prev_close = None
    for b in bars:
        if prev_close is None:
            tr.append(b["high"] - b["low"])
        else:
            tr.append(max(b["high"] - b["low"], abs(b["high"] - prev_close), abs(b["low"] - prev_close)))
        prev_close = b["close"]
    return rma(tr, n)


def snap_stop(level, direction, mintick):
    """Pine port rounds the level to the nearest tick before passing it to the broker."""
    return round(round(level / mintick) * mintick, 10)


def snap_price(p, mintick):
    return round(round(p / mintick) * mintick, 10)


def run(bars, mintick, mode, channel=20, ema_n=200, atr_n=14, stop_atr=1.5, trail_atr=3.0,
        be_r=1.0, risk_pct=0.5, initial=10000.0):
    closes = [b["close"] for b in bars]
    highs = [b["high"] for b in bars]
    lows = [b["low"] for b in bars]
    # the broker compares a stopped level against the bar rounded to the instrument tick
    hi_t = [round(round(x / mintick) * mintick, 10) for x in highs]
    lo_t = [round(round(x / mintick) * mintick, 10) for x in lows]
    op_t = [round(round(b["open"] / mintick) * mintick, 10) for b in bars]
    ema_v = ema(closes, ema_n)
    atr_v = atr_wilder(bars, atr_n)

    equity = initial
    pos = 0
    entry = 0.0
    size = 0.0
    stop = 0.0
    entry_bar = None
    entry_risk = None
    pending = None
    trades = []

    for i, b in enumerate(bars):
        # every stop of the bar was set before the bar (or at its open by the fill)
        if pending is not None and pos == 0:
            side, stopdist, qty = pending
            pending = None
            pos = side
            entry = op_t[i]
            size = qty * side
            entry_risk = stopdist
            stop = entry - stopdist if side == 1 else entry + stopdist
            entry_bar = i

        exited = False
        if pos != 0:
            if pos == 1 and lo_t[i] <= stop:
                exitp = op_t[i] if op_t[i] <= stop else stop
                exited = True
            elif pos == -1 and hi_t[i] >= stop:
                exitp = op_t[i] if op_t[i] >= stop else stop
                exited = True
            if exited:
                profit = (exitp - entry) * size
                equity += profit
                trades.append({"direction": "long" if pos == 1 else "short", "entryBar": entry_bar,
                               "exitBar": i, "entryPrice": entry, "exitPrice": exitp,
                               "size": size, "profit": profit})
                pos = 0
                size = 0.0

        if pos != 0:
            a = atr_v[i]
            if a is not None:
                r_used = entry_risk if mode == "described" else stop_atr * a
                new_sl = stop
                if pos == 1:
                    if be_r > 0 and b["close"] - entry >= be_r * r_used:
                        new_sl = max(new_sl, entry)
                    if trail_atr > 0:
                        new_sl = max(new_sl, snap_stop(b["close"] - trail_atr * a, 1, mintick))
                    if new_sl > stop + mintick:
                        stop = snap_stop(new_sl, 1, mintick)
                else:
                    if be_r > 0 and entry - b["close"] >= be_r * r_used:
                        new_sl = min(new_sl, entry)
                    if trail_atr > 0:
                        new_sl = min(new_sl, snap_stop(b["close"] + trail_atr * a, -1, mintick))
                    if new_sl < stop - mintick:
                        stop = snap_stop(new_sl, -1, mintick)
        else:
            a = atr_v[i]
            e = ema_v[i]
            if a is not None and e is not None and i >= max(channel, ema_n - 1, atr_n):
                ch_hi = max(highs[i - channel:i])
                ch_lo = min(lows[i - channel:i])
                risk = stop_atr * a
                ticks = math.ceil(risk / mintick)
                stopdist = ticks * mintick
                if stopdist > 0:
                    qty = equity * risk_pct / 100.0 / stopdist
                    if b["close"] > ch_hi and b["close"] > e:
                        pending = (1, stopdist, qty)
                    elif b["close"] < ch_lo and b["close"] < e:
                        pending = (-1, stopdist, qty)

    return trades, equity


def compare(ref, led):
    n = min(len(ref), len(led))
    mism = []
    for k in range(n):
        r, t = ref[k], led[k]
        ok = (r["direction"] == t["direction"] and r["entryBar"] == t["entryBar"]
              and r["exitBar"] == t["exitBar"]
              and abs(r["entryPrice"] - t["entryPrice"]) <= max(1e-9, 1e-4 * abs(t["entryPrice"]))
              and abs(r["exitPrice"] - t["exitPrice"]) <= max(1e-9, 1e-4 * abs(t["exitPrice"])))
        if not ok:
            mism.append({"index": k, "ref": {kk: r[kk] for kk in ("direction", "entryBar", "exitBar", "entryPrice", "exitPrice")},
                         "ledger": {kk: t[kk] for kk in ("direction", "entryBar", "exitBar", "entryPrice", "exitPrice")}})
    return {"refTrades": len(ref), "ledgerTrades": len(led), "compared": n,
            "matched": n - len(mism), "mismatched": len(mism), "mismatches": mism[:10]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bars")
    ap.add_argument("ledger")
    ap.add_argument("--mintick", type=float, required=True)
    ap.add_argument("--out")
    args = ap.parse_args()
    bars = json.load(open(args.bars))["bars"]
    led = json.load(open(args.ledger))
    mode = "described" if "as-described" in args.ledger else "written"
    ref, equity = run(bars, args.mintick, mode)
    rep = compare(ref, led["trades"])
    rep["mode"] = mode
    rep["dataset"] = led.get("dataset")
    rep["refFinalEquity"] = equity
    rep["ledgerNetProfit"] = led.get("stats", {}).get("netProfit")
    print(json.dumps({k: v for k, v in rep.items() if k != "mismatches"}))
    for m in rep["mismatches"][:5]:
        print("  MISMATCH", m)
    if args.out:
        json.dump(rep, open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
