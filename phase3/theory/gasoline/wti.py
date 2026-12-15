"""T2W alternative upstream-cost diagnostic. No alternate acceptance pathway."""
import argparse
import json

import numpy as np
import pandas as pd
import xlrd

from t2 import HERE
from t2 import DATA, SPOT, REG, prices, read_table, evaluate, estimate, sha


def design(retail, daily):
    grid=pd.date_range('1993-01-01','2017-12-31',freq='W-MON')
    r=retail.reindex(grid)
    q=daily[daily.index.weekday<5].dropna().RWTC
    # t-3 cutoff, 11-day lookback from cutoff; the oldest allowed print is t-14.
    ix=grid-pd.Timedelta(days=3)
    q=q.reindex(ix,method='ffill',tolerance=pd.Timedelta(days=11)).set_axis(grid)/10/42
    changes=r.diff()/10
    x=changes[REG]
    d=changes.NUS
    z=np.sort(x.to_numpy(),axis=1)
    z=np.maximum(z[:,1],0)+np.minimum(z[:,3],0)
    frame=pd.DataFrame({'y':d.shift(-1),'constant':1.,'Z':z,'d':d},index=grid)
    for j in range(1,4):
        frame['d'+str(j)]=d.shift(j)
    phase=(grid-pd.Timestamp('1993-01-01')).days*(2*np.pi/365.2425)
    frame['sin']=np.sin(phase)
    frame['cos']=np.cos(phase)
    models={'AR':['constant','d','d1','d2','d3','sin','cos']}
    frame['wti_gap']=q-r.NUS/10
    frame['wti_change']=q.diff()
    frame['wti_lag']=q.diff().shift(1)
    frame['wti_change_abs']=frame.wti_change.abs()
    frame['wti_lag_abs']=frame.wti_lag.abs()
    models['cost']=models['AR']+['wti_gap','wti_change','wti_lag','wti_change_abs','wti_lag_abs']
    frame['ad']=d.abs()
    for k in REG:
        frame[k]=x[k]
        frame['a'+k]=x[k].abs()
    models['regional']=models['cost']+REG+['a'+k for k in REG]+['ad']
    frame['median']=x.median(axis=1)
    frame['direction']=np.sign(x).sum(axis=1)
    frame['dispersion']=x.std(axis=1,ddof=0)
    models['matched']=models['regional']+['median','direction','dispersion']
    models['T2']=models['matched']+['Z']
    return frame.dropna(),models


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fetch',action='store_true')
    ap.add_argument('--initial-lock-only',action='store_true')
    args=ap.parse_args()
    for file in ['code.sha256','wti.sha256','wticode.sha256','diagnostic.sha256']:
        for line in (HERE/file).read_text().splitlines():
            h,name=line.split()
            if sha(HERE/name)!=h:
                raise ValueError(file+' mismatched')
    retail,gas=prices(fetch=args.fetch)
    raw=xlrd.open_workbook(str(DATA/SPOT),on_demand=True)
    wti=read_table(raw,'Data 1',['RWTC'])
    wti.to_csv(DATA/'wti.csv',index_label='date',float_format='%.0f',lineterminator='\n')
    meta={'hash':sha(DATA/'wti.csv'),'count':len(wti),'unit':'thousandths USD/barrel'}
    if args.initial_lock_only:
        if sha(DATA/SPOT)!={k:v for v,k in [x.split() for x in (HERE/'raw.sha256').read_text().splitlines()]}['private/'+SPOT]:
            raise ValueError('Changed container during initial WTI lock')
        with (HERE/'wti_extract.json').open('x') as f:
            f.write(json.dumps(meta,indent=2)+'\n')
    else:
        if json.loads((HERE/'wti_extract.json').read_text())!=meta:
            raise ValueError("WTI history changed")
        # Forensic-only original T2 eligibility, without scoring that design.
        from t2 import features
        d,m=features(retail,gas)
        p=np.flatnonzero(d.index.year>=2003)
        ranks={}
        for k,cols in m.items():
            ranks[k]={'rank_at_400':int(np.linalg.matrix_rank(d[cols].iloc[:400])),
                      'columns':len(cols),'rank_all':int(np.linalg.matrix_rank(d[cols]))}
        original={'decision':'T2 ineligible; no comparative scores','initial_n':int(p[0]),
                  'dev_rows':len(p),'eligible_after_n_floor':int((p>=400).sum()),'ranks':ranks,
                  'spread_abs_redundant': {c:bool((d[c]<0).all()) for c in ['RGCgap','Y35NYgap']}}
        (HERE/'T2_preflight.json').write_text(json.dumps(original,indent=2)+'\n')
        frame,models=design(retail,wti)
        pred,summary,count=estimate(frame,models)
        result=evaluate(pred)
        result.update(internal_key='T2 denotes the regional statistic under WTI, NOT primary T2',
                      decision='T2W is a descriptive sensitivity only; no advancement',
                      initial_n=count,models=summary)
        pred.to_csv(DATA/'wti_diagnostic.csv',index_label='date')
        (HERE/'T2W_results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        print(original)
        print({k:result[k] for k in ['n','active','start','end','MAE','RMSE','gates','final_slope','positive_fraction','initial_n']})
