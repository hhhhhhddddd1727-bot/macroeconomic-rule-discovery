"""Frozen USMPD term-structure diagnosis. Never export an event-value ledger."""
from pathlib import Path
from datetime import date
import argparse, hashlib, json
import numpy as np
from openpyxl import load_workbook
from scipy.stats import t

ROOT=Path(__file__).resolve().parents[1]
INPUT="5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae"
LOCK="d6a008455e7be09d77d60090899d7cb5c25bd5a580fe0963fc0a31d8104732c9"
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def panel_source(path):
    if digest(path)!=INPUT: raise ValueError("Not the locked December 2026 input")
    w=load_workbook(path,read_only=True,data_only=True)
    def extract(name):
        r=w[name].values; fields=next(r)
        ix={}
        for vals in r:
            a=dict(zip(fields,vals))
            d=a['Date'].date()
            if d in ix: raise ValueError(f"Duplicate date in {name}: {d}")
            ix[d]=a
        return ix
    s,p,m=map(extract,['Statements','Press Conferences','Monetary Events'])
    w.close()
    if not (set(p)<=set(s) and set(p)<=set(m)): raise ValueError("Unmatched PC date")
    return [(d,s[d],p[d],m[d]) for d in sorted(p)]

def risk_stat(samples):
    c=samples-samples.mean(axis=-2,keepdims=True)
    return np.sum(c[...,0]*c[...,3]-c[...,1]*c[...,2],axis=-1)/(c.shape[-2]-1)

def summary(rows,start,end,bootstrap=True):
    l,r=date.fromisoformat(start),date.fromisoformat(end)
    datein=[x for x in rows if l<=x[0]<=r]
    natural=[]; skips=dict(unscheduled=0,clock=0,incomplete=0)
    for d,s,p,m in datein:
        if s['Unscheduled']!=0 or m['Unscheduled']!=0: skips['unscheduled']+=1;continue
        if s['date_time']!=m['date_time'] or m['PC']!=1: raise ValueError(f"Mismatched event metadata at {d}")
        if (p['date_time']-s['date_time']).total_seconds()!=30*60: skips['clock']+=1;continue
        vals=[x[k] for x in (s,p,m) for k in ('ED2','ED4')]
        if not all(isinstance(z,(int,float)) and np.isfinite(z) for z in vals):
            skips['incomplete']+=1;continue
        natural.append((d,np.array(vals)*100))
    ds=np.array([x[0] for x in natural])
    a=np.stack([x[1] for x in natural])
    n=len(ds); y=a[:,:4]; n1=n-1
    C=np.cov(y,rowvar=False,ddof=1)
    K=C[:2,2:]
    point=float(risk_stat(y))
    if abs(point-(K[0,1]-K[1,0]))>1e-11: raise ValueError("inconsistent covariance")
    lod=np.array([risk_stat(np.delete(y,i,axis=0)) for i in range(n)])
    loy=np.array([risk_stat(y[[d.year!=yy for d in ds]]) for yy in sorted({d.year for d in ds})])
    pv=n*point-n1*lod; se=pv.std(ddof=1)/np.sqrt(n)
    ref=np.array([point-t.ppf(.975,n1)*se,point+t.ppf(.975,n1)*se])
    pv_pct=1 if se==0 else float(2*t.sf(abs(point/se),n1))
    c=y-y.mean(axis=0); products=c[:,0]*c[:,3]-c[:,1]*c[:,2]
    gaps=a[:,4:]-a[:,:2]-a[:,2:4]; ag=np.abs(gaps)
    f=(ag>0.02).mean(axis=0)
    desc=dict(eligible_metadata=len(datein),n=n,exclusions=skips,first=str(ds[0]),last=str(ds[-1]),K=K.tolist(),
              A=point,relative_A=float(point/np.sqrt(np.trace(C[:2,:2])*np.trace(C[2:,2:]))),
              corr=np.diag(np.corrcoef(y,rowvar=False)[:2,2:]).tolist(),
              std=y.std(axis=0,ddof=1).tolist(),pc_slope_sd=float((y[:,3]-y[:,2]).std(ddof=1)),
              mean=np.mean(y,axis=0).tolist(),closure_frac_gt_002=f.tolist(),
              closure_abs_median=np.median(ag,axis=0).tolist(),closure_abs_max=ag.max(axis=0).tolist(),
              jackknife_se=float(se),ref_ci=ref.tolist(),ref_p=pv_pct,
              leave_meeting=[float(lod.min()),float(lod.max())],
              leave_year=[float(loy.min()),float(loy.max())],
              max_abs_product_share=float(np.max(abs(products))/np.sum(abs(products))),
              unmodelled_antisymmetry_needed_bp_sq=abs(point))
    if not bootstrap:
        for k in ('jackknife_se','ref_ci','ref_p'): del desc[k]
        return desc
    draws={}
    for L in (3,5):
        rng=np.random.Generator(np.random.PCG64(41000+L))
        j=rng.integers(0,n,size=(19999,(n+L-1)//L))
        j=((j[:,:,None]+np.arange(L))%n).reshape(19999,-1)[:,:n]
        qs=np.quantile(risk_stat(y[j]),[0.025,.975])
        draws[str(L)]=qs.tolist()
    sign=np.sign(point)
    same=lambda x: bool((np.asarray(x)*sign>0).all())
    desc['block_ci']=draws
    desc['checks']=dict(coverage=n>=20,closure=bool((f<=.1).all()),
                        intervals=same(ref) and all(map(same,draws.values())),
                        deletions=same(lod) and same(loy))
    desc['qualifies']=all(desc['checks'].values())
    return desc

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',default=ROOT/'data/private/USMPD.xlsx',type=Path)
    p.add_argument('--out',default=ROOT/'results/usmpd_mechanisms.json',type=Path)
    q=p.parse_args()
    if digest(ROOT/'LOCK.md')!=LOCK: raise ValueError("Changed analysis protocol")
    rows=panel_source(q.source)
    ans=dict(lock_sha256=LOCK,source_sha256=INPUT,
             historical=summary(rows,'2022-03-01','2024-12-31'),
             transfer=summary(rows,'2025-01-01','2026-12-31'),
             eurodollar_description=summary(rows,'2019-01-01','2021-12-31',False))
    q.out.parent.mkdir(parents=True,exist_ok=True)
    result=json.dumps(ans,indent=2,allow_nan=False)+"\n"
    q.out.write_text(result)
    print(result,end="")
if __name__=='__main__':
    main()
