import csv
from pathlib import Path
import matplotlib.pyplot as plt
root = Path(__file__).resolve().parent.parent
with (root/'econometrics/validation/b3_scores.csv').open() as f:
    scores = {(r['panel'],r['model']):float(r['mae']) for r in csv.DictReader(f)}
fig, axs = plt.subplots(1,2,figsize=(8.0,2.4),sharex=True)
labels={'zero':'Zero','unscaled':'Unscaled','candidate':'B3','lad':'LAD'}
for ax, panel, title in zip(axs, ['time','joint'], ['Time holdout','Time + geography']):
    models=list(labels)
    for i,m in enumerate(models):
        c={'lad':'#22746d','candidate':'#9f3c37'}.get(m,'#617e9a')
        v=scores[panel,m]
        ax.hlines(i,0,v,color=c,alpha=.22,lw=3)
        ax.scatter(v,i,color=c,s=28)
        ax.text(v+.095,i,f'{v:.3f}',fontsize=8,va='center',color=c)
    ax.set(yticks=range(4),yticklabels=labels.values(),xlim=(0,5.95),title=title)
    ax.invert_yaxis()
    ax.spines[['top','right','left']].set_visible(False)
    ax.grid(axis='x',alpha=.19)
    ax.tick_params(axis='y',length=0)
    ax.set_xlabel('MAE (GDP percentage points)',fontsize=9)
fig.tight_layout()
fig.savefig(root/'synthesis/figures/fiscal_holdouts.png',dpi=220,bbox_inches='tight',facecolor='white')
