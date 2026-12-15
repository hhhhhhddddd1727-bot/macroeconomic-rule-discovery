"""Data-side replay for v0.2.0. No research module imports. See README for inputs."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median
from hashlib import sha256
from math import log, isfinite
import argparse, csv, io, json, re, zipfile
import numpy as np

END = "2026-12-15"
FOUR = ("UNEMPLOY", "CLF16OV", "UEMP15OV", "UEMP27OV")


def read(p):
    return json.loads(p.read_text())


def digest(raw):
    return sha256(raw).hexdigest()


def rows(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def num(v):
    return None if v is None or str(v).strip() in ("", ".", "NA", "NaN", "-") else float(v)


def shift(t, k):
    y, m = divmod(int(t[:4]) * 12 + int(t[5:7]) - 1 + k, 12)
    return "%04d-%02d-01" % (y, m + 1)


def months(a, b):
    while a <= b:
        yield a
        a = shift(a, 1)


def cutoff(t):
    return shift(t, 1)[:8] + "15"


def sat(t):
    d = date.fromisoformat(shift(t, 1)) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - 5) % 7)


def clip(x):
    return max(-log(2), min(log(2), log(x)))


def keyed(p, k):
    out = {}
    for row in rows(p):
        key = row[k]
        assert key not in out
        out[key] = row
    return out


def csv_zip(p):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        return z.read("obs._by_real-time_period.csv")


class Archive:
    """Index every interval first; then perform date joins using inclusive bounds."""

    def __init__(self, p, k):
        raw = csv_zip(p)
        self.book = defaultdict(list)
        n = 0
        r = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
        assert next(r) == ["period_start_date", k, "realtime_start_date", "realtime_end_date"]
        for t, v, l, h in r:
            h = h or "9999-12-31"
            assert date.fromisoformat(l) <= date.fromisoformat(h)
            date.fromisoformat(t)
            assert t <= l
            self.book[t].append((l, h, num(v)))
            n += 1
        gaps = []
        overlaps = []
        empty = []
        for t, events in self.book.items():
            events.sort()
            for x, y in zip(events, events[1:]):
                if x[1] >= y[0]:
                    overlaps.append(t)
                elif (date.fromisoformat(y[0]) - date.fromisoformat(x[1])).days > 1:
                    gaps.append(t)
            if not any(z[2] is not None for z in events):
                empty.append(t)
        self.info = dict(
            series=k,
            zip_sha256=digest(p.read_bytes()),
            csv_sha256=digest(raw),
            intervals=n,
            keys=len(self.book),
            overlaps=len(overlaps),
            gaps=len(gaps),
            no_numeric=len(empty),
        )
        assert not overlaps, (k, overlaps)

    def at(self, t, day):
        return next((v for lo, hi, v in self.book.get(t, ()) if lo <= day <= hi), None)

    def first(self, t):
        return next((l for l, h, v in self.book.get(t, ()) if v is not None), None)


def joint(u, f, t):
    """Search actual interval intersections; not max(first date) by assumption."""
    candidates = []
    for a, b, x in u.book.get(t, ()):
        for c, d, y in f.book.get(t, ()):
            if x is not None and y is not None and max(a, c) <= min(b, d, END):
                candidates.append((max(a, c), 100 * x / y))
    return min(candidates, default=(None, None))


def archive_checks(repo, root):
    refs = keyed(repo / "followup/phase2-data/dictionary.csv", "fred_id")
    info = {}
    snapshots = {}
    for p in sorted((root / "phase2-data/snapshot").glob("*.csv")):
        for t, row in keyed(p, "observation_date").items():
            for k, v in row.items():
                if k != "observation_date":
                    snapshots[k, t] = num(v)
    assert len(refs) == 39, len(refs)
    book = {}
    for k, r in sorted(refs.items()):
        p = root / "phase2-data/periods" / (k + ".zip")
        if not p.exists():
            continue
        a = book[k] = Archive(p, k)
        info[k] = a.info.copy()
        info[k]["hash_match"] = all(a.info[z] == r[z] for z in ("csv_sha256", "zip_sha256"))
        info[k]["count_match"] = (
            len(a.book)
            == (int(r["numeric_months"]) + len(list(filter(None, r["missing_current"].split(",")))))
            and int(r["periods"]) == a.info["intervals"]
        )
        current = [(t, a.at(t, END)) for t in a.book]
        info[k]["fred_compared"] = sum((k, t) in snapshots for t, v in current)
        info[k]["fred_disagree"] = sum(
            (k, t) in snapshots and v != snapshots[k, t] for t, v in current
        )
        info[k]["fred_only_numeric"] = sum(
            s == k and t not in a.book and v is not None for (s, t), v in snapshots.items()
        )
    fields = [
        "keys",
        "intervals",
        "overlaps",
        "gaps",
        "no_numeric",
        "fred_compared",
        "fred_disagree",
        "fred_only_numeric",
        "hash_match",
        "count_match",
    ]
    summary = {j: sum(x[j] for x in info.values()) for j in fields}
    summary.update(series=len(info), series_not_loaded=sorted(set(refs) - set(info)), details=info)
    return book, summary


def duration(repo, book):
    u, f, d, l = [book[k] for k in FOUR]
    summaries = read(repo / "followup/phase2-vintage-d/results.json")
    published = keyed(repo / "followup/phase2/results/vintage_d_forecasts.csv", "origin")
    train = []
    test = []
    dropped = {}
    calendar_errors = []
    score_errors = defaultdict(float)

    def ratio(t, day):
        a, b = u.at(t, day), f.at(t, day)
        if a is not None and b:
            return 100 * a / b

    def feat(t, day):
        r = [ratio(shift(t, -i), day) for i in range(36)]
        z, w = d.at(t, day), l.at(t, day)
        if z is None or w is None or None in r:
            return None
        assert 0 <= w <= z <= u.at(t, day)
        return dict(
            base=r[0],
            mom=r[0] - r[3],
            gap=r[0] - mean(r),
            share15=z / u.at(t, day),
            share27=w / u.at(t, day),
            **{"d" + str(i): r[i] - r[i + 1] for i in range(6)}
        )

    fixed = "2020-01-15"
    for t in months("1996-12-01", "2019-06-01"):
        x = feat(t, fixed)
        y = ratio(shift(t, 6), fixed)
        assert shift(t, 6) < fixed and x is not None and y is not None
        train.append(dict(x, y=y - x["base"]))
    leads = []
    revised = []
    lag_release = []
    timestamps = []
    for t in months("2020-01-01", "2026-05-01"):
        day = cutoff(t)
        z = shift(t, 6)
        x = feat(t, day)
        rday, endrate = joint(u, f, z)
        if not x or not rday or rday <= day:
            issue = []
            if endrate is None:
                issue.append("target missing " + z[:7])
            if rday and rday <= day:
                issue.append("target already available")
            if d.at(t, day) is None or l.at(t, day) is None:
                issue.append("duration unavailable")
            issue += [
                "required rate unavailable " + v[:7]
                for v in (shift(t, -i) for i in range(36))
                if ratio(v, day) is None
            ]
            dropped[t[:7]] = issue
            continue
        y = endrate - x["base"]
        row = published[t]
        assert day < rday <= END
        leads.append((date.fromisoformat(rday) - date.fromisoformat(day)).days)
        lag_release.append(
            (date.fromisoformat(day) - date.fromisoformat(max(book[k].first(t) for k in FOUR))).days
        )
        for k, v in [("cutoff", day), ("target_ref", z), ("target_day", rday)]:
            if row[k] != v:
                calendar_errors.append((t, k))
        # The output column "gap" is a prediction that replaces the raw gap.
        for k, v in dict(x, y=y).items():
            if k != "gap":
                score_errors[k] = max(score_errors[k], abs(v - float(row[k])))
        test.append(dict(x, t=t, y=y))
        revised.append(ratio(z, END) - ratio(t, END) - y)
        timestamps.append((t, day, z, rday))
    designs = {
        "momentum": ["mom"],
        "gap": ["mom", "gap"],
        "AR6": ["d" + str(j) for j in range(6)],
        "D": ["mom", "share15", "share27"],
    }
    for k, feats in designs.items():
        A = lambda rows: np.array([[1] + [r[q] for q in feats] for r in rows])
        b = np.linalg.lstsq(A(train), np.array([r["y"] for r in train]), rcond=None)[0]
        score_errors[k + "_forecast"] = max(
            abs(float(v) - float(published[r["t"]][k])) for r, v in zip(test, A(test) @ b)
        )
    errors = [q["origin"] for q in summaries["test_exclusions"]]
    return dict(
        train=len(train),
        n=len(test),
        planned=len(test) + len(dropped),
        test_2020=sum(r["t"][:4] == "2020" for r in test),
        exclusions=dropped,
        exclusion_set_matches=sorted(dropped) == sorted(errors),
        sample_matches=set(published) == {r["t"] for r in test},
        calendar_errors=calendar_errors,
        latest_scored=timestamps[-1],
        cutoff_to_target_days=[min(leads), max(leads)],
        current_first_archive_to_cutoff_days=[min(lag_release), max(lag_release)],
        abs_errors_vs_forecasts_csv=dict(score_errors),
        targets_changed_by_replacing_both_endpoints_with_latest=sum(
            abs(z) > 1e-10 for z in revised
        ),
        max_abs_change_if_latest_pp=max(map(abs, revised)),
        mean_abs_change_if_latest_pp=mean(map(abs, revised)),
    )


def screens(repo, root, book):
    raw = {}
    checks = {}
    comp = Counter()
    mags = Counter()
    for branch, basename, field, sign in [
        ("phase2", "raw", "series", "source_sha256"),
        ("phase2-duration", "raw", "code", "sha256"),
        ("phase2-flows", "inputs", None, "sha256"),
    ]:
        manifest = read(repo / "followup" / branch / "sources_manifest.json")
        entries = manifest.items() if field is None else [(r[field], r) for r in manifest]
        for name, r in entries:
            p = root / branch / basename / (name + ".csv")
            records = keyed(p, "observation_date")
            check = checks[branch + "/" + name] = {
                "hash_match": digest(p.read_bytes()) == r[sign],
                "months": len(records),
            }
            expected = 150 if name == "flows" else 312
            assert set(records) == set(
                months("2007-01-01", "2019-06-01")
                if expected == 150
                else months("1994-01-01", "2019-12-01")
            )
            for t, row in records.items():
                for s, v in row.items():
                    if s == "observation_date":
                        continue
                    y = float(v)
                    assert y >= 0 and isfinite(y)
                    if (s, t) in raw:
                        assert y == raw[s, t]
                    else:
                        raw[s, t] = y
                        if s in book:
                            assert y == book[s].at(t, END), (s, t)
                            if s in FOUR:
                                z = book[s].at(t, "2020-01-15")
                                if y != z:
                                    comp[s] += 1
                                    mags[s] = max(mags[s], abs(y - z))
    rate = lambda t: 100 * raw["UNEMPLOY", t] / raw["CLF16OV", t]
    diffs = {}
    for q in ("phase2-duration", "phase2-flows"):
        pred = keyed(repo / "followup" / q / "results/predictions.csv", "origin")
        assert set(pred) == set(months("2010-01-01", "2019-06-01"))
        diffs[q] = max(
            abs(rate(shift(t, 6)) - rate(t) - float(row["actual_change"]))
            for t, row in pred.items()
        )
    return dict(
        input_files=checks,
        unique_values=len(raw),
        max_abs_endpoint_error_pp=diffs,
        revised_vs_2020_01_15_values_changed_out_of_312_per_series=dict(comp),
        max_count_revision_thousands=dict(mags),
    )


def discovery_counterfactual(book):
    """Post-hoc sensitivity; fixed historical timing, not an alternative fit on D."""
    u, f, d, l = [book[k] for k in FOUR]
    tests = {}
    for day in ("2020-01-15", END):
        get = lambda s, t: s.at(t, day)
        rate = lambda t: 100 * get(u, t) / get(f, t)

        def row(t):
            v = [rate(shift(t, -k)) for k in range(36)]
            z = shift(t, -3)
            m = v[0] - v[3]
            A = log(get(d, t) / get(u, z))
            G = log(get(l, t) / get(d, z)) - A
            return dict(
                y=rate(shift(t, 6)) - v[0],
                shares=[1, m, get(d, t) / get(u, t), get(l, t) / get(u, t)],
                AR6=[1] + [v[i] - v[i + 1] for i in range(6)],
                drop_G=[1, m, A],
                B=[1, m, A, G],
                momentum_gap=[1, m, v[0] - mean(v)],
                drift=[1],
            )

        tr = [row(t) for t in months("1996-12-01", "2009-06-01")]
        ev = [row(t) for t in months("2010-01-01", "2019-06-01")]
        mat = lambda a, k: np.array([r[k] for r in a])
        tests[day] = {"no_change": float(np.mean(abs(mat(ev, "y"))))}
        for k in tr[0]:
            if k == "y":
                continue
            b = np.linalg.lstsq(mat(tr, k), mat(tr, "y"), rcond=None)[0]
            tests[day][k] = float(np.mean(abs(mat(ev, "y") - mat(ev, k) @ b)))
    if "UEMP15T26" in book:
        for label, a, b, timing in [
            ("train", "1996-12-01", "2019-06-01", lambda t: "2020-01-15"),
            ("evaluation", "2020-01-01", "2025-08-01", cutoff),
        ]:
            errors = []
            for t in months(a, b):
                if t == "2025-04-01":
                    continue
                when = timing(t)
                errors.append(d.at(t, when) - l.at(t, when) - book["UEMP15T26"].at(t, when))
            tests[label + "_residual_minus_published_15_26_thousands"] = dict(
                Counter(map(str, errors))
            )
    return tests


def claims(repo, us, payroll, records=None):
    metrics = repo / "results/metrics"
    public = read(metrics / "vintage_results.json")
    pub_pay = read(metrics / "extensions/payroll_outcome.json")
    histories = {}
    info = {}
    for s, h in pub_pay["source_sha256_uncompressed"].items():
        f = (payroll if s == "PAYEMS" else us / "vintage_input") / (s + "_periods.zip")
        a = histories[s] = Archive(f, s)
        info[s] = a.info.copy()
        info[s]["csv_match"] = a.info["csv_sha256"] == h
        if s != "PAYEMS":
            info[s]["zip_match"] = a.info["zip_sha256"] == public["source_sha256"][s]
    i, c, u, n = [histories[s] for s in ("ICSA", "CCSA", "UNRATE", "PAYEMS")]

    def assemble(t, day):
        times = [(sat(t) - timedelta(weeks=k)).isoformat() for k in range(21)]
        I = [i.at(z, day) for z in times]
        C = [c.at(z, day) for z in times]
        U = [u.at(shift(t, -k), day) for k in range(7)]
        N = [n.at(shift(t, -k), day) for k in range(7)]
        if None in I + C + U + N:
            return None
        x = clip(mean(I[:4]) / mean(I[4:17]))
        cg = clip(mean(C[:4]) / mean(C[4:17]))
        p = clip((sum(C[4:8]) / sum(I[4:8])) / (sum(C[8:]) / sum(I[8:])))
        return dict(
            x=x,
            c=cg,
            p=p,
            xp=x * p,
            m=100 * log(N[3] / N[0]),
            level=N[0],
            u_level=U[0],
            u_m=U[0] - U[3],
            **{"d" + str(k): 100 * log(N[k + 1] / N[k]) for k in range(6)}
        )

    fixed = "2010-04-15"
    train = [
        t
        for t in months("1968-01-01", "2009-09-01")
        if assemble(t, fixed) and u.at(shift(t, 6), fixed) and n.at(shift(t, 6), fixed)
    ]
    eligible = {}
    missing = {}
    for t in months("2010-03-01", "2024-12-01"):
        z = shift(t, 6)
        day = cutoff(t)
        end = cutoff(z)
        r = assemble(t, day)
        if not r:
            missing[t[:7]] = "inputs"
            continue
        unt = u.at(z, end)
        nt = n.at(z, end)
        if not unt or not nt:
            missing[t[:7]] = "outcome"
            continue
        assert day < min(u.first(z), n.first(z)) and max(u.first(z), n.first(z)) <= end
        r.update(
            y=100 * log(r["level"] / nt),
            actual_change=unt - r["u_level"],
            future_level=nt,
            revised_origin_level=n.at(t, end),
            same_vintage_y=100 * log(n.at(t, end) / nt),
        )
        ntrain = len(train) + sum(cutoff(shift(prev, 6)) <= day for prev in eligible)
        r["n_train"] = ntrain
        eligible[t] = r
    # Make sure the common-screen logic did not misclassify an origin useful
    # to one of the two *separate* studies. Check each series on its own.
    single = {}
    for key, series in [("UNRATE", u), ("PAYEMS", n)]:
        exclusions = []
        for t in months("2010-03-01", "2024-12-01"):
            day = cutoff(t)
            target = shift(t, 6)
            wk = [(sat(t) - timedelta(weeks=q)).isoformat() for q in range(21)]
            needed = [i.at(v, day) for v in wk] + [c.at(v, day) for v in wk]
            needed += [series.at(shift(t, -k), day) for k in range(7)]
            needed.append(series.at(target, cutoff(target)))
            if None in needed:
                exclusions.append(t[:7])
        single[key] = exclusions
    result = dict(
        sources=info,
        base_n=len(train),
        available=len(eligible),
        missing=missing,
        separate_exclusions=single,
        exact_exclusions=(
            sorted(missing)
            == sorted(pub_pay["skipped"])
            == sorted(x[0] for x in public["excluded_origins"])
        ),
        first_2013_09={
            k: a.first("2013-09-01") for k, a in histories.items() if k in ("UNRATE", "PAYEMS")
        },
        first_2017_12_30_CCSA=c.first("2017-12-30"),
        first_2017_12_30_CCSA_minus_DOL_Jan_11=c.at("2017-12-30", c.first("2017-12-30")) - 1867000,
    )
    if records:
        vintage = keyed(records / "vintage_predictions.csv", "origin")
        preds = read(payroll.parent / "predictions.json")
        pay = {r["origin"]: r for r in preds}
        assert len(preds) == len(pay) and set(pay) == set(vintage) == {t[:7] for t in eligible}
        assert all(
            vintage[t[:7]]["information_cutoff"] == pay[t[:7]]["origin_vintage"] == cutoff(t)
            and vintage[t[:7]]["target_cutoff"]
            == pay[t[:7]]["outcome_vintage"]
            == cutoff(shift(t, 6))
            for t in eligible
        )
        result["max_abs_vs_saved_calculation"] = {
            k: max(
                abs(float(({**pay[t[:7]], **vintage[t[:7]]})[k]) - r[k])
                for t, r in eligible.items()
            )
            for k in next(iter(eligible.values()))
        }
    return result


def revised(repo, us, records=None):
    m = read(repo / "results/metrics/results.json")
    p = us / "input"
    w = keyed(p / "claims.csv", "observation_date")
    data = {
        s: {t: num(r[s]) for t, r in keyed(p / (s + ".csv"), "observation_date").items()}
        for s in ("HOUST1F", "COMPU1USA", "UNDCON1USA", "UNRATE")
    }
    rate = data["UNRATE"]
    y = {}
    for t in months("2000-01-01", "2024-12-01"):
        dates = [(sat(t) - timedelta(weeks=k)).isoformat() for k in range(21)]
        assert all(float(w[z][s]) > 0 for z in dates for s in ("ICSA", "CCSA"))
        assert all(rate[shift(t, -k)] is not None for k in range(7))
        y[t[:7]] = rate[shift(t, 6)] - rate[t]
    quarterly = {}
    for year in range(1970, 2026):
        for q in range(1, 5):
            tri = ["%04d-%02d-01" % (year, (q - 1) * 3 + i) for i in range(1, 4)]
            S, C = [sum(data[s][t] for t in tri) / 12 for s in ("HOUST1F", "COMPU1USA")]
            U = data["UNDCON1USA"][tri[-1]]
            quarterly[str(year) + "Q" + str(q)] = (C, U, max(U - S, 0))
    qlist = list(quarterly)
    h = {}
    for k, t in enumerate(qlist):
        if "2000Q1" <= t <= "2025Q3":
            assert all(sum(quarterly[o][j] for o in qlist[k - 4 : k]) > 0 for j in (1, 2))
            h[t] = quarterly[qlist[k + 1]][0] - quarterly[t][0]
    result = dict(
        labor_n=len(y),
        housing_n=len(h),
        weekly_file_hash_matches=digest((p / "claims.csv").read_bytes()) == m["claims_csv_sha256"],
        samples_match=(
            len(y) == m["labor_exploratory"]["n"] and len(h) == m["housing_primary"]["n"]
        ),
    )
    if records:
        for label, want in [("labor", y), ("housing", h)]:
            obs = keyed(records / (label + "_predictions.csv"), "forecast_origin")
            assert set(obs) == set(want)
            result[label + "_max_abs_endpoint_delta"] = max(
                abs(want[k] - float(obs[k]["actual_change"])) for k in want
            )
    return result


# FIPS-order state abbreviations, including DC; nine census divisions below.
FIPS = {
    s: "%02d" % i
    for i, s in enumerate(
        "AL AK - AZ AR CA - CO CT DE DC FL GA - HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA - RI SC SD TN TX UT VT VA - WA WV WI WY".split(),
        1,
    )
    if s != "-"
}
DIVISIONS = dict(
    enumerate(
        [
            "CT ME MA NH RI VT",
            "NJ NY PA",
            "IL IN MI OH WI",
            "IA KS MN MO NE ND SD",
            "DE DC FL GA MD NC SC VA WV",
            "AL KY MS TN",
            "AR LA OK TX",
            "AZ CO ID MT NV NM UT WY",
            "AK CA HI OR WA",
        ],
        81,
    )
)


def local_panels(repo, us, records=None):
    p = us / "state_input"
    series = {}
    by = defaultdict(dict)
    stats = Counter()
    zero = Counter()
    for row in rows(p / "ar539.csv"):
        st = row["st"]
        stats["all"] += 1
        if st not in FIPS:
            continue
        stats["including_DC"] += 1
        stats["50_states"] += int(st != "DC")
        d = date.fromisoformat(row["rptdate"])
        ref = date.fromisoformat(row["c2"])
        assert d.weekday() == ref.weekday() == 5 and d - ref == timedelta(weeks=1)
        for name, day, key in [("I", d, "c3"), ("C", ref, "c8")]:
            assert day not in by[st, name]
            by[st, name][day] = float(row[key])
            if float(row[key]) <= 0:
                zero[name] += 1
    assert set(" ".join(DIVISIONS.values()).split()) == set(FIPS)
    ids = {"LASST" + v + "0" * 12 + "3": s for s, v in FIPS.items() if s != "DC"}
    ids.update({"LASRD" + str(k) + "0" * 12 + "3": k for k in DIVISIONS})
    for fname in ("laus_sa.tsv", "laus_division.tsv"):
        with (p / fname).open() as f:
            for r in csv.reader(f, delimiter="\t"):
                key = r[0].strip()
                m = r[2].strip()
                if key not in ids or not re.fullmatch(r"M(0[1-9]|1[0-2])", m):
                    continue
                z = (ids[key], r[1].strip() + "-" + m[1:] + "-01")
                assert z not in series
                series[z] = num(r[3])
    assert len(set(z for z, t in series)) == 59
    for group, names in DIVISIONS.items():
        for side in ("I", "C"):
            members = [by[n, side] for n in names.split()]
            for d in set.intersection(*(set(m) for m in members)):
                by[group, side][d] = sum(m[d] for m in members)
    result = {
        "weekly_rows": dict(stats),
        "nonpositive_51": dict(zero),
        "LAUS_rate_keys": len(series),
        "sha256": {
            fname: digest((p / fname).read_bytes())
            for fname in ("ar539.csv", "laus_sa.tsv", "laus_division.tsv")
        },
    }
    for geo, groups, held in [
        ("state", set(FIPS) - {"DC"}, set("AL CA CO IL MA MI NC NY TX WA".split())),
        ("division", set(DIVISIONS), {81, 83, 88}),
    ]:
        pub = read(repo / "results/metrics" / (geo + "_results.json"))
        save = {}
        if records:
            for r in rows(records / (geo + "_feature_panel.csv")):
                key = (r[geo], r["month"])
                assert key not in save
                save[key] = r
        types = Counter()
        maxerr = 0.0
        invalid = Counter()
        mismatch = 0
        miss = []
        added = []
        for g in sorted(groups):
            for t in months("1988-01-01", "2024-12-01"):
                status = (
                    "train"
                    if t <= "2014-06-01" and g not in held
                    else ("test" if t >= "2015-01-01" and g in held else "other")
                )
                day = sat(t)
                I = by[g, "I"]
                C = by[g, "C"]

                def avg(source, lag):
                    cells = [source.get(day - timedelta(weeks=lag + j), 0) for j in range(4)]
                    return mean(cells) if min(cells) > 0 else None

                z = [avg(arr, b) for arr in (I, C) for b in (0, 4, 52, 56)]
                rates = [series.get((g, shift(t, j))) for j in (0, -3, 6)]
                if None in z + rates:
                    invalid[status] += 1
                    if (str(g), t[:7]) in save:
                        added.append((g, t[:7]))
                    continue
                i, ip, ib, ipb, c, cp, cb, cpb = z
                x = clip(i / ib)
                v = clip((cp / ip) / (cpb / ipb))
                fields = dict(
                    i=x,
                    p=v,
                    ip=x * v,
                    c=clip(c / cb),
                    mom=rates[0] - rates[1],
                    y=rates[2] - rates[0],
                )
                types[status] += 1
                if records:
                    orig = save.get((str(g), t[:7]))
                    if not orig:
                        miss.append((g, t[:7]))
                        continue
                    err = max(abs(y - float(orig[k])) for k, y in fields.items())
                    maxerr = max(maxerr, err)
                    mismatch += int(err > 1e-10)
        result[geo] = dict(
            n=dict(types),
            incomplete=dict(invalid),
            count_matches=all(types[z] == pub["primary"]["n_" + z] for z in ("train", "test")),
        )
        if records:
            result[geo].update(
                max_abs_field_error=maxerr,
                rows_mismatched=mismatch,
                only_in_saved=added,
                only_in_audit=miss,
            )
    return result


def hold(iso):
    return int(digest(iso.upper().encode()), 16) % 5 == 0


def wdi(repo, cache, record=None):
    pub = read(repo / "results/metrics/extensions/reserve_cover.json")
    src = read(repo / "src/extensions/alt/sources.json")
    obs = {}
    byset = {}
    matches = {}
    for field in ("account", "cover"):
        p = cache / (field + ".zip")
        matches[field] = digest(p.read_bytes()) == src[field]["archive_sha256"]
        with zipfile.ZipFile(p) as zipf:

            def table(prefix):
                (name,) = [x for x in zipf.namelist() if x.startswith(prefix)]
                return zipf.read(name).decode("utf-8-sig")

            meta = csv.DictReader(io.StringIO(table("Metadata_Country_")))
            byset[field] = {
                r["Country Code"]
                for r in meta
                if r["Region"].strip() and r["Region"] != "Aggregates"
            }
            sheet = table("API_")
            start = sheet.index('"Country Name"')
            for r in csv.DictReader(io.StringIO(sheet[start:])):
                iso = r["Country Code"]
                if iso not in byset[field]:
                    continue
                assert r["Indicator Code"] == src[field]["series"]
                for y in range(1970, 2025):
                    key = (field, iso, y)
                    assert key not in obs
                    obs[key] = num(r[str(y)])
    assert byset["account"] == byset["cover"]
    countries = byset["account"]
    panel = {}
    train = set()
    excluded = Counter()
    eligible = 0
    test_by_country = Counter()
    withheld = set()
    for iso in sorted(countries):
        for t in range(1975, 2024):
            history = [obs.get(("account", iso, j)) for j in range(t - 5, t + 2)]
            cover = obs.get(("cover", iso, t))
            if None in history:
                excluded["incomplete_account_window"] += 1
                continue
            if cover is None or cover < 0:
                excluded["cover_missing_or_negative_after_history_check"] += 1
                continue
            eligible += 1
            h = hold(iso)
            if t < 2004:
                if h:
                    excluded["reserved_pretest"] += 1
                else:
                    train.add((iso, t))
                continue
            acc = history[-2]
            deficit = max(-acc, 0)
            short = max(1 - cover / 3, 0)
            panel[iso, t] = dict(
                change=history[-1] - acc,
                gap=median(history[:5]) - acc,
                deficit=deficit,
                shortfall=short,
                squeeze=deficit * short,
                lag_change=acc - history[-3],
                log_cover=log(1 + cover),
                account=acc,
                cover=cover,
                target_year=t + 1,
            )
            test_by_country[iso] += 1
            if h:
                withheld.add(iso)
    assert not ({q[0] for q in train} & withheld)
    result = dict(
        source_hash_matches=matches,
        source_economies=len(countries),
        possible=len(countries) * 49,
        eligible=eligible,
        exclusions=dict(excluded),
        train=len(train),
        fit_economies=len({q[0] for q in train}),
        test=len(panel),
        test_economies=len(test_by_country),
        all_20_years=sum(n == 20 for n in test_by_country.values()),
        country_holdout=len(withheld),
        country_holdout_rows=sum(test_by_country[i] for i in withheld),
        holdout_codes_match=sorted(withheld) == sorted(pub["held_out_iso3"]),
        sizes_match=(
            len(panel) == pub["scores"]["all"]["n"]
            and len(train) == pub["training"]["n"]
            and eligible == pub["counts"]["eligible_rows"]
        ),
    )
    if record:
        result["max_abs_field_error"] = compare_panel(
            panel, record / "alt/predictions.csv", "year", "withheld"
        )
    return result


ISO2 = "AR AT AU BE BR CA CH CL CN CO CZ DE DK ES FI FR GB GR HK HU ID IE IL IN IT JP KR LU MX MY NL NO NZ PL PT RU SA SE SG TH TR US ZA".split()
ISO3 = "ARG AUT AUS BEL BRA CAN CHE CHL CHN COL CZE DEU DNK ESP FIN FRA GBR GRC HKG HUN IDN IRL ISR IND ITA JPN KOR LUX MEX MYS NLD NOR NZL POL PRT RUS SAU SWE SGP THA TUR USA ZAF".split()


def credit(repo, cache, record=None):
    refs = read(repo / "src/extensions/data/checks.json")["raw"]
    matches = {}
    pub = read(repo / "results/metrics/extensions/debt_service_growth.json")
    country = dict(zip(ISO2, ISO3))
    assert len(country) == len(set(country.values())) == 43
    obs = defaultdict(dict)
    for path in [
        "imf_sources/NGDP_RPCH.json",
        "intl_sources/BIS_GAP.zip",
        "intl_sources/BIS_DSR.zip",
    ]:
        p = cache / Path(path).name
        matches[p.name] = digest(p.read_bytes()) == refs[path]["sha256"]
        if p.name.endswith(".json"):
            gdp = read(p)["values"]["NGDP_RPCH"]
            for s in ISO3:
                for yr, v in gdp[s].items():
                    if 1980 <= int(yr) <= 2024:
                        obs[s, int(yr)]["g"] = num(v)
            continue
        isgap = p.name == "BIS_GAP.zip"
        with zipfile.ZipFile(p) as z:
            (f,) = z.namelist()
            for r in csv.DictReader(io.StringIO(z.read(f).decode("utf-8-sig"))):
                d = {k.partition(":")[0]: v.partition(":")[0] for k, v in r.items()}
                if d["FREQ"] != "Q" or not d["TIME_PERIOD"].endswith("-Q4"):
                    continue
                iso = d["BORROWERS_CTY"]
                year = int(d["TIME_PERIOD"][:4])
                if iso == "XM" or not 1980 <= year <= 2024:
                    continue
                assert iso in country
                if isgap and (d["TC_BORROWERS"], d["TC_LENDERS"], d["CG_DTYPE"]) != ("P", "A", "C"):
                    continue
                if not isgap and d["DSR_BORROWERS"] != "P":
                    continue
                assert d["OBS_STATUS"] == "A" and d["OBS_CONF"] == "F"
                zkey = "gap" if isgap else "dsr"
                bucket = obs[country[iso], year]
                assert zkey not in bucket
                bucket[zkey] = num(d["OBS_VALUE"])
    tr = set()
    pa = {}
    withheld = set()
    test_by_country = Counter()
    missing = Counter()
    for iso in ISO3:
        for t in range(1985, 2024):
            g = [obs[iso, k].get("g") for k in range(t - 5, t + 2)]
            v = [obs[iso, k].get("dsr") for k in range(t - 5, t + 1)]
            b = obs[iso, t].get("gap")
            if None in g + v + [b]:
                missing["incomplete_GDP_DSR_or_gap"] += 1
                continue
            if t < 2010:
                if hold(iso):
                    missing["reserved_pretest"] += 1
                else:
                    tr.add((iso, t))
                continue
            stress = v[-1] - median(v[:-1])
            pa[iso, t] = dict(
                g=g[-2],
                gprev=g[-3],
                predtrend=median(g[:5]),
                stress=stress,
                b0=b,
                credit=max(0, b),
                burden=max(0, stress),
                product=max(0, stress) * max(0, b),
                outcome=g[-1],
                target_year=t + 1,
            )
            test_by_country[iso] += 1
            if hold(iso):
                withheld.add(iso)
    assert not ({q[0] for q in tr} & withheld)
    result = dict(
        source_hash_matches=matches,
        scope="43 economies in BIS gap series; possible origins 1985-2023",
        possible=len(ISO3) * 39,
        exclusions=dict(missing),
        train=len(tr),
        fit_economies=len({q[0] for q in tr}),
        test=len(pa),
        test_economies=len(test_by_country),
        all_14_years=sum(n == 14 for n in test_by_country.values()),
        country_holdout=len(withheld),
        country_holdout_rows=sum(test_by_country[i] for i in withheld),
        holdout_codes_match=sorted(withheld) == sorted(pub["holdout_iso3"]),
        sizes_match=(len(pa) == pub["all"]["n"] and len(tr) == pub["training_n"]),
    )
    if record:
        result["max_abs_field_error"] = compare_panel(
            pa, record / "credit/predictions.csv", "origin", "held"
        )
    return result


def compare_panel(rebuilt, file, year, flag):
    seen = set()
    worst = 0
    for row in rows(file):
        key = row["iso3"], int(row[year])
        assert key not in seen
        assert hold(key[0]) == (row[flag].lower() == "true")
        seen.add(key)
        worst = max(worst, max(abs(float(row[k]) - v) for k, v in rebuilt[key].items()))
    assert seen == set(rebuilt)
    return worst


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True, help="v0.2.0 repository root")
    p.add_argument("--live", type=Path, help="private cache written by refresh.py")
    p.add_argument(
        "--phase2",
        type=Path,
        help="parent of phase2-data, phase2, phase2-duration and phase2-flows",
    )
    p.add_argument("--us", type=Path, help="data/raw directory populated by the study collector")
    p.add_argument("--payroll", type=Path, help="directory containing PAYEMS_periods.zip")
    p.add_argument(
        "--tables",
        type=Path,
        help="optional calculated feature and prediction tables from the first US study, not raw data",
    )
    p.add_argument(
        "--aux",
        type=Path,
        help="optional directory containing alt/predictions.csv and credit/predictions.csv",
    )
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    repo = a.repo
    live = a.live
    if not __debug__:
        raise RuntimeError(
            "Do not use -O: this program uses assertions to reject malformed inputs."
        )
    if not any([live, a.us, a.phase2]):
        p.error("Supply at least one data source.")
    result = {"snapshot_cutoff": END, "target_commit": "ba8fc4830d88b2b956edf9c77605ab93212e6db0"}
    book = None
    if a.phase2:
        book, result["archive"] = archive_checks(repo, a.phase2)
        if set(FOUR) - set(book):
            raise ValueError("Missing one of the four D series")
        result["discovery_sources"] = screens(repo, a.phase2, book)
    if live:
        result["WDI"] = wdi(repo, live, a.aux)
        result["IMF_BIS"] = credit(repo, live, a.aux)
        livebook = {k: Archive(live / (k + ".zip"), k) for k in FOUR}
        pins = read(repo / "followup/phase2-vintage-d/results.json")["sources"]
        match = {k: livebook[k].info["csv_sha256"] == pins[k]["csv_sha256"] for k in FOUR}
        result["fresh_D_member_matches"] = match
        if all(match.values()):
            result["fresh_D"] = duration(repo, livebook)
            if not book:
                book = livebook
        else:
            result["fresh_D"] = "Not scored as exact replay: one or more CSV hashes differ."
    if book:
        if a.phase2:
            result["archived_D"] = duration(repo, book)
        result["screening_sensitivity"] = discovery_counterfactual(book)
    if a.us:
        result["revised_US"] = revised(repo, a.us, a.tables)
        result["geographic_US"] = local_panels(repo, a.us, a.tables)
        if a.payroll:
            result["vintage_US"] = claims(repo, a.us, a.payroll, a.tables)
    a.out.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print("Recorded:", ", ".join(result))


if __name__ == "__main__":
    main()
