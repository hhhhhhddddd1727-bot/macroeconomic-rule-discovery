"""B3 candidate-specific sealed-panel runner. Execute only after independent lock.

The project-wide R validation overlay is additional. This program cannot
certify generality, originality, causal interpretation, or publication lag.
"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from screen import ROOT, RULES, contrast, fit, score

KEYS = ["unit", "origin", "target"]
FORECASTS = [*KEYS, "actual", *RULES, "candidate"]
FROZEN = "404055655a449d7ca944f4e7cb01412eb2d9a83c8bebd0d4d27200969d4bd035"


def reserved(s):
    return hashlib.sha256(("phase3:"+s).encode("ascii")).digest()[0] < 64


def panel(x, last=2024):
    """Target-year indexing, direct calendar shifts. Keep missingness diagnostics."""
    assert x.year.between(1980, last).all()
    assert not x.duplicated(["iso3","year"]).any()
    years = range(1980, last+1)
    grid = pd.MultiIndex.from_product([sorted(x.iso3.unique()), years],
                                      names=["unit","target"])
    w = x.rename(columns={"iso3":"unit","year":"target"}).set_index(
        ["unit","target"]).reindex(grid)
    def lag(v, k):
        return v.groupby(level=0).shift(k)
    G = w.ngdp_fy.where(np.isfinite(w.ngdp_fy) & (w.ngdp_fy > 0))
    D = w.debt.where(np.isfinite(w.debt))
    B = w.balance.where(np.isfinite(w.balance))
    S = D - lag(D, 1)*(lag(G, 1)/G) + B
    out = pd.DataFrame(dict(actual=S, naive=lag(S,1), lag1=lag(S,2), lag2=lag(S,3)))
    for name, series, length in [("G",G,5),("debt",D,5),("balance",B,4)]:
        out["miss_"+name] = pd.concat(
            [lag(series,k) for k in range(length)], axis=1).isna().any(axis=1)
    out["incomplete"] = ~np.isfinite(out[["actual","naive","lag1","lag2"]]).all(axis=1)
    assert (out.incomplete == out[["miss_G","miss_debt","miss_balance"]].any(axis=1)).all()
    out["zero"] = 0.
    out["unscaled"] = np.median(out[["zero","naive","lag1"]].to_numpy(), axis=1)
    h = out[["naive","lag1","lag2"]].to_numpy()
    out["mean3"] = np.mean(h, axis=1)
    out["median3"] = np.median(h, axis=1)
    out = out.reset_index()
    out["origin"] = out.target-1
    out["reserved"] = out.unit.map(reserved)
    return out[out.target >= 1984].copy()


def coverage(frame, name):
    complete = frame[~frame.incomplete]
    return dict(panel=name, cells=len(frame), n_complete=len(complete),
                n_units=complete.unit.nunique(), omitted=int(frame.incomplete.sum()),
                missing_G=int(frame.miss_G.sum()), missing_debt=int(frame.miss_debt.sum()),
                missing_balance=int(frame.miss_balance.sum()))


def diagnose(name, d, gamma):
    table = score(d)
    ref = table.loc[RULES]
    ci = pd.DataFrame([contrast(d, k, L) for k in ("zero","lad") for L in (2,3)])
    parts = []
    for k in ("zero","lad"):
        gain = np.abs(d.actual-d[k])-np.abs(d.actual-d.candidate)
        byunit = gain.groupby(d.unit).agg(["sum","count"])
        omit = (gain.sum()-byunit["sum"])/(len(gain)-byunit["count"])
        parts.append(dict(comparator=k, gain_2014_19=gain[d.target <= 2019].mean(),
                          gain_2020_24=gain[d.target >= 2020].mean(),
                          min_gain_loo=omit.min(), max_gain_loo=omit.max(),
                          n_loo_nonpositive=int((omit <= 0).sum())))
    slices = pd.DataFrame(parts)
    checks = dict(sign=0 < gamma <= 1, abs_gain=ref.gain.min() >= .05,
                  rel_gain=ref.gain_pct.min() >= 2.,
                  rmse=table.loc["candidate","rmse"] <= table.loc["zero","rmse"],
                  both_eras=bool((slices[["gain_2014_19","gain_2020_24"]] > 0).all().all()),
                  all_omissions=bool((slices.min_gain_loo > 0).all()),
                  bounds=bool((ci.lower > 0).all()))
    decision = pd.DataFrame([dict(panel=name, gamma=gamma, n=len(d), economies=d.unit.nunique(),
                                  m_nonzero=int((d.unscaled != 0).sum()),
                                  min_advantage=ref.gain.min(), min_percent=ref.gain_pct.min(),
                                  **checks, candidate_gate=all(checks.values()))])
    return {"scores":table.reset_index().assign(panel=name),
            "contrasts":ci.assign(panel=name), "slices":slices.assign(panel=name),
            "decision":decision}


def run(input_path, digest, out, ledger):
    if hashlib.sha256((ROOT/"PROTOCOL.md").read_bytes()).hexdigest() != FROZEN:
        raise ValueError("B3 protocol changed.")
    gates = pd.read_csv(ROOT/"results"/"decision.csv")
    assert len(gates) == 1 and gates.loc[0,"advance"] == True
    if hashlib.sha256(input_path.read_bytes()).hexdigest() != digest:
        raise ValueError("Full WEO extract differs from independent input lock.")
    raw = pd.read_csv(input_path, usecols=["iso3","year","ngdp_fy","debt","balance"])
    all_rows = panel(raw)
    fit_grid = all_rows[(~all_rows.reserved) & (all_rows.target <= 2012)]
    tr = fit_grid[~fit_grid.incomplete]
    assert len(tr) >= 300 and (tr.unscaled != 0).sum() >= 50
    test = all_rows[all_rows.target.between(2014, 2024)]
    assert tr.target.max() < test.origin.min()
    out.mkdir(parents=True, exist_ok=True)
    cov, ledgers, results = [coverage(fit_grid,"refit")], [], []
    too_small = []
    for name, country_mask, nmin, umin in [("time",False,150,20), ("joint",True,75,10)]:
        grid = test[test.reserved == country_mask]
        cov.append(coverage(grid, name))
        val = grid[~grid.incomplete]
        if (len(val) < nmin or val.unit.nunique() < umin or
                sorted(val.target.unique()) != list(range(2014, 2025))):
            too_small.append(name)
            continue
        d, gamma, ols, lad = fit(tr, val)
        ledgers.append(d[FORECASTS].assign(panel=name)[["panel",*FORECASTS]])
        results.append(diagnose(name, d, gamma))
    pd.DataFrame(cov).to_csv(out/"b3_coverage.csv", index=False)
    if too_small:
        raise ValueError("B3 insufficient evidence for panel(s): " + ", ".join(too_small))
    ledger.parent.mkdir(parents=True, exist_ok=True)
    combined = pd.concat(ledgers, ignore_index=True)
    assert not combined.duplicated(KEYS).any()
    combined.to_csv(ledger, index=False, float_format="%.17g")
    for key in results[0]:
        merged = pd.concat([tabs[key] for tabs in results], ignore_index=True)
        merged.to_csv(out/("b3_"+key+".csv"), index=False, float_format="%.15g")
        if key == "decision":
            print(merged.to_string(index=False))
    pd.DataFrame([["ols",*ols],["lad",*lad]], columns=[
        "model","intercept","current","lag1"]).to_csv(
        out/"b3_benchmarks.csv", index=False, float_format="%.15g")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--sha256", required=True, help="Hash established before scoring")
    p.add_argument("--out", type=Path, required=True, help="Aggregate output folder")
    p.add_argument("--ledger", type=Path, required=True, help="Restricted local ledger path")
    a = p.parse_args()
    run(a.source, a.sha256, a.out, a.ledger)
