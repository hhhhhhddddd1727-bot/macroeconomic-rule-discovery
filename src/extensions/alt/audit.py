"""Numerical replication: plain CSV, explicit year indexing and iteratively reweighted least squares."""
import csv,hashlib,json,statistics
from pathlib import Path
import numpy as np

base=Path(__file__).resolve().parent
def rows(name):
    with (base/name).open(encoding='utf-8') as src:
        return list(csv.DictReader(src))
def sha(p): return hashlib.sha256((base/p).read_bytes()).hexdigest()
for line in (base/'before_evaluation.sha256').read_text().splitlines():
    h,p=line.split()
    assert sha('evaluate_frozen.py' if p=='evaluate.py' else p)==h
assert sha('evaluate.py')==(base/'implementation_fix.sha256').read_text().split()[0]
assert (base/'evaluate.py').read_text()==(base/'evaluate_frozen.py').read_text().replace('test.squeeze>',"test['squeeze']>").replace('test.squeeze==',"test['squeeze']==")
res=json.loads((base/'results.json').read_text())
obs=rows('wdi.csv')
a={(r['iso3'],int(r['year'])):float(r['account']) for r in obs if r['account']}
m={(r['iso3'],int(r['year'])):float(r['cover']) for r in obs if r['cover'] and float(r['cover'])>=0}
train=[];test={}
for (iso,t),at in sorted(a.items()):
    try:
        past=[a[iso,t-j] for j in range(1,6)]
        y=a[iso,t+1]-at
        months=m[iso,t]
    except KeyError:
        continue
    reserved=int.from_bytes(hashlib.sha256(iso.encode()).digest(),byteorder='big')%5==0
    d=max(0,-at); r=max(0,1-months/3)
    row=[1.,statistics.median(past)-at,d,r,d*r,at,at-past[0],np.log1p(months),y]
    if 1976<=t+1<=2004 and not reserved:train.append(row)
    if 2005<=t+1<=2024: test[(iso,t+1)]=row
train=np.asarray(train)
assert len(train)==res['training']['n']
pred=rows('predictions.csv')
assert len(pred)==len(test)==res['scores']['all']['n']
assert set(test)=={(r['iso3'],int(r['target_year'])) for r in pred}
mat=np.array([test[(r['iso3'],int(r['target_year']))] for r in pred])
assert np.max(np.abs(mat[:,-1]-np.array([float(r['change']) for r in pred])))<1e-9
errors={}
for name,idx in {'additive':[0,1,2,3],'candidate':[0,1,2,3,4],'dynamic':[0,1,2,3,5,6,7]}.items():
    x=train[:,idx]; y=train[:,-1]
    b=np.linalg.lstsq(x,y,rcond=None)[0]
    for k in range(500):
        w=np.sqrt(3/np.maximum(3,np.abs(x@b-y)))
        bn=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
        conv=np.max(np.abs(b-bn))<1e-12
        b=bn
        if conv:break
    assert conv
    f=mat[:,idx]@b
    err=float(np.max(np.abs(f-np.array([float(r[name]) for r in pred]))))
    assert err<1e-5
    assert abs(float(np.abs(f-mat[:,-1]).mean())-res['scores']['all']['mae'][name])<1e-7
    errors[name]=err
print('PASS: source/protocol hashes, implementation diff, eligible rows, targets, Huber IRLS forecasts and MAEs.')
print('Training rows:',len(train),'Test rows:',len(pred),'maximum forecast errors in percentage points:',errors)
