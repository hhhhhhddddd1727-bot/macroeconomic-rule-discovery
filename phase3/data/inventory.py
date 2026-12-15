"""Ancillary source audit. No model estimation or performance metrics.

Checks metadata across provider files and writes real historical values only to
local, ignored development slices. WDI T1 is independent of this script.
"""
from collections import Counter
import csv
from datetime import datetime
import io
import json
import math
import zipfile
import openpyxl
from fetch import LOCK, RAW, HERE, compare, fetch, digest
from wdi import reserved, CUT, START
from sources import WEOCODES

OUT = HERE/'private'
BIS3 = dict(AR='ARG',AT='AUT',AU='AUS',BE='BEL',BR='BRA',CA='CAN',CH='CHE',CL='CHL',
           CN='CHN',CO='COL',CZ='CZE',DE='DEU',DK='DNK',ES='ESP',FR='FRA',GB='GBR',
           GR='GRC',HK='HKG',HR='HRV',HU='HUN',ID='IDN',IL='ISR',IN='IND',IS='ISL',
           IT='ITA',JP='JPN',KR='KOR',KW='KWT',MA='MAR',MK='MKD',MX='MEX',MY='MYS',
           NL='NLD',NO='NOR',NZ='NZL',PE='PER',PH='PHL',PL='POL',PT='PRT',RO='ROU',
           RS='SRB',RU='RUS',SA='SAU',SE='SWE',TH='THA',TR='TUR',US='USA',ZA='ZAF')
WDI_ALIAS = dict(WBG='PSE',UVK='XKX',KOS='XKX',IMY='IMN',MFX='MAF')
SERIES = {'NGDP_RPCH':'gdp','PCPIPCH':'cpi','GGXCNL_NGDP':'balance','GGXWDG_NGDP':'debt'}


def checked(name):
    compare(name,fetch(name,False),json.loads(LOCK.read_bytes())[name])
    return RAW/name


def save(name,header,rows):
    dest=OUT/name
    with dest.open('w',encoding='utf8',newline='') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
    return {'name':name,'sha256':digest(dest.read_bytes()),'rows':len(rows),
            'columns':list(header),'end_year_cap':CUT}


def rates():
    annual,monthly,missing = {},set(),Counter()
    with zipfile.ZipFile(checked('cbpol.zip')) as z:
        name,=z.namelist()
        with z.open(name) as b:
            src=csv.reader(io.TextIOWrapper(b,encoding='utf-8-sig',newline=''))
            headers=[s.split(':')[0] for s in next(src)]
            if headers[3:9]!=['FREQ','REF_AREA','TIME_PERIOD','OBS_VALUE','UNIT_MEASURE','UNIT_MULT'] or headers[15:17]!=['OBS_STATUS','OBS_CONF']:
                raise ValueError('BIS schema change')
            for r in src:
                if r[3]!='M: Monthly':
                    continue
                if not(r[7].startswith('368:') and r[8].startswith('0:') and
                       r[16].startswith('F:') and 'End of period' in r[14]):
                    raise ValueError('BIS metadata change')
                k=r[4].split(':')[0]
                key=k,r[5]
                if key in monthly or k not in (*BIS3,'XM'):
                    raise ValueError('Duplicate or unrecognized BIS reference area')
                monthly.add(key)
                if r[15].startswith('M:'):
                    missing['marked_missing']+=1
                    continue
                if not r[15].startswith('A:'):
                    raise ValueError('Unrecognized observation flag')
                y,m=map(int,r[5].split('-'))
                if m!=12 or not START<=y<=CUT or k=='XM' or reserved(BIS3[k]):
                    continue
                v=float(r[6])
                if not math.isfinite(v):
                    raise ValueError('BIS non-finite observation')
                annual[BIS3[k],y]=v
    periods=sorted(t for k,t in monthly)
    return annual,{'source':'BIS:WS_CBPOL(1.0)','calendar_month_rows':len(monthly),
                  'reference_areas_including_XM':len(set(k for k,t in monthly)),
                  'first_calendar_month':periods[0],'last_calendar_month':periods[-1],
                  'development_decembers':len(annual),**missing}


def panel():
    policy,bis_meta=rates()
    ids=json.loads(checked('imf_countries.json').read_bytes())['countries']
    series,meta={},{}
    for code in WEOCODES[1:]:
        doc=json.loads(checked('imf_'+code+'.json').read_bytes())
        desc=doc['indicators'][code]
        if desc['dataset']!='WEO' or desc['projection-year']<=CUT:
            raise ValueError('Not WEO or development period includes forecasts')
        series[code]=doc['values'][code]
        meta[code]={k:v for k,v in desc.items() if k!='description'}
    if len(set(m['source'] for m in meta.values()))!=1:
        raise ValueError('WEO vintages do not align')
    counts=Counter()
    rows=[]
    active=set()
    for source in sorted(ids):
        k=WDI_ALIAS.get(source,source)
        if reserved(k):
            continue
        yr=range(START,CUT+1)
        if not any(str(y) in series[c].get(source,{}) for c in SERIES for y in yr):
            continue
        if k in active:
            raise ValueError('IMF aliasing collision')
        active.add(k)
        for y in yr:
            obs={nm:series[c].get(source,{}).get(str(y)) for c,nm in SERIES.items()}
            obs['policy_dec']=policy.get((k,y))
            for nm,v in obs.items():
                if v is not None:
                    if not math.isfinite(v):
                        raise ValueError('IMF nonfinite observation')
                    counts[nm]+=1
            counts['all_imf']+=int(all(obs[key] is not None for key in SERIES.values()))
            counts['all_with_policy']+=int(all(v is not None for v in obs.values()))
            rows.append((k,source,y,*obs.values()))
    summary=save('fiscal_dev.csv',['iso3','imf_code','year',*SERIES.values(),'policy_dec'],rows)
    return {'imf':meta,'bis':bis_meta,'development':dict(economies=len(active),coverage=dict(counts),**summary)}


def from_sheet(name,sheet,columns):
    w=openpyxl.load_workbook(checked(name+'.xlsx'),read_only=True,data_only=True)
    rows=[]
    dates=[]
    keys=set()
    missing=Counter()
    it=w[sheet].iter_rows(values_only=True,max_col=48)
    header=next(it)
    indices={field:header.index(field) for field in columns}
    for r in it:
        if not r[0]:
            continue
        dt=r[0] if isinstance(r[0],datetime) else datetime.strptime(r[0],'%d/%m/%Y')
        day=dt.date().isoformat()
        event_time=r[1] if name=='bs' else ''
        key=(day,event_time)
        if key in keys or (dates and day<dates[-1]):
            raise ValueError('Nonunique or misordered event key')
        keys.add(key)
        dates.append(day)
        if dt.year>CUT:
            continue
        record=[]
        for field,j in indices.items():
            v=r[j]
            if v in (None,'NA'):
                missing[field]+=1
                record.append(None)
            elif math.isfinite(v):
                # USMPD yields are pp; EA-MPD rates already in bp.
                # Bauer–Swanson instrument left on original source scale.
                record.append(v*100 if name=='usmpd' else v)
            else:
                raise ValueError('Nonfinite event value')
        rows.append((day,event_time,*record))
    w.close()
    hdr=['date','bs_time',*[c+('_bp' if name!='bs' else '') for c in columns]]
    summary=save(name+'_dev.csv',hdr,rows)
    return {'sheet':sheet,'events':len(keys),'days':len(set(dates)),'first':dates[0],'last':dates[-1],
            'development':dict(missing=dict(missing),**summary)}


if __name__=='__main__':
    records=panel()
    records['usmpd']=from_sheet('usmpd','Statements',['MP1','MP2','ED4','UST2Y','UST10Y'])
    records['eampd']=from_sheet('eampd','Press Release Window',['OIS_1M','OIS_1Y','OIS_2Y'])
    records['bs']=from_sheet('bs','FOMC (update 2023)',['MPS','MPS_ORTH'])
    path=OUT/'inventory.json'
    path.write_text(json.dumps(records,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(path.name,digest(path.read_bytes()))
