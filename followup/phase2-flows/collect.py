"""Build date-restricted BLS/FRED inputs from the data team's snapshot or same-source requests."""
import csv, datetime, hashlib, io, json, sys
from pathlib import Path
from urllib.request import urlopen

BASE=Path(__file__).resolve().parent
OUT=BASE/'inputs'
REQUESTS={'flows':('2007-01-01','2019-06-01',[f'LNS{i}00000' for i in [170,174,178,171,175,179,172,176,180]]),
          'stocks':('1994-01-01','2019-12-01',['UNEMPLOY','CLF16OV','LNS15000000'])}
def extract(src,start,end,series):
    source=iter(src)
    cols=next(csv.reader([next(source).decode('utf-8-sig')]))
    idx=[cols.index(i) for i in ['observation_date',*series]]
    dat=io.StringIO()
    out=csv.writer(dat,lineterminator='\n')
    out.writerow(['observation_date',*series])
    seen=[]
    for line in source:
        date=line.partition(b',')[0].decode('ascii')
        if date<start: continue
        if date>end: break
        r=next(csv.reader([line.decode('utf-8')]))
        out.writerow([r[j] for j in idx]);seen.append(date)
        if date==end:break
    assert seen[0]==start and seen[-1]==end and seen==sorted(set(seen))
    return dat.getvalue().encode(),len(seen),cols
def fetch(name,start,end,series):
    assert end<='2019-12-01'
    url='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+','.join(series)+'&cosd='+start+'&coed='+end
    if '--snapshot' in sys.argv:
        with (BASE.parent/'phase2-data'/'snapshot'/(name+'.csv')).open('rb') as src:
            b,n,cols=extract(src,start,end,series)
        provenance='Extracted from CPS data-team FRED snapshot; local input restricted by reference date and series before parsing numeric observations.'
        source='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+','.join(cols[1:])
    else:
        with urlopen(url,timeout=90) as src:b,n,cols=extract(src,start,end,series)
        source=url;provenance='FRED download with explicit date filters and local date guard.'
    (OUT/(name+'.csv')).write_bytes(b)
    return dict(provider='U.S. Bureau of Labor Statistics, Current Population Survey via FRED, Federal Reserve Bank of St. Louis',
                provenance=provenance,source=source,replication_url=url,first=start,last=end,series=series,
                rows=n,sha256=hashlib.sha256(b).hexdigest(),extracted_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    if any(OUT.iterdir()) and '--refresh' not in sys.argv:raise SystemExit('Snapshot exists; refresh only in a separate copy.')
    metadata={}
    for name,args in REQUESTS.items():
        metadata[name]=fetch(name,*args)
        print(name,metadata[name]['first'],metadata[name]['last'],metadata[name]['rows'])
    (OUT/'manifest.json').write_text(json.dumps(metadata,indent=2)+'\n')
