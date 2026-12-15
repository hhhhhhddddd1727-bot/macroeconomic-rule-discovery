"""Independent challenges using previously scored development panels only."""
import csv
from pathlib import Path
import io
import json
import math
import zipfile
from hashlib import sha256
import numpy as np
import pandas as pd
from challenge import BASE, HERE, check_frame, digest, donor_test, losses, require, save, withheld


def posthoc_unit_gain(d):
    """Diagnostic, not a request to remove influential units."""
    gains = (d.y-d.match).abs()-(d.y-d.new).abs()
    groups = gains.groupby(d.unit)
    value = groups.sum().sort_values()
    count = groups.size()
    net = gains.sum()
    n = len(d)
    exc = (net-value)/(n-count)
    return {
        'description':'Pooled MAE gain contributions by evaluation unit, no refitting',
        'n_positive':int((value > 0).sum()), 'n_negative':int((value < 0).sum()),
        'top_five': (value.tail(5).iloc[::-1]/n).to_dict(),
        'bottom_five': (value.head(5)/n).to_dict(),
        'top_five_share_of_net': float(value.tail(5).sum()/net) if net else None,
        'loo_unit_gain_range':[float(exc.min()),float(exc.max())]
    }


def composition():
    loc = BASE/'structural'/'results'
    fits = pd.read_csv(loc/'gates.csv').set_index('variant')
    raw = pd.read_csv(loc/'development.csv', keep_default_na=False)
    result = {}
    for key in ['B1','B2']:
        d = raw.loc[raw.variant == key].rename(columns={
            'origin':'t','actual':'y','matched':'match','candidate':'new','ablation':'neutral'
        }).copy()
        check_frame(d, 1992, 2003)
        require((d.target == d.t + 3).all() and not d.unit.apply(withheld).any(),
                'Origin or country mismatch')
        require((d.exposure*fits.loc[key, 'coefficient']-(d.new-d.neutral)).abs().max()<1e-10,
                'Fitted contribution mismatch')
        d['active'] = d.exposure.abs() > 1e-10
        result[key] = {'losses':losses(d, 3, False), 'donor':donor_test(d,False),
                       'country_influence':posthoc_unit_gain(d)}
        index = d.set_index(['unit','t'])
        if key == 'B1':
            b1 = index
        else:
            require(index[['y','match']].equals(b1[['y','match']]), 'B1/B2 supports differ')
    return result


def mirror(src):
    """Post-hoc identity and orientation checks; no alternative model selection."""
    from openpyxl import load_workbook
    from challenge import PWT
    require(digest(src) == PWT, 'Different PWT')
    book = load_workbook(src, read_only=True, data_only=True)
    rows = book['Data'].values
    ix = {k:i for i,k in enumerate(next(rows))}
    observed = {}
    for row in rows:
        iso, year = row[ix['countrycode']], row[ix['year']]
        if not isinstance(year, int) or not 1989 <= year <= 2003 or not iso or withheld(iso):
            continue
        observed[iso,year] = row[ix['emp']]
    book.close()
    loc = BASE/'structural'/'results'
    raw = pd.read_csv(loc/'development.csv')
    x = raw.loc[raw.variant=='B1'].copy()
    b = pd.read_csv(loc/'gates.csv').set_index('variant').loc['B1','coefficient']
    e = np.array([100/3*math.log(observed[r.unit,r.origin]/observed[r.unit,r.origin-3])
                  for r in x.itertuples()])
    p = x.naive.to_numpy()
    w = np.minimum(np.maximum(p,0),np.maximum(-e,0))
    mirror = np.minimum(np.maximum(-p,0),np.maximum(e,0))
    sum_hinge = np.maximum(p,0)+np.maximum(e,0)-np.maximum(p+e,0)
    ref = x.ablation.to_numpy()
    mref = ref + b*sum_hinge
    own = x.candidate.to_numpy()
    alt = mref - b*mirror
    require(np.max(abs(own-alt)) < 1e-10 and np.max(abs(x.exposure-w)) < 1e-10,
            'Mirror identity or exposure mismatch')
    yy = x.actual.to_numpy()
    gain = np.abs(x.matched.to_numpy()-yy)-np.abs(own-yy)
    return {
        'max_W_discrepancy':float(np.max(abs(x.exposure-w))),
        'max_identity_discrepancy':float(np.max(abs(w + mirror - sum_hinge))),
        'max_equivalent_forecast_discrepancy':float(np.max(abs(own-alt))),
        'full_mae':float(np.abs(own-yy).mean()), 'original_neutral_mae':float(np.abs(ref-yy).mean()),
        'mirror_neutral_mae':float(np.abs(mref-yy).mean()),
        'W_slope':float(b),'mirror_slope':-float(b),
        'support_breakdown':{
            k:{'n':int(ix.sum()),'conditional_gain':float(gain[ix].mean()),
               'gain_contribution':float(gain[ix].sum()/len(yy))}
            for k,ix in [('W_active',w>0), ('mirror_active',mirror>0),
                         ('same_sign_or_zero',(mirror==0)&(w==0))]}
    }


def monetary():
    raw = pd.read_csv(BASE/'monetary'/'results'/'development.csv')
    x = pd.PeriodIndex(raw.origin, freq='Q')
    require((x+4 == pd.PeriodIndex(raw.target_end,freq='Q')).all(), 'Bad horizon')
    require((raw.n_fit == np.arange(74,74+len(raw))).all(), 'Incorrect expanding fit size')
    result = {}
    for key in ['A1','A2']:
        d = pd.DataFrame(dict(
            unit='USA', t=x.year*4 + x.quarter-1, y=raw.actual, match=raw.matched,
            neutral=raw[key+'_neutral'], new=raw[key], active=raw[key+'_active'].astype(bool),
            slope=raw[key+'_slope'], macro=raw.macro)).sort_values('t')
        check_frame(d, 1996*4, 2014*4-1)
        require((d.slope != 0).all(), 'Cannot reconstruct signal from zero slopes')
        s = losses(d, 4, False)
        s['matched_gain_delete_horizon_block_by_first_origin'] = {
            str(int(t)//4)+'Q'+str(int(t)%4+1):g for t,g in
            s['matched_gain_delete_horizon_block_by_first_origin'].items()}
        delta = d.new-d.neutral
        q = (delta/d.slope).shift(4)
        eligible = q.notna()
        def mae(p):
            return float((d.y[eligible]-p[eligible]).abs().mean())
        result[key] = {'losses':s, 'stale': {
            'common_rows':int(eligible.sum()),
            'own_mae':mae(d.new),'matched_mae':mae(d.match), 'macro_mae':mae(d.macro),
            'lagged_contribution_mae':mae(d.neutral+delta.shift(4)),
            'lagged_exposure_at_current_slope_mae':mae(d.neutral+q*d.slope)}}
    return result


def fx():
    """Use only exposure histories at score time; never consult future labels."""
    loc = BASE/'coordinator'
    summary = json.loads((loc/'results'/'exchange_screen.json').read_text())
    raw = pd.read_csv(loc/'results'/'exchange_development_forecasts.csv')
    d = raw.rename(columns={'country':'unit', 'year':'t', 'target':'y', 'controls':'match', 'net':'new'})
    check_frame(d, 1992, 2006)
    ids = set(d.unit)
    require(not any(sha256(('phase3:'+u).encode()).digest()[0]<64 for u in ids),
            'Unscheduled reserved unit')
    table = {}
    for source in summary['sources']:
        code = source['code']
        if code not in ['PA.NUS.FCRF','NE.IMP.GNFS.ZS','NE.EXP.GNFS.ZS']:
            continue
        with zipfile.ZipFile(loc/'raw_fx'/(code+'.zip')) as z:
            m, = [n for n in z.namelist() if n.startswith('API_') and n.endswith('.csv')]
            content = z.read(m)
            require(sha256(content).hexdigest() == source['primary_member_sha256'], 'WDI changed')
        f = io.StringIO(content.decode('utf-8-sig'))
        for line in f:
            if 'Country Name' in line and 'Country Code' in line:
                break
        table[code] = {r['Country Code']:r for r in csv.DictReader(f, fieldnames=next(csv.reader([line])))
                       if r['Country Code'] in ids}
    ex = []
    for r in d.itertuples():
        quotes = table['PA.NUS.FCRF'][r.unit]
        rate = np.clip(100*math.log(float(quotes[str(r.t)])/float(quotes[str(r.t-1)])), -50, 50)
        def share(k):
            values = table[k][r.unit]
            return np.clip(sum(float(values[str(r.t-i)]) for i in (1,2,3))/300, 0, 2)
        ex.append(rate * (share('NE.IMP.GNFS.ZS') - share('NE.EXP.GNFS.ZS')))
    d['neutral'] = d.new - np.array(ex)*summary['fitted']['net']['coefs']['net_term']
    d['active'] = np.abs(ex) > 1e-10
    return {'losses':losses(d,1,True), 'donor':donor_test(d,True)}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pwt',type=Path,
                        default=BASE/'data'/'private'/'raw'/'pwt110.xlsx')
    args = parser.parse_args()
    require(digest(HERE/'diagnostic_design.md') ==
            (HERE/'diagnostic_design.sha256').read_text().split()[0], 'Design changed')
    save('A', monetary())
    save('B', composition())
    save('B1_orientation', mirror(args.pwt))
    save('C02', fx())
