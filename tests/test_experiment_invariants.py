import importlib.util,json,unittest
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('national',R/'src/experiments/test_rules.py')
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
def read(n):return json.loads((R/'results/metrics'/n).read_text())
class ExperimentInvariants(unittest.TestCase):
    def test_archived_results_cover_preregistered_windows(self):
        sc=read('results.json')
        assert sc['housing_primary']['n']==103
        assert sc['labor_exploratory']['n']==300
        rt=read('vintage_results.json')
        assert rt['forecast_origins']==175 and len(rt['excluded_origins'])==3
        assert read('state_results.json')['primary']['n_test']==1200
        assert read('division_results.json')['primary']['n_test']==360
    def test_unseen_geographies_disjoint(self):
        panel=read('state_results.json')['primary']
        assert panel['states_train']+len(panel['states_test'])==50
        assert set(panel['states_test'])==set('AL CA CO IL MA MI NC NY TX WA'.split())
    def test_loss_metric_and_block_reproducibility(self):
        assert a.stats(np.array([1.,-2.]),np.array([0.,0.]))['mae']==1.5
        assert a.boot(np.ones(120),12)==[1.,1.]
    def test_no_positive_claim_against_baselines(self):
        rt=read('vintage_results.json')['metrics']
        assert rt['No change']['mae']<rt['Signed pressure interaction']['mae']
        ss=read('state_results.json')['primary']['metrics']
        assert ss['Persistence']['mae']<ss['Claims-pressure interaction']['mae']
    def test_stock_flow_formula_is_conditional(self):
        c,i,q,p,h=10,2,.15,.8,26
        projected=c
        for _ in range(h):projected=(1-q)*projected+p*i
        assert abs((projected-c)-(1-(1-q)**h)*(p*i/q-c))<1e-10
