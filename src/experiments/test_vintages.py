"""ALFRED original estimation-date replay of a pre-existing forecast spec."""
from pathlib import Path
import io, json, zipfile, hashlib
import numpy as np
import pandas as pd
from test_rules import fit,stats,boot
P=Path(__file__).resolve().parent
inputs=P/'vintage_input'
if not inputs.is_dir():inputs=P.parent/'MacroVintage'
names=['ICSA','CCSA','UNRATE']
data={}
for n in names:
 with zipfile.ZipFile(inputs/f'{n}_periods.zip') as z:
  b=z.read('obs._by_real-time_period.csv')
 d=pd.read_csv(io.BytesIO(b),parse_dates=['period_start_date','realtime_start_date','realtime_end_date'])
 d=d.rename(columns={'period_start_date':'obs','realtime_start_date':'start','realtime_end_date':'end','UNRATE':'UNRATE'})
 d[n]=pd.to_numeric(d[n],errors='coerce')
 data[n]=d
def date(t): return (t+1).start_time+pd.Timedelta(days=14)
def read(n,cutoff):
 d=data[n]
 x=d.loc[(d.start<=cutoff)&(d.obs<=cutoff)&(d.end.isna()|(d.end>=cutoff))].sort_values(['obs','start'])
 assert not x.obs.duplicated().any(),(n,str(cutoff))
 return x.set_index('obs')[n].dropna().sort_index()
def panel(cutoff):
 W=pd.concat([read('ICSA',cutoff),read('CCSA',cutoff)],axis=1).dropna()
 W=W.reindex(pd.date_range(W.index.min(),W.index.max(),freq='W-SAT'))
 m=lambda n,l,k:W[n].shift(l).rolling(k).mean()
 h=np.log(2.)
 x=np.log(m('ICSA',0,4)/m('ICSA',4,13)).clip(-h,h)
 p=np.log(m('CCSA',4,4)*m('ICSA',8,13)/(m('ICSA',4,4)*m('CCSA',8,13))).clip(-h,h)
 cg=np.log(m('CCSA',0,4)/m('CCSA',4,13)).clip(-h,h)
 f=pd.DataFrame({'i':x,'p':p,'ip':x*p,'c':cg})
 f['last_saturday']=f.index
 f.index=f.index.to_period('M')
 f=f.groupby(level=0).tail(1)
 term=f.index.to_timestamp(how='end').normalize()
 expected=term-pd.to_timedelta((term.weekday-5)%7,unit='D')
 match=(f.last_saturday.to_numpy()==expected.to_numpy())
 f=f.loc[match].drop(columns='last_saturday')
 u=read('UNRATE',cutoff);u.index=u.index.to_period('M')
 u=u.reindex(pd.period_range(u.index.min(),u.index.max(),freq='M'))
 f['u']=u;f['mom']=u-u.shift(3)
 for j in range(6):f['du'+str(j)]=u.diff().shift(j)
 f['y']=u.shift(-6)-u
 return f
models={'No change':None,'Unemployment AR':['du'+str(j) for j in range(6)],
    'Initial only':['mom','i'],'Additive distinct windows':['mom','i','p'],
    'Additive recent claims':['mom','i','c'],'Signed pressure interaction':['mom','i','p','ip']}
start=pd.Period('2010-03','M'); end=pd.Period('2024-12','M')
base=panel(date(start)).loc['1968-01':'2009-09'].dropna()
records=[]
missing=[]
for t in pd.period_range(start,end,freq='M'):
 x=panel(date(t))
 if t not in x.index or x.loc[t].drop(labels='y').isna().any():
  missing.append([str(t),'predictors unavailable']);continue
 target=read('UNRATE',date(t+6)).get((t+6).start_time,np.nan)
 if not np.isfinite(target):
  missing.append([str(t),'target not reported by cutoff']);continue
 row=x.loc[t].copy();row['y']=float(target)-float(row.u);row.name=t
 records.append(row)
d=pd.DataFrame(records)
out=[]
for t,row in d.iterrows():
 learn=pd.concat([base,d.loc[:t-6]])
 result={'origin':str(t),'information_cutoff':str(date(t).date()),'target_cutoff':str(date(t+6).date()),'actual_change':row.y,'n_train':len(learn)}
 assert learn.index.max()<=t-6
 for name,cols in models.items():
  result[name]=0. if cols is None else float(np.r_[1.,row[cols].to_numpy(dtype=float)]@fit(learn[cols],learn.y))
  if name=='Signed pressure interaction':result['interaction_coefficient']=float(fit(learn[cols],learn.y)[-1])
 out.append(result)
f=pd.DataFrame(out)
f.to_csv(P/'vintage_predictions.csv',index=False)
adv={}
for rival in models:
 if rival=='Signed pressure interaction':continue
 err=abs(f.actual_change-f[rival])-abs(f.actual_change-f['Signed pressure interaction'])
 adv[rival]={'mae_gain':float(err.mean()),'ci95_12m':boot(err,12),'relative_pct':float(100*err.mean()/abs(f.actual_change-f[rival]).mean())}
subs={}
for b,e in [('2010-03','2019-08'),('2019-09','2021-12'),('2022-01','2024-12')]:
 ss=f[f.origin.between(b,e)]
 subs[f'{b}–{e}']={'n':len(ss),'mae':{k:stats(ss.actual_change,ss[k])['mae'] for k in models}}
result={'forecast_origins':len(f),'excluded_origins':missing,'start':str(start),'end':str(end),'base_training_n':len(base),
        'metrics':{k:stats(f.actual_change,f[k]) for k in models},'gain_vs':adv,'subperiods':subs,
        'source_sha256':{n:hashlib.sha256((inputs/f'{n}_periods.zip').read_bytes()).hexdigest() for n in names}}
(P/'vintage_results.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
