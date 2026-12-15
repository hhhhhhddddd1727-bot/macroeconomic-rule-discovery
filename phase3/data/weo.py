"""Additional IMF.RES WEO SDMX extract: development rows only."""
import json
import csv
import argparse
import math
import io
import urllib.request
from collections import Counter
from datetime import datetime,timezone
from fetch import HERE, RAW, compare, digest
from wdi import reserved, START, CUT
from inventory import WDI_ALIAS,checked,save
NAME='weo_9_0_0.csv'
CODES={'NGDP':'ngdp','NGDP_FY':'ngdp_fy','NGDP_RPCH':'gdp','PCPIPCH':'cpi',
       'GGXCNL_NGDP':'balance','GGXWDG_NGDP':'debt','GGXONLB_NGDP':'primary'}
ROOT='https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.RES/WEO/9.0.0/'
URL=ROOT+'*.'+'+'.join(CODES)+'.A'
CHECK=HERE/'weo_checksums.json'
CACHE=RAW/NAME


def download(url):
    req=urllib.request.Request(url,headers={'Accept':'text/csv'})
    with urllib.request.urlopen(req,timeout=300) as r:
        b=r.read()
        return b,{'url':url,'sha256':digest(b),'bytes':len(b),'retrieved_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
                  'last_modified_header':r.headers.get('Last-Modified'),'content_type':r.headers.get_content_type()}


def prepare(download_missing=False,validation=False):
    end_year = 2024 if validation else CUT
    ref=json.loads(CHECK.read_bytes())[NAME]
    if not CACHE.exists():
        if not download_missing:
            raise FileNotFoundError('Missing WEO SDMX response. Use weo.py --fetch.')
        b,m=download(URL)
        compare(NAME,m,ref)
        RAW.mkdir(parents=True,exist_ok=True)
        with CACHE.open('xb') as f:
            f.write(b)
    b=CACHE.read_bytes()
    compare(NAME,{'sha256':digest(b),'url':URL},ref)
    countries=json.loads(checked('imf_countries.json').read_bytes())['countries']
    reader=csv.DictReader(io.StringIO(b.decode('utf-8-sig')))
    data={}
    country_codes={}
    counts=Counter()
    for r in reader:
        if not r['TIME_PERIOD']:
            continue
        y=int(r['TIME_PERIOD'])
        if y<START or y>end_year:
            continue
        k=r['COUNTRY']
        if k not in countries:
            continue
        iso=WDI_ALIAS.get(k,k)
        if not validation and reserved(iso):
            continue
        code=r['INDICATOR']
        nominal=code in ('NGDP','NGDP_FY')
        if r['STRUCTURE_ID']!='IMF.RES:WEO(9.0.0)' or r['FREQUENCY']!='A' or code not in CODES:
            raise ValueError('Unexpected WEO dataflow')
        if not r['OBS_VALUE']:
            continue
        if r['SCALE']!=('9' if nominal else '0') or r['UNIT']!=('XDC' if nominal else 'PT'):
            raise ValueError('Unexpected scale for '+code)
        if iso in country_codes and country_codes[iso]!=k:
            raise ValueError('Alias collision')
        country_codes[iso]=k
        key=iso,y,code
        if key in data:
            raise ValueError('Duplicate country-year-indicator')
        if not math.isfinite(float(r['OBS_VALUE'])):
            raise ValueError('Non-finite WEO value')
        data[key]=r['OBS_VALUE']
        counts[code]+=1
    if set(counts)!=set(CODES):
        raise ValueError('Missing series')
    rows=[]
    for iso,k in sorted(country_codes.items()):
        for y in range(START,end_year+1):
            fields=[data.get((iso,y,c)) for c in CODES]
            counts['all_present']+=int(all(fields))
            rows.append([iso,k,y,*fields])
    name='weo_validation.csv' if validation else 'weo_dev.csv'
    summary=save(name,['iso3','imf_code','year',*CODES.values()],rows)
    summary.update(end_year_cap=end_year,economies=len(country_codes),coverage=dict(counts),start=START)
    if validation:
        with (HERE/'private'/name).open(encoding='utf8',newline='') as h:
            contents=csv.reader(h)
            dev=io.StringIO(newline='')
            writer=csv.writer(dev,lineterminator='\n')
            writer.writerow(next(contents))
            # The development extractor includes economies with any observed
            # indicator by 2012. Later entrants add empty historical grids.
            # Keep them in validation; apply the original scope for this check.
            restricted=[r for r in contents if int(r[2])<=CUT and not reserved(r[0])]
            initial={r[0] for r in restricted if any(r[3:])}
            writer.writerows(r for r in restricted if r[0] in initial)
            summary['additional_empty_historical_keys']=sum(r[0] not in initial for r in restricted)
            if digest(dev.getvalue().encode('utf8'))!=json.loads((HERE/'weo_coverage.json').read_bytes())['sha256']:
                raise ValueError('Development subpanel changed')
            summary['development_matched']=True
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--validation',action='store_true',help='locked evaluation/reproduction only, never development')
    args=p.parse_args()
    s=prepare(args.fetch,args.validation)
    (HERE/'private'/s['name']).with_suffix('.json').write_text(json.dumps(s,indent=2)+'\n',encoding='utf8')
    print(json.dumps(s,indent=2))
