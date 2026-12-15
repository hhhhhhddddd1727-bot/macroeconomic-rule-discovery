"""Pre-specified payroll outcome transfer (protocol.md).
Run python payroll_test.py; optionally pass an alternate source directory then
an alternate output directory. No network requests. NumPy, pandas and stdlib.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import hashlib, json, sys, math
import numpy as np
import pandas as pd
BASE=Path(__file__).resolve().parent
MEMBER='obs._by_real-time_period.csv'
START=pd.Period('2010-03','M')
END=pd.Period('2024-12','M')
CAL=pd.period_range(START,END,freq='M')
BLOCKS=[6,12,24]
CAND='pressure'; ADD='additive'
MODELS={'zero':None,'drift':[],'momentum':['m'],'AR6':['d'+str(j) for j in range(6)],
        'initial':['m','x'],'recent_claims':['m','x','c'],ADD:['m','x','p'],CAND:['m','x','p','xp']}
BANDS={'all':('2010-03','2024-12'),'before':('2010-03','2019-08'),
       'exposed':('2019-09','2021-12'),'after':('2022-01','2024-12')}
def cutoff(t):
    return (t+1).start_time+pd.Timedelta(days=14)
def load(folder):
    series={}; hashes={}
    for s in ['ICSA','CCSA','PAYEMS','UNRATE']:
        with ZipFile(folder/f'{s}_periods.zip') as z:
            b=z.read(MEMBER)
        hashes[s]=hashlib.sha256(b).hexdigest()
        d=pd.read_csv(BytesIO(b))
        d.columns=['date','value','start','end']
        for col in ['date','start','end']:
            d[col]=pd.to_datetime(d[col],errors='raise')
        d.value=pd.to_numeric(d.value,errors='coerce')
        d=d.sort_values(['date','start']).reset_index(drop=True)
        same=d.date==d.date.shift()
        assert (d.end.shift()[same]+pd.Timedelta(days=1)==d.start[same]).all(),s
        series[s]=d
    return series,hashes
def snapshot(tab,v):
    eligible=(tab.date<=v)&(tab.start<=v)&((tab.end>=v)|tab.end.isna())
    ser=tab.loc[eligible].set_index('date').value.sort_index()
    assert not ser.index.has_duplicates
    return ser
def monthly(tab,t):
    s=snapshot(tab,cutoff(t))
    s.index=s.index.to_period('M')
    return s.reindex(pd.period_range(s.index.min(),t,freq='M'))
def pressures(tables,t):
    # Only each calendar month's true last Saturday qualifies.
    grid=pd.date_range('1967-01-07',t.end_time,freq='W-SAT')
    w=pd.DataFrame({s:snapshot(tables[s],cutoff(t)).reindex(grid) for s in ('ICSA','CCSA')})
    assert (w.dropna()>0).all().all()
    def mean(col,lag,n):
        return w[col].shift(lag).rolling(n,min_periods=n).mean()
    def clip(r): return np.log(r).clip(-np.log(2.),np.log(2.))
    def ratio(lag,n): return mean('CCSA',lag,n)/mean('ICSA',lag,n)
    x=clip(mean('ICSA',0,4)/mean('ICSA',4,13))
    p=clip(ratio(4,4)/ratio(8,13))
    c=clip(mean('CCSA',0,4)/mean('CCSA',4,13))
    f=pd.DataFrame({'x':x,'p':p,'c':c,'xp':x*p})
    f.index=f.index.to_period('M')
    return f[~f.index.duplicated(keep='last')]
def panel(tables,t):
    features=pressures(tables,t)
    a,b=features.copy(),features.copy()
    n=monthly(tables['PAYEMS'],t); u=monthly(tables['UNRATE'],t)
    assert (n.dropna()>0).all()
    a['level']=n; b['level']=u
    a['m']=100*np.log(n.shift(3)/n)
    b['m']=u-u.shift(3)
    for j in range(6):
        a['d'+str(j)]=100*np.log(n.shift(j+1)/n.shift(j))
        b['d'+str(j)]=u.diff().shift(j)
    a['y']=100*np.log(n/n.shift(-6))
    b['y']=u.shift(-6)-u
    return a,b
def fit(data):
    coefs={}
    for name,cols in MODELS.items():
        if cols is None: coefs[name]=np.array([0.]); continue
        X=np.column_stack((np.ones(len(data)),data[cols].to_numpy(float)))
        b,_,rank,_=np.linalg.lstsq(X,data.y.to_numpy(float),rcond=None)
        assert rank==len(cols)+1
        coefs[name]=b
    return coefs
def forecast(b,rows):
    out={}
    for name,cols in MODELS.items():
        X=np.column_stack((np.ones(len(rows)),rows[cols or []].to_numpy(float)))
        out[name]=X@b[name]
    return pd.DataFrame(out,index=rows.index)
def interval(diff,block):
    d=diff.reindex(CAL).to_numpy(float)
    rng=np.random.default_rng(302641)
    ids=rng.integers(len(d),size=(5000,math.ceil(len(d)/block),1))
    ix=((ids+np.arange(block))%len(d)).reshape(5000,-1)[:,:len(d)]
    return np.quantile(np.nanmean(d[ix],axis=1),[.025,.975]).tolist()
def summarize(pred,y):
    assert pred.index.equals(y.index)
    err=pred.sub(y,axis=0); losses=err.abs()
    delta=losses.sub(losses[CAND],axis=0)
    results={'mae':losses.mean().to_dict(),'rmse':(err.pow(2).mean().pow(.5)).to_dict(),
             'paired_gain':{k:{'gain':float(delta[k].mean()),'ratio_pct':float(100*delta[k].mean()/losses[k].mean()),
             'ci95':{str(b):interval(delta[k],b) for b in BLOCKS}} for k in delta if k!=CAND},
             'periods':{},'six_offsets':{}}
    for label,(l,r) in BANDS.items():
        a=losses.loc[l:r]
        results['periods'][label]={'n':len(a),'mae':a.mean().to_dict(),'additive_minus_pressure':float((a[ADD]-a[CAND]).mean())}
    for j in range(6):
        a=delta[ADD].reindex(CAL[j::6]).dropna()
        results['six_offsets'][str(CAL[j])]={'n':len(a),'gain':float(a.mean())}
    return results
def spearman(scores,y):
    # Ties receive mean ranks. A constant forecast has no rank correlation.
    return {k:float(scores[k].rank().corr(y.rank())) if scores[k].nunique()>1 else None for k in scores}
def readable(coefs):
    return {k:dict(zip(['intercept']+(MODELS[k] or []),v.tolist())) for k,v in coefs.items()}
def main(folder,dest):
    tabs,hashes=load(folder)
    a,b=panel(tabs,START)
    a=a.loc['1968-01':START-6].dropna(); b=b.loc['1968-01':START-6].dropna()
    assert a.index.max()==b.index.max()==START-6
    weights=fit(a); uw=fit(b)
    observations=[]; ur=[]; skipped={}; final=[]
    for t in CAL:
        n,u=panel(tabs,t)
        now=n.loc[t].drop('y'); unow=u.loc[t].drop('y')
        future=monthly(tabs['PAYEMS'],t+6)
        later=future[t+6]; at_origin=future[t]
        if now.isna().any() or unow.isna().any() or pd.isna(later) or pd.isna(at_origin):
            skipped[str(t)]=[col for col in now.index if pd.isna(now[col])]+['u_'+col for col in unow.index if pd.isna(unow[col])]
            if pd.isna(later) or pd.isna(at_origin): skipped[str(t)].append('PAYEMS at target cutoff')
            continue
        now['y']=100*np.log(now.level/later)
        observations.append(now); ur.append(unow)
        final.append([later,at_origin,100*np.log(at_origin/later)])
    test=pd.DataFrame(observations); unemp=pd.DataFrame(ur)
    outcomes=pd.DataFrame(final,index=test.index,columns=['future_level','revised_origin_level','same_vintage_y'])
    assert test.index.equals(unemp.index) and test.index.is_monotonic_increasing
    assert len(test)+len(skipped)==len(CAL) and len(test)>130
    pred=forecast(weights,test); scores=forecast(uw,unemp)
    updated=[]; ns=[]; xp_rec=[]
    for t in test.index:
        train=pd.concat([a,test.loc[:t-6]])
        assert train.index.max()<=t-6 and not train.index.has_duplicates
        crt=fit(train)
        updated.append(forecast(crt,test.loc[[t]]))
        ns.append(len(train)); xp_rec.append(crt[CAND][-1])
    rec=pd.concat(updated)
    res={'source_sha256_uncompressed':hashes,'protocol_sha256':hashlib.sha256((BASE/'protocol.md').read_bytes()).hexdigest(),
         'n':len(test),'skipped':skipped,'n_train':len(a),'n_train_unemployment':len(b),
         'fixed_payroll_coefs':readable(weights),'fixed_unemployment_coefs':readable(uw),
         'fixed':summarize(pred,test.y),'same_vintage_target':summarize(pred,outcomes.same_vintage_y),
         'recursive':summarize(rec,test.y),'unemployment_transfer_spearman':spearman(scores,test.y)}
    res['primary_support']=bool(weights[CAND][-1]>0 and res['fixed']['paired_gain'][ADD]['ci95']['12'][0]>0
                                and res['fixed']['mae'][CAND]<res['fixed']['mae']['drift'])
    rows=pd.concat([test,outcomes,unemp[['level','m']].add_prefix('u_'),pred.add_prefix('fixed_'),
                    rec.add_prefix('recursive_'),scores.add_prefix('transfer_')],axis=1)
    rows['recursive_n']=ns; rows['recursive_xp_coef']=xp_rec
    rows['origin']=[str(t) for t in test.index]
    rows['origin_vintage']=[str(cutoff(t).date()) for t in test.index]
    rows['outcome_vintage']=[str(cutoff(t+6).date()) for t in test.index]
    assert not rows.isna().any().any()
    dest.mkdir(exist_ok=True)
    (dest/'results.json').write_text(json.dumps(res,indent=2,allow_nan=False)+'\n')
    (dest/'predictions.json').write_text(json.dumps(rows.to_dict('records'),indent=1,allow_nan=False)+'\n')
    print('training, tests, exclusions:',len(a),len(test),skipped)
    print('xp coefficient:',weights[CAND][-1],'primary support:',res['primary_support'])
    for choice in ('fixed','same_vintage_target','recursive'):
        d=res[choice]
        print(choice,d['mae'],d['rmse'],d['paired_gain'][ADD])
    print('transfer:',res['unemployment_transfer_spearman'])
if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'data'
    dest=Path(sys.argv[2]) if len(sys.argv)>2 else BASE
    main(folder,dest)
