"""After development: country influence, alternative comparators, and coverage.
Never reads reserved observations and cannot alter the locked decision.
"""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
import numpy as np
import pandas as pd
from screen import INPUT, ROOT, fit, lad, score, slope
from validate import panel, coverage


def additional(tr, val, history):
    d, g, _, _ = fit(tr, val)
    # Two simple alternatives: longer-memory median and a two-slope
    # decomposition. No retrospective fitted specification enters validation.
    split = []
    for side, choose in [("positive", tr.unscaled > 0), ("negative", tr.unscaled < 0)]:
        x = tr.loc[choose,"unscaled"].to_numpy()
        y = tr.loc[choose,"actual"].to_numpy()
        split.append(slope(x, y))
    d["sign_split"] = (split[0]*d.unscaled.clip(lower=0)
                       + split[1]*d.unscaled.clip(upper=0))
    # Exact current 3-value median including a zero anchor but no sign-split rule:
    # median(0, S_t, S_{t-1}, S_{t-2}); average middle two.
    d["anchored4"] = np.median(d[["zero","naive","lag1","lag2"]].to_numpy(), axis=1)
    d["half_m"] = .5*d.unscaled
    d["pos_only"] = g*d.unscaled.clip(lower=0)
    d["last_if_aligned"] = np.where(d.naive*d.lag1>0, d.naive, 0.)
    def features(q):
        return np.column_stack([
            np.ones(len(q)), q.naive, q.lag1, q.naive.clip(lower=0),
            q.lag1.clip(lower=0), q.lag2])
    d["asymmetric_lad"] = features(d)@lad(features(tr), tr.actual.to_numpy())
    # Rolling historical median uses only historical S values through t,
    # including the latest observation even before full estimation support.
    # Known reference periods are not equivalent to true release vintages.
    hist = history.sort_values(["unit","target"]).copy()
    hist["rolling"] = hist.groupby("unit").naive.transform(
        lambda x: x.expanding(min_periods=1).median())
    d["historical_median"] = hist.loc[d.index, "rolling"]
    out = []
    for k in ["zero","unscaled","lad","candidate","half_m","anchored4","sign_split",
              "pos_only","last_if_aligned","asymmetric_lad","historical_median"]:
        err = d[k]-d.actual
        out.append(dict(comparator=k, n=len(d), mae=np.abs(err).mean(),
                        rmse=np.sqrt(np.mean(err**2)),
                        minus_candidate=np.abs(err).mean()-np.abs(d.candidate-d.actual).mean(),
                        slope_pos=split[0] if k == "sign_split" else np.nan,
                        slope_neg=split[1] if k == "sign_split" else np.nan))
    return pd.DataFrame(out)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=INPUT)
    p.add_argument("--out", type=Path, default=ROOT/"results")
    args = p.parse_args()
    assert sha256(args.source.read_bytes()).hexdigest() == (ROOT/"input.sha256").read_text().split()[0]
    data = panel(pd.read_csv(args.source), 2012)
    assert not data.reserved.any()
    f, e = data[data.target <= 2002], data[data.target >= 2004]
    counts = pd.DataFrame([coverage(f,"fit"),coverage(e,"development")])
    tr, val = f[~f.incomplete], e[~e.incomplete]
    out = []
    for code in sorted(tr.unit.unique()):
        d, g, _, _ = fit(tr[tr.unit != code], val)
        scores = score(d)
        c = scores.loc["candidate"]
        out.append(dict(omitted=code, slope=g, mae=c.mae,
                        gain_unscaled=scores.loc["unscaled","gain"],
                        gain_zero=scores.loc["zero","gain"],
                        gain_lad=scores.loc["lad","gain"],
                        gain_ols=scores.loc["ols","gain"]))
    loo = pd.DataFrame(out)
    comp = additional(tr,val,data)
    args.out.mkdir(exist_ok=True, parents=True)
    for key, t in [("all_refits",loo), ("alternatives",comp), ("coverage",counts)]:
        t.to_csv(args.out/(key+".csv"),index=False,float_format="%.15g")
        print(t[t.omitted=="GNQ"].to_string(index=False) if key=="all_refits" else t.to_string(index=False))


if __name__ == "__main__":
    main()
