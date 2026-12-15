"""Rebuild the cross-country input panel. Python 3.10+, openpyxl 3.1+.
Run python build.py from any working directory. Supply --fetch to retrieve missing sources.
No forecasting or fitting is performed. See SOURCES.md before use or redistribution.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math,zipfile
from collections import defaultdict
from pathlib import Path
from urllib.request import urlopen
import openpyxl
ROOT=Path(__file__).resolve().parent
IMF='https://www.imf.org/external/datamapper/api/v2/'
SYMS={'NGDP_RPCH':'gdp_growth','PCPIPCH':'inflation','LUR':'unemployment'}
OE_CODES=['CA','DE','FR','GB','IT','JP','US','AU','AT','ES','NL','SE']
OE_SERIES=['LRHUTTTT'+k+'M156S' for k in OE_CODES]
URLS={'imf_sources/'+k+'.json':IMF+k for k in ['countries',*SYMS]}
URLS.update({'intl_sources/BIS_DSR.zip':'https://data.bis.org/static/bulk/WS_DSR_csv_flat.zip',
             'intl_sources/BIS_GAP.zip':'https://data.bis.org/static/bulk/WS_CREDIT_GAP_csv_flat.zip',
             'intl_sources/PWT110.xlsx':'https://dataverse.nl/api/access/datafile/554105',
             'intl_sources/OECD_FRED.csv':'https://fred.stlouisfed.org/graph/fredgraph.csv?id='+','.join(OE_SERIES)})
CODE=dict(AR='ARG',AT='AUT',AU='AUS',BE='BEL',BR='BRA',CA='CAN',CH='CHE',CL='CHL',
          CN='CHN',CO='COL',CZ='CZE',DE='DEU',DK='DNK',ES='ESP',FI='FIN',FR='FRA',
          GB='GBR',GR='GRC',HK='HKG',HU='HUN',ID='IDN',IE='IRL',IL='ISR',IN='IND',
          IT='ITA',JP='JPN',KR='KOR',LU='LUX',MX='MEX',MY='MYS',NL='NLD',NO='NOR',
          NZ='NZL',PL='POL',PT='PRT',RU='RUS',SA='SAU',SE='SWE',SG='SGP',TH='THA',
          TR='TUR',US='USA',ZA='ZAF')
YEARS=range(1980,2025)
OUT={}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get_inputs(fetch):
    previous=ROOT/'checks.json'
    expected=json.loads(previous.read_text(encoding='utf-8'))['raw'] if previous.exists() else {}
    meta={}
    for name,url in URLS.items():
        path=ROOT/name
        if not path.exists() and fetch:
            path.parent.mkdir(exist_ok=True)
            with urlopen(url,timeout=135) as response:
                assert response.status==200
                raw=response.read()
            with path.open('xb') as f:f.write(raw)
        if not path.exists():
            raise FileNotFoundError(f"{name} missing; fetch it with --fetch or restore the snapshot.")
        sha=digest(path)
        meta[name]={'sha256':sha,'bytes':path.stat().st_size,'url':url}
        if name in expected and sha!=expected[name]['sha256']:
            raise ValueError(f"Different snapshot: {name}. Review before rebuilding separately.")
    return meta
def grid():
    def get(k):return json.loads((ROOT/'imf_sources'/(k+'.json')).read_text(encoding='utf-8'))
    cc=get('countries')['countries']
    data={}; refs={}
    for k in SYMS:
        j=get(k); assert j['api']['version']=='2'
        m=j['indicators'][k]
        assert m['dataset']=='WEO' and m['projection-year']>max(YEARS)
        refs[k]={i:m[i] for i in ('source','unit','projection-year','last-modified')}
        data[k]=j['values'][k]
    assert len({d['source'] for d in refs.values()})==1
    ids=sorted({c for t in data.values() for c,yr in t.items() if c in cc and
                any(str(y) in yr for y in YEARS)})
    assert len(set(cc[c]['label'] for c in ids))==len(ids)
    panel={}
    for c in ids:
        for y in YEARS:
            row={'iso3':c,'year':y,'economy':cc[c]['label']}
            row.update({nm:data[k].get(c,{}).get(str(y)) for k,nm in SYMS.items()})
            panel[c,y]=row
    return panel,refs
def bis(panel):
    def get(stem):
        with zipfile.ZipFile(ROOT/'intl_sources'/('BIS_'+stem+'.zip')) as z:
            assert len(z.namelist())==1 and z.testzip() is None
            raw=z.read(z.namelist()[0]).decode('utf-8-sig')
        for r in csv.DictReader(io.StringIO(raw)):
            yield {k.split(':')[0]:v for k,v in r.items()}
    qq=defaultdict(dict)
    for stem in ('GAP','DSR'):
        for r in get(stem):
            iso2=r['BORROWERS_CTY'].split(':')[0]
            if iso2=='XM':continue # euro area, an aggregate
            k=CODE[iso2];tp=r['TIME_PERIOD']
            y=int(tp[:4])
            if y not in YEARS:continue
            assert r['FREQ'].startswith('Q:') and r['OBS_STATUS'].startswith('A:')
            assert r['OBS_CONF'].startswith('F:') and r['UNIT_MULT'].startswith('0:')
            if stem=='GAP':
                assert r['TC_BORROWERS'].startswith('P:') and r['TC_LENDERS'].startswith('A:')
                field={'A':'credit_ratio','B':'credit_trend','C':'credit_gap'}[r['CG_DTYPE'][0]]
            else:
                field={'P':'private_dsr','H':'household_dsr','N':'company_dsr'}[r['DSR_BORROWERS'][0]]
            assert field not in qq[k,tp]
            qq[k,tp][field]=float(r['OBS_VALUE'])
    errors=[]
    for (k,tp),r in qq.items():
        if 'credit_gap' in r:
            errors.append(abs(r['credit_gap']-(r['credit_ratio']-r['credit_trend'])))
        if tp.endswith('Q4'):
            panel[k,int(tp[:4])].update({f+'_q4':v for f,v in r.items()})
    assert max(errors)<0.00021
    rows=[{'iso3':k,'quarter':tp,**qq[k,tp]} for k,tp in sorted(qq)]
    write('bis_quarterly.csv',rows,['iso3','quarter','credit_ratio','credit_trend',
                                    'credit_gap','private_dsr','household_dsr','company_dsr'])
    return {'quarters_with_gap':len(errors),'worst_abs_rounding_error':max(errors)}
PWT_VARS=['rgdpna','pop','emp','avh','hc','rtfpna','rnna']
def pwt(panel):
    b=openpyxl.load_workbook(ROOT/'intl_sources/PWT110.xlsx',read_only=True,data_only=True)
    assert next(b['Info'].values)[0]=='Penn World Table, version 11.0'
    sheet=b['Data']; sheet.reset_dimensions()
    src=sheet.iter_rows(values_only=True)
    header=next(src)
    codes=set(); omitted=set(); seen=set()
    for line in src:
        if not line or not line[0]:continue
        r=dict(zip(header,line))
        k=r['countrycode']
        y=int(r['year'])
        assert (k,y) not in seen and 1950<=y<=2023
        seen.add((k,y));codes.add(k)
        if y not in YEARS:continue
        if (k,y) not in panel:omitted.add(k);continue
        panel[k,y].update({'pwt_'+nm:r[nm] for nm in PWT_VARS})
    b.close()
    assert len(codes)==185 and max(y for k,y in seen)==2023
    return {'source_country_codes':len(codes),'raw_country_year_keys':len(seen),
            'unmatched_codes_by_design':sorted(omitted)}
def oecd(panel):
    years=defaultdict(dict)
    with (ROOT/'intl_sources/OECD_FRED.csv').open(encoding='utf-8-sig') as inp:
        src=csv.DictReader(inp)
        assert src.fieldnames==['observation_date']+OE_SERIES
        for row in src:
            y,m,first=map(int,row['observation_date'].split('-'));assert first==1
            if y not in YEARS:continue
            for iso2,col in zip(OE_CODES,OE_SERIES):
                if not row[col] or row[col]=='.':continue
                k=CODE[iso2]
                assert m not in years[k,y] and 1<=m<=12
                years[k,y][m]=float(row[col])
    for key,ms in years.items():
        assert min(ms.values())>=0 and max(ms.values())<=100
        if len(ms)==12:
            panel[key]['oecd_u_mean']=sum(ms.values())/12
        for m in (6,12):
            if m in ms:panel[key][f'oecd_u_m{m:02}']=ms[m]
    return {'monthly_values':sum(map(len,years.values())),
            'complete_years':sum(len(v)==12 for v in years.values())}
def write(name,rows,fields):
    path=ROOT/name
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader();w.writerows(rows)
    measures=[v for v in fields if v not in ('iso3','year','quarter','economy')]
    for r in rows:
        assert all(math.isfinite(r[v]) for v in measures if r.get(v) is not None)
    OUT[name]={'sha256':digest(path),'rows':len(rows),'economies':len({r['iso3'] for r in rows}),
        'coverage':{nm:{'values':sum(r.get(nm) is not None for r in rows),
                       'economies':len({r['iso3'] for r in rows if r.get(nm) is not None})}
                    for nm in measures}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--fetch', action='store_true')
    raw=get_inputs(p.parse_args().fetch)
    data,refs=grid()
    audit={'raw':raw,'IMF_metadata':refs,'BIS':bis(data),'PWT':pwt(data),'OECD':oecd(data)}
    rows=list(data.values())
    assert len(rows)==len(YEARS)*len({r['iso3'] for r in rows})
    assert all(0<=r['unemployment']<=100 for r in rows if r['unemployment'] is not None)
    write('annual.csv',rows,['iso3','year','economy',*SYMS.values(),'credit_gap_q4',
        'credit_ratio_q4','credit_trend_q4','private_dsr_q4','household_dsr_q4',
        'company_dsr_q4',*['pwt_'+s for s in PWT_VARS],'oecd_u_mean','oecd_u_m06','oecd_u_m12'])
    audit['joint_rows']={'+'.join(f):sum(all(r.get(k) is not None for k in f) for r in rows)
        for f in [list(SYMS.values()),['gdp_growth','credit_gap_q4','private_dsr_q4'],
                  ['gdp_growth','pwt_rgdpna'],['unemployment','oecd_u_mean']]}
    audit['products']=OUT
    (ROOT/'checks.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in audit.items() if k not in ('raw','IMF_metadata')},indent=2))
if __name__=='__main__':main()

