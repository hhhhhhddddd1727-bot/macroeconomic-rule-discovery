"""Post-screen comparison requested after reviewing internal scores.
Uses prior, archived fixed predictions only. No fitting, downloading or new periods."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent
def main():
    path=HERE/"results"/"predictions.csv"
    p=pd.read_csv(path)
    n=len(p)
    assert n==114 and p.endpoint.max()=="2019-12-01"
    assert p.origin.tolist()==pd.date_range("2010-01-01","2019-06-01",freq="MS").strftime("%Y-%m-%d").tolist()
    starts=np.random.default_rng(1352026).integers(0,n,(5000,(n+11)//12))
    ix=((starts[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n]
    actual=p.actual_change.to_numpy()
    s=np.abs(p.current_duration_shares.to_numpy()-actual)
    extra={"warning":"Secondary after selection: only archived predicted losses in 2010–19. Not a preplanned primary comparison or external confirmation.",
           "source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"rival_minus_current_duration_shares":{}}
    for k in ["direct_AR6","no_change","aggregate_gap","drop_G","duration_gap","historical_drift"]:
        rival=np.abs(p[k].to_numpy()-actual)
        e=rival-s
        zz=e-e.mean(); v=zz@zz
        for j in range(1,7): v+=2*(1.-j/7.)*(zz[j:]@zz[:-j])
        h=1.959963984540054*np.sqrt(v)/n
        extra["rival_minus_current_duration_shares"][k]={"mae_gain":float(e.mean()),"percentage":float(100*e.mean()/rival.mean()),
            "block95":np.quantile(e[ix].mean(1),[.025,.975]).tolist(),"hac6_95":[float(e.mean()-h),float(e.mean()+h)]}
    (HERE/"results"/"secondary_shares.json").write_text(json.dumps(extra,indent=2,allow_nan=False)+"\n")
if __name__=="__main__": main()
