"""Revised WDI exploratory screen for C02, no holdout loader in this script."""
from pathlib import Path
import re,io,csv,json,zipfile,datetime,hashlib,time
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parent
CODES={'cpi':'FP.CPI.TOTL','deflator':'NY.GDP.DEFL.ZS','fx':'PA.NUS.FCRF','imports':'NE.IMP.GNFS.ZS','exports':'NE.EXP.GNFS.ZS'}
BOUND=2007
def reserved(code):return hashlib.sha256(('phase3:'+code).encode('ascii')).digest()[0]<64
def sha(x): return hashlib.sha256(x).hexdigest()
def fetch(pair):
    tag,code=pair
    href='https://api.worldbank.org/v2/en/indicator/'+code+'?downloadformat=csv'
    path=ROOT/'raw_fx'/(code+'.zip')
    if not path.is_file():
        for n in range(3):
            try:
                with urlopen(href,timeout=45) as request: b=request.read()
                if not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError(f'Not an archive: {code}')
                path.write_bytes(b)
                break
            except Exception:
                if n==2:raise
                time.sleep(2)
    b=path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        member,=[n for n in z.namelist() if n.startswith('API_') and n.endswith('.csv')]
        countries,=[n for n in z.namelist() if n.startswith('Metadata_Country_')]
        p=z.read(member)
        meta=pd.read_csv(io.BytesIO(z.read(countries)))
    ok=set(meta.loc[meta.Region.notna() & meta.Region.astype(str).str.strip().ne(''),'Country Code'])
    pstr=p.decode('utf-8-sig')
    header=next(i for i,l in enumerate(pstr.splitlines()[:8]) if 'Country Name' in l and 'Country Code' in l)
    with io.StringIO(pstr) as f:
        for _ in range(header):next(f)
        rows=csv.DictReader(f)
        records=[]
        for row in rows:
            c=row['Country Code']
            if c not in ok or not re.fullmatch('[A-Z]{3}',c) or reserved(c):continue
            for y in range(1968,BOUND+1):
                v=row.get(str(y),'')
                if v: records.append((c,y,float(v)))
    out=pd.DataFrame(records,columns=['country','year',tag]).set_index(['country','year'])
    assert out.index.is_unique and len(out)>1000
    return out,{'code':code,'source':href,'archive_sha256':sha(b),'primary_member_sha256':sha(p),'member':member,'prefix':pstr.splitlines()[:4],'public_license_policy':'https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets','read_until_year':BOUND,'discovery_n':len(out)}
def feature(z,code):
    q=z.droplevel(0).reindex(range(1968,BOUND+1))
    price=lambda k:100*np.log(q[k].where(q[k]>0)).diff()
    C=price('cpi'); G=price('deflator');Y=C-G;E=price('fx').clip(-50,50)
    M=(q.imports.shift(1).rolling(3,min_periods=3).mean()/100).clip(0,2)
    X=(q.exports.shift(1).rolling(3,min_periods=3).mean()/100).clip(0,2)
    return pd.DataFrame(dict(country=code,year=q.index,target=Y.shift(-1),Y=Y.clip(-50,50),Ylag=Y.shift(1).clip(-50,50),C=C.clip(-50,50),E=E,Elag=E.shift(1),M=M,X=X,import_term=E*M,export_term=E*X,net_term=E*(M-X)))
def weights(z):
    x=1/z.groupby('country').country.transform('size').to_numpy()
    return x/x.sum()
def X(p,cs):return np.column_stack((np.ones(len(p)),p[cs].to_numpy()))
def huber(X,v,w):
    # Scaled residual trick would change the threshold. Weighted objective is explicit instead.
    from scipy.optimize import minimize
    def comp(b):
        r=X@b-v;e=abs(r)
        return float(w@np.where(e<=5,.5*r*r,5*(e-2.5))),X.T@(w*np.clip(r,-5,5))
    b=np.linalg.lstsq(X*np.sqrt(w[:,None]),v*np.sqrt(w),rcond=None)[0]
    q=minimize(comp,b,method='BFGS',jac=True,options={'gtol':1e-10,'maxiter':2000})
    err=float(np.max(abs(comp(q.x)[1])))
    if not q.success and err>5e-6:raise RuntimeError((q.message,err))
    return q.x,err
def main():
    pr=(ROOT/'p3_c02_protocol.sha256').read_text().split()[0]
    assert pr==sha((ROOT/'P3_C02_SCREEN.md').read_bytes())
    with ThreadPoolExecutor(4) as pool: files=list(pool.map(fetch,CODES.items()))
    z=pd.concat([u for u,_ in files],axis=1).sort_index()
    p=pd.concat([feature(q,c) for c,q in z.groupby(level=0)],ignore_index=True)
    p=p.replace([np.inf,-np.inf],np.nan).dropna()
    a=p[p.year.between(1975,1990)].copy();b=p[p.year.between(1992,2006)].copy()
    assert len(a)>500 and len(b)>500 and not any(map(reserved,b.country))
    w=weights(a);q=weights(b);y=b.target.to_numpy()
    pred={'no_wedge':np.zeros(len(b)),'persistence':b.Y.to_numpy(),'two_year_mean':((b.Y+b.Ylag)/2).to_numpy()}
    cols=['Y','Ylag','C','E','Elag','M','X']
    fitted={}
    for name,ext in {'controls':[],'gross_import':['import_term'],'unrestricted':['import_term','export_term'],'net':['net_term']}.items():
        spec=cols+ext
        u,err=huber(X(a,spec),a.target.to_numpy(),w)
        pred[name]=X(b,spec)@u
        fitted[name]={'coefs':dict(zip(['const',*spec],map(float,u))),'gradient_max':err}
    scores={k:{'mae':float(q@abs(y-v)),'rmse':float(np.sqrt(q@((y-v)**2)))} for k,v in pred.items()}
    rivals=[min(('no_wedge','persistence','two_year_mean'),key=lambda k:scores[k]['mae']),min(('controls','gross_import'),key=lambda k:scores[k]['mae'])]
    gains={k:float(1-scores['net']['mae']/scores[k]['mae']) for k in [*rivals,'unrestricted']}
    ispass=bool(fitted['net']['coefs']['net_term']>0 and min(gains[k] for k in rivals)>=.02 and gains['unrestricted']>=0)
    out={'protocol_sha256':pr,'fitted':fitted,'scores':scores,'relative_gain':gains,'rivals':rivals,'train_n':len(a),'dev_n':len(b),'train_countries':a.country.nunique(),'dev_countries':b.country.nunique(),'sources':[v for _,v in files],'passes_screen':ispass,'holdout_scored':False,'executed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (ROOT/'results'/'exchange_screen.json').write_text(json.dumps(out,indent=2)+'\n')
    f=b[['country','year','target']].copy()
    for k,v in pred.items():f[k]=v
    f.to_csv(ROOT/'results'/'exchange_development_forecasts.csv',index=False)
    print(json.dumps({k:v for k,v in out.items() if k!='sources'},indent=2))
if __name__=='__main__':main()
