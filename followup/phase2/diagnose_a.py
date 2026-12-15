"""Training-only sensitivity; never selects or replaces the failed candidate."""
import json
import numpy as np
import pandas as pd
from discover import R, featurize, fit, design
p=pd.read_csv(R/'raw'/'us_discovery.csv',index_col=0,parse_dates=True)
x=featurize(p).dropna().loc[:'2009-06-01']
core=['gap','mom','temp_mom']
full_beta,full=fit(x,core)
early=x.loc[:'2006-12-01']
early_beta,before_gfc=fit(early,core)
q,r=np.linalg.qr(design(x,core));qr=np.linalg.solve(r,q.T@x.target.to_numpy())
assert np.allclose(qr,full_beta,rtol=1e-11,atol=1e-13)
corr=x[core].corr()
vif=np.diag(np.linalg.inv(corr))
result={'protocol':'Post-result diagnostic, full development results remain untouched. No later dates or external sample used.', 'n_full_training':len(x), 'n_earlier_training':len(early), 'earlier_origin_end':str(early.index.max().date()),'full_training_temp_coefficient':full['temp_mom'],'earlier_training_temp_coefficient':before_gfc['temp_mom'],'vif':dict(zip(core,vif)),'max_qr_fit_difference':np.max(np.abs(qr-full_beta))}
out=json.dumps(result,indent=2)+'\n'; (R/'results'/'a_diagnostics.json').write_text(out);print(out)
