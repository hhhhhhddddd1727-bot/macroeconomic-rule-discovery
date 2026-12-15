import json, hashlib, tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from test_rules import stats,fit,boot
P=Path(__file__).resolve().parent
D=P/'state_input'
codes=dict(AL='01',AK='02',AZ='04',AR='05',CA='06',CO='08',CT='09',DE='10',FL='12',GA='13',HI='15',ID='16',IL='17',IN='18',IA='19',KS='20',KY='21',LA='22',ME='23',MD='24',MA='25',MI='26',MN='27',MS='28',MO='29',MT='30',NE='31',NV='32',NH='33',NJ='34',NM='35',NY='36',NC='37',ND='38',OH='39',OK='40',OR='41',PA='42',RI='44',SC='45',SD='46',TN='47',TX='48',UT='49',VT='50',VA='51',WA='53',WV='54',WI='55',WY='56')
geo={'Northeast':'CT ME MA NH RI VT NJ NY PA','Midwest':'IL IN MI OH WI IA KS MN MO NE ND SD',
 'South':'DE FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX','West':'AK AZ CA CO HI ID MT NV NM OR UT WA WY'}
hold=set('AL CA CO IL MA MI NC NY TX WA'.split())
def frames():
 claims=pd.read_csv(D/'ar539.csv',usecols=['st','rptdate','c2','c3','c8'],low_memory=False)
 assert len(set(claims.st)&set(codes))==50,claims.st.nunique()
 claims=claims[claims.st.isin(codes)]
 for k in ['rptdate','c2']:claims[k]=pd.to_datetime(claims[k],errors='coerce')
 for k in ['c3','c8']:claims[k]=pd.to_numeric(claims[k],errors='coerce')
 l=pd.read_csv(D/'laus_sa.tsv',sep='\t',skipinitialspace=True)
 l.columns=l.columns.str.strip()
 ids={'LASST'+f+'0000000000003':s for s,f in codes.items()}
 l['st']=l.series_id.str.strip().map(ids);l=l[l.st.notna() & l.period.str.match(r'^M(0[1-9]|1[0-2])$')]
 assert l.st.nunique()==50,(l.st.nunique(),l.series_id.head().to_list())
 l['month']=pd.PeriodIndex.from_fields(year=l.year,month=l.period.str[1:].astype(int),freq='M')
 l['u']=pd.to_numeric(l.value,errors='coerce')
 pieces=[]
 quality={}
 for st in codes:
  w=claims[claims.st.eq(st)].sort_values('rptdate')
  I=w.dropna(subset=['rptdate','c3']).groupby('rptdate').c3.last()
  C=w.dropna(subset=['c2','c8']).groupby('c2').c8.last()
  assert len(I)>1850 and len(C)>1850,(st,len(I),len(C))
  z=pd.concat([I.rename('I'),C.rename('C')],axis=1).sort_index()
  z=z.reindex(pd.date_range(z.index.min(),z.index.max(),freq='W-SAT'))
  z=z.where(z>0)
  I=z.I.rolling(4).mean(); C=z.C.rolling(4).mean(); P0=(C/I).shift(4)
  lim=np.log(2.)
  x=np.log(I/I.shift(52)).clip(-lim,lim);p=np.log(P0/P0.shift(52)).clip(-lim,lim);c=np.log(C/C.shift(52)).clip(-lim,lim)
  d=pd.DataFrame({'i':x,'p':p,'ip':x*p,'c':c})
  d.index=d.index.to_period('M');d=d.groupby(level=0).tail(1)
  u=l[l.st.eq(st)].set_index('month').u.sort_index()
  assert u.index.is_unique and len(u)>570,(st,len(u),u.index.is_unique)
  u=u.reindex(pd.period_range(u.index.min(),u.index.max(),freq='M'))
  d['mom']=u-u.shift(3);d['y']=u.shift(-6)-u
  d=d.dropna();d['state']=st
  quality[st]={'weekly_matched_at_least_one':int(z.notna().any(axis=1).sum()),'monthly_rows':len(d)}
  pieces.append(d.reset_index(names='month'))
 return pd.concat(pieces,ignore_index=True),quality
models={'Persistence':None,'Momentum':['mom'],'Initial only':['mom','i'],'Matched additive':['mom','i','p'],
 'Recent initial and continued':['mom','i','c'],'Claims-pressure interaction':['mom','i','p','ip']}
CAND='Claims-pressure interaction'
ADD='Matched additive'
def scores(allrows,train_states,test_states):
 train=allrows.loc[allrows.state.isin(train_states)&allrows.month.between('1988-01','2014-06')]
 test=allrows.loc[allrows.state.isin(test_states)&allrows.month.between('2015-01','2024-12')].copy()
 assert set(train.state).isdisjoint(test.state) and train.month.max()+6<=pd.Period('2014-12','M') and len(test)>=1000,(len(train),len(test))
 for k,cols in models.items(): test[k]=0. if cols is None else np.c_[np.ones(len(test)),test[cols]]@fit(train[cols],train.y)
 n=int(len(test)); state={}
 for st,sd in test.groupby('state'):state[st]={k:stats(sd.y,sd[k])['mae'] for k in models}
 bytime={}
 for b,e in [('2015-01','2019-08'),('2019-09','2021-12'),('2022-01','2024-12')]:
  sub=test[test.month.between(b,e)]
  bytime[' to '.join([b,e])]={'n':len(sub),**{k:stats(sub.y,sub[k])['mae'] for k in models}}
 diff=abs(test.y-test[ADD])-abs(test.y-test[CAND]); grouped=diff.groupby(test.month).mean().sort_index()
 disc=train[(train.i>.10)&(abs(train.i)<.25)].copy()
 est={str(level):{'n':len(f),'mean_change_pp':float(f.y.mean())} for level,f in disc.groupby(disc.p>0)}
 result={'n_train':len(train),'n_test':n,'states_train':int(train.state.nunique()),'states_test':sorted(test_states),
     'coefs':dict(zip(['a','b_m','c_x','d_p','e_xp'],map(float,fit(train[models[CAND]],train.y)))),
     'metrics':{k:stats(test.y,test[k]) for k in models},'relative_MAE_gain_vs_match':float(100*diff.mean()/abs(test.y-test[ADD]).mean()),
     'paired_month_mean_gain':float(grouped.mean()),'ci95_month_block':boot(grouped,12),'wins_vs_additive':int(sum(v[CAND]<v[ADD] for v in state.values())),
     'state_mae':state,'time_mae':bytime,'training_diagnostic_large_intake_rise_split_by_high_load':est}
 return result,test
f,q=frames()
primary,out=scores(f,set(codes)-hold,hold)
regions={r:scores(f,set(codes)-set(g.split()),g.split())[0] for r,g in geo.items()}
out.to_csv(P/'state_heldout_forecasts.csv',index=False)
outcols=['month','state','i','p','ip','c','mom','y']
f[outcols].to_csv(P/'state_feature_panel.csv',index=False)
res={'primary':primary,'leave_region_out':regions,'source_sha256':{n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in ['ar539.csv','laus_sa.tsv']},'coverage':q}
(P/'state_results.json').write_text(json.dumps(res,indent=2))
for n,result in [('primary',primary),*regions.items()]:
 print(n,result['n_train'],result['n_test'],result['relative_MAE_gain_vs_match'],result['ci95_month_block'],{k:round(v['mae'],4) for k,v in result['metrics'].items()})
