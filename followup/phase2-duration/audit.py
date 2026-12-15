"""Independent indexing and coefficient check of Candidate B only; no other model is fit."""
from pathlib import Path
from csv import DictReader
import json
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent

def series(code):
    with (HERE/"raw"/(code+".csv")).open() as f:
        rows=list(DictReader(f))
    assert [r["observation_date"] for r in rows]==pd.date_range("1994-01-01","2019-12-01",freq="MS").strftime("%Y-%m-%d").tolist()
    return np.array([float(r[code]) for r in rows])

def main():
    U,F,D,L=map(series,["UNEMPLOY","CLF16OV","UEMP15OV","UEMP27OV"])
    u=100*U/F
    def pair(positions):
        y=u[positions+6]-u[positions]
        # Algebraically equivalent current and earlier duration shares.
        X=np.stack([np.ones(positions.size),u[positions]-u[positions-3],np.log(D[positions])-np.log(U[positions-3]),
            np.log(L[positions]/D[positions])-np.log(D[positions-3]/U[positions-3])],axis=1)
        return X,y
    X,y=pair(np.arange(35,186)); Z,z=pair(np.arange(192,306))
    b=np.linalg.lstsq(X,y,rcond=None)[0]
    r=y-X@b
    ar=np.arange(len(r))
    W=np.clip(1-np.abs(ar[:,None]-ar[None,:])/7,0,1)
    K=np.linalg.inv(X.T@X)
    M=X*r[:,None]
    se=np.sqrt(np.diag(K@M.T@W@M@K))
    doc=json.loads((HERE/"results"/"scores.json").read_text())
    co=doc["coefficients"]["duration_gap"]
    names=["intercept","m","A","G"]
    np.testing.assert_allclose(b,[co[c]["estimate"] for c in names],rtol=0,atol=1e-10)
    np.testing.assert_allclose(se,[co[c]["HAC6_se"] for c in names],rtol=0,atol=1e-10)
    actual=pd.read_csv(HERE/"results"/"predictions.csv")
    np.testing.assert_allclose(actual.actual_change,z,rtol=0,atol=1e-12)
    np.testing.assert_allclose(actual.duration_gap,Z@b,rtol=0,atol=1e-12)
    assert actual.origin.iloc[0]=="2010-01-01" and actual.endpoint.iloc[-1]=="2019-12-01"
    print("PASS: training rows 151, internal origins 114, G transform, fixed coefficients, HAC6, targets and predictions.")
if __name__=="__main__": main()
