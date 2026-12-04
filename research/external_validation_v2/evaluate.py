"""Paired held-out forecasts using Phase 3 estimators and a common interval policy."""
import argparse
import numpy as np
import pandas as pd
from common import OUT, check_frozen, level
from panel import boundaries, prepare


def physical_interval(a,b,adjustment):
    a,b,q=np.broadcast_arrays(a,b,adjustment)
    if not all(np.isfinite(v).all() for v in (a,b,q)) or np.any(q<0):
        raise ValueError("Expected finite endpoints and nonnegative expansion")
    return np.clip(np.minimum(a,b)-q,0,1),np.clip(np.maximum(a,b)+q,0,1)


def predictions(train,cal,test,model,seed):
    target=train.y.to_numpy()
    if model=='persistence':
        # Asymmetric empirical training innovations around last observed occupancy.
        offsets=np.quantile(target-train['last'],[.05,.95])
        def predict(d):
            p=d['last'].to_numpy()
            return p,p+offsets[0],p+offsets[1]
    else:
        anchored=model=='anchor'
        target=target-train['last'] if anchored else target
        fits=[level.reg(seed).fit(train[level.FEATURES],target)]
        fits.extend(level.reg(seed,'quantile',q).fit(train[level.FEATURES],target) for q in (.05,.95))
        def predict(d):
            offset=d['last'].to_numpy() if anchored else 0.
            p,l,u=[m.predict(d[level.FEATURES])+offset for m in fits]
            return np.clip(p,0,1),np.minimum(l,u),np.maximum(l,u)
    p,l,u=predict(cal)
    err=abs(cal.y-p)
    site_q=[level.quantile(g) for _,g in err.groupby(cal.site) if len(g)>=50]
    pooled=level.quantile(err)
    q=level.quantile(np.maximum.reduce([l-cal.y,cal.y-u,np.zeros(len(cal))]))
    p,l,u=predict(test)
    for method,a,b,spread in [('split',p,p,pooled),('site_max',p,p,max(site_q,default=pooled)),('cqr',l,u,q)]:
        lo,hi=physical_interval(a,b,spread)
        yield method,p,lo,hi


def run(city,h):
    check_frozen()
    data,sites=prepare(city)
    _,train_end,dev_end,cal_end,stop=boundaries(city)
    truth=data.set_index(['site','time']).rate
    rows=[]
    counts=[]
    for seed in (42,43,44):
        f=level.build(data,h,5,seed)
        keys=pd.MultiIndex.from_frame(f[['site','target_time']])
        np.testing.assert_array_equal(f.y,truth.reindex(keys).to_numpy())
        groups=f.groupby(['site','time'])
        if not (groups.size().eq(8).all() and groups.condition.nunique().eq(8).all() and groups.target_time.nunique().eq(1).all()):
            raise ValueError("Interventions have mismatched reference origins")
        for fold,held in enumerate(np.array_split(np.random.default_rng(seed).permutation(sorted(sites)),3)):
            source=~f.site.isin(held)
            train=f[source & (f.target_time<train_end)]
            cal=f[source & (f.time>=dev_end) & (f.target_time<cal_end)]
            test=f[~source & (f.time>=cal_end) & (f.target_time<stop)]
            for s in held:
                ref=test[(test.site==s)&(test.condition=='reference')]
                counts.append(dict(site=s,seed=seed,fold=fold,origins=len(ref),days=ref.time.dt.normalize().nunique()))
            if test.empty: continue
            y=test.y.to_numpy()
            for model in ('persistence','level','anchor'):
                for method,p,lo,hi in predictions(train,cal,test,model,seed):
                    scores=pd.DataFrame(dict(site=test.site,condition=test.condition,coverage=(lo<=y)&(y<=hi),
                                             width=hi-lo,mae=abs(p-y),interval_score=hi-lo+20*(np.maximum(lo-y,0)+np.maximum(y-hi,0))))
                    cell=scores.groupby(['site','condition']).mean().reset_index()
                    rows.append(cell.assign(model=model,method=method,seed=seed,fold=fold))
            print(city,h,seed,fold,flush=True)
    out=OUT/city
    pd.concat(rows,ignore_index=True).to_csv(out/f'cells_{h}.csv',index=False)
    pd.DataFrame(counts).to_csv(out/f'origins_{h}.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('city',choices=['melbourne','sfpark'])
    parser.add_argument('horizon',choices=[30,60,120],type=int)
    args=parser.parse_args()
    run(args.city,args.horizon)
