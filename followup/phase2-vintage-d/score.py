"""Candidate D. Offline reconstruction from four ALFRED ZIPs; no refits in evaluation."""
from collections import defaultdict
from pathlib import Path
from datetime import date, datetime, timezone
from zipfile import ZipFile
from hashlib import sha256
from io import StringIO
import numpy as np
import csv, json, math, sys

BASE=Path(__file__).resolve().parent
HASH="0008dd41635376d2cc9132cb3319d1d775049b5f945bd9c1a6d003edfad5cee0"
HEX={"UEMP15OV":"f453533809cfcc00d33548f2ed9765ec3f283cef942e5bbb62f40a0473f38501",
"UEMP27OV":"f2719536f1d26efcb8d4519da6fac9773c140c6d266a0966336154200d49922b",
"UNEMPLOY":"c6dea1c9e7feea4cc03755f4bf2994e19f6b482d5a1f5e9cc52e810b3a4eb4c4",
"CLF16OV":"4e4a2f157a6057ed049f057c7ff1f4f4bd422672d22d6d0f0f59046daa003db0"}
MODELS={"no_change":None,"drift":[],"momentum":["m"],"momentum_gap":["m","gap"],
        "direct_AR6":["delta"+str(j) for j in range(6)],"D":["m","d_share","l_share"]}
REQUIRED=["no_change","momentum","momentum_gap","direct_AR6"]
TT=date(2020,1,15); STOP=date(2026,12,15)
def plus(t,k,day=1):
    y,i=divmod(t.year*12+t.month-1+k,12)
    return date(y,i+1,day)
def months(a,b):
    while a<=b:
        yield a
        a=plus(a,1)
def read_alfred(symbol,path):
    assert sha256(path.read_bytes()).hexdigest()==HEX[symbol],symbol
    with ZipFile(path) as z:
        raw=z.read('obs._by_real-time_period.csv')
    rd=csv.reader(StringIO(raw.decode('utf-8-sig')))
    assert next(rd)==['period_start_date',symbol,'realtime_start_date','realtime_end_date']
    records=defaultdict(list); missing=[]; count=0
    for mo,txt,start,end in rd:
        ob=date.fromisoformat(mo)
        s=date.fromisoformat(start)
        e=date.fromisoformat(end) if end else date.max
        assert ob.day==1 and ob<=s<=e
        v=float(txt) if txt not in ('.','') else None
        if v is None: missing.append(mo)
        else: assert v>0 and math.isfinite(v)
        records[ob].append((s,e,v)); count+=1
    # A blank end is open-ended. A blank value is missing, not a hole in the archive.
    assert set(records)==set(months(min(records),max(records)))
    for ob,items in records.items():
        items.sort()
        assert items[-1][1]==date.max
        assert all((b[0]-a[1]).days==1 for a,b in zip(items,items[1:])),(symbol,ob)
    assert min(records)<=date(1994,1,1) and max(records)>=date(2026,11,1)
    meta=dict(zip_sha256=HEX[symbol],csv_sha256=sha256(raw).hexdigest(),rows=count,months=len(records),
        first_month=str(min(records)),last_month=str(max(records)),explicit_missing=missing,
        url='https://alfred.stlouisfed.org/series?seid='+symbol)
    return dict(records),meta

def asof(tab,t,when):
    for start,end,v in tab[t]:
        if start<=when<=end: return v
    return None
def first_joint(U,F,t):
    events=sorted({s for book in (U,F) for s,_,_ in book[t] if s<=STOP})
    for v in events:
        a,b=asof(U,t,v),asof(F,t,v)
        if a is not None and b is not None: return v,a,b
    return None,None,None

def build(data,t,train):
    U,F,D,L=[data[x] for x in ('UNEMPLOY','CLF16OV','UEMP15OV','UEMP27OV')]
    z=plus(t,6)
    info=TT if train else plus(t,1,15)
    d=asof(D,t,info); l=asof(L,t,info)
    bad=[]
    if d is None: bad.append('UEMP15OV unavailable at origin cutoff')
    if l is None: bad.append('UEMP27OV unavailable at origin cutoff')
    rates=[]
    for j in range(36):
        ref=plus(t,-j)
        a,b=asof(U,ref,info),asof(F,ref,info)
        if j==0: U0,F0=a,b
        if a is None or b is None:
            bad.append(f'No numerical U/F pair for required lookback {ref:%Y-%m} at {info}')
            rates.append(None)
        else:
            assert 0<a<b
            rates.append(100*a/b)
    if train:
        reveal=TT; u1=asof(U,z,TT); f1=asof(F,z,TT)
        assert z<=date(2019,12,1)
    else:
        reveal,u1,f1=first_joint(U,F,z)
        if reveal is not None and not info<reveal<=STOP: bad.append('Target not strictly future by study end')
    if u1 is None or f1 is None: bad.append('No numerical U/F target at '+str(z)[:7])
    result=dict(origin=str(t)[:7],forecast_information_cutoff=str(info),endpoint=str(z)[:7],
                target_information_date=str(reveal) if reveal else None,excluded=bad)
    if bad:return result
    assert 0<l<=d<=U0<F0 and 0<u1<f1
    y=100*u1/f1-rates[0]
    result.update(U=U0,F=F0,D15=d,L27=l,U_end=u1,F_end=f1,u=rates[0],m=rates[0]-rates[3],
                  d_share=d/U0,l_share=l/U0,gap=rates[0]-math.fsum(rates)/36,
                  actual=y,**{'delta'+str(j):rates[j]-rates[j+1] for j in range(6)})
    return result
def matrix(rows,cols):
    return np.array([[1.]+[r[c] for c in cols] for r in rows])
def summary(y,p):
    e=y-p
    return dict(mae=float(np.abs(e).mean()),rmse=float(np.sqrt(np.mean(e*e))),mean_actual_minus_forecast=float(e.mean()))
def write(dst,payload):
    dst.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
def run(src,dst):
    assert sha256((BASE/'D_VALIDATION_FROZEN.md').read_bytes()).hexdigest()==HASH
    data={};meta={}
    for s in HEX:
        data[s],meta[s]=read_alfred(s,src/(s+'.zip'))
    training=[build(data,t,True) for t in months(date(1996,12,1),date(2019,6,1))]
    T=[r for r in training if not r['excluded']]
    assert len(training)==271 and len(T)>100
    y=np.array([r['actual'] for r in T])
    coeff={}
    for name,cols in MODELS.items():
        if cols is None: coeff[name]={'intercept':0.}; continue
        X=matrix(T,cols)
        b,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
        assert rank==X.shape[1]
        np.testing.assert_allclose(X.T@(y-X@b),0,atol=1e-7)
        coeff[name]=dict(zip(['intercept']+cols,b.tolist()))
    # Evaluation starts after the last coefficient has been estimated.
    calendar=[build(data,t,False) for t in months(date(2020,1,1),date(2026,5,1))]
    E=[r for r in calendar if not r['excluded']]
    assert len(calendar)==77 and len(E)>=55
    actual=np.array([r['actual'] for r in E])
    pred={}
    for name,cols in MODELS.items():
        p=matrix(E,cols or [])@np.array(list(coeff[name].values()))
        pred[name]=p
        for r,val in zip(E,p): r['forecast_'+name]=float(val)
    y20=np.array([r['origin'][:4]=='2020' for r in E])
    periods={'all':np.ones(len(E),bool),'2020':y20,'2021_onward':~y20}
    stats={k:{name:summary(actual[idx],p[idx]) for name,p in pred.items()} for k,idx in periods.items()}
    N=len(E)
    rng=np.random.default_rng(1352026)
    starts=rng.integers(0,N,(5000,math.ceil(N/12)))
    ix=((starts[:,:,None]+np.arange(12))%N).reshape(5000,-1)[:,:N]
    comparisons={}; criteria={}
    for name,p in pred.items():
        if name=='D':continue
        diff=np.abs(actual-pred['D'])-np.abs(actual-p)
        gap=float(diff.mean())
        rel=-100*gap/stats['all'][name]['mae']
        ci=np.quantile(diff[ix].mean(1),[.025,.975]).tolist()
        comparisons[name]={'mae_D_minus_control':gap,'relative_mae_reduction_pct':rel,'ci95_12_observed_rows':ci}
        if name in REQUIRED:
            criteria[name]={'mae_abs_at_least_0.02':gap<=-.02,'mae_rel_at_least_5pct':rel>=5,
                            'ci_upper_below_zero':ci[1]<0,'rmse_not_worse':stats['all']['D']['rmse']<=stats['all'][name]['rmse'],
                            'mae_2021_onward_not_worse':stats['2021_onward']['D']['mae']<=stats['2021_onward'][name]['mae']}
    passed=all(all(x.values()) for x in criteria.values())
    res={'protocol_sha256':HASH,'sources':meta,'train_n':len(T),'train_exclusions':[r for r in training if r['excluded']],
         'n':{k:int(v.sum()) for k,v in periods.items()},'test_exclusions':[r for r in calendar if r['excluded']],
         'first_scored':E[0]['origin'],'last_scored':E[-1]['origin'],'last_target_revealed':E[-1]['target_information_date'],
         'coefficients':coeff,'metrics_pp':stats,'paired':comparisons,'required_criteria':criteria,
         'acceptance_passed':passed,'stage':'Retrospective ALFRED vintage evaluation. Same historical period partially studied in phase 1.'}
    dst.mkdir(exist_ok=True)
    write(dst/'training.json',training);write(dst/'forecast_calendar.json',calendar);write(dst/'results.json',res)
    print(res['train_n'],res['n'],res['first_scored'],res['last_scored'],res['last_target_revealed'],coeff['D'])
    print('Excluded:',[r['origin'] for r in res['test_exclusions']])
    for k in periods: print(k,{name:[round(d['mae'],6),round(d['rmse'],6)] for name,d in stats[k].items()})
    print('D minus control:',comparisons)
    print('PASS:',passed)
if __name__=='__main__':
    run(BASE/'periods',Path(sys.argv[1]) if len(sys.argv)>1 else BASE)
