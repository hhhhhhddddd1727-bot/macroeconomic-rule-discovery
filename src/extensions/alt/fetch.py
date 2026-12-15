"""Acquire the two public WDI inputs. Run without --refresh to preserve the local snapshot."""
import csv,datetime,hashlib,io,json,sys,urllib.request,zipfile
from pathlib import Path

BASE=Path(__file__).resolve().parent
CODES={'account':'BN.CAB.XOKA.GD.ZS','cover':'FI.RES.TOTL.MO'}
def table(z, prefix):
    fname=next(n for n in z.namelist() if n.startswith(prefix) and n.endswith('.csv'))
    return list(csv.reader(io.StringIO(z.read(fname).decode('utf-8-sig'))))

def get(code):
    url=f'https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv'
    with urllib.request.urlopen(url,timeout=90) as res:
        b=res.read()
    z=zipfile.ZipFile(io.BytesIO(b))
    rows=table(z,'API_')
    hdr=rows.index(next(r for r in rows if r and r[0]=='Country Name'))
    dat={r[1]:dict(zip(rows[hdr],r)) for r in rows[hdr+1:] if r and r[3]==code}
    assert len(dat)>180
    countries=table(z,'Metadata_Country_')
    economies={r[0]:r[1] for r in countries[1:] if len(r)>1 and r[1].strip() and r[1]!='Aggregates'}
    assert len(economies)>170
    pub={'series':code,'url':url,'source_preamble':[r[:2] for r in rows[:hdr] if r],
         'downloaded_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'archive_sha256':hashlib.sha256(b).hexdigest(),'archive_files':z.namelist(),
         'metadata':table(z,'Metadata_Indicator_')[:2]}
    return dat,economies,pub

if __name__=='__main__':
    dest=BASE/'wdi.csv'
    if dest.exists() and '--refresh' not in sys.argv:
        raise SystemExit('Snapshot already exists. Use --refresh deliberately in a separate copy to replace it.')
    data={}; info={}; keys=set()
    for label,code in CODES.items():
        data[label],meta,info[label]=get(code)
        print(label,info[label]['source_preamble'],len(meta),'non-aggregate economies',flush=True)
        if keys: assert keys==set(meta)
        keys=set(meta)
    def val(d,iso,y):
        return d.get(iso,{}).get(str(y),'')
    with dest.open('w',encoding='utf-8',newline='') as out:
        w=csv.writer(out)
        w.writerow(['iso3','economy','region','year',*CODES])
        for iso in sorted(keys):
            for y in range(1970,2025):
                w.writerow([iso,data['account'][iso]['Country Name'],meta[iso],y,*[val(d,iso,y) for d in data.values()]])
    info['wdi.csv_SHA256']=hashlib.sha256(dest.read_bytes()).hexdigest()
    (BASE/'sources.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
