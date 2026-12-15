"""Compare development-only indicator payloads without replacing SDMX data."""
import argparse
import csv
import json
import math
from weo import ROOT, HERE, RAW, download, compare, CODES, digest
from inventory import WDI_ALIAS
from wdi import reserved, START, CUT
LOCK=HERE/'weo_individual_checksums.json'


def compare_inputs(download_missing=False):
    expected=json.loads(LOCK.read_bytes())
    w={}
    with (HERE/'private'/'weo_dev.csv').open(encoding='utf-8') as h:
        for r in csv.DictReader(h):
            w[r['iso3'],r['year']]=r
    if len(w)!=json.loads((HERE/'weo_coverage.json').read_bytes())['rows']:
        raise ValueError('Development table shape mismatch')
    out={}
    for code,field in CODES.items():
        url=ROOT+'*.'+code+'.A'
        name=code+'.csv'
        p=RAW/name
        if not p.exists() and download_missing:
            b,meta=download(url)
            compare(name,meta,expected[name])
            with p.open('xb') as h:
                h.write(b)
        compare(name,dict(url=url,sha256=digest(p.read_bytes())),expected[name])
        records={}
        with p.open(encoding='utf-8-sig') as h:
            for r in csv.DictReader(h):
                if not r['TIME_PERIOD'] or not START<=int(r['TIME_PERIOD'])<=CUT:
                    continue
                k=r['COUNTRY']
                iso=WDI_ALIAS.get(k,k)
                key=(iso,r['TIME_PERIOD'])
                if reserved(iso) or key not in w or not r['OBS_VALUE']:
                    continue
                if key in records or r['INDICATOR']!=code or k!=w[key]['imf_code']:
                    raise ValueError('Duplicate or unexpected individual SDMX cell')
                records[key]=r['OBS_VALUE']
        diff=sum(records.get(k,'')!=v[field] for k,v in w.items())
        if diff:
            raise ValueError(f'Discrepant indicator {code}: {diff}')
        out[code]={'nonempty_cells':len(records),'differences_including_missingness':diff}
    with (HERE/'private'/'fiscal_dev.csv').open(encoding='utf-8') as h:
        dm={(r['iso3'],r['year']):r for r in csv.DictReader(h)}
    if set(w)!=set(dm):
        raise ValueError('Different normalized economy-year support')
    gaps={}
    for field in ('debt','balance','gdp','cpi'):
        common=[abs(float(left[field])-float(dm[k][field])) for k,left in w.items()
                if left[field] and dm[k][field]]
        gaps[field]={'overlap':len(common),
                     'one_missing':sum(bool(v[field])!=bool(dm[k][field]) for k,v in w.items()),
                     'max_abs_diff':round(max(common),9),
                     'within_half_tenth_pp':sum(d<=.05+1e-9 for d in common)}
    n=sum(all(r[c] for c in ('debt','balance','ngdp_fy')) for r in w.values())
    return {'B3_same_year_complete_rows':n,'sdmx_single_vs_joint':out,
            'datamapper_vs_sdmx':gaps,'start':START,'end':CUT}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true')
    out=compare_inputs(p.parse_args().fetch)
    (HERE/'private'/'weo_comparison.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))
