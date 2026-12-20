#!/usr/bin/env python3
"""Cross-check the stock-skill NVDA.US levels against bars and our own pack.

Inputs
  /tmp/nvda_lse.csv        the same adjusted daily bars the skill analysed
  /tmp/nvda_pack.json      the ticker-deep-dive pack
  NVDA.US_result.json      the skill's result (path passed as argv[1])

Verifies every named level the skill reports against the bars, recomputes the
indicators it cites, and prints a comparison table.
"""
import csv
import json
import math
import sys

RESULT = sys.argv[1] if len(sys.argv) > 1 else "NVDA.US_result.json"
BARS = "/tmp/nvda_lse.csv"
PACK = "/tmp/nvda_pack.json"


def load_bars(path):
    rows = list(csv.DictReader(open(path)))
    return [{"day": r["date"], "open": float(r["open"]), "high": float(r["high"]),
             "low": float(r["low"]), "close": float(r["close"]),
             "volume": float(r["volume"])} for r in rows]


def ema(vals, n):
    k = 2 / (n + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def atr(bars, n=14):
    trs = []
    for i in range(1, len(bars)):
        h, l, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    return sum(trs[-n:]) / n


def adx(bars, n=14):
    plus, minus, trs = [], [], []
    for i in range(1, len(bars)):
        up = bars[i]["high"] - bars[i - 1]["high"]
        dn = bars[i - 1]["low"] - bars[i]["low"]
        plus.append(max(up, 0) if up > dn else 0.0)
        minus.append(max(dn, 0) if dn > up else 0.0)
        trs.append(max(bars[i]["high"] - bars[i]["low"],
                        abs(bars[i]["high"] - bars[i - 1]["close"]),
                        abs(bars[i]["low"] - bars[i - 1]["close"])))
    def smooth(x):
        s = sum(x[:n])
        out = [s]
        for v in x[n:]:
            s = s - s / n + v
            out.append(s)
        return out
    tr_s, p_s, m_s = smooth(trs), smooth(plus), smooth(minus)
    pdi = [100 * p / t if t else 0 for p, t in zip(p_s, tr_s)]
    mdi = [100 * m / t if t else 0 for m, t in zip(m_s, tr_s)]
    dx = [100 * abs(p - m) / (p + m) if (p + m) else 0 for p, m in zip(pdi, mdi)]
    adx_series = smooth(dx)
    return pdi[-1], mdi[-1], adx_series[-1] / n


def main():
    bars = load_bars(BARS)
    res = json.load(open(RESULT))
    pack = json.load(open(PACK))
    closes = [b["close"] for b in bars]
    last = bars[-1]

    print(f"bars {len(bars)} {bars[0]['day']}..{bars[-1]['day']}  last close {last['close']}")
    print(f"pack last close {pack['price']['last']} as of {pack['price']['as_of']}, "
          f"{pack['price']['bars']} bars, 52w high {pack['price']['high_52w']} low {pack['price']['low_52w']}")

    # every named level the skill reports, recomputed from the same bars
    by_day = {b["day"]: b for b in bars}
    checks = []
    for side, items in (("support", res["structure"]["key_levels"]["supports"]),
                        ("resistance", res["structure"]["key_levels"]["resistances"])):
        for it in items:
            src = it["sources"][0]
            price = it["price"]
            day = None
            for tok in src.split():
                if tok.count("-") == 1 and all(part.isdigit() for part in tok.split("-")):
                    mm, dd = tok.split("-")
                    cand = f"2026-{int(mm):02d}-{int(dd):02d}"
                    if cand in by_day:
                        day = cand
            if day:
                # the label names the extreme: a previous low used as resistance is still a low
                key = "low" if "前低" in src or "最低" in src or "缺口上沿" in src else "high"
                idx = [b["day"] for b in bars].index(day)
                best = min(range(max(0, idx - 1), min(len(bars), idx + 2)),
                            key=lambda i: abs(bars[i][key] - price))
                hit = bars[best][key]
                checks.append((side, src, bars[best]["day"], price, hit, abs(price - hit) / price * 100))
    print("\nnamed levels recomputed from the bars (|diff| in %):")
    for side, src, day, price, hit, diff in checks:
        flag = "ok" if diff < 0.35 else "DIFF"
        print(f"  {flag} {side:10s} {src:18s} {day} reported {price:8.2f} bar {hit:8.2f} {diff:5.2f}%")

    # indicators the skill cites
    pdi, mdi, adx_v = adx(bars)
    e60, e200 = ema(closes, 60)[-1], ema(closes, 200)[-1]
    a14 = atr(bars)
    print(f"\nrecomputed: ADX14 {adx_v:.2f} (+DI {pdi:.1f} / -DI {mdi:.1f}), "
          f"close/EMA60 {(last['close']/e60-1)*100:.2f}%, close/EMA200 {(last['close']/e200-1)*100:.2f}%, "
          f"ATR14 {a14:.2f} ({a14/last['close']*100:.2f}%)")
    ev = res["structure"]["regime"]["evidence"]
    print(f"skill says: ADX14 {ev['adx14']}, close/EMA60 {ev['close_vs_ema60_pct']}%, "
          f"close/EMA200 {ev['close_vs_ema200_pct']}%, ATR% {res['scenarios']['atr_pct']}")

    # daily sigma implied by each side
    ann = pack["price"]["ann_vol_pct"]
    sig_pack = ann / math.sqrt(252)
    sig_skill = res["scenarios"]["sigma_1d_pct"]
    z80 = 1.2815515655446004
    h = res["scenarios"]["horizon_bars"]
    band = res["volatility_range"]["band_80"][-1]
    print(f"\nvolatility: pack annual {ann}% -> daily {sig_pack:.2f}%; skill daily sigma {sig_skill:.2f}% "
          f"({sig_skill/sig_pack:.2f}x)")
    print(f"15-day 80% band: skill {band[0]:.2f}..{band[-1]:.2f} around {last['close']:.2f}; "
          f"normal from the pack sigma {last['close']*math.exp(-z80*sig_pack/100*math.sqrt(h)):.2f}"
          f"..{last['close']*math.exp(z80*sig_pack/100*math.sqrt(h)):.2f}")

    # plan geometry against ATR
    plan = res["plan"]["long"]
    lo, hi = plan["entry_zone"]
    mid = (lo + hi) / 2
    stop = plan["stop_loss_barrier"]
    print(f"\nplan: entry {lo}..{hi} (mid {mid:.2f}), stop {stop} "
          f"({(mid-stop)/a14:.2f} ATR, {(mid-stop)/mid*100:.1f}%), "
          f"TP1 {plan['take_profit_1']} ({(plan['take_profit_1']-mid)/a14:.2f} ATR), "
          f"TP2 {plan['take_profit_2']}, R:R {plan['risk_reward_ratio']}")


if __name__ == "__main__":
    main()
