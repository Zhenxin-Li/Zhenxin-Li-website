from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
metrics=pd.read_csv(ROOT/'results/metrics.csv')
imp=pd.read_csv(ROOT/'results/grouped_importance.csv').set_index(['model','group'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
colors={'Last week':'#8c949c','Random forest':'#167d9a','Boosted trees':'#d07b39'}
fig,axes=plt.subplots(1,2,figsize=(11,4.4))
for ax,col,title in zip(axes,['validation_mae','test_mae'],['Validation: January–June 2012','Test: July–December 2012']):
    ax.barh(metrics.model,metrics[col],color=[colors[x] for x in metrics.model]);ax.set_xlabel('Mean absolute error (rentals/day)');ax.set_title(title,fontsize=12)
    for j,value in enumerate(metrics[col]):ax.text(value+12,j,f'{value:,.0f}',va='center')
    ax.set_xlim(0,metrics[['validation_mae','test_mae']].to_numpy().max()*1.2)
fig.suptitle('Which forecast beats last week?',fontsize=15,fontweight='bold')
fig.tight_layout();fig.savefig(ROOT/'figures/errors.png',dpi=180);plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(11,4.7),sharex=True)
for ax,model_name in zip(axes,['Random forest','Boosted trees']):
    order=imp.loc[model_name].reindex(['Time trend','Previous-day weather','Calendar','Recent rentals'])
    ax.barh(order.index,order['mean'],color=colors[model_name])
    for j,value in enumerate(order['mean']):ax.text(value+max(imp['mean'].max()*.015,2),j,f'{value:+,.0f}',va='center')
    ax.axvline(0,color='#444444',lw=.8);ax.set_xlim(min(-100,imp['mean'].min()*1.3),imp['mean'].max()*1.25)
    ax.set_xlabel('Change in test MAE (rentals/day)');ax.set_title(model_name,fontsize=12)
fig.suptitle('Which information do the fitted models rely on?',fontsize=14,fontweight='bold')
fig.tight_layout();fig.savefig(ROOT/'figures/importance.png',dpi=180);plt.close(fig)
