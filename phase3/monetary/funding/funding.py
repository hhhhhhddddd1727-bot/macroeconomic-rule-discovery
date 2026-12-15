"""NY Fed dual-market spread exercise. Does not request or evaluate final data."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
TICKETS={'sofr':'sofrall','bgcr':'bgcrall','tgcr':'tgcr','effr':'effr'}
AR=['x','lag1','lag2','med5gap','month','quarter','month2','quarter2','middle2']
LINEAR=AR+['u','w','v','j']
MATCH=LINEAR+['abs_'+k for k in ('x','u','w','v')]
DESIGNS={'AR':AR,'linear':LINEAR,'matched':MATCH,'A3':MATCH+['z3'],'A4':MATCH+['z4']}
BASES=['persistence','median5','AR','linear','matched']
CANDS=['A3','A4']


def url(ticker):
    prefix='https://markets.newyorkfed.org/api/rates/'
    segment='unsecured' if ticker=='effr' else 'secured'
    query='?startDate=2018-04-02&endDate=2023-12-31'
    if ticker in ('tgcr','effr'):
        query += '&type=rate'
    return f'{prefix}{segment}/{ticker}/search.json{query}'


def load(download):
    checks={}
    for src in ('protocol.sha256','sources.sha256'):
        for line in (ROOT/src).read_text().splitlines():
            h,rel=line.split()
            checks[rel]=h
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==checks['protocol.md']
    rates=[]
    for name,short in TICKETS.items():
        rel='raw/'+short+'.json'
        path=ROOT/rel
        if download and not path.exists():
            with urlopen(url(name),timeout=90) as res: b=res.read()
            if hashlib.sha256(b).hexdigest()!=checks[rel]:
                raise ValueError(f'{name}: provider snapshot changed; not fitting new bytes')
            path.parent.mkdir(exist_ok=True)
            with path.open('xb') as f: f.write(b)
        b=path.read_bytes()
        if hashlib.sha256(b).hexdigest()!=checks[rel]:
            raise ValueError(f'{name}: hash mismatch')
        a=pd.DataFrame(json.loads(b)['refRates'])
        a['date']=pd.to_datetime(a.effectiveDate,format='%Y-%m-%d')
        assert a.date.is_unique and a.date.min()>=pd.Timestamp('2018-04-02')
        assert a.date.max()<=pd.Timestamp('2023-12-31')
        assert (a.type==name.upper()).all()
        a=a.set_index('date').sort_index()
        cols={name:'percentRate'}
        if name in ('sofr','bgcr'): cols[name+'_vol']='volumeInBillions'
        if name=='sofr': cols.update({'q25':'percentPercentile25','q75':'percentPercentile75'})
        sub=a[list(cols.values())].copy()
        sub.columns=list(cols.keys())
        for k in cols:
            if k.endswith('_vol'): assert (sub[k]>0).all()
            else:
                sub[k]=pd.to_numeric(sub[k].replace("NA", np.nan),errors="raise")
                assert np.allclose(sub[k]*100,np.rint(sub[k]*100),equal_nan=True)
                sub[k]=np.rint(sub[k]*100)
        rates.append(sub)
    d=pd.concat(rates,axis=1,join='inner').sort_index()
    assert len(d)==1437 and not d.drop(columns=['q25','q75']).isna().to_numpy().any()
    assert list(d.index[d.isna().any(axis=1)].strftime('%Y-%m-%d'))==['2019-05-31','2021-08-05']
    assert (d.bgcr_vol<=d.sofr_vol).all()
    return d


def features(d):
    f=pd.DataFrame(index=d.index)
    s=d.sofr-d.effr
    f['S']=s
    def L(x): return x.shift().rolling(20).median()
    f['center']=L(s)
    f['x']=s-f.center
    f['lag1']=s.shift()-f.center
    f['lag2']=s.shift(2)-f.center
    f['median5']=s.rolling(5).median()
    f['med5gap']=f.median5-f.center
    # Calendar regressors are functions of t alone: weekends only.
    for date,suffix in [(f.index,''),(f.index+pd.offsets.BDay(2),'2')]:
        after=date+pd.offsets.BDay()
        f['month'+suffix]=(date.month!=after.month).astype(int)
        f['quarter'+suffix]=(date.quarter!=after.quarter).astype(int)
    f['middle2']=((date.day>=14)&(date.day<=16)).astype(int)
    for k,series in [('u',d.tgcr-d.effr),('w',d.sofr-d.bgcr),
                     ('v',100*(1-d.bgcr_vol/d.sofr_vol))]:
        f[k]=series-L(series)
    f['j']=d.q75-d.q25
    for k in ('x','u','w','v'): f['abs_'+k]=abs(f[k])
    f['z3']=np.median(np.column_stack([np.zeros(len(s)),f.x,f.u]),axis=1)
    f['z4']=f.w*f.v
    return f


def fit(X,y):
    b,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank!=X.shape[1]: raise ValueError('Rank deficiency')
    for _ in range(20):
        a=1/np.sqrt(np.maximum(1.,abs(y-X@b)))
        b=np.linalg.lstsq(X*a[:,None],y*a,rcond=None)[0]
    return b


def predict(d):
    f=features(d)
    Xs={m:np.column_stack([np.ones(len(f)),f[xs]]) for m,xs in DESIGNS.items()}
    # Labels are paired only inside the eligible prefix below.
    dates=f.index.strftime('%Y-%m-%d')
    s=f.S.to_numpy()
    L=f.center.to_numpy()
    available=f.j.notna().to_numpy()
    origins=np.flatnonzero((f.index.year>=2020)&(np.arange(len(f))<len(f)-2)&available)
    assert np.isfinite(f.iloc[20:].drop(columns='j').values).all()
    output=[]
    coefs=[]
    for k,t in enumerate(origins):
        sel=np.arange(20,t-1)[available[20:t-1]]
        y=s[sel+2]-L[sel]
        assert len(y)>=350 and sel[-1]+2<=t
        row=dict(origin=dates[t],clock_proxy=dates[t+1],target_end=dates[t+2],
                 unit='bp',n_fit=len(y),actual=s[t+2],persistence=s[t],median5=f.median5.iloc[t])
        for m,X in Xs.items():
            b=fit(X[sel],y)
            row[m]=L[t]+X[t]@b
            if m in CANDS:
                row[m+'_slope']=b[-1]
                row[m+'_active']=int(abs(X[t,-1])>1e-10)
                row[m+'_neutral']=L[t]+X[t,:-1]@b[:-1]
            if (k==len(origins)-1 or dates[t+1][:4]!=dates[t][:4]):
                coefs.extend([dict(origin=dates[t],model=m,term=name,estimate=val,n_fit=len(y))
                              for name,val in zip(['intercept']+DESIGNS[m],b)])
        output.append(row)
    return pd.DataFrame(output),pd.DataFrame(coefs)


def circular(n,k):
    rng=np.random.default_rng(43010+k)
    starts=rng.integers(0,n,size=(4999,math.ceil(n/k)))
    return ((starts[:,:,None]+np.arange(k))%n).reshape(len(starts),-1)[:,:n].astype(np.int32)


def hac(x,k=10):
    z=x-x.mean()
    a=z@z
    for j in range(1,k+1):
        a+=2*(1-j/(k+1))*(z[j:]@z[:-j])
    return math.sqrt(max(0.,a))/len(z)


def report(df):
    err={m:(df[m]-df.actual).to_numpy() for m in BASES+CANDS}
    ae={m:abs(e) for m,e in err.items()}
    year=df.origin.str[:4].astype(int).to_numpy()
    n=len(df)
    masks={'full':np.ones(n,dtype=bool),'early':year<=2021,'late':year>=2022,
           'parity0':np.arange(n)%2==0,'parity1':np.arange(n)%2==1}
    masks.update({str(yy):year==yy for yy in np.unique(year)})
    scores=[]
    for name,ind in masks.items():
        for m,e in err.items():
            scores.append(dict(window=name,model=m,n=int(ind.sum()),
                               mae=ae[m][ind].mean(),rmse=np.sqrt((e[ind]**2).mean()),
                               bias=e[ind].mean()))
    pd.DataFrame(scores).to_csv(OUT/'scores.csv',index=False)
    pairs=[]
    idx={k:circular(n,k) for k in [5,20,60]}
    gate={}
    neutral=[]
    for m in CANDS:
        p=[]
        for c in BASES:
            gap=ae[m]-ae[c]
            d=gap.mean()
            se=hac(gap)
            pv=.5*math.erfc(-d/se/math.sqrt(2))
            p.append(pv)
            leave=[gap[year!=yy].mean() for yy in np.unique(year)]
            pair=dict(candidate=m,control=c,mae_delta=d,gain_percent=-100*d/ae[c].mean(),
                      se_hac10=se,lo_hac10=d-1.95996398454*se,hi_hac10=d+1.95996398454*se,
                      p_one_sided=pv,delete_year_low=min(leave),delete_year_high=max(leave),
                      wins=int((gap<0).sum()))
            for k,j in idx.items():
                lo,hi=2*d-np.quantile(gap[j].mean(axis=1),[.975,.025])
                pair[f'lo_b{k}'],pair[f'hi_b{k}']=lo,hi
            pairs.append(pair)
        slopes=df[m+'_slope'].to_numpy()
        active=df[m+'_active'].to_numpy().astype(bool)
        zero=abs(df[m+'_neutral']-df.actual).to_numpy()
        neutral.append(dict(candidate=m,n_positive=int((slopes>0).sum()),last_slope=slopes[-1],
                            n_active=int(active.sum()),mae_active=ae[m][active].mean(),
                            fixed_zero_mae_active=zero[active].mean(),
                            matched_mae_active=ae['matched'][active].mean(),
                            mae_inactive=ae[m][~active].mean(),
                            matched_mae_inactive=ae['matched'][~active].mean()))
        best=min(BASES,key=lambda c:ae[c].mean())
        gate[m]=dict(best_control=best,conjunction_p=max(p),
            test_size=bool(ae[m].mean()<=min(.97*ae[best].mean(),ae[best].mean()-.02)),
            test_rmse=bool(np.mean(err[m]**2)<=1.02**2*min(np.mean(err[c]**2) for c in BASES)),
            test_halves=all(ae[m][h].mean()<ae[c][h].mean()
                            for h in (year<=2021,year>=2022) for c in ('matched','persistence')),
            test_slope=bool((slopes>0).sum()>=2*n/3 and slopes[-1]>0),
            test_active=bool(active.sum()>=40 and ae[m][active].mean()<zero[active].mean()))
    adj=0.
    for i,m in enumerate(sorted(gate,key=lambda c:gate[c]['conjunction_p'])):
        adj=min(1.,max(adj,(len(gate)-i)*gate[m]['conjunction_p']))
        gate[m]['holm_p']=adj
        gate[m]['test_significance']=adj<=.10
        gate[m]['advance']=all(v for k,v in gate[m].items() if k.startswith('test_'))
    pd.DataFrame(pairs).to_csv(OUT/'comparisons.csv',index=False)
    pd.DataFrame(neutral).to_csv(OUT/'ablation.csv',index=False)
    (OUT/'gate.json').write_text(json.dumps(gate,indent=2,allow_nan=False)+'\n')
    print(pd.DataFrame(scores).head(7).to_string(index=False))
    print(pd.DataFrame(neutral).to_string(index=False))
    print(json.dumps(gate,indent=2))


def check_prefix(d):
    # Standalone replays of feature construction on shortened histories.
    f=features(d)
    for n in range(430,len(d),19):
        g=features(d.iloc[:n])
        assert np.allclose(g.iloc[-1].values,f.iloc[n-1].values,atol=1e-12,rtol=0,equal_nan=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download',action='store_true',help='Fetch missing development files only')
    args=p.parse_args()
    d=load(args.download)
    check_prefix(d)
    ledger,coefs=predict(d)
    OUT.mkdir(exist_ok=True)
    ledger.to_csv(OUT/'development.csv',index=False)
    coefs.to_csv(OUT/'coefficients.csv',index=False)
    report(ledger)

if __name__=='__main__':
    main()
