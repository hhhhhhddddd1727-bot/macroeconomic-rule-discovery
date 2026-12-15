from pathlib import Path
import datetime, hashlib, io, json
import pandas as pd
from urllib.parse import urlencode
from urllib.request import urlopen
base=Path(__file__).resolve().parent
end='2019-12-01'
codes={'unemployed':'UNEMPLOY','labor_force':'CLF16OV','temp':'LNS13023653'}
data={}
records=[]
for name,code in codes.items():
    url='https://fred.stlouisfed.org/graph/fredgraph.csv'
    params={'id':code,'cosd':'1994-01-01','coed':end}
    href=url+"?"+urlencode(params)
    with urlopen(href,timeout=45) as res: content=res.read()
    tab=pd.read_csv(io.BytesIO(content),index_col=0,parse_dates=True)
    assert list(tab)==[code] and len(tab)>=310 and tab.index.is_unique and tab.index.max()<=pd.Timestamp(end)
    tab.to_csv(base/'raw'/f'{code}.csv')
    data[name]=pd.to_numeric(tab[code],errors='coerce')
    records.append({'series':code,'original_provider':'BLS CPS; retrieved from FRED','frequency':'monthly','units':'thousands, seasonally adjusted','source':href,'metadata':'https://fred.stlouisfed.org/series/'+code,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':hashlib.sha256(content).hexdigest(),'first':str(tab.index.min().date()),'last':str(tab.index.max().date()),'n':len(tab)})
pd.DataFrame(data).asfreq('MS').to_csv(base/'raw'/'us_discovery.csv')
(base/'raw'/'manifest.json').write_text(json.dumps(records,indent=2)+'\n')
