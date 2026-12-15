"""Disqualified T2: exact locked-model description on data-eligible origins only."""
import json
import numpy as np
import pandas as pd
from t2 import HERE, prices, features, evaluate, sha


def main():
    for name in ['code.sha256','diagnostic.sha256']:
        for line in (HERE/name).read_text().splitlines():
            h,fn=line.split()
            if sha(HERE/fn)!=h:
                raise ValueError(fn+' changed')
    retail,spot=prices(fetch=False)
    data,models=features(retail,spot)
    permitted=np.flatnonzero(data.index.year>=2003)
    positions=permitted[permitted>=400]
    if permitted[0]>=400:
        raise ValueError("Diagnostic only applies after the documented preflight failure")
    out=pd.DataFrame(index=data.index[positions])
    out['actual']=data.y
    out['zero']=0.
    out['momentum']=data.d
    out['Z']=data.Z
    y=data.y.to_numpy()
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
    grid=pd.date_range('2003-01-01','2017-12-24',freq='W-MON')
    result=evaluate(out)
    if result['blocks'] or result['decision']!='reject at development':
        raise AssertionError("No inference or advancement is permitted")
    result.update(decision="ineligible; description only, no advance",
                  initial_rows=int(permitted[0]),available_full_dev=len(permitted),
                  potential_full_dev=len(grid),eligible_full_weeks_lost=len(grid)-len(permitted),
                  eligible_but_short_history=len(permitted)-len(positions),
                  diagnostic_missing_weeks=[str(t.date()) for t in
                      pd.date_range(out.index.min(),out.index.max(),freq='W-MON').difference(out.index)],
                  models=details)
    out.to_csv(HERE/'private'/'diagnostic.csv',index_label='date')
    (HERE/'T2_diagnostic.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print({k:v for k,v in result.items() if k in ['initial_rows','n','MAE','start','end','gates',
          'active','available_full_dev','potential_full_dev','diagnostic_missing_weeks','final_slope']})

if __name__=='__main__':
    main()
