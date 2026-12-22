import json, re, csv, numpy as np, datetime as dt

SPAN, H, LOOK, KSTOP, KTARG = 32, 20, 1500, 2.0, 3.0
WARM = 3 * SPAN
import os
BARS = os.environ.get('BARS', '/home/ubuntu/work/x/lorentzian/bars')
import sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pine = json.load(open('panel-capture.json'))
rows_out = []
worst = 0.0
for sym, blob in sorted(pine.items()):
    r = blob['rows']
    d = json.load(open(f'{BARS}/{sym}-1D.json'))['bars']
    c = np.array([x['close'] for x in d], float)
    hi = np.array([x['high'] for x in d], float)
    lo = np.array([x['low'] for x in d], float)
    t = np.array([x['time'] for x in d], int)
    n = len(c)
    lr = np.zeros(n); lr[1:] = np.log(c[1:] / c[:-1])
    lam = 2.0 / (SPAN + 1.0)
    s2 = np.empty(n); s2[0] = lr[0] ** 2
    for k in range(1, n):
        s2[k] = lam * lr[k] ** 2 + (1 - lam) * s2[k - 1]
    sig = np.sqrt(s2) * c
    mae, mfe, hit, idx = [], [], [], []
    newest = n - 1 - H
    b = 0
    while b < LOOK:
        i = newest - b * H
        if i < WARM: break
        s = sig[i]
        if s > 0:
            c0 = c[i]
            dd = (c0 - lo[i + 1:i + H + 1]) / s
            uu = (hi[i + 1:i + H + 1] - c0) / s
            mae.append(max(0.0, dd.max())); mfe.append(max(0.0, uu.max()))
            h1 = 0
            for j in range(H):
                if dd[j] >= KSTOP: h1 = -1; break
                if uu[j] >= KTARG: h1 = 1; break
            hit.append(h1); idx.append(i)
        b += 1
    mae = np.array(mae); mfe = np.array(mfe); hit = np.array(hit)
    q = lambda a, p: float(np.quantile(a, p, method='linear'))
    exp = {
        'n': len(mae),
        'mae': (q(mae, .5), q(mae, .8), q(mae, .95)),
        'mfe': (q(mfe, .5), q(mfe, .8), q(mfe, .95)),
        'inside': (mae <= KSTOP).mean() * 100,
        'tfirst': (hit == 1).mean() * 100,
        'sfirst': (hit == -1).mean() * 100,
        'sig': sig[-1],
    }
    got = {
        'n': int(re.search(r'(\d+)', r['windows (n)']).group(1)),
        'mae': tuple(float(x) for x in re.findall(r'[\d.]+', r['MAE P50/P80/P95 (sd)'])),
        'mfe': tuple(float(x) for x in re.findall(r'[\d.]+', r['MFE P50/P80/P95 (sd)'])),
        'inside': float(re.search(r'([\d.]+)%', r[[k for k in r if k.startswith('inside')][0]]).group(1)),
        'tfirst': float(re.search(r'([\d.]+)%', r['target before stop']).group(1)),
        'sfirst': float(re.search(r'([\d.]+)%', r['stop first']).group(1)),
    }
    dmax = max(
        max(abs(got['mae'][k] - exp['mae'][k]) for k in range(3)),
        max(abs(got['mfe'][k] - exp['mfe'][k]) for k in range(3)),
        abs(got['inside'] - exp['inside']),
        abs(got['tfirst'] - exp['tfirst']),
        abs(got['sfirst'] - exp['sfirst']),
    )
    worst = max(worst, dmax)
    rows_out.append({
        'symbol': sym, 'n': got['n'], 'sigma_pct': round(exp['sig'] / c[-1] * 100, 2),
        'mae_p50': got['mae'][0], 'mae_p80': got['mae'][1], 'mae_p95': got['mae'][2],
        'mfe_p50': got['mfe'][0], 'mfe_p80': got['mfe'][1], 'mfe_p95': got['mfe'][2],
        'inside_pct': got['inside'], 'target_first_pct': got['tfirst'], 'stop_first_pct': got['sfirst'],
        'max_abs_diff': round(dmax, 3),
        'dates': r['dates covered'],
    })

with open('sigma-evidence.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader(); w.writerows(rows_out)
print(f"worst absolute disagreement across {len(rows_out)} symbols: {worst:.3f}")
for row in rows_out:
    print(f"{row['symbol']:5s} n={row['n']:3d} sd={row['sigma_pct']:5.2f}%  MAE {row['mae_p50']:5.2f}/{row['mae_p80']:5.2f}/{row['mae_p95']:6.2f}  MFE {row['mfe_p50']:5.2f}/{row['mfe_p80']:5.2f}/{row['mfe_p95']:5.2f}  inside {row['inside_pct']:4.1f}%  tgt-first {row['target_first_pct']:4.1f}%  diff {row['max_abs_diff']}")
