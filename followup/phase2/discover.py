import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
R=Path(__file__).resolve().parent
def featurize(z):
    z=z.sort_index().asfreq('MS')
    assert (z.temp.dropna()>=0).all() and (z.temp<=z.unemployed).all() and (z.unemployed<z.labor_force).all()
    u=100*z.unemployed/z.labor_force
    v=100*z.temp/z.labor_force
    return pd.DataFrame(dict(gap=u-u.rolling(36,min_periods=36).mean(),mom=u.diff(3),temp_mom=v.diff(3),target=u.shift(-6)-u))
def design(x,cols):
    return np.column_stack((np.ones(len(x)),x[cols].to_numpy(dtype=float)))
def fit(x,cols):
    X=design(x,cols);y=x.target.to_numpy()
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    assert rank==X.shape[1]
    u=y-X@beta
    Z=X*u[:,None]; meat=Z.T@Z
    for i in range(1,7):
        add=Z[i:].T@Z[:-i]
        meat+=(1-i/7)*(add+add.T)
    bread=np.linalg.inv(X.T@X)
    se=np.sqrt(np.diag(bread@meat@bread))
    ci=np.column_stack((beta-1.95996398454*se,beta+1.95996398454*se))
    return beta,{k:dict(coef=beta[j],se=se[j],p=2*norm.sf(abs(beta[j]/se[j])),ci=ci[j].tolist()) for j,k in enumerate(['const',*cols])}
def delta_ci(delta):
    rng=np.random.default_rng(1352026);n=len(delta);k=(n+11)//12
    starts=rng.integers(0,n,(5000,k))
    take=((starts[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n]
    return np.quantile(delta[take].mean(axis=1),[.025,.975]).tolist()
def main():
    raw=pd.read_csv(R/'raw'/'us_discovery.csv',index_col=0,parse_dates=True)
    d=featurize(raw).dropna()
    train=d.loc[:'2009-06-01']; dev=d.loc['2010-01-01':'2019-06-01']
    assert train.index.max()+pd.DateOffset(months=6)<dev.index.min() and len(train)>100 and len(dev)>90
    specs={'aggregate':['gap','mom'],'composition':['gap','mom','temp_mom']}
    p={'no_change':np.zeros(len(dev)),'drift':np.full(len(dev),train.target.mean())}
    co={}
    for n,cols in specs.items():
        beta,co[n]=fit(train,cols)
        p[n]=design(dev,cols)@beta
    y=dev.target.to_numpy()
    m={k:{'mae':float(abs(y-v).mean()),'rmse':float(np.sqrt(((y-v)**2).mean()))} for k,v in p.items()}
    pairs={k:{'mae_difference_composition_minus_baseline':float((abs(y-p['composition'])-abs(y-v)).mean()),'block_ci95':delta_ci(abs(y-p['composition'])-abs(y-v))} for k,v in p.items() if k!='composition'}
    result=dict(train_n=len(train),dev_n=len(dev),train_period=[str(train.index.min().date()),str(train.index.max().date())],development_period=[str(dev.index.min().date()),str(dev.index.max().date())],coefficients=co,metrics=m,paired=pairs,composition_gain_pct=100*(1-m['composition']['mae']/m['aggregate']['mae']))
    (R/'results'/'us_discovery.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
