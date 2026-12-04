import unittest
import numpy as np
import pandas as pd
from experiment import build, quantile, nearest_index, effects, load_csv
import tempfile
from pathlib import Path

class Tests(unittest.TestCase):
    def test_finite_sample_quantile(self):
        self.assertEqual(quantile(np.arange(1,10)),9)
        self.assertTrue(np.isinf(quantile([1,2])))
    def test_reference_pairing_and_causality(self):
        t=pd.date_range('2024-01-01',periods=16,freq='30min')
        d=pd.DataFrame(dict(site='A',time=t,capacity=100,rate=np.arange(16)/20))
        f=build(d,30,5,42,('reference','delay60','drop30'))
        self.assertTrue((f.target_time>f.time).all())
        self.assertEqual(f.groupby(['site','time']).y.nunique().max(),1)
        self.assertEqual(f.groupby(['site','time']).size().min(),3)
        x=f[(f.time==t[5])&(f.condition=='delay60')].iloc[0]
        self.assertAlmostEqual(x['last'],.15);self.assertEqual(x.age,60)
        # Future mutations do not affect inputs of a previous origin.
        d.loc[d.time>t[5],'rate']=.99
        g=build(d,30,5,42,('reference','delay60','drop30'))
        cols=['last','previous','mean','age','fraction','spread','change','missing']
        np.testing.assert_allclose(f[f.time==t[5]][cols],g[g.time==t[5]][cols])
    def test_irregular_target(self):
        t=pd.to_datetime(['2024-01-01 08:00:30','2024-01-01 08:26:00','2024-01-01 09:05:00','2024-01-01 10:00:00'])
        d=pd.DataFrame(dict(site='A',time=t,capacity=100,rate=[.1,.2,.3,.4]));f=build(d,30,5,42,('reference',))
        self.assertEqual(len(f),1);self.assertAlmostEqual(f.y.iloc[0],.2)
    def test_invalid_duplicate(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'d.csv';pd.DataFrame({'site':['A']*5,'time':['2024-01-01','2024-01-01','2024-01-02','2024-01-02','2024-01-03'],'capacity':[10]*5,'occupancy':[2,2,3,4,11]}).to_csv(p,index=False)
            d,a=load_csv(p);self.assertEqual(len(d),1);self.assertEqual(a['exact_duplicates'],1);self.assertEqual(a['conflicting_rows'],2)
    def test_shift_decomposition(self):
        a=pd.DataFrame([dict(seed=42,fold=0,horizon=60,method='x',domain=d,condition=c,coverage=v) for d,c,v in [('seen','reference',.9),('seen','drop10',.8),('unseen','reference',.7),('unseen','drop10',.5)]])
        # effects accepts complete scenario pairs; other scenarios skipped.
        x=effects(a).iloc[0];self.assertAlmostEqual(x.quality,-.1);self.assertAlmostEqual(x.location,-.2);self.assertAlmostEqual(x.interaction,-.1)
if __name__=='__main__':unittest.main()
