"""B3 post-verdict audit of released *aggregates* only; no access to raw validation data."""
import pandas as pd
import numpy as np
import json
from challenge import BASE, HERE, save, require


def review():
    source = BASE/'econometrics'
    p = source/'validation'
    r = source/'results'
    metrics = pd.read_csv(p/'b3_scores.csv')
    summary = pd.read_csv(p/'b3_decision.csv').set_index('panel')
    scope = pd.read_csv(p/'b3_coverage.csv').set_index('panel')
    slices = pd.read_csv(p/'b3_slices.csv')
    sensitivity = pd.read_csv(r/'fiscal_metadata_sensitivity.csv')
    gamma = json.loads((HERE/'B3.json').read_text())['pre_validation_refit']['weighted_median']
    out = {}
    for panel in ('time','joint'):
        s = summary.loc[panel]
        require(abs(s.gamma-gamma)<1e-10,'Discrepant refit')
        a = metrics[metrics.panel==panel].set_index('model')
        b = sensitivity[sensitivity.panel==panel].set_index('model')
        k = slices[slices.panel==panel].set_index('comparator')
        d = pd.read_csv(r/('fiscal_'+panel+'_dependence.csv')).set_index('control')
        w = pd.read_csv(r/('fiscal_'+panel+'_year_MAE.csv'))
        require(list(w.target)==list(range(2014,2025)), 'Unexpected validation years')
        require(w.n.sum()==s.n and w.active.sum()==s.m_nonzero and
                scope.loc[panel,'n_complete']==s.n,'Inconsistent annual supports')
        reconciled = {}
        for model in a.index:
            byyear = np.average(w[model],weights=w.n)
            byactive = np.average(a.loc[model,['mae_active','mae_inactive']].astype(float),
                                  weights=[s.m_nonzero,s.n-s.m_nonzero])
            reconciled[model] = float(max(abs(byyear-a.loc[model,'mae']),abs(byactive-a.loc[model,'mae'])))
        require(max(reconciled.values())<1e-10,'Annual totals do not reconcile')
        zero_gain = a.loc['zero','mae'] - a.loc['candidate','mae']
        contribution = {}
        for rival in ['zero','unscaled','ols','lad']:
            gain = a.loc[rival,'mae'] - a.loc['candidate','mae']
            require(abs(d.loc[rival,'delta'] + gain)<1e-10,'Opposite sign convention mismatch')
            require(abs(gain)>1e-12,'Cannot scale contributions')
            off = (a.loc[rival,'mae_inactive']-a.loc['candidate','mae_inactive'])*(1-s.m_nonzero/s.n)
            on = (a.loc[rival,'mae_active']-a.loc['candidate','mae_active'])*s.m_nonzero/s.n
            require(abs(gain-off-on)<1e-10,'Attribution mismatch')
            per_period = w[rival]-w.candidate
            leave_year = (sum(w.n*per_period)-w.n*per_period)/(s.n-w.n)
            contribution[rival] = {
                'gain_all':float(gain), 'active_contribution':float(on),
                'inactive_contribution':float(off), 'inactive_share_of_net':float(off/gain),
                'candidate_better_years':int((per_period > 0).sum()),
                'worst_best_gain_after_one_year_removed':[float(leave_year.min()),float(leave_year.max())],
                'candidate_better_economies':int(round(d.loc[rival,'share_units_better']*s.economies)),
                'gain_after_last_actual_filter':float(b.loc[rival,'MAE']-b.loc['candidate','MAE'])
            }
        out[panel] = {
            'aggregate_only':True,'n_rows':int(s.n),'n_units':int(s.economies),'active':int(s.m_nonzero),
            'future_window_omitted':int(scope.loc[panel,'omitted']),
            'max_discrepancy_annual_and_activity_reaggregation':max(reconciled.values()),
            'nonoverlapping_three_year_blocks':int(d.loc['zero','full_blocks_3h']),
            'fraction_of_gain_vs_zero_from_scaling':float(contribution['unscaled']['gain_all']/zero_gain),
            'lad_deletion_range':[float(k.loc['lad','min_gain_loo']),float(k.loc['lad','max_gain_loo'])],
            'comparisons':contribution}
    return out


if __name__=='__main__':
    save('B3_final',review())
