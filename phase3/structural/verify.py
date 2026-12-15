"""Check the archived decisions and forecast arithmetic without reading PWT."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd

base = Path(__file__).resolve().parent
for line in (base/"frozen.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((base/name).read_bytes()).hexdigest() == digest
r = base/"results"
d = pd.read_csv(r/"development.csv")
gates = pd.read_csv(r/"gates.csv").set_index("variant")
stats = pd.read_csv(r/"scores.csv")
inf = pd.read_csv(r/"training_influence.csv")
assert not d.duplicated(["variant", "unit", "origin"]).any()
assert (d.origin+3 == d.target).all() and d.target.between(1995, 2006).all()
assert all(int(sha256(c.encode("ascii")).hexdigest(), 16)%5 for c in d.unit.unique())
for key, sign in [("B1", -1), ("B2", +1)]:
    sub = d[d.variant == key]
    assert len(sub) == 1121 and sub.unit.nunique() == 105
    for _, row in stats[stats.variant == key].iterrows():
        err = sub[row.model]-sub.actual
        assert abs(np.abs(err).mean()-row.mae) < 1e-10
        assert abs(np.sqrt((err**2).mean())-row.rmse) < 1e-10
    coef = gates.loc[key,"coefficient"]
    assert np.allclose(sub.ablation+coef*sub.exposure, sub.candidate, atol=1e-10, rtol=0)
    assert coef*sign < 0 and not gates.loc[key,"advance"]
    leverage = inf[inf.variant == key]
    assert len(leverage) == 72 and abs(leverage.partial_leverage.sum()-1) < 1e-10
    assert abs(leverage.coefficient_contribution.sum()-coef) < 1e-10
print("B1, B2: split, 2,242 development rows, losses, coefficients and rejections verified.")
