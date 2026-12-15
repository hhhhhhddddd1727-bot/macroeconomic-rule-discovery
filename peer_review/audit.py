"""Independent numerical audit. Usage: python audit.py build/reproduction
Read-only. Inputs are the five forecast CSVs and the official input, vintage_input,
and state_input subdirectories. No model or loader imports from the studies.
Writes a JSON record to stdout. For the archived snapshots, use Python 3.12,
NumPy 2.3.5 and pandas 2.2.3. Run without -O so checks are active.
"""
import sys, io, json, hashlib, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(sys.argv[1]).resolve()
I, V, S = R/'input', R/'vintage_input', R/'state_input'
if not (I/'UNRATE.csv').is_file():
    I = R/'research_packet'/'input'
if not V.is_dir():
    V = R.parent/'MacroVintage'
out = {"runtime": [sys.version.split()[0], np.__version__, pd.__version__]}
def readfile(name):
    return pd.read_csv(R/name,index_col=0)

def solve(X, Y):
    Q, T = np.linalg.qr(X,mode='reduced')
    return np.linalg.solve(T, Q.T @ Y)

def chk(u,v):
    a,b = np.array(u,float),np.array(v,float)
    assert np.isfinite(a).all() and np.isfinite(b).all()
    assert a.shape==b.shape,(a.shape,b.shape)
    e = float(np.abs(a-b).max())
    assert e < 1e-7,e
    return e

def interval(z, length):
    d=np.asarray(z,float)
    starts=np.random.default_rng(302641).integers(len(d),size=(5000, int(np.ceil(len(d)/length))))
    lookup=np.arange(len(d))//length
    positions=(starts[:,lookup] + np.arange(len(d))%length)%len(d)
    return np.quantile(d[positions].mean(1),[.025,.975]).tolist()

def score(frame,y,model,match,zero,block,group=None):
    errs=frame[[model,match,zero]].subtract(frame[y],axis=0)
    g=errs[match].abs()-errs[model].abs()
    if group is not None:
        z=g.groupby(frame[group]).mean().sort_index()
        assert len(z)==120 and np.isclose(z.mean(),g.mean())
    else:
        z=g
    return dict(n=len(g),mae=errs.abs().mean().to_dict(),rmse=np.sqrt((errs**2).mean()).to_dict(),
                gain_vs_match=float(g.mean()),ci95_vs_match=interval(z,block))

def monthly(name):
    v=pd.read_csv(I/(name+'.csv'),index_col=0)[name]
    v.index=pd.PeriodIndex(v.index,freq='M')
    assert v.index.is_unique
    return v

def expanding(A, Y, dates, oracle, h, specs, fixed, coef=False):
    # Estimation data are indexed by reference origin. The latest allowable
    # target endpoint for an origin t is t itself.
    emax=0.; start=dates[0]; state={}
    for t in dates:
        y=Y[t]
        can_train=Y.index[Y.index+h<=t]
        assert can_train.max()+h<=t
        assert not t in can_train
        assert abs(y-oracle.loc[str(t),'actual_change'])<1e-8
        if coef:
            assert len(can_train)==int(oracle.loc[str(t),'n_train'])
        for name,cols in specs.items():
            x=np.column_stack([np.ones(len(can_train)),A.loc[can_train,cols]])
            beta=solve(x,Y.loc[can_train].values)
            row=np.r_[1.,A.loc[t,cols].to_numpy()]
            emax=max(emax,chk(row@beta,oracle.loc[str(t),name]))
            if t==start:
                state[name]=beta
            if fixed:
                emax=max(emax,chk(row@state[name],oracle.loc[str(t),name+'_fixed']))
            if coef and name==CAND:
                emax=max(emax,chk(beta[-1],oracle.loc[str(t),'interaction_coefficient']))
    return emax

def housing():
    w=pd.concat([monthly(k) for k in ('HOUST1F','COMPU1USA','UNDCON1USA')],axis=1).dropna()
    s={};u={};c={}
    for q in pd.period_range('1973Q1','2025Q4',freq='Q'):
        a=w.loc[q.asfreq('M','start'):q.asfreq('M','end')]
        assert len(a)==3
        s[q]=a.HOUST1F.mean()/4; c[q]=a.COMPU1USA.mean()/4; u[q]=a.UNDCON1USA.iloc[-1]
    B={q:max(0,u[q]-s[q]) for q in u}; rows={}
    for q in pd.period_range('1975Q1','2025Q3',freq='Q'):
        def gap(r):
            scale=sum(r[q-j-1] for j in range(4))
            return 0 if scale==0 else r[q]*sum(c[q-j] for j in range(4))/scale-c[q]
        rows[q]=[gap(B),gap(u),s[q]-c[q],u[q],c[q]-c[q-1],c[q-1]-c[q-2],s[q-1],s[q-2],c[q+1]-c[q]]
    panel=pd.DataFrame.from_dict(rows,orient='index',columns='m b d u c cp s sp y'.split())
    f=readfile('housing_predictions.csv')
    ds=pd.period_range('2000Q1','2025Q3',freq='Q')
    assert f.index.tolist()==ds.astype(str).tolist() and len(ds)==103
    assert (f[['Persistence','Persistence_fixed']]==0).all().all()
    specs={'Mature pipeline':['m','d'],'Total pipeline':['b','d'],'AR + starts':['c','cp','d','s','sp'],
           'All terms':['m','b','d','u','c','cp']}
    res=score(f,'actual_change','Mature pipeline','Total pipeline','Persistence',8)
    res['max_prediction_diff']=expanding(panel,panel.y,ds,f,1,specs,True)
    return res
out['housing']=housing()

def vintage(name):
    with zipfile.ZipFile(V/(name+'_periods.zip')) as z:
        payload=z.read('obs._by_real-time_period.csv')
    out.setdefault('sha256_members',{})[name]=hashlib.sha256(payload).hexdigest()
    a=pd.read_csv(io.BytesIO(payload),parse_dates=[0,2,3])
    a.columns=['obs','value','start','end']
    a.end=a.end.fillna(pd.Timestamp.max)
    a=a.sort_values(['obs','start'])
    prev=a.groupby('obs').end.shift()
    assert ((a.start-prev).dropna()==pd.Timedelta(days=1)).all()
    def asof(t):
        snapshot=a[(a.start<=t)&(a.end>=t)&(a.obs<=t)].set_index('obs').value
        assert snapshot.index.is_unique
        if name=='UNRATE':
            snapshot.index=snapshot.index.to_period('M')
        return snapshot.to_dict()
    return asof

def sat(t):
    end=t.end_time.normalize()
    return end-pd.offsets.Day((end.weekday()-5)%7)
h=np.log(2)
def feature(I0,C0,U0,t):
    if any(not np.isfinite(U0.get(t-j,np.nan)) for j in range(7)):return None
    origin=sat(t)
    dates=[origin-pd.offsets.Day(7*j) for j in range(21)]
    i=np.array([I0.get(d,np.nan) for d in dates])
    c=np.array([C0.get(d,np.nan) for d in dates])
    if not (np.isfinite(i).all() and np.isfinite(c).all()):return None
    x=np.clip(np.log(i[:4].mean()/i[4:17].mean()),-h,h)
    p=np.clip(np.log(c[4:8].sum()/i[4:8].sum())-np.log(c[8:].sum()/i[8:].sum()),-h,h)
    g=np.clip(np.log(c[:4].mean()/c[4:17].mean()),-h,h)
    return [U0[t]-U0[t-3],x,p,x*p,g]+[U0[t-j]-U0[t-j-1] for j in range(6)]

CAND='Signed pressure interaction'; ADD='Additive distinct windows'
cols='m x p xp g'.split()+list(range(6))
models={'Unemployment AR':list(range(6)),'Initial only':['m','x'],ADD:['m','x','p'],
        'Additive recent claims':['m','x','g'],CAND:['m','x','p','xp']}
def national(asof):
    z=readfile('vintage_predictions.csv' if asof else 'labor_predictions.csv')
    assert (z['No change']==0).all()
    if not asof: assert (z['No change_fixed']==0).all()
    if asof:
        getI,getC,getU=map(vintage,['ICSA','CCSA','UNRATE'])
        cutoff=lambda t:(t+1).start_time+pd.Timedelta(days=14)
        base=cutoff(pd.Period('2010-03',freq='M'))
        ic,cc,u=getI(base),getC(base),getU(base)
        last='2009-09';first='2010-03'
    else:
        w=pd.read_csv(I/'claims.csv',index_col=0,parse_dates=[0])
        ic,cc,u=w.ICSA.to_dict(),w.CCSA.to_dict(),monthly('UNRATE').to_dict()
        last='2024-12';first='2000-01'
    rows={}
    for t in pd.period_range('1968-01',last,freq='M'):
        v=feature(ic,cc,u,t)
        assert v is not None
        rows[t]=v+[u[t+6]-u[t]]
    missed=[]
    test=[]
    for t in pd.period_range(first,'2024-12',freq='M'):
        if asof:
            now=cutoff(t)
            u=getU(now)
            v=feature(getI(now),getC(now),u,t)
            y=getU(cutoff(t+6)).get(t+6,np.nan)
            if v is None or not np.isfinite(y):
                missed.append(str(t));continue
            rows[t]=v+[y-u[t]]
            assert z.loc[str(t),'information_cutoff']==now.date().isoformat()
            assert z.loc[str(t),'target_cutoff']==cutoff(t+6).date().isoformat()
        test.append(t)
    assert z.index.tolist()==[str(t) for t in test]
    assert missed==(['2013-03','2013-09','2017-12'] if asof else [])
    A=pd.DataFrame.from_dict(rows,orient='index',columns=cols+['y']).sort_index()
    r=score(z,'actual_change',CAND,ADD,'No change',12)
    r['max_prediction_or_coefficient_diff']=expanding(A,A.y,test,z,6,models,not asof,asof)
    r['omitted']=missed
    diff=abs(z.actual_change-z[ADD])-abs(z.actual_change-z[CAND])
    r['six_offset_gain_Jan_to_Jun']=diff.groupby((pd.PeriodIndex(diff.index,freq='M').month-1)%6).mean().tolist()
    r['sum_gain']=float(diff.sum())
    r['largest_gain']=[diff.idxmax(),float(diff.max())]
    r['largest_loss']=[diff.idxmin(),float(diff.min())]
    r['months_beating_matched']=int((diff>0).sum())
    return r,z
out['latest'],revised=national(False)
out['vintages'],vt=national(True)
out['latest_same_175']=score(revised.loc[vt.index],'actual_change',CAND,ADD,'No change',12)

def geography():
    states='AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
    stateids={f'{i:02d}':st for i,st in zip([n for n in range(1,57) if n not in (3,7,14,43,52)],states)}
    divisions=['CT ME MA NH RI VT','NJ NY PA','IL IN MI OH WI','IA KS MN MO NE ND SD',
        'DE DC FL GA MD NC SC VA WV','AL KY MS TN','AR LA OK TX','AZ CO ID MT NV NM UT WY','AK CA HI OR WA']
    assert sorted(' '.join(divisions).split())==sorted(states)
    claims=pd.read_csv(S/'ar539.csv',usecols=['st','rptdate','c2','c3','c8'],parse_dates=['rptdate','c2'])
    claims=claims[claims.st.isin(states)&claims.rptdate.between('1986-11-01','2025-02-01')]
    assert (claims.rptdate-claims.c2==pd.Timedelta(days=7)).all()
    assert (claims.rptdate.dt.weekday==5).all()
    assert (claims[['c3','c8']]>0).all().all()
    out['claims_date_pairs_checked']=len(claims)
    Ii=claims.pivot(index='rptdate',columns='st',values='c3'); Cc=claims.pivot(index='c2',columns='st',values='c8')
    for label in ('state','division'):
        bystate=label=='state'
        la=pd.read_csv(S/('laus_sa.tsv' if bystate else 'laus_division.tsv'),sep='\t',skipinitialspace=True)
        la.columns=la.columns.str.strip()
        prefix='LASST' if bystate else 'LASRD'
        code=la.series_id.str.strip().str.extract('^'+prefix+r'([0-9]{2})0000000000003$')[0]
        la=la[code.notna() & la.period.str.match(r'M(0[1-9]|1[0-2])$')].copy()
        la['id']=code[la.index].map(stateids) if bystate else code[la.index].astype(int)
        la['t']=pd.PeriodIndex(la.year.astype(str)+'-'+la.period.str[1:],freq='M')
        la['u']=pd.to_numeric(la.value,errors='coerce')
        rates=la.dropna(subset=['id']).pivot(index='t',columns='id',values='u')
        groups={s:[s] for s in states if s!='DC'} if bystate else dict(enumerate([x.split() for x in divisions],81))
        m=pd.period_range('1988-01','2024-12',freq='M')
        ends=pd.DatetimeIndex([sat(t) for t in m])
        def avg(d,k):
            return sum(d.reindex(ends-pd.Timedelta(weeks=k+j)).to_numpy() for j in range(4))/4
        rebuilt=[]
        for code,members in groups.items():
            i=Ii[members].sum(axis=1,skipna=False); c=Cc[members].sum(axis=1,skipna=False)
            x=np.clip(np.log(avg(i,0)/avg(i,52)),-h,h)
            g=np.clip(np.log(avg(c,0)/avg(c,52)),-h,h)
            p=np.clip(np.log(avg(c,4)/avg(i,4))-np.log(avg(c,56)/avg(i,56)),-h,h)
            u=lambda k:rates[code].reindex(m+k).to_numpy()
            rebuilt.append(pd.DataFrame({'month':m.astype(str),label:code,'i':x,'p':p,'ip':x*p,'c':g,'mom':u(0)-u(-3),'y':u(6)-u(0)}))
        p=pd.concat(rebuilt).dropna().set_index([label,'month']).sort_index()
        official=pd.read_csv(R/(label+'_feature_panel.csv'))
        official=official[official.month.between('1988-01','2024-12')].set_index([label,'month']).sort_index()
        assert p.index.equals(official.index)
        fd=chk(p.values,official[p.columns].values)
        hold='AL CA CO IL MA MI NC NY TX WA'.split() if bystate else [81,83,88]
        ishold=p.index.get_level_values(0).isin(hold)
        t=p.index.get_level_values(1)
        tr=p[~ishold & (t<='2014-06')]
        te=p[ishold & (t>='2015-01')]
        oracle=pd.read_csv(R/(label+'_heldout_forecasts.csv')).set_index([label,'month']).sort_index()
        assert oracle.index.equals(te.index)
        assert len(te)==len(hold)*120
        cand='Claims-pressure interaction' if bystate else 'Claims-pressure'
        zero='Persistence' if bystate else 'No change'
        recent='Recent initial and continued' if bystate else 'Recent initial and continuing claims'
        assert (oracle[zero]==0).all()
        specs={'Momentum':['mom'],'Initial only':['mom','i'],'Matched additive':['mom','i','p'],
               recent:['mom','i','c'],cand:['mom','i','p','ip']}
        mx=0.
        for name,col in specs.items():
            b=solve(np.c_[np.ones(len(tr)),tr[col]],tr.y.to_numpy())
            mx=max(mx,chk(np.c_[np.ones(len(te)),te[col]]@b,oracle[name]))
        chk(oracle.y,te.y)
        r=score(oracle.reset_index(),'y',cand,'Matched additive',zero,12,'month')
        r.update(n_train=len(tr),max_prediction_diff=mx,max_input_diff=fd)
        out[label]=r
geography()
print(json.dumps(out,indent=2))

