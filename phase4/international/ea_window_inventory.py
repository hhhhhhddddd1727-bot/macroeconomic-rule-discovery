"""Inventory only: never compute signed event responses, products, or effect estimates.
Run: python ea_window_inventory.py [local-authorised-2025-11-04.xlsx] > ea_inventory.json
Requires Python >=3.10 and openpyxl. Prints counts only; no workbook is saved.
"""
import datetime as dt
import hashlib
import io
import json
import math
import pathlib
import sys
import urllib.request
import zoneinfo
import openpyxl

URL = "https://www.ecb.europa.eu/pub/pdf/annex/Dataset_EA-MPD.xlsx"
SHA = "f417fb861a305e3cbb871a7571c4899ba6bca003d9e087024d2f3f0744426cef"
TABS = ("Press Release Window", "Press Conference Window", "Monetary Event Window")
GROUPS = {
    "OIS_short": ("OIS_1M", "OIS_3M", "OIS_6M", "OIS_1Y"),
    "OIS_curve": ("OIS_2Y", "OIS_5Y", "OIS_10Y"),
    "OIS_wide": ("OIS_1Y", "OIS_2Y", "OIS_5Y", "OIS_10Y"),
    "Bund_curve": ("DE2Y", "DE5Y", "DE10Y"),
    "OIS_plus_equity": ("OIS_2Y", "OIS_5Y", "OIS_10Y", "STOXX50"),
    "paired_curves": ("OIS_2Y", "OIS_5Y", "OIS_10Y", "DE2Y", "DE5Y", "DE10Y"),
    "both_plus_equity": ("OIS_2Y", "OIS_5Y", "OIS_10Y", "DE2Y", "DE5Y", "DE10Y", "STOXX50"),
}
COLUMNS = sorted(set(sum(GROUPS.values(), ())) | {"OIS_SW", "EURUSD", "SX7E"})
CUTOFF = dt.date(2022, 7, 21)
FRANKFURT = zoneinfo.ZoneInfo("Europe/Berlin")
NY = zoneinfo.ZoneInfo("America/New_York")


def parse(x):
    if isinstance(x, dt.datetime):
        return x.date()
    if isinstance(x, dt.date):
        return x
    return dt.datetime.strptime(x.strip(), "%d/%m/%Y").date()


def dates_masks(tab):
    rows = tab.iter_rows(values_only=True)
    cols = next(rows)
    idx = {c: cols.index(c) for c in COLUMNS}
    assert cols[0] == "date"
    result = {}
    for row in rows:
        if row[0] is None:
            continue
        d = parse(row[0])
        assert d not in result
        result[d] = frozenset(c for c, i in idx.items()
                              if type(row[i]) in (int, float) and math.isfinite(row[i]))
    return result


def inspect(dates, tabs):
    def complete(date, cols, end=2):
        return all(set(cols) <= t[date] for t in tabs[:end])
    def aligned(date):
        t = dt.datetime.combine(date, dt.time(14, 30), tzinfo=FRANKFURT)
        return t.astimezone(NY).time() == dt.time(8, 30)
    return {
        "n_date_rows": len(dates),
        "first": min(dates).isoformat(),
        "last": max(dates).isoformat(),
        "n_1430_Frankfurt_is_0830_NewYork_dates": sum(map(aligned, dates)),
        "n_PC_no_finite_selected": sum(not tabs[1][d] for d in dates),
        "n_finite_PR_PC": {c: sum(complete(d, (c,)) for d in dates) for c in COLUMNS},
        "n_joint_PR_PC": {k: sum(complete(d, g) for d in dates) for k,g in GROUPS.items()},
        "n_joint_PR_PC_total": {k: sum(complete(d, g, 3) for d in dates) for k,g in GROUPS.items()},
        "n_PR_PC_Joint_OIS_curve_1430_is_0830": sum(complete(d, GROUPS["OIS_curve"]) and aligned(d) for d in dates),
        "n_PR_PC_Joint_OIS_curve_thursday": sum(complete(d, GROUPS["OIS_curve"]) and d.weekday()==3 for d in dates)
    }


def main():
    if len(sys.argv) == 2:
        raw = pathlib.Path(sys.argv[1]).read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=45) as r:
            raw = r.read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Source changed. Obtain the authorised original vintage or label a separate update.")
    b = openpyxl.load_workbook(io.BytesIO(raw), data_only=True, read_only=True)
    tabs = [dates_masks(b[t]) for t in TABS]
    assert tabs[0].keys() == tabs[1].keys() == tabs[2].keys()
    dates = sorted(tabs[0])
    assert min(d for d in dates if d >= CUTOFF) == CUTOFF
    periods = {
        "full": dates,
        "separate": [d for d in dates if d < CUTOFF],
        "separate_since_2011_04": [d for d in dates if dt.date(2011,4,1) <= d < CUTOFF],
        "separate_since_2019": [d for d in dates if dt.date(2019,1,1) <= d < CUTOFF],
        "shared": [d for d in dates if d >= CUTOFF],
        "tuteja_2002_2019": [d for d in dates if 2002 <= d.year <= 2019],
        "hubert_portier_2001_11_2023_06": [d for d in dates if dt.date(2001,11,1) <= d < dt.date(2023,7,1)]
    }
    print(json.dumps({"url":URL, "vintage":"2025-11-04", "bytes":len(raw), "sha256":SHA,
                      "sheets":TABS, "groups":GROUPS,
                      "periods":{p:inspect(ds,tabs) for p,ds in periods.items()}}, indent=2))


if __name__ == "__main__":
    main()
