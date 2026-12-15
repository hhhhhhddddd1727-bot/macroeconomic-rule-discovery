"""Describe the frozen test's predeclared sectors without making a success claim."""
import json
from pathlib import Path
import pandas as pd, numpy as np
R=Path(__file__).resolve().parent/'results'
d=pd.read_csv(R/'vintage_d_forecasts.csv')
r={}
for name,x in [('2020',d[d.origin<'2021']),('2021_onward',d[d.origin>='2021'])]:
 n=len(x); rng=np.random.default_rng(1352026)
 take=((rng.integers(0,n,(5000,(n+11)//12))[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n] if n>=24 else None
 r[name]={'n':n,'first':x.origin.min(),'last':x.origin.max(),'pairs':{},'interval_note':'No interval for only one block.' if take is None else 'Descriptive 12-observation block interval.'}
 for k in ('no_change','momentum','gap','AR6'):
  d0=abs(x.y-x[k]).to_numpy();d1=abs(x.y-x.D).to_numpy(); q=d1-d0
  r[name]['pairs'][k]=dict(gain_pct=100*(1-d1.mean()/d0.mean()),d_minus_base_mae=q.mean(),block_interval95=None if take is None else np.quantile(q[take].mean(axis=1),[.025,.975]).tolist())
(R/'d_splits_descriptive.json').write_text(json.dumps(r,indent=2)+'\n')
