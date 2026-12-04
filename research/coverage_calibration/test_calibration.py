import unittest
import numpy as np
import pandas as pd
from study import upper,offsets,band,choose,splits,METHODS

class CalibrationTests(unittest.TestCase):
    def test_finite_sample_tail_and_support(self):
        self.assertEqual(upper(np.arange(19),10),18)
        self.assertEqual(upper(np.arange(18),10),np.inf)
        with self.assertRaises(ValueError):upper([np.nan],10)
        l,u=band('pooled',{'pooled':(-np.inf,np.inf)},np.array([0.,1.]),np.ones(2))
        np.testing.assert_array_equal(l,[0,0])
        np.testing.assert_array_equal(u,[1,1])

    def test_nested_signed_and_symmetric_bands(self):
        err=np.linspace(-.1,.5,200)
        p=np.array([0.,.65,1.])
        previous={m:(p+1,p-1) for m in METHODS}
        for n in [80,85,90,95]:
            params=offsets(err,np.linspace(.1,.4,200),np.repeat(['a','b'],100),n)
            for m in METHODS:
                l,u=band(m,params,p,np.full(3,.2))
                self.assertTrue((l<=u).all() and (l<=previous[m][0]).all() and (u>=previous[m][1]).all())
                previous[m]=l,u

    def test_selector_feasibility(self):
        s=dict(pooled=(.89,.10),quality=(.90,.15),signed=(.91,.18),site_max=(.97,.5))
        self.assertEqual(choose(s,90),'quality')
        self.assertEqual(choose(s,99),'site_max')

    def test_split_label_purge_and_permanent_holdout(self):
        times=pd.date_range('2020-01-01',periods=1000,freq='30min')
        f=pd.concat([pd.DataFrame(dict(site=s,time=times,target_time=times+pd.Timedelta(hours=1))) for s in ['a','b']])
        a,b,c=times[[450,600,750]]
        parts=splits(f,[a,b,c],['b'])
        for part in parts[:-1]:self.assertEqual(set(part.site),{'a'})
        for earlier,later in zip(parts,parts[1:]):
            self.assertLess(earlier.target_time.max(),later.time.min())
        self.assertEqual(set(parts[-1].site),{'b'})
