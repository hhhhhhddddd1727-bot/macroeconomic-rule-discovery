"""Post-fit HAC(6) diagnostic on the exact training set; not an acceptance test."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import norm
base=Path(__file__).resolve().parent
z=[r for r in json.loads((base/'training.json').read_text()) if not r['excluded']]
keys=['constant','m','d_share','l_share']
X=np.array([[1,*[a[k] for k in keys[1:]]] for a in z])
y=np.array([a['actual'] for a in z])
b=np.linalg.lstsq(X,y,rcond=None)[0]
v=X*(y-X@b)[:,None];s=v.T@v
for j in range(1,7):
 p=v[j:].T@v[:-j];s+=(1-j/7)*(p+p.T)
g=np.linalg.inv(X.T@X);se=np.sqrt(np.diag(g@s@g))
out={k:{'coef':b[i],'hac6_se':se[i],'p_normal':2*norm.sf(abs(b[i]/se[i])),'ci95':[b[i]-1.95996398454*se[i],b[i]+1.95996398454*se[i]]} for i,k in enumerate(keys)}
print(json.dumps(dict(n=len(z),method='Bartlett Newey-West 6 lags, normal reference, no small-sample scaling',estimates=out),indent=2))
