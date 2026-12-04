import unittest
import pandas as pd
from analyze_sites import analyze
class SiteAnalysisTests(unittest.TestCase):
    def data(self):
        return pd.DataFrame([dict(domain='unseen',site=s,horizon=60,seed=42,fold=i,condition='reference',method=m,coverage=v+(0.1 if m=='new' else 0),width=.2,interval_score=.3) for i,(s,v) in enumerate([('A',.6),('B',.8)]) for m in ['augmented_split','new']])
    def test_paired_difference(self):
        _,d=analyze(self.data(),reps=100);r=d[d.metric.eq('coverage')].iloc[0];self.assertAlmostEqual(r.delta,.1);self.assertAlmostEqual(r.conditional_bootstrap_low,.1);self.assertAlmostEqual(r.conditional_bootstrap_high,.1)
    def test_missing_cell(self):
        with self.assertRaises(ValueError): analyze(self.data().iloc[:-1],reps=100)
    def test_duplicate(self):
        d=self.data();
        with self.assertRaises(ValueError): analyze(pd.concat([d,d.iloc[:1]]),reps=100)
