"""Verify coefficient covariances algebraically and disclose the support of illustrative inputs.
Post-analysis check of training rows only. No forecast models are changed.
Run with the same --input as diagnostics.py (folder containing claims.csv).
"""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
from scipy.stats import norm
import diagnostics as D

def nw_manual(x,y,L):
    n,k=x.shape
    H=np.linalg.inv(x.T@x)
    b=H@x.T@y
    z=(y-x@b)[:,None]*x
    omega=z.T@z
    for ell in range(1,L+1):
        cross=z[ell:].T@z[:-ell]
        omega += (1-ell/(L+1.))*(cross+cross.T)
    return b, (n/(n-k))*H@omega@H

def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--out",type=Path,default=D.HERE)
    a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    report={}
    for key,build in [("housing",D.housing),("labor",D.labor)]:
        frame=build(a.input);_,L,cut,models=D.SPECS[key]
        for model,names in models.items():
            X=frame[names].copy()
            X.insert(0,"intercept",1.)
            x,y=X.to_numpy(),frame.y.to_numpy()
            b,V=nw_manual(x,y,L)
            c=D.estimate(frame.y,X,L)
            np.testing.assert_allclose(b,c.params.values,rtol=1e-9,atol=1e-9)
            np.testing.assert_allclose(V,c.cov_params().values,rtol=1e-9,atol=1e-9)
            err=np.abs(V-c.cov_params().values).max()
            hat=np.sum((x@np.linalg.inv(x.T@x))*x,axis=1)
            f=names[-1] if key=="labor" else names[0]
            aux=X.drop(columns=f).to_numpy()
            resid=frame[f].to_numpy()-aux@np.linalg.lstsq(aux,frame[f].to_numpy(),rcond=None)[0]
            sq=resid**2 / (resid@resid)
            report[model]={"largest_absolute_HAC_covariance_matrix_difference":float(err),
                "maximum_hat_diagonal":float(hat.max()), "maximum_leverage_origin":str(frame.index[hat.argmax()]),
                "focal_predictor":f, "largest_share_partial_sum_of_squares":float(sq.max()),
                "largest_partial_SS_origin":str(frame.index[sq.argmax()]),
                "top_5_share_partial_SS":float(np.sort(sq)[-5:].sum())}
            if f=="ip":
                scenarios=[]
                for pct in [1,2,3,4,5,10]:
                    g=np.log1p(pct/100.)
                    partial=b[-1]*g*g; h=norm.ppf(.975)*np.sqrt(V[-1,-1])*g*g
                    scenarios.append({"percent":pct,"n_both_at_least":int(((frame.i>=g)&(frame.p>=g)).sum()),
                      "intake_only_p_neutral_pp":float(g*b[2]),"intake_effect_at_prior_ratio_pp":float(g*b[2]+partial),
                      "difference_pp":float(partial),"lower95":float(partial-h),"upper95":float(partial+h)})
                report[model]["joint_support_descriptive"]=scenarios
                # Independent raw filter identity at the original weekly resolution.
                w=D.load_csv_or_fred(a.input,"claims").loc[:"1999-07-31",["ICSA","CCSA"]]
                v=np.log(w.rolling(4).mean()/w.rolling(13).mean().shift(4))
                reconstructed=(v.CCSA-v.ICSA).shift(4).groupby(w.index.to_period("M")).last().loc[frame.index]
                np.testing.assert_allclose(reconstructed,frame.uncapped_p,atol=2e-12,rtol=0)
                report[model]["maximum_weekly_identity_discrepancy"]=float((reconstructed-frame.uncapped_p).abs().max())
    (a.out/"audit.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("Direct Newey–West and weekly filter identities verified.")
if __name__=="__main__": run()
