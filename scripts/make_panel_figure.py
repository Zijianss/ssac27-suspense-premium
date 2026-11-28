"""Figure 2 (event-time paths) and Figure 3 (pair placebo) for the full manuscript."""
import os, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'panel_event_study.py')).read().split('# ---- partial')[0].replace('print(','(lambda *a,**k:None)('))
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#555'})
BLUE,ORANGE,GRAY='#257de0','#f47230','#8a8a8a'
def path(case,y,w=14):
    g=df[(df.case==case)&(df.tier=='Base')]; ev=pd.Timestamp(FINALS[y]); g=g.assign(k=(g.date-ev).dt.days); g=g[g.k.abs()<=w]
    base=np.log(g[(g.k<0)].price_usd).mean(); m=g.groupby('k').price_usd.apply(lambda x:np.log(x).mean())-base
    return m.reindex(range(-w,w+1)).interpolate(limit_area='inside')
grp={'Champion cards (n = 8)':[(c,y) for c,y,gq,_ in CASES if gq.startswith('Champion')],
     'Runner-up cards (n = 4)':[(c,y) for c,y,gq,_ in CASES if gq=='Runner-up' and c!='butler2020'],
     'Control cards (n = 11)':[(f'ctrl_{p}_{y}',y) for y in FINALS for p in ('luka','zion') if len(df[df.case==f'ctrl_{p}_{y}'])]}
fig,ax=plt.subplots(figsize=(6.5,3.4),dpi=220)
for (lab,cs),col in zip(grp.items(),[BLUE,ORANGE,GRAY]):
    M=pd.concat([path(c,y) for c,y in cs],axis=1).mean(axis=1).rolling(3,center=True,min_periods=2).mean()
    ax.plot(M.index,100*np.exp(M),color=col,lw=2,label=lab,ls='--' if col==GRAY else '-')
ax.axvline(0,color='#bbb',lw=1); ax.axhline(100,color='#ddd',lw=0.8,zorder=0)
ax.set_xlabel('Days relative to the deciding Finals game'); ax.set_ylabel('Price index (pre-window mean = 100)')
ax.legend(frameon=False,loc='lower left',fontsize=9); ax.set_xlim(-14,14)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figures','Figure2_panel_event_paths.png')); plt.close(fig)
fig,ax=plt.subplots(figsize=(6.5,2.8),dpi=220)
ax.hist(100*(np.exp(sim)-1),bins=50,color='#9dc8f7',edgecolor='white',linewidth=0.4)
ax.axvline(100*(np.exp(act)-1),color=ORANGE,lw=2)
ax.text(100*(np.exp(act)-1)+0.6,ax.get_ylim()[1]*0.85,'Actual Finals:\n%.1f%%'%(100*(np.exp(act)-1)),color='#333',fontsize=9)
ax.set_xlabel('Mean change of the finalist pair over a 28-day window (%)'); ax.set_ylabel('Placebo draws')
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figures','Figure3_pair_placebo.png')); plt.close(fig)
print('ok')
