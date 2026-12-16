#!/usr/bin/env python3
"""Replicate Volume Order Blocks [BigBeluga] bar by bar and measure the claims
made about it in the X post that pointed at it.

The replication follows the published source exactly (EMA 5/18 cloud, 18-bar
swing zones created on confirmed EMA crosses, ATR-based overlap and cross
invalidation, 15-zone cap) so the measurement describes the script that runs,
not a cousin of it. Every number here is written to measure.json; the report
quotes that file and nothing else.

Usage: python3 measure.py [--bars /tmp/es5m.json] [--out measure.json]
"""
import argparse
import json
import math
import random
import statistics as st

LEN1, LEN2 = 5, 18
ATR_LEN = 200
CAP = 15
WARMUP = 500


def ema(values, length):
    """Pine ta.ema: SMA seed at index length-1, recursive after."""
    out = [None] * len(values)
    if len(values) < length:
        return out
    seed = sum(values[:length]) / length
    out[length - 1] = seed
    k = 2.0 / (length + 1)
    for i in range(length, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out


def rma(values, length):
    out = [None] * len(values)
    if len(values) < length:
        return out
    seed = sum(values[:length]) / length
    out[length - 1] = seed
    for i in range(length, len(values)):
        out[i] = (out[i - 1] * (length - 1) + values[i]) / length
    return out


def true_range(bars):
    tr = [bars[0]["high"] - bars[0]["low"]]
    for i in range(1, len(bars)):
        h, l, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        tr.append(max(h - l, abs(h - pc), abs(l - pc)))
    return tr


def trailing_max(values, length):
    out = [None] * len(values)
    for i in range(len(values)):
        if i + 1 < length:
            continue
        window = values[i + 1 - length:i + 1]
        if any(v is None for v in window):
            continue
        out[i] = max(window)
    return out


def replicate(bars):
    """Return per-bar cloud state and the zone lists exactly as the script holds them."""
    close = [b["close"] for b in bars]
    high = [b["high"] for b in bars]
    low = [b["low"] for b in bars]
    vol = [b.get("volume") or 0 for b in bars]
    n = len(bars)

    ema1, ema2 = ema(close, LEN1), ema(close, LEN2)
    atr200 = rma(true_range(bars), ATR_LEN)
    atr_hh = trailing_max(atr200, ATR_LEN)

    lowest = [None] * n
    highest = [None] * n
    for i in range(LEN2 - 1, n):
        lowest[i] = min(low[i + 1 - LEN2:i + 1])
        highest[i] = max(high[i + 1 - LEN2:i + 1])

    lower_lvl, upper_lvl = [], []   # lists of dicts; None is the script's na hole
    cloud = [None] * n
    events = {"cross_up": [], "cross_dn": []}
    zone_created = []
    touches = []

    for i in range(n):
        if ema1[i] is None or ema2[i] is None:
            continue
        diff = ema2[i] - ema1[i]
        atr3 = atr_hh[i] * 3 if atr_hh[i] is not None else None
        atr2 = atr_hh[i] * 2 if atr_hh[i] is not None else None
        cloud[i] = {"diff": diff, "atr": atr3}

        ready = i >= 1 and ema1[i - 1] is not None and ema2[i - 1] is not None
        prev_up = ready and ema1[i - 1] > ema2[i - 1]
        prev_dn = ready and ema1[i - 1] < ema2[i - 1]
        cross_up = ema1[i] > ema2[i] and not prev_up
        cross_dn = ema1[i] < ema2[i] and not prev_dn

        if cross_up and lowest[i] is not None and atr2 is not None:
            events["cross_up"].append(i)
            for j in range(1, LEN2 + 1):
                if i - j < 0:
                    break
                if low[i - j] == lowest[i]:
                    idx = i - j
                    v = sum(vol[i - k] for k in range(0, j + 1))
                    src = min(bars[idx]["open"], bars[idx]["close"])
                    if (src - lowest[i]) < atr2 * 0.5:
                        src = lowest[i] + atr2 * 0.5
                    zone = {"indx": idx, "upper": src, "lower": lowest[i],
                            "mid": (src + lowest[i]) / 2, "vol": v, "born": i}
                    lower_lvl.append(zone)
                    zone_created.append({"side": "bull", "bar": i, **{k: zone[k] for k in ("indx", "upper", "lower", "mid")}})
                    break

        if cross_dn and highest[i] is not None and atr2 is not None:
            events["cross_dn"].append(i)
            for j in range(1, LEN2 + 1):
                if i - j < 0:
                    break
                if high[i - j] == highest[i]:
                    idx = i - j
                    v = sum(vol[i - k] for k in range(0, j + 1))
                    src = max(bars[idx]["open"], bars[idx]["close"])
                    if (highest[i] - src) < atr2 * 0.5:
                        src = highest[i] - atr2 * 0.5
                    zone = {"indx": idx, "upper": highest[i], "lower": src,
                            "mid": (highest[i] + src) / 2, "vol": v, "born": i}
                    upper_lvl.append(zone)
                    zone_created.append({"side": "bear", "bar": i, **{k: zone[k] for k in ("indx", "upper", "lower", "mid")}})
                    break

        # Invalidation, exactly as the script: compare each entry with the one
        # before it (index -1 wraps to the last, as Pine arrays do), delete the
        # earlier one on overlap, delete the current one when close crosses it.
        if lower_lvl and atr3 is not None:
            for k in range(len(lower_lvl)):
                cur, prv = lower_lvl[k], lower_lvl[k - 1]
                if cur and prv and abs(cur["mid"] - prv["mid"]) < atr3:
                    lower_lvl[k - 1] = None
                cur = lower_lvl[k]
                if cur and close[i] < cur["lower"]:
                    lower_lvl[k] = None
            if len(lower_lvl) > CAP:
                lower_lvl.pop(0)

        if upper_lvl and atr3 is not None:
            for k in range(len(upper_lvl)):
                cur, prv = upper_lvl[k], upper_lvl[k - 1]
                if cur and prv and abs(cur["mid"] - prv["mid"]) < atr3:
                    upper_lvl[k - 1] = None
                cur = upper_lvl[k]
                if cur and close[i] > cur["upper"]:
                    upper_lvl[k] = None
            if len(upper_lvl) > CAP:
                upper_lvl.pop(0)

        # First touch of a live bullish zone (price enters the band from above).
        for z in lower_lvl:
            if z and z["born"] < i and "touched" not in z:
                if low[i] <= z["upper"] and close[i] >= z["lower"]:
                    z["touched"] = i
                    touches.append({"zone": {k: z[k] for k in ("indx", "upper", "lower", "mid", "born")}, "bar": i})

    return {"cloud": cloud, "cross_up": events["cross_up"], "cross_dn": events["cross_dn"],
            "zones": zone_created, "touches": touches}


def fwd(bars, i, h):
    if i + h >= len(bars):
        return None
    return (bars[i + h]["close"] - bars[i]["close"]) / bars[i]["close"] * 1e4   # basis points


def block_bootstrap_ci(xs, block=12, draws=2000, seed=7):
    if len(xs) < 40:
        return None
    rng = random.Random(seed)
    n = len(xs)
    means = []
    for _ in range(draws):
        s = []
        while len(s) < n:
            start = rng.randrange(n)
            s.extend(xs[start:start + block])
        means.append(sum(s[:n]) / n)
    means.sort()
    return [round(means[int(0.025 * draws)], 3), round(means[int(0.975 * draws)], 3)]


def diff_ci(a, b, block=12, draws=2000, seed=13):
    """Bootstrap CI for mean(a) - mean(b), resampling each side independently."""
    if len(a) < 40 or len(b) < 40:
        return None
    rng = random.Random(seed)

    def resample(xs):
        out = []
        while len(out) < len(xs):
            start = rng.randrange(len(xs))
            out.extend(xs[start:start + block])
        return out[:len(xs)]

    ds = []
    for _ in range(draws):
        ds.append(st.mean(resample(a)) - st.mean(resample(b)))
    ds.sort()
    return [round(ds[int(0.025 * draws)], 3), round(ds[int(0.975 * draws)], 3)]


def two_proportion_z(k1, n1, k2, n2):
    """z and two-sided p for two independent proportions."""
    if not n1 or not n2:
        return None
    p1, p2 = k1 / n1, k2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    if se == 0:
        return None
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2))
    return {"z": round(z, 3), "p": round(p, 5)}


def describe(xs):
    if not xs:
        return None
    return {"n": len(xs), "mean_bps": round(st.mean(xs), 2), "median_bps": round(st.median(xs), 2),
            "hit": round(sum(1 for x in xs if x > 0) / len(xs), 4),
            "ci95": block_bootstrap_ci(xs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", default="/tmp/es5m.json")
    ap.add_argument("--label", default="ES 5m")
    ap.add_argument("--out", default="measure.json")
    args = ap.parse_args()

    bars = json.load(open(args.bars))
    rep = replicate(bars)
    cloud = rep["cloud"]
    n = len(bars)
    horizons = [12, 24, 48]

    res = {"symbol": args.label, "bars": n, "first_bar": bars[0]["time"], "last_bar": bars[-1]["time"],
           "params": {"length1": LEN1, "length2": LEN2, "atr_len": ATR_LEN, "zone_cap": CAP},
           "counts": {"cross_up": len(rep["cross_up"]), "cross_dn": len(rep["cross_dn"]),
                      "zones_bull": sum(1 for z in rep["zones"] if z["side"] == "bull"),
                      "zones_bear": sum(1 for z in rep["zones"] if z["side"] == "bear"),
                      "zone_touches": len(rep["touches"])}}

    # Claim 1: green cloud = uptrend, purple cloud = downtrend.
    res["cloud"] = {}
    for h in horizons:
        base = [fwd(bars, i, h) for i in range(WARMUP, n) if cloud[i] and fwd(bars, i, h) is not None]
        green = [fwd(bars, i, h) for i in range(WARMUP, n) if cloud[i] and cloud[i]["diff"] < 0 and fwd(bars, i, h) is not None]
        purple = [fwd(bars, i, h) for i in range(WARMUP, n) if cloud[i] and cloud[i]["diff"] > 0 and fwd(bars, i, h) is not None]
        res["cloud"][f"{h}b"] = {"all": describe(base), "green": describe(green), "purple": describe(purple),
                                 "green_minus_purple_bps": round(st.mean(green) - st.mean(purple), 2) if green and purple else None,
                                 "green_minus_purple_ci95": diff_ci(green, purple)}

    # Claim 2: thicker cloud = stronger trend, thinner = weaker.
    res["thickness"] = {}
    for h in horizons:
        rows = []
        for i in range(WARMUP, n):
            if not cloud[i] or fwd(bars, i, h) is None:
                continue
            rows.append((abs(cloud[i]["diff"]), cloud[i]["diff"], fwd(bars, i, h)))
        if not rows:
            continue
        rows.sort(key=lambda r: r[0])
        third = len(rows) // 3
        out = {}
        for name, chunk in (("thin", rows[:third]), ("mid", rows[third:2 * third]), ("thick", rows[2 * third:])):
            signed = [r[2] * (1 if r[1] < 0 else -1) for r in chunk]   # direction-adjusted
            out[name] = {"n": len(chunk), "aligned_mean_bps": round(st.mean(signed), 2),
                         "ci95": block_bootstrap_ci(signed), "abs_move_bps": round(st.mean([abs(r[2]) for r in chunk]), 2)}
        res["thickness"][f"{h}b"] = out

    # Claim 3: green zones are where buyers step in.
    h = 24
    held, broke, fwd_touch = 0, 0, []
    for t in rep["touches"]:
        i, z = t["bar"], t["zone"]
        window = bars[i + 1:i + 1 + h]
        if len(window) < h:
            continue
        broke_here = any(b["close"] < z["lower"] for b in window)
        held += 0 if broke_here else 1
        broke += 1 if broke_here else 0
        f = fwd(bars, i, h)
        if f is not None:
            fwd_touch.append(f)

    # Control: geometry-matched bands anchored at the same bar's low, no cross.
    rng = random.Random(11)
    heights = [z["upper"] - z["lower"] for z in rep["zones"] if z["side"] == "bull"]
    med_h = st.median(heights) if heights else 0
    ctrl_held = ctrl_broke = 0
    ctrl_fwd = []
    sample = rng.sample(range(WARMUP, n - h - 1), min(len(rep["touches"]), n - WARMUP - h - 1))
    for i in sample:
        upper, lower = bars[i]["low"], bars[i]["low"] - med_h
        window = bars[i + 1:i + 1 + h]
        broke_here = any(b["close"] < lower for b in window)
        ctrl_held += 0 if broke_here else 1
        ctrl_broke += 1 if broke_here else 0
        f = fwd(bars, i, h)
        if f is not None:
            ctrl_fwd.append(f)

    res["zones"] = {
        "horizon_bars": h,
        "median_height": round(med_h, 4),
        "touch_held": held, "touch_broke": broke,
        "touch_held_rate": round(held / max(1, held + broke), 4),
        "touch_forward": describe(fwd_touch),
        "control_held": ctrl_held, "control_broke": ctrl_broke,
        "control_held_rate": round(ctrl_held / max(1, ctrl_held + ctrl_broke), 4),
        "control_forward": describe(ctrl_fwd),
        "held_rate_difference_pp": round((held / max(1, held + broke) - ctrl_held / max(1, ctrl_held + ctrl_broke)) * 100, 2),
        "held_rate_test": two_proportion_z(held, held + broke, ctrl_held, ctrl_held + ctrl_broke),
    }

    # Claim 4: the purple-to-green flip inside an uptrend is a dip-buy trigger.
    res["flip"] = {}
    for h in horizons:
        flips = [i for i in rep["cross_up"] if i >= WARMUP and fwd(bars, i, h) is not None]
        base = [fwd(bars, i, h) for i in range(WARMUP, n) if fwd(bars, i, h) is not None]
        uptrend = [i for i in flips if bars[i]["close"] > st.mean([b["close"] for b in bars[i - 200:i]])]
        res["flip"][f"{h}b"] = {
            "all_flips": describe([fwd(bars, i, h) for i in flips]),
            "flips_in_uptrend": describe([fwd(bars, i, h) for i in uptrend]),
            "baseline": describe(base),
        }

    json.dump(res, open(args.out, "w"), indent=2)
    print(json.dumps({k: res[k] for k in ("symbol", "bars", "counts")}, indent=2))
    print("cloud 24b:", json.dumps(res["cloud"]["24b"]))
    print("zones:", json.dumps(res["zones"]))
    print("flip 24b:", json.dumps(res["flip"]["24b"]))


if __name__ == "__main__":
    main()
