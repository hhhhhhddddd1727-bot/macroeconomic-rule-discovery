"""Independently check ALFRED first-numeric dates/values against BLS releases.

Usage: python check_bls.py --periods PATH_TO_39_ZIPS --cache PRIVATE_DIRECTORY
Only hashes, release dates, and discrepancies are emitted, never source files.
"""

from pathlib import Path
from datetime import date, datetime
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from urllib.request import urlopen
import argparse, csv, io, json, re, time, zipfile

BLS = "https://www.bls.gov"
INDEX = "/bls/news-release/empsit.htm"
FIELDS = {
    "CLF16OV": ("a01.r.2.1", "Civilian labor force"),
    "UNEMPLOY": ("a01.r.2.1.3", "Unemployed"),
    "UEMP15OV": ("a09.r.4", "15 weeks and over"),
    "UEMP27OV": ("a09.r.4.2", "27 weeks and over"),
}


def page(url, cache):
    save = cache / url.rsplit("/", 1)[-1]
    if not save.exists():
        time.sleep(1)
        with urlopen(BLS + url, timeout=40) as r:
            b = r.read()
        if b"Employment Situation" not in b:
            raise ValueError("unexpected BLS page")
        save.write_bytes(b)
    return save.read_bytes()


def calendar(raw):
    d = {}
    for row in raw.decode().splitlines():
        label = re.search(r"([A-Z][a-z]+ [12]\d{3}) Employment Situation", row)
        file = re.search(
            r'href="(?:https://www.bls.gov)?(/news.release/(?:archives|history)/empsit_(\d{6}(?:\d{2})?)\.(?:htm|txt|pdf))"',
            row,
        )
        if not label or not file:
            continue
        ref = datetime.strptime(label[1], "%B %Y").date().isoformat()
        pub = (
            datetime.strptime(file[2], "%m%d%Y" if len(file[2]) == 8 else "%m%d%y")
            .date()
            .isoformat()
        )
        if "1996-12-01" <= ref <= "2026-11-01":
            d[ref] = (pub, file[1])
    # Two archived *file names* postdate publication. Use the BLS historical
    # release-date table (reference month columns June 1997 and December 1999).
    for t, publication in {"1997-06-01": "1997-07-03", "1999-12-01": "2000-01-07"}.items():
        if t in d:
            d[t] = (publication, d[t][1])
    return dict(sorted(d.items()))


def first(zdir, name):
    res = {}
    with zipfile.ZipFile(zdir / (name + ".zip")) as z:
        raw = z.read("obs._by_real-time_period.csv").decode("utf-8-sig")
        for row in csv.DictReader(io.StringIO(raw)):
            t = row["period_start_date"]
            v = row[name]
            start = row["realtime_start_date"]
            if v in ("", "."):
                continue
            if t not in res or start < res[t][0]:
                res[t] = (start, float(v))
    return res


def values(raw):
    s = raw.decode("utf-8", errors="replace")
    out = {}
    for k, (selector, label) in FIELDS.items():
        stub = "cps_empsit_" + selector
        row = s.split('id="' + stub + '">')[1].split("</tr>")[0]
        if label not in row:
            raise ValueError("row label " + k)
        # Only the last seasonally adjusted observation in each row. Verify
        # header design: column 10, group 1.5 = SA. These are counts, not rates.
        col = stub.split(".r.")[0]
        if not re.search('id="' + re.escape(col) + r'\.h\.1\.5"[^>]*>Seasonally adjusted', s, re.I):
            raise ValueError("SA header: " + k)
        td = re.search(
            '<td headers="'
            + re.escape(stub + " " + col + ".h.1.5 " + col + ".h.2.10")
            + r'">(.+?)</td>',
            row,
        )
        out[k] = int(re.sub("<.*?>", "", td[1]).strip().replace(",", ""))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--periods", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("bls_checks.json"))
    p.add_argument("--workers", type=int, default=3)
    a = p.parse_args()
    a.cache.mkdir(exist_ok=True, parents=True)
    raw = page(INDEX, a.cache)
    cal = calendar(raw)
    A = {k: first(a.periods, k) for k in FIELDS}
    comp = {}
    for k, book in A.items():
        paired = [t for t in cal if t in book]
        bad = [
            dict(ref=t, bls=cal[t][0], archive=book[t][0])
            for t in paired
            if cal[t][0] != book[t][0]
        ]
        comp[k] = dict(
            comparable=len(paired), mismatches=bad, no_numeric=[t for t in cal if t not in book]
        )
    d = [t for t in cal if "2020-01-01" <= t <= "2026-02-01"]

    def check(t):
        pub, url = cal[t]
        r = dict(reference=t, url=BLS + url, publication=pub)
        try:
            b = page(url, a.cache)
            r["sha256"] = sha256(b).hexdigest()
            v = values(b)
            r["bls_minus_first_alfred"] = {k: v[k] - A[k][t][1] for k in v if v[k] != A[k][t][1]}
        except Exception as exc:
            r["error"] = str(exc)
        print(t, r.get("error", r.get("bls_minus_first_alfred")), flush=True)
        return r

    with ThreadPoolExecutor(a.workers) as ex:
        rows = list(ex.map(check, d))
    historic = a.cache / "histreleasedates.pdf"
    if not historic.exists():
        with urlopen(BLS + "/bls/histreleasedates.pdf", timeout=40) as r:
            historic.write_bytes(r.read())
    result = dict(
        index=BLS + INDEX,
        overrides_pdf_observed_sha256=sha256(historic.read_bytes()).hexdigest(),
        overrides_source=BLS + "/bls/histreleasedates.pdf",
        overrides_pdf_expected_sha256="03b2f2f36a7fdafe36bf34895f0fe5ac3bc118821cd4db8f00806e9ff1a059cc",
        calendar_source_note="BLS archive links except June 1997 and December 1999 from BLS historic calendar; no October 2025 release.",
        index_sha256=sha256(raw).hexdigest(),
        calendar_n=len(cal),
        date_checks=comp,
        direct_checks=dict(
            pages=len(rows),
            successful=sum("error" not in r for r in rows),
            values_compared=4 * sum("error" not in r for r in rows),
            mismatched_values=sum(len(r.get("bls_minus_first_alfred", {})) for r in rows),
        ),
        releases=rows,
    )
    a.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(result["direct_checks"])


if __name__ == "__main__":
    main()
