from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/p3_mplconfig')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter
R=Path(__file__).resolve().parent
t=pd.read_csv(R/'registry.csv')
t=t[t.cycle==1].copy()
t['difference']=100*(t.candidate_mae/t.strongest_benchmark_mae-1)
fig,ax=plt.subplots(figsize=(8.1,4.15), constrained_layout=True)
colors=['#8A3C48' if n>0 else '#22716B' for n in t.difference]
ax.barh(t.id,t.difference,color=colors,height=.62)
ax.axvline(0,color='#353a3e',lw=.8)
for i,x in enumerate(t.difference):
    offset=.35 if x>=0 else -.35
    ax.text(x+offset,i,f'{x:+.1f}%',va='center',ha='left' if x>=0 else 'right',fontsize=10,color='#26313a')
ax.invert_yaxis()
ax.set_xlim(-7,28)
ax.xaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=0))
ax.set_xlabel('Candidate MAE minus strongest comparison, relative to comparison MAE')
ax.set_title('Cycle 1: benchmark wins did not validate the economic restrictions',loc='left',fontsize=12,fontweight='bold')
ax.text(.98,.05,'B1 improved MAE but failed the locked sign restriction.',transform=ax.transAxes,ha='right',fontsize=8.5,color='#435b69')
ax.grid(axis='x',color='#dfe5e8',linewidth=.6)
ax.set_axisbelow(True)
for s in ['top','right','left']:ax.spines[s].set_visible(False)
ax.tick_params(length=0)
fig.savefig(R/'figures'/'cycle1_benchmark_gap.png',dpi=195,facecolor='white')
