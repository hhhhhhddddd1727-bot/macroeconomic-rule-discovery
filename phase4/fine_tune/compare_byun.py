"""Read Byun et al. (2026), Fig. 2, and compute an explicitly non-exact USMPD analogue.

This file only compares the published single-contract scatter regression and a
reported event, not the Phase IV cross-contract estimand. Source data stay local.
"""
import hashlib
import io
import json
import re
import statistics as st
import sys
import zipfile
import zlib
from pathlib import Path
from urllib.request import urlopen

from openpyxl import load_workbook
from scipy.stats import t

ROOT = Path(__file__).resolve().parent
FEDS = 'https://www.federalreserve.gov/econres/feds/files/'
HASHES = {
    '2026029pap.pdf': 'b7b10fd4e8fe690a87a19c321bfa4e11bd56355ece21352bce89645110c55d7c',
    'feds2026029.zip': '41e37edb2adc0280afa1437c098c40b468519835c62fc1579dfcd216e4c3f4c9',
    'USMPD.xlsx': '5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae',
}


def checked(name, path):
    if path.is_file():
        raw = path.read_bytes()
    elif name == 'USMPD.xlsx':
        raise FileNotFoundError('Supply the pinned USMPD workbook as the first argument.')
    else:
        with urlopen(FEDS + name, timeout=45) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != HASHES[name]:
        raise ValueError('Edition changed for ' + name + '; do not silently mix vintages.')
    return raw


def read_figure(raw):
    # Specific to this hash: Fig. 2 is the 2400x1800 DeviceRGB XObject 38.
    # Decode only its image, not any embedded PDF code.
    start = raw.index(b'\r38 0 obj\r')
    head, data = raw[start:].split(b'stream\r\n', 1)
    if not all(k in head for k in (b'/Width 2400', b'/Height 1800', b'/DeviceRGB', b'/FlateDecode')):
        raise ValueError('Figure format mismatch')
    n = int(re.search(rb'/Length (\d+)', head)[1])
    pixels = zlib.decompress(data[:n])
    if len(pixels) != 2400 * 1800 * 3:
        raise ValueError('Figure size mismatch')

    def rgb(x, y):
        p = (2400*y + x)*3
        return pixels[p:p+3]

    # Adjacent ticks each span 0.1 graph units. Locate their centers on the
    # original bitmap. Common unit scaling on both axes cancels in a slope.
    def black(x, y):
        return max(rgb(x,y)) < 100
    xt = [st.mean(i for i in range(x-8, x+9) if black(i, 1599)) for x in (250,779,1308,1837,2366)]
    yt = [st.mean(i for i in range(y-8, y+9) if black(240, i)) for y in (32,403,774,1145,1516)]
    conversion = (xt[-1]-xt[0])/(yt[-1]-yt[0])

    def center(x0, x1, y0, y1, color):
        # Patches near both ends, away from same-color observations. The
        # gray confidence-band overlay changes the left blue segment's RGB.
        xy = [(x,y) for x in range(x0,x1) for y in range(y0,y1)
              if rgb(x,y) == bytes(color)]
        if len(xy) < 300:
            raise ValueError('Not enough line pixels')
        return tuple(map(st.mean, zip(*xy)))

    patches = {
        'Bernanke_Yellen': [(765,915,777,839,[80,132,169]), (1650,1725,711,748,[31,119,180])],
        'Powell': [(305,740,842,889,[214,39,40]), (1800,2155,834,880,[214,39,40])],
    }
    out = {}
    for label, pair in patches.items():
        (x1, y1), (x2, y2) = [center(*patch) for patch in pair]
        out[label] = {
            'approx_plotted_slope': round(conversion * (y1-y2)/(x2-x1), 4),
            'two_pixel_vertical_slope_sensitivity': round(2*conversion/(x2-x1), 4),
        }
    return out


def read_public(raw):
    book = load_workbook(io.BytesIO(raw), data_only=True, read_only=True)

    def rates(sheet):
        rows = iter(book[sheet].values)
        j = next(rows).index('ED4')
        vals = {}
        for row in rows:
            if not row[0] or row[j] is None:
                continue
            date = row[0].date().isoformat()
            if date in vals:
                raise ValueError('Repeated date in ' + sheet)
            vals[date] = 100*row[j]
        return vals

    S, P = rates('Statements'), rates('Press Conferences')
    book.close()
    available = sorted(d for d in S.keys() & P.keys() if '2011-04-01' <= d <= '2025-04-30')
    # Appendix A explicitly excludes Sunday March 15; keep March 3 emergency
    # observations in this descriptive comparison rather than trimming ex post.
    sample = [d for d in available if d != '2020-03-15']

    def fit(dates):
        x = [S[d] for d in dates]
        y = [P[d] for d in dates]
        a = [v-st.mean(x) for v in x]
        b = [v-st.mean(y) for v in y]
        n = len(a)
        ss = sum(v*v for v in a)
        slope = sum(u*v for u,v in zip(a,b))/ss
        err = [(v-slope*u)/(1-1/n-u*u/ss) for u,v in zip(a,b)]
        se = sum((u*e/ss)**2 for u,e in zip(a,err))**0.5
        half = se*t.ppf(.95,n-2)
        return {'n':n, 'first':dates[0], 'last':dates[-1],
                'slope':round(slope,6), 'intercept_bp':round(st.mean(y)-slope*st.mean(x),6),
                'own_HC3_t90':[round(float(v),6) for v in (slope-half,slope+half)]}
    return {
        'matched_before_Sunday_exclusion':len(available),
        'Bernanke_Yellen':fit([d for d in sample if d < '2018-02-01']),
        'Powell':fit([d for d in sample if d >= '2018-02-01']),
        '2019_through_April_2025_subset':fit([d for d in sample if d >= '2019-01-01']),
        '2022-06-15_ED4_bp':{k:round(rates_map['2022-06-15'],6)
                             for k,rates_map in [('statement',S),('press',P)]},
    }


if __name__ == '__main__':
    workbook = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'data/private/USMPD.xlsx'
    source = Path(sys.argv[2]) if len(sys.argv)>2 else workbook.parent
    article = checked('2026029pap.pdf',source/'2026029pap.pdf')
    archive = checked('feds2026029.zip',source/'feds2026029.zip')
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        entries = sorted(z.namelist())
    results = {
        'classification':'Figure readback and different-window public comparison, not an exact replication',
        'sha256':HASHES,
        'accessible_zip_members':entries,
        'Byun_Figure_2_raster_readback':read_figure(article),
        'USMPD_analogue_only':read_public(checked('USMPD.xlsx',workbook)),
    }
    print(json.dumps(results, indent=2, sort_keys=True))
