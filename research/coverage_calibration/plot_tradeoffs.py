"""Plot the externally evaluated persistence intervals across prespecified levels."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

out=Path(__file__).resolve().parent/'results'
fig,axes=plt.subplots(2,2,figsize=(8.4,5.8),sharex=True,sharey='row',layout='constrained')
styles=[('pooled','Pooled','#535d75','s'),('quality','Quality-conditioned','#007c79','o'),
        ('site_max','Maximum source site','#ab6020','^')]
for col,(city,title) in enumerate([('sfpark','SFpark'),('melbourne','Melbourne')]):
    data=pd.read_csv(out/city/'summary.csv').query("condition=='all' and model=='persistence'")
    axes[0,col].set_title(title)
    for row,key in enumerate(['coverage','width']):
        ax=axes[row,col]
        if row==0:
            ax.plot([80,95],[80,95],color='#a7a7a7',linestyle=':',label='Nominal target')
        for method,label,color,marker in styles:
            g=data[data.method==method].sort_values('nominal')
            ax.plot(g.nominal,g[key]*100,color=color,marker=marker,label=label)
        ax.grid(axis='y',alpha=.23)
        ax.spines[['top','right']].set_visible(False)
        ax.set_xticks([80,85,90,95])
    axes[1,col].set_xlabel('Nominal coverage (%)')
axes[0,0].set_ylabel('Observed coverage (%)')
axes[1,0].set_ylabel('Mean interval width (pp)')
handles,labels=axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc='outside lower center',ncols=4,frameon=False,fontsize=9)
fig.savefig(out/'persistence_tradeoffs.png',dpi=170)
