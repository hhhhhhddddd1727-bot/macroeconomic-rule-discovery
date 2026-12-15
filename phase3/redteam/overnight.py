"""Independent reconstruction of the shared overnight calendar and exposures."""
from __future__ import annotations
from datetime import date
from statistics import median
import csv
import json
import numpy as np
from challenge import BASE, HERE, require, digest, save


def source_data(folder):
    data = {}
    for line in (folder/'sources.sha256').read_text().splitlines():
        code, name = line.split()
        path = folder/name
        require(code == digest(path), 'Different reference-rate snapshot')
        values = json.loads(path.read_bytes())['refRates']
        series = values[0]['type']
        keyed = {r['effectiveDate']:r for r in values}
        require(len(values)==len(keyed) and series not in data,'Duplicated fields')
        require(min(keyed)>='2018-04-02' and max(keyed)<='2023-12-31','Unexpected calendar')
        require(all(r['type']==series for r in values),'Wrong ticker')
        data[series]=keyed
    require(set(data)=={'SOFR','TGCR','EFFR','BGCR'},'Instrument list changed')
    obs = sorted(set.intersection(*(set(ts) for ts in data.values())))
    return data, obs


def overnight():
    folder = BASE/'monetary'/'funding'
    data, obs = source_data(folder)
    def rates(sym):
        return np.array([round(100*data[sym][k]['percentRate']) for k in obs],float)
    def sums(sym):
        return np.array([data[sym][k]['volumeInBillions'] for k in obs],float)
    eff = rates('EFFR')
    S = rates('SOFR')-eff
    T = rates('TGCR')-eff
    W = rates('SOFR')-rates('BGCR')
    b,h = sums('BGCR'),sums('SOFR')
    V = 100*(1-b/h)
    lo = 100*(1-(b+.5)/(h-.5))
    hi = 100*(1-(b-.5)/(h+.5))
    missing = {i for i,k in enumerate(obs) if any(
        data['SOFR'][k][field]=='NA' for field in ('percentPercentile25','percentPercentile75'))}
    indexes = [i for i in range(20,len(obs)-2) if i not in missing and obs[i]>='2020-01-01']
    with (folder/'results'/'development.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    require([r['origin'] for r in rows]==[obs[i] for i in indexes],'Ledger differs from eligible dates')
    result = {'common_dates':len(obs), 'excluded_origin_dates_IQR_missing':[obs[i] for i in sorted(missing)],
              'scored':len(rows)}
    changed, crosses, residual, proxy_gaps, lead, move = [],[],[],[],[],[]
    for i,r in zip(indexes,rows,strict=True):
        eligible = [t for t in range(20,i-1) if t not in missing]
        require(int(r['n_fit'])==len(eligible) and eligible[-1]+2<=i,'Missing or immature labels')
        require(obs[i+1]==r['clock_proxy'] and obs[i+2]==r['target_end'],'Timing mismatch')
        require(S[i]==float(r['persistence']) and S[i+2]==float(r['actual']),'Target mismatch')
        lead.append((date.fromisoformat(obs[i+2])-date.fromisoformat(obs[i+1])).days)
        proxy_gaps.append(str(np.busday_offset(obs[i],2)) != obs[i+2])
        def dev(series):
            return series[i]-median(series[i-20:i])
        shifted = dev(W)
        terms = {'A3':median([0,dev(S),dev(T)]),'A4':shifted*dev(V)}
        for model,z in terms.items():
            require((abs(z)>1e-10)==bool(int(r[model+'_active'])), 'Active field mismatch')
            tol = abs(float(r[model])-float(r[model+'_neutral'])-z*float(r[model+'_slope']))
            require(tol < 1e-9,'Forecast contribution mismatch')
            residual.append(tol)
        crosses.append((lo[i]-median(hi[i-20:i]) <= 0 <= hi[i]-median(lo[i-20:i])))
        changed.append(eff[i]!=eff[i-1])
        move.append(shifted!=0)
    result.update({
        'largest_abs_term_reconstruction_error':float(max(residual)),
        'clock_to_target_effective_days':[min(lead),max(lead)],
        'weekend_only_target_proxy_disagrees':sum(proxy_gaps),
        'volume_deviation_rounding_ambiguous':int(np.sum(crosses)),
        'volume_ambiguous_nonzero_rate_gap_deviation':int(np.sum(np.array(crosses)&np.array(move)))})
    for key in ('A3','A4'):
        def v(k):
            z = np.array([float(r[k]) for r in rows])
            require(np.isfinite(z).all(), 'Nonfinite '+k)
            return z
        full, neutral, match, actual, active = (v(x) for x in
          [key,key+'_neutral','matched','actual',key+'_active'])
        gain = abs(match-actual)-abs(full-actual)
        direct = abs(neutral-actual)-abs(full-actual)
        contribution = dict(zip(indexes,full-neutral,strict=True))
        shifted = np.array([contribution.get(i-2,np.nan) for i in indexes])
        common = np.isfinite(shifted)
        def report(use):
            return {'n':int(use.sum()), 'active':int(active[use].sum()),
                    'conditional_gain':float(gain[use].mean()),
                    'gain_contribution':float(gain[use].sum()/len(gain))}
        result[key] = {
            'matched_mae':float(abs(match-actual).mean()),
            'own_mae':float(abs(full-actual).mean()),
            'matched_minus_own':float(gain.mean()),'neutral_minus_own':float(direct.mean()),
            'by_current_EFFR':{'change':report(np.array(changed)), 'stable':report(~np.array(changed))},
            'active':report(active>0),'inactive':report(active==0),
            'by_common_origin_parity':[report(np.array(indexes)%2==n) for n in range(2)],
            'stale_contribution':{
                'n':int(common.sum()), 'own_mae':float(abs(full-actual)[common].mean()),
                'stale_mae':float(abs(neutral+shifted-actual)[common].mean()),
                'matched_mae':float(abs(match-actual)[common].mean())}}
    return result


if __name__=='__main__':
    require(digest(HERE/'overnight_design.md') ==
            (HERE/'overnight_design.sha256').read_text().split()[0], 'Design changed')
    save('A34',overnight())
