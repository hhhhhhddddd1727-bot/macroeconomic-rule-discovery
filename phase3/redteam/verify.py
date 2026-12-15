"""Fast aggregate checks, including failure-path tests. No downloads or model fitting."""
import json
import unittest
import numpy as np
import pandas as pd
from challenge import HERE, digest, check_frame, donor_test


def read(k):
    return json.loads((HERE/(k+'.json')).read_text())


class Audit(unittest.TestCase):
    def test_pinned_reports(self):
        for name in ['diagnostic_design','overnight_design','fiscal_design','results']:
            for row in (HERE/(name+'.sha256')).read_text().splitlines():
                h,file = row.split()
                self.assertEqual(h, digest(HERE/file), file)

    def test_loss_identity(self):
        panels = {**read('A'),**read('B'),'C01':read('C01'),'C02':read('C02')}
        for k,report in panels.items():
            score = report['losses']
            gap = score['matched_minus_candidate']
            self.assertAlmostEqual(gap,score['matched_mae']-score['candidate_mae'])
            self.assertAlmostEqual(gap,score['matched_minus_neutral']+score['neutral_minus_candidate'])
            self.assertAlmostEqual(gap,score['active_contribution']+score['inactive_contribution'])
            self.assertLessEqual(score['complete_units'], score['units'])
            self.assertLessEqual(score['active_rows'], score['rows'])
            if 'donor' in report:
                self.assertEqual(999, report['donor']['draws'])
                self.assertAlmostEqual(score['candidate_mae'], report['donor']['own_mae'])
        t = read('T1')
        self.assertAlmostEqual(t['active_contribution']+t['inactive_contribution'],
                               t['matched_MAE']-t['own_MAE'])

    def test_mirror(self):
        x = read('B1_orientation')
        self.assertLess(x['max_equivalent_forecast_discrepancy'],1e-10)
        self.assertLess(x['max_W_discrepancy'],1e-10)
        self.assertLess(x['max_identity_discrepancy'],1e-10)
        self.assertAlmostEqual(x['full_mae'],read('B')['B1']['losses']['candidate_mae'])
        self.assertAlmostEqual(x['W_slope'],-x['mirror_slope'])
        self.assertNotAlmostEqual(x['original_neutral_mae'],x['mirror_neutral_mae'])

    def test_scope(self):
        x = read('B1_scope')
        a = read('B')['B1']['losses']
        for l,r in [('historical_transition','other'), ('complete','incomplete')]:
            self.assertAlmostEqual(x[l]['net_gain_share']+x[r]['net_gain_share'],1)
            self.assertEqual(x[l]['observations']+x[r]['observations'],a['rows'])
            self.assertFalse(set(x[l]['ids']).intersection(x[r]['ids']))
            self.assertEqual(x[l]['economies']+x[r]['economies'],a['units'])

    def test_chronology(self):
        r = read('A34')
        self.assertLess(r['largest_abs_term_reconstruction_error'],1e-9)
        self.assertGreaterEqual(min(r['clock_to_target_effective_days']),1)
        for key in ['A3','A4']:
            d=r[key]
            self.assertEqual(d['active']['n'] + d['inactive']['n'],r['scored'])
            self.assertEqual(sum(z['n'] for z in d['by_common_origin_parity']),r['scored'])
            self.assertAlmostEqual(sum(z['gain_contribution'] for z in d['by_current_EFFR'].values()),
                                   d['matched_minus_own'])

    def test_fiscal(self):
        b = read('B3')
        self.assertEqual(b['coefficient_pivot_units_and_target_years'],[['GNQ',1993]])
        self.assertEqual(b['pre_validation_refit']['pivot'],[['KWT',2006]])
        self.assertAlmostEqual(b['versus_zero']['net_gain'],b['losses']['matched_minus_candidate'])
        for x in read('B3_final').values():
            self.assertTrue(x['aggregate_only'])
            self.assertEqual(x['nonoverlapping_three_year_blocks'],3)
            self.assertLess(x['max_discrepancy_annual_and_activity_reaggregation'],1e-10)
            rival=x['comparisons']
            self.assertGreater(rival['zero']['gain_all'],0)
            self.assertLess(rival['lad']['gain_all'],0)
            self.assertLess(rival['ols']['gain_all'],0)
            self.assertLess(x['lad_deletion_range'][1],0)
            for result in rival.values():
                self.assertAlmostEqual(result['gain_all'],result['active_contribution']+
                                       result['inactive_contribution'])

    def test_fuel_eligibility(self):
        x=read('T2')
        self.assertLess(x['initial_eligible_history'],400)
        self.assertTrue(all(x['absolute_gap_is_negative_of_gap_on_every_eligible_row'].values()))
        self.assertGreater(x['number_of_nonconsecutive_steps'],0)

    def test_broken_inputs(self):
        # Pure schema checks. These keyed rows are not historical observations.
        f = pd.DataFrame({'unit':['A','A','A'],'t':[1,2,3]})
        check_frame(f,1,3)
        for altered in [f.iloc[:2],f.iloc[[0,1,1,2]],f.assign(t=[1,2,np.nan]),
                        f.assign(t=[1,2,np.inf])]:
            with self.assertRaises(ValueError):
                check_frame(altered,1,3)
        with self.assertRaisesRegex(ValueError,'No donor'):
            donor_test(f,True)


if __name__=='__main__':
    unittest.main(verbosity=2)
