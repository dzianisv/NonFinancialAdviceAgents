#!/usr/bin/env python3
"""Drop deployment: lump vs price ladder vs time DCA vs hybrid, credit-conditioned.
Hypothesis (pre-run, 2026-12-16): on a -20%/-25% dip event, splitting deployment
(ladder/DCA/hybrid) cuts drawdown/regret vs lump at small median cost; lump is
best when credit is widening (capitulation bounce), splitting best when narrowing.
Universes: Mag-7 pooled, VOO, QQQ. Event = first close <= tier below trailing
252d closing high, per episode (re-arm after recovery above tier+10pp).
Credit: HYG/LQD ratio 21d change <0 = widening (proxy, labeled).
Deploy $1: A lump; B ladder 25% x4 at tier/tier-5/-10/-15 (forced +126d);
C DCA 25% at 0/21/42/63d; D hybrid 50% event, 25% at tier-5 or +21d,
25% at tier-10 or +63d; E lump if widening else DCA; F wait close>50d MA (cap 126d).
Idle cash earns BIL. Costs 5bps/buy. Horizons 126/252d from event.
IS event <2022 (purged: 252d window crossing 2022 dropped from IS), OOS >=2022 headline.
Trials N = 6 strategies x 3 universes x 2 tiers x 2 horizons = 72 primary cells
(+ credit splits exploratory). Benchmarks: lump A, random-day lump same asset,
VOO same window. Hindsight Mag-7 universe caveat."""
import json, os
import numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
MAG7 = ['AAPL','MSFT','GOOGL','AMZN','NVDA','META','TSLA']
TICKERS = MAG7 + ['VOO','QQQ','HYG','LQD','BIL']
def load(t):
    d = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False)['Close']
    if hasattr(d, 'columns'): d = d.iloc[:,0]
    return d.dropna()
px = pd.DataFrame({t: load(t) for t in TICKERS}).dropna()
px = px[px.index >= '2015-01-01']
dates = px.index; N = len(dates)
ratio = px.HYG/px.LQD
widen = (ratio.pct_change(21) < 0).values
bil = px.BIL.values
COST = 0.0005

def events_for(ticker, tier):
    p = px[ticker].values
    high = pd.Series(p).rolling(252).max().values
    dd = p/high - 1
    ev, armed = [], True
    for i in range(252, N):
        if dates[i] < pd.Timestamp('2016-01-01'): continue
        if not armed and dd[i] > tier + 0.10: armed = True
        if armed and dd[i] <= tier and dd[i-1] > tier:
            ev.append((i, high[i])); armed = False
    return ev, dd

def schedule(strat, i0, p, ref_high, tier, is_widen):
    """list of (day_offset, fraction, forced_bool)"""
    def first_hit(level, cap):
        for k in range(cap+1):
            if i0+k < N and p[i0+k] <= (1+level)*ref_high: return k
        return None
    if strat == 'A': return [(0,1.0,False)]
    if strat == 'B':
        out=[]
        for j,lv in enumerate([tier, tier-0.05, tier-0.10, tier-0.15]):
            if j==0: out.append((0,0.25,False)); continue
            k = first_hit(lv,126)
            out.append((k if k is not None else 126, 0.25, k is None))
        return out
    if strat == 'C': return [(k,0.25,False) for k in (0,21,42,63)]
    if strat == 'D':
        out=[(0,0.5,False)]
        for lv,cap in [(tier-0.05,21),(tier-0.10,63)]:
            k=first_hit(lv,cap)
            out.append((k if k is not None else cap,0.25,k is None))
        return out
    if strat == 'E':
        return [(0,1.0,False)] if is_widen else [(k,0.25,False) for k in (0,21,42,63)]
    if strat == 'F':
        ma = pd.Series(p).rolling(50).mean().values
        for k in range(1,127):
            if i0+k<N and p[i0+k] > ma[i0+k]: return [(k,1.0,False)]
        return [(126,1.0,True)]
    raise ValueError(strat)

def simulate(i0, p, sched, horizon, cost=COST):
    """value path offsets 0..horizon, terminal, maxDD first 126d, full-deploy day, forced frac"""
    cash, shares = 1.0, 0.0
    buys = {}
    for k,f,forced in sched: buys[k] = buys.get(k,0)+f
    vals=[]; full_day=None; deployed=0.0
    for k in range(horizon+1):
        i=i0+k
        if k>0: cash *= bil[i]/bil[i-1]
        if k in buys:
            amt=min(buys[k],cash); shares += amt*(1-cost)/p[i]; cash-=amt; deployed+=buys[k]
            if deployed>=0.999 and full_day is None: full_day=k
        vals.append(shares*p[i]+cash)
    vals=np.array(vals)
    w=vals[:127]; peak=np.maximum.accumulate(w); maxdd=float((w/peak-1).min())
    forced_frac=sum(f for k,f,fo in sched if fo)
    return vals, float(vals[-1]), maxdd, full_day, forced_frac

rows=[]; paths={}  # (universe,tier,strat) -> list of 253d value paths (Mag7 only stored all)
for universe, tickers in [('Mag7',MAG7),('VOO',['VOO']),('QQQ',['QQQ'])]:
    for tier in (-0.20,-0.25):
        for t in tickers:
            ev,_ = events_for(t,tier); p=px[t].values
            for i0,ref in ev:
                if i0+126 >= N: continue
                rec={'universe':universe,'ticker':t,'tier':tier,'date':str(dates[i0].date()),
                     'widening':bool(widen[i0]),'oos':bool(dates[i0]>=pd.Timestamp('2022-01-01')),
                     'purge_is':bool(dates[i0]<pd.Timestamp('2022-01-01') and dates[min(i0+252,N-1)]>=pd.Timestamp('2022-01-01'))}
                # VOO same-window return benchmark
                rec['voo126']=float(px.VOO.values[i0+126]/px.VOO.values[i0]-1)
                rec['voo252']=float(px.VOO.values[i0+252]/px.VOO.values[i0]-1) if i0+252<N else None
                for s in 'ABCDEF':
                    sch=schedule(s,i0,p,ref,tier,rec['widening'])
                    for h in (126,252):
                        if i0+h>=N: rec[f'{s}{h}']=None; continue
                        vals,term,maxdd,full,forced=simulate(i0,p,sch,h)
                        rec[f'{s}{h}']=term
                        if h==252:
                            rec[f'{s}_maxdd126']=maxdd; rec[f'{s}_fullday']=full; rec[f'{s}_forced']=forced
                            if universe=='Mag7' and tier==-0.20:
                                paths.setdefault(s,[]).append((rec['date'],rec['widening'],vals))
                rows.append(rec)
df=pd.DataFrame(rows)
# regret per event/horizon
for h in (126,252):
    best=df[[f'{s}{h}' for s in 'ABCDEF']].max(axis=1)
    for s in 'ABCDEF': df[f'{s}_regret{h}']=best-df[f'{s}{h}']

rng=np.random.default_rng(7)
def paired_p(sub,s,h):
    d=(sub[f'{s}{h}']-sub[f'A{h}']).dropna().values
    if len(d)<5: return None
    meds=[np.median(rng.choice(d,len(d),replace=True)) for _ in range(2000)]
    return float((np.array(meds)>0).mean())

def summ(sub,label,store):
    print(f"\n== {label} n={len(sub)} ==")
    print("strat | med126 med252 | p10_252 | medMaxDD126 | medRegret252 | medFullDay | forced% | P> lump252")
    out={}
    for s in 'ABCDEF':
        r={'n':int(sub[f'{s}252'].notna().sum()),
           'med126':None if sub[f'{s}126'].isna().all() else round(float(sub[f'{s}126'].median()),4),
           'med252':None if sub[f'{s}252'].isna().all() else round(float(sub[f'{s}252'].median()),4),
           'p10_252':None if sub[f'{s}252'].isna().all() else round(float(sub[f'{s}252'].quantile(.1)),4),
           'mean252':None if sub[f'{s}252'].isna().all() else round(float(sub[f'{s}252'].mean()),4),
           'med_maxdd126':round(float(sub[f'{s}_maxdd126'].median()),4),
           'med_regret252':None if sub[f'{s}_regret252'].isna().all() else round(float(sub[f'{s}_regret252'].median()),4),
           'med_fullday':float(sub[f'{s}_fullday'].median()),
           'forced_frac_mean':round(float(sub[f'{s}_forced'].mean()),4),
           'p_beat_lump252':paired_p(sub,s,252) if s!='A' else None}
        out[s]=r
        f=lambda x: ' n/a ' if x is None else f"{x:.3f}"
        print(f"{s} | {f(r['med126'])} {f(r['med252'])} | {f(r['p10_252'])} | {r['med_maxdd126']*100:.1f}% | {f(r['med_regret252'])} | {r['med_fullday']:.0f}d | {r['forced_frac_mean']*100:.0f}% | {f(r['p_beat_lump252'])}")
    store[label]=out; return out

res={}
for universe in ('Mag7','VOO','QQQ'):
    for tier in (-0.20,-0.25):
        base=df[(df.universe==universe)&(df.tier==tier)]
        summ(base[base.oos],f"{universe} {int(tier*100)}% OOS",res)
        summ(base[(~base.oos)&(~base.purge_is)],f"{universe} {int(tier*100)}% IS(purged)",res)
        summ(base[base.oos&base.widening],f"{universe} {int(tier*100)}% OOS widening",res)
        summ(base[base.oos&~base.widening],f"{universe} {int(tier*100)}% OOS narrowing",res)
        summ(base[base.widening],f"{universe} {int(tier*100)}% FULL widening",res)
        summ(base[~base.widening],f"{universe} {int(tier*100)}% FULL narrowing",res)

# random-day lump benchmark per universe asset (252d, all days 2016+)
rand={}
for universe,tickers in [('Mag7',MAG7),('VOO',['VOO']),('QQQ',['QQQ'])]:
    rets=[]
    for t in tickers:
        p=px[t].values
        for i in range(252,N-252):
            if dates[i]>=pd.Timestamp('2016-01-01'): rets.append(p[i+252]/p[i]*(1-COST))
    rand[universe]={'n_days':len(rets),'med252':round(float(np.median(rets)),4),'p10_252':round(float(np.quantile(rets,.1)),4)}
print("\nRandom-day lump 252d:",rand); res['random_day']=rand

# beta/alpha: event 252 return vs VOO same window, Mag7 -20
ba={}
for lab,sub in [('full',df[(df.universe=='Mag7')&(df.tier==-0.20)]),
                ('oos',df[(df.universe=='Mag7')&(df.tier==-0.20)&df.oos])]:
    ba[lab]={}
    for s in 'ABCDEF':
        d=sub[[f'{s}252','voo252']].dropna()
        y=d[f'{s}252'].values-1; x=d['voo252'].values
        beta=float(np.cov(x,y)[0,1]/np.var(x)); alpha=float(y.mean()-beta*x.mean())
        ba[lab][s]={'beta':round(beta,3),'alpha_252':round(alpha,4),'n':len(d)}
print("Beta/alpha Mag7 -20 (rf=0, per-252d alpha):",json.dumps(ba)); res['beta_alpha']=ba

# OOS sub-period by event year, Mag7 -20, med252
sub=df[(df.universe=='Mag7')&(df.tier==-0.20)&df.oos].copy()
sub['year']=pd.to_datetime(sub.date).dt.year
sp={}
print("\nOOS sub-period Mag7 -20 med252 by year:")
for y,g in sub.groupby('year'):
    sp[str(y)]={'n':len(g),**{s:(None if g[f'{s}252'].isna().all() else round(float(g[f'{s}252'].median()),3)) for s in 'ABCDEF'}}
    print(y,sp[str(y)])
res['subperiod']=sp

# 2x cost sensitivity headline: Mag7 -20 OOS widening med252 recomputed
sens={}
base=df[(df.universe=='Mag7')&(df.tier==-0.20)&df.oos&df.widening]
for s in 'ABCDEF':
    vals=[]
    for _,r in base.iterrows():
        i0=dates.get_loc(pd.Timestamp(r.date)); p=px[r.ticker].values
        ref=pd.Series(p).rolling(252).max().values[i0]
        sch=schedule(s,i0,p,ref,-0.20,True)
        if i0+252<N: vals.append(simulate(i0,p,sch,252,cost=0.001)[1])
    sens[s]=round(float(np.median(vals)),4) if vals else None
print("2x cost (10bps) Mag7 -20 OOS widening med252:",sens); res['cost2x']=sens

df.to_csv(os.path.join(HERE,'events.csv'),index=False)
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1)
print("\nevents",len(df),"range",df.date.min(),df.date.max())
print(df.groupby(['universe','tier','oos']).size())

# ---- chart: cohort median path Mag7 -20 (all) + credit regime panel ----
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,1,figsize=(12,8),gridspec_kw={'height_ratios':[3,1.2]},sharex=False)
ax=axes[0]
labels={'A':'A lump','B':'B price ladder','C':'C time DCA x4','D':'D hybrid','E':'E credit-conditional','F':'F wait >50d MA'}
for s in 'ABCDEF':
    arr=np.array([v for d,w,v in paths[s] if len(v)==253])
    med=np.median(arr,axis=0)
    cagr=(med[-1])**(252/252)-1
    ax.plot(med,label=f"{labels[s]} med252 {med[-1]:.3f} (n={len(arr)})",lw=1.8)
# VOO lump cohort benchmark path approx via events
voo_paths=[]
for _,r in df[(df.universe=='Mag7')&(df.tier==-0.20)].iterrows():
    i0=dates.get_loc(pd.Timestamp(r.date))
    if i0+252<N: voo_paths.append(px.VOO.values[i0:i0+253]/px.VOO.values[i0])
ax.plot(np.median(np.array(voo_paths),axis=0),'k--',lw=1.5,label='VOO lump same windows (S&P 500)')
ax.axhline(1,color='gray',lw=.8); ax.set_ylabel('$1 deployed, median value')
ax.set_xlabel('trading days since -20% event'); ax.grid(alpha=.3); ax.legend(fontsize=8,ncol=2)
b=ba['oos']
ax.set_title("Drop deployment at Mag-7 -20% events 2016-2026: median cohort path\n"
             f"OOS beta/alpha252 vs VOO (rf=0): A {b['A']['beta']}/{b['A']['alpha_252']:+.3f}  "
             f"B {b['B']['beta']}/{b['B']['alpha_252']:+.3f}  C {b['C']['beta']}/{b['C']['alpha_252']:+.3f}  "
             f"D {b['D']['beta']}/{b['D']['alpha_252']:+.3f}  E {b['E']['beta']}/{b['E']['alpha_252']:+.3f}  F {b['F']['beta']}/{b['F']['alpha_252']:+.3f}",fontsize=10)
ax2=axes[1]
r21=ratio.pct_change(21)*100
ax2.plot(dates,r21,lw=1,color='navy')
ax2.axhline(0,color='gray',lw=.8)
ax2.fill_between(dates,r21,0,where=(r21<0),color='red',alpha=.25,label='widening (fear)')
ax2.fill_between(dates,r21,0,where=(r21>=0),color='green',alpha=.20,label='narrowing (calm)')
ax2.axvline(pd.Timestamp('2022-01-01'),color='black',ls='--',lw=1)
ax2.text(pd.Timestamp('2022-01-01'),ax2.get_ylim()[1]*0.9,' OOS',fontsize=8)
ax2.set_ylabel('HYG/LQD 21d %'); ax2.grid(alpha=.3); ax2.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(HERE,'img','chart.webp'),dpi=130)
fig.savefig(os.path.join(HERE,'img','chart.png'),dpi=130)
print("chart saved")
