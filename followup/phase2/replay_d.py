"""Independent QR replay for the exact frozen D validation protocol."""
import json, hashlib
from datetime import date
from pathlib import Path
import numpy as np
import pandas as pd
from vintages import load_periods, asof, following_15th, first_joint
R=Path(__file__).resolve().parent
expect='0008dd41635376d2cc9132cb3319d1d775049b5f945bd9c1a6d003edfad5cee0'
fixed=date(2020,1,15);final=date(2026,12,15)
ids={
 'UEMP15OV':'f453533809cfcc00d33548f2ed9765ec3f283cef942e5bbb62f40a0473f38501',
 'UEMP27OV':'f2719536f1d26efcb8d4519da6fac9773c140c6d266a0966336154200d49922b',
 'UNEMPLOY':'c6dea1c9e7feea4cc03755f4bf2994e19f6b482d5a1f5e9cc52e810b3a4eb4c4',
 'CLF16OV':'4e4a2f157a6057ed049f057c7ff1f4f4bd422672d22d6d0f0f59046daa003db0'}
specs={'momentum':['mom'],'gap':['mom','gap'],'AR6':[f'd{i}' for i in range(6)],'D':['mom','share15','share27']}
def offset(d,n):return (pd.Timestamp(d)+pd.DateOffset(months=n)).date()
def months(a,b):return [v.date() for v in pd.date_range(a,b,freq='MS')]
def fit(X,Y):
    q,r=np.linalg.qr(X,mode='reduced');assert np.linalg.matrix_rank(r)==r.shape[1]
    return np.linalg.solve(r,q.T@Y)
def features(book,m,cutoff):
    p=[offset(m,-i) for i in range(36)];pair=[(asof(book['UNEMPLOY'],t,cutoff),asof(book['CLF16OV'],t,cutoff)) for t in p]
    if any(a is None or b is None for a,b in pair):return None,'stock_history'
    d,l=[asof(book[k],m,cutoff) for k in ['UEMP15OV','UEMP27OV']]
    if d is None or l is None:return None,'duration'
    u=np.array([a.value/b.value*100 for a,b in pair])
    assert 0<l.value<=d.value<=pair[0][0].value
    out={f'd{i}':u[i]-u[i+1] for i in range(6)}
    return dict(out,base=u[0],mom=u[0]-u[3],gap=u[0]-u.mean(),share15=d.value/pair[0][0].value,share27=l.value/pair[0][0].value),None
def panel(book,training):
    rows=[];excl=[]
    for m in months(*(('1996-12-01','2019-06-01') if training else ('2020-01-01','2026-05-01'))):
        t=fixed if training else following_15th(m)
        x,e=features(book,m,t)
        if e:excl.append((str(m),e));continue
        target=offset(m,6)
        if training:
            aa=[asof(book[k],target,t) for k in ('UNEMPLOY','CLF16OV')]
            yday=fixed
        else:
            joint=first_joint([book['UNEMPLOY'],book['CLF16OV']],target)
            if joint is None:excl.append((str(m),'target_unavailable'));continue
            yday,aa=joint
            if not t<yday<=final:excl.append((str(m),'target_date_outside_window'));continue
        if any(a is None for a in aa):excl.append((str(m),'target_unavailable'));continue
        rows.append(dict(x,origin=str(m),cutoff=str(t),target_ref=str(target),target_day=str(yday),y=100*aa[0].value/aa[1].value-x['base']))
    return pd.DataFrame(rows),excl
def run():
    assert hashlib.sha256((R/'D_VALIDATION_FROZEN.md').read_bytes()).hexdigest()==expect
    book={k:load_periods(R.parent/'phase2-data'/'periods'/(k+'.zip'),k,h) for k,h in ids.items()}
    train,trdrop=panel(book,True); ev,drop=panel(book,False);assert len(ev)>=55
    def design(d,cols):return np.column_stack((np.ones(len(d)),d[cols]))
    ev['no_change']=0.;ev['drift']=train.y.mean()
    fitted={}
    for k,cols in specs.items():
        b=fit(design(train,cols),train.y.to_numpy())
        ev[k]=design(ev,cols)@b;fitted[k]=dict(zip(['const',*cols],map(float,b)))
    summary={}
    def scores(x):
        return {k:{'mae':float(abs(x.y-x[k]).mean()),'rmse':float(np.sqrt(((x.y-x[k])**2).mean())),'signed_actual_minus_forecast':float((x.y-x[k]).mean())} for k in ['no_change','drift',*specs]}
    summary['all']=scores(ev)
    summary['2020']=scores(ev[ev.origin<'2021'])
    summary['2021_onward']=scores(ev[ev.origin>='2021'])
    summary['counts']={'train':len(train),'final':len(ev),'2020':int((ev.origin<'2021').sum()),'later':int((ev.origin>='2021').sum())}
    n=len(ev);rng=np.random.default_rng(1352026)
    block=((rng.integers(0,n,(5000,(n+11)//12))[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n]
    diffs={}
    for k in ('no_change','momentum','gap','AR6'):
        dd=(abs(ev.y-ev.D)-abs(ev.y-ev[k])).to_numpy()
        ci=np.quantile(dd[block].mean(axis=1),[.025,.975])
        cand=summary['all']['D']; rival=summary['all'][k]
        gain=-dd.mean()/rival['mae']
        diffs[k]=dict(mae_diff_d_minus_baseline=float(dd.mean()),ci95=ci.tolist(),gain_pct=float(100*gain),passed=bool(gain>=.05 and dd.mean()<=-.02 and ci[1]<0 and cand['rmse']<=rival['rmse'] and summary['2021_onward']['D']['mae']<=summary['2021_onward'][k]['mae']))
    summary.update(fit=fitted,paired=diffs,passed_all=all(v['passed'] for v in diffs.values()),training_excluded=trdrop,validation_excluded=drop,protocol_sha256=expect)
    (R/'results'/'vintage_d_replay.json').write_text(json.dumps(summary,indent=2)+'\n')
    ev.to_csv(R/'results'/'vintage_d_forecasts.csv',index=False)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
