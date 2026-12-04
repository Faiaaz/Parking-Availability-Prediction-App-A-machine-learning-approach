"""Equal-site estimands and paired facility bootstrap with a common draw per contrast."""
import numpy as np
import pandas as pd
from common import OUT

METRICS=['coverage','width','interval_score','mae']

def summarize(city,h):
    data=pd.read_csv(OUT/city/f'cells_{h}.csv',dtype={'site':str})
    counts=pd.read_csv(OUT/city/f'origins_{h}.csv',dtype={'site':str})
    assert set(counts.seed)=={42,43,44} and not counts.duplicated(['seed','site']).any()
    expected=counts[counts.origins>0].set_index(['site','seed','fold']).index
    cell=['site','seed','fold','condition','model','method']
    assert not data.duplicated(cell).any()
    assert set(data.groupby(cell[:3]).size().index)==set(expected)
    assert data.groupby(cell[:3]).size().eq(8*3*3).all()
    assert np.isfinite(data[METRICS]).all().all()
    assert data.width.between(0,1).all() and data.coverage.between(0,1).all()
    summary=[]; pairs=[]
    for condition, group in [('all',data),*data.groupby('condition')]:
        for method,g in group.groupby('method'):
            models={}
            for model,m in g.groupby('model'):
                sites=m.groupby('site')[METRICS].mean().sort_index()
                models[model]=sites
                draws=np.random.default_rng(314159).integers(len(sites),size=(10000,len(sites)))
                boot=sites.to_numpy()[draws].mean(axis=1)
                row=dict(horizon=h,condition=condition,method=method,model=model,sites=len(sites),
                         worst_site_coverage=sites.coverage.min(),worst_site=sites.coverage.idxmin(),
                         sites_at_90=int(sites.coverage.ge(.9).sum()))
                for j,key in enumerate(METRICS):
                    row.update({key:sites[key].mean(),key+'_low':np.quantile(boot[:,j],.025),key+'_high':np.quantile(boot[:,j],.975)})
                summary.append(row)
            for model,base in [('anchor','level'),('anchor','persistence'),('level','persistence')]:
                delta=models[model]-models[base]
                assert delta.notna().all().all()
                boot=delta.to_numpy()[draws].mean(axis=1)
                for j,key in enumerate(METRICS):
                    pairs.append(dict(horizon=h,condition=condition,method=method,model=model,baseline=base,metric=key,
                                      delta=delta[key].mean(),low=np.quantile(boot[:,j],.025),high=np.quantile(boot[:,j],.975)))
    return summary,pairs

if __name__=='__main__':
    for city in ['sfpark','melbourne']:
        rows=[]; paired=[]
        for h in (60,30,120):
            s,p=summarize(city,h)
            rows.extend(s);paired.extend(p)
        pd.DataFrame(rows).to_csv(OUT/city/'summary.csv',index=False)
        pd.DataFrame(paired).to_csv(OUT/city/'paired.csv',index=False)
