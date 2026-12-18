#!/usr/bin/env python3
"""Check the Pine port against an independent implementation of the same rules.

    python3 scripts/crosscheck.py <bars.json> <runs.json> [--tf 5m]

Reads the per-row scores the port plots (`row_closed_*`, `row_live_*`) and
recomputes them from the bars: fold to each higher timeframe, run Pine's own
seeding (SMA seed, alpha = 2/(n+1) for the EMA, alpha = 1/n for Wilder), then
apply the dashboard's arithmetic. A row that disagrees is a port defect or a
documented difference; the report separates the two by counting.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict

TF_SECONDS = {'5m': 300, '15m': 900, '30m': 1800, '1h': 3600, '4h': 14400, '1D': 86400}
ROWS = [('5', '5m'), ('15', '15m'), ('30', '30m'), ('60', '1h'), ('240', '4h'), ('D', '1D')]


def load_bars(path):
    raw = json.load(open(path))
    bars = raw['bars'] if isinstance(raw, dict) else raw
    return sorted(bars, key=lambda b: b['time'])


def ema(values, n):
    """Pine's ta.ema: SMA seed over the first n values, then alpha = 2/(n+1)."""
    out = [None] * len(values)
    if len(values) < n:
        return out
    seed = sum(values[:n]) / n
    out[n - 1] = seed
    a = 2.0 / (n + 1.0)
    for i in range(n, len(values)):
        out[i] = a * values[i] + (1 - a) * out[i - 1]
    return out


def rma(values, n):
    """Pine's ta.rma: SMA seed over the first n values, then alpha = 1/n."""
    out = [None] * len(values)
    if len(values) < n:
        return out
    seed = sum(values[:n]) / n
    out[n - 1] = seed
    for i in range(n, len(values)):
        out[i] = (out[i - 1] * (n - 1) + values[i]) / n
    return out


def rsi_of(g, l):
    if g is None or l is None:
        return None
    if l == 0:
        return 50.0 if g == 0 else 100.0
    return 100.0 - 100.0 / (1.0 + g / l)


def cmp_or_none(a, b):
    return None if a is None or b is None else a > b


def score_of(ema_up, px_up, rsi):
    if rsi is None or ema_up is None or px_up is None:
        return None
    return (1 if ema_up else -1) + (1 if px_up else -1) + (1 if rsi >= 55 else (-1 if rsi <= 45 else 0))


def fold(bars, seconds):
    """Bucket by open time; a bucket is complete at its last bar."""
    groups = defaultdict(list)
    for b in bars:
        groups[(b['time'] // seconds) * seconds].append(b)
    keys = sorted(groups)
    closes = [groups[k][-1]['close'] for k in keys]
    complete = {k: groups[k][-1]['time'] for k in keys}
    return keys, closes, complete


def series_for(bars, seconds, n_fast, n_slow, n_rsi):
    keys, closes, complete = fold(bars, seconds)
    ef, es = ema(closes, n_fast), ema(closes, n_slow)
    ups = [closes[i] - closes[i - 1] if i else 0.0 for i in range(len(closes))]
    g = rma([max(u, 0.0) for u in ups], n_rsi)
    l = rma([max(-u, 0.0) for u in ups], n_rsi)
    table = {k: (closes[i], ef[i], es[i], g[i], l[i]) for i, k in enumerate(keys)}
    return table, complete


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bars')
    ap.add_argument('runs')
    ap.add_argument('--fast', type=int, default=20)
    ap.add_argument('--slow', type=int, default=50)
    ap.add_argument('--rsi', type=int, default=14)
    ap.add_argument('--symbol', default=None, help='restrict the run lookup to one dataset')
    ap.add_argument('--out', default='scripts/crosscheck-report.json')
    args = ap.parse_args()

    bars = load_bars(args.bars)
    times = [b['time'] for b in bars]
    close = [b['close'] for b in bars]

    # the chart timeframe row, identical in both readings
    efC, esC = ema(close, args.fast), ema(close, args.slow)
    upsC = [close[i] - close[i - 1] if i else 0.0 for i in range(len(close))]
    gC, lC = rma([max(u, 0.0) for u in upsC], args.rsi), rma([max(-u, 0.0) for u in upsC], args.rsi)

    runs = json.load(open(args.runs))['runs']
    if args.symbol:
        runs = [r for r in runs if r['dataset']['symbol'] == args.symbol]
    port = {}
    for title_prefix, variant in (('row_closed_', 'closed'), ('row_live_', 'live')):
        run = next(r for r in runs if r['variant'] == variant)
        for tf, _ in ROWS:
            plot = next((p for p in run['plots'] if p['title'] == f'{title_prefix}{tf}'), None)
            if plot is None:
                continue
            port[(variant, tf)] = {q['time']: q['value'] for q in plot['points']}

    table = {}
    complete_times = {}
    for tf, name in ROWS:
        if name == '5m':
            table[tf] = {times[i]: (close[i], efC[i], esC[i], gC[i], lC[i]) for i in range(len(bars))}
            complete_times[tf] = {}
        else:
            table[tf], complete_times[tf] = series_for(bars, TF_SECONDS[name], args.fast, args.slow, args.rsi)

    def htf_at(tf, t):
        """The last completed bucket as of bar t."""
        entry = table[tf]
        if tf == '5':
            return entry.get(t)
        complete = complete_times[tf]
        best = None
        for k in sorted(complete):
            if complete[k] <= t:
                best = k
            else:
                break
        return entry.get(best) if best is not None else None

    report = []
    for variant in ('closed', 'live'):
        for tf, _ in ROWS:
            series = port.get((variant, tf))
            if not series:
                continue
            match = miss = na_match = 0
            examples = []
            for i, t in enumerate(times):
                want = None
                got = series.get(t)
                if tf == '5':
                    # M5 reads the chart's own completed bar in both readings.
                    want = score_of(cmp_or_none(efC[i], esC[i]), cmp_or_none(close[i], esC[i]), rsi_of(gC[i], lC[i]))
                else:
                    vals = htf_at(tf, t)
                    if vals:
                        c, ef, es, g, l = vals
                        if variant == 'closed':
                            want = score_of(cmp_or_none(ef, es), cmp_or_none(c, es), rsi_of(g, l))
                        else:
                            if None in (ef, es, g, l):
                                want = None
                            else:
                                kf, ks = 2.0 / (args.fast + 1), 2.0 / (args.slow + 1)
                                efL = ef * (1 - kf) + close[i] * kf
                                esL = es * (1 - ks) + close[i] * ks
                                gL = (g * (args.rsi - 1) + max(close[i] - c, 0.0)) / args.rsi
                                lL = (l * (args.rsi - 1) + max(c - close[i], 0.0)) / args.rsi
                                want = score_of(efL > esL, close[i] > esL, rsi_of(gL, lL))
                if want is None and got is None:
                    na_match += 1
                elif want is not None and got is not None and want == got:
                    match += 1
                else:
                    miss += 1
                    if len(examples) < 3:
                        examples.append((t, got, want))
            report.append({'variant': variant, 'tf': tf, 'match': match, 'na_match': na_match,
                           'mismatch': miss, 'examples': examples})

    print(f"{'variant':8} {'tf':4} {'match':>7} {'both na':>8} {'mismatch':>9}")
    for r in report:
        print(f"{r['variant']:8} {r['tf']:4} {r['match']:7} {r['na_match']:8} {r['mismatch']:9}")
    total_m = sum(r['mismatch'] for r in report)
    print(f"\ntotal mismatches: {total_m}")
    for r in report:
        if r['mismatch']:
            print(' first', r['variant'], r['tf'], r['examples'])
    json.dump(report, open(args.out, 'w'), indent=2)


if __name__ == '__main__':
    main()
