from pathlib import Path
import json
import matplotlib.pyplot as plt
base=Path(__file__).resolve().parent
j=json.loads((base.parent/'results/usmpd_mechanisms.json').read_text())
f,e=plt.subplots(1,2,figsize=(9,3.05),gridspec_kw={'width_ratios':[1.2,2]})
h,t=[j[k] for k in ('historical','transfer')]
cols=['#914831','#22756c']
for i,part in enumerate((h,t)):
    for k,c in enumerate(part['corr']):
        e[0].bar(k+(-.19 if i==0 else .19),c,width=.34,color=cols[i])
    for k,(label,lohi) in enumerate([('Jackknife / t',part['ref_ci']),('Blocks of 3',part['block_ci']['3']),('Blocks of 5',part['block_ci']['5'])]):
        y=4*(1-i)+k
        e[1].plot(lohi,[y,y],lw=2,color=cols[i])
        e[1].scatter(part['A'],y,s=22,color=cols[i],zorder=3)
e[0].set(xticks=[0,1],xticklabels=['Near (ED2)','Far (ED4)'],ylabel='STMT–PC correlation',ylim=(-.45,.55),title='Same-contract comovement')
e[0].axhline(0,color='.42',lw=.8)
e[1].axvline(0,color='.45',lw=.9,ls='--')
e[1].set(yticks=[0,1,2,4,5,6],yticklabels=['Jackknife / t','Blocks of 3','Blocks of 5']*2,
         xlabel='Antisymmetric covariance (bp²)',title='Both panels are inconclusive about asymmetry')
e[1].text(.04,.58,'2022–24 (23 meetings)',color=cols[0],transform=e[1].transAxes,fontsize=8)
e[1].text(.04,.02,'2025–26 (16 meetings)',color=cols[1],transform=e[1].transAxes,fontsize=8)
for ax in e:
    ax.spines[['top','right']].set_visible(False)
e[0].legend(handles=[plt.Rectangle((0,0),1,1,color=c) for c in cols],labels=['2022–24','2025–26'],loc='upper left',frameon=False,fontsize=8)
f.tight_layout()
f.savefig(base/'figures/phase4.png',dpi=230,bbox_inches='tight',facecolor='white')
