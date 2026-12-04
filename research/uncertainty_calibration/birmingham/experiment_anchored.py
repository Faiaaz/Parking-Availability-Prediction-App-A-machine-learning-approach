"""Research prototype: paired quality-shift calibration. Python 3.10+.
No network required for --demo; real CSVs must be supplied for real evaluation.
"""
import argparse, hashlib, json, math, platform
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

CONDITIONS = ('reference','drop10','drop30','burst','delay60','noise05','noise10','burst_daytime')
CONTEXT = ['sin_hour','cos_hour','sin_day','cos_day','log_capacity']
QUALITY = ['age','fraction','spread','change','missing']
FEATURES = CONTEXT + ['last','previous','mean'] + QUALITY
ALPHA=.1

def load_csv(path):
    d=pd.read_csv(path).rename(columns={'SystemCodeNumber':'site','LastUpdated':'time','Capacity':'capacity','Occupancy':'occupancy'})
    required={'site','time','capacity','occupancy'}
    if not required.issubset(d): raise ValueError(f'Required columns: {required}')
    n=len(d); d=d.dropna(subset=['site']).copy(); d.site=d.site.astype(str)
    d.time=pd.to_datetime(d.time,errors='coerce'); d.capacity=pd.to_numeric(d.capacity,errors='coerce'); d.occupancy=pd.to_numeric(d.occupancy,errors='coerce')
    d=d.dropna(subset=['time','capacity','occupancy']); d=d[(d.capacity>0)&d.occupancy.between(0,d.capacity)]
    valid=len(d); d=d.drop_duplicates(['site','time','capacity','occupancy']); exact=len(d)
    # Conflicting readings are not reliable reference targets.
    d=d[~d.duplicated(['site','time'],keep=False)].copy(); d['rate']=d.occupancy/d.capacity
    return d.sort_values(['site','time']),dict(raw=n,valid=valid,exact_duplicates=valid-exact,conflicting_rows=exact-len(d),clean=len(d),sites=d.site.nunique())

def demo_data(seed):
    rng=np.random.default_rng(seed); t=pd.date_range('2024-01-01',periods=42*24*2,freq='30min'); hour=t.hour.to_numpy()+t.minute.to_numpy()/60
    out=[]
    for i in range(12):
        cap=100+20*i; phase=rng.normal(0,.8); amp=rng.uniform(.12,.35); base=rng.uniform(.30,.62)
        eps=rng.normal(0,.025+(i%3)*.018,len(t)); ar=np.zeros(len(t))
        for j in range(1,len(t)): ar[j]=.75*ar[j-1]+eps[j]
        rate=np.clip(base+amp*np.cos((hour-13+phase)*np.pi/12)+ar+.04*(t.dayofweek.to_numpy()<5),0,1)
        keep=rng.random(len(t))>.035
        out.append(pd.DataFrame({'site':f'S{i:02}','time':t[keep],'capacity':cap,'occupancy':np.round(rate[keep]*cap)}))
    d=pd.concat(out,ignore_index=True);d['rate']=d.occupancy/d.capacity
    return d,dict(raw=len(d),clean=len(d),sites=12,synthetic=True)

def nearest_index(t,wanted):
    j=np.searchsorted(t,wanted); a=np.clip(j-1,0,len(t)-1); b=np.clip(j,0,len(t)-1)
    return np.where(abs(t[a]-wanted)<=abs(t[b]-wanted),a,b)

def build(d,h,tolerance,seed,conditions=CONDITIONS):
    """Reference targets fixed across all interventions; source readings only at or before origin.
    Delay uses a constant arrival lag. Drops are applied to streams, not independently to rows.
    """
    frames=[]
    for si,(site,g) in enumerate(d.groupby('site',sort=True)):
        g=g.sort_values('time'); t=g.time.to_numpy(dtype='datetime64[s]').astype('int64'); r=g.rate.to_numpy(); cap=g.capacity.to_numpy()
        # Match in seconds to preserve ordering at sub-minute resolution in these datasets.
        idx=nearest_index(t,t+h*60); good=(idx>np.arange(len(t)))&(abs(t[idx]-t-h*60)<=tolerance*60)
        origin=np.flatnonzero(good); targets=idx[origin]
        if len(origin)==0: continue
        for ci,condition in enumerate(conditions):
            rng=np.random.default_rng(np.random.SeedSequence([seed,si,ci])); keep=np.ones(len(t),bool); delay=0; noise=0
            if condition.startswith('drop'): keep=rng.random(len(t))>=int(condition[4:])/100
            if condition=='burst':
                # Fixed 120-minute outage blocks; random start per day, independent of occupancy.
                days=t//86400; unique,inv=np.unique(days,return_inverse=True); starts=rng.integers(0,1321,len(unique))*60; keep=~((t%86400>=starts[inv])&(t%86400<starts[inv]+7200))
            if condition=='burst_daytime':
                days=t//86400; unique,inv=np.unique(days,return_inverse=True); starts=rng.integers(480,871,len(unique))*60; keep=~((t%86400>=starts[inv])&(t%86400<starts[inv]+7200))
            if condition=='delay60': delay=60
            if condition.startswith('noise'): noise=int(condition[5:])/100
            st=t[keep]; sr=np.clip(r[keep]+rng.normal(0,noise,keep.sum()),0,1); arrival=st+delay*60
            if len(st)==0: continue
            # Vectorized causal windows, mathematically equivalent to row-wise construction.
            end=np.searchsorted(arrival,t[origin],side='right'); start=np.searchsorted(st,t[origin]-10800,side='left')
            count=np.maximum(0,end-start); valid=count>0
            last=np.where(valid,sr[np.clip(end-1,0,len(sr)-1)],.5)
            prev=np.where(count>1,sr[np.clip(end-2,0,len(sr)-1)],last)
            age=np.where(valid,np.minimum(180,(t[origin]-st[np.clip(end-1,0,len(st)-1)])/60),180)
            ps=np.r_[0,np.cumsum(sr)]; ps2=np.r_[0,np.cumsum(sr**2)]
            mean=np.where(valid,(ps[end]-ps[start])/np.maximum(count,1),.5)
            var=np.maximum(0,(ps2[end]-ps2[start])/np.maximum(count,1)-mean**2)
            spread=np.where(count>1,np.sqrt(var),0.)
            ts=g.time.iloc[origin]; hour=ts.dt.hour.to_numpy()+ts.dt.minute.to_numpy()/60; day=ts.dt.day_of_week.to_numpy()
            frames.append(pd.DataFrame(dict(site=site,time=ts.to_numpy(),target_time=g.time.iloc[targets].to_numpy(),condition=condition,y=r[targets],sin_hour=np.sin(hour*np.pi/12),cos_hour=np.cos(hour*np.pi/12),sin_day=np.sin(day*2*np.pi/7),cos_day=np.cos(day*2*np.pi/7),log_capacity=np.log(cap[origin]),last=last,previous=prev,mean=mean,age=age,fraction=np.minimum(1,count/7),spread=spread,change=abs(last-prev),missing=(~valid).astype(float))))
    if not frames: raise ValueError('No eligible targets; check sampling frequency/horizons.')
    return pd.concat(frames,ignore_index=True)[['site','time','target_time','condition','y']+FEATURES]

def quantile(x,alpha=ALPHA):
    x=np.sort(np.asarray(x,float)); k=math.ceil((len(x)+1)*(1-alpha)); return float(x[k-1]) if 0<k<=len(x) else float('inf')

def reg(seed,loss='squared_error',quant=None):
    kw={} if quant is None else {'quantile':quant}
    return HistGradientBoostingRegressor(loss=loss,max_iter=100,max_leaf_nodes=15,min_samples_leaf=35,l2_regularization=1,random_state=seed,**kw)

def group_age(d): return np.select([d.age<=10,d.age<=45,d.age<=90],[0,1,2],default=3)

def metrics(d,p,w,method,fold,h,seed):
    lo=np.maximum(0,p-w); hi=np.minimum(1,p+w); y=d.y.to_numpy(); hit=(y>=lo)&(y<=hi); width=hi-lo
    score=width+2/ALPHA*(np.maximum(lo-y,0)+np.maximum(y-hi,0))
    out=d[['site','time','target_time','condition','domain']].copy(); out['y']=y;out['prediction']=p;out['lower']=lo;out['upper']=hi;out['hit']=hit.astype(int);out['width']=width;out['score']=score;out['error']=abs(y-p);out['method']=method;out['fold']=fold;out['horizon']=h;out['seed']=seed
    return out

def run_fold(f,held,fold,h,seed):
    # Identical time cutoffs for both site groups, and target-time purging at every boundary.
    times=np.sort(f.time.unique()); a,b,c=[pd.Timestamp(times[int(len(times)*q)]) for q in (.45,.60,.75)]
    known=~f.site.isin(held)
    train=f[known&(f.time<a)&(f.target_time<a)].copy(); dev=f[known&(f.time>=a)&(f.target_time<b)].copy(); cal=f[known&(f.time>=b)&(f.target_time<c)].copy(); test=f[f.time>=c].copy()
    if min(map(len,(train,dev,cal,test)))<100: raise ValueError('Too few samples in time splits')
    test['domain']=np.where(test.site.isin(held),'unseen','seen')
    # One frozen predictor, with identical augmentation for all interval comparisons.
    model=reg(seed).fit(train[FEATURES],train.y-train['last'])
    for d in (dev,cal,test): d['p']=np.clip(d['last'].to_numpy()+model.predict(d[FEATURES]),0,1);d['res']=abs(d.y-d.p)
    # Clean context scale: independent from final calibration, no site identity.
    ref=dev[dev.condition=='reference']; base=reg(seed).fit(ref[CONTEXT],ref.res)
    def scale0(d): return np.maximum(.005,base.predict(d[CONTEXT]))
    # Strong baseline: directly estimate error magnitude on all augmented development examples.
    direct=reg(seed).fit(dev[FEATURES],dev.res)
    def scaled(d): return np.maximum(.005,direct.predict(d[FEATURES]))
    # Candidate: learn paired excess absolute error, cancelling origin-specific clean error.
    # Signed excess is retained in training (rather than truncating the paired labels).
    clean=ref[['site','time','res']].rename(columns={'res':'ref_res'}); pair=dev.merge(clean,on=['site','time'],validate='many_to_one')
    # Quality proxies available at prediction time; no true corruption label or future outcome input.
    delta=make_pipeline(StandardScaler(),Ridge(alpha=100)).fit(pair[QUALITY],pair.res-pair.ref_res)
    def paired(d): return np.maximum(.005,scale0(d)+np.maximum(0,delta.predict(d[QUALITY])))
    p=test.p.to_numpy(); results=[]
    def emit(name,w): results.append(metrics(test,p,np.asarray(w),name,fold,h,seed))
    emit('clean_split',quantile(cal.loc[cal.condition=='reference','res']))
    emit('augmented_split',quantile(cal.res))
    age_cal=group_age(cal); age_test=group_age(test); fallback=quantile(cal.res)
    emit('age_mondrian',np.array([quantile(cal.res[age_cal==i]) if (age_cal==i).sum()>=50 else fallback for i in range(4)])[age_test])
    for name,fn in [('context_scale',scale0),('direct_scale',scaled),('paired_scale',paired)]: emit(name,quantile(cal.res/fn(cal))*fn(test))
    # Exploratory transfer guard: max source-site quantile, with matching unscaled comparator.
    # It is conservative on the observed source sites, not a guarantee for unknown sites.
    for name,fn in [('site_max_split',lambda d:np.ones(len(d))),('site_max_paired',paired)]:
        cs=cal.assign(normalized=cal.res/fn(cal)); qs=[quantile(g.normalized) for _,g in cs.groupby('site') if len(g)>=50]
        emit(name,max(qs,default=quantile(cs.normalized))*fn(test))
    # Quantile regression conformalized on the same augmented calibration data.
    low=reg(seed,'quantile',.05).fit(train[FEATURES],train.y-train['last']); high=reg(seed,'quantile',.95).fit(train[FEATURES],train.y-train['last'])
    def bounds(d):
        x=d['last'].to_numpy()+low.predict(d[FEATURES]); z=d['last'].to_numpy()+high.predict(d[FEATURES]); return np.minimum(x,z),np.maximum(x,z)
    l,u=bounds(cal); q=quantile(np.maximum.reduce([l-cal.y.to_numpy(),cal.y.to_numpy()-u,np.zeros(len(cal))])); l,u=bounds(test); center=(l+u)/2
    cqr=metrics(test,center,(u-l)/2+q,'cqr',fold,h,seed);cqr['prediction']=p;cqr['error']=abs(test.y.to_numpy()-p); results.append(cqr)
    # Point baselines evaluated separately, at the same target origins.
    points=test[['site','time','condition','domain','y']].copy();points['persistence']=test['last']; points['model']=test.p;points['calendar']=np.clip(reg(seed).fit(train[CONTEXT],train.y).predict(test[CONTEXT]),0,1);points['fold']=fold;points['horizon']=h;points['seed']=seed
    return pd.concat(results,ignore_index=True),points,dict(fold=fold,horizon=h,seed=seed,held=sorted(held),cuts=[str(a),str(b),str(c)],n_train=len(train),n_dev=len(dev),n_cal=len(cal),n_test=len(test))

def summarize(p):
    cols=['seed','fold','horizon','method','domain','condition']; a=p.groupby(cols).agg(n=('hit','size'),coverage=('hit','mean'),width=('width','mean'),interval_score=('score','mean'),mae=('error','mean')).reset_index();a['coverage_gap']=abs(a.coverage-.9)
    # Give sites equal weight within fold/cell (do not mistake repeated observations for independent sites).
    s=p.groupby(cols+['site']).agg(coverage=('hit','mean'),width=('width','mean'),interval_score=('score','mean'),mae=('error','mean')).reset_index();macro=s.groupby(cols).agg(site_count=('site','size'),site_coverage=('coverage','mean'),worst_site_coverage=('coverage','min'),site_width=('width','mean'),site_interval_score=('interval_score','mean')).reset_index();return a.merge(macro,on=cols),s

def effects(a):
    idx=['seed','fold','horizon','method']; result=[]
    for cond in CONDITIONS[1:]:
        sub=a[a.condition.isin(['reference',cond])]; p=sub.pivot(index=idx,columns=['domain','condition'],values='coverage')
        if len(p.columns)!=4: continue
        x=p[('seen','reference')]; y=p[('seen',cond)]; z=p[('unseen','reference')]; w=p[('unseen',cond)]
        result.append(pd.DataFrame({'quality':y-x,'location':z-x,'interaction':w-z-y+x,'combined':w-x,'condition':cond}).reset_index())
    return pd.concat(result,ignore_index=True) if result else pd.DataFrame()

def main():
    ap=argparse.ArgumentParser(); src=ap.add_mutually_exclusive_group(required=True);src.add_argument('--csv',type=Path);src.add_argument('--demo',action='store_true');ap.add_argument('--out',type=Path,required=True);ap.add_argument('--horizons',nargs='+',type=int,default=[30,60,120]);ap.add_argument('--tolerance',type=int,default=5);ap.add_argument('--seeds',nargs='+',type=int,default=[42]);ap.add_argument('--folds',type=int,default=3);ap.add_argument('--save-predictions',action='store_true');a=ap.parse_args()
    if min(a.horizons)<=a.tolerance or a.tolerance<0 or a.folds<2: raise ValueError('Require horizon > tolerance >=0 and at least two folds')
    d,audit=demo_data(10) if a.demo else load_csv(a.csv); sites=np.array(sorted(d.site.unique()));
    if len(sites)<a.folds*2: raise ValueError('Need at least two held-out sites per fold')
    a.out.mkdir(parents=True,exist_ok=True); all_s=[];all_site=[];all_points=[];manifest=[]
    for seed in a.seeds:
        shuffled=np.random.default_rng(seed).permutation(sites); groups=np.array_split(shuffled,a.folds)
        for h in a.horizons:
            f=build(d,h,a.tolerance,seed); print('eligible reference origins',h,len(f[f.condition=='reference']),flush=True)
            for i,held in enumerate(groups):
                p,pt,m=run_fold(f,held,i,h,seed);s,ss=summarize(p);all_s.append(s);all_site.append(ss);manifest.append(m)
                for name in ['persistence','calendar','model']:
                    pt[name+'_ae']=abs(pt.y-pt[name])
                all_points.append(pt.groupby(['seed','fold','horizon','domain','condition']).agg(**{name+'_mae':(name+'_ae','mean') for name in ['persistence','calendar','model']}).reset_index())
                if a.save_predictions: p.to_csv(a.out/f'predictions_s{seed}_h{h}_f{i}.csv.gz',index=False)
                print('completed',seed,h,i,flush=True)
    summary=pd.concat(all_s,ignore_index=True); summary.to_csv(a.out/'metrics.csv',index=False);pd.concat(all_site,ignore_index=True).to_csv(a.out/'site_metrics.csv',index=False);pd.concat(all_points,ignore_index=True).to_csv(a.out/'point_baselines.csv',index=False);effects(summary).to_csv(a.out/'shift_effects.csv',index=False)
    (a.out/'manifest.json').write_text(json.dumps(dict(data='SYNTHETIC DEMONSTRATION' if a.demo else str(a.csv),sha256=None if a.demo else hashlib.sha256(a.csv.read_bytes()).hexdigest(),audit=audit,alpha=ALPHA,horizons=a.horizons,tolerance=a.tolerance,seeds=a.seeds,python=platform.python_version(),sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__,splits=manifest),indent=2))
if __name__=='__main__': main()
