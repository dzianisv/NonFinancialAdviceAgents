#!/usr/bin/env python3
"""Lump-sum vs split deployment into VOO. Hypothesis (pre-run, 2026-12-16):
split-over-12m beats lump on median terminal value (Den's memory of prior
backtest) -- test refutes or confirms. Benchmarks: lump = buy-and-hold,
S&P 500 = VOO itself, random-start distribution = all monthly starts.
IS start <2022, OOS start >=2022. Trials N=7 strategies x 4 horizons=28 primary cells
(+regime/episode/contributor splits, exploratory).
Extension 2026-12-17 (Den): G front-load exact schedule 50% day1 +
16.67% monthly x3 (months 1-3), recession/bear episodes 2020/2022/
2025/2026(censored), and ongoing-contributor scenarios normalized to
annual contribution=1 unit (initial cash 0.40, VOO sleeve 0.12).
Hypothesis pre-run: G sits between lump and split3/6 on median, with
drawdown closer to split6; contributor inflows shrink timing
differences to a small % of total portfolio. Costs 5bps/buy. Cash earns BIL total return;
0% sensitivity reported."""
import json, os
import numpy as np, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__))
def load(t):
    d=yf.download(t,period='max',auto_adjust=True,progress=False)['Close']
    if hasattr(d,'columns'): d=d.iloc[:,0]
    return d.dropna()
px=pd.DataFrame({t:load(t) for t in ['VOO','HYG','LQD','BIL']}).dropna()
px=px[px.index>='2010-09-01']
voo,bil=px.VOO,px.BIL
dd=voo/voo.rolling(252).max()-1
ratio=px.HYG/px.LQD; widen=ratio.pct_change(21)<0
dates=px.index
def idx_at(d): return dates.searchsorted(d)
def add_months(i,m):
    return idx_at(dates[i]+pd.DateOffset(months=m))
COST=0.0005
def run(start_i, strat, cash_ret=True):
    """returns dict horizon_months->terminal value of $1, and maxDD in yr1"""
    cash,shares=1.0,0.0; vals=[]
    def buy(amt,i):
        nonlocal cash,shares
        amt=min(amt,cash)
        if amt<=0: return
        shares+=amt*(1-COST)/voo.iloc[i]; cash-=amt
    def grow(i0,i1):
        nonlocal cash
        if cash_ret and i1>i0: cash*=bil.iloc[i1]/bil.iloc[i0]
    sched={ 'A':[(0,1.0)], 'B':[(m,1/12) for m in range(12)],
            'C':[(m,1/6) for m in range(6)], 'D':[(m,1/3) for m in range(3)],
            'G':[(0,0.5),(1,1/6),(2,1/6),(3,1/6)]}.get(strat)
    events={}  # day index -> buy fraction of original $1 (approx; cash may differ w/ BIL)
    if sched:
        for m,f in sched: events[add_months(start_i,m)]=f
    elif strat=='E':
        remaining=1.0
        for m in range(12):
            i=add_months(start_i,m)
            if m==11: events[i]=remaining; break
            if not widen.iloc[i-1] if i>0 else False:
                continue  # narrowing: skip/defer
            f=2/12 if dd.iloc[i-1]<=-0.10 else 1/12
            f=min(f,remaining); events[i]=f; remaining-=f
            if remaining<=1e-9: break
    elif strat=='F':
        end=add_months(start_i,12); hit=None
        for i in range(start_i,min(end,len(dates))):
            if dd.iloc[i]<=-0.15 and (i==0 or dd.iloc[i-1]>-0.15): hit=i;break
        events[hit if hit is not None else end]=1.0
    out={}; peak=1.0; maxdd=0.0; prev=start_i
    ev=sorted(events.items())
    for h in [12,24,36,60]:
        hi=add_months(start_i,h)
        if hi>=len(dates): out[h]=None; continue
        # process events up to hi (only first year has events)
        while ev and ev[0][0]<=hi:
            i,f=ev.pop(0); grow(prev,i); prev=i; buy(f,i)
        grow(prev,hi); prev=hi
        out[h]=shares*voo.iloc[hi]+cash
    # max DD during deployment year: replay daily
    cash,shares=1.0,0.0; ev=dict(events); peak=1.0; maxdd=0.0
    end=min(add_months(start_i,12),len(dates)-1)
    for i in range(start_i,end+1):
        if i>start_i and cash_ret: cash*=bil.iloc[i]/bil.iloc[i-1]
        if i in ev: buy(ev[i],i)
        v=shares*voo.iloc[i]+cash; peak=max(peak,v); maxdd=min(maxdd,v/peak-1)
    out['maxdd1y']=maxdd
    return out
starts=[i for i in range(len(dates)) if i==0 or dates[i].month!=dates[i-1].month]
starts=[i for i in starts if add_months(i,12)<len(dates)]
rows=[]
for si in starts:
    r={'start':str(dates[si].date()),'dd_start':float(dd.iloc[si]),
       'widening':bool(widen.iloc[si]) if si>21 else None,
       'oos':bool(dates[si]>=pd.Timestamp('2022-01-01'))}
    for s in 'ABCDEFG':
        o=run(si,s); 
        for h in [12,24,36,60]: r[f'{s}{h}']=o[h]
        r[f'{s}_dd']=o['maxdd1y']
    rows.append(r)
df=pd.DataFrame(rows)
def summ(sub,label):
    print(f"\n== {label} n_starts={len(sub)} ==")
    print("strat | med12 med24 med36 med60 | beatLump12/36 % | beatSplit6_36 % | p10_36 | medMaxDD1y")
    for s in 'ABCDEFG':
        med=[sub[f'{s}{h}'].median() for h in [12,24,36,60]]
        bl=[(lambda x: (x[f'{s}{h}']>x[f'A{h}']).mean()*100)(sub.dropna(subset=[f'{s}{h}'])) if s!='A' else 0 for h in [12,36]]
        print(f"{s} | "+" ".join(f"{m:.3f}" if pd.notna(m) else "  n/a" for m in med)+
              f" | {bl[0]:.0f}/{bl[1]:.0f} | {(lambda x:(x[f'{s}36']>x['C36']).mean()*100 if len(x) else 0)(sub.dropna(subset=[f'{s}36'])):.0f} | {sub[f'{s}36'].quantile(.1):.3f} | {sub[f'{s}_dd'].median()*100:.1f}%")
    return {s:{str(h):(None if pd.isna(sub[f'{s}{h}'].median()) else round(float(sub[f'{s}{h}'].median()),4)) for h in [12,24,36,60]} for s in 'ABCDEFG'}
res={}
res['full']=summ(df,'FULL starts 2010-2025')
res['is']=summ(df[~df.oos],'IS starts <2022')
res['oos']=summ(df[df.oos],'OOS starts >=2022 (overlap: effective n small)')
for lo,hi,lab in [(0,-.10,'dd 0..-10'),(-.10,-.20,'dd -10..-20'),(-.20,-1,'dd below -20')]:
    sub=df[(df.dd_start<=lo)&(df.dd_start>hi)] if lab!='dd 0..-10' else df[df.dd_start>-0.10]
    res[lab]=summ(sub,f'Start regime {lab}')
res['widening']=summ(df[df.widening==True],'Start credit widening')
res['narrowing']=summ(df[df.widening==False],'Start credit narrowing')
today=df[(df.dd_start<=-0.08)&(df.dd_start>=-0.15)&(df.widening==True)]
res['today_case']=summ(today,'TODAY CASE dd -8..-15% + widening')
# 0% cash sensitivity, B vs A 36m
b0=[run(si,'B',cash_ret=False)[36] for si in starts]
print(f"\n0% cash: B med36={pd.Series(b0).median():.3f} vs BIL-cash B med36={df.B36.median():.3f} vs lump A={df.A36.median():.3f}")
df.to_csv(os.path.join(HERE,'starts.csv'),index=False)
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1)
print("\nstarts",len(df),"range",df.start.iloc[0],df.start.iloc[-1])

# ================= 2026-12-17 extension: episodes + contributor ============
# Daily portfolio path for a fixed schedule strategy (A/B/C/D/G) or 'BIL'.
SCHEDS={'A':[(0,1.0)],'B':[(m,1/12) for m in range(12)],'C':[(m,1/6) for m in range(6)],
        'D':[(m,1/3) for m in range(3)],'G':[(0,0.5),(1,1/6),(2,1/6),(3,1/6)],'BIL':[]}
def path(si,strat,end_i,initial=1.0,contrib_yr=0.0):
    """Daily value; contributions contrib_yr/12 at months 0,1,2,... bought
    into VOO on arrival (5bps). Idle cash earns BIL. Returns (values Series,
    money_in Series)."""
    ev={}
    for m,f in SCHEDS[strat]: ev.setdefault(add_months(si,m),0.0); ev[add_months(si,m)]+=f*initial
    cev={}
    m=0
    while contrib_yr and add_months(si,m)<=end_i:
        cev[add_months(si,m)]=contrib_yr/12; m+=1
    cash,shares,money=initial,0.0,initial; vs,ms=[],[]
    for i in range(si,end_i+1):
        if i>si: cash*=bil.iloc[i]/bil.iloc[i-1]
        if i in cev: money+=cev[i]; shares+=cev[i]*(1-COST)/voo.iloc[i]
        if i in ev:
            a=min(ev[i],cash); shares+=a*(1-COST)/voo.iloc[i]; cash-=a
        vs.append(shares*voo.iloc[i]+cash); ms.append(money)
    ix=dates[si:end_i+1]
    return pd.Series(vs,index=ix),pd.Series(ms,index=ix)
def val_at(si,strat,months,**kw):
    hi=add_months(si,months)
    if hi>=len(dates): return None
    v,_=path(si,strat,hi,**kw); return float(v.iloc[-1])
def path_stats(si,strat,months=36,**kw):
    hi=min(add_months(si,months),len(dates)-1); v,money=path(si,strat,hi,**kw)
    maxdd=float((v/v.cummax()-1).min())
    loss_vs_in=float((v/money-1).min())
    below=v[ v<money ]
    # months until final recovery above money-in (None if ends below)
    if len(below)==0: uw=0.0
    elif v.iloc[-1]<money.iloc[-1]: uw=None
    else: uw=float((below.index[-1]-v.index[0]).days/30.44)
    return dict(maxdd=maxdd,loss_vs_money_in=loss_vs_in,underwater_months=uw,
                censored=bool(add_months(si,months)>=len(dates)),end=str(v.index[-1].date()))

# Today's-case starts, each one (historical behavior)
print("\n== TODAY CASE each start (dd -8..-15% + widening) 36m value of $1 ==")
print("start dd% | A lump D split3 C split6 B split12 G front | G-A pp G-C pp | DD1y A/C/G %")
today_rows=[]
for _,r in today.iterrows():
    print(f"{r.start} {r.dd_start*100:.1f} | "+" ".join(f"{r[s+'36']:.3f}" if pd.notna(r[s+'36']) else " n/a " for s in 'ADC BG'.replace(' ',''))+
          (f" | {(r.G36-r.A36)*100:+.1f} {(r.G36-r.C36)*100:+.1f}" if pd.notna(r.G36) else " | n/a")+
          f" | {r.A_dd*100:.1f}/{r.C_dd*100:.1f}/{r.G_dd*100:.1f}")
    today_rows.append({k:(None if pd.isna(v) else v) for k,v in r.to_dict().items()})
res['today_each_start']=today_rows

# Episodes: first matching start (monthly grid; 2026 daily, no monthly match)
EPISODES=[
 ('2020 COVID recession (NBER Feb-Apr 2020)','2020-03-02','monthly match'),
 ('2022 bear market (no NBER recession)','2022-06-01','monthly match'),
 ('2025 correction (VOO -18.7% close trough, not bear/recession)','2025-04-01','monthly match'),
 ('2026 current drawdown (censored)','2026-11-19','first DAILY match; no monthly start matched'),
]
ep_out={}
for name,dstr,note in EPISODES:
    si=idx_at(pd.Timestamp(dstr))
    print(f"\n== EPISODE {name} start {dates[si].date()} VOO {voo.iloc[si]:.2f} dd {dd.iloc[si]*100:.1f}% "
          f"HYG/LQD21 {(ratio.pct_change(21)).iloc[si]*100:.2f}% [{note}] ==")
    print("sleeve $1: strat | +3m +6m +12m +36m (or latest) | maxDDyr1 | lossVsInYr1 | underwater mo")
    ep={'start':str(dates[si].date()),'dd_start':float(dd.iloc[si]),'note':note,'sleeve':{},'contributor':{}}
    for s in 'ADCG':
        vals={h:val_at(si,s,h) for h in (3,6,12,36)}
        st=path_stats(si,s,36); st12=path_stats(si,s,12); st=dict(st,maxdd=st12['maxdd'],loss_vs_money_in=st12['loss_vs_money_in'])  # deployment-year DD
        latest=float(path(si,s,len(dates)-1)[0].iloc[-1]) if st['censored'] else None
        ep['sleeve'][s]=dict(vals={str(k):v for k,v in vals.items()},latest=latest,**st)
        print(f"{s} | "+" ".join(f"{vals[h]:.3f}" if vals[h] else " n/a " for h in (3,6,12,36))+
              (f" latest {latest:.3f}" if latest else "")+
              f" | {st['maxdd']*100:.1f}% | {st['loss_vs_money_in']*100:.1f}% | {st['underwater_months']}")
    # Contributor: annual contribution=1, initial 0.40 (all cash) and 0.12 (sleeve)
    for I,lab in [(0.40,'initial0.40'),(0.12,'initial0.12')]:
        print(f"contributor {lab}+1/yr monthly: strat | +12m +36m/latest | lossVsIn | timing vs lump36 (units, %port, %yrContrib)")
        base=None; crow={}
        for s in ['A','G','C','BIL']:
            v12=val_at(si,s,12,initial=I,contrib_yr=1.0); v36=val_at(si,s,36,initial=I,contrib_yr=1.0)
            st=path_stats(si,s,36,initial=I,contrib_yr=1.0); _12=path_stats(si,s,12,initial=I,contrib_yr=1.0); st=dict(st,maxdd=_12['maxdd'],loss_vs_money_in=_12['loss_vs_money_in'])
            latest=float(path(si,s,len(dates)-1,initial=I,contrib_yr=1.0)[0].iloc[-1]) if st['censored'] else None
            crow[s]=dict(v12=v12,v36=v36,latest=latest,**st)
            if s=='A': base=v36 if v36 else latest
            cur=v36 if v36 else latest
            print(f"{s} | {v12 if v12 else float('nan'):.3f} {cur:.3f}{' (latest,cens)' if not v36 else ''} | {st['loss_vs_money_in']*100:.1f}% | "
                  f"{cur-base:+.4f}u {(cur/base-1)*100:+.2f}%port {(cur-base)*100:+.1f}%yr")
        ep['contributor'][lab]=crow
    # contributions-only avg cost, first 12 monthly buys
    buys=[add_months(si,m) for m in range(12) if add_months(si,m)<len(dates)]
    sh=sum((1/12)*(1-COST)/voo.iloc[i] for i in buys); avg=(len(buys)/12)/sh
    ep['contrib_avg_cost']=dict(n_buys=len(buys),avg_cost=float(avg),start_price=float(voo.iloc[si]),
                                vs_start=float(avg/voo.iloc[si]-1))
    print(f"contributions first {len(buys)} buys avg cost {avg:.2f} vs start {voo.iloc[si]:.2f} ({(avg/voo.iloc[si]-1)*100:+.1f}%)")
    ep_out[name]=ep
res['episodes']=ep_out

# Pooled widening starts, contributor medians
print("\n== CONTRIBUTOR pooled widening starts (initial 0.40 + 1/yr) ==")
wid=[si for si in starts if si>21 and bool(widen.iloc[si])]
for lab,sel in [('widening',wid),('today-case',[idx_at(pd.Timestamp(r.start)) for _,r in today.iterrows()])]:
    rows=[]
    for si in sel:
        r={}
        for s in ['A','G','C','BIL']:
            for h in (12,36): r[f'{s}{h}']=val_at(si,s,h,initial=0.40,contrib_yr=1.0)
            r[f'{s}_loss']=path_stats(si,s,12,initial=0.40,contrib_yr=1.0)['loss_vs_money_in']
        rows.append(r)
    cdf=pd.DataFrame(rows); print(f"-- {lab} n={len(cdf)} (36m n={cdf.A36.notna().sum()})")
    out={}
    for s in ['A','G','C','BIL']:
        d36=(cdf[f'{s}36']-cdf['A36'])
        out[s]=dict(med12=float(cdf[f'{s}12'].median()),med36=float(cdf[f'{s}36'].median()),
                    med_loss_vs_in=float(cdf[f'{s}_loss'].median()),
                    med_diff_vs_lump36=float(d36.median()),
                    med_diff_pct_port=float((d36/cdf['A36']).median()*100))
        print(f"{s} med12 {out[s]['med12']:.3f} med36 {out[s]['med36']:.3f} lossVsIn {out[s]['med_loss_vs_in']*100:.1f}% "
              f"diffVsLump36 {out[s]['med_diff_vs_lump36']:+.4f}u ({out[s]['med_diff_pct_port']:+.2f}% port, {out[s]['med_diff_vs_lump36']*100:+.1f}% of 1yr contrib)")
    res[f'contributor_{lab}']=out

# Beta/alpha 2016 cohort (daily, rf=0), G/C/B
si16=idx_at(pd.Timestamp('2016-01-04'))
print("\n== BETA/ALPHA 2016 cohort vs VOO rf=0 ==")
res['beta_alpha']={}
for s in 'GCB':
    v,_=path(si16,s,len(dates)-1); rs=v.pct_change().dropna(); rm=voo.loc[rs.index].pct_change().reindex(rs.index)
    ba={}
    for lab,mask in [('full',rs.index>=rs.index[0]),('oos',rs.index>=pd.Timestamp('2022-01-01'))]:
        x,y=rm[mask].dropna(),rs[mask].loc[rm[mask].dropna().index]
        beta=float(np.cov(y,x)[0,1]/np.var(x,ddof=1)); alpha=float((y.mean()-beta*x.mean())*252*100)
        ba[lab]=dict(beta=beta,alpha_pct_yr=alpha)
    res['beta_alpha'][s]=ba
    print(s, {k:{kk:round(vv,3) for kk,vv in v.items()} for k,v in ba.items()})

# Audit: independent recomputation (price-ratio arithmetic, no path())
def audit_G(si,months=36):
    hi=add_months(si,months); cash=1.0; sh=0.0; prev=si
    for m,f in [(0,.5),(1,1/6),(2,1/6),(3,1/6)]:
        i=add_months(si,m); cash*=bil.iloc[i]/bil.iloc[prev]; prev=i
        a=min(f,cash); sh+=a*(1-COST)/voo.iloc[i]; cash-=a
    cash*=bil.iloc[hi]/bil.iloc[prev]
    return sh*voo.iloc[hi]+cash
si0=idx_at(pd.Timestamp('2020-03-02'))
print(f"\nAUDIT G 2020-03-02 36m independent={audit_G(si0):.4f} path={val_at(si0,'G',36):.4f}")
wdf=df[df.widening==True]
print(f"AUDIT G widening med36 from starts df={wdf.G36.median():.4f} recomputed="
      f"{pd.Series([audit_G(si) if add_months(si,36)<len(dates) else np.nan for si in wid]).median():.4f} n={wdf.G36.notna().sum()}")
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=str)
print("results.json updated")

# Chart: episode sleeve paths + contributor 2022 + widening median path
if '--chart' in __import__('sys').argv or True:
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(3,2,figsize=(14,13)); axes=axes.ravel()
    cols={'A':'black','D':'#888888','C':'#2166ac','G':'#d73027','BIL':'#1a9850'}
    names={'A':'lump','D':'split3','C':'split6','G':'front-load 50+16.7x3','BIL':'initial in BIL (wait)'}
    for ax,(name,dstr,note) in zip(axes[:4],EPISODES):
        si=idx_at(pd.Timestamp(dstr)); hi=min(add_months(si,36),len(dates)-1)
        # widening shading
        seg=widen.iloc[si:hi+1]
        for i in range(len(seg)-1):
            if bool(seg.iloc[i]): ax.axvspan(seg.index[i],seg.index[i+1],color='red',alpha=0.06,lw=0)
        for s in 'ADCG':
            v,_=path(si,s,hi); ax.plot(v.index,v,label=names[s],color=cols[s],lw=2.2 if s=='G' else 1.4)
        ax.axhline(1,color='k',lw=.7,ls='--'); ax.set_title(f"{name}\nstart {dates[si].date()} VOO dd {dd.iloc[si]*100:.1f}%, sleeve $1 (red=widening)",fontsize=10)
        ax.grid(alpha=.3); ax.legend(fontsize=8)
    # contributor 2022
    ax=axes[4]; si=idx_at(pd.Timestamp('2022-06-01')); hi=add_months(si,36)
    for s in ['A','G','C','BIL']:
        v,m=path(si,s,hi,initial=0.40,contrib_yr=1.0); ax.plot(v.index,v,label=names[s],color=cols[s],lw=2.2 if s=='G' else 1.4)
    ax.plot(m.index,m,color='k',ls='--',lw=.9,label='money in')
    ax.set_title('Contributor 2022 bear: initial 0.40 + 1.0/yr monthly\n(units of annual contribution)',fontsize=10); ax.grid(alpha=.3); ax.legend(fontsize=8)
    # pooled widening: median sleeve value at horizons
    ax=axes[5]; wdf=df[df.widening==True]
    for s in 'ADCG':
        ys=[1.0]+[float(wdf[f'{s}{h}'].median()) for h in (12,24,36,60)]
        ax.plot([0,12,24,36,60],ys,marker='o',label=names[s],color=cols[s],lw=2.2 if s=='G' else 1.4)
    ax.set_title(f"Pooled widening starts n={len(wdf)}: median sleeve $1\nG beta {res['beta_alpha']['G']['full']['beta']:.2f} alpha {res['beta_alpha']['G']['full']['alpha_pct_yr']:+.2f}%/yr (2016 cohort, rf=0; OOS beta 1.00)",fontsize=10)
    ax.set_xlabel('months after start'); ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.suptitle('VOO deployment: lump vs split vs front-load, episodes + contributor (VOO = S&P 500 buy-and-hold = lump)',fontsize=13)
    fig.tight_layout(); os.makedirs(os.path.join(HERE,'img'),exist_ok=True)
    fig.savefig(os.path.join(HERE,'img','chart.webp'),dpi=130)
    fig.savefig('/tmp/chart.png',dpi=110)
    print('chart saved')
