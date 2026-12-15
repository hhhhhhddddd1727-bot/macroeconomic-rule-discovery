"""Audit latest-actual dates, never changing B3 eligibility or score criteria."""
from collections import Counter
import csv
import json
import io
import argparse
from weo import ROOT,RAW,HERE,download,digest,compare
CODES=('GGXWDG_NGDP','GGXCNL_NGDP','NGDP_FY')
NAME='weo_metadata.csv'
URL=ROOT+'*.'+'+'.join(CODES)+'.A?attributes=LATEST_ACTUAL_ANNUAL_DATA&measures=none'
LOCK=HERE/'weo_metadata_checksums.json'
import re
from inventory import checked,WDI_ALIAS


def conservative_year(s):
    if re.fullmatch(r'[0-9]{4}',s) or s=='0':
        return int(s)
    m=re.fullmatch(r'FY([0-9]{4})/([0-9]{2})',s)
    if m and (int(m[1])+1)%100==int(m[2]):
        return int(m[1])
    raise ValueError('Not a recognized IMF latest annual actual label')


def build(download_missing=False):
    ref=json.loads(LOCK.read_bytes())[NAME]
    p=RAW/NAME
    if not p.exists() and download_missing:
        b,m=download(URL)
        compare(NAME,m,ref)
        p.parent.mkdir(exist_ok=True,parents=True)
        with p.open('xb') as f:
            f.write(b)
    b=p.read_bytes()
    compare(NAME,dict(url=URL,sha256=digest(b)),ref)
    countries=json.loads(checked('imf_countries.json').read_bytes())['countries']
    meta={}
    entities=set()
    source_dates=Counter()
    for row in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))):
        if row['OBS_VALUE'] or row['INDICATOR'] not in CODES or row['STRUCTURE_ID']!='IMF.RES:WEO(9.0.0)':
            raise ValueError('Not a WEO 9.0.0 metadata-only response')
        k=row['COUNTRY']
        if k not in countries:
            continue
        iso=WDI_ALIAS.get(k,k)
        entities.add(iso)
        s=row['LATEST_ACTUAL_ANNUAL_DATA']
        if not s:
            continue
        key=iso,row['INDICATOR']
        if key in meta:
            raise ValueError('Duplicate metadata key')
        meta[key]=conservative_year(s)
        source_dates['fiscal_labels' if s.startswith('FY') else 'year_labels']+=1
    target=HERE/'private'/'weo_last_actual.csv'
    counts=Counter()
    with target.open('w',encoding='utf-8',newline='') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['iso3','debt_last','balance_last','ngdp_fy_last','all_last'])
        for iso in sorted(entities):
            years=[meta.get((iso,c)) for c in CODES]
            z=min(years) if None not in years else None
            w.writerow([iso,*years,z])
            counts['missing_one_or_more' if z is None else
                   'all_through_at_least_2024' if z>=2024 else 'min_before_2024']+=1
    return {'sha256':digest(target.read_bytes()),'name':target.name,
            'economies':len(entities),'metadata_labels':dict(source_dates),'counts':dict(counts)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true')
    result=build(parser.parse_args().fetch)
    (HERE/'private'/'metadata_coverage.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2))
