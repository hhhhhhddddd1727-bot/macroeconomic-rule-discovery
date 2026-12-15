from pathlib import Path
import hashlib,json,math,re,html
import numpy as np
import pandas as pd
BASE=Path(__file__).resolve().parent
def series(n):
    if n in {'ICSA','CCSA'}:
        csv=BASE/'input'/'claims.csv'
        d=pd.read_csv(csv,parse_dates=['observation_date']).set_index('observation_date')[n]
        assert len(d)>3000 and d.index.min()==pd.Timestamp('1967-01-07')
        assert d.index.max()>pd.Timestamp('2025-01-01')
        return d.astype(float)
    csv_path=BASE/'input'/f'{n}.csv'
    if csv_path.is_file():
        v=pd.read_csv(csv_path,parse_dates=['observation_date']).set_index('observation_date')[n]
        assert len(v)>550
        return v.astype(float)
    p=BASE/'input'/f'{n}.txt'
    s=p.read_text()
    rg=r'<th scope="row" class="pe-5">(\d{4}-\d{2}-\d{2})</th>\s*<td class="pe-5">([^<]*)</td>'
    rows=re.findall(rg,s)
    assert len(rows)>550,(n,len(rows))
    df=pd.Series({pd.Timestamp(d):float(v.strip().replace(',','')) if v.strip() not in {'','.','NaN','–'} else np.nan for d,v0 in rows for v in [html.unescape(v0)]},name=n).sort_index()
    assert len(rows)==len(df)
    return df
def boot(diff,len_block,seed=302641,N=5000):
    d=np.asarray(diff);rng=np.random.default_rng(seed);k=math.ceil(len(d)/len_block)
    ix=(rng.integers(len(d),size=(N,k,1))+np.arange(len_block))%len(d)
    return [float(i) for i in np.quantile(d[ix.reshape(N,-1)[:,:len(d)]].mean(1),[.025,.975])]
def stats(y,p):
    d=np.asarray(y-p)
    return {'mae':float(abs(d).mean()),'rmse':float(np.sqrt((d*d).mean())),'bias_actual_minus_forecast':float(d.mean())}
def fit(x,y):
    A=np.column_stack((np.ones(len(x)),x));coef,*_=np.linalg.lstsq(A,y,rcond=None)
    return coef
def evaluate(label,df,models,first,last,horizon,compare,versus,block,subranges):
    test=df.loc[first:last].dropna(); history=df.dropna().copy()
    assert test.y.notna().all() and len(test)>90
    out=pd.DataFrame({'actual_change':test.y.astype(float)},index=test.index)
    beta={}
    first_time=test.index[0]
    initial=history.loc[:first_time-horizon]
    for name,cols in models.items():
        if cols is None:
            out[name]=0.; out[name+'_fixed']=0.; continue
        c0=fit(initial[cols],initial.y);beta[name]=dict(zip(['intercept']+cols,map(float,c0)))
        ps=[];p0=[]
        for t,row in test.iterrows():
            train=history.loc[:t-horizon]
            assert len(train)>65 and train.index[-1]+horizon<=t
            b=fit(train[cols],train.y)
            xx=np.r_[1.,row[cols].astype(float).to_numpy()]
            ps.append(float(xx@b));p0.append(float(xx@c0))
        out[name]=ps;out[name+'_fixed']=p0
    x={'n':len(out),'origins':[str(out.index[0]),str(out.index[-1])],'coef_initial':beta,
       'models':{p:stats(out.actual_change,out[p]) for p in out if p!='actual_change'},
       'subranges':{},'paired_delta':{}}
    for key,(start,end) in subranges.items():
        rows=out.loc[start:end];x['subranges'][key]={'n':len(rows),'mae':{m:stats(rows.actual_change,rows[m])['mae'] for m in models}}
    for rival in versus:
        d=abs(out.actual_change-out[rival])-abs(out.actual_change-out[compare])
        x['paired_delta'][rival]={'mae_gain':float(d.mean()),'relative_pct':float(100*d.mean()/x['models'][rival]['mae']),
            'ci95':{str(b):boot(d,b) for b in [block//2,block,(24 if label=="labor" else 12)]}}
    out.to_csv(BASE/f'{label}_predictions.csv',index_label='forecast_origin')
    return x
def housing():
    s,c,u=(series(z) for z in ['HOUST1F','COMPU1USA','UNDCON1USA'])
    m=pd.concat([s,c,u],axis=1).dropna();m.index=m.index.to_period('M')
    rq=m.groupby(m.index.asfreq('Q'));count=rq.size()
    q=pd.DataFrame({'S':rq.HOUST1F.sum(min_count=3)/12,'C':rq.COMPU1USA.sum(min_count=3)/12,'U':rq.UNDCON1USA.last()}).loc[count[count==3].index]
    q=q.reindex(pd.period_range(q.index.min(),q.index.max(),freq='Q'))
    q['mature_stock']=(q.U-q.S).clip(lower=0)
    flowing=q.C.rolling(4).sum()
    for v,b in [('mature','mature_stock'),('total','U')]:
        divisor=q[b].shift(1).rolling(4).sum()
        q[v+'_gap']=(q[b]*flowing/divisor).where(divisor.ne(0),q.C)-q.C
    q['start_gap']=q.S-q.C
    q['start0']=q.S; q['start1']=q.S.shift(1); q['start2']=q.S.shift(2)
    q['d0']=q.C.diff();q['d1']=q.d0.shift(1)
    q['y']=q.C.shift(-1)-q.C
    q['stock']=q.U
    names={'Persistence':None,'AR + starts':['d0','d1','start_gap','start1','start2'],'Total pipeline':['total_gap','start_gap'],
           'Mature pipeline':['mature_gap','start_gap'],'All terms':['mature_gap','total_gap','start_gap','stock','d0','d1']}
    return evaluate('housing',q.loc['1975Q1':],names,'2000Q1','2025Q3',1,'Mature pipeline',
       ['Persistence','Total pipeline','AR + starts'],8,{'2000–2019':('2000Q1','2019Q3'),'Pandemic exposure':('2019Q4','2021Q4'),'2022–2025':('2022Q1','2025Q3')})
def labor():
    I,C,U=(series(z) for z in ['ICSA','CCSA','UNRATE'])
    a=pd.concat([I,C],axis=1).dropna();assert a.index.to_series().diff().dropna().eq(pd.Timedelta(days=7)).all()
    m=lambda name,lag,n:a[name].shift(lag).rolling(n).mean()
    lim=np.log(2.)
    x=np.log(m('ICSA',0,4)/m('ICSA',4,13)).clip(-lim,lim)
    p=np.log((m('CCSA',4,4)/m('ICSA',4,4))/(m('CCSA',8,13)/m('ICSA',8,13))).clip(-lim,lim)
    cg=np.log(m('CCSA',0,4)/m('CCSA',4,13)).clip(-lim,lim)
    df=pd.DataFrame({'i':x,'p':p,'ip':x*p,'c':cg})
    df.index=df.index.to_period('M');df=df.groupby(level=0).last()
    U.index=U.index.to_period('M');df['u']=U
    df=df.reindex(pd.period_range(df.index.min(),df.index.max(),freq='M'))
    df['mom']=df.u-df.u.shift(3)
    df['y']=df.u.shift(-6)-df.u
    for j in range(6):df['du'+str(j)]=df.u.diff().shift(j)
    names={'No change':None,'Unemployment AR':['du'+str(j) for j in range(6)],
       'Initial only':['mom','i'],'Additive distinct windows':['mom','i','p'],
       'Additive recent claims':['mom','i','c'],'Signed pressure interaction':['mom','i','p','ip']}
    return evaluate('labor',df.loc['1968-01':],names,'2000-01','2024-12',6,'Signed pressure interaction',
      ['No change','Unemployment AR','Initial only','Additive distinct windows','Additive recent claims'],
      12,{'Pre-COVID non-overlap':('2000-01','2019-08'),'COVID and exposed origins':('2019-09','2021-12'),'2022–2024':('2022-01','2024-12')})
if __name__=='__main__':
    results={'housing_primary':housing(),'labor_exploratory':labor(),
     'source_sha256':{p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((BASE/'input').glob('*'))},
     'claims_csv_sha256':hashlib.sha256((BASE/'input'/'claims.csv').read_bytes()).hexdigest(),
     'protocol_sha256':hashlib.sha256((BASE/'protocol.md').read_bytes()).hexdigest()}
    (BASE/'results.json').write_text(json.dumps(results,indent=2))
    for lab in ('housing_primary','labor_exploratory'):
        d=results[lab];print(lab,d['n'],d['origins'])
        print({k:(round(v['mae'],5),round(v['rmse'],5)) for k,v in d['models'].items()})
        print('paired',d['paired_delta'])
        print('initial coefs',d['coef_initial'])
        print('subranges',d['subranges'])
