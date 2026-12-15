"""Retrieve documented official series into ignored local data/raw; credentials not required."""
import csv, html, io, json, re, urllib.request, hashlib, argparse, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fetch_alfred import download as fetch_alfred
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'data'/'raw'
FRED=['HOUST1F','COMPU1USA','UNDCON1USA','UNRATE']
WEEK='https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA,CCSA'
STATES={
  'ar539.csv':'https://oui.doleta.gov/unemploy/csv/ar539.csv',
  'laus_sa.tsv':'https://download.bls.gov/pub/time.series/la/la.data.3.AllStatesS',
  'laus_division.tsv':'https://download.bls.gov/pub/time.series/la/la.data.5.RegionDivisionS'}
FORM=r'<th scope="row" class="pe-5">(\d{4}-\d{2}-\d{2})</th>\s*<td class="pe-5">([^<]*)</td>'
def urlbytes(url):
    with urllib.request.urlopen(url,timeout=210) as r:return r.read()
def create(path,fn,check):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        b=fn();check(b)
        with path.open('xb') as f:f.write(b)
    else:check(path.read_bytes())
    print(f'{path.relative_to(ROOT)} {path.stat().st_size:,} bytes',flush=True)
    return hashlib.sha256(path.read_bytes()).hexdigest()
def table(n):
    raw=urlbytes(f'https://fred.stlouisfed.org/data/{n}').decode()
    rows=re.findall(FORM,raw)
    assert len(rows)>550,(n,len(rows))
    f=io.StringIO()
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['observation_date',n])
    for d,v in rows:
        v=html.unescape(v).strip().replace(',','')
        writer.writerow([d,float(v) if v not in {'','.','NaN','–'} else ''])
    return f.getvalue().encode()
def alfred(n):
    p=OUT/'vintage_input'/f'{n}_periods.zip'
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():fetch_alfred(n,p)
    with zipfile.ZipFile(p) as z:assert 'obs._by_real-time_period.csv' in z.namelist() and not z.testzip()
    return hashlib.sha256(p.read_bytes()).hexdigest()
def validate_week(b):
    assert b.startswith(b'observation_date,ICSA,CCSA') and b.count(b'\n')>3000
def validate_state(name,b):
    if name=='ar539.csv':
        assert b.startswith(b'"st","rptdate"') and b.count(b'\n')>100000
        assert len({s[1:3] for s in b.splitlines()[1:]} )>=50
    else:
        assert b[:100].strip().startswith(b'series_id') and b.count(b'\n')>(20000 if name=='laus_division.tsv' else 150000)
def validate_table(n,b):
    assert b.splitlines()[0].decode().endswith(','+n) and b.count(b'\n')>550
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--scope',choices=['national','state','all'],default='all');o=a.parse_args()
    found={}
    if o.scope in ('national','all'):
        for n in FRED:
            found['input/'+n+'.csv']=create(OUT/'input'/f'{n}.csv',lambda:table(n),lambda x:validate_table(n,x))
        found['input/claims.csv']=create(OUT/'input'/'claims.csv',lambda:urlbytes(WEEK),validate_week)
        for n in ('ICSA','CCSA','UNRATE'):found['vintage_input/'+n+'_periods.zip']=alfred(n)
    if o.scope in ('state','all'):
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs={n:pool.submit(create,OUT/'state_input'/n,lambda u=u:urlbytes(u),lambda b,n=n:validate_state(n,b)) for n,u in STATES.items()}
            for n,j in jobs.items():found['state_input/'+n]=j.result()
    path=OUT/f'{o.scope}_manifest.json'
    path.write_text(json.dumps({'accessed_at_utc':datetime.now(timezone.utc).isoformat(),'scope':o.scope,'sha256':found},indent=2))
if __name__=='__main__': main()
