"""Pre-evaluation estimation and model checks for two frozen national rules.

Inputs: CSV extracts from the archived project (or original FRED HTML files
and claims.csv). No validation-period forward changes are constructed.
Outputs stay beside this script unless --out is explicitly provided.
"""
import argparse
import hashlib
import html
import json
import platform
import re
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from scipy.stats import norm, chi2
import statsmodels as sm
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tools.sm_exceptions import InterpolationWarning

HERE = Path(__file__).resolve().parent
SPECS = {
    "housing": ("housing_primary", 4, "1984Q1", {
        "Mature pipeline": ["mature_gap", "start_gap"],
        "Total pipeline": ["total_gap", "start_gap"]}),
    "labor": ("labor_exploratory", 12, "1984-01", {
        "Signed pressure interaction": ["mom", "i", "p", "ip"],
        "Additive distinct windows": ["mom", "i", "p"]})}
FILES = {}

def load_csv_or_fred(folder, name):
    path = folder / (name+".csv")
    if path.is_file():
        obj = pd.read_csv(path, parse_dates=["observation_date"]).set_index("observation_date").astype(float)
    else:
        path = folder / (name+".txt")
        pairs = re.findall(r'<th scope="row" class="pe-5">([0-9-]+)</th>\s*<td class="pe-5">([^<]*)</td>', path.read_text())
        assert len(pairs) > 500
        dates, values = zip(*pairs)
        obj = pd.DataFrame({name:pd.to_numeric([html.unescape(v).strip().replace(",", "") for v in values], errors="coerce")}, index=pd.to_datetime(dates))
    FILES[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert obj.index.is_monotonic_increasing and obj.index.is_unique
    return obj

def housing(folder):
    monthly = pd.concat([load_csv_or_fred(folder,n) for n in ["HOUST1F","COMPU1USA","UNDCON1USA"]],axis=1)
    monthly = monthly.loc["1971-01-01":"2000-03-01"]
    assert not monthly.isna().any().any()
    z = monthly.groupby(monthly.index.to_period("Q"))
    assert z.size().eq(3).all()
    S = z.HOUST1F.sum()/12.
    C = z.COMPU1USA.sum()/12.
    U = z.UNDCON1USA.last()
    M = (U-S).clip(lower=0)
    frame = pd.DataFrame({"S":S,"C":C,"U":U,"M":M,"start_gap":S-C,
                          "accounting_discrepancy":U.diff()-S+C,"y":C.shift(-1)-C})
    for name,stock in [("mature",M), ("total",U)]:
        rate = C.rolling(4).sum() / stock.shift().rolling(4).sum().replace(0,np.nan)
        frame[name+"_pace"] = rate
        frame[name+"_gap"] = (rate * stock - C).fillna(0.)
    out = frame.loc["1975Q1":"1999Q4"].copy()
    assert len(out)==100 and not out.isna().any().any()
    return out

def labor(folder):
    w = load_csv_or_fred(folder,"claims").loc[:"1999-07-31",["ICSA","CCSA"]]
    assert w.index.dayofweek.tolist()==[5]*len(w) and not w.isna().any().any()
    assert np.all(np.diff(w.index.values)==np.timedelta64(7,"D"))
    I,C = w.ICSA,w.CCSA
    def mean(s,k,width):
        return s.rolling(width).mean().shift(k)
    def ratio(k,width):
        return mean(C,k,width)/mean(I,k,width)
    x = np.log(mean(I,0,4)/mean(I,4,13))
    p = np.log(ratio(4,4)/ratio(8,13))
    L = np.log(2.)
    weekly = pd.DataFrame({"i":x.clip(-L,L),"p":p.clip(-L,L),"uncapped_i":x,"uncapped_p":p})
    monthly = weekly.groupby(weekly.index.to_period("M")).last()
    u = load_csv_or_fred(folder,"UNRATE").loc[:"2000-01-01","UNRATE"]
    u.index = u.index.to_period("M")
    assert not u.isna().any() and u.index.equals(pd.period_range(u.index[0],u.index[-1],freq="M"))
    monthly["mom"] = u - u.shift(3)
    monthly["ip"] = monthly.i * monthly.p
    monthly["y"] = u.shift(-6) - u
    out = monthly.loc["1968-01":"1999-07"].copy()
    assert len(out)==379 and not out.isna().any().any()
    return out

def estimate(y, x, L):
    assert np.linalg.matrix_rank(x.to_numpy())==len(x.columns)
    return OLS(y,x).fit(cov_type="HAC",cov_kwds={"maxlags":L,"kernel":"bartlett","use_correction":True},use_t=False)

def interval(b, se):
    z = float(b/se)
    h = norm.ppf(0.975)*se
    return dict(coef=float(b),se=float(se),lo=float(b-h),hi=float(b+h),z=z,p_two_sided=float(2*norm.sf(abs(z))))

def wald_added(y,base,extra,L):
    b = estimate(y,pd.concat([base,extra],axis=1),L)
    k = extra.shape[1]
    v = b.cov_params().to_numpy()[-k:,-k:]
    a = b.params.to_numpy()[-k:]
    assert np.linalg.matrix_rank(v)==k
    W = float(a@np.linalg.solve(v,a))
    return dict(test=";".join(extra.columns),chi_square=W,df=k,p=float(chi2.sf(W,k))),b

def auxiliary(d,idx,cols,which,L,cut):
    x = d[cols].copy()
    x.insert(0,"intercept",1.)
    b = estimate(d.y,x,L)
    fit = b.fittedvalues
    z = (fit-fit.mean()) / fit.std()
    powers = pd.DataFrame({"fit2":z**2,"fit3":z**3})
    post = (d.index >= pd.Period(cut,freq=d.index.freq)).astype(float)
    shifts = x.mul(post,axis=0).add_prefix("shift_")
    if which=="labor":
        terms = pd.DataFrame({"i2":d.i**2,"p2":d.p**2})
        focal = "ip"
    else:
        a = (d.mature_gap - d.mature_gap.mean()) / d.mature_gap.std()
        c = (d.start_gap - d.start_gap.mean()) / d.start_gap.std()
        terms = pd.DataFrame({"m2":a**2,"s2":c**2,"ms":a*c})
        focal = "mature_gap"
    result = []
    for what,extra in [("RESET",powers),("shift_1984",shifts),("curvature",terms)]:
        stat,b_aug = wald_added(d.y,x,extra,L)
        result.append(dict(sample=idx,series=which,check=what,**stat,
                      focal=focal,augmented_coef=b_aug.params[focal],augmented_se=b_aug.bse[focal]))
    return result

def stationarity(x,L):
    A = adfuller(x,regression="c",autolag="BIC",maxlag=8 if L==4 else 12)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",InterpolationWarning)
        K = kpss(x,regression="c",nlags=L)
    pK = float(K[1])
    return dict(adf_stat=A[0],adf_p=A[1],adf_lags=A[2],adf_n=A[3],kpss_stat=K[0],
                kpss_p_table=pK,kpss_p_bound=">=" if pK>=.1 else ("<=" if pK<=.01 else "="),
                kpss_lags=K[2],adf_reject_5pct=A[1]<.05,kpss_reject_5pct=pK<.05)

def sample_report(which,d,idx,tables,archived):
    key,L,cut,models = SPECS[which]
    main = next(iter(models))
    tags = dict(sample=idx,series=which,n=len(d),first=str(d.index[0]),last=str(d.index[-1]))
    summary = dict(**tags)
    features = ["y"]+list(dict.fromkeys(s for names in models.values() for s in names))
    for col in features:
        a = d[col]
        tables["stationarity"].append(dict(**tags,term=col,mean=a.mean(),sd=a.std(),minimum=a.min(),
                                           maximum=a.max(),**stationarity(a,L)))
    corr = d[features].corr()
    for j,u in enumerate(features):
        for v in features[j+1:]:
            tables["correlations"].append(dict(**tags,term1=u,term2=v,correlation=corr.loc[u,v]))
    for model,cols in models.items():
        X = d[cols].copy()
        R = X.corr().to_numpy()
        vif = np.diag(np.linalg.inv(R))
        cond = np.linalg.cond((X-X.mean())/X.std())
        for f,w in zip(cols,vif):
            tables["collinearity"].append(dict(**tags,model=model,term=f,VIF=w,standardized_condition=cond))
        X.insert(0,"intercept",1.)
        b = estimate(d.y,X,L)
        if archived and idx=="initial":
            original = archived[key]["coef_initial"][model]
            np.testing.assert_allclose([original[c] for c in X.columns],b.params.to_numpy(),rtol=2e-9,atol=2e-9)
        for bandwidth in [L//2,L,2*L]:
            h = estimate(d.y,X,bandwidth)
            for c in X.columns:
                tables["estimates"].append(dict(**tags,model=model,bandwidth=bandwidth,term=c,
                      **interval(h.params[c],h.bse[c]),R2=h.rsquared,adj_R2=h.rsquared_adj,
                      residual_acf_1=h.resid.autocorr(1)))
        if model==main:
            def contrast(label,weights):
                w = np.array([weights.get(f,0.) for f in X.columns])
                est = w@b.params
                se = np.sqrt(w@b.cov_params()@w)
                summary[label] = interval(est,se)
            if which=="labor":
                g = np.log(1.10)
                contrast("both_ratios_10pct_higher_vs_neutral_fixed_mom_pp",{"i":g,"p":g,"ip":g*g})
                contrast("interaction_difference_in_differences_10pct_pp",{"ip":g*g})
                contrast("initial_10pct_at_p0_pp",{"i":g})
                contrast("initial_10pct_at_p_log1p1_pp",{"i":g,"ip":g*g})
                summary.update(x_capped=int((d.i!=d.uncapped_i).sum()),p_capped=int((d.p!=d.uncapped_p).sum()),
                    both_ge_10pct=int(((d.i>=g)&(d.p>=g)).sum()),
                    both_gt_zero=int(((d.i>0)&(d.p>0)).sum()),
                    interaction_max=float(d.ip.max()),interaction_min=float(d.ip.min()))
            else:
                r = d.mature_pace.median()
                contrast("mature_gap_plus_10k_in_thousands",{"mature_gap":10})
                contrast("starts_plus_10k_fixed_U_C_at_observed_median_pace_thousands",{"mature_gap":-10*r,"start_gap":10})
                summary.update(mature_pace_median=r,mature_pace_gt_1=int((d.mature_pace>1).sum()),
                    mature_pace_min=float(d.mature_pace.min()),mature_pace_max=float(d.mature_pace.max()),
                    mature_zero=int((d.M==0).sum()),stock_identity_gap_abs_mean_in_thousands=d.accounting_discrepancy.abs().mean(),
                    stock_identity_gap_abs_max_in_thousands=d.accounting_discrepancy.abs().max())
    if idx=="initial":
        tables["specification_tests"].extend(auxiliary(d,idx,models[main],which,L,cut))
    return summary

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,help="folder containing claims.csv and four FRED files")
    parser.add_argument("--archive",type=Path,help="optional archived results.json to verify first-fit coefficients")
    parser.add_argument("--out",type=Path,default=HERE)
    args = parser.parse_args()
    if not args.input:
        roots = [HERE,HERE.parent,HERE.parent.parent,HERE.parent.parent/"research_packet",Path.cwd()]
        args.input = next((p/"input" for p in roots if (p/"input"/"claims.csv").is_file()),None)
    if args.input is None:
        parser.error("Supply the directory containing the archived CSV files using --input.")
    archive = args.archive or (args.input.parent/"results.json")
    if args.archive and not args.archive.is_file(): raise FileNotFoundError(archive)
    archived = json.loads(archive.read_text()) if archive.is_file() else None
    tables = {k:[] for k in ("estimates","stationarity","correlations","collinearity","specification_tests")}
    output = {"python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__,
        "scipy":scipy.__version__,"statsmodels":sm.__version__,
        "first_fit_coefficients_reproduced":True if archived else "not checked",
        "data_sha256":FILES,"samples":{}}
    for which,func in [("housing",housing),("labor",labor)]:
        data = func(args.input)
        for idx,d in [("initial",data),("strict",data.iloc[:-1])]:
            output["samples"][which+"_"+idx] = sample_report(which,d,idx,tables,archived)
    adjusted=multipletests([row["p"] for row in tables["specification_tests"]],method="holm")[1]
    for a,item in zip(adjusted,tables["specification_tests"]):
        item["p_holm_six"] = a
    args.out.mkdir(parents=True,exist_ok=True)
    for k,rows in tables.items():
        pd.DataFrame(rows).to_csv(args.out/(k+".csv"),index=False,float_format="%.13g")
    (args.out/"interpretation.json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print("Reconstructed 100 quarterly and 379 monthly training origins and two stricter samples.")
    print("Initial coefficients verified:",output["first_fit_coefficients_reproduced"])
if __name__=="__main__": main()
