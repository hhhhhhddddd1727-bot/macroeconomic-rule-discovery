"""Create an annual WDI calendar without flattening gaps or exposing reserve rows by default."""
import argparse, csv, hashlib, io, json, math, zipfile
from collections import Counter
from fetch import LOCK, RAW, HERE, compare, fetch, digest
from sources import WDICODES
FIELDS = dict(zip(('tot','inv','cons','inv_share','gdp'),WDICODES,strict=True))
OUT = HERE / 'private'
START, CUT, END = 1980,2012,2024


def reserved(iso):
    """25% probability by code. This is not intended to produce exactly 25% of rows."""
    return hashlib.sha256(('phase3:'+iso).encode('ascii')).digest()[0]<64


def table(z,prefix):
    name, = [n for n in z.namelist() if n.startswith(prefix) and n.endswith('.csv')]
    return list(csv.reader(io.StringIO(z.read(name).decode('utf-8-sig'))))


def load(code):
    name = 'wdi_'+code+'.zip'
    compare(name,fetch(name,False),json.loads(LOCK.read_bytes())[name])
    with zipfile.ZipFile(RAW/name) as z:
        data = table(z,'API_')
        meta = table(z,'Metadata_Country_')
        info = table(z,'Metadata_Indicator_')
    if info[1][0]!=code:
        raise ValueError(f'Wrong indicator metadata: {code}')
    header = next(i for i,r in enumerate(data) if r and r[0]=='Country Name')
    published, = [r[1] for r in data[:header] if r and r[0]=='Last Updated Date']
    years = data[header]
    if years[4:4+(END-1959)]!=list(map(str,range(1960,END+1))):
        raise ValueError('Unexpected calendar')
    region = {r[0]:r[1] for r in meta[1:] if len(r)>1 and r[1].strip() and r[1]!='Aggregates'}
    if len(region)<180 or len(set(r[0] for r in meta[1:] if r))!=len([r for r in meta[1:] if r]):
        raise ValueError('Unexpected or nonunique country metadata')
    payload = {}
    for r in data[header+1:]:
        if not r:
            continue
        if r[3]!=code or r[1] in payload or len(r)!=len(years):
            raise ValueError('Nonunique, mislabeled or incomplete WDI row')
        payload[r[1]] = dict(zip(years,r))
    if set(region)-set(payload):
        raise ValueError('Missing country rows')
    return payload,region,{'code':code,'label':info[1][1],'last_updated':published}


def build(full=False):
    series, metadata = {},{}
    countries = None
    for label,code in FIELDS.items():
        series[label],r,metadata[label]=load(code)
        if countries is None:
            countries = r
        if r!=countries:
            raise ValueError('Country/region disagreement across WDI payloads')
    if len({x['last_updated'] for x in metadata.values()})!=1:
        raise ValueError('Mixed WDI release dates')
    dest = OUT / ('wdi_all.csv' if full else 'wdi_dev.csv')
    counts,obs,entities = Counter(),Counter(),set()
    with dest.open('w',encoding='utf-8',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['iso3','year','region',*FIELDS])
        for iso,region in sorted(countries.items()):
            if not full and reserved(iso):
                continue
            entities.add(iso)
            for y in range(START,(END if full else CUT)+1):
                fields={label:data[iso][str(y)] for label,data in series.items()}
                for k,v in fields.items():
                    if v:
                        if not math.isfinite(float(v)):
                            raise ValueError('non-finite observation')
                        obs[k]+=1
                counts['rows']+=1
                counts['all_present']+=int(all(fields.values()))
                w.writerow([iso,y,region,*fields.values()])
    stats={'sha256':digest(dest.read_bytes()),'sources':metadata,'economies':len(entities),
           'start':START,'end':END if full else CUT,'coverage':dict(obs),**counts}
    dest.with_suffix('.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
    return stats


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--all',action='store_true',help='include held-out country and date cells; after freeze only')
    print(json.dumps(build(p.parse_args().all),indent=2))
