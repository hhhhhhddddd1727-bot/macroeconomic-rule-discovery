import hashlib
import json
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1]/'followup'
class DurationRelease(unittest.TestCase):
    def test_holdout_protocol_hash_and_sample(self):
        p=R/'phase2'/'D_VALIDATION_FROZEN.md'
        r=json.loads((R/'phase2-vintage-d/results.json').read_text())
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),r['protocol_sha256'])
        self.assertEqual((r['train_n'],r['n']['all'],r['n']['2021_onward']),(271,67,55))
        self.assertFalse(r['acceptance_passed'])
    def test_published_vintage_errors(self):
        x=pd.read_csv(R/'phase2/results/vintage_d_forecasts.csv')
        r=json.loads((R/'phase2-vintage-d/results.json').read_text())
        for mine,official in [('D','D'),('no_change','no_change'),('AR6','direct_AR6'),('momentum','momentum'),('gap','momentum_gap')]:
            err=x.y-x[mine]
            self.assertAlmostEqual(abs(err).mean(),r['metrics_pp']['all'][official]['mae'],places=12)
            self.assertAlmostEqual(np.sqrt((err**2).mean()),r['metrics_pp']['all'][official]['rmse'],places=12)
        self.assertGreater(abs(x.y-x.D).mean(),abs(x.y-x.no_change).mean())
    def test_coefficients_and_matching_archives(self):
        r=json.loads((R/'phase2-vintage-d/results.json').read_text())
        q=json.loads((R/'phase2/results/vintage_d_replay.json').read_text())
        self.assertAlmostEqual(q['fit']['D']['share15'],2.5461718838433,places=12)
        self.assertAlmostEqual(q['fit']['D']['share27'],-4.1052698320916,places=12)
        for k,j in [('no_change','no_change'),('momentum','momentum'),('gap','momentum_gap'),('AR6','direct_AR6')]:
            self.assertTrue(np.allclose(q['paired'][k]['ci95'],r['paired'][j]['ci95_12_observed_rows'],rtol=1e-12,atol=1e-12))
