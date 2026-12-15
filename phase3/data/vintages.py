"""V1: revisions on B3 development keys, never a new forecast test."""
import argparse
import io
import csv
import json
import math
import statistics as st
from pathlib import Path
from weo import HERE, RAW, compare, digest, download
from wdi import START, CUT, reserved
from inventory import WDI_ALIAS
FLOW=['WEO_2025_OCT_VINTAGE','WEO_2026_APR_VINTAGE']
FIELDS={'GGXWDG_NGDP':'debt','GGXCNL_NGDP':'balance','NGDP_FY':'ngdp_fy'}
BASE='https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.RES/'
URLS={k:BASE+k+'/1.0.0/*.'+'+'.join(FIELDS)+'.A' for k in FLOW}
LOCK=HERE/'vintage_checksums.json'


def load(flow, allow_download,keys):
    ref=json.loads(LOCK.read_bytes())[flow]
    path=RAW/(flow+'.csv')
    if not path.exists() and allow_download:
        b,m=download(URLS[flow])
        compare(flow,m,ref)
        with path.open('xb') as h:
            h.write(b)
    b=path.read_bytes()
    compare(flow,dict(url=URLS[flow],sha256=digest(b)),ref)
    dataset={}
    for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))):
        if not r['TIME_PERIOD']:
            continue
        y=int(r['TIME_PERIOD'])
        k=WDI_ALIAS.get(r['COUNTRY'],r['COUNTRY'])
        key=k,y
        if key not in keys or not r['OBS_VALUE']:
            continue
        if not START<=y<=CUT or reserved(k):
            raise ValueError('Nondevelopment input')
        c=r['INDICATOR']
        if not r['STRUCTURE_ID'].startswith('IMF.RES:'+flow+'(') or r['FREQUENCY']!='A':
            raise ValueError('Unexpected dataflow')
        if c not in FIELDS or r['SCALE']!=('9' if c=='NGDP_FY' else '0'):
            raise ValueError('Unexpected unit scale')
        v=float(r['OBS_VALUE'])
        series=dataset.setdefault(key,{})
        if FIELDS[c] in series or not math.isfinite(v):
            raise ValueError('Missing/duplicate observation')
        series[FIELDS[c]]=v
    return dataset


def observation(panel,key,field):
    row=panel.get(key,{})
    if field in ('debt','balance','ngdp_fy'):
        return row.get(field)
    k,y=key
    prev=panel.get((k,y-1),{})
    g=row.get('ngdp_fy')
    lagged_g=prev.get('ngdp_fy')
    if not g or not lagged_g or min(g,lagged_g)<=0:
        return None
    if field=='nominal_growth':
        return 100*(g/lagged_g-1)
    if 'debt' not in prev or 'debt' not in row or 'balance' not in row:
        return None
    return row['debt']-prev['debt']*(lagged_g/g)+row['balance']


def describe(keys,old,new,field):
    pairs=[(observation(old,k,field),observation(new,k,field)) for k in keys]
    diff=[abs(v-u) for u,v in pairs if u is not None and v is not None]
    stats={'common_keys':len(diff),'only_earlier':sum(u is not None and v is None for u,v in pairs),
           'only_oct2026':sum(u is None and v is not None for u,v in pairs),
           'both_missing':sum(u is None and v is None for u,v in pairs),
           'numerically_changed':sum(d>1e-10 for d in diff)}
    if field!='ngdp_fy' and diff:
        stats['median_abs_pp']=round(st.median(diff),8)
        stats['p95_abs_pp']=round(st.quantiles(diff,n=100,method='inclusive')[94],8)
    if field=='residual':
        stats['above_0.02pp']=sum(d>.02 for d in diff)
    return stats


def run(allow_download):
    p=HERE/'private'/'weo_dev.csv'
    if digest(p.read_bytes())!=json.loads((HERE/'weo_coverage.json').read_bytes())['sha256']:
        raise ValueError('Incorrect development input')
    current={}
    with p.open(encoding='utf8') as h:
        for r in csv.DictReader(h):
            iso=r['iso3']
            year=int(r['year'])
            if reserved(iso) or not START<=year<=CUT:
                raise ValueError('Only original development keys permitted')
            current[iso,year]={k:float(r[k]) for k in FIELDS.values() if r[k]}
    report={}
    for flow in FLOW:
        old=load(flow,allow_download,current)
        report[flow]={c:describe(current,old,current,c)
                     for c in ('debt','balance','ngdp_fy','nominal_growth','residual')}
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true')
    report=run(p.parse_args().fetch)
    out=json.dumps(report,indent=2)+'\n'
    (HERE/'private'/'revisions.json').write_text(out,encoding='utf-8')
    print(out)
