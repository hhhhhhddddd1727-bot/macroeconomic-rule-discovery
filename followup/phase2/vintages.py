"""Utilities for a later validation stage. This module never downloads/opens held-out data itself."""
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from zipfile import ZipFile
from csv import DictReader
from io import TextIOWrapper
from math import isfinite
import hashlib

@dataclass(frozen=True)
class Vintage:
    month: date
    value: float
    start: date
    end: date

def load_periods(path, series, expected_sha256):
    path=Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected_sha256:
        raise ValueError('Unapproved or changed native ALFRED snapshot')
    with ZipFile(path) as archive:
        with TextIOWrapper(archive.open('obs._by_real-time_period.csv'),encoding='utf-8-sig') as fh:
            d=DictReader(fh)
            if d.fieldnames!=['period_start_date',series,'realtime_start_date','realtime_end_date']:
                raise ValueError('Unexpected ALFRED fields')
            rows=[]
            for r in d:
                if not r[series].strip() or r[series]=='.': continue
                o,s=map(date.fromisoformat,[r['period_start_date'],r['realtime_start_date']])
                e=date.fromisoformat(r['realtime_end_date']) if r['realtime_end_date'].strip() else date.max
                val=float(r[series])
                if not isfinite(val) or s>e or o.day!=1: raise ValueError('Invalid ALFRED interval')
                rows.append(Vintage(o,val,s,e))
    return by_month(rows)

def by_month(rows):
    out={}
    for r in rows: out.setdefault(r.month,[]).append(r)
    for month,series in out.items():
        series.sort(key=lambda a:a.start)
        if any(b.start<=a.end for a,b in zip(series,series[1:])):
            raise ValueError(f'Conflicting vintages for {month}')
    return out

def asof(book, month, cutoff):
    """Return the observation only if its archived interval includes cutoff."""
    for r in book.get(month,()):
        if r.start<=cutoff<=r.end:
            return r
    return None

def first_joint(books,month):
    """First date at which all components are jointly available; guards asynchronous revisions."""
    for t in sorted({r.start for book in books for r in book.get(month,())}):
        group=[asof(book,month,t) for book in books]
        if all(v is not None for v in group):
            return t,group
    return None

def following_15th(ref_month):
    next_year=ref_month.year+(ref_month.month==12)
    return date(next_year,1+ref_month.month%12,15)
