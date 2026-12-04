"""Select sites from early reference availability and reserve previous panels."""
import hashlib
import json

import numpy as np
import pandas as pd
from common import DATA, OUT, V1, hashfile, level


def boundaries(city):
    start = pd.Timestamp("2013-06-13" if city == "sfpark" else "2019-01-01")
    grid = pd.date_range(start, periods=42*48, freq="30min")
    return [start, *(grid[int(len(grid)*q)] for q in (.45,.60,.75)), start+pd.Timedelta(days=42)]


def eligible_counts(times, start, stop):
    t = times[(times>=start) & (times<stop)].to_numpy(dtype="datetime64[s]").astype("int64")
    if not len(t):
        return 0,0,0.
    idx = level.nearest_index(t,t+3600)
    valid = (idx>np.arange(len(t))) & (abs(t[idx]-t-3600)<=300)
    return int(valid.sum()),len(np.unique(t[valid]//86400)), len(t)/((stop-start)/pd.Timedelta(minutes=30))


def prepare(city):
    old = json.loads((V1/'results'/city/'panel.json').read_text())
    raw=DATA/(city+'.csv')
    if hashfile(raw)!=old['input_provenance']['normalized_sha256']:
        raise ValueError("Phase 4 input fingerprint mismatch")
    d,_=level.load_csv(raw)
    universe=set(d.site)
    prior=set(old['sites'])
    if city=='melbourne':
        mapping=pd.read_csv(DATA/'melbourne_bay_blocks.csv',dtype=str)
        universe.update(mapping.site)
        pilot=pd.read_csv(DATA.parent/'v2/melbourne_sample.csv',usecols=['BayId'],dtype=str)
        prior.update(mapping.loc[mapping.bay.isin(pilot.BayId),'site'])
    else:
        pilot=pd.read_csv(DATA.parent/'v2/harvard_prefix.tab',sep=';',usecols=['segmentid'],dtype=str)
        prior.update(pilot.segmentid.dropna())
    start,train_end,dev_end,cal_end,stop=boundaries(city)
    d=d[d.time.between(start,stop,inclusive='left')].copy()
    d['grid']=d.time.dt.round('30min')
    d['distance']=(d.time-d.grid).abs().dt.total_seconds()
    d=d[d.distance<=120].sort_values(['site','grid','distance','time']).drop_duplicates(['site','grid'])
    groups={s:g.time for s,g in d.groupby('site')}
    rows=[]
    for s in sorted(universe):
        t=groups.get(s,pd.Series(dtype='datetime64[ns]'))
        row={'site':s,'previously_inspected':s in prior}
        eligible=True
        for label,a,b in [('train',start,train_end),('dev',train_end,dev_end)]:
            n,days,fraction=eligible_counts(t,a,b)
            row.update({label+'_origins':n,label+'_days':days,label+'_complete':fraction})
            eligible &= n>=30 and days>=5 and fraction>=.5
        row['eligible']=eligible
        row['rank']=hashlib.sha256(('phase5-v1:'+s).encode()).hexdigest()
        rows.append(row)
    audit=pd.DataFrame(rows)
    chosen=audit[audit.eligible & ~audit.previously_inspected].sort_values('rank').site.head(30).tolist()
    audit['selected']=audit.site.isin(chosen)
    audit['reason']=np.select([audit.previously_inspected,~audit.eligible,~audit.selected],
                              ['prior panel/pilot','early coverage threshold','hash rank'],default='selected')
    out=OUT/city
    out.mkdir(exist_ok=True)
    audit.to_csv(out/'selection.csv',index=False)
    if len(chosen)<6: raise ValueError('Insufficient eligible new sites')
    return d.loc[d.site.isin(chosen)].sort_values(['site','time']),chosen
