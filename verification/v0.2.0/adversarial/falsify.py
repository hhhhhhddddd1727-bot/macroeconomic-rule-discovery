"""Post-publication claim checks. Read released material via git show, not HEAD.
No author estimation code imported. See separate replay_probes.py for packaging tests.
Prints only summaries, not row data. For options use --help; requires numpy & pandas.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

PIN = "ba8fc4830d88b2b956edf9c77605ab93212e6db0"
CP = "Signed pressure interaction"
ADD = "Additive distinct windows"
PERSIST = "No change"
HASH = {}
COMPARISONS = []


def gitblob(repo, rel):
    return subprocess.check_output(["git", "-C", str(repo), "show", PIN + ":" + rel])


def blob(rel):
    b = gitblob(args.repo, rel)
    HASH[rel] = hashlib.sha256(b).hexdigest()
    return b


def published(rel):
    return json.loads(blob(rel))


def csv(rel):
    return pd.read_csv(io.BytesIO(blob(rel)), float_precision="round_trip")


def retained(path, label):
    b = path.read_bytes()
    HASH[label] = hashlib.sha256(b).hexdigest()
    if path.suffix == ".json":
        return pd.DataFrame(json.loads(b))
    return pd.read_csv(io.BytesIO(b), float_precision="round_trip")


def check(condition, what):
    if not condition:
        raise ValueError(what)


def compare(name, actual, expected):
    a, b = np.asarray(actual), np.asarray(expected)
    check(a.shape == b.shape, name + ": dimensions")
    gap = float(np.abs(a - b).max())
    check(gap < 1e-9, name + ": max discrepancy " + str(gap))
    COMPARISONS.append((name, int(a.size), gap))
    return gap


def evaluate(rows, expected, y, n, key):
    check(len(rows) == n and not rows.duplicated(key).any(), "row count or uniqueness")
    names = list(expected)
    err = rows[names].sub(rows[y], axis=0)
    check(np.isfinite(err.values).all(), "nonfinite residual")
    mae = err.abs().mean()
    rmse = (err.pow(2).mean()) ** 0.5
    discrepancy = {}
    for kind, vals in [("mae", mae), ("rmse", rmse)]:
        discrepancy[kind] = compare(y + " " + kind, vals, [expected[k][kind] for k in names])
    return err.abs(), dict(n=len(rows), mae=mae.to_dict(), rmse=rmse.to_dict(),
                           max_abs_discrepancy=discrepancy)


def removal(d, width):
    """Mean loss differential after every nonwrapping deletion in observed-row order."""
    kept = (d.sum() - d.rolling(width).sum().dropna()) / (len(d) - width)
    return dict(number=len(kept), advantage=int((kept > 0).sum()),
                worst=kept.min(), best=kept.max())


def us(path):
    a = published("results/metrics/results.json")
    v = published("results/metrics/vintage_results.json")
    h = retained(path / "housing_predictions.csv", "H1/housing_predictions.csv")
    l = retained(path / "labor_predictions.csv", "H2/labor_predictions.csv")
    z = retained(path / "vintage_predictions.csv", "H3/vintage_predictions.csv")
    he, housing = evaluate(h, a["housing_primary"]["models"], "actual_change", 103, "forecast_origin")
    le, labor = evaluate(l, a["labor_exploratory"]["models"], "actual_change", 300, "forecast_origin")
    ve, vintage = evaluate(z, v["metrics"], "actual_change", 175, "origin")
    check(h.forecast_origin.tolist() == pd.period_range("2000Q1", "2025Q3", freq="Q").astype(str).tolist(), "housing period")
    check(l.forecast_origin.tolist() == pd.period_range("2000-01", "2024-12", freq="M").astype(str).tolist(), "labor period")
    excluded = {x[0] for x in v["excluded_origins"]}
    check(z.origin.tolist() == [str(t) for t in pd.period_range("2010-03", "2024-12", freq="M") if str(t) not in excluded], "vintage periods")
    for col, lag in [("information_cutoff", 1), ("target_cutoff", 7)]:
        check(z[col].tolist() == [str(pd.Period(t, "M") + lag) + "-15" for t in z.origin], col)
    check(all(t.n_train == 501 + (z.target_cutoff <= t.information_cutoff).sum()
              for t in z.itertuples()), "vintage rolling training sizes")
    housing["wins_matched"] = int((he["Total pipeline"] > he["Mature pipeline"]).sum())
    labor["wins_matched"] = int((le[ADD] > le[CP]).sum())
    labor["matched_gain_pct"] = 100 * (1 - le[CP].mean() / le[ADD].mean())
    labor["pre_through_2019_08_gain"] = (le[ADD] - le[CP])[l.forecast_origin <= "2019-08"].mean()
    diff = ve[ADD] - ve[CP]
    offsets = z.origin.str[-2:].astype(int) % 6
    vintage.update(
        gain_by_calendar_month_mod_6=diff.groupby(offsets).mean().to_dict(),
        wins_matched=int((diff > 0).sum()), sum_matched_gain=diff.sum(),
        min_matched_gain=[z.origin[diff.idxmin()], diff.min()],
        max_matched_gain=[z.origin[diff.idxmax()], diff.max()],
        matched_leave_one_out=removal(diff, 1),
        gain_vs_no_change_after_2021=(ve[PERSIST] - ve[CP])[z.origin >= "2022"].mean(),
        same_origins_revised_mae=le[l.forecast_origin.isin(z.origin)][[CP, ADD, PERSIST]].mean().to_dict(),
        missing=sorted(excluded))
    out = {"H1": housing, "H2": labor, "H3": vintage}
    for loc, tag, candidate, control, count in [
            ("state", "H4", "Claims-pressure interaction", "Persistence", 1200),
            ("division", "H5", "Claims-pressure", PERSIST, 360)]:
        f = retained(path / (loc + "_heldout_forecasts.csv"), tag + "/" + loc + "_heldout_forecasts.csv")
        p = published("results/metrics/" + loc + "_results.json")["primary"]
        err, obj = evaluate(f, p["metrics"], "y", count, [loc, "month"])
        compare(tag + ": product", f.i * f.p, f.ip)
        check(set(f[loc]) == set(p.get("states_test", p.get("held"))), "geographic holdouts")
        check((f.groupby(loc).size() == 120).all(), "holdout calendar length")
        if loc == "state":
            beta = p["coefs"]
            coefs = [beta[t] for t in ("a", "b_m", "c_x", "d_p", "e_xp")]
        else:
            coefs = [p["beta"][t] for t in ("intercept", "mom", "i", "p", "ip")]
        fitted = np.column_stack([np.ones(len(f)), f[["mom", "i", "p", "ip"]]]) @ coefs
        obj["formula_max_abs_discrepancy"] = compare(tag + ": forecast", fitted, f[candidate])
        obj["locations"] = f[loc].nunique()
        obj["location_wins"] = {k: int(((err[k] - err[candidate]).groupby(f[loc]).mean() > 0).sum())
                                for k in ("Matched additive", control)}
        obj["matched_gain"] = (err["Matched additive"] - err[candidate]).mean()
        out[tag] = obj
    return out


def payroll(path):
    f = retained(path / "predictions.json", "H6/predictions.json")
    pub = published("results/metrics/extensions/payroll_outcome.json")
    p = pub["fixed"]
    expected = {"fixed_" + k: {q: p[q][k] for q in ("mae", "rmse")} for k in p["mae"]}
    e, out = evaluate(f, expected, "y", 175, "origin")
    b = pub["fixed_payroll_coefs"]["pressure"]
    fit = b["intercept"] + sum(f[c] * b[c] for c in ("m", "x", "p", "xp"))
    out["formula_max_abs_discrepancy"] = compare("H6: formula", fit, f.fixed_pressure)
    out["outcome_max_abs_discrepancy"] = compare("H6: log change", 100 * np.log(f.level / f.future_level), f.y)
    diff = e.fixed_additive - e.fixed_pressure
    out["matched_gain"] = diff.mean()
    out["monthly_offsets_gain"] = diff.groupby(f.origin.str[-2:].astype(int) % 6).mean().to_dict()
    out["gain_vs_drift"] = (e.fixed_drift - e.fixed_pressure).mean()
    return out


def panel(path, tag):
    """Check interaction support, held-out data and a post-hoc fixed-slope deletion."""
    f = retained(path / "predictions.csv", tag + "/predictions.csv")
    if tag == "H7":
        p = published("results/metrics/extensions/reserve_cover.json")
        all_scores = p["scores"]["all"]
        expected = {k: {q: all_scores[q][k] for q in ("mae", "rmse")} for k in all_scores["mae"]}
        c, b, x, flag, y = "candidate", "additive", "squeeze", "withheld", "change"
        coef = p["coefficients"][c]
        compare(tag + ": product", (-f.account).clip(lower=0) * (1 - f.cover / 3).clip(lower=0), f[x])
        n = 3100
    else:
        p = published("results/metrics/extensions/debt_service_growth.json")
        expected = p["all"]["metrics"]
        c, b, x, flag, y = "Debt-service interaction", "Matched additive", "product", "held", "outcome"
        coef = p["models"][c]
        compare(tag + ": product", f.b0.clip(lower=0) * f.stress.clip(lower=0), f[x])
        n = 448
    check(all((int(hashlib.sha256(k.encode()).hexdigest(), 16) % 5 == 0) == held
              for k, held in zip(f.iso3, f[flag])), tag + " geographic hash")
    e, out = evaluate(f, expected, y, n, ["iso3", "target_year"])
    fit = coef["intercept"] + sum(f[k] * v for k, v in coef.items() if k != "intercept")
    out["formula_max_abs_discrepancy"] = compare(tag + ": formula", fit, f[c])
    out["economies"] = f.iso3.nunique()
    out["product_coef"] = coef[x]
    gain = e[b] - e[c]
    active = f[x] > 0
    out["net_gain_share_on_zeros"] = gain[~active].sum() / gain.sum()
    out["matched_gain_pct"] = 100 * gain.mean() / e[b].mean()
    out["sum_matched_gain"] = gain.sum()
    altered = (f[y] - (f[c] - coef[x] * f[x])).abs()
    for label, mask in [("zero", ~active), ("positive", active), ("reserved", f[flag]),
                        ("positive_reserved", active & f[flag])]:
        out[label] = dict(n=int(mask.sum()), economies=f.iso3[mask].nunique(), mae=e[mask].mean().to_dict(),
                          sum_matched_gain=gain[mask].sum(), matched_gain=gain[mask].mean(),
                          zero_term_no_refit_mae=altered[mask].mean())
    return out


def development_a(path):
    # Separate implementation: fixed FRED source files, QR by direct linear solve.
    series = []
    for item in published("followup/phase2/sources_manifest.json"):
        k = item["series"]
        frame = retained(path / (k + ".csv"), "A/" + k + ".csv")
        check(HASH["A/" + k + ".csv"] == item["source_sha256"], "A source hash: " + k)
        series.append(frame.set_index("observation_date")[k])
    d = pd.concat(series, axis=1)
    check(d.index.tolist() == pd.date_range("1994-01", "2019-12", freq="MS").strftime("%Y-%m-%d").tolist(), "A calendar")
    u = 100 * d.UNEMPLOY / d.CLF16OV
    v = 100 * d.LNS13023653 / d.CLF16OV
    x = pd.DataFrame({"const": 1.0, "gap": u - u.rolling(36).mean(), "mom": u.diff(3),
                      "temp_mom": v.diff(3), "y": u.shift(-6) - u}).dropna()
    train, test = x.loc[:"2009-06-01"], x.loc["2010-01-01":].copy()
    check((len(train), len(test)) == (151, 114), "A samples")
    p = published("followup/phase2/results/us_discovery.json")
    test["no_change"], test["drift"] = 0.0, train.y.mean()
    for k, cols in [("aggregate", ["const", "gap", "mom"]), ("composition", ["const", "gap", "mom", "temp_mom"])]:
        q, r = np.linalg.qr(train[cols])
        b = np.linalg.solve(r, q.T @ train.y.to_numpy())
        compare("A " + k, b, [p["coefficients"][k][v]["coef"] for v in cols])
        test[k] = test[cols] @ b
    err, out = evaluate(test.reset_index(), p["metrics"], "y", 114, "observation_date")
    out.update(temp_coef=b[-1], relative_gain_percent=100 * (1 - err.composition.mean() / err["aggregate"].mean()))
    return out


def development_bc():
    u = csv("followup/phase2-duration/results/predictions.csv")
    f = csv("followup/phase2-flows/results/predictions.csv")
    p = published("followup/phase2-duration/results/scores.json")
    q = published("followup/phase2-flows/results/results.json")["scores"]
    expected = {k: {"mae": q["MAE_pp"][k], "rmse": q["RMSE_pp"][k]} for k in q["MAE_pp"]}
    be, b = evaluate(u, p["scores"], "actual_change", 114, "origin")
    ce, c = evaluate(f, expected, "actual_change", 114, "origin")
    check(u.origin.tolist() == f.origin.tolist() == pd.date_range(
        "2010-01", "2019-06", freq="MS").strftime("%Y-%m-%d").tolist(), "development date support")
    compare("B/C shared outcomes", u.actual_change, f.actual_change)
    compare("B/C AR6 consistency", u.direct_AR6, f.AR6)
    compare("B/C aggregate consistency", u.aggregate_gap, f.detrended_momentum)
    b["relative_gain_percent"] = 100 * (1 - be.duration_gap.mean() / be.drop_G.mean())
    b["D_vs_AR6_excluding_2013_gain"] = (be.direct_AR6 - be.current_duration_shares)[~u.origin.str.startswith("2013")].mean()
    m = csv("followup/phase2-flows/results/matrices.csv")
    check(m.origin.equals(f.origin), "C matrix order")
    for k, states in [("EU", "EU"), ("EUN", "EUN"), ("EUN_mix36", "EUN")]:
        vals = m[[k + "_" + i + j for i in states for j in states]].to_numpy().reshape((-1, len(states), len(states)))
        check((vals >= 0).all(), "negative transition")
        compare(k + ": row sums", vals.sum(axis=2), np.ones((len(m), len(states))))
        if k == "EU":
            initial = np.column_stack([1 - f.origin_u / 100, f.origin_u / 100])
            implied = np.einsum("ni,nij->nj", initial, np.linalg.matrix_power(vals, 6))
            c["EU_power_max_abs_discrepancy"] = compare("C EU composition", 100 * implied[:, 1] - f.origin_u, f.EU)
    c["EU_forecast_below_actual"] = int((f.EU < f.actual_change).sum())
    c["EU_bias_actual_minus_forecast"] = (f.actual_change - f.EU).mean()
    # Exploratory intercept correction, at t using only errors for origins <= t-6.
    err = f[["EU", "EUN", "AR6", "no_change"]].sub(f.actual_change, axis=0)
    corrected = (err - err.shift(6).expanding(min_periods=12).median()).dropna()
    c["posthoc_lagged_bias"] = dict(n=len(corrected), first=f.origin.loc[corrected.index[0]],
                                    original_mae=err.loc[corrected.index].abs().mean().to_dict(),
                                    adjusted_mae=corrected.abs().mean().to_dict())
    return {"B": b, "C": c}


def vintage_d():
    x = csv("followup/phase2/results/vintage_d_forecasts.csv")
    p = published("followup/phase2-vintage-d/results.json")
    lookup = {"momentum_gap": "gap", "direct_AR6": "AR6"}
    expected = {lookup.get(k, k): v for k, v in p["metrics_pp"]["all"].items()}
    e, out = evaluate(x, expected, "y", 67, "origin")
    exclusions = {v["origin"] for v in p["test_exclusions"]}
    check(x.origin.tolist() == [str(dt.date()) for dt in pd.date_range("2020-01", "2026-05", freq="MS")
                                if dt.strftime("%Y-%m") not in exclusions], "D common support")
    origin = pd.to_datetime(x.origin)
    check(((origin + pd.DateOffset(months=6)) == pd.to_datetime(x.target_ref)).all(), "D target month")
    check(((origin + pd.DateOffset(months=1, days=14)) == pd.to_datetime(x.cutoff)).all(), "D cutoff")
    check((x.target_day > x.cutoff).all() and max(x.target_day) <= "2026-12-15", "D future release")
    compare("D momentum", x.mom, x.d0 + x.d1 + x.d2)
    b = p["coefficients"]["D"]
    model = b["intercept"] + b["m"] * x.mom + b["d_share"] * x.share15 + b["l_share"] * x.share27
    rounded = -0.02529 + 0.93301 * x.mom + 2.54617 * x.share15 - 4.10527 * x.share27
    out["formula_max_abs_discrepancy"] = compare("D formula", model, x.D)
    out["printed_equation_max_rounding"] = (rounded - x.D).abs().max()
    out["mae_by_calendar_year"] = e.groupby(origin.dt.year).mean().to_dict(orient="index")
    out["origin_wins_D"] = e.gt(e.D, axis=0).sum().to_dict()
    out["median_abs_error"] = e.median().to_dict()
    key = "no_change"
    delta = e[key] - e.D
    out["leave_windows"] = {m: {k: removal(e[k] - e.D, m) for k in e if k != "D"} for m in [1, 3, 6, 12]}
    mask = origin.dt.year >= 2022
    out["from_2022"] = dict(n=int(mask.sum()), mae=e[mask].mean().to_dict(),
                            sum_D_gain_vs_flat=delta[mask].sum())
    shock = x.origin.between("2020-04-01", "2020-06-01")
    out["crisis"] = dict(net_D_loss_full=-delta.sum(), net_D_loss_Apr_Jun_2020=-delta[shock].sum(),
                         mae_excluding_Apr_Jun_2020=e[~shock].mean().to_dict(),
                         april_2020_abs_error=e.D.iloc[3])
    out["full_required"] = {}
    # Use published upper confidence limit, not a second bootstrap, for gate arithmetic.
    for k in ("no_change", "momentum", "momentum_gap", "direct_AR6"):
        col = lookup.get(k, k)
        gain = (e[col] - e.D).mean()
        rel = 100 * gain / e[col].mean()
        compare("D relative gains: " + k, rel, p["paired"][k]["relative_mae_reduction_pct"])
        tests = [gain >= 0.02, rel >= 5, p["paired"][k]["ci95_12_observed_rows"][1] < 0,
                 out["rmse"]["D"] <= out["rmse"][col], (e.D - e[col])[origin.dt.year > 2020].mean() <= 0]
        out["full_required"][k] = dict(gain=gain, relative_pct=rel, individual_gates=list(map(bool, tests)), passed=all(tests))
    out["passed"] = all(r["passed"] for r in out["full_required"].values())
    check(out["passed"] == p["acceptance_passed"], "D gates")
    return out


def public_consistency():
    """Aggregate checks that work without the separately retained source files."""
    w = published("results/metrics/extensions/reserve_cover.json")["scores"]
    keys = list(w["all"]["mae"])
    for group in ["iso3", "target_year", "region"]:
        tab = csv("results/tables/by_" + group + ".csv")
        check(tab.n.sum() == 3100, "WDI grouped counts")
        compare("WDI group pooling " + group,
                [np.average(tab["mae_" + v], weights=tab.n) for v in keys],
                [w["all"]["mae"][v] for v in keys])
    def cumulative(section):
        z = w[section]
        return z["n"] * (z["mae"]["additive"] - z["mae"]["candidate"])
    wdi_fraction = cumulative("nonbinding_diagnostic") / cumulative("all")
    compare("WDI weighted gain", (cumulative("nonbinding_diagnostic") + cumulative("binding_diagnostic")) / 3100,
            cumulative("all") / 3100)
    sp = csv("results/tables/specification_tests.csv").sort_values("p")
    check(len(sp) == 6, "Holm family")
    adjusted = np.minimum(1., np.maximum.accumulate(sp.p.to_numpy() * np.arange(6, 0, -1)))
    compare("Holm correction on reported p values", adjusted, sp.p_holm_six)
    unit = csv("results/tables/stationarity.csv").query("sample == 'initial'")
    vif = csv("results/tables/collinearity.csv").query("sample == 'initial'")
    vif = vif[vif.model.isin([CP, "Mature pipeline"])]
    est = csv("results/tables/estimates.csv")
    rows = est[(est["sample"] == "initial") &
               (((est.model == CP) & (est.term == "ip") & (est.bandwidth == 12)) |
                ((est.model == "Mature pipeline") & (est.term == "mature_gap") & (est.bandwidth == 4)))]
    check(len(rows) == 2, "displayed coefficients")
    calc = [math.erfc(abs(r.coef / r.se) / math.sqrt(2)) for r in rows.itertuples()]
    compare("Normal-reference p values", calc, rows.p_two_sided)
    # Counterexample is algebraic, not an observation.
    h = math.log(2)
    clip = lambda x: min(h, max(-h, x))
    initial, continued = 2*h, h/2
    cap_defect = clip(initial) + clip(continued - initial) - clip(continued)
    return dict(wdi_net_gain_fraction_when_term_zero=wdi_fraction,
                holm_rejections=[r.series + " " + r.check for r in sp.itertuples() if r.p_holm_six < .05],
                initial_adf_rejections=int(unit.adf_reject_5pct.sum()),
                initial_kpss_rejections=int(unit.kpss_reject_5pct.sum()), initial_tests_per_method=len(unit),
                max_candidate_vif=vif.groupby("series").VIF.max().to_dict(),
                normal_p_values=dict(zip(rows.series, calc)), algebraic_clipping_counterexample=cap_defect)


def main():
    global args
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ["repo", "us", "payroll", "alt", "credit", "a-raw"]:
        parser.add_argument("--" + k, type=Path, required=(k == "repo"), help="See README for required layout")
    args = parser.parse_args()
    diagnostics = public_consistency()
    stages = development_bc()
    stages["D"] = vintage_d()
    if args.a_raw:
        stages["A"] = development_a(args.a_raw)
    if args.us:
        stages.update(us(args.us))
    if args.payroll:
        stages["H6"] = payroll(args.payroll)
    if args.alt:
        stages["H7"] = panel(args.alt, "H7")
    if args.credit:
        stages["H8"] = panel(args.credit, "H8")
    content = dict(pin=PIN, versions=dict(python=sys.version.split()[0], pandas=pd.__version__, numpy=np.__version__),
                   sources_sha256=HASH, stages=stages, public_consistency=diagnostics,
                   comparison_count=sum(n for _, n, _ in COMPARISONS),
                   max_comparison_error=max(v for _, _, v in COMPARISONS),
                   comparison_log=COMPARISONS)
    print(json.dumps(content, indent=2, sort_keys=True, allow_nan=False, default=lambda v:v.item()))


if __name__ == "__main__":
    main()
