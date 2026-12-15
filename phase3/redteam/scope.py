"""Post hoc scope diagnostics: no refits, selection or new holdout scores."""
import json
import numpy as np
import pandas as pd
from challenge import BASE, digest, require, save, check_frame, weights, sha256


def selective_coverage():
    df = pd.read_csv(BASE/'structural'/'results'/'development.csv').query("variant == 'B1'").copy()
    # Analyst list, not a regional designation imposed by a data provider.
    # Former USSR, other Central/East European and former Yugoslav economies.
    group = set(('ARM AZE BLR EST GEO KAZ KGZ LVA LTU MDA RUS TJK TKM UKR UZB '
                 'ALB BGR BIH CZE HRV HUN MKD MNE POL ROU SRB SVK SVN XKX').split())
    gain = (df.actual-df.matched).abs()-(df.actual-df.candidate).abs()
    partial = df.groupby('unit').origin.transform('size') < 12
    tagged = df.unit.isin(group)
    def summary(ix):
        g = df.loc[ix]
        return {'economies':g.unit.nunique(), 'observations':len(g),
                'W_active':int((g.exposure > 0).sum()), 'ids':sorted(g.unit.unique()),
                'candidate_mae':float((g.actual-g.candidate).abs().mean()),
                'matched_mae':float((g.actual-g.matched).abs().mean()),
                'gain':float(gain[ix].mean()),
                'net_gain_share':float(gain[ix].sum()/gain.sum())}
    return {'post_hoc_group_chosen_after_seeing_gains':True,
            'classification':sorted(group),
            'incomplete':summary(partial), 'complete':summary(~partial),
            'historical_transition':summary(tagged),
            'other':summary(~tagged)}


def trade_shocks():
    """Rebuild the development predictions from frozen fitted coefficients."""
    loc = BASE/'theory'
    meta = json.loads((loc/'T1_results.json').read_text())
    path = BASE/'data'/'private'/'wdi_dev.csv'
    require(digest(path) == meta['input_sha256'], 'WDI development panel mismatch')
    panel = pd.read_csv(path)
    require(panel.year.max() <= 2012 and
            not any(sha256(('phase3:'+u).encode()).digest()[0] <64 for u in panel.iso3.unique()),
            'Unavailable scope')
    cube = panel.set_index(['iso3','year'])
    require(cube.index.is_unique, 'Duplicates')
    fit = meta['training']
    stable = fit['huber']
    base = fit['matched']
    out = []
    for code in panel.iso3.unique():
        for t in range(2009,2012):
            x = cube.loc[code,t]
            q = 10*np.log(x.tot / cube.loc[(code,t-1),'tot'])
            s = (cube.loc[(code,t-1),'inv_share'] -
                 np.median([cube.loc[(code,t-l),'inv_share'] for l in range(2,7)]))/5
            later = cube.loc[code,t+1]
            y = later.inv-later.cons
            xx = {'constant':1., 'inv':x.inv, 'cons':x.cons, 'gdp':x.gdp,
                  'Q':q, 'S':s, 'P':max(0,s), 'D':max(0,-q)}
            if not np.isfinite(list(xx.values())+[y]).all():
                continue
            z = xx['P']*xx['D']
            match = sum(base[col]*val for col,val in xx.items())
            neutral = sum(stable[col]*val for col,val in xx.items())
            new = neutral+stable['Z']*z
            out.append((code,t,match,neutral,new,y,z))
    d = pd.DataFrame(out, columns=['unit','t','match','neutral','new','y','Z'])
    check_frame(d,2009,2011)
    require(len(d)==meta['development']['n'], 'T1 rows')
    w = weights(d.t.to_numpy(), True)
    def score(v):
        return float(w @ np.abs(v-d.y))
    actual = score(d.new)
    baseline = score(d.match)
    require(abs(actual-meta['development']['scores']['candidate']['MAE']) < 1e-9 and
            abs(baseline-meta['development']['scores']['matched']['MAE']) < 1e-9, 'T1 losses')
    # Donors keep the year fixed. Equal calendar-year weighting for T1.
    rng = np.random.default_rng(361025)
    d = d.sort_values(['t','unit']).reset_index(drop=True)
    w = weights(d.t.to_numpy(), True)
    groups = list(d.groupby('t').indices.values())
    trials = []
    z = d.Z.to_numpy()
    for _ in range(999):
        other = np.empty(len(d), dtype=int)
        for group in groups:
            cycle = rng.permutation(group)
            other[cycle] = np.roll(cycle,1)
        require((other != np.arange(len(d))).all(), 'Self-donor')
        trials.append(score(d.neutral+stable['Z']*z[other]))
    active = d.Z > 0
    gap = np.abs(d.y-d.match)-np.abs(d.y-d.new)
    return {'n':len(d),'active_n':int(active.sum()),'own_MAE':actual,'matched_MAE':baseline,
            'neutral_MAE':score(d.neutral), 'neutral_minus_candidate':score(d.neutral)-actual,
            'active_contribution':float(w @ (gap*active)),
            'inactive_contribution':float(w @ (gap*~active)),
            'wrong_location_MAE_p05_median_p95':np.quantile(trials,[.05,.5,.95]).tolist(),
            'wrong_location_count_no_worse_out_of_999':int((np.array(trials)<=actual).sum())}


if __name__=='__main__':
    save('B1_scope',selective_coverage())
    save('T1',trade_shocks())
