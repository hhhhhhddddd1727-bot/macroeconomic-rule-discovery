"""Compare aggregate outputs only. No private observation is read or written.

Run after independent R scripts and the primary pipeline, from phase4/.
"""
import csv
import json
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ABS_TOL = 1e-10
MAP = {"primary": "historical", "holdout": "transfer", "contrast": "eurodollar_description"}


def read_rows(name):
    with (BASE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def compare():
    # Keep stochastic and deterministic endpoints separate. Only deterministic
    # numbers use the tolerance. Every deterministic discrepancy above it fails.
    sections, bootstrap, errors = {}, [], []

    def record(group, key, r, python, exact=False):
        summary = sections.setdefault(group, {
            "exact_checks": 0, "numeric_checks": 0, "max_absolute_difference": 0.0,
            "max_field": None,
        })
        if exact:
            summary["exact_checks"] += 1
            good = r == python
        else:
            summary["numeric_checks"] += 1
            delta = abs(float(r)-float(python))
            if delta > summary["max_absolute_difference"]:
                summary.update(max_absolute_difference=delta, max_field=key)
            good = isfinite(delta) and delta <= ABS_TOL
        if not good:
            errors.append({"section": group, "field": key, "R": r, "Python": python})

    main = json.loads((BASE / "results/usmpd_mechanisms.json").read_text())
    replay = read_rows("independent/replay.csv")
    if [row["panel"] for row in replay] != list(MAP):
        raise ValueError("Independent replay is incomplete or has duplicated panels")
    for row in replay:
        group = MAP[row["panel"]]
        py = main[group]
        for key in ("first", "last"):
            record(group, key, row[key], py[key], exact=True)
        for k, value in (("n", py["n"]), ("joined", py["eligible_metadata"])):
            record(group, k, int(row[k]), value, exact=True)
        for key, pre, post in (("unscheduled","same_timestamp","scheduled"),
                               ("clock","flagged","half_hour"),
                               ("incomplete","half_hour","complete")):
            record(group, key, int(row[pre])-int(row[post]), py["exclusions"][key], exact=True)
        pairs = {
            "A": py["A"], "A_rel": py["relative_A"], "sdP42": py["pc_slope_sd"],
            "max_net_share": py["max_abs_product_share"],
            "abs_error_to_zero": py["unmodelled_antisymmetry_needed_bp_sq"]
        }
        for fields, values in (
            ("K22 K24 K42 K44", py["K"][0]+py["K"][1]),
            ("r2 r4", py["corr"]), ("sdS2 sdS4 sdP2 sdP4", py["std"]),
            ("meanS2 meanS4 meanP2 meanP4", py["mean"]),
            ("gap2_frac_exceed gap4_frac_exceed", py["closure_frac_gt_002"]),
            ("gap2_median_abs gap4_median_abs", py["closure_abs_median"]),
            ("gap2_max_abs gap4_max_abs", py["closure_abs_max"]),
            ("loo_min loo_max", py["leave_meeting"]), ("loy_min loy_max", py["leave_year"])
        ):
            pairs.update(zip(fields.split(), values, strict=True))
        if "stmt_slope_sd" in py:
            pairs["sdS42"] = py["stmt_slope_sd"]
        if row["panel"] != "contrast":
            pairs.update(se=py["jackknife_se"], t_lo=py["ref_ci"][0],
                         t_hi=py["ref_ci"][1], p=py["ref_p"])
            for key, flag in (
                ("coverage", int(row["n"]) >= 20), ("closure", row["closure_ok"] == "1"),
                ("deletions", row["deletions_ok"] == "1")
            ):
                record(group, key, flag, py["checks"][key], exact=True)
            # These involve independent Monte Carlo draws, so no equality gate.
            for length in (3, 5):
                r_ci = [float(row[f"b{length}_{suffix}"]) for suffix in ("lo", "hi")]
                py_ci = py["block_ci"][str(length)]
                bootstrap.append({
                    "panel": group, "L": length, "r_seed": 52000+length,
                    "python_seed": 41000+length, "R": r_ci, "Python": py_ci,
                    "absolute_differences": [abs(u-v) for u, v in zip(r_ci, py_ci, strict=True)],
                    "R_includes_zero": r_ci[0] <= 0 <= r_ci[1],
                    "Python_includes_zero": py_ci[0] <= 0 <= py_ci[1],
                    "R_panel_qualifies": row["screen"] == "passes",
                    "Python_panel_qualifies": py["qualifies"]
                })
        for key, val in pairs.items():
            record(group, key, row[key], val)

    sensitivity = json.loads((BASE / "results/error_sensitivity.json").read_text())
    extra = read_rows("independent/sensitivity.csv")
    if [x["panel"] for x in extra] != ["primary","holdout"]:
        raise ValueError("Incomplete auxiliary sensitivity replay")
    for row in extra:
        group = MAP[row["panel"]]
        py = sensitivity[group]
        section = "auxiliary_"+group
        record(section, "n", int(row["n"]), py["n"], exact=True)
        for key in ("A", "combined_SD_bp", "tipping_error_RMS_bp", "challenge_A"):
            record(section, key, row[key], py[key])
        for key, delta in zip(("010","025","050","100"),("0.1","0.25","0.5","1.0"),strict=True):
            record(section, "bound_"+key, row["bound_"+key], py["delta_to_A_bound_bp_sq"][delta])

    samples = dict(zip(("full","since_pc","pre_liftoff","post_liftoff","pre_zlb","between_zlb"),
                       ("Full sample","Since PC","Pre-liftoff","Post-liftoff","Pre-ZLB","Between ZLB"),strict=True))
    sources = {"month": "table1_comparison.csv", "event": "first_pc_sensitivity.csv"}
    rows = read_rows("independent/table1.csv")
    for convention, filename in sources.items():
        section = "table1_"+convention
        source = read_rows("replicate_published/"+filename)
        paper = {(row["sample"], row["statistic"]):row for row in source}
        if len(source) != 26:
            raise ValueError("Incomplete primary table comparison")
        seen = set()
        for row in rows:
            label = (samples[row["sample"]], "corr_STMT_PC" if row["measure"]=="corr" else row["measure"])
            py = paper[label]
            seen.add(label)
            record(section, str(label)+"_n", int(row[convention+"_n"]), int(py["n"]), exact=True)
            record(section, str(label)+"_target",float(row["printed"]),float(py["published"]),exact=True)
            record(section, str(label)+"_computed",row[convention+"_value"],py["replicated"])
        if len(seen) != 26 or len(rows) != 26 or set(paper) != seen:
            raise ValueError("Incomplete or duplicated published-table comparison")
    report = {"absolute_tolerance": ABS_TOL, "deterministic": sections,
              "independent_rng_no_equality_gate": bootstrap,
              "deterministic_failures": errors}
    (HERE / "comparison.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(json.dumps(report, indent=2))
    if errors:
        raise SystemExit("Independent deterministic comparison failed")


if __name__ == "__main__":
    compare()
