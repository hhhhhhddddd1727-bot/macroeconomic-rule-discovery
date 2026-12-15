"""Strictly bounded development exercise A (run from any working directory)."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen
import json
import math

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
TICKERS = ('CUUR0000SEHA','CPIAUCNS','USSTHPI','MORTGAGE30US')
CONTROLS = ('persistence','mean20','AR','macro','linear','matched')
CANDIDATES = ('A1','A2')
Q = pd.period_range('1975Q1','2014Q4',freq='Q')
DEV = pd.period_range('1996Q1','2013Q4',freq='Q')
SEASONS = ['r0','r1','r2','r3']
MACRO = ['r0','r1','p','d']
LINEAR = MACRO + ['g','f']
MATCH = LINEAR + ['g_plus','f_plus']
DESIGN = {'AR': SEASONS, 'macro': MACRO, 'linear': LINEAR, 'matched': MATCH,
          'A1': MATCH+['z1'], 'A2': MATCH+['z2']}


def verified_files(download):
    """Verify all checksums before estimating; never silently use revised bytes."""
    checks = {}
    for manifest in ('protocol.sha256','sources.sha256'):
        for line in (ROOT/manifest).read_text().splitlines():
            sha, path = line.strip().split()
            checks[path] = sha
    paths = ['protocol.md'] + [f'raw/{s}.csv' for s in TICKERS]
    assert set(checks)==set(paths)
    for rel in paths:
        path = ROOT/rel
        if download and not path.exists() and rel.startswith('raw/'):
            uri = ('https://fred.stlouisfed.org/graph/fredgraph.csv?id='
                   + path.stem + '&cosd=1975-01-01&coed=2014-12-31')
            with urlopen(uri,timeout=90) as f:
                b = f.read()
            if hashlib.sha256(b).hexdigest()!=checks[rel]:
                raise ValueError(f'{rel}: archive changed; not writing or fitting revised bytes')
            path.parent.mkdir(exist_ok=True)
            with path.open('xb') as f:
                f.write(b)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=checks[rel]:
            raise ValueError(f'Integrity failure: {rel}')


def quarterly():
    x = pd.DataFrame(index=Q)
    for name, ticker, count in zip(['R','P','H','i'],TICKERS,[3,3,1,None]):
        a = pd.read_csv(ROOT/'raw'/f'{ticker}.csv',parse_dates=['observation_date'],
                        index_col='observation_date')
        assert a.columns.tolist()==[ticker] and a.index.is_unique and a.index.is_monotonic_increasing
        assert (a[ticker]>0).all() and np.isfinite(a[ticker]).all()
        if count==3:
            assert a.index.to_period('M').equals(pd.period_range('1975-01','2014-12',freq='M'))
        group = a[ticker].groupby(a.index.to_period('Q'))
        assert group.size().index.equals(Q)
        assert (group.size()==count).all() if count else (group.size()>=11).all()
        x[name] = group.mean()
    return x


def features(x):
    def y4(v): return 100*np.log(v/v.shift(4))
    f = pd.DataFrame(index=x.index)
    i = x.i / 1200
    d = y4(i / (1-(1+i)**(-360)))
    r = y4(x.R)
    for k in range(4): f[f'r{k}'] = r.shift(k)
    f['p'], f['d'] = y4(x.P), d
    f['f'], f['g'] = d.shift(1), (y4(x.H)-r).shift(1)
    f['g_plus'], f['f_plus'] = f.g.clip(lower=0), f.f.clip(lower=0)
    f['z1'] = (f.g+f.f).clip(lower=0)-f.g_plus-f.f_plus
    f['z2'] = np.minimum(f.g_plus,f.f_plus)
    f['actual'] = 100*np.log(x.R.shift(-4)/x.R)
    f['mean20'] = r.rolling(20).mean()
    return f


def ols(f, names, t):
    tr = f.loc['1976Q4':t-4]
    assert len(tr)>=70 and tr.index[-1]+4==t
    X = np.column_stack((np.ones(len(tr)), tr[names]))
    y = tr.actual.to_numpy()
    assert np.isfinite(X).all() and np.isfinite(y).all()
    b, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
    assert rank==X.shape[1]
    val = np.r_[1., f.loc[t,names].to_numpy()]
    return val @ b, val[:-1] @ b[:-1], b, X, y


def predict(f, origins):
    rows = []
    for t in origins:
        row = dict(origin=str(t),target_end=str(t+4),n_fit=len(f.loc['1976Q4':t-4]),
                   unit='100_log_points',actual=f.loc[t,'actual'],
                   persistence=f.loc[t,'r0'],mean20=f.loc[t,'mean20'])
        for name, xs in DESIGN.items():
            yhat, neutral, b, _, _ = ols(f, xs, t)
            row[name]=yhat
            if name in CANDIDATES:
                row[name+'_slope'] = b[-1]
                row[name+'_active'] = int(abs(f.loc[t,xs[-1]])>1e-10)
                row[name+'_neutral'] = neutral
        rows.append(row)
    return pd.DataFrame(rows)


def nw(x, lag):
    """Bartlett long-run standard error of sample mean, no d.f. scaling."""
    a = x - x.mean(axis=0)
    s = (a*a).sum(axis=0)
    for k in range(1,lag+1):
        s += 2*(1-k/(lag+1))*(a[k:]*a[:-k]).sum(axis=0)
    return np.sqrt(np.maximum(0.,s))/len(a)


def circular(n,k):
    rng = np.random.default_rng(31030+k)
    idx = rng.integers(0,n,size=(9999,math.ceil(n/k)))
    return ((idx[:,:,None]+np.arange(k)) % n).reshape(len(idx),-1)[:,:n]


def coefficient_table(f):
    # Influence contributions for HAC tests of last expanding-window slopes.
    rows = []
    for model,xs in DESIGN.items():
        _, _, b, X, y = ols(f,xs,DEV[-1])
        resid = y-X@b
        u = X @ np.linalg.inv(X.T @ X)
        inf = u*resid[:,None]
        # OLS residualized influences sum to zero to roundoff.
        se = len(y)*nw(inf,4)
        for key,val,s in zip(['intercept']+xs,b,se):
            rows.append(dict(model=model,term=key,estimate=val,se_HAC4=s,
                             lower95=val-1.95996398454*s,upper95=val+1.95996398454*s,
                             p_two_sided=math.erfc(abs(val/s)/math.sqrt(2)),n_fit=len(y),
                             train_last_origin=str(DEV[-1]-4)))
    return pd.DataFrame(rows)


def diagnostics(df):
    err = {m: (df[m]-df.actual).to_numpy() for m in CONTROLS+CANDIDATES}
    ae = {m: abs(e) for m,e in err.items()}
    n = len(df)
    assert n==72
    year = df.origin.str[:4].astype(int).to_numpy()
    masks = {'full':np.ones(n,dtype=bool),'first_half':year<=2004,'second_half':year>=2005}
    masks.update({f'Q{k+1}': np.arange(n)%4==k for k in range(4)})
    scores = []
    for name,mask in masks.items():
        for m,e in err.items():
            scores.append(dict(window=name,model=m,n=int(mask.sum()),mae=ae[m][mask].mean(),
                               rmse=np.sqrt((e[mask]**2).mean()),bias=e[mask].mean()))
    pd.DataFrame(scores).to_csv(OUT/'scores.csv',index=False)
    pairs = []
    blocks = {k:circular(n,k) for k in (4,8,12)}
    gate = {}
    neutral = []
    for m in CANDIDATES:
        p = []
        for c in CONTROLS:
            gap = ae[m]-ae[c]
            d = gap.mean()
            s = nw(gap,4)
            pv = .5*math.erfc(-d/s/math.sqrt(2))
            p.append(pv)
            deletion = [gap[year!=y].mean() for y in np.unique(year)]
            pair = dict(candidate=m,control=c,mae_delta=d,gain_percent=-100*d/ae[c].mean(),
                        se_hac4=s,lo_hac4=d-1.95996398454*s,hi_hac4=d+1.95996398454*s,
                        p_one_sided=pv,delete_year_low=min(deletion),delete_year_high=max(deletion),
                        wins=int((gap<0).sum()))
            for k,idx in blocks.items():
                lo,hi = 2*d-np.quantile(gap[idx].mean(axis=1),[.975,.025])
                pair[f'lo_b{k}'],pair[f'hi_b{k}']=lo,hi
            pairs.append(pair)
        slopes = df[m+'_slope'].to_numpy()
        active = df[m+'_active'].to_numpy().astype(bool)
        zero_ae = abs(df[m+'_neutral']-df.actual).to_numpy()
        neutral.append(dict(candidate=m,n_positive=int((slopes>0).sum()),last_slope=slopes[-1],
                            n_active=int(active.sum()),mae_active=ae[m][active].mean(),
                            fixed_zero_mae_active=zero_ae[active].mean(),
                            matched_mae_active=ae['matched'][active].mean(),
                            mae_inactive=ae[m][~active].mean(),
                            matched_mae_inactive=ae['matched'][~active].mean()))
        best = min(CONTROLS,key=lambda c:ae[c].mean())
        gate[m] = dict(best_control=best,conjunction_p=max(p),
            test_size=bool(ae[m].mean()<=min(.95*ae[best].mean(),ae[best].mean()-.025)),
            test_rmse=bool(np.mean(err[m]**2)<=min(np.mean(err[c]**2) for c in CONTROLS)),
            test_halves=all(ae[m][h].mean()<ae[c][h].mean()
                            for h in (year<=2004,year>=2005) for c in ('matched','persistence')),
            test_slope=bool((slopes>0).sum()>=2*n/3 and slopes[-1]>0),
            test_active=bool(active.sum()>=8 and ae[m][active].mean()<zero_ae[active].mean()))
    adj=0.
    for i,m in enumerate(sorted(gate,key=lambda c:gate[c]['conjunction_p'])):
        adj = min(1.,max(adj,(len(gate)-i)*gate[m]['conjunction_p']))
        gate[m]['holm_p']=adj
        gate[m]['test_significance']=adj<=.10
        gate[m]['advance']=all(v for k,v in gate[m].items() if k.startswith('test_'))
    pd.DataFrame(pairs).to_csv(OUT/'comparisons.csv',index=False)
    pd.DataFrame(neutral).to_csv(OUT/'ablation.csv',index=False)
    (OUT/'gate.json').write_text(json.dumps(gate,indent=2,allow_nan=False)+'\n')
    print(pd.DataFrame(scores).head(8).to_string(index=False))
    print(pd.DataFrame(neutral).to_string(index=False))
    print(json.dumps(gate,indent=2))


def check_time(x,ledger):
    # Truncate as of every origin and blank unavailable current HPI.
    for k,t in enumerate(DEV):
        prefix = x.loc[:t].copy()
        prefix.loc[t,'H']=np.nan
        replay = predict(features(prefix),[t])
        for name in CONTROLS+CANDIDATES:
            assert abs(ledger.loc[k,name]-replay.loc[0,name])<1e-9


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download',action='store_true',help='Fetch missing development files only')
    args=p.parse_args()
    verified_files(args.download)
    x = quarterly()
    f = features(x)
    ledger = predict(f,DEV)
    check_time(x,ledger)
    OUT.mkdir(exist_ok=True)
    ledger.to_csv(OUT/'development.csv',index=False)
    coefficient_table(f).to_csv(OUT/'coefficients.csv',index=False)
    diagnostics(ledger)

if __name__=='__main__':
    main()
