import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent
a=argparse.ArgumentParser()
a.add_argument('--input',type=Path,default=P.parent/'data'/'annual.csv')
a.add_argument('--output',type=Path,default=P)
o=a.parse_args()
d=pd.read_csv(o.input)
need=['iso3','year','gdp_growth','credit_gap_q4','private_dsr_q4']
assert set(need).issubset(d),d.columns.tolist()
d=d[need].dropna(subset=['iso3','year']).rename(columns={'gdp_growth':'g','credit_gap_q4':'b0','private_dsr_q4':'v0'})
d['year']=d.year.astype(int)
assert not d.duplicated(['iso3','year']).any()
assert d.iso3.str.fullmatch('[A-Z0-9]{3}').all()
f=[]
for c,p in d.groupby('iso3'):
 q=p.set_index('year').reindex(range(1980,2025));q['iso3']=c
 q['predtrend']=q.g.shift().rolling(5).median()
 q['gprev']=q.g.shift(1)
 q['stress']=q.v0-q.v0.shift().rolling(5).median()
 q['credit']=q.b0.clip(lower=0);q['burden']=q.stress.clip(lower=0);q['product']=q.credit*q.burden
 q['outcome']=q.g.shift(-1);q['target_year']=q.index+1
 f.append(q.reset_index(names='origin'))
cols=['iso3','origin','target_year','predtrend','g','gprev','stress','b0','credit','burden','product','outcome']
d=pd.concat(f)[cols].dropna()
d['held']=d.iso3.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest(),16)%5==0)
tr=d[d.target_year.le(2010)&~d.held];te=d[d.target_year.between(2011,2024)].copy()
assert len(tr)>=100 and te.iso3.nunique()>=18 and te[te.held].iso3.nunique()>=3
models={'Matched additive':['predtrend','g','credit','burden'],
 'Signed dynamics':['predtrend','g','gprev','b0','stress'],
 'Debt-service interaction':['predtrend','g','credit','burden','product']}
co={}
for k,cs in models.items():
 X=np.c_[np.ones(len(tr)),tr[cs]];y=tr.outcome.to_numpy()
 b=least_squares(lambda b:X@b-y,np.linalg.lstsq(X,y,rcond=None)[0],loss='huber',f_scale=3.)
 assert b.success
 te[k]=np.c_[np.ones(len(te)),te[cs]]@b.x
 co[k]=dict(zip(['intercept']+cs,map(float,b.x)))
te['No change in growth']=te.g
te['Country trend']=te.predtrend
checks=['Matched additive','Signed dynamics','Debt-service interaction','No change in growth','Country trend']
cand='Debt-service interaction';base='Matched additive'
def get(p):
 r={k:{'mae':float(abs(p.outcome-p[k]).mean()),'rmse':float(np.sqrt(((p.outcome-p[k])**2).mean()))} for k in checks}
 g={k:1-r[cand]['mae']/r[k]['mae'] for k in checks}
 return {'n':len(p),'countries':p.iso3.nunique(),'metrics':r,'relative_mae_gain':g}
rng=np.random.default_rng(1068);B=6000
te['effect']=abs(te.outcome-te[base])-abs(te.outcome-te[cand])
gg=te.groupby('iso3').effect.agg(['sum','size']).to_numpy()
ij=rng.integers(len(gg),size=(B,len(gg)));a0=gg[ij].sum(axis=1)
cg=te.groupby('target_year').effect.agg(['sum','size']).sort_index().to_numpy()
ij=(rng.integers(len(cg),size=(B,math.ceil(len(cg)/3),1))+np.arange(3))%len(cg)
a1=cg[ij.reshape(B,-1)[:,:len(cg)]].sum(axis=1)
band=lambda a:list(map(float,np.quantile(a[:,0]/a[:,1],[.025,.975])))
fi=get(te);ho=get(te[te.held])
res={'training_n':len(tr),'training_countries':int(tr.iso3.nunique()),'models':co,'all':fi,
     'country_holdout':ho,'holdout_iso3':sorted(te[te.held].iso3.unique()),'pre2020':get(te[te.target_year.lt(2020)]),
     '2020_24':get(te[te.target_year.ge(2020)]),'country_cluster_ci95':band(a0),'calendar_block_ci95':band(a1),
     'source_sha256':hashlib.sha256(o.input.read_bytes()).hexdigest()}
res['meets_gate']=bool(co[cand]['product']<0 and min(v for k,v in fi['relative_mae_gain'].items() if k!=cand)>=.01
  and ho['relative_mae_gain'][base]>0 and min(res['country_cluster_ci95'][0],res['calendar_block_ci95'][0])>0)
o.output.mkdir(parents=True,exist_ok=True)
(o.output/'results.json').write_text(json.dumps(res,indent=2))
te.to_csv(o.output/'predictions.csv',index=False)
print(json.dumps(res,indent=2))
