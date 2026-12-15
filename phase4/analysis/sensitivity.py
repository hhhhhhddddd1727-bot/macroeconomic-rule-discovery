"""Sharp middle-endpoint-only bounds without independence. Not a new gate."""
import json, sys
from datetime import date
from pathlib import Path
import numpy as np
import reversal as r

def compute(start,end):
    rows=r.panel_source(r.ROOT/"data/private/USMPD.xlsx")
    rows=[(d,s,p,m) for d,s,p,m in rows if date.fromisoformat(start)<=d<=date.fromisoformat(end)
          and s['Unscheduled']==0 and m['Unscheduled']==0
          and m['PC']==1 and s['date_time']==m['date_time']
          and (p['date_time']-s['date_time']).total_seconds()==1800]
    a=np.array([[x[k] for x in (st,pc,me) for k in ('ED2','ED4')]
                for _,st,pc,me in rows],dtype=float)*100
    a=a[np.isfinite(a).all(axis=1)]
    sg=a[:,:2]; pg=a[:,2:4]; T=sg+pg
    C=T-T.mean(0); basis=C[:,[1,0]]*np.array([1,-1])
    scale=float(np.sqrt((C*C).sum()/(len(T)-1)))
    obs=float(r.risk_stat(a[:,:4]))
    e=obs*basis/(scale*scale)
    e_rms=float(np.sqrt((e*e).sum()/(len(T)-1)))
    challenged=float(r.risk_stat(np.concatenate([sg-e,pg+e],axis=1)))
    assert abs(challenged)<1e-10
    return dict(n=len(a),A=obs,tipping_error_RMS_bp=e_rms,combined_SD_bp=scale,
                challenge_A=challenged,delta_to_A_bound_bp_sq={str(d):d*scale for d in (.1,.25,.5,1.)})
if __name__=="__main__":
    results=dict(historical=compute('2022-03-01','2024-12-31'),transfer=compute('2025-01-01','2026-12-31'))
    out=json.dumps(results,indent=2,allow_nan=False)+"\n"
    (r.ROOT/"results/error_sensitivity.json").write_text(out)
    print(out,end="")
