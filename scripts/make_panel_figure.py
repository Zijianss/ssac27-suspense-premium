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

# ---- Figure 1: winner, loser and pair mean per Finals (market-adjusted) ----
fig,ax=plt.subplots(figsize=(6.5,2.9),dpi=220)
labels=[f'{int(y)} Finals' for y in P.year]+['Mean']
W=list(100*(np.exp(P.winner_abn)-1))+[100*(np.exp(P.winner_abn.mean())-1)]
L=list(100*(np.exp(P.loser_abn)-1))+[100*(np.exp(P.loser_abn.mean())-1)]
M=list(100*(np.exp(P.pair_mean)-1))+[100*(np.exp(P.pair_mean.mean())-1)]
ys=np.arange(len(labels))[::-1].astype(float); ys[-1]-=0.4
for y,w,l in zip(ys,W,L): ax.plot([l,w],[y,y],color='#d0d0d0',lw=1.5,zorder=1)
ax.scatter(W,ys,s=46,color=BLUE,zorder=3,label='Champion card (Finals MVP)')
ax.scatter(L,ys,s=46,color=ORANGE,zorder=3,label='Runner-up card')
ax.scatter(M,ys,s=60,marker='D',color='#222',zorder=4,label='Pair mean')
for y,m in zip(ys,M): ax.text(m,y+0.28,('%+.1f'%m).replace('-','\u2212'),ha='center',fontsize=8,color='#222')
ax.axvline(0,color='#888',lw=1)
ax.set_yticks(ys); ax.set_yticklabels(labels); ax.set_xlabel('Market-adjusted price change, days +1..+14 vs −14..−1 (%)')
ax.set_ylim(ys.min()-0.6,ys.max()+0.6)
ax.legend(frameon=False,fontsize=8,loc='upper center',bbox_to_anchor=(0.5,1.2),ncol=3)
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'figures','Figure1_finals_pairs.png')); plt.close(fig)
print('fig1 ok')
