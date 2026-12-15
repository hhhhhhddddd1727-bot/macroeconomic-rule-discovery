"""Fetch only the Jan 1994 to Dec 2019 US observations required by the frozen design."""
from pathlib import Path
import csv, datetime as dt, hashlib, io, json, re, urllib.parse, urllib.request
import pandas as pd
HERE = Path(__file__).resolve().parent
CODES = {"UNEMPLOY":"Unemployed persons", "CLF16OV":"Civilian labor force", "UEMP15OV":"Unemployed, 15 weeks and over", "UEMP27OV":"Unemployed, 27 weeks and over"}
START = "1994-01-01"
END = "2019-12-01"
def main():
    assert hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest()==(HERE/"protocol.sha256").read_text().split()[0]
    raw=HERE/"raw";raw.mkdir(exist_ok=True)
    meta=[]
    for code,label in CODES.items():
        query=urllib.parse.urlencode({"id":code,"cosd":START,"coed":END})
        href="https://fred.stlouisfed.org/graph/fredgraph.csv?"+query
        print("Requesting",href,flush=True)
        with urllib.request.urlopen(href,timeout=60) as f:
            data=f.read()
        # Reject unexpected dates, before parsing any numeric observations or writing observations to disk.
        dated=list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))
        assert dated[0]==["observation_date",code] and len(dated)==313
        expected=pd.date_range(START,END,freq="MS").strftime("%Y-%m-%d").tolist()
        assert [r[0] for r in dated[1:]]==expected
        assert all(len(r)==2 and float(r[1])>0 for r in dated[1:])
        (raw/(code+".csv")).write_bytes(data)
        meta.append({"code":code,"description":label,"provider":"U.S. Bureau of Labor Statistics, Current Population Survey via FRED","units":"thousands, seasonally adjusted","frequency":"monthly","start":START,"end":END,"rows":len(dated)-1,"source":href,"retrieved_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"sha256":hashlib.sha256(data).hexdigest()})
    (raw/"manifest.json").write_text(json.dumps(meta,indent=2)+"\n")
if __name__=="__main__":main()
