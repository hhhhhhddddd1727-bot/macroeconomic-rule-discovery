"""Audit all dates, features, coefficients, forecasts and intervals independently.
This program never imports the production analysis. Needs NumPy and pandas.
"""
import io, json, hashlib
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np

P=Path(__file__).resolve().parent
stats=json.loads((P/'results.json').read_text())
rows=[json.loads((P/name).read_text()) for name in ('training.json','forecast_calendar.json')]
assert hashlib.sha256((P/'D_VALIDATION_FROZEN.md').read_bytes()).hexdigest()==stats['protocol_sha256']=='0008dd41635376d2cc9132cb3319d1d775049b5f945bd9c1a6d003edfad5cee0'
byid={}
for name in ('UNEMPLOY','CLF16OV','UEMP15OV','UEMP27OV'):
    path=P/'periods'/(name+'.zip')
    with ZipFile(path) as z: contents=z.read('obs._by_real-time_period.csv')
    assert hashlib.sha256(contents).hexdigest()==stats['sources'][name]['csv_sha256']
    df=pd.read_csv(io.BytesIO(contents),parse_dates=['period_start_date','realtime_start_date','realtime_end_date'])
    df.columns=['obs','number','lo','hi']
    assert df.obs.dt.day.eq(1).all()
    df.hi=df.hi.fillna(pd.Timestamp('2099-12-31'))
    df=df.sort_values(['obs','lo']).reset_index(drop=True)
    same=df.obs==df.obs.shift()
    assert (df.hi.shift()[same]+pd.Timedelta(days=1)==df.lo[same]).all()
    byid[name]=df
# Derive joint availability from intersections of closed intervals, independently of event dates.
pairs=byid['UNEMPLOY'].dropna().merge(byid['CLF16OV'].dropna(),on='obs',suffixes=('_u','_f'))
pairs['starts']=pairs[['lo_u','lo_f']].max(axis=1)
pairs['ends']=pairs[['hi_u','hi_f']].min(axis=1)
pairs=pairs[(pairs.starts<=pairs.ends)&(pairs.starts<=pd.Timestamp('2026-12-15'))]
first=pairs.sort_values('starts').drop_duplicates('obs',keep='first').set_index('obs')
def history(v):
    raw=pd.DataFrame({k:d[d.lo.le(v)&d.hi.ge(v)].set_index('obs').number for k,d in byid.items()}).asfreq('MS')
    u=100*raw.UNEMPLOY/raw.CLF16OV
    raw['u']=u
    raw['m']=u.diff(3);raw['gap']=u-u.rolling(36).mean()
    raw['d_share']=raw.UEMP15OV/raw.UNEMPLOY;raw['l_share']=raw.UEMP27OV/raw.UNEMPLOY
    for j in range(6):raw['delta'+str(j)]=u.diff(1).shift(j)
    return raw
def check(x,y):
    np.testing.assert_allclose(x,y,atol=1.e-10,rtol=1.e-10)
C=['u','m','gap','d_share','l_share']+['delta'+str(i) for i in range(6)]
initial=history('2020-01-15')
kept=[]
for j,interval in enumerate([('1996-12','2019-06'),('2020-01','2026-05')]):
    grid=pd.date_range(*interval,freq='MS')
    assert list(grid.strftime('%Y-%m'))==[r['origin'] for r in rows[j]]
    allrows=[]
    for t,r in zip(grid,rows[j]):
        t1=t+pd.DateOffset(months=6)
        v=pd.Timestamp('2020-01-15') if j==0 else t+pd.DateOffset(months=1,days=14)
        assert str(v.date())==r['forecast_information_cutoff']
        assert str(t1.date())[:7]==r['endpoint']
        curr=initial if j==0 else history(v)
        inp=curr.reindex([t])[C].iloc[0].copy()
        if j==0:
            inp['actual']=initial.loc[t1,'u']-inp.u
            assert r['target_information_date']=='2020-01-15' and t1<=pd.Timestamp('2019-12-01')
        elif t1 in first.index:
            out=first.loc[t1]
            assert out.starts>v and str(out.starts.date())==r['target_information_date']
            inp['actual']=100*out.number_u/out.number_f-inp.u
        else:
            assert r['target_information_date'] is None
            inp['actual']=np.nan
        assert bool(inp.isna().any())==bool(r['excluded'])
        if not r['excluded']:
            check(inp.to_numpy(),[r[k] for k in inp.index])
            allrows.append(inp)
    kept.append(pd.DataFrame(allrows))

T,E=kept
assert len(T)==stats['train_n']==271 and len(E)==stats['n']['all']==67
assert len(E)>=55
scored=[r for r in rows[1] if not r['excluded']]
specs={'D':['m','d_share','l_share'],'momentum':['m'],'direct_AR6':C[-6:],'momentum_gap':['m','gap'],'drift':[]}
pred={'no_change':np.zeros(len(E))}
def mat(df,cols):return np.column_stack([np.ones(len(df)),df[cols].to_numpy()])
for k,cols in specs.items():
    Q,R=np.linalg.qr(mat(T,cols))
    coef=np.linalg.solve(R,Q.T@T.actual.to_numpy())
    check(coef,[stats['coefficients'][k][l] for l in ['intercept']+cols])
    pred[k]=mat(E,cols)@coef
for k,p in pred.items():
    check(p,[r['forecast_'+k] for r in scored])
    for name,flag in [('all',E.index.year>=2020),('2020',E.index.year==2020),('2021_onward',E.index.year>2020)]:
        assert int(flag.sum())==stats['n'][name]
        errors=E.actual.to_numpy()[flag]-p[flag]
        metrics=stats['metrics_pp'][name][k]
        check(np.mean(np.abs(errors)),metrics['mae'])
        check(np.linalg.norm(errors)/np.sqrt(len(errors)),metrics['rmse'])
        check(np.mean(errors),metrics['mean_actual_minus_forecast'])
# Reconstruct exact observed-origin circular blocks by sequential draws rather than array broadcasting.
n=len(E); rng=np.random.default_rng(1352026)
draws=[]
for b in range(5000):
    offsets=rng.integers(n,size=(n+11)//12)
    ix=[(i+j)%n for i in offsets for j in range(12)]
    draws.append(ix[:n])
passes=[]
for k,p in pred.items():
    if k=='D': continue
    d=np.abs(pred['D']-E.actual.to_numpy())-np.abs(p-E.actual.to_numpy())
    a=np.array(draws)
    vals=np.mean(d[a],axis=1)
    lo,hi=np.percentile(vals,[2.5,97.5])
    r=stats['paired'][k]
    check([lo,hi],r['ci95_12_observed_rows'])
    check(d.mean(),r['mae_D_minus_control'])
    check(-100*d.mean()/np.abs(E.actual.to_numpy()-p).mean(),r['relative_mae_reduction_pct'])
    if k!='drift':
        score=stats['metrics_pp']
        flags=[d.mean()<=-.02, r['relative_mae_reduction_pct']>=5,hi<0,
               score['all']['D']['rmse']<=score['all'][k]['rmse'],
               score['2021_onward']['D']['mae']<=score['2021_onward'][k]['mae']]
        assert [bool(x) for x in flags]==list(stats['required_criteria'][k].values())
        passes.append(bool(all(flags)))
assert bool(all(passes))==stats['acceptance_passed']
print('Rechecked all source hashes, active intervals, 271 training and 77 evaluation rows, 10 exclusions, target release dates, and lookbacks.')
print('Independent QR estimates, 402 forecasts, 54 period metrics, five paired intervals, and all acceptance criteria agree.')
print('Frozen rule accepted:',stats['acceptance_passed'])
