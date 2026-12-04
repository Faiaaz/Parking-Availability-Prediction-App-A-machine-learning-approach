"""Replay the failing Phase 4 fold and instrument its residual quantile fits."""
import json
import numpy as np
import pandas as pd
from common import DATA, OUT, V1, level, anchor, select_panel, check_frozen

def trace():
    check_frozen()
    panel=json.loads((V1/'results/sfpark/panel.json').read_text())
    d,_=level.load_csv(DATA/'sfpark.csv')
    d,sites=select_panel(d,panel['begin'],panel['stop'])
    seed,fold=43,2
    held=np.array_split(np.random.default_rng(seed).permutation(sorted(sites)),3)[fold]
    f=level.build(d,60,5,seed)
    p,_,_=anchor.run_fold(f,held,fold,60,seed)
    bad=p.loc[p.lower.gt(p.upper)].squeeze()
    assert bad.site=='501012' and bad.condition=='noise10'
    times=np.sort(f.time.unique())
    a,b,c=[pd.Timestamp(times[int(len(times)*q)]) for q in (.45,.60,.75)]
    source=~f.site.isin(held)
    train=f[source & (f.time<a) & (f.target_time<a)]
    cal=f[source & (f.time>=b) & (f.target_time<c)]
    row=f[(f.site==bad.site)&(f.time==bad.time)&(f.condition==bad.condition)]
    models=[anchor.reg(seed,'quantile',q).fit(train[level.FEATURES],train.y-train['last']) for q in (.05,.95)]
    def quantiles(data):
        return np.array([m.predict(data[level.FEATURES]) for m in models])
    calibration=quantiles(cal)+cal['last'].to_numpy()
    residual=quantiles(row)[:,0]
    state=float(row['last'].iloc[0])
    lower,upper=np.sort(residual+state)
    adjustment=anchor.quantile(np.maximum.reduce([calibration.min(axis=0)-cal.y,cal.y-calibration.max(axis=0),np.zeros(len(cal))]))
    assert np.isclose(lower-adjustment,bad.lower,atol=1e-12,rtol=0)
    return dict(site=bad.site,time=str(bad.time),condition=bad.condition,fold=fold,seed=seed,
                state=state,residual_q05=residual[0],residual_q95=residual[1],
                quantiles_crossed=bool(residual[0]>residual[1]),calibration_crossings=int((calibration[0]>calibration[1]).sum()),
                calibration_rows=len(cal),adjustment=adjustment,raw_lower=lower-adjustment,raw_upper=upper+adjustment,
                legacy_lower=bad.lower,legacy_upper=bad.upper,legacy_width=bad.width)

if __name__=='__main__':
    (OUT/'sfpark_failure_trace.json').write_text(json.dumps(trace(),indent=2)+'\n')
