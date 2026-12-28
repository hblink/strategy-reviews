"""Friday-vs-Friday control: third-Friday expiry against other Fridays (which
are weekly expiries, so this isolates the big-expiry effect from the weekday
effect), and triple witching against the rest."""
import numpy as np, pandas as pd, json
BASE="/home/ubuntu/work/vr/us_daily/data/daily/us"
FILES={"SPY":f"{BASE}/nyse etfs/2/spy.us.txt","QQQ":f"{BASE}/nasdaq etfs/qqq.us.txt"}
rng=np.random.default_rng(13)
def perm_p(a,b,n=20000):
    obs=a.mean()-b.mean(); pool=np.concatenate([a,b]); na=len(a); cnt=0
    for _ in range(n):
        rng.shuffle(pool)
        if abs(pool[:na].mean()-pool[na:].mean())>=abs(obs): cnt+=1
    return obs,(cnt+1)/(n+1)
for name,p in FILES.items():
    df=pd.read_csv(p,parse_dates=["<DATE>"]); df=df[df["<CLOSE>"]>0].reset_index(drop=True)
    df["rng"]=(df["<HIGH>"]-df["<LOW>"])/df["<CLOSE>"]*1e4
    df["absret"]=np.abs(df["<CLOSE>"]/df["<OPEN>"]-1)*1e4
    wd=df["<DATE>"].dt.day_of_week.to_numpy(); day=df["<DATE>"].dt.day.to_numpy(); mo=df["<DATE>"].dt.month.to_numpy()
    fri=wd==4; tf=fri&(day>=15)&(day<=21); tw=tf&np.isin(mo,[3,6,9,12])
    for label,a_mask,b_mask in [("tf vs other fri",tf,fri&~tf),("tw vs other fri",tw,fri&~tw),("other fri vs Tue/Thu",fri&~tf,np.isin(wd,[1,3]))]:
        for m in ["rng","absret"]:
            a=df.loc[a_mask,m].to_numpy(); b=df.loc[b_mask,m].to_numpy()
            obs,pv=perm_p(a,b)
            print(f"{name} {label:22s} {m:6s} {a.mean():7.1f} vs {b.mean():7.1f}  diff {obs:+6.1f}  p={pv:.4f}  n={len(a)}/{len(b)}")
