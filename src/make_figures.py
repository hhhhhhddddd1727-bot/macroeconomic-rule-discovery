"""Generate the paper's figures from saved metrics and row-level ALFRED forecasts."""
import json,os,argparse
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/macro_rule_mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser()
a.add_argument('--derived',type=Path,default=P/'build/reproduction')
opts=a.parse_args()
F=P/'results/figures';F.mkdir(parents=True,exist_ok=True)
M=P/'results/metrics'
def read(f):return json.loads((M/f).read_text())
us=read('results.json');vi=read('vintage_results.json');st=read('state_results.json')['primary'];di=read('division_results.json')['primary']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,
 'axes.labelcolor':'#23384a','text.color':'#172737','axes.titleweight':'bold','figure.facecolor':'white','axes.facecolor':'white'})
navy='#163954';grid='#dce3e9';gold='#9e541f';gray='#9bacb9'
labels=['U.S. revised data','U.S. real-time vintages','Held-out state panel','Held-out Census divisions']
rows=[
 [us['labor_exploratory']['models'][m]['mae'] for m in ('No change','Additive distinct windows','Signed pressure interaction')],
 [vi['metrics'][m]['mae'] for m in ('No change','Additive distinct windows','Signed pressure interaction')],
 [st['metrics'][m]['mae'] for m in ('Persistence','Matched additive','Claims-pressure interaction')],
 [di['metrics'][m]['mae'] for m in ('No change','Matched additive','Claims-pressure')],
]
fig,ax=plt.subplots(figsize=(8,3.45))
y=np.arange(len(rows))
for i,(lab,col) in enumerate(zip(['No change','Matched additive','Claims-pressure'],[gray,navy,gold])):
 ax.barh(y+(i-1)*.225,np.asarray(rows)[:,i],height=.19,label=lab,color=col)
ax.set(yticks=y,yticklabels=labels,xlabel='Mean absolute error (percentage points; lower is better)',xlim=(0,1.20))
ax.invert_yaxis();ax.grid(axis='x',color=grid,linewidth=.5);ax.set_axisbelow(True)
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.16),ncol=3,frameon=False)
fig.suptitle('The interaction did not beat no change in the validation samples',x=.23,y=.965,ha='left',weight='bold',fontsize=11)
fig.tight_layout(pad=1.25,rect=(0,.02,1,.91));fig.savefig(F/'labor_holdout_mae.png',dpi=210,bbox_inches='tight');plt.close(fig)
f=pd.read_csv(opts.derived/'vintage_predictions.csv')
t=pd.to_datetime(f.origin)
err=lambda x:abs(f.actual_change-f[x])
z=err('Additive distinct windows')-err('Signed pressure interaction')
p=err('No change')-err('Signed pressure interaction')
fig,ax=plt.subplots(figsize=(8,3.15))
ax.axhline(0,color=grid,linewidth=1)
ax.plot(t,z.cumsum(),color=navy,label='Compared with matched additive')
ax.plot(t,p.cumsum(),color=gold,label='Compared with no change')
ax.axvspan(pd.Timestamp('2019-09-01'),pd.Timestamp('2021-12-01'),color=gray,alpha=.17,lw=0)
ax.set_ylabel('Cumulative absolute-error gain (pp)')
ax.set_title('Real-time replay: gains were concentrated in a few recession months',loc='left',fontsize=11)
ax.legend(frameon=False,loc='upper left');ax.grid(axis='y',color=grid,lw=.5)
fig.tight_layout();fig.savefig(F/'vintage_cumulative_error.png',dpi=210,bbox_inches='tight');plt.close(fig)
