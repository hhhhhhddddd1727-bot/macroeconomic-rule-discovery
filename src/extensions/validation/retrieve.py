"""Retrieve public ALFRED real-time histories, without overwriting the study snapshot.
Usage: python retrieve.py new_data
Inputs: official download form, known release dates only, no credentials.
"""
from urllib.request import build_opener, HTTPCookieProcessor
from urllib.parse import urlencode
from http.cookiejar import CookieJar
from pathlib import Path
from io import BytesIO
import sys, re, zipfile, hashlib
SERIES = ('PAYEMS','ICSA','CCSA','UNRATE')
MEMBER = 'obs._by_real-time_period.csv'
ROOT = Path(__file__).resolve().parent

def download(s,folder):
    zpath=folder/f'{s}_periods.zip'
    if zpath.exists(): raise FileExistsError(zpath)
    url = 'https://alfred.stlouisfed.org/series/downloaddata?seid='+s
    client=build_opener(HTTPCookieProcessor(CookieJar()))
    h=client.open(url,timeout=90).read().decode()
    sel=re.search(r'<select id="form_selected_vintage_dates" [^>]*>(.*?)</select>',h,re.S)
    if not sel: raise ValueError('No official vintage selector found')
    dates=[v for v in re.findall(r'value="([0-9]{4}-[0-9]{2}-[0-9]{2})"',sel[1]) if '2009-09-01'<=v<='2025-12-31']
    if not dates: raise ValueError('No ALFRED releases')
    frm={'form[units]':'lin','form[obs_start_date]':'1948-01-01' if s in ('PAYEMS','UNRATE') else '1967-01-07',
         'form[obs_end_date]':'2025-12-01','form[selected_vintage_dates][]':dates,'form[entered_vintage_dates]':'',
         'form[file_type]':'1','form[file_format]':'csv','form[download_data]':''}
    response=client.open(url,data=urlencode(frm,doseq=True).encode(),timeout=120).read()
    with zipfile.ZipFile(BytesIO(response)) as z:
        member=z.read(MEMBER)
        assert member.decode('utf-8-sig').splitlines()[0].replace('"','')==f'period_start_date,{s},realtime_start_date,realtime_end_date'
    with zpath.open('xb') as f: f.write(response)
    print(s,len(dates),'vintage choices; CSV SHA-256',hashlib.sha256(member).hexdigest())

if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'new_data'
    folder.mkdir(exist_ok=True)
    for name in (sys.argv[2:] or SERIES):
        assert name in SERIES
        download(name,folder)
