"""Fixed paired site analysis; no selection by test outcomes."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
KEY=['site','seed','fold','horizon','method','domain','condition']; METRICS=['coverage','width','interval_score','mae']; EXPECTED={'reference','drop10','drop30','burst','burst_daytime','delay60','noise05','noise10'}
def compare(level,anchor,horizons=(60,)):
    level=level[level.horizon.isin(horizons)]; anchor=anchor[anchor.horizon.isin(horizons)]
    a=anchor.query("domain=='unseen' and method=='cqr'"); b=level.query("domain=='unseen' and method=='cqr'"); j=a.merge(b,on=KEY,validate='one_to_one',suffixes=('_anchor','_level'),how='outer',indicator=True)
    if j.empty or not j._merge.eq('both').all():raise ValueError('Unmatched/empty CQR cells')
    if not j.groupby(['site','seed','horizon']).condition.agg(set).map(lambda x:x==EXPECTED).all():raise ValueError('Incomplete scenario cells')
    if not np.isfinite(j[[v+'_'+m for v in METRICS for m in ('level','anchor')]].to_numpy()).all():raise ValueError('Nonfinite metrics')
    for v in METRICS:j[v+'_delta']=j[v+'_anchor']-j[v+'_level']
    rows=[]
    for h,g in j.groupby('horizon'):
        groups=[('all',g)]+list(g.groupby('condition'))
        for condition,t in groups:
            cols=[v+'_'+m for v in METRICS for m in ('level','anchor','delta')]; s=t.groupby('site')[cols].mean(); arr=s.to_numpy(); rng=np.random.default_rng(314159); boot=arr[rng.integers(0,len(s),(10000,len(s)))].mean(axis=1)
            for v in METRICS:
                col=cols.index(v+'_delta');rows.append(dict(horizon=h,condition=condition,sites=len(s),metric=v,level=s[v+'_level'].mean(),anchor=s[v+'_anchor'].mean(),delta=s[v+'_delta'].mean(),conditional_low=np.quantile(boot[:,col],.025),conditional_high=np.quantile(boot[:,col],.975)))
    return pd.DataFrame(rows),j.drop(columns='_merge')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--level',required=True);p.add_argument('--anchor',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);s,j=compare(pd.read_csv(a.level),pd.read_csv(a.anchor));s.to_csv(a.out/'paired_summary.csv',index=False);j.to_csv(a.out/'paired_cells.csv',index=False)
