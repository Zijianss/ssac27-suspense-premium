"""Pre-specified panel event study, NBA Finals 2019-2025 (run after build_panel.py).
Unit: one PSA 10 base card per player-Finals. Window: days -14..-1 vs +1..+14 around the deciding game.
Outcome: difference in mean log price (post minus pre). Abnormal: minus the same-window change of
control cards (Luka Doncic 2018 Prizm #280, Zion Williamson 2019 Prizm #248) in years their players
were not in the Finals. Placebo: the same statistic at 45 pseudo-event dates, days -60..-16."""
import os, pandas as pd, numpy as np
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
from scipy import stats
df=pd.read_csv(os.path.join(ROOT,'data','panel','panel_sales.csv'),parse_dates=['date'])
FINALS={2019:'2019-06-13',2020:'2020-10-11',2021:'2021-07-20',2022:'2022-06-16',2023:'2023-06-12',2024:'2024-06-17',2025:'2025-06-22'}
CASES=[('kawhi2019',2019,'Champion (FMVP)','Kawhi Leonard'),('lebron2020',2020,'Champion (FMVP)','LeBron James'),('giannis2021',2021,'Champion (FMVP)','Giannis Antetokounmpo'),
 ('curry2022',2022,'Champion (FMVP)','Stephen Curry'),('jokic2023',2023,'Champion (FMVP)','Nikola Jokic'),('brown2024',2024,'Champion (FMVP)','Jaylen Brown'),
 ('tatum2024',2024,'Champion','Jayson Tatum'),('sga2025',2025,'Champion (FMVP)','Shai Gilgeous-Alexander'),
 ('butler2020',2020,'Runner-up','Jimmy Butler'),('booker2021',2021,'Runner-up','Devin Booker'),('tatum2022',2022,'Runner-up','Jayson Tatum'),
 ('butler2023',2023,'Runner-up','Jimmy Butler'),('luka2024',2024,'Runner-up','Luka Doncic'),('hali2025',2025,'Runner-up (injured in G7)','Tyrese Haliburton')]
def dlog(g,ev,w=14,lo=1):
    d=(g.date-ev).dt.days; pre=np.log(g.price_usd[(d>=-w)&(d<=-lo)]); post=np.log(g.price_usd[(d>=lo)&(d<=w)])
    if len(pre)<3 or len(post)<3: return None
    return post.mean()-pre.mean(),len(pre),len(post),stats.ttest_ind(post,pre,equal_var=False).pvalue,stats.mannwhitneyu(post,pre).pvalue
def daylevel(g,ev,w=14):
    g=g.assign(k=(g.date-ev).dt.days); g=g[(g.k.abs()<=w)&(g.k!=0)]
    m=g.groupby('k').price_usd.apply(lambda x:np.log(x).mean())
    a,b=m[m.index<0],m[m.index>0]
    if len(a)<3 or len(b)<3: return None
    return b.mean()-a.mean(), stats.ttest_ind(b,a,equal_var=False).pvalue
def ctrl(y,w=14):
    out=[]
    for c in (f'ctrl_luka_{y}',f'ctrl_zion_{y}'):
        g=df[(df.case==c)&(df.tier=='Base')]
        if len(g): r=dlog(g,pd.Timestamp(FINALS[y]),w); out+= [r[0]] if r else []
    return np.mean(out) if out else np.nan, len(out)
pct=lambda x:100*(np.exp(x)-1)
rows=[]
for c,y,grp,name in CASES:
    g=df[(df.case==c)&(df.tier=='Base')]; ev=pd.Timestamp(FINALS[y]); r=dlog(g,ev)
    if not r: rows.append(dict(case=c,year=y,player=name,group=grp,note='fewer than 3 sales in a window')); continue
    pl=[dlog(g,ev+pd.Timedelta(days=k)) for k in range(-60,-28)]; pl=np.array([x[0] for x in pl if x])
    cm,cn=ctrl(y); dl=daylevel(g,ev)
    rows.append(dict(case=c,year=y,player=name,group=grp,n_pre=r[1],n_post=r[2],chg_pct=pct(r[0]),welch_p=r[3],mwu_p=r[4],
        day_chg_pct=pct(dl[0]) if dl else np.nan, day_p=dl[1] if dl else np.nan,
        placebo_n=len(pl), placebo_p=np.mean(np.abs(pl)>=abs(r[0])) if len(pl)>=10 else np.nan,
        ctrl_chg_pct=pct(cm), n_ctrl=cn, abn_pct=pct(r[0]-cm) if cn else np.nan, dlog=r[0], abn_dlog=r[0]-cm if cn else np.nan,
        chg7=pct(dlog(g,ev,7)[0]) if dlog(g,ev,7) else np.nan, chg21=pct(dlog(g,ev,21)[0]) if dlog(g,ev,21) else np.nan))
R=pd.DataFrame(rows); R.to_csv(os.path.join(ROOT,'results','panel_event_results.csv'),index=False)
pd.set_option('display.width',250); print(R.drop(columns=['dlog','abn_dlog']).round(3).to_string())
def summ(mask,col,label):
    x=R[mask][col].dropna(); t=stats.ttest_1samp(x,0); w=stats.wilcoxon(x) if len(x)>=5 else None
    print(f'{label:45s} n={len(x)} mean={pct(x.mean()):+.1f}%  t={t.statistic:.2f} p={t.pvalue:.3f}  negative={int((x<0).sum())}/{len(x)}'+(f'  Wilcoxon p={w.pvalue:.3f}' if w else ''))
champ=R.group.str.startswith('Champion'); fm=R.group=='Champion (FMVP)'; ru=R.group=='Runner-up'
for col in ('dlog','abn_dlog'):
    print('---',col); summ(fm,col,'FMVP cards'); summ(champ,col,'All champion cards'); summ(ru,col,'Runner-up cards (no injury)')
# Finals-level pairs: winner FMVP and runner-up in the same Finals
P=[]
for y in FINALS:
    w=R[(R.year==y)&(R.group=='Champion (FMVP)')].abn_dlog.dropna(); l=R[(R.year==y)&(R.group=='Runner-up')].abn_dlog.dropna()
    if len(w) and len(l): P.append((y,w.iloc[0],l.iloc[0],(w.iloc[0]+l.iloc[0])/2))
P=pd.DataFrame(P,columns=['year','winner_abn','loser_abn','pair_mean']); print(P.assign(**{c:pct(P[c]) for c in ['winner_abn','loser_abn','pair_mean']}).round(1))
print('pair mean',pct(P.pair_mean.mean()),stats.ttest_1samp(P.pair_mean,0),'winner-loser gap',pct(P.winner_abn.mean())-pct(P.loser_abn.mean()))
d=P.winner_abn-P.loser_abn; print('winner minus loser (log)',d.mean(),stats.ttest_1samp(d,0))

# ---- probability-weighted expected change (series prices quoted before Game 1) ----
ODDS={2021:('MIL',None,160),2022:('GSW',-155,135),2023:('DEN',-380,300),2024:('BOS',-210,175),2025:('OKC',-700,500)}
def imp(ml): return 100/(ml+100) if ml>0 else -ml/(-ml+100)
print('\n--- implied winner probability and ex-ante expected change of the eventual winner card (symmetry assumption)')
for _,r in P.iterrows():
    y=int(r.year); fav,ml_f,ml_d=ODDS[y]
    if ml_f is None: pw=imp(ml_d)  # 2021: only the winner (underdog) price quoted
    else: pw=imp(ml_f)/(imp(ml_f)+imp(ml_d))
    print(y,'p(winner)=%.2f'%pw,'E[chg winner card]=%+.1f%%'%pct(pw*r.winner_abn+(1-pw)*r.loser_abn),'E[chg loser card]=%+.1f%%'%pct((1-pw)*r.winner_abn+pw*r.loser_abn))
# ---- placebo for the Finals-pair statistic (raw changes, pseudo-event dates days -60..-16) ----
pairs={2021:('giannis2021','booker2021'),2022:('curry2022','tatum2022'),2023:('jokic2023','butler2023'),2024:('brown2024','luka2024')}
raw_actual=[];null=[]
for y,(w,l) in pairs.items():
    gw=df[(df.case==w)&(df.tier=='Base')]; gl=df[(df.case==l)&(df.tier=='Base')]; ev=pd.Timestamp(FINALS[y])
    raw_actual.append((dlog(gw,ev)[0]+dlog(gl,ev)[0])/2)
    ps=[]
    for k in range(-60,-28):
        a=dlog(gw,ev+pd.Timedelta(days=k)); b=dlog(gl,ev+pd.Timedelta(days=k))
        if a and b: ps.append((a[0]+b[0])/2)
    null.append(np.array(ps))
act=np.mean(raw_actual); rng=np.random.default_rng(1)
sim=np.array([np.mean([rng.choice(n) for n in null]) for _ in range(20000)])
print('placebo pair-mean distribution: mean %+.1f%%, 5th pct %+.1f%%, min %+.1f%%'%(pct(sim.mean()),pct(np.percentile(sim,5)),pct(sim.min())))
print('\n--- pair placebo: actual mean raw pair change %+.1f%%; share of 20,000 placebo draws at or below it: %.4f; placebo draws per Finals:'%(pct(act),np.mean(sim<=act)),[len(n) for n in null])
# ---- partial resolution: Haliburton, Eastern Conference finals clinch (May 31, 2025); Finals Game 1 was June 5 ----
g=df[(df.case=='hali2025')]
for tier in ('Base','Silver'):
    r=dlog(g[g.tier==tier],pd.Timestamp('2025-05-31'),4); print('Haliburton ECF clinch, %s, days -4..-1 vs +1..+4:'%tier, None if r is None else 'chg %+.1f%% n=%d/%d Welch p=%.3f'%(pct(r[0]),r[1],r[2],r[3]))
# ---- tier check: Silver parallels, same window ----
print('\n--- Silver parallels, +/-14 days')
for c,y in [('tatum2024',2024),('sga2025',2025),('tatum2022',2022),('hali2025',2025),('brown2024',2024),('luka2024',2024)]:
    r=dlog(df[(df.case==c)&(df.tier=='Silver')],pd.Timestamp(FINALS[y])); print(c, None if r is None else 'chg %+.1f%% n=%d/%d Welch p=%.3f'%(pct(r[0]),r[1],r[2],r[3]))
# ---- pilot windows re-applied to the new data ----
print('\n--- pilot pre-windows vs pre-specified windows (Base, post = days +1..+14)')
for c,y,pre_days in [('tatum2024',2024,1),('brown2024',2024,3)]:
    g=df[(df.case==c)&(df.tier=='Base')]; ev=pd.Timestamp(FINALS[y]); d=(g.date-ev).dt.days
    pre=np.log(g.price_usd[(d>=-pre_days)&(d<=-1)]); post=np.log(g.price_usd[(d>=1)&(d<=14)])
    print(c,'pilot pre-window %d day(s): chg %+.1f%% (n=%d/%d, Welch p=%.3f)'%(pre_days,pct(post.mean()-pre.mean()),len(pre),len(post),stats.ttest_ind(post,pre,equal_var=False).pvalue))
# ---- pair statistic at other windows (controls were pulled for +/-14 days only, so +/-21 is raw) ----
print('\n--- pair statistic by window')
for w in (7,14,21):
    raw=[];adj=[]
    for y,(a,b) in pairs.items():
        ev=pd.Timestamp(FINALS[y]); ra=dlog(df[(df.case==a)&(df.tier=='Base')],ev,w); rb=dlog(df[(df.case==b)&(df.tier=='Base')],ev,w)
        if ra and rb:
            raw.append((y,(ra[0]+rb[0])/2))
            if w<=14:
                c,n=ctrl(y,w); adj.append((y,(ra[0]+rb[0])/2-c))
    rv=[v for _,v in raw]; print('+/-%d raw:'%w,[(y,round(pct(v),1)) for y,v in raw],'mean %+.1f%% n=%d p=%.3f'%(pct(np.mean(rv)),len(rv),stats.ttest_1samp(rv,0).pvalue))
    if adj:
        av=[v for _,v in adj]; print('+/-%d adjusted:'%w,[(y,round(pct(v),1)) for y,v in adj],'mean %+.1f%% n=%d p=%.3f'%(pct(np.mean(av)),len(av),stats.ttest_1samp(av,0).pvalue))
