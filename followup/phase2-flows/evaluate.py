"""Frozen US CPS flow benchmark; monthly, only 1994–2019 observations."""
from pathlib import Path
import hashlib,json,platform
import numpy as np
import pandas as pd

BASE=Path(__file__).resolve().parent
IN,OUT=BASE/'inputs', BASE/'results'
H=6
TRAIN=pd.date_range('1996-12-01','2009-06-01',freq='MS')
TEST=pd.date_range('2010-01-01','2019-06-01',freq='MS')
CODES=[f'LNS{i}00000' for i in (170,174,178,171,175,179,172,176,180)]
FLOW=['EU','EUN','EUN_mix36']
MODELS=FLOW+['no_change','drift','AR6','detrended_momentum']
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(name,start,end):
    file=IN/(name+'.csv')
    meta=json.loads((IN/'manifest.json').read_text())[name]
    assert meta['sha256']==hashfile(file)
    df=pd.read_csv(file,index_col=0,parse_dates=[0])
    assert df.index.equals(pd.date_range(start,end,freq='MS'))
    assert df.index.max()<=pd.Timestamp('2019-12-01')
    assert np.isfinite(df.values).all() and (df.values>=0).all()
    return df.astype(float)

def normalize(A):
    assert np.all(A>=0) and (A.sum(axis=1)>0).all()
    return A/A.sum(axis=1,keepdims=True)

def validate(P):
    assert (P>=0).all() and (P<=1).all() and np.isfinite(P).all()
    assert np.allclose(P.sum(axis=1),1,atol=1e-12,rtol=0)

def forecast(f,u,n,P):
    validate(P)
    base=np.array([f-u,u,n][:len(P)])
    assert (base>0).all()
    x=base/base.sum()
    xp=x@np.linalg.matrix_power(P,H)
    assert (xp>=0).all() and abs(xp.sum()-1)<1e-12
    return 100*xp[1]/(xp[0]+xp[1])-100*u/f

def transition_models(s,g):
    matrices=[]; pred=[]
    for date in TEST:
        flow=g.loc[date,CODES].to_numpy().reshape(3,3)
        eu=normalize(flow[:2,:2]); eun=normalize(flow)
        old=g.loc[g.index<date,CODES].tail(36).to_numpy().reshape(36,3,3)
        old_mix=old[:,2,1].sum()/old[:,2,:2].sum()
        exit_rate=eun[2,:2].sum()
        mix36=eun.copy()
        mix36[2,:2]=exit_rate*np.array([1-old_mix,old_mix])
        assert np.array_equal(eun[:2],mix36[:2]) and eun[2,2]==mix36[2,2]
        assert abs(eun[2,:2].sum()-mix36[2,:2].sum())<1e-12
        stock=s.loc[date]
        f,u,n=stock['CLF16OV'],stock['UNEMPLOY'],stock['LNS15000000']
        p={};q={'origin':date,'N_entry_rate':exit_rate,'U_mix_now':eun[2,1]/exit_rate,'U_mix_prior_36':old_mix}
        for name,P in zip(FLOW,(eu,eun,mix36)):
            p[name]=forecast(f,u,n,P)
            for i,r in enumerate('EUN'[:len(P)]):
                for j,c in enumerate('EUN'[:len(P)]): q[name+'_'+r+c]=P[i,j]
        matrices.append(q);pred.append(p)
    return pd.DataFrame(pred,index=TEST),pd.DataFrame(matrices).set_index('origin')

def aggregate_models(rate,y):
    X=pd.DataFrame(index=rate.index)
    X['constant']=1.
    for i in range(H): X[f'du_lag{i}']=rate.diff().shift(i)
    X['gap36']=rate-rate.rolling(36,min_periods=36).mean()
    X['momentum3']=rate.diff(3)
    pred=pd.DataFrame({'no_change':np.zeros(len(TEST))},index=TEST)
    coef={}
    for key,cols in [('drift',['constant']),('AR6',['constant']+[f'du_lag{i}' for i in range(H)]),
                     ('detrended_momentum',['constant','gap36','momentum3'])]:
        train=X.loc[TRAIN,cols]; test=X.loc[TEST,cols]; yy=y.loc[TRAIN]
        assert np.isfinite(train.values).all() and np.isfinite(test.values).all() and np.isfinite(yy).all()
        b,_,rank,_=np.linalg.lstsq(train,yy,rcond=None)
        assert rank==len(cols)
        pred[key]=test@b
        coef[key]=dict(zip(cols,b.tolist()))
    return pred,coef

def score(df):
    errors=df[MODELS].rsub(df.actual_change,axis=0)
    return {'n':len(df),'MAE_pp':errors.abs().mean().to_dict(),'RMSE_pp':np.sqrt((errors**2).mean()).to_dict(),
            'mean_actual_minus_forecast_pp':errors.mean().to_dict()}

def paired(df):
    n=len(df)
    starts=np.random.default_rng(1352026).integers(0,n,size=(5000,(n+11)//12))
    indices=((starts[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n]
    ae=df[MODELS].rsub(df.actual_change,axis=0).abs()
    stats={}
    for name in MODELS:
        if name=='EUN': continue
        d=(ae.EUN-ae[name]).to_numpy()
        z=d-d.mean()
        lrv=z@z/n+2*sum((1-k/7)*(z[k:]@z[:-k])/n for k in range(1,7))
        se=np.sqrt(lrv/n)
        stats[name]={'EUN_minus_rival_MAE_pp':float(d.mean()),'gain_percent':float(-100*d.mean()/ae[name].mean()),
                    'wins':int((d<0).sum()),'ties':int((d==0).sum()),'win_share':float((d<0).mean()),
                    'block12_CI95_pp':np.quantile(d[indices].mean(axis=1),[.025,.975]).tolist(),
                    'HAC6_SE_pp':float(se),'HAC6_CI95_pp':(d.mean()+np.array([-1,1])*1.959963984540054*se).tolist()}
    return stats

def main():
    assert hashfile(BASE/'PROTOCOL.md')==(BASE/'protocol.sha256').read_text().split()[0]
    assert len(TRAIN)==151 and len(TEST)==114
    assert TRAIN[-1]+pd.offsets.MonthBegin(H)==pd.Timestamp('2009-12-01')
    assert TEST[-1]+pd.offsets.MonthBegin(H)==pd.Timestamp('2019-12-01')
    s=load('stocks','1994-01-01','2019-12-01')
    g=load('flows','2007-01-01','2019-06-01')
    assert list(g.columns)==CODES and (s.values>0).all()
    assert (s.CLF16OV>s.UNEMPLOY).all()
    u=100*s.UNEMPLOY/s.CLF16OV
    y=u.shift(-H)-u
    plugs,matrices=transition_models(s,g)
    aggregate,coef=aggregate_models(u,y)
    df=pd.DataFrame({'target_month':TEST+pd.offsets.MonthBegin(H),'origin_u':u.loc[TEST],
                     'actual_change':y.loc[TEST]},index=TEST).join(plugs).join(aggregate)
    df.index.name='origin'
    assert df.index.equals(TEST) and not df.isna().any().any()
    scores=score(df)
    comparisons=paired(df)
    primary=comparisons['EU']
    checks={'minimum_1pct_vs_EU':primary['gain_percent']>=1.,
            'paired_intervals_both_below_zero_vs_EU':all(primary[k][1]<0 for k in ['block12_CI95_pp','HAC6_CI95_pp']),
            'beats_no_change_AR6_and_momentum':all(comparisons[k]['gain_percent']>0 for k in ['no_change','AR6','detrended_momentum']),
            'diagnostic_current_mix_beats_prior_mix':comparisons['EUN_mix36']['gain_percent']>0}
    results={'scope':'Internal discovery on revised pre-2020 U.S. data only; not a real-time backtest.',
             'training_origins':['1996-12','2009-06',len(TRAIN)],'test_origins':['2010-01','2019-06',len(TEST)],
             'training_endpoints':['1997-06','2009-12'],'test_endpoints':['2010-07','2019-12'],
             'ols_coefficients':coef,'scores':scores,'paired':comparisons,'checks':checks,
             'subperiods':{'origins_2010_14':score(df[df.index.year<=2014]),'origins_2015_19h1':score(df[df.index.year>=2015])},
             'software':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__},
             'hashes':{p:hashfile(BASE/p) for p in ['PROTOCOL.md','collect.py','evaluate.py','inputs/manifest.json','inputs/flows.csv','inputs/stocks.csv']}}
    OUT.mkdir(exist_ok=True)
    matrices.to_csv(OUT/'matrices.csv',date_format='%Y-%m-%d')
    df.to_csv(OUT/'predictions.csv',date_format='%Y-%m-%d')
    (OUT/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print(json.dumps({key:results[key] for key in ('scores','paired','checks')},indent=2))
if __name__=='__main__':main()
