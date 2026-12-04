"""Matched descriptive site bootstrap comparing CQR variants at 60 minutes."""
import argparse
import pandas as pd
import numpy as np

def compare(level,anchor):
    q="horizon==60 and domain=='unseen' and method=='cqr'"
    b=level.query(q);a=anchor.query(q)
    j=a.merge(b,on=['site','seed','fold','condition'],suffixes=('_anchor','_level'),validate='one_to_one')
    if len(j)!=len(a) or len(j)!=len(b): raise ValueError('Unmatched cells')
    vals=['coverage','width','interval_score','mae']
    d=pd.DataFrame({v:j[v+'_anchor']-j[v+'_level'] for v in vals}); d['site']=j.site
    t=d.groupby('site').mean();rng=np.random.default_rng(314159);arr=t.to_numpy()
    boot=arr[rng.integers(0,len(t),(10000,len(t)))].mean(axis=1)
    return pd.DataFrame({'metric':vals,'delta':t.mean().values,'conditional_low':np.quantile(boot,.025,axis=0),'conditional_high':np.quantile(boot,.975,axis=0)})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--level',required=True);p.add_argument('--anchor',required=True);p.add_argument('--out',required=True);a=p.parse_args();compare(pd.read_csv(a.level),pd.read_csv(a.anchor)).to_csv(a.out,index=False)
