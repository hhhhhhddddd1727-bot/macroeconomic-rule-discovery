"""Reproduce structural development screens B1 & B2. No final test reader."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import openpyxl
import pandas as pd
from scipy.stats import t as student

ROOT = Path(__file__).resolve().parent
URL = "https://dataverse.nl/api/access/datafile/554105"
DIGEST = "7b337e94f39dfe304bc459e433f8ce0624496c812707ae0c924888f5142b3ab3"
BASE = ["one", "p", "e", "n", "a", "pplus", "eplus", "yplus"]
CHANNEL = {"B1": "windfall", "B2": "wedge"}
COMPARATORS = ["zero", "naive", "trend", "mean", "matched", "quadratic"]


def reserve(cc):
    return int(sha256(cc.encode("ascii")).hexdigest(), 16) % 5 == 0


def inputs(path):
    lock = ROOT / "frozen.sha256"
    for line in lock.read_text().splitlines():
        h, f = line.split()
        if sha256((ROOT / f).read_bytes()).hexdigest() != h:
            raise ValueError("Protocol checksum mismatch: " + f)
    raw = path.read_bytes() if path else urlopen(URL, timeout=90).read()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected PWT archive. Reconcile container/member hashes before use.")
    wb = openpyxl.load_workbook(BytesIO(raw), read_only=True, data_only=True)
    rows = iter(wb["Data"].values)
    h = next(rows)
    keys = ["rgdpna", "emp", "rnna", "rkna"]
    out = []
    for record in rows:
        cc, yr = record[h.index("countrycode")], record[h.index("year")]
        if not cc or yr is None or yr > 2006 or reserve(cc):
            continue  # Ignore reserved keys before extracting numeric series.
        out.append([cc, int(yr)] + [record[h.index(k)] for k in keys])
    wb.close()
    return pd.DataFrame(out, columns=["unit", "year", *keys])


def windows(frame):
    # Calendar shifts only after reindexing to a complete grid inside the fence.
    assert frame.year.max() <= 2006 and not any(reserve(c) for c in frame.unit.unique())
    assert not frame.duplicated(["unit", "year"]).any()
    grid = pd.MultiIndex.from_product(
        [sorted(frame.unit.unique()), range(frame.year.min(), 2007)],
        names=["unit", "year"])
    x = frame.set_index(["unit", "year"]).reindex(grid).astype(float)
    x = x.where((x > 0) & np.isfinite(x))
    x["prod"] = x.rgdpna / x.emp

    def growth(k, h):
        return (100 / h) * np.log(x[k] / x[k].groupby(level=0).shift(h))

    d = pd.DataFrame({
        "p": growth("prod", 3), "e": growth("emp", 3),
        "n": growth("rnna", 3), "s": growth("rkna", 3),
        "a": growth("prod", 9),
        "actual": growth("prod", 3).groupby(level=0).shift(-3)
    }).reset_index().rename(columns={"year": "origin"})
    d["target"] = d.origin + 3
    d = d[d.target.between(1970, 2006)].copy()
    d["one"] = 1.
    d["pplus"] = d.p.clip(lower=0)
    d["eplus"] = d.e.clip(lower=0)
    d["yplus"] = (d.p+d.e).clip(lower=0)
    d["windfall"] = np.minimum(d.pplus, (-d.e).clip(lower=0))
    d["wedge"] = d.s-d.n
    d["p2"], d["e2"], d["pe"], d["n2"] = d.p**2, d.e**2, d.p*d.e, d.n**2
    return d


def estimate(train, dev, name, cols):
    x = train[cols].to_numpy()
    y = train.actual.to_numpy()
    b, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    assert rank == len(cols) and len(y) >= 500
    # Descriptive panel-HAC: aggregate scores over countries, then
    # Bartlett weights by calendar year; not iid-country standard errors.
    err = y - x @ b
    scores = pd.DataFrame(x*err[:, None]).groupby(train.target.to_numpy()).sum()
    g = scores.to_numpy()
    assert np.all(np.diff(scores.index) == 1)
    s = g.T @ g
    for lag in range(1, 4):
        t = g[lag:].T @ g[:-lag]
        s += (1-lag/4.)*(t+t.T)
    bread = np.linalg.inv(x.T @ x)
    se = np.sqrt(np.diag(bread @ s @ bread))
    df = len(g)-1
    half = student.ppf(0.975, df)*se
    stats = pd.DataFrame(dict(model=name, term=cols, b=b, year_hac3=se,
                              ci95_low=b-half, ci95_high=b+half,
                              p_two_sided=2*student.sf(np.abs(b/se), df),
                              n=len(y), years=len(g),
                              condition=np.linalg.cond(x),
                              r2=1.-np.sum(err**2)/np.sum((y-y.mean())**2)))
    return dev[cols].to_numpy() @ b, stats


def mae(v):
    return np.mean(np.abs(v))


def bounds(m, length):
    sums = m.groupby("target").gain.agg(["sum", "count"]).to_numpy()
    ny = len(sums)
    rng = np.random.default_rng(314159 + length)
    starts = rng.integers(ny, size=(9999, -(-ny//length), 1))
    pos = ((starts+np.arange(length)) % ny).reshape(9999, -1)[:, :ny]
    gains, counts = sums[pos].sum(axis=1).T
    return np.quantile(gains/counts, [0.025, 0.975])


def judge(d, fit, key):
    h = CHANNEL[key]
    coeff = float(fit.loc[fit.term == h, "b"].iloc[0])
    d = d.copy()
    d["gain"] = np.abs(d.actual-d.matched)-np.abs(d.actual-d.candidate)
    d["direct"] = np.abs(d.actual-d.ablation)-np.abs(d.actual-d.candidate)
    err = d.actual-d.candidate
    scores = []
    for model in [*COMPARATORS, "ablation", "candidate"]:
        loss = d.actual-d[model]
        scores.append(dict(variant=key, model=model, n=len(loss),
                           economies=d.unit.nunique(), mae=mae(loss),
                           rmse=np.sqrt(np.mean(loss**2)),
                           bias_forecast_minus_actual=-loss.mean(),
                           gain=mae(loss)-mae(err),
                           gain_pct=100*(1-mae(err)/mae(loss))))
    sc = pd.DataFrame(scores).set_index("model")
    min_delta = sc.loc[COMPARATORS].gain.min()
    pct = sc.loc[COMPARATORS].gain_pct.min()
    first = d.loc[d.target <= 2000, "gain"].mean()
    second = d.loc[d.target >= 2001, "gain"].mean()
    rmse_diff = sc.loc["matched"].rmse-sc.loc["candidate"].rmse
    ok = [coeff*(-1 if key == "B1" else 1) > 0, min_delta >= 0.02,
          pct >= 1., rmse_diff >= 0., first > 0., second > 0.]
    decision = dict(variant=key, coefficient=coeff, min_gain=min_delta,
                    min_pct=pct, rmse_gain_matched=rmse_diff,
                    gain_1995_2000=first, gain_2001_2006=second,
                    **dict(zip(["sign", "absolute", "relative", "rmse",
                                "era1", "era2"], ok)), advance=all(ok))
    g = d.groupby("unit").gain.agg(["sum", "count", "mean"])
    loo = (d.gain.sum()-g["sum"])/(len(d)-g["count"])
    lo3, hi3 = bounds(d, 3)
    lo5, hi5 = bounds(d, 5)
    live = d.exposure != 0
    diag = dict(variant=key, gain=d.gain.mean(),
                year_block3_lo=lo3, year_block3_hi=hi3,
                year_block5_lo=lo5, year_block5_hi=hi5,
                unit_balanced_gain=g["mean"].mean(),
                units_better=int((g["mean"] > 0).sum()),
                unit_count=len(g), omit_min=loo.min(), omit_max=loo.max(),
                active=int(live.sum()), direct_all=d.direct.mean(),
                direct_active=d.loc[live, "direct"].mean(),
                matched_active=d.loc[live, "gain"].mean(),
                matched_inactive=d.loc[~live, "gain"].mean())
    return sc.reset_index(), decision, diag


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, help="PWT110.xlsx (default: fetch in memory)")
    p.add_argument("--out", type=Path, default=ROOT / "results")
    args = p.parse_args()
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    raw = inputs(args.source)
    all_rows = windows(raw)
    train = all_rows[all_rows.target <= 1991].dropna()
    dev = all_rows[all_rows.target >= 1995].dropna().copy()
    assert train.target.max() < dev.origin.min()
    assert len(dev) >= 300 and dev.unit.nunique() >= 30
    assert sorted(dev.target.unique()) == list(range(1995, 2007))
    design = {"matched": BASE, "quadratic": BASE + ["p2", "e2", "pe", "n2"],
              **{k: BASE+[c] for k, c in CHANNEL.items()}}
    fits, ledger, stats, gates, diags = {}, [], [], [], []
    for k, cols in design.items():
        dev[k], fits[k] = estimate(train, dev, k, cols)
    dev["zero"], dev["naive"], dev["trend"], dev["mean"] = 0., dev.p, dev.a, train.actual.mean()
    for k, channel in CHANNEL.items():
        d = dev[["origin", "target", "unit", "actual", *COMPARATORS]].copy()
        d["variant"] = k
        d["candidate"], d["exposure"] = dev[k], dev[channel]
        d["ablation"] = d.candidate-d.exposure*fits[k].b.iloc[-1]
        tab, gate, diag = judge(d, fits[k], k)
        stats.append(tab)
        gates.append(gate)
        diags.append(diag)
        ledger.append(d)
    counts = []
    for nm, mask in [("fit", all_rows.target <= 1991), ("dev", all_rows.target >= 1995)]:
        w = all_rows[mask]
        v = w.dropna()
        counts.append(dict(split=nm, grid=len(w), incomplete=len(w)-len(v),
                           complete=len(v), units=v.unit.nunique(),
                           first_target=v.target.min(), last_target=v.target.max(),
                           **{"missing_"+f:w[f].isna().sum()
                              for f in ["p", "e", "n", "s", "a", "actual"]}))
    results = {"coverage": pd.DataFrame(counts), "regressions": pd.concat(fits.values()),
               "development": pd.concat(ledger), "scores": pd.concat(stats),
               "gates": pd.DataFrame(gates), "diagnostics": pd.DataFrame(diags)}
    for k, tab in results.items():
        tab.to_csv(out / (k+".csv"), index=False, float_format="%.15g")
        if k in {"coverage", "gates", "diagnostics", "scores"}:
            print(tab.to_string(index=False))


if __name__ == "__main__":
    main()
