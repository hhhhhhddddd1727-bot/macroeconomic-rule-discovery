"""Second implementation: audit model inputs and primary scores from ALFRED snapshots.
No calls to payroll_test.py; Python 3.10+ standard library only.
"""
from pathlib import Path
from collections import defaultdict
from datetime import date, timedelta
from statistics import fmean
from zipfile import ZipFile
from math import log, sqrt, isclose
from hashlib import sha256
import io, csv, json

root=Path(__file__).resolve().parent
res=json.loads((root/'results.json').read_text())
rows=json.loads((root/'predictions.json').read_text())
for line in (root/'frozen.sha256').read_text().splitlines():
    checksum,fname=line.split()
    assert sha256((root/fname).read_bytes()).hexdigest()==checksum
tabs={}
for s,digest in res['source_sha256_uncompressed'].items():
    with ZipFile(root/'data'/f'{s}_periods.zip') as z:
        raw=z.read('obs._by_real-time_period.csv')
    assert sha256(raw).hexdigest()==digest
    bins=defaultdict(list)
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    assert next(reader)==['period_start_date',s,'realtime_start_date','realtime_end_date']
    for obs,val,start,end in reader:
        if val not in ('','.','NA'):
            bins[obs].append((start,end or '9999-12-31',float(val)))
    tabs[s]=bins

def fetch(sym,obs,v):
    matches=[val for start,end,val in tabs[sym][str(obs)] if start<=str(v)<=end]
    assert len(matches)<=1
    if matches: return matches[0]
    raise LookupError((sym,obs,v))

def month(t,lag=0,day=1):
    year,i=divmod(t.year*12+t.month-1+lag,12)
    return date(year,i+1,day)
def verify(a,b):
    assert isclose(a,b,rel_tol=1e-10,abs_tol=1e-10),(a,b)
def bounded(r):
    return min(log(2),max(-log(2),log(r)))
def features(t,v):
    sat=month(t,1)-timedelta(days=1)
    while sat.weekday()!=5: sat-=timedelta(days=1)
    def avg(sym,i,n):
        return fmean(fetch(sym,sat-timedelta(weeks=k),v) for k in range(i,i+n))
    x=bounded(avg('ICSA',0,4)/avg('ICSA',4,13))
    p=bounded((avg('CCSA',4,4)/avg('ICSA',4,4))/(avg('CCSA',8,13)/avg('ICSA',8,13)))
    c=bounded(avg('CCSA',0,4)/avg('CCSA',4,13))
    n=[fetch('PAYEMS',month(t,-j),v) for j in range(7)]
    u=[fetch('UNRATE',month(t,-j),v) for j in range(7)]
    m=100*log(n[3]/n[0])
    return dict(x=x,p=p,xp=x*p,c=c,level=n[0],m=m,u_level=u[0],u_m=u[0]-u[3],
                **{f'd{j}':100*log(n[j+1]/n[j]) for j in range(6)})
observed={r['origin']:r for r in rows}
assert len(observed)==res['n']==len(rows)
skips={}
for j in range(178):
    t=month(date(2010,3,1),j); label=str(t)[:7]
    v=month(t,1,15); f=month(t,7,15)
    try:
        ftrs=features(t,v)
        later=fetch('PAYEMS',month(t,6),f); rev=fetch('PAYEMS',t,f)
    except LookupError as e:
        skips[label]=str(e)
        continue
    stored=observed[label]
    assert str(v)==stored['origin_vintage'] and str(f)==stored['outcome_vintage']
    for k,val in ftrs.items(): verify(val,stored[k])
    verify(100*log(ftrs['level']/later),stored['y'])
    verify(100*log(rev/later),stored['same_vintage_y'])
    assert stored['recursive_n']==res['n_train']+sum(x<=str(month(t,-6))[:7] for x in observed)
    for name,b in res['fixed_payroll_coefs'].items():
        pred=sum(coef*(1 if k=='intercept' else ftrs[k]) for k,coef in b.items())
        verify(pred,stored['fixed_'+name])
assert set(skips)==set(res['skipped'])
# Verify full-rank OLS normal equations by direct accumulation on training vintages.
train=[]
for j in range(501):
    t=month(date(1968,1,1),j); v=date(2010,4,15)
    attrs=features(t,v)
    attrs['intercept']=1.0
    attrs['y']=100*log(attrs['level']/fetch('PAYEMS',month(t,6),v))
    train.append(attrs)
assert len(train)==res['n_train']
for name,b in res['fixed_payroll_coefs'].items():
    if name!='zero':
        eps=[z['y']-sum(z[k]*coef for k,coef in b.items()) for z in train]
        for k in b: verify(fmean(z[k]*e for z,e in zip(train,eps)),0)
    diffs=[z['y']-z['fixed_'+name] for z in rows]
    verify(fmean(map(abs,diffs)),res['fixed']['mae'][name])
    verify(sqrt(fmean(z*z for z in diffs)),res['fixed']['rmse'][name])
gain=res['fixed']['mae']['additive']-res['fixed']['mae']['pressure']
verify(gain,res['fixed']['paired_gain']['additive']['gain'])
print('Checks passed:',len(train),'training rows,',len(rows),'test rows. Omitted:',skips)
print('Fixed coefficients satisfy OLS normal equations. All fixed predictions, MAEs and RMSEs verified.')
