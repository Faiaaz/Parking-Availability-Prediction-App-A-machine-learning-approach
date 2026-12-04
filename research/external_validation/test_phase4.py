import unittest
import pandas as pd
from prepare_external import normalize_snapshots,aggregate_events
from run_external import check_frozen,validate_predictions,select_panel
from compare_external import compare
class TestPhase4(unittest.TestCase):
    def test_frozen(self):check_frozen()
    def test_availability(self):
        d=pd.DataFrame({'s':['a']*4,'t':['2020-01-01','2020-01-01','2020-01-02','2020-01-02'],'c':[10]*4,'a':[3,3,4,5]}); z,a=normalize_snapshots(d,'s','t','c','a','available');self.assertEqual(z.occupancy.tolist(),[7]);self.assertEqual(a['conflict_rows'],2)
    def test_events_missing_and_overlap(self):
        d=pd.DataFrame({'b':['a','a','b','b'],'s':['2020-01-01 00:00','2020-01-01 01:00','2020-01-01 00:00','2020-01-01 00:30'],'e':['2020-01-01 00:30','2020-01-01 01:30','2020-01-01 01:30','2020-01-01 01:00'],'v':['Y','N','N','Y']});m=pd.DataFrame({'bay':['a','b'],'site':['s','s']});z,a=aggregate_events(d,m,'b','s','e','v','Y','N','2020-01-01','2020-01-01 02:00');self.assertEqual(z.occupancy.tolist(),[1,0]);self.assertEqual(z.capacity.tolist(),[2,2])
    def test_invalid_interval(self):
        p=pd.DataFrame(dict(y=[.5],prediction=[.5],lower=[0.],upper=[-.1],width=[-.1],score=[1.],error=[0.]));self.assertRaises(ValueError,validate_predictions,p)
    def test_pair_mismatch(self):
        x=pd.DataFrame(dict(site=['a'],seed=[42],fold=[0],horizon=[60],method=['cqr'],domain=['unseen'],condition=['reference'],coverage=[.9],width=[.2],interval_score=[.3],mae=[.1]));self.assertRaises(ValueError,compare,x,x)
    def test_panel_time_grid(self):
        d=pd.DataFrame([dict(site=str(i),time=pd.Timestamp('2020-01-01')+pd.Timedelta(minutes=m),capacity=5,rate=.5) for i in range(6) for m in [0,1,10,30]]);x,s=select_panel(d,'2020-01-01','2020-01-02');self.assertEqual(len(x),12);self.assertEqual(len(s),6)
if __name__=='__main__':unittest.main()
