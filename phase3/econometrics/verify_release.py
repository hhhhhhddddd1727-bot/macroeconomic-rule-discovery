"""Offline checks on published aggregates. Not a forecast rerun."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv
import math

here=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Use Python without -O')

def table(name):
    with (here / name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def check_digest(d):
    for line in (here / d).read_text().splitlines():
        digest,name=line.split("  ",1)
        assert sha256((here/name).read_bytes()).hexdigest()==digest,name

for f in ["VALIDATION_LOCK","B3_FINAL_LOCK","exchange_code","fuel_code",
          "funding_code","productivity_code"]:
    check_digest(f+".sha256")
assert sha256((here/'B3_FINAL_LOCK.sha256').read_bytes()).hexdigest()==(
    "f4df452bb47e065cbf986155c3c5abe294be71eb968f2a073d0806d2434eb30b")

# Columns in the original agreements include nonforecast fields and a
# repeated row per B variant, so sum *distinct model-date-unit* tests.
designs={
    'rent': (72,8,'development'),
    'funding': (996,7,'development'),
    'structural': (1121,8,'development'),
    'capital': (789,6,'development'),
    'exchange': (1374,7,'development'),
    'trade': (290,5,'development'),
    'fiscal_development': (1147,8,'development'),
    'fiscal_time': (1519,8,'validation'),
    'fiscal_joint': (578,8,'validation'),
    'crude': (781,7,'sensitivity')
}
counts=Counter()
for name,(n,k,phase) in designs.items():
    compare=table(f"results/{name}_agreement.csv")
    expected=n*2 if name=="structural" else n
    assert all(int(t["n"])==expected and int(t["beyond"])==0 and
               float(t["max_abs"])<1e-6 for t in compare)
    assert len(table(f"results/{name}_metrics.csv"))==(k*3 if name=="trade" else k)
    counts[phase]+=n*k
assert counts=={'development':41494,'validation':16776,'sensitivity':5467}

for panel in ('time','joint'):
    r=table(f'results/fiscal_{panel}_metrics.csv')
    scores={k['model']:float(k['MAE']) for k in r}
    assert len(scores)==8
    assert min(scores,key=scores.get)=='lad'
    assert scores['lad'] < scores['candidate'] < scores['unscaled'] < scores['zero']
    ref=[t for t in table('validation/b3_scores.csv') if t['panel']==panel]
    assert len(ref)==8
    years=table(f'results/fiscal_{panel}_year_MAE.csv')
    assert sorted(int(t['target']) for t in years)==list(range(2014,2025))
    for t in ref:
        m=t['model']
        yr_mae=sum(float(y[m])*int(y['n']) for y in years)/sum(int(y['n']) for y in years)
        assert math.isclose(yr_mae,scores[m],abs_tol=1e-10)
        assert math.isclose(float(t['mae']),scores[m],abs_tol=1e-10)
    intervals=table(f'results/fiscal_{panel}_block_gate.csv')
    assert len(intervals)==14
    for t in intervals:
        if t['control']=='zero': assert float(t['lower'])>0
        if t['control']=='lad': assert float(t['lower'])<0
    bounds=table(f'results/fiscal_{panel}_dependence.csv')
    assert len(bounds)==7 and all(t['full_blocks_3h']=='3' and
                       t['check']=='insufficient_support' for t in bounds)
    g=table(f'results/fiscal_{panel}_gates.csv')[0]
    assert g['pass']==g['overlay']==g['cleared']=='FALSE'
    assert int(g['n'])==sum(int(y['n']) for y in years)
    assert all(int(x['beyond'])==0 for mode in ('scores','blocks')
               for x in table(f'results/{panel}_{mode}_agreement.csv'))
for name in ('development','final'):
    v=table(f'results/fiscal_{name}_parameters.csv')[0]
    assert abs(float(v['gap']))<1e-7 and float(v['max_dual_moment'])<1e-7
assert table('results/fiscal_development_gates.csv')[0]['advance']=='TRUE'
assert table('results/fuel_guard.csv')[0]['eligible_for_screen']=='FALSE'

# Published data tables must be summaries, never full observation ledgers.
for directory in ['results','validation']:
    for f in (here/directory).glob("*.csv"):
        rows=table(f)
        assert rows and len(rows)<100, f
        assert not {'unit','iso3','actual','imf_code'}.intersection(rows[0].keys()),f
print("Checked internal locks and aggregate consistency only:",dict(counts))
