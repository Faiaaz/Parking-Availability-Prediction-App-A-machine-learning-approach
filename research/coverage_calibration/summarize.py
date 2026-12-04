"""Bootstrap whole held-out sites jointly across calibration and predictor comparisons."""
import sys
import numpy as np
import pandas as pd
from study import OUT,METRICS,LEVELS

def bootstrap_frame(sites,weights):
    d=sites.to_numpy()
    means=d.mean(axis=0)
    low,high=np.quantile(weights@d,[.025,.975],axis=0)
    return {key+suffix:float(v) for j,key in enumerate(METRICS)
            for suffix,v in [('',means[j]),('_low',low[j]),('_high',high[j])]}

def summarize(city):
    out=OUT/city
    cells=pd.read_csv(out/'cells.csv',dtype={'site':str})
    counts=pd.read_csv(out/'origins.csv',dtype={'site':str})
    keys=['site','seed','fold','condition','nominal','model','method']
    assert not cells.duplicated(keys).any()
    g=cells.groupby(keys[:3]).size()
    assert g.eq(8*4*3*5).all()
    assert set(g.index)==set(counts[counts.origins>0].set_index(keys[:3]).index)
    assert np.isfinite(cells[METRICS]).all().all()
    rows=[];pairs=[]
    for label,group in [('all',cells),*cells.groupby('condition')]:
        for n in LEVELS:
            subset=group[group.nominal.eq(n)]
            tables={(model,method):t.groupby('site')[METRICS].mean().sort_index()
                    for (model,method),t in subset.groupby(['model','method'])}
            ns=len(next(iter(tables.values())))
            weights=np.random.default_rng(314159).multinomial(ns,np.full(ns,1/ns),10000)/ns
            for (model,method),t in tables.items():
                rows.append(dict(nominal=n,model=model,method=method,condition=label,sites=ns,
                                 worst_coverage=t.coverage.min(),sites_at_target=t.coverage.ge(n/100).sum(),
                                 **bootstrap_frame(t,weights)))
                for other in [(model,'pooled'),(model,'site_max'),('persistence',method),('level',method)]:
                    if other==(model,method):continue
                    diff=t-tables[other]
                    assert diff.notna().all().all()
                    pairs.append(dict(nominal=n,model=model,method=method,condition=label,
                                      reference_model=other[0],reference_method=other[1],**bootstrap_frame(diff,weights)))
    pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
    pd.DataFrame(pairs).drop_duplicates().to_csv(out/'paired.csv',index=False)
if __name__=='__main__':
    summarize(sys.argv[1])
