from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,build_opener,HTTPCookieProcessor
from http.cookiejar import CookieJar
from urllib.parse import urlencode
import re,io,zipfile,datetime,csv,json,time,hashlib,sys
ROOT=Path(__file__).resolve().parent
GROUPS={
 "flows":['LNS'+str(i)+'00000' for i in range(170,182)],
 "stocks":['LNS'+str(i)+'00000' for i in range(182,185)]+['CE16OV','UNEMPLOY','LNS15000000','CLF16OV','UNRATE'],
 "duration":['UEMPLT5','UEMP5TO14','UEMP15T26','UEMP27OV','UEMPMEAN','UEMPMED'],
 "duration15":['UEMP15OV'],
 "jolts":['JTS'+s+t for s in ('JO','HI','QU','LD','TS','OS') for t in ('L','R')]}
raw=ROOT/'snapshot'
vint=ROOT/'periods'
MEMBER='obs._by_real-time_period.csv'
def fred(fname):
 ids=GROUPS[fname]
 u='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+','.join(ids)
 dst=raw/(fname+'.csv')
 if dst.exists(): return
 with urlopen(u,timeout=100) as f:
  b=f.read()
 rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))
 assert rows[0]==['observation_date']+ids,rows[0]
 assert all(len(r)==len(ids)+1 for r in rows)
 with dst.open('xb') as f:f.write(b)
 print(fname,len(rows)-1,rows[1][0],rows[-1][0],flush=True)
def alfred(sym):
 dst=vint/(sym+'.zip')
 if dst.exists():return
 u='https://alfred.stlouisfed.org/series/downloaddata?seid='+sym
 op=build_opener(HTTPCookieProcessor(CookieJar()))
 h=op.open(u,timeout=80).read().decode()
 f=re.search(r'<select id="form_selected_vintage_dates" [^>]*>(.*?)</select>',h,flags=re.S)
 if not f:raise ValueError('No ALFRED vintage menu.')
 vts=re.findall(r'value="(\d{4}-\d{2}-\d{2})"',f[1])
 vs=[d for d in vts if '1990-01-01'<=d<='2026-12-15']
 if not vs: raise ValueError('No ALFRED vintage dates.')
 start,end=[re.search(r'<input [^>]*id="form_obs_'+k+r'_date" [^>]*value="([^"]*)"',h)[1] for k in ('start','end')]
 fields={'form[units]':'lin','form[obs_start_date]':start,'form[obs_end_date]':min(end,'2026-11-01'),'form[selected_vintage_dates][]':vs,'form[entered_vintage_dates]':'','form[file_type]':'1','form[file_format]':'csv','form[download_data]':''}
 b=op.open(u,data=urlencode(fields,doseq=True).encode(),timeout=110).read()
 if not b.startswith(b'PK'):
  errors=[s.strip() for s in re.sub('<[^>]*>',' ',b.decode('utf-8',errors='ignore')).splitlines() if re.search('cannot|must be|must not|invalid date|not valid|less than|series start',s,re.I)]
  raise ValueError('Download was not a ZIP: '+str(errors[:3]))
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  rows=list(csv.reader(io.StringIO(z.read(MEMBER).decode('utf-8-sig'))))
  assert rows[0]==['period_start_date',sym,'realtime_start_date','realtime_end_date']
 print(sym,'archive starts',vts[0],'vintage span requested',vs[0],vs[-1],'period rows',len(rows)-1,'obs span',rows[1][0],rows[-1][0],flush=True)
 with dst.open('xb') as f:f.write(b)
def run(pair):
 fn,query=pair
 try:
  fn(query)
 except Exception as e:
  print('ERROR',fn.__name__,query,str(e),flush=True)
 time.sleep(1)
if __name__=='__main__':
 raw.mkdir(exist_ok=True);vint.mkdir(exist_ok=True)
 if len(sys.argv)>1:tasks=[(alfred,s) for s in sys.argv[1:]]
 else:
  priority=['LNS17100000','UEMPLT5','JTSJOL','LNS17400000','LNS17500000','LNS17600000','LNS17900000','JTSHIL','JTSLDL','JTSQUL','UEMP5TO14','UEMP15T26','UEMP27OV','LNS17000000','LNS17200000','LNS17800000','LNS18000000','UNRATE','UNEMPLOY','CLF16OV']
  order=priority+[s for ids in GROUPS.values() for s in ids if s not in priority]
  tasks=[(fred,k) for k in GROUPS]+[(alfred,s) for s in order]
 with ThreadPoolExecutor(3) as ex:list(ex.map(run,tasks))
