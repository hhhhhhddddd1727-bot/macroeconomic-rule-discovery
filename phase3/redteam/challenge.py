"""Post-screen stress diagnostics only. No training or holdout selection."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PWT = '7b337e94f39dfe304bc459e433f8ce0624496c812707ae0c924888f5142b3ab3'
SEED = 361025


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def withheld(code):
    return int.from_bytes(sha256(code.encode('ascii')).digest(), 'big') % 5 == 0


def valid(x):
    return isinstance(x, (int, float)) and math.isfinite(x) and x > 0


def check_frame(d, lo, hi):
    require(len(d) > 0 and not d.isna().any().any(), 'Empty or missing records')
    require(not d.duplicated(['unit', 't']).any(), 'Repeated observations')
    require(set(d.t) == set(range(lo, hi+1)), 'Calendar mismatch or extra rows')
    require(np.isfinite(d.select_dtypes(include=np.number)).all().all(),
            'Nonfinite entries')


def weights(units, grouped):
    if grouped:
        _, ids, counts = np.unique(units, return_inverse=True, return_counts=True)
        w = 1. / counts[ids]
    else:
        w = np.ones(len(units))
    return w / w.sum()


def losses(d, horizon, grouped):
    """The input ledger is fixed. Every statistic compares identical rows."""
    u, t, y, m, n, a, active = (d[k].to_numpy() for k in
                               ['unit', 't', 'y', 'match', 'neutral', 'new', 'active'])
    w = weights(u, grouped)
    lm, ln, la = (np.abs(y - z) for z in (m, n, a))
    gap, refit, direct = lm-la, lm-ln, ln-la
    require(np.allclose(gap, refit+direct, atol=1e-12, rtol=0.), 'Decomposition error')
    require(np.all(np.abs(direct[~active]) < 1e-8), 'Unexpected inactive movement')
    calendar = np.unique(t)
    ids, counts = np.unique(u, return_counts=True)
    all_units = np.isin(u, ids[counts == len(calendar)])

    def avg(keep, grouping=grouped):
        return float(weights(u[keep], grouping) @ gap[keep]) if keep.any() else None

    phases = [avg((t % horizon) == j) for j in range(horizon)]
    delete = {str(i): avg((t < i) | (t >= i+horizon)) for i in
              calendar[:len(calendar)-horizon+1]}
    return {
        'rows': len(t), 'units': len(ids), 'origins': len(calendar),
        'complete_units': int((counts == len(calendar)).sum()),
        'active_rows': int(active.sum()),
        'matched_mae': float(w @ lm), 'neutral_mae': float(w @ ln),
        'candidate_mae': float(w @ la),
        'matched_minus_candidate': float(w @ gap),
        'matched_minus_neutral': float(w @ refit),
        'neutral_minus_candidate': float(w @ direct),
        'active_contribution': float(w @ (gap * active)),
        'inactive_contribution': float(w @ (gap * ~active)),
        'pooled_gain': float(gap.mean()),
        'equal_unit_gain': avg(np.ones(len(y), dtype=bool), True),
        'complete_units_gain': avg(all_units),
        'phase_gains_by_origin_mod_horizon': phases,
        'matched_gain_delete_horizon_block_by_first_origin': delete,
        'delete_block_min': min(delete.values()), 'delete_block_max': max(delete.values()),
    }


def donor_test(d, grouped):
    """Wrong-location negative control; not a permutation test of significance."""
    a = d.sort_values(['t','unit']).reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    groups = list(a.groupby('t').indices.values())
    require(min(map(len, groups)) >= 2, 'No donor available')
    base = a.neutral.to_numpy()
    delta = a.new.to_numpy()-base
    y = a.y.to_numpy()
    w = weights(a.unit.to_numpy(), grouped)
    true = float(w @ np.abs(a.new.to_numpy()-y))
    trials = []
    for _ in range(999):
        other = np.empty(len(a), dtype=int)
        for group in groups:
            cycle = rng.permutation(group)
            other[cycle] = np.roll(cycle, 1)
        require((other != np.arange(len(a))).all(), 'Self-donor detected')
        trials.append(float(w @ np.abs(y-(base+delta[other]))))
    return {
        'seed': SEED, 'draws': len(trials), 'own_mae': true,
        'wrong_location_mae_p05_median_p95': np.quantile(trials, [.05,.5,.95]).tolist(),
        'unnormalized_count_no_worse': int((np.array(trials) <= true).sum()),
        'fraction_no_worse_not_a_p_value': float((np.array(trials) <= true).mean())
    }


def capital(src):
    """Independent support and target reconstruction on development rows only."""
    require(digest(src) == PWT, 'Different PWT snapshot')
    book = load_workbook(src, data_only=True, read_only=True)
    rows = book['Data'].values
    fields = {name:i for i,name in enumerate(next(rows))}
    cells = {}
    reference = {}
    for row in rows:
        unit, year = row[fields['countrycode']], row[fields['year']]
        if not isinstance(year, int) or not 1989 <= year <= 2006 or not unit:
            continue
        if unit == 'USA':
            income, employed = row[fields['cgdpo']], row[fields['emp']]
            if valid(income) and valid(employed):
                reference[year] = income/employed
        if withheld(unit):
            continue
        require((unit,year) not in cells, 'Repeated PWT key')
        cells[unit,year] = tuple(row[fields[k]] for k in ['rgdpna','emp','rnna','cgdpo'])
    book.close()
    out = []
    for (c,t), (g,e,k,q) in cells.items():
        if t not in range(1998,2004) or t not in reference:
            continue
        if not all((c,t+i) in cells for i in [-9,-3,3]):
            continue
        g9,e9,_,_ = cells[c,t-9]
        g3,e3,k3,_ = cells[c,t-3]
        gn,en,_,_ = cells[c,t+3]
        if not all(map(valid,(g,e,k,q,g9,e9,g3,e3,k3,gn,en))):
            continue
        y = 100/3*math.log(gn*e/(g*en))
        K = 100/3*math.log(k*e3/(k3*e))
        out.append((c,t,y,K,max(0.,-K)))
    support = pd.DataFrame(out, columns=['unit','t','target','K','D'])
    loc = BASE/'coordinator'/'results'
    spec = json.loads((loc/'capital_screen.json').read_text())
    require(spec['provider_payload_sha256'] == PWT, 'Mismatched C01 snapshot')
    x = pd.read_csv(loc/'capital_development_forecasts.csv').rename(columns={
        'country':'unit','year':'t','candidate':'new','matched_linear':'match'})
    d = x.merge(support, on=['unit','t'], how='outer', validate='1:1')
    check_frame(d, 1998, 2003)
    err = float(np.max(np.abs(d.y-d.target)))
    require(err < 1e-10, 'Different target values')
    d['neutral'] = d.new - d.D*spec['fit']['candidate']['D']
    d['active'] = d.D > 0
    return {'PWT_sha256': PWT, 'rows_reconstructed': len(support),
            'largest_target_difference': err,
            'K_hinge_identity_max_error': float(abs(d.D-d.K.clip(lower=0)+d.K).max()),
            'losses': losses(d, 3, True), 'donor': donor_test(d, True)}


def save(name, report):
    text = json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
    (HERE/(name+'.json')).write_text(text)
    print(text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pwt', type=Path, default=BASE/'data'/'private'/'raw'/'pwt110.xlsx')
    args = parser.parse_args()
    require(digest(HERE/'diagnostic_design.md') ==
            (HERE/'diagnostic_design.sha256').read_text().split()[0], 'Design changed')
    save('C01', capital(args.pwt))
