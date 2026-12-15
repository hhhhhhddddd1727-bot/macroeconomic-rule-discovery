"""Post-screen robustness of B1/B2; cannot advance any candidate."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from screen import inputs, windows, BASE, CHANNEL, ROOT, mae


def fit(x, y, method, weight=None):
    if weight is None:
        weight = np.ones(len(y))
    def wls(w):
        return np.linalg.lstsq(x*np.sqrt(w)[:, None], y*np.sqrt(w), rcond=None)[0]
    b = wls(weight)
    if method == "huber":
        for _ in range(500):
            r = y - x @ b
            scale = np.median(np.abs(r-np.median(r)))/0.67448975
            beta = wls(np.minimum(1., 1.345*scale/np.maximum(abs(r), 1e-15)))
            if max(abs(beta-b)) < 1e-10:
                return beta
            b = beta
        raise RuntimeError("IRLS did not converge")
    return b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    opts = parser.parse_args()
    opts.out.mkdir(parents=True, exist_ok=True)
    panel = windows(inputs(opts.source)).dropna()
    train = panel[panel.target <= 1991]
    dev = panel[panel.target >= 1995]
    all_rows, leverage = [], []
    for variant, term in CHANNEL.items():
        cols = BASE+[term]
        x, y = train[cols].to_numpy(), train.actual.to_numpy()
        v, z = dev[cols].to_numpy(), dev.actual.to_numpy()
        # FWL partial leverage shares identify countries pinning down a coefficient.
        partial = x[:, -1] - x[:, :-1] @ fit(x[:, :-1], x[:, -1], "ols")
        share = partial**2 / (partial @ partial)
        contribution = partial*y / (partial @ partial)
        b = fit(x, y, "ols")
        err = y - x @ b
        q, _ = np.linalg.qr(x)
        hat = (q**2).sum(axis=1)
        mse = err @ err / (len(y)-x.shape[1])
        cooks = err**2 * hat / ((1.-hat)**2*x.shape[1]*mse)
        for unit in sorted(train.unit.unique()):
            m = train.unit.to_numpy() == unit
            b_omit = fit(x[~m], y[~m], "ols")
            ref = fit(x[~m, :-1], y[~m], "ols")
            leverage.append(dict(variant=variant, omitted=unit, n=m.sum(),
                                 exposed=(x[m, -1] != 0).sum(),
                                 partial_leverage=share[m].sum(),
                                 max_cook=cooks[m].max(),
                                 coefficient_contribution=contribution[m].sum(),
                                 coefficient_excluding=b_omit[-1],
                                 # Refit after omitting training rows, score fixed common dev.
                                 gain_excluding=mae(z-v[:, :-1]@ref)-mae(z-v@b_omit)))
        for method in ["ols","huber","country_balanced","nonoverlap_phase0",
                       "nonoverlap_phase1","nonoverlap_phase2","fit_first_half",
                       "fit_last_half","exclude_influential"]:
            a, s = np.ones(len(y), dtype=bool), np.ones(len(z), dtype=bool)
            w = np.ones(len(y))
            if method == "country_balanced":
                w = 1/train.groupby("unit").target.transform("count").to_numpy()
            elif method.startswith("nonoverlap_phase"):
                phase = int(method[-1])
                a = train.target.to_numpy() % 3 == phase
                s = dev.target.to_numpy() % 3 == phase
            elif method == "fit_first_half":
                a = train.target.to_numpy() <= 1980
            elif method == "fit_last_half":
                a = train.target.to_numpy() > 1980
            elif method == "exclude_influential":
                a = cooks < 4./len(y)
            beta = fit(x[a], y[a], method, w[a])
            ref = fit(x[a, :-1], y[a], method, w[a])
            base = mae(z[s]-v[s, :-1] @ ref)
            cand = mae(z[s]-v[s] @ beta)
            all_rows.append(dict(variant=variant, method=method, fit_n=a.sum(),
                                 dev_n=s.sum(), coefficient=beta[-1],
                                 mae=cand, matched=base, gain=base-cand))
    table = pd.DataFrame(all_rows)
    loo = pd.DataFrame(leverage)
    table.to_csv(opts.out/"stress.csv", index=False, float_format="%.15g")
    loo.to_csv(opts.out/"training_influence.csv", index=False, float_format="%.15g")
    print(table.to_string(index=False))
    print(loo.sort_values("partial_leverage", ascending=False).groupby("variant").head(4))
    print(loo.groupby("variant")[["coefficient_excluding","gain_excluding"]].agg(["min","max"]))


if __name__ == "__main__":
    main()
