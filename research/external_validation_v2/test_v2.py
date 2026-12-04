import json
import unittest
import numpy as np
import pandas as pd
from common import OUT
from evaluate import physical_interval
from panel import eligible_counts

class IntegrityTests(unittest.TestCase):
    def test_actual_noise_failure(self):
        r=json.loads((OUT/'sfpark_failure_trace.json').read_text())
        self.assertEqual(r['condition'],'noise10')
        self.assertAlmostEqual(r['legacy_lower'],1.0004467023472048)
        self.assertLess(r['legacy_width'],0)
        self.assertEqual(physical_interval(r['raw_lower'],r['raw_upper'],0),(1.,1.))

    def test_order_projection_expansion(self):
        lo,hi=physical_interval([-.3,.9,.05],[ -.1,.1,.95],[0.,0.,.1])
        np.testing.assert_allclose(lo,[0,.1,0])
        np.testing.assert_allclose(hi,[0,.9,1])
        for bad in (-.01,np.inf,np.nan):
            with self.assertRaises(ValueError):
                physical_interval(.1,.9,bad)

    def test_future_rows_do_not_change_eligibility(self):
        t=pd.Series(pd.date_range('2019-01-01',periods=96,freq='30min'))
        before=t.iloc[:48]
        self.assertEqual(eligible_counts(t,t[0],t[48]),eligible_counts(before,t[0],t[48]))
