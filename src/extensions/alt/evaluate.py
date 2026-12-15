"""Run the prespecified reserve-cover squeeze forecast. Python >=3.10; numpy, pandas, scipy."""
import hashlib, json, platform
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from scipy.optimize import least_squares

BASE=Path(__file__).resolve().parent
def digest(p): return hashlib.sha256((BASE/p).read_bytes()).hexdigest()
def withheld(iso):
    return int(hashlib.sha256(iso.upper().encode('ascii')).hexdigest(),16)%5==0

def panel():
    verify=json.loads((BASE/'sources.json').read_text())
    assert verify['wdi.csv_SHA256']==digest('wdi.csv'), 'Input hash differs'
    assert (BASE/'protocol.sha256').read_text().split()[0]==digest('protocol.md'),'Protocol was changed'
    df=pd.read_csv(BASE/'wdi.csv').sort_values(['iso3','year']).reset_index(drop=True)
    assert df['iso3'].str.fullmatch(r'[A-Z0-9]{3}').all()
    assert not df.duplicated(['iso3','year']).any()
    assert df.groupby('iso3')['year'].apply(lambda x:x.tolist()==list(range(1970,2025))).all()
    a=df['account']
    df.loc[df['cover']<0,'cover']=np.nan
    g=df.groupby('iso3')['account']
    prev=pd.concat([g.shift(i) for i in range(1,6)],axis=1)
    df['target_year']=df.year+1
    df['withheld']=df.iso3.map(withheld)
    df['change']=g.shift(-1)-a
    df['intercept']=1.
    df['gap']=prev.median(axis=1,skipna=False)-a
    df['deficit']=(-a).clip(lower=0)
    df['shortfall']=(1-df.cover/3).clip(lower=0)
    df['squeeze']=df['deficit']*df['shortfall']
    df['lag_change']=a-g.shift(1)
    df['log_cover']=np.log1p(df.cover)
    features=['account','cover','gap','deficit','shortfall','squeeze','lag_change','log_cover','change']
    ok=np.isfinite(df[features]).all(axis=1)
    elig=df.target_year.between(1976,2024)
    counts={'source_economies':int(df.iso3.nunique()),'possible_target_rows':int(elig.sum()),
            'dropped_for_missing_data':int((elig&~ok).sum()),'eligible_rows':int((elig&ok).sum())}
    return df[ok&elig].copy(),counts

def fit(train,test):
    same=['intercept','gap','deficit','shortfall']
    forms={'additive':same,'candidate':same+['squeeze'],'dynamic':same+['account','lag_change','log_cover']}
    params={}
    test['no_change']=0.
    for model,cols in forms.items():
        x=train[cols].to_numpy(dtype=float)
        y=train.change.to_numpy(dtype=float)
        assert np.linalg.matrix_rank(x)==x.shape[1]
        # With a callable Jacobian, pass a copy: least_squares can rescale its rows in place.
        result=least_squares(lambda b:x@b-y,np.zeros(len(cols)),jac=lambda b:x.copy(),loss='huber',f_scale=3.,
                             ftol=1e-13,xtol=1e-13,gtol=1e-12,max_nfev=1000)
        assert result.success
        b=result.x
        assert np.max(np.abs(x.T@np.clip(x@b-y,-3,3)))/len(y)<1e-5
        test[model]=test[cols].to_numpy(dtype=float)@b
        params[model]=dict(zip(cols,b.tolist()))
    return test,params

names=['no_change','additive','dynamic','candidate']
def loss(tab):
    err=tab[names].sub(tab.change,axis=0)
    avg=err.abs().mean()
    rms=(err.pow(2).mean())**.5
    return dict(n=len(tab),economies=int(tab.iso3.nunique()),years=int(tab.target_year.nunique()),
                mae=avg.to_dict(),rmse=rms.to_dict(),mae_savings_pp=(avg-avg['candidate']).to_dict(),
                mae_reduction_pct=(100*(1-avg['candidate']/avg)).to_dict())

def grouped(tab,by):
    records=[]
    for lev,part in tab.groupby(by,sort=True):
        rec=loss(part)
        records.append({by:lev,'n':len(part),**{f'mae_{key}':v for key,v in rec['mae'].items()},
                        'saved_vs_additive':rec['mae_savings_pp']['additive']})
    return pd.DataFrame(records)

def intervals(tab):
    """Paired out-of-sample MAE savings; do not refit. Preserve panels within clusters."""
    rand=np.random.default_rng(51215)
    out={}
    for by in ['iso3','target_year']:
        grp=tab.groupby(by,sort=True).saved_vs_additive.agg(['sum','count'])
        n=len(grp); nboot=10000
        if by=='iso3':
            idx=rand.integers(0,n,size=(nboot,n))
        else:
            assert grp.index.tolist()==list(range(2005,2025))
            first=rand.integers(0,n,size=(nboot,(n+2)//3))
            idx=((first[:,:,None]+np.arange(3))%n).reshape(nboot,-1)[:,:n]
        vals=grp['sum'].to_numpy()[idx].sum(axis=1)/grp['count'].to_numpy()[idx].sum(axis=1)
        out[by+'_percentile95']=np.quantile(vals,[.025,.975]).tolist()
    return out

def main():
    panel_all,counts=panel()
    train=panel_all[(panel_all.target_year<=2004)&(~panel_all.withheld)].copy()
    test=panel_all[panel_all.target_year>=2005].copy()
    assert train.target_year.max()==2004 and test.target_year.min()==2005
    assert set(train.iso3).isdisjoint(test.loc[test.withheld,'iso3'])
    fitcomp=test.iso3.isin(train.iso3)
    test['seen_country']=fitcomp
    test,coef=fit(train,test)
    test['saved_vs_additive']=(test.change-test.additive).abs()-(test.change-test.candidate).abs()
    sections={'all':test,'past_2005_14':test[test.target_year<=2014],'recent_2015_24':test[test.target_year>=2015],
              'withheld_countries':test[test.withheld],'seen_training_countries':test[fitcomp],
              'never_seen_any_reason':test[~fitcomp],'binding_diagnostic':test[test['squeeze']>0],
              'nonbinding_diagnostic':test[test['squeeze']==0]}
    scores={name:loss(t) for name,t in sections.items()}
    gp={key:grouped(test,key) for key in ['iso3','target_year','region']}
    cluster={key:{'n':len(d),'share_improved':float((d.saved_vs_additive>0).mean()),
                  'mean_savings_pp':float(d.saved_vs_additive.mean()),
                  'median_savings_pp':float(d.saved_vs_additive.median())} for key,d in gp.items()}
    ci=intervals(test)
    checks={'squeeze_coefficient_positive':coef['candidate']['squeeze']>0,
            **{f'overall_MAE_gain_at_least_1pct_vs_{name}':scores['all']['mae_reduction_pct'][name]>=1.0 for name in names[:-1]},
            **{f'lower_bound_positive_{key}':v[0]>0 for key,v in ci.items()},
            **{f'positive_gain_{sec}':scores[sec]['mae_savings_pp']['additive']>0 for sec in ['past_2005_14','recent_2015_24','withheld_countries']}}
    info=dict(training={'n':len(train),'economies':int(train.iso3.nunique()),'years':[1976,2004]},
              counts=counts,held_out_iso3=sorted(test.loc[test.withheld,'iso3'].unique()),coefficients=coef,
              scores=scores,clusters=cluster,MAE_saved_vs_additive_pp=ci,checks=checks,accepted=all(checks.values()),
              software=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__),
              hashes={p:digest(p) for p in ['protocol.md','evaluate.py','wdi.csv','sources.json','fetch.py']})
    test.to_csv(BASE/'predictions.csv',index=False)
    for by,d in gp.items(): d.to_csv(BASE/f'by_{by}.csv',index=False)
    (BASE/'results.json').write_text(json.dumps(info,indent=2,allow_nan=False)+'\n')
    print('Accepted:',info['accepted'],'training:',info['training'])
    print('Candidate:',coef['candidate'])
    for key,sub in scores.items():
        print(key, sub['n'],sub['economies'],dict((k,round(v,6)) for k,v in sub['mae'].items()),'gain vs additive %:',round(sub['mae_reduction_pct']['additive'],4))
    print('Intervals',ci)
    print('Clusters',cluster)
    print('Checks',checks)

if __name__=='__main__': main()
