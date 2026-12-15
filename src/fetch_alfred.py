"""Reconstruct historical ALFRED snapshots; Python 3.9+ stdlib only.

Input: ICSA_periods.zip, CCSA_periods.zip, UNRATE_periods.zip in this folder.
Run: python vintage_data.py to rebuild three date-by-vintage matrices.
Optional: python vintage_data.py --download in an empty folder to fetch original
series directly from ALFRED. Network responses may change. Do not substitute
different bytes for the archived experiment without reviewing the differences.
"""
import argparse, csv, io, hashlib, re, zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.request import build_opener, HTTPCookieProcessor
from http.cookiejar import CookieJar
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
DATES = [f"{y:04}-{m:02}-15" for y in range(2009,2026) for m in range(1,13)
         if (2009,9) <= (y,m) <= (2025,9)]
SHA256 = {
    "ICSA": "87863e96a746a419b905f22d7e9cfa2a9c42701eb4af123b2619dc5efced48c7",
    "CCSA": "96afd48e95c529a887feb9d1578845e94794ab5ae8f211eddd487b3a214a9d4c",
    "UNRATE": "59dfaf876ee75a8b421ebf28b9c3e476c620965e5f0a9cbb67da711961715bc9",
}
MEMBER = "obs._by_real-time_period.csv"

def download(sym, path):
    if path.exists():
        raise FileExistsError(f"{path} exists. Use an empty directory for new downloads.")
    url = "https://alfred.stlouisfed.org/series/downloaddata?seid=" + sym
    op = build_opener(HTTPCookieProcessor(CookieJar()))
    html = op.open(url, timeout=90).read().decode()
    menu = re.search(r'<select id="form_selected_vintage_dates" [^>]*>(.*?)</select>', html,flags=re.S)
    if not menu:
        raise ValueError("ALFRED's download page changed; inspect the data form manually.")
    vintages = re.findall('value="([0-9]{4}-[0-9]{2}-[0-9]{2})"', menu.group(1))
    vintages = [v for v in vintages if "2009-09-01" <= v <= "2025-12-31"]
    if not vintages:
        raise ValueError("No ALFRED release dates found")
    form = {"form[units]":"lin",
            "form[obs_start_date]": "1948-01-01" if sym=="UNRATE" else "1967-01-07",
            "form[obs_end_date]":"2025-12-01",
            "form[selected_vintage_dates][]":vintages,
            "form[entered_vintage_dates]":"",
            "form[file_type]":"1", "form[file_format]":"csv", "form[download_data]":""}
    z = op.open(url, data=urlencode(form,doseq=True).encode(), timeout=120).read()
    with zipfile.ZipFile(io.BytesIO(z)) as b:
        if MEMBER not in b.namelist():
            raise ValueError("Unexpected ALFRED archive format")
    with path.open("xb") as f:
        f.write(z)

def read_periods(sym, path):
    with zipfile.ZipFile(path) as b:
        raw = b.read(MEMBER)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256[sym]:
        print(f"WARNING: {sym} source has changed; review before using. CSV SHA-256: {digest}")
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    assert next(rows) == ["period_start_date", sym, "realtime_start_date", "realtime_end_date"]
    data = defaultdict(list)
    for obs, val, start, end in rows:
        data[obs].append((start, end or "9999-12-31", val))
    for hist in data.values():
        hist.sort()
        for a,b in zip(hist,hist[1:]):
            assert date.fromisoformat(a[1])+timedelta(days=1) == date.fromisoformat(b[0])
    return data

def at(hist, v):
    # ALFRED realtime_start and realtime_end are inclusive calendar dates.
    return next((r for a,b,r in hist if a<=v<=b), "")

def write_matrix(sym, data):
    path = ROOT / f"{sym}_vintages.csv"
    with path.open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["observation_date"]+DATES)
        for obs, hist in sorted(data.items()):
            # Do not include observations dated on/after the last vintage.
            if obs < DATES[-1]:
                w.writerow([obs]+[at(hist,v) for v in DATES])
    print(path.name,path.stat().st_size,"bytes")
    missing = []
    for v in DATES:
        month = (date.fromisoformat(v).replace(day=1)-timedelta(1)).isoformat()[:7]
        obs = [o for o in data if o.startswith(month)]
        if len(obs) < (1 if sym=="UNRATE" else 4) or any(not at(data[o], v) for o in obs):
            missing.append((month, v))
    print("Incomplete origin months (observation month, vintage):", missing)
    return missing

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--download",action="store_true")
    args = parser.parse_args()
    for symbol in SHA256:
        archive = ROOT / f"{symbol}_periods.zip"
        if args.download:
            download(symbol, archive)
        periods = read_periods(symbol, archive)
        write_matrix(symbol, periods)

