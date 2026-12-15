"""Price-diffusion test on a restricted EIA development window. No holdout mode."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import pandas as pd
import xlrd

HERE = Path(__file__).resolve().parent
DATA = HERE/'private'
LINK = "https://www.eia.gov/dnav/pet/xls/"
RETAIL = "PET_PRI_GND_A_EPMR_PTE_DPGAL_W.xls"
SPOT = "PET_PRI_SPT_S1_D.xls"
REG = [f'R{j}0' for j in range(1,6)]
US = ['NUS',*REG]
MARKETS = ['RGC','Y35NY']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_table(book, sheet, keys):
    s = book.sheet_by_name(sheet)
    columns = [s.row_values(1).index(code) for code in keys]
    rows = {}
    for i in range(3,s.nrows):
        if s.cell_type(i,0) not in [2,3]:
            continue
        date = xlrd.xldate_as_datetime(s.cell_value(i,0),book.datemode).date()
        if not 1993 <= date.year <= 2017:
            continue
        if date in rows:
            raise ValueError("Duplicate date")
        rows[date] = [round(s.cell_value(i,j)*1000) if s.cell_type(i,j)==2 else np.nan for j in columns]
    result = pd.DataFrame.from_dict(rows,orient="index",columns=keys)
    result.index = pd.to_datetime(result.index)
    return result.sort_index()


def prices(fetch=False, record=False):
    if sha(HERE/'SCREEN.md')!=(HERE/'screen.sha256').read_text().split()[0]:
        raise ValueError("Changed screen lock")
    raw_lock = {path:s for s,path in [row.split() for row in (HERE/'raw.sha256').read_text().splitlines()]}
    DATA.mkdir(exist_ok=True)
    books = {}
    status = {}
    for name in (RETAIL,SPOT):
        dest = DATA/name
        if not dest.exists() and fetch:
            with urlopen(LINK+name,timeout=100) as response:
                data = response.read()
            with dest.open('xb') as out:
                out.write(data)
        match = sha(dest)==raw_lock['private/'+name]
        if not match and record:
            raise ValueError("Raw lock mismatch during registration")
        status[name] = "original" if match else "container changed; comparing bounded extract"
        books[name] = xlrd.open_workbook(str(dest),on_demand=True)
    keys = [f'EMM_EPMR_PTE_{i}_DPG' for i in US]
    retail = read_table(books[RETAIL],'Data 1',keys[:1]).join(
        read_table(books[RETAIL],'Data 2',keys[1:]),how='outer')
    retail.columns = US
    spot = read_table(books[SPOT],'Data 2',[f'EER_EPMRU_PF4_{i}_DPG' for i in MARKETS])
    spot.columns = MARKETS
    meta = {}
    for name,frame in [('retail',retail),('spot',spot)]:
        f = DATA/(name+'.csv')
        frame.to_csv(f,index_label='date',float_format='%.0f',lineterminator='\n')
        meta[name] = {'sha256':sha(f),'n':len(frame),'units':'integer thousandths of USD per gallon'}
    if record:
        with (HERE/'extract.json').open('x') as out:
            out.write(json.dumps(meta,indent=2)+'\n')
    if meta!=json.loads((HERE/'extract.json').read_text()):
        raise ValueError("Bounded EIA histories changed, refusing a revised-data fit")
    print(status)
    return retail,spot


def features(retail,spot):
    grid=pd.date_range('1993-01-01','2017-12-31',freq='W-MON')
    r=retail.reindex(grid)
    s=spot[spot.index.weekday<5].copy()
    s.index=s.index-pd.to_timedelta(s.index.weekday,unit='D')+pd.Timedelta(days=7)
    b=s.groupby(level=0)
    avg=b.mean().where(b.count()>=3).reindex(grid)
    changes=r.diff()/10
    x=changes[REG]
    d=changes.NUS
    z=np.sort(x.to_numpy(),axis=1)
    z=np.maximum(z[:,1],0)+np.minimum(z[:,3],0)
    frame=pd.DataFrame({'y':d.shift(-1),'constant':1.,'Z':z,'d':d},index=grid)
    for j in range(1,4):
        frame['d'+str(j)]=d.shift(j)
    phase=(grid-pd.Timestamp('1993-01-01')).days*(2*np.pi/365.2425)
    frame['sin']=np.sin(phase)
    frame['cos']=np.cos(phase)
    models={'AR':['constant','d','d1','d2','d3','sin','cos']}
    cost=[]
    for j in MARKETS:
        for k,v in [('gap',avg[j]-r.NUS),('diff',avg[j].diff()),('lag',avg[j].diff().shift(1))]:
            key=j+k
            frame[key]=v/10
            frame[key+'Abs']=v.abs()/10
            cost += [key,key+'Abs']
    models['cost']=models['AR']+cost
    frame['ad']=d.abs()
    for k in REG:
        frame[k]=x[k]
        frame['a'+k]=x[k].abs()
    models['regional']=models['cost']+REG+['a'+k for k in REG]+['ad']
    frame['median']=x.median(axis=1)
    frame['direction']=np.sign(x).sum(axis=1)
    frame['dispersion']=x.std(axis=1,ddof=0)
    models['matched']=models['regional']+['median','direction','dispersion']
    models['T2']=models['matched']+['Z']
    return frame.dropna(),models


def estimate(data,models):
    positions=np.flatnonzero(data.index.year>=2003)
    out=pd.DataFrame(index=data.index[positions])
    out['actual']=data.y
    out['zero']=0.
    out['momentum']=data.d
    out['Z']=data.Z
    y=data.y.to_numpy()
    if positions[0]<400:
        raise ValueError("Insufficient initial observations")
    details={}
    for name,cols in models.items():
        x=data[cols].to_numpy(float)
        pred=[]; slope=[]; cond=[]
        for p in positions:
            beta,_,rank,singular=np.linalg.lstsq(x[:p],y[:p],rcond=None)
            if rank<len(cols):
                raise ValueError(f'{name} not full rank')
            cond.append(singular[0]/singular[-1])
            pred.append(x[p]@beta)
            slope.append(beta[-1])
        out[name]=pred
        details[name]={'k':len(cols),'max_condition_X':float(max(cond)),
                       'final_slopes':dict(zip(cols,beta))}
    out['slope']=slope
    out['neutral']=out.T2-out.slope*out.Z
    return out,details,int(positions[0])


def hac(x,lag):
    n=len(x)
    u=x-x.mean()
    g=u@u
    for j in range(1,lag+1):
        g+=2*(1-j/(lag+1))*(u[j:]@u[:-j])
    return float(np.sqrt(max(g,0))/n)


def evaluate(out):
    controls=['zero','momentum','AR','cost','regional','matched']
    names=controls+['T2','neutral']
    err=out[names].subtract(out.actual,axis=0)
    active=out.Z.ne(0)
    result={'n':len(err),'start':str(err.index.min().date()),'end':str(err.index.max().date()),
            'active':int(active.sum()),'positive_fraction':float((out.slope>0).mean()),
            'final_slope':float(out.slope.iloc[-1]),'MAE':err.abs().mean().to_dict(),
            'RMSE':(err**2).mean().pow(.5).to_dict(),'bias':err.mean().to_dict(),
            'active_MAE':err[active].abs().mean().to_dict(),
            'segments_MAE':{str(k):v.abs().mean().to_dict() for k,v in err.groupby(err.index.year>=2010)},
            'year_MAE':{str(k):v.abs().mean().to_dict() for k,v in err.groupby(err.index.year)}}
    delta=err[controls].abs().rsub(err.T2.abs(),axis=0)
    diffs=delta.matched
    result['omit_year_mae_deltas']={str(k):float(diffs[diffs.index.year!=k].mean()) for k in sorted(set(err.index.year))}
    consecutive=bool((np.diff(err.index.to_numpy())==np.timedelta64(7,'D')).all())
    result['blocks']={}
    if consecutive:
        n=len(err)
        for length in [13,52]:
            rng=np.random.default_rng(20370+length)
            draws=rng.integers(n,size=(4999,(n+length-1)//length))
            ids=((draws[:,:,None]+np.arange(length))%n).reshape(4999,-1)[:,:n]
            ci={}
            for c in controls:
                z=delta[c].to_numpy()
                qlo,qhi=np.quantile(z[ids].mean(axis=1),[.025,.975])
                ci[c]=[2*z.mean()-qhi,2*z.mean()-qlo]
            result['blocks'][str(length)]={'basic_interval':ci,'HAC_SE_matched':hac(diffs.to_numpy(),length)}
    ma=result['MAE']; rms=result['RMSE']; best=min(ma[k] for k in controls)
    result['gates']={k:bool(v) for k,v in {
        'n':len(out)>=650,'active':active.sum()>=100,
        'signs':result['positive_fraction']>=2/3 and result['final_slope']>0,
        'mae':ma['T2']<=.98*best and best-ma['T2']>=.05,
        'rmse':rms['T2']<=min(rms[c] for c in controls),
        'segments':all(v['T2']<v['matched'] for v in result['segments_MAE'].values()),
        'omit_year':max(result['omit_year_mae_deltas'].values())<0,
        'neutralized':result['active_MAE']['T2']<result['active_MAE']['neutral'],
        'calendar':consecutive,'joint_intervals':consecutive and all(
        pair[1]<0 for b in result['blocks'].values() for pair in b['basic_interval'].values())}.items()}
    result['decision']='advance' if all(result['gates'].values()) else 'reject at development'
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='fetch any absent EIA workbooks')
    parser.add_argument('--register-extract',action='store_true',help='initial local lock only; no fit')
    args=parser.parse_args()
    r,s=prices(args.fetch,args.register_extract)
    if not args.register_extract:
        data,models=features(r,s)
        output,info,n0=estimate(data,models)
        results=evaluate(output)
        results.update(initial_training_n=n0,models=info)
        (HERE/'T2_results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
        print(results['decision'],results['n'],results['MAE'],results['gates'])
