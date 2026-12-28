"""Second form of the pinning claim: expiry days should be quieter (smaller
intraday range, smaller |return|) and the last hour should be smaller."""
import numpy as np, pandas as pd, json
BASE="/home/ubuntu/work/vr/us_daily/data/daily/us"
FILES={"SPY":f"{BASE}/nyse etfs/2/spy.us.txt","QQQ":f"{BASE}/nasdaq etfs/qqq.us.txt"}
rng=np.random.default_rng(11)
def perm_p(a,b,n=20000):
    obs=a.mean()-b.mean(); pool=np.concatenate([a,b]); na=len(a); cnt=0
    for _ in range(n):
        rng.shuffle(pool)
        if abs(pool[:na].mean()-pool[na:].mean())>=abs(obs): cnt+=1
    return obs,(cnt+1)/(n+1)
out={}
for name,p in FILES.items():
    df=pd.read_csv(p,parse_dates=["<DATE>"])
    df=df[df["<CLOSE>"]>0].reset_index(drop=True)
    df["rng"]=(df["<HIGH>"]-df["<LOW>"])/df["<CLOSE>"]*1e4
    df["absret"]=np.abs(df["<CLOSE>"]/df["<OPEN>"]-1)*1e4
    wd=df["<DATE>"].dt.day_of_week.to_numpy(); day=df["<DATE>"].dt.day.to_numpy()
    tf=(wd==4)&(day>=15)&(day<=21); ctrl=np.isin(wd,[1,3])
    r={"n_tf":int(tf.sum()),"n_ctrl":int(ctrl.sum())}
    for m in ["rng","absret"]:
        a=df.loc[tf,m].to_numpy(); b=df.loc[ctrl,m].to_numpy()
        obs,pv=perm_p(a,b); r[m]={"tf":float(a.mean()),"ctrl":float(b.mean()),"diff":float(obs),"p":float(pv)}
        print(f"{name} {m:6s} third-fri {a.mean():8.1f}  ctrl {b.mean():8.1f}  diff {obs:+7.1f}  p={pv:.4f}")
    # power: sd and MDE at 2 SE
    sd=df.loc[ctrl,"rng"].std(); r["rng_mde_2se"]=float(2*sd*np.sqrt(1/r["n_tf"]+1/r["n_ctrl"]))
    print(f"{name} rng sd(ctrl)={sd:.1f}  min detectable diff (2 SE) = {r['rng_mde_2se']:.1f} bps")
    out[name]=r
json.dump(out,open("pin_test2.json","w"),indent=1)
