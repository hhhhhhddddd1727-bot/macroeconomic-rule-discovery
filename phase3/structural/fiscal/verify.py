"""Check the development archive and its fixed arithmetic without an IMF pull."""
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
for f in ["frozen.sha256","implementation.sha256"]:
    for line in (here/f).read_text().splitlines():
        h, name = line.split()
        assert sha256((here/name).read_bytes()).hexdigest() == h
r = here/"results"
d = pd.read_csv(r/"decision.csv").iloc[0]
assert d.advance and 0 < d.gamma <= 1
assert d.n_fit == 583 and d.n_dev == 1147
s = pd.read_csv(r/"scores.csv").set_index("model")
c = s.loc["candidate"]
m = s.drop("candidate")
assert (m.mae-c.mae >= .02).all() and ((1-c.mae/m.mae) >= .01).all()
assert c.rmse <= s.loc["zero","rmse"]
t = pd.read_csv(r/"calendar.csv")
assert t.n.sum() == d.n_dev and t.active.sum() == d.active_dev
for k in ["mae","zero","gain"]:
    assert abs(np.average(t[k],weights=t.n)-
               {"mae":c.mae,"zero":s.loc["zero","mae"],"gain":s.loc["zero","gain"]}[k]) < 1e-10
for a,b,expected in [(2004,2007,d.gain_2004_07),(2008,2012,d.gain_2008_12)]:
    part = t[t.check.between(a,b)]
    assert expected > 0 and abs(np.average(part.gain,weights=part.n)-expected) < 1e-10
influence = pd.read_csv(r/"influence.csv")
assert len(influence) == 90 and abs(influence.weight_share.sum()-1.) < 1e-10
assert pd.read_csv(r/"coverage.csv").n_complete.tolist() == [583,1147]
print("B3: development screen and aggregates verified; not a final verdict.")
