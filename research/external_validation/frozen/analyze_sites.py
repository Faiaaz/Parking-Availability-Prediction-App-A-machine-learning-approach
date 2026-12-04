"""Paired, equal-site-weight sensitivity analysis of held-out-site metrics.
Bootstrap is conditional on fitted models and observed sites; overlapping training
sets and time dependence prevent interpreting it as a population guarantee.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def analyze(data, baseline='augmented_split', reps=10000, seed=314159):
    required={'domain','site','horizon','seed','fold','condition','method','coverage','width','interval_score'}
    if not required.issubset(data): raise ValueError(f'Missing columns: {required-set(data)}')
    d=data[data.domain.eq('unseen')].copy()
    keys=['horizon','site','seed','fold','condition','method']
    if d.duplicated(keys).any(): raise ValueError('Duplicate evaluation cells')
    vals=['coverage','width','interval_score']
    rows=[]; pairrows=[]; rng=np.random.default_rng(seed)
    for h,g in d.groupby('horizon'):
        # Equal weighting across corruption types, then repeats, then sites.
        # Keep matching fold/seed/condition cells for contrasts.
        bysite=g.groupby(['site','method'])[vals].mean().reset_index()
        for method,m in bysite.groupby('method'):
            rows.append(dict(horizon=h,method=method,sites=len(m),coverage=m.coverage.mean(),worst_site=m.coverage.min(),sites_at_90=int((m.coverage>=.9).sum()),width=m.width.mean(),interval_score=m.interval_score.mean()))
        b=g[g.method.eq(baseline)].drop(columns='method')
        cell=['site','seed','fold','condition']
        for method,m in g.groupby('method'):
            if method==baseline: continue
            paired=m.merge(b,on=cell,suffixes=('_m','_b'),validate='one_to_one')
            if len(paired)!=len(m) or len(paired)!=len(b): raise ValueError(f'Unmatched method cells: {method}, {h}')
            for v in vals: paired[v]=paired[v+'_m']-paired[v+'_b']
            dif=paired.groupby('site')[vals].mean()
            arr=dif.to_numpy(); n=len(arr)
            if n<2: raise ValueError('Need at least two sites')
            samples=arr[rng.integers(0,n,(reps,n))].mean(axis=1)
            for i,v in enumerate(vals):
                lo,hi=np.quantile(samples[:,i],[.025,.975]);pairrows.append(dict(horizon=h,method=method,baseline=baseline,metric=v,sites=n,delta=arr[:,i].mean(),conditional_bootstrap_low=lo,conditional_bootstrap_high=hi))
    return pd.DataFrame(rows),pd.DataFrame(pairrows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--metrics',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--baseline',default='augmented_split');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    s,c=analyze(pd.read_csv(a.metrics),a.baseline);s.to_csv(a.out/'heldout_site_summary.csv',index=False);c.to_csv(a.out/'paired_site_sensitivity.csv',index=False);print(s.to_string(index=False))
