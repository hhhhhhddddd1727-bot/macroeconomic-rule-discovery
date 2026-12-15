from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import argparse,json
import numpy as np,pandas as pd
from openpyxl import load_workbook
R=Path(__file__).resolve().parent
def withheld(code):return int(sha256(code.encode('ascii')).hexdigest(),16)%5==0
def load(src):
    sheet=load_workbook(src,read_only=True,data_only=True)['Data']
    raw=sheet.iter_rows(values_only=True)
    names=next(raw);fields=['countrycode','year','rgdpna','rnna','emp','cgdpo']
    idx=[names.index(k) for k in fields]
    rows=[]
    for line in raw:
        iso,year=line[0],line[3]
        if iso is None or type(year) is not int or year>2006:continue
        if iso!='USA' and withheld(iso):continue
        vals=[line[i] for i in idx]
        if iso=='USA' and withheld(iso): # benchmark denominator only
            vals[2:4]=[None,None]
        rows.append(vals)
    p=pd.DataFrame(rows,columns=fields)
    assert not p.duplicated(['countrycode','year']).any()
    return p
def features(p):
    for k in ['rgdpna','rnna','emp','cgdpo']:
        p[k]=pd.to_numeric(p[k],errors='coerce').where(lambda x:x>0)
    usa=(p[p.countrycode=='USA'].set_index('year').cgdpo/p[p.countrycode=='USA'].set_index('year').emp)
    out=[]
    for c,z in p.groupby('countrycode'):
        if withheld(c):continue
        q=z.set_index('year').reindex(range(1950,2007))
        u=np.log(q.rgdpna/q.emp);e=np.log(q.emp);k=np.log(q.rnna/q.emp)
        K=100*k.diff(3)/3
        out.append(pd.DataFrame(dict(country=c,year=q.index,y=100*(u.shift(-3)-u)/3,M=100*u.diff(3)/3,L=100*u.diff(9)/9,E=100*e.diff(3)/3,G=np.log((q.cgdpo/q.emp)/usa),K=K,D=(-K).clip(lower=0))))
    return pd.concat(out,ignore_index=True).dropna()
def weights(data):
    w=1/data.groupby('country').country.transform('size').to_numpy()
    return w/w.sum()
def design(df,cs):return np.column_stack((np.ones(len(df)),df[cs].to_numpy()))
def metrics(y,p,w):
    err=y-p
    return {'country_balanced_mae':float(w@abs(err)), 'pooled_mae':float(abs(err).mean()),'country_balanced_rmse':float(np.sqrt(w@(err**2))), 'country_balanced_signed_actual_minus_forecast':float(w@err)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('pwt',type=Path);args=ap.parse_args()
    # Verify the recorded version before any input is parsed.
    freeze=(R/'p3_c01_protocol.sha256').read_text().split()[0]
    assert freeze==sha256((R/'P3_C01_SCREEN.md').read_bytes()).hexdigest()
    panel=features(load(args.pwt))
    fit=panel[panel.year.between(1975,1994)].copy()
    dev=panel[panel.year.between(1998,2003)].copy()
    assert len(fit)>300 and len(dev)>300 and not any(map(withheld,dev.country))
    w=weights(fit);q=weights(dev);y=dev.y.to_numpy()
    fitted={}
    preds={'recent_persistence':dev.M.to_numpy(),'long_persistence':dev.L.to_numpy(),'fixed_mean':np.repeat(w@fit.y,len(dev))}
    for label,cols in {'controls':['M','L','E','G'],'matched_linear':['M','L','E','G','K'],'candidate':['M','L','E','G','K','D']}.items():
        x=design(fit,cols);b,_,rank,_=np.linalg.lstsq(x*np.sqrt(w[:,None]),fit.y*np.sqrt(w),rcond=None)
        assert rank==x.shape[1]
        fitted[label]=dict(zip(['const',*cols],map(float,b)))
        preds[label]=design(dev,cols)@b
    score={k:metrics(y,v,q) for k,v in preds.items()}
    rival=min(['recent_persistence','long_persistence','fixed_mean','controls'],key=lambda k:score[k]['country_balanced_mae'])
    MAE=score['candidate']['country_balanced_mae']
    gain={k:float(1-MAE/score[k]['country_balanced_mae']) for k in [rival,'matched_linear']}
    out={'protocol_sha256':freeze,'provider_payload_sha256':sha256(args.pwt.read_bytes()).hexdigest(),'time_utc':datetime.now(timezone.utc).isoformat(),'fit_n':len(fit),'fit_countries':fit.country.nunique(),'development_n':len(dev),'development_countries':dev.country.nunique(),'fit_predictor_end':int(fit.year.max()),'development_predictor_end':int(dev.year.max()),'fit':fitted,'scores':score,'top_nonnested':rival,'mae_relative_gain':gain,'passes_screen':bool(fitted['candidate']['D']<0 and min(gain.values())>=.02),'holdout_scored':False}
    (R/'results'/'capital_screen.json').write_text(json.dumps(out,indent=2)+'\n')
    d=dev[['country','year','y']].copy()
    for k,v in preds.items():d[k]=v
    d.to_csv(R/'results'/'capital_development_forecasts.csv',index=False)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
