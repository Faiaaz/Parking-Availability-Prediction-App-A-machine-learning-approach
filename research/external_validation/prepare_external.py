"""Normalize independently sourced records; no imputation of targets."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

def hashfile(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def timestamps(s,fmt):
    t=pd.to_datetime(s,format=fmt,errors='coerce')
    if isinstance(t.dtype,pd.DatetimeTZDtype): raise ValueError('Convert timestamps to local civil time explicitly before normalization; document timezone/DST.')
    if not pd.api.types.is_datetime64_any_dtype(t): raise ValueError('Mixed timezones: normalize explicitly.')
    return t

def normalize_snapshots(d,site,time,capacity,count,kind,fmt=None):
    z=pd.DataFrame({'site':d[site].astype('string'),'time':timestamps(d[time],fmt),'capacity':pd.to_numeric(d[capacity],errors='coerce'),'count':pd.to_numeric(d[count],errors='coerce')})
    valid=z.site.notna()&z.time.notna()&np.isfinite(z.capacity)&np.isfinite(z['count'])&(z.capacity>0)&z['count'].between(0,z.capacity)
    z=z[valid].copy(); z['occupancy']=z['count'] if kind=='occupied' else z.capacity-z['count']; z=z.drop(columns='count'); n=len(z); z=z.drop_duplicates(); dup=n-len(z); n=len(z); z=z[~z.duplicated(['site','time'],keep=False)]
    return z.sort_values(['site','time']),{'raw':len(d),'invalid':int((~valid).sum()),'duplicates':dup,'conflict_rows':n-len(z),'retained':len(z)}

def aggregate_events(d,m,bay,start,end,state,occupied,vacant,begin,stop,fmt=None):
    """Map static bays to disjoint sites. At grid time require exactly one explicit state for every bay.
    No forward filling gaps, no treating missing states as vacant. Half-open event intervals.
    Input must include events starting before the window if they overlap it.
    """
    m=m[['bay','site']].astype('string').drop_duplicates();
    if m.isna().any().any() or m.bay.duplicated().any(): raise ValueError('Mapping requires unique bay and nonmissing site.')
    if occupied==vacant: raise ValueError('Distinct state codes required')
    t=pd.date_range(begin,stop,freq='30min',inclusive='left'); result=[]
    if len(t)<1: raise ValueError('Empty time grid')
    e=pd.DataFrame({'bay':d[bay].astype('string'),'start':timestamps(d[start],fmt),'end':timestamps(d[end],fmt),'state':d[state].astype('string')})
    valid=e.bay.notna()&e.start.notna()&e.end.notna()&(e.end>e.start)&e.state.isin([occupied,vacant]); e=e[valid].drop_duplicates(); groups={k:g for k,g in e.groupby('bay')}
    for site,g in m.groupby('site'):
        cap=len(g); known=np.zeros(len(t),int); occ=np.zeros(len(t),int)
        for b in g.bay:
            if b not in groups: continue
            x=groups[b]; l=np.searchsorted(t.to_numpy(),x.start.to_numpy(),side='left'); r=np.searchsorted(t.to_numpy(),x.end.to_numpy(),side='left')
            total=np.zeros(len(t)+1,int); occupied_counts=total.copy(); np.add.at(total,l,1); np.add.at(total,r,-1)
            mask=x.state.to_numpy()==occupied; np.add.at(occupied_counts,l[mask],1); np.add.at(occupied_counts,r[mask],-1)
            c=np.cumsum(total)[:-1]; o=np.cumsum(occupied_counts)[:-1]; known+=(c==1); occ+=((c==1)&(o==1))
        good=known==cap; result.append(pd.DataFrame({'site':site,'time':t[good],'capacity':cap,'occupancy':occ[good]}))
    if not result: raise ValueError('No mapped sites')
    out=pd.concat(result,ignore_index=True); return out,{'raw_events':len(d),'invalid_events':int((~valid).sum()),'mapped_sites':m.site.nunique(),'mapped_bays':len(m),'possible_grid_rows':len(t)*m.site.nunique(),'retained':len(out)}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='mode',required=True)
    for mode in ('snapshot','events'):
        q=sub.add_parser(mode); q.add_argument('--input',type=Path,required=True);q.add_argument('--out',type=Path,required=True);q.add_argument('--source',required=True);q.add_argument('--timezone',required=True);q.add_argument('--format');q.add_argument('--sep',default=',')
        if mode=='snapshot':
            for arg in ('site','time','capacity','count'):q.add_argument('--'+arg,required=True)
            q.add_argument('--kind',choices=['occupied','available'],required=True)
        else:
            q.add_argument('--mapping',type=Path,required=True)
            for arg in ('bay','start','end','state','occupied','vacant','begin','stop'):q.add_argument('--'+arg,required=True)
    a=p.parse_args(); d=pd.read_csv(a.input,sep=a.sep,dtype='string');
    if a.mode=='snapshot':z,audit=normalize_snapshots(d,a.site,a.time,a.capacity,a.count,a.kind,a.format)
    else:z,audit=aggregate_events(d,pd.read_csv(a.mapping,dtype='string'),a.bay,a.start,a.end,a.state,a.occupied,a.vacant,a.begin,a.stop,a.format)
    if z.empty:raise ValueError('No valid observations')
    a.out.parent.mkdir(parents=True,exist_ok=True);z.to_csv(a.out,index=False); a.out.with_suffix('.provenance.json').write_text(json.dumps({'source':a.source,'timezone':a.timezone,'raw_sha256':hashfile(a.input),'normalized_sha256':hashfile(a.out),'mapping_sha256':hashfile(a.mapping) if a.mode=='events' else None,'audit':audit,'parameters':{k:str(v) for k,v in vars(a).items()}},indent=2))
    print(audit)
if __name__=='__main__':main()
