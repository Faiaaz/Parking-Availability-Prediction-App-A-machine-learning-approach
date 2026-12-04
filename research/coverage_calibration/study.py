"""60-minute coverage sweep. Fit source models and freeze all bands before scoring targets."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2 = ROOT.parent / 'external_validation_v2'
sys.path.insert(0, str(V2))
from common import DATA, V1, check_frozen, hashfile, level
from panel import boundaries
import numpy as np
import pandas as pd

OUT = ROOT / 'results'
LEVELS = (80, 85, 90, 95)
METHODS = ('pooled', 'signed', 'quality', 'site_max')
METRICS = ['coverage', 'width', 'score', 'mae']


def load_panel(city):
    out = OUT / city
    out.mkdir(exist_ok=True, parents=True)
    if city == 'birmingham':
        path = ROOT.parents[1] / 'data/raw/dataset.csv'
        receipt = ROOT.parent / 'uncertainty_calibration/birmingham/results/manifest.json'
        assert hashfile(path) == json.loads(receipt.read_text())['sha256']
        d, _ = level.load_csv(path)
        times = np.sort(d.time.unique())
        cuts = [pd.Timestamp(times[int(len(times)*q)]) for q in (.45,.60,.75)]
        return d, cuts, None
    path = DATA / (city+'.csv')
    receipt = V1/'results'/city/'panel.json'
    assert hashfile(path) == json.loads(receipt.read_text())['input_provenance']['normalized_sha256']
    selection = pd.read_csv(V2/'results'/city/'selection.csv', dtype={'site':str})
    fresh = selection[selection.eligible & ~selection.previously_inspected & ~selection.selected].copy()
    fresh['rank6'] = fresh.site.map(lambda s: hashlib.sha256(('coverage-v1:'+s).encode()).hexdigest())
    holdout = fresh.sort_values('rank6').site.head(30).tolist()
    assert len(holdout)==30
    selection['role'] = np.select([selection.selected,selection.site.isin(holdout)],['source','confirmation'],default='excluded')
    selection.to_csv(out/'site_roles.csv',index=False)
    d,_ = level.load_csv(path)
    begin,a,b,c,stop=boundaries(city)
    d=d[d.site.isin(selection.loc[selection.role!='excluded','site']) & d.time.between(begin,stop,inclusive='left')].copy()
    d['grid']=d.time.dt.round('30min')
    d['distance']=(d.time-d.grid).abs().dt.total_seconds()
    d=d[d.distance<=120].sort_values(['site','grid','distance','time']).drop_duplicates(['site','grid'])
    return d,[a,b,c],holdout


def splits(f,cuts,held):
    a,b,c=cuts
    source=~f.site.isin(held)
    edges=[a,a+(b-a)/3,a+2*(b-a)/3,b,c]
    parts=[f[source & (f.target_time<a)]]
    for start,stop in zip(edges,edges[1:]):
        parts.append(f[source & (f.time>=start) & (f.target_time<stop)])
    return (*parts,f[~source & (f.time>=c)])


def point_model(name,train,seed):
    if name=='persistence':
        return lambda d:d['last'].to_numpy()
    anchored=name=='anchor'
    target=train.y-train['last'] if anchored else train.y
    fit=level.reg(seed).fit(train[level.FEATURES],target)
    def predict(d):
        offset=d['last'].to_numpy() if anchored else 0.
        return np.clip(fit.predict(d[level.FEATURES])+offset,0,1)
    return predict


def upper(x,tail_per_200):
    """Finite-sample upper order statistic, bounded residuals handled at projection."""
    v=np.sort(np.asarray(x))
    if not len(v) or not np.isfinite(v).all():
        raise ValueError('Empty or nonfinite calibration residuals')
    rank=((len(v)+1)*(200-tail_per_200)+199)//200
    return v[rank-1] if rank<=len(v) else np.inf


def offsets(residual,scale,sites,nominal):
    tail=100-nominal
    absolute=np.abs(residual)
    pooled=upper(absolute,2*tail)
    groups=pd.Series(absolute).groupby(np.asarray(sites))
    largest=max((upper(g,2*tail) for _,g in groups if len(g)>=50),default=pooled)
    normalized=upper(absolute/scale,2*tail)
    return dict(pooled=(-pooled,pooled),signed=(-upper(-residual,tail),upper(residual,tail)),
                quality=(-normalized,normalized),site_max=(-largest,largest))


def band(method,parameters,p,scale):
    l,u=parameters[method]
    weight=scale if method=='quality' else 1.
    lo,hi=np.clip(p+l*weight,0,1),np.clip(p+u*weight,0,1)
    if not ((lo<=hi)&np.isfinite(lo)&np.isfinite(hi)).all():
        raise ValueError('Invalid physical interval')
    return lo,hi


def choose(dev_stats,nominal):
    feasible=[m for m in METHODS if dev_stats[m][0]>=nominal/100]
    if feasible:
        return min(feasible,key=lambda m:dev_stats[m][1])
    return min(METHODS,key=lambda m:(-dev_stats[m][0],dev_stats[m][1]))


def diagnose(test,p):
    err=test.y.to_numpy()-p
    groups={'condition':test.condition,'age':pd.cut(test.age,[-1,10,45,90,181]),
            'history':pd.cut(test.fraction,[-.1,0,.5,.99,1.01]),
            'occupancy':pd.cut(test.y,[-.01,.25,.5,.75,1.01]),'site':test.site}
    results=[]
    for field,values in groups.items():
        stats=pd.DataFrame({'group':np.asarray(values).astype(str),'residual':err,'abs_error':abs(err)})
        g=stats.groupby('group')
        table=g.agg(n=('residual','size'),mean_residual=('residual','mean'),mae=('abs_error','mean'))
        for q in (.05,.5,.95):table[f'q{q:g}']=g.residual.quantile(q)
        results.append(table.reset_index().assign(field=field))
    return pd.concat(results,ignore_index=True)


def evaluate(parts,model,seed):
    train,dev_fit,dev_cal,dev_select,cal,test=parts
    predict=point_model(model,train,seed)
    scale_fit=level.reg(seed).fit(dev_fit[level.QUALITY],abs(dev_fit.y-predict(dev_fit)))
    def features(d):
        return predict(d),np.maximum(.005,scale_fit.predict(d[level.QUALITY]))
    # Only source labels enter calibration and selection.
    pc,sc=features(cal)
    pd0,sd0=features(dev_cal)
    pv,sv=features(dev_select)
    frozen={}
    decisions=[]
    for n in LEVELS:
        provisional=offsets(dev_cal.y.to_numpy()-pd0,sd0,dev_cal.site,n)
        stats={}
        for m in METHODS:
            l,u=band(m,provisional,pv,sv)
            grid=pd.DataFrame(dict(site=dev_select.site,condition=dev_select.condition,
                                   coverage=(l<=dev_select.y)&(dev_select.y<=u),width=u-l))
            means=grid.groupby(['site','condition']).mean().groupby('site').mean().mean()
            stats[m]=(means.coverage,means.width)
        selected=choose(stats,n)
        frozen[n]=(offsets(cal.y.to_numpy()-pc,sc,cal.site,n),selected)
        for m,(coverage,width) in stats.items():
            decisions.append(dict(nominal=n,method=m,selected=m==selected,dev_coverage=coverage,dev_width=width))
    p,scale=features(test)
    diagnostics=diagnose(test,p)
    rows=[]
    for n,(params,selected) in frozen.items():
        for m in METHODS:
            l,u=band(m,params,p,scale)
            y=test.y.to_numpy()
            score=u-l+200/(100-n)*(np.maximum(l-y,0)+np.maximum(y-u,0))
            grid=pd.DataFrame(dict(site=test.site,condition=test.condition,coverage=(l<=y)&(y<=u),
                                   width=u-l,score=score,mae=abs(y-p)))
            cell=grid.groupby(['site','condition']).mean().reset_index().assign(nominal=n,method=m)
            rows.append(cell)
            if m==selected: rows.append(cell.assign(method='dev_selected'))
    return pd.concat(rows),pd.DataFrame(decisions),diagnostics


def run(city):
    check_frozen()
    d,cuts,holdout=load_panel(city)
    truth=d.set_index(['site','time']).rate
    out=OUT/city
    outputs={'cells':[],'decisions':[],'diagnostics':[]}
    counts=[]
    for seed in (42,43,44):
        f=level.build(d,60,5,seed)
        np.testing.assert_array_equal(truth.reindex(pd.MultiIndex.from_frame(f[['site','target_time']])).to_numpy(),f.y)
        groups=f.groupby(['site','time'])
        assert groups.condition.nunique().eq(8).all() and groups.target_time.nunique().eq(1).all()
        folds=[holdout] if holdout else np.array_split(np.random.default_rng(seed).permutation(sorted(d.site.unique())),3)
        for i,held in enumerate(folds):
            parts=splits(f,cuts,held)
            test=parts[-1]
            for s in held:
                ref=test[(test.site==s)&(test.condition=='reference')]
                counts.append(dict(seed=seed,fold=i,site=s,origins=len(ref),days=ref.time.dt.normalize().nunique()))
            for model in ('persistence','level','anchor'):
                for key,values in zip(outputs,evaluate(parts,model,seed)):
                    outputs[key].append(values.assign(model=model,seed=seed,fold=i))
            print(city,seed,i,flush=True)
    for k,v in outputs.items():pd.concat(v,ignore_index=True).to_csv(out/(k+'.csv'),index=False)
    pd.DataFrame(counts).to_csv(out/'origins.csv',index=False)
    (out/'boundaries.json').write_text(json.dumps([str(x) for x in cuts])+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('city',choices=['birmingham','sfpark','melbourne'])
    run(parser.parse_args().city)
