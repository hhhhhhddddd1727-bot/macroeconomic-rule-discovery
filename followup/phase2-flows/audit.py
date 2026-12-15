"""Rebuild forecasts with integer-month keys, scalar recursions and normal equations."""
from pathlib import Path
import csv, hashlib, json, math
import numpy as np
BASE=Path(__file__).resolve().parent
def rows(path):
    with (BASE/path).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def month(s):return int(s[:4])*12+int(s[5:7])-1
def close(a,b,tol=1e-10):
    assert abs(a-float(b))<tol,(a,b)
for line in (BASE/'pre_score.sha256').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((BASE/name).read_bytes()).hexdigest()==digest
stocks={month(r['observation_date']):(int(r['UNEMPLOY']),int(r['CLF16OV']),int(r['LNS15000000'])) for r in rows('inputs/stocks.csv')}
flow={month(r['observation_date']):{k[3:6]:int(v) for k,v in r.items() if k.startswith('LNS')} for r in rows('inputs/flows.csv')}
pred=rows('results/predictions.csv');mat=rows('results/matrices.csv')
res=json.loads((BASE/'results/results.json').read_text())
rate={m:100*u/f for m,(u,f,n) in stocks.items()}
train=range(month('1996-12'),month('2009-06')+1)
test=range(month('2010-01'),month('2019-06')+1)
assert len(train)==151 and len(test)==len(pred)==len(mat)==114 and max(train)+6<min(test)
assert sorted(stocks)==list(range(month('1994-01'),month('2019-12')+1))
assert sorted(flow)==list(range(month('2007-01'),month('2019-06')+1))
X={'drift':lambda m:[1.],'AR6':lambda m:[1.]+[rate[m-j]-rate[m-j-1] for j in range(6)],
   'detrended_momentum':lambda m:[1.,rate[m]-sum(rate[m-j] for j in range(36))/36,rate[m]-rate[m-3]]}
coefs={}
for method,feature in X.items():
    x=np.array([feature(t) for t in train])
    y=np.array([rate[t+6]-rate[t] for t in train])
    coefs[method]=np.linalg.solve(x.T@x,x.T@y)
errors={k:[] for k in ['EU','EUN','EUN_mix36','no_change',*X]}
discrepancy=[]
for m,r,z in zip(test,pred,mat):
    assert month(r['origin'])==month(z['origin'])==m and month(r['target_month'])==m+6
    u,f,n=stocks[m]
    base=rate[m];actual=rate[m+6]-base
    close(actual,r['actual_change']);close(base,r['origin_u'])
    v={'no_change':0.,**{name:np.dot(func(m),coefs[name]) for name,func in X.items()}}
    g=flow[m]
    # Explicitly calculate row totals and recursion without raising a matrix to a power.
    ee,eu,en=g['170'],g['174'],g['178']
    ue,uu,un=g['171'],g['175'],g['179']
    ne,nu,nn=g['172'],g['176'],g['180']
    x=u/f
    for h in range(6):x=(1-x)*eu/(ee+eu)+x*uu/(ue+uu)
    v['EU']=100*x-base
    h_old=sum(flow[t]['176'] for t in range(m-36,m))/sum(flow[t]['176']+flow[t]['172'] for t in range(m-36,m))
    close(h_old,z['U_mix_prior_36'])
    for name,share in [('EUN',nu/(nu+ne)),('EUN_mix36',h_old)]:
        e1,u1,n1=f-u,u,n
        q=(ne+nu)/(ne+nu+nn)
        for h in range(6):
            new_e=e1*ee/(ee+eu+en)+u1*ue/(ue+uu+un)+n1*q*(1-share)
            new_u=e1*eu/(ee+eu+en)+u1*uu/(ue+uu+un)+n1*q*share
            e1,u1,n1=new_e,new_u,f+n-new_e-new_u
            assert min(e1,u1,n1)>0
        v[name]=100*u1/(u1+e1)-base
    for model,states in [('EU','EU'),('EUN','EUN'),('EUN_mix36','EUN')]:
        for i in states:
            probs=[float(z[model+'_'+i+j]) for j in states]
            assert min(probs)>=0 and max(probs)<=1
            close(sum(probs),1)
    for name,yhat in v.items():
        close(yhat,r[name]);discrepancy.append(abs(yhat-float(r[name])))
        errors[name].append(actual-yhat)
for k,series in errors.items():
    close(sum(abs(x) for x in series)/len(test),res['scores']['MAE_pp'][k])
    close(math.sqrt(sum(x*x for x in series)/len(test)),res['scores']['RMSE_pp'][k])
    if k=='EUN':continue
    d=[abs(a)-abs(b) for a,b in zip(errors['EUN'],series)]
    n=len(d); mu=sum(d)/n
    close(mu,res['paired'][k]['EUN_minus_rival_MAE_pp'])
    var=sum((d[i]-mu)*(d[j]-mu)*(1-abs(i-j)/7) for i in range(n) for j in range(n) if abs(i-j)<=6)/n**2
    close(var**.5,res['paired'][k]['HAC6_SE_pp'])
print('PASS: fixed input and code hashes, months, six scalar updates, 342 stochastic matrices, 798 forecasts, all MAEs, RMSEs and paired HAC standard errors.')
print('Max absolute forecast discrepancy (pp):',max(discrepancy))
