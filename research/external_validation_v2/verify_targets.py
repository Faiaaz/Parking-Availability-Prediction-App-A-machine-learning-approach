"""Independently replay measured occupancy for all selected sites and sparse blocks."""
import json
import zipfile
import numpy as np
import pandas as pd
from common import DATA, V1, OUT, hashfile
from panel import boundaries

def verify(city):
    provenance=json.loads((V1/'results'/city/'panel.json').read_text())['input_provenance']
    raw=DATA/provenance['raw_file']
    assert hashfile(raw)==provenance['raw_sha256']
    normalized=DATA/(city+'.csv')
    assert hashfile(normalized)==provenance['normalized_sha256']
    audit=pd.read_csv(OUT/city/'selection.csv',dtype={'site':str})
    sites=set(audit.loc[audit.selected,'site'])
    old=pd.read_csv(V1/'results'/city/'test_origin_counts.csv',dtype={'site':str})
    sites.update(old.loc[(old.test_days<5)|(old.reference_test_origins<30),'site'])
    if city=='sfpark':
        data=pd.read_csv(raw,sep=';',usecols=['timestamp','occupied','segmentid','capacity'],dtype={'segmentid':str})
        obs=data.loc[data.segmentid.isin(sites)&data.capacity.gt(0)&data.occupied.between(0,data.capacity)]
        rebuilt=obs.rename(columns={'segmentid':'site','timestamp':'time','occupied':'occupancy'}).copy()
        rebuilt['time']=pd.to_datetime(rebuilt.time)
    else:
        mapping=DATA/'melbourne_bay_blocks.csv'
        assert hashfile(mapping)==provenance['mapping_sha256']
        m=pd.read_csv(mapping,dtype=str).query('site in @sites')
        bay_ids=set(m.bay)
        parts=[]
        start,a,b,c,stop=boundaries(city)
        with zipfile.ZipFile(raw) as z,z.open('On-street_Car_Parking_Sensor_Data_-_2019.csv') as source:
            for chunk in pd.read_csv(source,chunksize=300000,usecols=['BayId','ArrivalTime','DepartureTime','VehiclePresent'],dtype='string'):
                sub=chunk[chunk.BayId.isin(bay_ids)].copy()
                for col in ['ArrivalTime','DepartureTime']:
                    sub[col]=pd.to_datetime(sub[col],format='%m/%d/%Y %I:%M:%S %p')
                parts.append(sub[(sub.ArrivalTime<stop)&(sub.DepartureTime>start)&(sub.DepartureTime>sub.ArrivalTime)&sub.VehiclePresent.isin(['true','false'])])
        records=pd.concat(parts).drop_duplicates()
        grid=pd.date_range(start,stop,freq='30min',inclusive='left')
        groups=dict(tuple(records.groupby('BayId')))
        frames=[]; diagnostics=[]
        for site,block in m.groupby('site'):
            missing=np.zeros(len(grid),int); overlap=missing.copy(); occupied=missing.copy()
            for bay in block.bay:
                events=groups.get(bay,records.iloc[:0])
                def active(events):
                    starts=np.sort(events.ArrivalTime.to_numpy())
                    ends=np.sort(events.DepartureTime.to_numpy())
                    return np.searchsorted(starts,grid,side='right')-np.searchsorted(ends,grid,side='right')
                total=active(events)
                missing+=(total==0); overlap+=(total>1)
                occupied+=active(events[events.VehiclePresent.eq('true')])
            known=(missing==0)&(overlap==0)
            frames.append(pd.DataFrame(dict(site=site,time=grid[known],occupancy=occupied[known],capacity=len(block))))
            for label,left,right in [('train',start,a),('dev',a,b),('cal',b,c),('test',c,stop)]:
                mask=(grid>=left)&(grid<right)
                diagnostics.append(dict(site=site,period=label,bays=len(block),grid=mask.sum(),complete=(mask&known).sum(),
                                        missing_bay=(mask&(missing>0)).sum(),overlapping_bay=(mask&(overlap>0)).sum()))
        rebuilt=pd.concat(frames)
        pd.DataFrame(diagnostics).to_csv(OUT/city/'bay_state_availability.csv',index=False)
    cols=['site','time','capacity','occupancy']
    expected=pd.read_csv(normalized,dtype={'site':str},parse_dates=['time'])
    expected=expected[expected.site.isin(sites)]
    def ordered(frame):
        return frame[cols].sort_values(cols[:2]).reset_index(drop=True)
    pd.testing.assert_frame_equal(ordered(expected),ordered(rebuilt),check_dtype=False,check_exact=True)
    receipt=dict(raw_sha256=provenance['raw_sha256'],normalized_sha256=provenance['normalized_sha256'],sites_checked=len(sites),observations_checked=len(rebuilt),mismatches=0)
    (OUT/city/'target_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':
    import sys
    verify(sys.argv[1])
