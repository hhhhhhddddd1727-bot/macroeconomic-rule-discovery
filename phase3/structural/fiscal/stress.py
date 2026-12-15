"""B3 diagnostic decomposition. Descriptive only; no respecification."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from collections import defaultdict

import pandas as pd
import numpy as np
from screen import ROOT, INPUT, slope, fit, sample


def diagnostics(data):
    tr = data[data.target <= 2002]
    ev = data[data.target >= 2004]
    d, gamma, _, _ = fit(tr, ev)
    a = d.actual.to_numpy()

    def output(n, g, q):
        loss = np.abs(q.actual-g*q.unscaled)
        return dict(check=n, gamma=g, n=len(q), active=(q.unscaled != 0).sum(),
                    mae=loss.mean(), zero=q.actual.abs().mean(),
                    gain=q.actual.abs().mean()-loss.mean(),
                    gain_lad=np.abs(q.lad-q.actual).mean()-loss.mean())

    def refit(u):
        return slope(u.unscaled.to_numpy(), u.actual.to_numpy())

    stats = [output("all", gamma, d)]
    for name, piece in d.groupby(d.ratio.between(0.75, 1.50)):
        stats.append(output("origin_gdp_growth_in_band_"+str(name), gamma, piece))
    for name, piece in d.groupby(d.next_ratio.between(.75, 1.50)):
        stats.append(output("target_gdp_growth_in_band_"+str(name), gamma, piece))
    for name, piece in d.groupby(np.sign(d.unscaled)):
        stats.append(output("sign_"+str(int(name)), gamma, piece))
    for name, piece in d.groupby(d.unit.isin(tr.unit)):
        stats.append(output("seen_in_fit_"+str(name), gamma, piece))

    bycountry = tr.unscaled.abs().groupby(tr.unit).sum().sort_values(ascending=False)
    influence = []
    for unit in bycountry.index:
        g = refit(tr[tr.unit != unit])
        influence.append(dict(omitted=unit, weight_share=bycountry[unit]/bycountry.sum(),
                              coefficient_excluding=g,
                              gain_excluding=np.mean(np.abs(a)-np.abs(a-g*d.unscaled))))
    for top in [1, 3, 5]:
        sub = tr[~tr.unit.isin(bycountry.index[:top])]
        g = refit(sub)
        stats.append(output("fit_without_top_"+str(top)+"_by_weight", g, d))

    per_year = []
    for yr, piece in d.groupby("target"):
        per_year.append(output(str(int(yr)), gamma, piece))
    return {"influence":pd.DataFrame(influence), "stress":pd.DataFrame(stats),
            "calendar":pd.DataFrame(per_year)}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=INPUT)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    args = p.parse_args()
    assert sha256(args.source.read_bytes()).hexdigest() == (ROOT/"input.sha256").read_text().split()[0]
    args.out.mkdir(exist_ok=True, parents=True)
    for stem, tab in diagnostics(sample(pd.read_csv(args.source))).items():
        print(tab.head(15 if stem != "influence" else 5).to_string(index=False))
        tab.to_csv(args.out/(stem+".csv"), index=False, float_format="%.15g")


if __name__ == "__main__":
    main()
