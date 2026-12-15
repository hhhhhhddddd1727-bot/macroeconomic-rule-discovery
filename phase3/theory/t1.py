"""T1 trade-exposure screen. No network, no region/country or time holdouts."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parent
DATA = HOME.parent / "data" / "private" / "wdi_dev.csv"
SHA = "ce276fd18248e3fca96e8e7089342a762faf32e89c6439803bfd98cbe3886c9d"
MATCH = ["constant", "inv", "cons", "gdp", "Q", "D", "S", "P"]
FEATURES = MATCH + ["Z"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def screen_rows():
    if digest(DATA) != SHA:
        raise ValueError("Unmatched WDI development slice. Rebuild the locked snapshot first.")
    raw = pd.read_csv(DATA, keep_default_na=False, na_values=[""]).sort_values(["iso3", "year"])
    if list(raw.year.unique()) != list(range(1980, 2013)):
        raise ValueError("Unapproved dates")
    if any(hashlib.sha256(("phase3:"+c).encode()).digest()[0] < 64 for c in raw.iso3.unique()):
        raise ValueError("Unapproved country")
    if raw.duplicated(["iso3", "year"]).any() or raw.groupby("iso3").size().ne(33).any():
        raise ValueError("Non-calendar grid")
    if not raw.tot.dropna().gt(0).all():
        raise ValueError("Nonpositive terms of trade")
    grid = raw.groupby("iso3", sort=False)
    opening = grid.inv_share.shift(1)
    trailing = pd.concat([grid.inv_share.shift(i) for i in range(2, 7)], axis=1)
    q = 10 * np.log(raw.tot / grid.tot.shift(1))
    s = (opening - trailing.median(axis=1, skipna=False)) / 5
    data = raw.assign(constant=1., target=raw.year+1, Q=q, D=(-q).clip(lower=0),
                      S=s, P=s.clip(lower=0), Z=(-q).clip(lower=0)*s.clip(lower=0),
                      actual=grid.inv.shift(-1)-grid.cons.shift(-1))
    data = data[data.target.between(2007, 2012)].copy()
    missing = {k: int(data[k].isna().sum()) for k in ["inv", "cons", "gdp", "Q", "S", "actual"]}
    complete = data.dropna(subset=FEATURES+["actual"])
    return complete, {"potential_rows": len(data), "missing_rows_by_input_overlapping": missing,
                      "complete_rows": len(complete), "excluded_rows": len(data)-len(complete)}


def fit(d, cols=FEATURES, huber=True):
    x, y = d[cols].to_numpy(float), d.actual.to_numpy(float)
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1]:
        raise np.linalg.LinAlgError("rank deficiency")
    if not huber:
        return beta
    # IRLS on the summed Huber objective with delta = 10 pp. No penalty.
    for _ in range(500):
        w = np.sqrt(10/np.maximum(10., np.abs(y-x@beta)))
        update = np.linalg.lstsq(w[:, None]*x, w*y, rcond=None)[0]
        if max(abs(update-beta)) < 1e-10*(1+max(abs(beta))):
            return update
        beta = update
    raise RuntimeError("Huber did not converge")


def clustered(d):
    x, y = d[FEATURES].to_numpy(float), d.actual.to_numpy(float)
    beta = fit(d, huber=False)
    n, k = x.shape
    # Last column of the sandwich for the extra hinge coefficient.
    z = np.linalg.solve(x.T@x, np.eye(k)[:, -1])
    influence = (x@z)*(y-x@beta)
    out = {}
    for key in ["iso3", "target"]:
        cluster_sums = pd.Series(influence).groupby(d[key].to_numpy()).sum().to_numpy()
        g = len(cluster_sums)
        out[key] = {"clusters": g,
                    "SE_CR1": float(np.sqrt(g/(g-1)*(n-1)/(n-k)*(cluster_sums@cluster_sums)))}
    return out


def stats(d):
    metrics = {}
    for name in ["candidate", "matched", "zero", "persist", "train_median"]:
        e = d[name]-d.actual
        metrics[name] = {"MAE": float(e.abs().groupby(d.target).mean().mean()),
                         "RMSE": float(np.sqrt((e**2).groupby(d.target).mean().mean())),
                         "bias": float(e.groupby(d.target).mean().mean())}
    return {"n":len(d), "active":int((d.Z>0).sum()), "years":int(d.target.nunique()),
            "countries":int(d.iso3.nunique()), "scores":metrics}


def difference(table):
    return table["scores"]["candidate"]["MAE"] - table["scores"]["matched"]["MAE"]


def draws(years, length):
    for starts in itertools.product(range(len(years)), repeat=(length+1)//2):
        yield [years[(s+j)%len(years)] for s in starts for j in [0, 1]][:length]


def describe(x):
    x = np.asarray(x)
    return {"n": len(x), "q025": float(np.quantile(x, 0.025)), "q50": float(np.median(x)),
            "q975": float(np.quantile(x, 0.975)), "min": float(min(x)), "max": float(max(x)),
            "fraction_negative": float(np.mean(x < 0))}


def run(d):
    train = d[d.target <= 2009]
    dev = d[d.target >= 2010].copy()
    if set(d.target) != set(range(2007, 2013)):
        raise ValueError("Incomplete development years")
    h = fit(train)
    l = fit(train, huber=False)
    m = fit(train, MATCH)
    dev["candidate"] = dev[FEATURES].to_numpy()@h
    dev["matched"] = dev[MATCH].to_numpy()@m
    dev["zero"] = 0
    dev["persist"] = dev.inv - dev.cons
    dev["train_median"] = train.actual.median()
    scores = stats(dev)
    active = stats(dev[dev.Z>0])
    inactive = stats(dev[dev.Z==0])
    years = {int(t): stats(g) for t, g in dev.groupby("target")}
    gains = {name: 1 - scores["scores"]["candidate"]["MAE"] / metrics["MAE"]
             for name, metrics in scores["scores"].items() if name != "candidate"}
    gates = {"fit_n": len(train) >= 100, "dev_n": len(dev) >= 100,
             "dev_countries": dev.iso3.nunique() >= 20, "fit_active": (train.Z>0).sum() >= 15,
             "dev_active": (dev.Z>0).sum() >= 15, "huber_slope": h[-1] <= -.5,
             "ols_slope": l[-1] < 0., "min_gain": min(gains.values()) >= .02,
             "active_gain": difference(active) < 0,
             "two_annual_gains": sum(difference(item)<0 for item in years.values())>=2}
    results = {"training": {"rows":len(train), "countries": int(train.iso3.nunique()),
                            "active": int((train.Z>0).sum()), "huber": dict(zip(FEATURES,h)),
                            "ols":dict(zip(FEATURES,l)), "matched": dict(zip(MATCH,m)),
                            "condition_X":float(np.linalg.cond(train[FEATURES].to_numpy())),
                            "clustered_ols_Z":clustered(train), "median":float(train.actual.median())},
               "development":scores, "development_active":active, "development_inactive":inactive,
               "years":years, "mae_reductions":gains,
               "gates": {key:bool(value) for key,value in gates.items()},
               "decision": "advance" if all(gates.values()) else "reject at development"}
    by_year_loss = [float(np.mean([difference(years[year]) for year in sample]))
                    for sample in draws(sorted(years),3)]
    drop_country = [difference(stats(dev[dev.iso3!=c])) for c in sorted(dev.iso3.unique())]
    year_groups = {int(t):g for t,g in d.groupby("target")}
    full_slopes, failures = [], 0
    for sample in draws(sorted(year_groups), 6):
        try:
            full_slopes.append(fit(pd.concat([year_groups[year] for year in sample]))[-1])
        except np.linalg.LinAlgError:
            failures += 1
    results["diagnostics"] = {"dev_loss_year_blocks":by_year_loss,
                              "dev_loss_omit_one_country":describe(drop_country),
                              "all_six_years": {"huber":dict(zip(FEATURES,fit(d))),
                                                "ols":dict(zip(FEATURES,fit(d,huber=False))),
                                                "clustered_ols_Z":clustered(d),
                                                "huber_Z_omit_year":{t:fit(d[d.target!=t])[-1]
                                                                     for t in year_groups},
                                                "huber_Z_block_stress": describe(full_slopes),
                                                "rank_failures":failures}}
    return results


if __name__ == "__main__":
    lock = (HOME / "T1_SCREEN.sha256").read_text().split()[0]
    if digest(HOME / "T1_SCREEN.md") != lock:
        raise ValueError("Screen lock mismatch")
    rows, counts = screen_rows()
    obj = {"protocol_sha256":lock, "input_sha256": SHA, **counts, **run(rows)}
    (HOME / "T1_results.json").write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")
    print(obj["decision"], obj["gates"], "development MAE", {k: round(v["MAE"],6)
        for k,v in obj["development"]["scores"].items()})
