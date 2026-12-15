"""Optional live cross-check, independent of provider snapshots supplied to audit.py.
Downloads only official WDI, FRED, ALFRED, BIS and IMF documents into a private cache.
"""

import hashlib, io, json, re, zipfile
from pathlib import Path
from urllib.request import urlopen, build_opener, HTTPCookieProcessor
from urllib.parse import urlencode, urlparse
from http.cookiejar import CookieJar
from concurrent.futures import ThreadPoolExecutor
from argparse import ArgumentParser
from datetime import datetime, timezone


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def query(s, url, cache):
    if urlparse(url).scheme != "https" or urlparse(url).hostname not in {
        "api.worldbank.org",
        "www.imf.org",
        "data.bis.org",
        "fred.stlouisfed.org",
        "alfred.stlouisfed.org",
    }:
        raise ValueError("unexpected source")
    dest = cache / s
    if dest.exists():
        return dest.read_bytes()
    if url.startswith("https://alfred."):
        session = build_opener(HTTPCookieProcessor(CookieJar()))
        form = session.open(url, timeout=60).read().decode()
        dates = re.findall(r'<option[^>]+value="([12]\d{3}-\d\d-\d\d)"', form)
        dates = sorted({i for i in dates if "1990-01-01" <= i <= "2026-12-15"})
        if not dates:
            raise RuntimeError("missing vintage selection")
        formfields = {
            "form[units]": "lin",
            "form[obs_start_date]": "1948-01-01",
            "form[obs_end_date]": "2026-11-01",
            "form[selected_vintage_dates][]": dates,
            "form[entered_vintage_dates]": "",
            "form[file_type]": "1",
            "form[file_format]": "csv",
            "form[download_data]": "",
        }
        raw = session.open(url, urlencode(formfields, doseq=True).encode(), timeout=75).read()
    else:
        raw = urlopen(url, timeout=60).read()
    if s.endswith(".zip") and not raw.startswith(b"PK"):
        raise RuntimeError("unrecognized response")
    if s.endswith(".csv") and not raw.startswith(b"observation_date,"):
        raise RuntimeError("not FRED data")
    if s.endswith(".json"):
        json.loads(raw)
    dest.write_bytes(raw)
    return raw


def main():
    p = ArgumentParser()
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("refresh.json"))
    a = p.parse_args()
    a.cache.mkdir(exist_ok=True, parents=True)
    t = a.repo / "src/extensions"
    w = json.loads((t / "alt/sources.json").read_text())
    h = json.loads((t / "data/checks.json").read_text())["raw"]["imf_sources/NGDP_RPCH.json"]
    m = json.loads((a.repo / "followup/phase2-vintage-d/results.json").read_text())["sources"]
    jobs = {k + ".zip": (w[k]["url"], w[k]["archive_sha256"]) for k in ("account", "cover")}
    jobs["NGDP_RPCH.json"] = h["url"], h["sha256"]
    for key in ("BIS_GAP.zip", "BIS_DSR.zip"):
        source = json.loads((t / "data/checks.json").read_text())["raw"]["intl_sources/" + key]
        jobs[key] = source["url"], source["sha256"]
    for s, r in m.items():
        jobs[s + ".zip"] = (
            "https://alfred.stlouisfed.org/series/downloaddata?seid=" + s,
            r["csv_sha256"],
        )
    for e in json.loads((a.repo / "followup/phase2-duration/sources_manifest.json").read_text()):
        jobs[e["code"] + ".csv"] = e["source"], e["sha256"]

    def check(s):
        url, expected = jobs[s]
        r = {"url": url, "hash_expected": expected, "scope": "file"}
        try:
            b = query(s, url, a.cache)
            if url.startswith("https://alfred."):
                r["zip_hash_observed"] = sha(b)
                r["zip_hash_expected"] = m[s[:-4]]["zip_sha256"]
                r["archive_hash_matched"] = sha(b) == m[s[:-4]]["zip_sha256"]
                r["scope"] = "member"
                b = zipfile.ZipFile(io.BytesIO(b)).read("obs._by_real-time_period.csv")
            r.update(
                hash_observed=sha(b),
                match=sha(b) == expected,
                retrieved_utc=datetime.fromtimestamp(
                    (a.cache / s).stat().st_mtime, timezone.utc
                ).isoformat(),
            )
        except Exception as exc:
            r["error"] = str(exc)
        print(s, r.get("match", r.get("error")), flush=True)
        return r

    with ThreadPoolExecutor(3) as pool:
        results = dict(zip(jobs, pool.map(check, jobs)))
    a.out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
