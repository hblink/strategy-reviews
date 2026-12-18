#!/usr/bin/env python3
"""Turn the guarded runs into record.json and record-table.md.

    python3 scripts/record.py

Every number the write-up quotes comes from here. The cross-check is rerun for
each dataset so the record carries the port's fidelity evidence, not a claim
that it was checked once.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROWS = [('5', 'M5'), ('15', 'M15'), ('30', 'M30'), ('60', 'H1'), ('240', 'H4'), ('D', 'D1')]
DATA = {'SPY': 'data/spy_5m.json', 'GC=F': 'data/gc_5m.json', 'BTC-USD': 'data/btc_5m.json'}


def series(run, title):
    plot = next((p for p in run['plots'] if p['title'] == title), None)
    return {} if plot is None else {q['time']: q['value'] for q in plot['points']}


def last(run, title):
    plot = next((p for p in run['plots'] if p['title'] == title), None)
    return None if not plot or not plot['points'] else plot['points'][-1]['value']


def pct(a, b):
    return round(100.0 * a / b, 2) if b else None


def main():
    runs = json.load(open(ROOT / 'runs.json'))
    by = {(r['dataset']['symbol'], r['variant']): r for r in runs['runs'] if r['ok']}

    rows = []
    cross = {}
    for symbol, bars_file in DATA.items():
        closed, live = by[(symbol, 'closed')], by[(symbol, 'live')]
        n = int(last(closed, 'bars_seen'))
        rec = {
            'dataset': symbol,
            'timeframe': closed['dataset']['timeframe'],
            'bars': closed['bars'],
            'firstBar': closed['firstBar'],
            'lastBar': closed['lastBar'],
            'barsChecked': n,
            'disagreeOverall': int(last(closed, 'disagree_overall')),
            'disagreeRows': int(last(closed, 'disagree_rows')),
            'disagreeRating': int(last(closed, 'disagree_rating')),
            'disagreeVerdicts': int(last(closed, 'disagree_verdicts')),
        }
        rec['disagreeOverallPct'] = pct(rec['disagreeOverall'], n)
        rec['disagreeRowsPct'] = pct(rec['disagreeRows'], n)
        rec['disagreeRatingPct'] = pct(rec['disagreeRating'], n)
        rec['disagreeVerdictsPct'] = pct(rec['disagreeVerdicts'], n)

        # Per-row agreement: a row where both readings have a value.
        per_row = {}
        for tf, name in ROWS:
            c, l = series(closed, f'row_closed_{tf}'), series(live, f'row_live_{tf}')
            both = [t for t in c if c.get(t) is not None and l.get(t) is not None]
            differ = sum(1 for t in both if c[t] != l[t])
            verdict = lambda v: None if v is None else ('BUY' if v >= 2 else ('SELL' if v <= -2 else 'FLAT'))
            differ_v = sum(1 for t in both if verdict(c[t]) != verdict(l[t]))
            per_row[name] = {'bothDefined': len(both), 'scoreDiffers': differ, 'scoreDiffersPct': pct(differ, len(both)),
                             'verdictDiffers': differ_v, 'verdictDiffersPct': pct(differ_v, len(both))}
        rec['rows'] = per_row

        # Both modes must actually vary, or a "disagreement" is two constants.
        for variant, run in (('closed', closed), ('live', live)):
            sc = [v for v in series(run, 'score').values() if v is not None]
            rec[f'score_{variant}'] = {'values': len(sc), 'distinct': len(set(sc)),
                                       'min': min(sc) if sc else None, 'max': max(sc) if sc else None}
        rows.append(rec)

        out = ROOT / f'scripts/crosscheck-{symbol.replace("=", "").replace("-", "")}.json'
        subprocess.run([sys.executable, str(ROOT / 'scripts/crosscheck.py'), str(ROOT / bars_file),
                        str(ROOT / 'runs.json'), '--symbol', symbol, '--out', str(out)], check=True,
                       stdout=subprocess.DEVNULL)
        rep = json.load(open(out))
        cross[symbol] = {
            'rowsCompared': sum(r['match'] + r['na_match'] + r['mismatch'] for r in rep),
            'mismatch': sum(r['mismatch'] for r in rep),
            'perRow': [{'variant': r['variant'], 'tf': r['tf'], 'match': r['match'],
                        'bothNa': r['na_match'], 'mismatch': r['mismatch']} for r in rep],
        }

    record = {
        'study': 'mtf-dashboard',
        'source': {
            'tool': 'MTF_Trend_Dashboard.mq5 by Deian Ivanov',
            'page': 'https://www.mql5.com/en/code/80666',
            'download': 'https://www.mql5.com/en/code/download/80666/MTF_Trend_Dashboard.mq5',
            'bytes': 7098,
            'published': '2026-12-07',
            'tweet': 'https://x.com/mql5com/status/2133940770855964878',
        },
        'port': {
            'file': 'pine/mtf-panel.pine',
            'engine': 'MarketView Terminal Pine v6',
            'readings': {
                'live': "index 0 on every timeframe, as the source does: the HTF EMA and Wilder averages are stepped one increment with the current price",
                'closed': 'the last completed HTF bar, as the page claims and as request.security returns',
            },
            'fidelity': {
                'carried': ['six timeframes', 'three signals per row', 'row score and |2| thresholds',
                            'overall |2| and |4| thresholds', 'M5 row read from the chart itself'],
                'emulated': ["MT5's finite EMA seed (period*5+50) and RSI seed (period*10+50) are the engine's recursive ta.ema/ta.rma: same recursion, different warm-up",
                             'the panel updates on a timer in MT5; here it updates at bar close'],
                'lost': ['intra-bar reads: a Pine script is evaluated per bar, so the live reading uses the bar close as its current price',
                         'broker server time for H4/D1 bucketing: the engine folds on the UTC clock'],
            },
        },
        'claims': {
            'closedBars': {'quoted': 'Signals are calculated on closed bars; alerts fire once per bar.',
                           'code': 'EmaTf() loops to shift=0, RsiTf() loops to s=0, and c0=iClose(_Symbol,g_tf[r],0): all three read the forming bar',
                           'verdict': 'the closed-bar claim is not what the code does'},
            'alerts': {'quoted': 'alerts fire once per bar',
                       'code': 'no Alert(), SendNotification() or PlaySound() call exists in the source',
                       'verdict': 'the described alert feature is absent from the file'},
        },
        'data': {'source': 'MarketView Terminal market-data path (terminal_bars.mjs, Yahoo 5m, 60 days)',
                 'files': list(DATA.values()),
                 'note': 'a 60-day 5m chart carries only ~60 daily bars, so the D1 row is warm-up limited: EMA50 has ~10 daily bars to work with'},
        'rows': rows,
        'crossCheck': cross,
        'denominators': {
            'M5': 'identical in both readings by construction, so it is excluded from every disagreement count; the row counters are over M15..D1',
            'rowsScore': 'any of the five higher-timeframe rows whose score differs, including +1 moves that leave the verdict unchanged',
            'rowsVerdict': 'any of the five higher-timeframe rows whose BUY/SELL/FLAT verdict differs',
        },
        'guards': {'storedPlot': 'score', 'controlVariant': 'closed',
                   'fired': len(runs.get('guards', [])), 'exit': 0 if not runs.get('guards') else 3},
        'engineChecks': [
            {'check': 'request.security on a higher timeframe returns the last completed bucket',
             'evidence': 'probe/probe-tf.pine on SPY 5m: at the first two 5m bars of each 15m bucket the value equals the previous bucket close (6,903 bars); at the bucket\'s last bar it equals that bucket\'s close (3,583), which is knowable at that instant',
             'status': 'measured'},
            {'check': 'request.security on the chart\'s own timeframe returns the current bar',
             'evidence': 'probe/probe-same.pine: security("5") equals the current 5m close on 10,561 of 10,561 bars',
             'status': 'measured'},
            {'check': 'one tuple call per timeframe carries close, both EMAs and both Wilder averages',
             'evidence': 'probe/probe-tuple.pine: six timeframes, 10 plots, 1.9 s on 10,561 bars',
             'status': 'measured'},
            {'check': 'a bucket-boundary discrepancy remains',
             'evidence': 'the independent implementation disagrees with the port on 1 of 10,561 bars (SPY H1, the first bar of a bucket); see crossCheck.perRow',
             'status': 'open, negligible, causal'},
        ],
        'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    }
    with open(ROOT / 'record.json', 'w') as f:
        json.dump(record, f, indent=2)
        f.write('\n')

    header = ('| market | bars | overall score differs | any of the 5 HTF rows: score differs | any row verdict differs | overall rating differs |\n'
              '|---|---|---|---|---|---|\n')
    body = '\n'.join(
        f"| {r['dataset']} {r['timeframe']} | {r['barsChecked']} | {r['disagreeOverall']} ({r['disagreeOverallPct']}%) "
        f"| {r['disagreeRows']} ({r['disagreeRowsPct']}%) | {r['disagreeVerdicts']} ({r['disagreeVerdictsPct']}%) "
        f"| {r['disagreeRating']} ({r['disagreeRatingPct']}%) |"
        for r in rows)
    (ROOT / 'record-table.md').write_text(header + body + '\n')
    print(header + body)
    print('\ncross-check mismatches:', {k: v['mismatch'] for k, v in cross.items()},
          'of', {k: v['rowsCompared'] for k, v in cross.items()})


if __name__ == '__main__':
    main()
