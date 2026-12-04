"""Run the frozen 60-minute comparison on a pre-normalized, independently sourced dataset."""
import argparse, hashlib, json, os, sys
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','2');os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
import numpy as np
import pandas as pd
from prepare_external import hashfile
from compare_external import compare
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'frozen'))
import experiment as level
import experiment_anchored as anchor

def check_frozen():
    for line in (ROOT/'frozen/SHA256SUMS').read_text().splitlines():
        expected,name=line.split(); actual=hashfile(ROOT/'frozen'/name)
        if actual!=expected:raise ValueError('Frozen model changed: '+name)

def select_panel(d,begin,stop):
    d=d[(d.time>=pd.Timestamp(begin))&(d.time<pd.Timestamp(stop))].copy()
    # Closest actual observation within ±2 min of half-hour grid, never interpolate.
    d['grid']=d.time.dt.round('30min');d['distance']=(d.time-d.grid).abs().dt.total_seconds(); d=d[d.distance<=120].sort_values(['site','grid','distance','time']).drop_duplicates(['site','grid'])
    sites=sorted(d.site.unique(),key=lambda s:hashlib.sha256(('phase4-v1:'+s).encode()).hexdigest()); chosen=sites[:30]
    if len(chosen)<6:raise ValueError('Fewer than six available sites; inadequate held-out evaluation.')
    return d[d.site.isin(chosen)].drop(columns=['grid','distance']).sort_values(['site','time']),chosen

def validate_predictions(p):
    cols=['y','prediction','lower','upper','width','score','error']; a=p[cols].to_numpy()
    if not np.isfinite(a).all():raise ValueError('Nonfinite predictions')
    if ((p.lower>p.upper)|(p.lower<0)|(p.upper>1)|(p.width<0)).any():raise ValueError('Frozen implementation generated invalid interval bounds; stop and version a correction before interpreting external results.')

def main():
    q=argparse.ArgumentParser();q.add_argument('--csv',type=Path,required=True);q.add_argument('--out',type=Path,required=True);q.add_argument('--begin',required=True);q.add_argument('--stop',required=True);q.add_argument('--source',required=True);a=q.parse_args();check_frozen()
    if (pd.Timestamp(a.stop)-pd.Timestamp(a.begin))!=pd.Timedelta(days=42):raise ValueError('Primary analysis uses a fixed 42-day window')
    provenance=a.csv.with_suffix('.provenance.json');
    if not provenance.exists():raise ValueError('Missing input provenance; use prepare_external.py')
    prov=json.loads(provenance.read_text());
    if prov['normalized_sha256']!=hashfile(a.csv):raise ValueError('Normalized input hash mismatch')
    if a.out.exists():raise ValueError('Output directory already exists; preserve previous results')
    d,audit=level.load_csv(a.csv);d,sites=select_panel(d,a.begin,a.stop);a.out.mkdir(parents=True)
    receipt = dict(source=a.source, input_provenance=prov, audit=audit, sites=sites,
                   selected_rows=len(d), begin=a.begin, stop=a.stop,
                   models=(ROOT/'frozen/SHA256SUMS').read_text(), pandas=pd.__version__,
                   numpy=np.__version__, sklearn=level.sklearn.__version__)
    (a.out/'panel.json').write_text(json.dumps(receipt, indent=2))
    outputs={name:[] for name in ['level','anchor']}; manifests=[]; counts=[]; all_metrics={name:[] for name in outputs}; effects={name:[] for name in outputs}
    for seed in (42,43,44):
        f=level.build(d,60,5,seed); times=np.sort(f.time.unique()); cut=pd.Timestamp(times[int(len(times)*.75)]); test=f[(f.time>=cut)&(f.condition=='reference')];
        for site in sites:counts.append({'site':site,'seed':seed,'reference_test_origins':int((test.site==site).sum()),'test_days':int(test.loc[test.site==site,'time'].dt.normalize().nunique())})
        pd.DataFrame(counts).to_csv(a.out/'test_origin_counts.csv', index=False)
        if set(test.site)!=set(sites):raise ValueError('At least one selected site has no eligible final test origin; report insufficiency, do not replace site')
        for fold,held in enumerate(np.array_split(np.random.default_rng(seed).permutation(np.array(sorted(sites))),3)):
            for name,model in [('level',level),('anchor',anchor)]:
                p,pt,m=model.run_fold(f,held,fold,60,seed)
                try:
                    validate_predictions(p)
                except ValueError as error:
                    invalid = (~np.isfinite(p[['y','prediction','lower','upper','width','score','error']]).all(axis=1)
                               | (p.lower > p.upper) | (p.lower < 0) | (p.upper > 1) | (p.width < 0))
                    failures = p.loc[invalid].groupby(['method','condition','domain']).size()
                    failures.rename('invalid_rows').to_csv(a.out/'invalid_predictions.csv')
                    raise ValueError(f'{name}, seed {seed}, fold {fold}: {error}') from error
                s,ss=model.summarize(p);outputs[name].append(ss);all_metrics[name].append(s);effects[name].append(model.effects(s));manifests.append(dict(model=name,**m));print(seed,fold,name,flush=True)
    for name in outputs:
        pd.concat(outputs[name]).to_csv(a.out/(name+'_site_metrics.csv'),index=False);pd.concat(all_metrics[name]).to_csv(a.out/(name+'_metrics.csv'),index=False);pd.concat(effects[name]).to_csv(a.out/(name+'_shift_effects.csv'),index=False)
    summary,cells=compare(pd.concat(outputs['level']),pd.concat(outputs['anchor']));summary.to_csv(a.out/'paired_summary.csv',index=False);cells.to_csv(a.out/'paired_cells.csv',index=False);pd.DataFrame(counts).to_csv(a.out/'test_origin_counts.csv',index=False)
    (a.out/'manifest.json').write_text(json.dumps(dict(source=a.source,input_provenance=prov,audit=audit,sites=sites,begin=a.begin,stop=a.stop,selected_rows=len(d),models=(ROOT/'frozen/SHA256SUMS').read_text(),splits=manifests,pandas=pd.__version__,numpy=np.__version__,sklearn=level.sklearn.__version__),indent=2));print('Completed external experiment',a.out)
if __name__=='__main__':main()
