"""Independent loss and coefficient diagnostics for the frozen v0.2.0 study.

No code from the study is imported. The core run uses tracked forecasts.
Optional inputs expand coverage to all studies. No raw rows are written.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import platform
import subprocess
from zipfile import ZipFile

import numpy as np
import pandas as pd
import scipy
from scipy.stats import norm, chi2

PIN = "ba8fc4830d88b2b956edf9c77605ab93212e6db0"
SEED = 1352026
Z = norm.ppf(.975)
RIVALS = ["no_change", "momentum", "momentum_gap", "direct_AR6"]
D_DIR = "followup/phase2-vintage-d/"
P = argparse.ArgumentParser(description=__doc__)
P.add_argument("--repo", required=True, type=Path, help="Git clone containing the pinned commit")
P.add_argument("--out", type=Path, required=True, help="Output directory")
for arg in ("alfred", "revised", "us", "payroll", "wdi", "credit"):
    P.add_argument("--" + arg, type=Path)
cfg = P.parse_args()
cfg.out.mkdir(parents=True, exist_ok=True)
manifest = dict(pin=PIN, inputs={}, versions=dict(python=platform.python_version(),
                numpy=np.__version__, pandas=pd.__version__, scipy=scipy.__version__),
                discrepancies_max_abs={})


def need(ok, context):
    if not ok:
        raise ValueError(context)


def check(x, y, group):
    err = np.max(np.abs(np.asarray(x) - np.asarray(y)))
    errlist = manifest["discrepancies_max_abs"]
    errlist[group] = max(float(err), errlist.get(group, 0.))
    need(err < 1e-8, f"{group} absolute difference {err} at or above 1e-8")


def load(name, folder=None, prefix=""):
    if folder is None:
        raw = subprocess.check_output(["git", "-C", str(cfg.repo), "show", PIN + ":" + name])
        label = "pinned/" + name
    else:
        raw = (folder / name).read_bytes()
        label = "supplemental/" + prefix + name
    manifest["inputs"][label] = sha256(raw).hexdigest()
    if name.endswith(".json"):
        return json.loads(raw)
    return pd.read_csv(BytesIO(raw), dtype={"iso3": str}, keep_default_na=False,
                       float_precision="round_trip")


def save(name, rows):
    pd.DataFrame(rows).to_csv(cfg.out / (name + ".csv"), index=False, float_format="%.12g")


def write(name, data):
    def py(val):
        if isinstance(val, np.ndarray):
            return val.tolist()
        return val.item()
    txt = json.dumps(data, indent=2, allow_nan=False, default=py)
    (cfg.out / (name + ".json")).write_text(txt + "\n", encoding="utf-8")


def months(ts):
    return pd.PeriodIndex(ts, freq="M").asi8


def kernel(t, lags):
    # Distances in calendar periods, not row numbers. A gap contributes no score.
    return np.maximum(0, 1 - abs(t[:, None] - t[None, :]) / (lags + 1))


def ols(X, y, t, lags):
    # Reduced QR, with sandwich built from influence rows, no df rescaling.
    q, r = np.linalg.qr(X, mode="reduced")
    beta = np.linalg.solve(r, q.T @ y)
    residual = y - X @ beta
    influence = np.linalg.solve(r, q.T) * residual[None, :]
    V = influence @ kernel(t, lags) @ influence.T
    return beta, residual, V


def wald(beta, V, start):
    b = beta[start:]
    stat = b @ np.linalg.solve(V[start:, start:], b)
    return dict(chi2=stat, df=len(b), p=chi2.sf(stat, len(b)))


def holm(p):
    p = np.array(p)
    ix = p.argsort()
    return np.minimum(1., np.maximum.accumulate(p[ix] * np.arange(len(p), 0, -1)))[ix.argsort()]


def losses(x, t, lag):
    d = np.asarray(x)
    n = len(t)
    m = d.mean()
    se = np.sqrt((d-m) @ kernel(t, lag) @ (d-m)) / n
    return dict(n=n, diff=m, lag=lag, hac_se=se, low=m-Z*se, high=m+Z*se,
                p_two=2*norm.sf(abs(m)/se))


def circular_index(n, b, draws=5000, seed=SEED):
    start = np.random.default_rng(seed).integers(n, size=(draws, (n+b-1)//b))
    return ((start[:, :, None] + np.arange(b)).reshape(draws, -1)[:, :n]) % n


def compare(frame, target, model, rival):
    x = np.asarray(frame[target] - frame[model])
    z = np.asarray(frame[target] - frame[rival])
    cx, cz = np.abs(x).mean(), np.abs(z).mean()
    return dict(n=len(x), candidate=model, rival=rival, mae_candidate=cx, mae_rival=cz,
                diff=cx-cz, gain_pct=100*(1-cx/cz), rmse_candidate=np.mean(x*x)**.5,
                rmse_rival=np.mean(z*z)**.5, win_fraction=np.mean(abs(x) < abs(z)))


# Part 1: D's held-out forecasts. Use the forecast, not the feature, in column gap.
D = load("followup/phase2/results/vintage_d_forecasts.csv").rename(
    columns={"gap": "momentum_gap", "AR6": "direct_AR6"})
ref = load(D_DIR + "results.json")
dcols = ["D", *RIVALS, "drift"]
t = months(D.origin)
year = pd.to_datetime(D.origin).dt.year.to_numpy()
need(len(t) == ref["n"]["all"] == 67 and np.all(np.diff(t) > 0), "D coverage")
need(np.all(months(D.target_ref) == t+6) and (D.target_day > D.cutoff).all(), "D calendar")
need(set(range(months(["2020-01"])[0], months(["2026-05"])[0]+1)) - set(t)
     == set(months([s["origin"] for s in ref["test_exclusions"]])), "D omitted origins")
errors = D[dcols].rsub(D.y, axis=0)
metric_rows = []
windows = {"all": year > 0, "2020": year == 2020, "2021_onward": year >= 2021,
           "2022_onward": year >= 2022, "2023_onward": year >= 2023}
for yr in np.unique(year):
    windows[str(yr)] = year == yr
    windows["omit_" + str(yr)] = year != yr
for k in range(6):
    windows[f"month_mod6_{k}"] = t % 6 == k
for win, mask in windows.items():
    for model in dcols:
        e = errors[model].to_numpy()[mask]
        met = dict(mae=abs(e).mean(), rmse=np.mean(e**2)**.5, mean_actual_minus_forecast=e.mean())
        if win in ref["metrics_pp"]:
            for key, value in met.items():
                check(value, ref["metrics_pp"][win][model][key], "D_period_metrics_54")
        metric_rows.append(dict(window=win, model=model, n=len(e), **met,
                                medae=np.median(abs(e)), maxae=abs(e).max()))
save("d_periods", metric_rows)
abs_errors = errors.abs()
diffs = abs_errors[RIVALS + ["drift"]].rsub(abs_errors.D, axis=0)
boot_rows, gates, hac_rows, influence, acf_rows = [], {}, [], [], []
for b in (1, 3, 6, 9, 12, 18, 24):
    ix = circular_index(len(t), b)
    for name in diffs:
        d = diffs[name].to_numpy()
        sample = d[ix].mean(axis=1)
        lo, hi = np.quantile(sample, [.025, .975])
        rl, rh = np.quantile(sample, [.00625, .99375]) if name != "drift" else ("", "")
        # Basic percentile reflection as a diagnostic of asymmetry, not the paper's interval.
        boot_rows.append(dict(model=name, block=b, diff=d.mean(), percentile_low=lo,
                              percentile_high=hi, basic_low=2*d.mean()-hi, basic_high=2*d.mean()-lo,
                              bonf_low=rl, bonf_high=rh))
        if b == 12:
            result = compare(D, "y", "D", name)
            recorded = ref["paired"][name]
            check([lo, hi], recorded["ci95_12_observed_rows"], "D_percentile_endpoints_10")
            check([result["diff"], result["gain_pct"]],
                  [recorded["mae_D_minus_control"], recorded["relative_mae_reduction_pct"]],
                  "D_mae_diffs_and_relative_gain_10")
            if name in RIVALS:
                tests = dict(mae_abs_at_least_0_02=bool(d.mean() <= -.02),
                             mae_rel_at_least_5pct=bool(result["gain_pct"] >= 5),
                             ci_upper_below_zero=bool(hi < 0),
                             rmse_not_worse=bool(result["rmse_candidate"] <= result["rmse_rival"]),
                             mae_2021_onward_not_worse=bool(d[year >= 2021].mean() <= 0))
                old = {k.replace(".", "_"): v for k, v in ref["required_criteria"][name].items()}
                need(tests == old, "gate mismatch " + name)
                gates[name] = dict(**result, criteria=tests, passed=all(tests.values()))
passed = len(t) >= 55 and all(z["passed"] for z in gates.values())
need(passed == ref["acceptance_passed"], "global decision mismatch")
write("d_gates", dict(coverage=len(t), minimum=55, comparisons=gates, accepted=passed))
save("d_bootstrap", boot_rows)
for lag in (0, 5, 6, 11, 12, 18):
    rows = [dict(rival=name, **losses(diffs[name], t, lag)) for name in RIVALS]
    for row, adj in zip(rows, holm([row["p_two"] for row in rows])):
        row["holm4"] = adj
    hac_rows.extend(rows)
save("d_hac", hac_rows)
for name in RIVALS:
    d = diffs[name].to_numpy()
    mx = np.argmax(abs(d))
    loo = (d.sum()-d)/(len(d)-1)
    influence.append(dict(rival=name, max_abs_diff_origin=D.origin.iloc[mx],
                          max_abs_diff_signed=d[mx], loo_min=loo.min(), loo_max=loo.max(),
                          omit_2020=d[year>2020].mean(), pct_2020_rival_sse=100*(
                              (errors[name][year == 2020]**2).sum()/(errors[name]**2).sum())))
    for k in (1, 3, 5, 6, 11, 12):
        i, j = np.where(t[:, None] - t[None, :] == k)
        acf_rows.append(dict(rival=name, calendar_lag=k, pairs=len(i),
                             pair_corr=np.corrcoef(d[i], d[j])[0, 1]))
save("d_influence", influence)
save("d_loss_dependence", acf_rows)
manifest["D_pct_2020_sse"] = 100*(errors.D[year == 2020]**2).sum()/(errors.D**2).sum()
manifest["D_pct_2020_abs_error"] = 100*abs_errors.D[year == 2020].sum()/abs_errors.D.sum()
i = np.argmax(abs_errors.D.to_numpy())
manifest["D_worst_origin"] = dict(origin=D.origin.iloc[i], target=D.target_ref.iloc[i],
                                   momentum=D.mom.iloc[i], forecast=D.D.iloc[i],
                                   actual=D.y.iloc[i], abs_error=abs_errors.D.iloc[i])
# Enumerate all 6^6 equal-probability origin-year draws (2025 partial).
# No wrap or crossing of years; preserves within-year gaps, not dependence
# across a year boundary. It is not a new hypothesis test.
lengths = np.array([sum(year == v) for v in np.unique(year)])
all_draws = np.indices((len(lengths),)*len(lengths)).reshape(len(lengths), -1)
yearly = []
for name in RIVALS:
    d = diffs[name].to_numpy()
    sums = np.array([d[year == v].sum() for v in np.unique(year)])
    stats = sums[all_draws].sum(0) / lengths[all_draws].sum(0)
    lo, hi = np.quantile(stats, [.025, .975])
    yearly.append(dict(rival=name, draws=len(stats), low=lo, high=hi, mean=stats.mean()))
save("d_year_resampling", yearly)

# All alternative choices below are after-the-fact. Include simple, untuned combinations.
benchmarks = []
for name in dcols + ["half_D", "half_momentum", "half_direct_AR6"]:
    d = D.copy()
    if name.startswith("half_"):
        d[name] = d[name[5:]]/2  # half weight on no change
    if name != "D":
        for win in ("all", "2020", "2021_onward", "2022_onward"):
            benchmarks.append(dict(window=win, **compare(d.loc[windows[win]], "y", "D", name)))
save("d_alternative_comparisons", benchmarks)

# Part 2: reconstruct the D estimation sample from the four archived ZIPs, if present.
if cfg.alfred:
    snapshot = {}
    for symbol, meta in ref["sources"].items():
        with ZipFile(cfg.alfred / (symbol + ".zip")) as z:
            blob = z.read("obs._by_real-time_period.csv")
        key = sha256(blob).hexdigest()
        need(key == meta["csv_sha256"], "unmatched ALFRED member: " + symbol)
        manifest["inputs"]["ALFRED/" + symbol + ".csv"] = key
        raw = pd.read_csv(BytesIO(blob), dtype=str, keep_default_na=False)
        active = (raw.realtime_start_date <= "2020-01-15") & (
            (raw.realtime_end_date >= "2020-01-15") | (raw.realtime_end_date == ""))
        series = raw.loc[active].set_index("period_start_date")[symbol]
        series.index = pd.PeriodIndex(series.index, freq="M")
        need(series.index.is_unique, "multiple versions active at training cutoff")
        snapshot[symbol] = series.reindex(pd.period_range("1994-01", "2019-12", freq="M")).astype(float)
    S = pd.DataFrame(snapshot)
    u = 100*S.UNEMPLOY/S.CLF16OV
    X0 = pd.DataFrame(dict(constant=1., m=u.diff(3), d_share=S.UEMP15OV/S.UNEMPLOY,
                           l_share=S.UEMP27OV/S.UNEMPLOY, y=u.shift(-6)-u)).loc["1996-12":"2019-06"]
    need(len(X0) == 271 and np.isfinite(X0).all().all(), "training sample")
    c = X0.index.asi8
    y = X0.pop("y").to_numpy()
    X = X0.to_numpy()
    published = load(D_DIR + "training_inference.json")["estimates"]
    r = np.corrcoef(X[:, 1:].T)
    diag = dict(n=len(X), correlation_nested_shares=r[1, 2],
                vif=dict(zip(X0.columns[1:], np.linalg.inv(r).diagonal())),
                train_momentum_range=[X[:, 1].min(), X[:, 1].max()],
                test_momentum_range=[D.mom.min(), D.mom.max()],
                n_test_momentum_outside=int(((D.mom < X[:, 1].min()) |
                                             (D.mom > X[:, 1].max())).sum()))
    train_stats, diagnostics = [], []
    for lag in (0, 5, 6, 12, 18):
        beta, resid, V = ols(X, y, c, lag)
        # Rewriting nested shares as disjoint 15-26 and 27+ gives b_long = b15+b27.
        for i, label in enumerate([*X0.columns, "b15_plus_b27"]):
            vec = np.eye(4)[i] if i < 4 else np.array([0., 0., 1., 1.])
            b, se = vec @ beta, (vec @ V @ vec)**.5
            p = 2*norm.sf(abs(b/se))
            train_stats.append(dict(lag=lag, term=label, estimate=b, se=se,
                                    low=b-Z*se, high=b+Z*se, p_two=p))
            if lag == 6 and i < 4:
                z = published[label]
                check([b, se, p, b-Z*se, b+Z*se],
                      [z["coef"], z["hac6_se"], z["p_normal"], *z["ci95"]],
                      "D_coefs_HAC6_p_and_CI_20")
        if lag not in (6, 12):
            continue
        diagnostics.append(dict(lag=lag, test="duration_pair", **wald(beta, V, 2)))
        fitted = X @ beta
        for testname, xx, yy, start in [
            ("squared_residual_on_predictors", X, resid**2, 1),
            ("RESET_fitted_powers", np.c_[X, fitted**2, fitted**3], y, 4),
        ]:
            b2, _, v2 = ols(xx, yy, c, lag)
            diagnostics.append(dict(lag=lag, test=testname, **wald(b2, v2, start)))
        for cut in ("2008-01", "2010-01"):
            # Omit any pre-split origin whose endpoint would cross the breakpoint.
            split = months([cut])[0]
            keep = (c+6 < split) | (c >= split)
            XX = np.c_[X, X * (c >= split)[:, None]][keep]
            b2, _, v2 = ols(XX, y[keep], c[keep], lag)
            diagnostics.append(dict(lag=lag, test="all_coefficients_shift_" + cut, **wald(b2, v2, 4)))
    for row, padj in zip(diagnostics, holm([a["p"] for a in diagnostics])):
        row["holm10"] = padj
    htest = np.c_[np.ones(len(D)), D.mom, D.share15, D.share27]
    check(htest @ beta, D.D, "D_fixed_predictions_67")
    train_lev = (X @ np.linalg.inv(X.T@X) * X).sum(axis=1)
    test_lev = (htest @ np.linalg.inv(X.T@X) * htest).sum(axis=1)
    diag.update(residual_corr_lag1=np.corrcoef(resid[1:], resid[:-1])[0, 1],
                max_train_leverage=max(train_lev), max_test_leverage=max(test_lev),
                max_test_leverage_origin=D.origin.iloc[test_lev.argmax()],
                test_leverage_above_training_max=int((test_lev > max(train_lev)).sum()))
    write("training_support", diag)
    save("training_coefficients", train_stats)
    save("training_diagnostics", diagnostics)

# Part 3: common revised development sample. Include selected comparator D's
# development performance, not a second independent validation.
B = load("followup/phase2-duration/results/predictions.csv")
C = load("followup/phase2-flows/results/predictions.csv")
need(len(B) == 114 and B.origin.equals(C.origin), "B/C common origins")
for a, b in (("actual_change", "actual_change"), ("direct_AR6", "AR6"), ("aggregate_gap", "detrended_momentum")):
    check(B[a], C[b], "development_common_targets_controls")
dev = []
dev_cases = [("B", B, "duration_gap", ["drop_G", "direct_AR6", "current_duration_shares", "no_change"]),
             ("C", C, "EUN", ["EU", "EUN_mix36", "AR6", "detrended_momentum", "no_change"]),
             ("D_dev", B, "current_duration_shares", ["direct_AR6", "drop_G", "no_change"])]
b_ref = load("followup/phase2-duration/results/scores.json")
c_ref = load("followup/phase2-flows/results/results.json")
if cfg.revised:
    raw = {}
    for r in load("followup/phase2/sources_manifest.json"):
        s = r["series"]
        raw[s] = load(s + ".csv", cfg.revised).set_index("observation_date")[s]
        need(manifest["inputs"]["supplemental/" + s + ".csv"] == r["source_sha256"], s + " mismatch")
    stock = pd.DataFrame(raw)
    need(np.array_equal(months(stock.index), pd.period_range("1994-01", "2019-12", freq="M").asi8),
         "A calendar")
    u, v = 100*stock.UNEMPLOY/stock.CLF16OV, 100*stock.LNS13023653/stock.CLF16OV
    dat = pd.DataFrame(dict(const=1., gap=u-u.rolling(36).mean(), m=u.diff(3),
                           temp=v.diff(3), y=u.shift(-6)-u)).dropna()
    train = dat.loc[:"2009-06-01"]
    val = dat.loc["2010-01-01":]
    need((len(train), len(val)) == (151, 114), "A sample counts")
    A = pd.DataFrame(dict(origin=val.index, actual_change=val.y.to_numpy(), no_change=0.))
    a_ref = load("followup/phase2/results/us_discovery.json")
    for name, k in (("aggregate", 3), ("composition", 4)):
        b, _, V = ols(train.iloc[:, :k].to_numpy(), train.y.to_numpy(), months(train.index), 6)
        A[name] = val.iloc[:, :k].to_numpy() @ b
        if k == 4:
            tr = a_ref["coefficients"][name]["temp_mom"]
            check([b[-1], V[-1, -1]**.5], [tr["coef"], tr["se"]], "A_temp_HAC6")
    check(A.actual_change, B.actual_change, "development_common_targets_controls")
    dev_cases.insert(0, ("A", A, "composition", ["aggregate", "no_change"]))
for case, data, model, rivals in dev_cases:
    for name in rivals:
        row = dict(case=case, **compare(data, "actual_change", model, name))
        delta = abs(data.actual_change-data[model])-abs(data.actual_change-data[name])
        lo, hi = np.quantile(delta.to_numpy()[circular_index(len(data), 12)].mean(1), [.025, .975])
        row.update(cbb_low=lo, cbb_high=hi, **losses(delta, months(data.origin), 6))
        if case == "A":
            check([lo, hi], a_ref["paired"][name]["block_ci95"], "A_block_endpoints")
        elif case == "B":
            check([lo, hi], b_ref["paired"][name]["circular_12_ci95"], "B_block_endpoints")
        elif case == "C":
            check([lo, hi], c_ref["paired"][name]["block12_CI95_pp"], "C_block_endpoints")
        dev.append(row)
if cfg.revised:
    for row, adj in zip(dev, holm([r["p_two"] for r in dev])):
        row["holm14"] = adj
save("development", dev)

# Part 4: phase-one sensitivity from archived forecast rows (not original observations).
# Positive difference = worse than the comparator throughout, reversing the paper's
# "gain" convention. For panels, keep every location together within a period.
M = "results/metrics/"
cases, us_rows = [], []
if cfg.us:
    national = load(M + "results.json")
    labor = "Signed pressure interaction"
    additive = "Additive distinct windows"
    housing = load("housing_predictions.csv", cfg.us)
    labor_rev = load("labor_predictions.csv", cfg.us)
    labor_rt = load("vintage_predictions.csv", cfg.us)
    state = load("state_heldout_forecasts.csv", cfg.us)
    division = load("division_heldout_forecasts.csv", cfg.us)
    cases.extend([
        ("H1", housing, "forecast_origin", "actual_change", "Mature pipeline",
         ["Total pipeline", "AR + starts", "Persistence"], national["housing_primary"]["models"]),
        ("H2", labor_rev, "forecast_origin", "actual_change", labor,
         [additive, "No change"], national["labor_exploratory"]["models"]),
        ("H3", labor_rt, "origin", "actual_change", labor,
         [additive, "No change"], load(M + "vintage_results.json")["metrics"]),
        ("H4", state, "month", "y", "Claims-pressure interaction",
         ["Matched additive", "Persistence"], load(M + "state_results.json")["primary"]["metrics"]),
        ("H5", division, "month", "y", "Claims-pressure", ["Matched additive", "No change"],
         load(M + "division_results.json")["primary"]["metrics"])])
if cfg.payroll:
    pay = pd.DataFrame(load("predictions.json", cfg.payroll))
    h6 = load(M + "extensions/payroll_outcome.json")["fixed"]
    scores = {"fixed_" + name: dict(mae=h6["mae"][name], rmse=h6["rmse"][name]) for name in h6["mae"]}
    cases.append(("H6", pay, "origin", "y", "fixed_pressure", ["fixed_additive", "fixed_drift"], scores))
for exp, data, key, y, model, rivals, metrics in cases:
    for m in [model, *rivals]:
        e = np.asarray(data[y]-data[m])
        check([np.mean(abs(e)), np.mean(e*e)**.5], [metrics[m]["mae"], metrics[m]["rmse"]],
              exp + "_MAE_RMSE")
    for k, name in enumerate(rivals):
        diff = abs(data[y]-data[model])-abs(data[y]-data[name])
        grp = diff.groupby(data[key])
        need(grp.size().nunique() == 1, "unbalanced US " + exp)
        avg = grp.mean()
        period = pd.PeriodIndex(avg.index, freq=("Q" if exp == "H1" else "M"))
        row = dict(case=exp, original_rows=len(diff), primary_contrast=k==0,
                   **compare(data, y, model, name))
        row.update(losses(avg, period.asi8, 4 if exp == "H1" else 6))
        for label, mask in [("through_2019", period.year<=2019), ("2020_2021", (period.year>=2020)
                             & (period.year<=2021)), ("from_2022", period.year>=2022)]:
            row["diff_"+label] = avg.to_numpy()[mask].mean()
        us_rows.append(row)
if us_rows:
    primary = [r for r in us_rows if r["primary_contrast"]]
    if len(primary) == 6:
        for row, p in zip(primary, holm([r["p_two"] for r in primary])):
            row["holm6"] = p
    save("phase1_us", us_rows)


def panel(case, folder, target, model, rivals, held, filename):
    d = load("predictions.csv", folder, case + "/")
    need(not d.duplicated(["iso3", "target_year"]).any(), "duplicate cell")
    info = load(M + "extensions/" + filename + ".json")
    panels = []
    for k, name in enumerate(rivals):
        base = compare(d, target, model, name)
        for m, key in [(model, "candidate"), (name, "rival")]:
            for loss in ("mae", "rmse"):
                published = (info["scores"]["all"][loss][m] if case == "H7"
                             else info["all"]["metrics"][m][loss])
                check(base[loss+"_"+key], published, case+"_MAE_RMSE")
        delta = abs(d[target]-d[model])-abs(d[target]-d[name])
        panel_diff = d.assign(delta=delta).pivot(index="iso3", columns="target_year",
                                               values="delta").sort_index(axis=1)
        nc, nt = panel_diff.shape
        need(np.all(np.diff(panel_diff.columns) == 1), "noncontiguous years")
        counts = panel_diff.notna().to_numpy(float)
        sums = panel_diff.fillna(0).to_numpy()
        sum_c, n_c = sums.sum(1), counts.sum(1)
        sum_t, n_t = sums.sum(0), counts.sum(0)
        loo_c = (sums.sum()-sum_c)/(counts.sum()-n_c)
        loo_t = (sums.sum()-sum_t)/(counts.sum()-n_t)
        row = dict(study=case, countries=nc, years=nt, **base,
                   held_n=d[held].sum(), held_diff=delta[d[held]].mean(),
                   equal_country_diff=np.mean(sum_c/n_c), loo_country_min=min(loo_c),
                   loo_country_max=max(loo_c), loo_year_min=min(loo_t), loo_year_max=max(loo_t))
        if k == 0:
            # Cross one draw of whole countries with one synchronized circular
            # time-block draw; keep the observed-cell denominator random.
            seed = 61215
            rng = np.random.default_rng(seed)
            n_draws = 10000
            country_weights = rng.multinomial(nc, np.ones(nc)/nc, size=n_draws)
            transformed = country_weights @ sums
            wt = country_weights @ counts
            for b in (1, 3, 5):
                cols = circular_index(nt, b, n_draws, seed+1)
                num = np.take_along_axis(transformed, cols, axis=1).sum(1)
                den = np.take_along_axis(wt, cols, axis=1).sum(1)
                need((den > 0).all(), "empty crossed draw")
                lo, hi = np.quantile(num/den, [.025, .975])
                row[f"crossed_b{b}_lo"], row[f"crossed_b{b}_hi"] = lo, hi
        panels.append(row)
    return panels


panel_rows = []
if cfg.wdi:
    panel_rows += panel("H7", cfg.wdi, "change", "candidate", ["additive", "dynamic", "no_change"],
                        "withheld", "reserve_cover")
if cfg.credit:
    panel_rows += panel("H8", cfg.credit, "outcome", "Debt-service interaction",
                        ["Matched additive", "Signed dynamics", "No change in growth", "Country trend"],
                        "held", "debt_service_growth")
if panel_rows:
    save("phase1_panels", panel_rows)
write("execution", manifest)
print(json.dumps(manifest["discrepancies_max_abs"], indent=2))
print("Recomputed D acceptance:", passed)
