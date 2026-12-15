"""B3: IMF general-government stock-flow residual, development only."""
import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, vstack

ROOT = Path(__file__).resolve().parent
RULES = ["zero", "naive", "unscaled", "mean3", "median3", "ols", "lad"]
INPUT = ROOT.parents[1] / "data" / "private" / "weo_dev.csv"


def lag(s, periods=1):
    return s.groupby(level="unit").shift(periods)


def sample(x):
    # A complete calendar grid prevents gaps from becoming one-period lags.
    assert x.year.between(1980, 2012).all()
    assert not x.duplicated(["iso3", "year"]).any()
    assert all(sha256(("phase3:"+cc).encode("ascii")).digest()[0] >= 64
               for cc in x.iso3.unique())
    grid = pd.MultiIndex.from_product([sorted(x.iso3.unique()), range(1980, 2013)],
                                      names=["unit", "year"])
    f = x.rename(columns={"iso3": "unit"}).set_index(["unit", "year"]).reindex(grid)
    G = f.ngdp_fy.where(f.ngdp_fy > 0)
    S = f.debt - lag(f.debt)*(lag(G)/G) + f.balance
    # Direct money-unit identity cross-check (100 cancels).
    check = (f.debt*G - lag(f.debt*G) + f.balance*G)/G
    assert np.allclose(S, check, equal_nan=True)
    d = pd.DataFrame({"naive": S, "lag1": lag(S), "lag2": lag(S, 2),
                      "actual": lag(S, -1), "ratio": G/lag(G),
                      "next_ratio": lag(G, -1)/G}).reset_index().rename(columns={"year":"origin"})
    d["target"] = d.origin+1
    d = d[d.target.between(1984, 2012)].replace([np.inf, -np.inf], np.nan).dropna().copy()
    d["zero"] = 0.
    d["unscaled"] = np.median(d[["zero", "naive", "lag1"]].to_numpy(), axis=1)
    d["mean3"] = d[["naive", "lag1", "lag2"]].mean(axis=1)
    d["median3"] = d[["naive", "lag1", "lag2"]].median(axis=1)
    return d


def slope(x, y):
    use = x != 0
    val, weight = y[use]/x[use], np.abs(x[use])
    order = np.argsort(val)
    i = np.searchsorted(weight[order].cumsum(), weight.sum()/2, side="left")
    return val[order[i]]


def lad(X, y):
    n, k = X.shape
    I = eye(n)
    A = vstack([hstack([csr_matrix(X), -I]), hstack([csr_matrix(-X), -I])])
    sol = linprog(np.r_[np.zeros(k), np.ones(n)], A_ub=A, b_ub=np.r_[y, -y],
                  bounds=[(None, None)]*k+[(0, None)]*n, method="highs")
    if not sol.success:
        raise RuntimeError(sol.message)
    b = sol.x[:k]
    assert np.isclose(np.abs(y-X@b).sum(), sol.fun)
    return b


def fit(tr, ev):
    def design(x):
        return np.column_stack((np.ones(len(x)), x.naive, x.lag1))
    X, V = design(tr), design(ev)
    y, m = tr.actual.to_numpy(), tr.unscaled.to_numpy()
    assert np.linalg.matrix_rank(X) == X.shape[1]
    gamma = slope(m, y)
    gamma_lp = lad(m[:, None], y)[0]
    # A median can be nonunique; check the objective rather than round slopes.
    assert np.isclose(np.abs(y-gamma*m).sum(), np.abs(y-gamma_lp*m).sum())
    beta1 = np.linalg.lstsq(X, y, rcond=None)[0]
    beta2 = lad(X, y)
    pred = ev.copy()
    pred["candidate"] = gamma*pred.unscaled
    pred["ols"], pred["lad"] = V@beta1, V@beta2
    return pred, gamma, beta1, beta2


def contrast(panel, k, L):
    diff = np.abs(panel.actual-panel[k])-np.abs(panel.actual-panel.candidate)
    s = diff.groupby(panel.target).agg(["sum", "count"]).to_numpy()
    n = len(s)
    starts = np.random.default_rng(41000+L).integers(n, size=(9999, -(-n//L), 1))
    slots = ((starts+np.arange(L)) % n).reshape(9999, -1)[:, :n]
    a, b = s[slots].sum(axis=1).T
    return dict(comparator=k, years=L, gain=diff.mean(),
                lower=np.quantile(a/b, .05/3), upper=np.quantile(a/b, 1.-.05/3))


def score(d):
    rows = []
    active = d.unscaled != 0
    c = np.abs(d.actual-d.candidate)
    for k in RULES+["candidate"]:
        err = d[k]-d.actual
        rows.append(dict(model=k, mae=np.abs(err).mean(), rmse=np.sqrt((err**2).mean()),
                         bias=err.mean(), gain=np.abs(err).mean()-c.mean(),
                         gain_pct=100*(1-c.mean()/np.abs(err).mean()),
                         mae_active=np.abs(err[active]).mean(),
                         mae_inactive=np.abs(err[~active]).mean()))
    return pd.DataFrame(rows).set_index("model")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=INPUT)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    p.add_argument("--ledger", type=Path, help="Local only; do not redistribute source observations.")
    args = p.parse_args()
    for line in (ROOT/"frozen.sha256").read_text().splitlines():
        digest, filename = line.split()
        assert sha256((ROOT/filename).read_bytes()).hexdigest() == digest
    assert sha256(args.source.read_bytes()).hexdigest() == (ROOT/"input.sha256").read_text().split()[0]
    d = sample(pd.read_csv(args.source))
    tr, ev = d[d.target <= 2002], d[d.target >= 2004]
    assert tr.target.max() < ev.origin.min()
    assert len(tr) >= 300 and len(ev) >= 150 and ev.unit.nunique() >= 20
    assert sorted(ev.target.unique()) == list(range(2004, 2013))
    assert (tr.unscaled != 0).sum() >= 50
    forecasts, g, b_ols, b_lad = fit(tr, ev)
    tab = score(forecasts)
    ref = tab.loc[RULES]
    zero_gain = np.abs(forecasts.actual) - np.abs(forecasts.actual-forecasts.candidate)
    early = zero_gain[forecasts.target < 2008].mean()
    late = zero_gain[forecasts.target >= 2008].mean()
    tests = dict(sign=0 < g <= 1, abs_gain=ref.gain.min() >= .02,
                 rel_gain=ref.gain_pct.min() >= 1.,
                 rmse=tab.loc["zero","rmse"] >= tab.loc["candidate","rmse"],
                 early=early > 0., late=late > 0.)
    decision = dict(gamma=g, n_fit=len(tr), countries_fit=tr.unit.nunique(),
                    active_fit=(tr.unscaled != 0).sum(), n_dev=len(ev),
                    countries_dev=ev.unit.nunique(), active_dev=(ev.unscaled != 0).sum(),
                    gain_2004_07=early, gain_2008_12=late,
                    **tests, advance=all(tests.values()))
    ci = [contrast(forecasts, k, L) for k in ["zero","lad"] for L in [2,3]]
    args.out.mkdir(parents=True, exist_ok=True)
    if args.ledger:
        forecasts.to_csv(args.ledger, index=False, float_format="%.15g")
    results = {"scores": tab.reset_index(), "decision": pd.DataFrame([decision]),
               "contrasts":pd.DataFrame(ci),
               "benchmarks":pd.DataFrame([["ols", *b_ols],["lad", *b_lad]],
                                         columns=["model","intercept","current","lag1"])}
    for name, obj in results.items():
        obj.to_csv(args.out/(name+".csv"), index=False, float_format="%.15g")
        print(obj.to_string(index=False))


if __name__ == "__main__":
    main()
