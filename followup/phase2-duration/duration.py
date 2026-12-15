"""Fixed-coefficient internal selection only. Run locally with the archived four bounded CSVs."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
from scipy.stats import norm
BASE=Path(__file__).resolve().parent
CODES={"UNEMPLOY":"U","CLF16OV":"F","UEMP15OV":"D","UEMP27OV":"L"}
LAGS=6
RIVAL="drop_G"
RULE="duration_gap"
FEATURES={
    RIVAL:["m","A"],
    RULE:["m","A","G"],
    "current_duration_shares":["m","d_share","l_share"],
    "direct_AR6":["delta"+str(j) for j in range(6)],
    "aggregate_gap":["m","gap"],
    "historical_drift":[]
}

def load():
    checksum=(BASE/"protocol.sha256").read_text().split()[0]
    assert hashlib.sha256((BASE/"PROTOCOL.md").read_bytes()).hexdigest()==checksum
    folder=BASE/"raw";meta={r["code"]:r for r in json.loads((folder/"manifest.json").read_text())}
    labels=pd.date_range("1994-01-01","2019-12-01",freq="MS")
    values={}
    for code,name in CODES.items():
        f=folder/(code+".csv")
        assert hashlib.sha256(f.read_bytes()).hexdigest()==meta[code]["sha256"]
        df=pd.read_csv(f,index_col=0,parse_dates=True)
        assert df.index.equals(labels) and list(df.columns)==[code]
        values[name]=df[code].astype(float)
    d=pd.DataFrame(values)
    assert (d.L>0).all() and (d.L<=d.D).all() and (d.D<=d.U).all() and (d.U<d.F).all()
    assert np.isfinite(d.to_numpy()).all() and len(d)==312
    return d,checksum

def build(d):
    data=pd.DataFrame(index=d.index)
    u=100*d.U/d.F
    data["unemployment_rate"]=u
    data["m"]=u.diff(3)
    data["A"]=np.log(d.D/d.U.shift(3))
    data["G"]=np.log(d.L/d.D.shift(3))-data["A"]
    data["d_share"]=d.D/d.U
    data["l_share"]=d.L/d.U
    # G is also a contrast between ratios computed from two cross-sectional age compositions.
    np.testing.assert_allclose(data.G,np.log(d.L/d.D)-np.log((d.D/d.U).shift(3)),rtol=1e-12,atol=1e-12,equal_nan=True)
    for j in range(6): data["delta"+str(j)]=u.diff().shift(j)
    data["gap"]=u-u.rolling(36).mean()
    data["target"]=u.shift(-6)-u
    a=data.loc["1996-12-01":"2009-06-01"].copy()
    b=data.loc["2010-01-01":"2019-06-01"].copy()
    assert len(a)==151 and len(b)==114
    assert not a.isna().any().any() and not b.isna().any().any()
    assert a.index[-1]+pd.DateOffset(months=6)==pd.Timestamp("2009-12-01")
    assert b.index[-1]+pd.DateOffset(months=6)==pd.Timestamp("2019-12-01")
    return a,b

def X(d,cols):
    return np.column_stack([np.ones(len(d)),d[cols].to_numpy(dtype=float)])

def fit(x,y):
    """OLS, Bartlett HAC without degrees-of-freedom correction; z intervals."""
    assert np.linalg.matrix_rank(x)==x.shape[1]
    H=np.linalg.pinv(x)
    b=H@y
    resid=y-x@b
    influence=H*resid[None,:]
    v=influence@influence.T
    for j in range(1,LAGS+1):
        c=influence[:,j:]@influence[:,:-j].T
        v+=(1-j/(LAGS+1.))*(c+c.T)
    assert np.all(np.diag(v)>0)
    return b,np.sqrt(np.diag(v))

def est(b,se):
    k=norm.ppf(.975)
    return {"estimate":float(b),"HAC6_se":float(se),"ci95":[float(b-k*se),float(b+k*se)],"p_two_sided":float(2.*norm.sf(abs(b/se)))}

def error(y,pred):
    r=y-pred
    return dict(mae=float(np.abs(r).mean()),rmse=float(np.sqrt(np.mean(r*r))),mean_actual_minus_prediction=float(r.mean()))

def main():
    d,checksum=load()
    train,dev=build(d)
    y=train.target.to_numpy()
    z=dev.target.to_numpy()
    preds={"no_change":np.zeros(len(dev))}
    coefficients={}
    for name,cols in FEATURES.items():
        b,se=fit(X(train,cols),y)
        coefficients[name]={c:est(b[j],se[j]) for j,c in enumerate(["intercept"]+cols)}
        preds[name]=X(dev,cols)@b
    scores={k:error(z,v) for k,v in preds.items()}
    n=len(dev);nb=(n+11)//12
    rng=np.random.default_rng(1352026)
    first=rng.integers(0,n,(5000,nb))
    ix=((first[:,:,None]+np.arange(12))%n).reshape(5000,-1)[:,:n]
    diffs={}
    for rival,v in preds.items():
        if rival==RULE: continue
        change=np.abs(z-preds[RULE])-np.abs(z-v)
        vals=change[ix].mean(1)
        b,se=fit(np.ones((n,1)),change)
        gap=float(scores[RULE]["mae"]-scores[rival]["mae"])
        np.testing.assert_allclose(gap,b[0],atol=1e-14)
        diffs[rival]={"difference_candidate_minus_rival":gap,
            "relative_MAE_reduction_percent":float(-100*gap/scores[rival]["mae"]),
            "circular_12_ci95":np.quantile(vals,[.025,.975]).tolist(),"HAC":est(b[0],se[0])}
    coef_ok=coefficients[RULE]["G"]["estimate"]>0
    gain_ok=diffs[RIVAL]["relative_MAE_reduction_percent"]>=1.
    summary={"protocol_sha256":checksum,"stage":"USA only, revised data, internal discovery only",
        "training":[str(t.date()) for t in (train.index[0],train.index[-1])],"training_n":len(train),
        "internal_selection":[str(t.date()) for t in (dev.index[0],dev.index[-1])],"internal_n":len(dev),
        "last_target":"2019-12-01","coefficients":coefficients,"scores":scores,"paired":diffs,
        "screen":{"correct_sign":coef_ok,"MAE_reduction_at_least_one_pct":gain_ok,"passes_internal_screen":coef_ok and gain_ok,
            "beats_no_change_MAE":diffs["no_change"]["difference_candidate_minus_rival"]<0,
            "beats_current_shares_MAE":diffs["current_duration_shares"]["difference_candidate_minus_rival"]<0}}
    folder=BASE/"results";folder.mkdir(exist_ok=True)
    frame=pd.DataFrame({"endpoint":dev.index+pd.DateOffset(months=6),"actual_change":z,**preds},index=dev.index)
    frame.to_csv(folder/"predictions.csv",index_label="origin",float_format="%.16g")
    (folder/"scores.json").write_text(json.dumps(summary,allow_nan=False,indent=2)+"\n")
    print(json.dumps({"coefficients":coefficients[RULE],"scores":scores,"difference":diffs[RIVAL],"screen":summary["screen"]},indent=2))
if __name__=="__main__": main()
