from pathlib import Path
import json,hashlib
import pandas as pd
import numpy as np
from test_rules import stats,fit,boot
P=Path(__file__).resolve().parent;D=P/'state_input'
groups={81:'CT ME MA NH RI VT',82:'NJ NY PA',83:'IL IN MI OH WI',84:'IA KS MN MO NE ND SD',
85:'DE DC FL GA MD NC SC VA WV',86:'AL KY MS TN',87:'AR LA OK TX',88:'AZ CO ID MT NV NM UT WY',
89:'AK CA HI OR WA'}
a=pd.read_csv(D/'ar539.csv',usecols=['st','rptdate','c2','c3','c8'])
a['rptdate']=pd.to_datetime(a.rptdate,errors='coerce');a['c2']=pd.to_datetime(a.c2,errors='coerce')
l=pd.read_csv(D/'laus_division.tsv',sep='\t',skipinitialspace=True)
l.columns=l.columns.str.strip()
ids={'LASRD'+str(k)+'0000000000003':k for k in groups}
l['division']=l.series_id.str.strip().map(ids)
l=l[l.division.notna()&l.period.str.match(r'^M(0[1-9]|1[0-2])$')]
assert l.division.nunique()==9
l['month']=pd.PeriodIndex.from_fields(year=l.year,month=l.period.str[1:].astype(int),freq='M')
l['u']=pd.to_numeric(l.value,errors='coerce')
frames=[]
for div,states in groups.items():
 g=a[a.st.isin(states.split())].copy()
 size=len(states.split());assert g.st.nunique()==size
 def agg(name,date):
  return g.dropna(subset=[name,date]).sort_values('rptdate').drop_duplicates(['st',date],keep='last').groupby(date)[name].sum(min_count=size).dropna()
 I=agg('c3','rptdate');C=agg('c8','c2')
 w=pd.concat([I,C],axis=1).sort_index()
 w=w.reindex(pd.date_range(w.index.min(),w.index.max(),freq='W-SAT'))
 w=w.where(w>0)
 I=w.c3.rolling(4).mean();C=w.c8.rolling(4).mean();Q=(C/I).shift(4)
 cap=lambda p:np.log(p).clip(-np.log(2.),np.log(2.))
 x=cap(I/I.shift(52));p=cap(Q/Q.shift(52));c=cap(C/C.shift(52))
 d=pd.DataFrame({'i':x,'p':p,'ip':x*p,'c':c})
 d.index=d.index.to_period('M');d=d.groupby(level=0).tail(1)
 u=l[l.division.eq(div)].set_index('month').u.sort_index()
 u=u.reindex(pd.period_range(u.index.min(),u.index.max(),freq='M'))
 d['mom']=u-u.shift(3);d['y']=u.shift(-6)-u;d['division']=div
 frames.append(d.dropna().reset_index(names='month'))
df=pd.concat(frames,ignore_index=True)
models={'No change':None,'Momentum':['mom'],'Initial only':['mom','i'],
    'Matched additive':['mom','i','p'],'Recent initial and continuing claims':['mom','i','c'],
    'Claims-pressure':['mom','i','p','ip']}
def test(held):
 tr=df[df.month.between('1988-01','2014-06')&~df.division.isin(held)]
 te=df[df.month.between('2015-01','2024-12')&df.division.isin(held)].copy()
 assert len(te)>60 and len(tr)>1000
 for n,k in models.items():te[n]=0. if k is None else np.c_[np.ones(len(te)),te[k]]@fit(tr[k],tr.y)
 delta=abs(te.y-te['Matched additive'])-abs(te.y-te['Claims-pressure'])
 grouped=delta.groupby(te.month).mean().sort_index()
 return dict(n_test=len(te),n_train=len(tr),
     held=sorted(held),metrics={n:stats(te.y,te[n]) for n in models},
     gain=float(grouped.mean()),ci95_month=boot(grouped,12),
     beta=dict(zip(['intercept','mom','i','p','ip'],map(float,fit(tr[models['Claims-pressure']],tr.y))))),te
primary,te=test({81,83,88})
res={'primary':primary,'leave_one_division_out':{str(k):test({k})[0] for k in groups},
     'coverage':{str(k):int(len(f)) for k,f in df.groupby('division')}}
te.to_csv(P/'division_heldout_forecasts.csv',index=False)
df.to_csv(P/'division_feature_panel.csv',index=False)
(P/'division_results.json').write_text(json.dumps(res,indent=2))
print(primary)
