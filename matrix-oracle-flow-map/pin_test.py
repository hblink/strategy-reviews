"""Expiry pinning test on Stooq daily bars.

Question: on option-expiry days, does the close land closer to a round strike
than on ordinary days?  This is the one mechanism behind "positive gamma pins"
that the NotebookLM doctrine corpus supports with a measured number
(New Market Wizards: stock ~twice as likely to finish within 1/4 point of the
strike at expiration).

Metrics, per day, from the close C:
  d1  = distance to nearest $1   (SPY/QQQ/IWM strike grid)   uniform mean 0.25
  d5  = distance to nearest $5   (SPX strike grid)           uniform mean 1.25
  d5p = distance to nearest $5 grid shifted by 2.5 (placebo) uniform mean 1.25
  hit5 = 1 if d5 <= 0.25
  hit1 = 1 if d1 <= 0.25

Contrast: third-Friday monthly expiry vs Tue/Thu control days (never SPY
expiry days), and triple witching vs other Fridays.  Two-sided permutation
test on the difference in means, 20000 draws.
"""
import numpy as np, pandas as pd, sys, json

BASE = "/home/ubuntu/work/vr/us_daily/data/daily/us"
FILES = {
    "SPY": f"{BASE}/nyse etfs/2/spy.us.txt",
    "QQQ": f"{BASE}/nasdaq etfs/qqq.us.txt",
    "IWM": f"{BASE}/nyse etfs/1/iwm.us.txt",
    "DIA": f"{BASE}/nyse etfs/1/dia.us.txt",
    "AAPL": f"{BASE}/nasdaq stocks/1/aapl.us.txt",
}
rng = np.random.default_rng(7)


def dist_to_grid(c, step, offset=0.0):
    r = np.mod(c - offset, step)
    return np.minimum(r, step - r)


def perm_p(a, b, n=20000):
    obs = a.mean() - b.mean()
    pool = np.concatenate([a, b])
    na = len(a)
    cnt = 0
    for _ in range(n):
        rng.shuffle(pool)
        d = pool[:na].mean() - pool[na:].mean()
        if abs(d) >= abs(obs):
            cnt += 1
    return obs, (cnt + 1) / (n + 1)


out = {}
for name, path in FILES.items():
    df = pd.read_csv(path, parse_dates=["<DATE>"])
    df = df[df["<CLOSE>"] > 0].reset_index(drop=True)
    c = df["<CLOSE>"].to_numpy(float)
    d = df["<DATE>"]
    df["d1"] = dist_to_grid(c, 1.0)
    df["d5"] = dist_to_grid(c, 5.0)
    df["d5p"] = dist_to_grid(c, 5.0, 2.5)
    df["hit5"] = (df["d5"] <= 0.25).astype(float)
    df["hit1"] = (df["d1"] <= 0.25).astype(float)
    wd = d.dt.day_of_week.to_numpy()
    day = d.dt.day.to_numpy()
    month = d.dt.month.to_numpy()
    df["wd"] = wd
    df["third_fri"] = (wd == 4) & (day >= 15) & (day <= 21)
    df["tw"] = df["third_fri"] & np.isin(month, [3, 6, 9, 12])
    df["fri"] = wd == 4
    df["ctrl"] = np.isin(wd, [1, 3])          # Tue/Thu, never a SPY expiry
    res = {"n_days": int(len(df)), "start": str(d.min().date()), "end": str(d.max().date()),
           "n_third_fri": int(df["third_fri"].sum()), "n_ctrl": int(df["ctrl"].sum()),
           "n_tw": int(df["tw"].sum())}
    for m in ["d1", "d5", "d5p", "hit5", "hit1"]:
        a = df.loc[df["third_fri"], m].to_numpy()
        b = df.loc[df["ctrl"], m].to_numpy()
        obs, p = perm_p(a, b)
        res[m] = {"tf_mean": float(a.mean()), "ctrl_mean": float(b.mean()),
                  "diff": float(obs), "p_perm": float(p)}
    # triple witching vs all other Fridays
    for m in ["d1", "d5", "hit5"]:
        a = df.loc[df["tw"], m].to_numpy()
        b = df.loc[df["fri"] & ~df["tw"], m].to_numpy()
        obs, p = perm_p(a, b)
        res[m + "_tw_vs_fri"] = {"tw_mean": float(a.mean()), "fri_mean": float(b.mean()),
                                 "diff": float(obs), "p_perm": float(p)}
    out[name] = res
    print(f"\n=== {name}  n={res['n_days']}  {res['start']}..{res['end']}  "
          f"third_fri={res['n_third_fri']} ctrl={res['n_ctrl']} tw={res['n_tw']}")
    for m in ["d1", "d5", "d5p", "hit5", "hit1"]:
        r = res[m]
        print(f"  {m:5s} third-fri {r['tf_mean']:.4f}  ctrl {r['ctrl_mean']:.4f}  "
              f"diff {r['diff']:+.4f}  p={r['p_perm']:.4f}")
    for m in ["d1", "d5", "hit5"]:
        r = res[m + "_tw_vs_fri"]
        print(f"  {m:5s} triple-witch {r['tw_mean']:.4f}  other-fri {r['fri_mean']:.4f}  "
              f"diff {r['diff']:+.4f}  p={r['p_perm']:.4f}")

json.dump(out, open("/home/ubuntu/work/tv/matrix-oracle/pin_test.json", "w"), indent=1)
