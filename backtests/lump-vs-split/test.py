#!/usr/bin/env python3
"""Lump-sum vs split deployment into VOO. Hypothesis (pre-run, 2026-12-16):
split-over-12m beats lump on median terminal value (Den's memory of prior
backtest) -- test refutes or confirms. Benchmarks: lump = buy-and-hold,
S&P 500 = VOO itself, random-start distribution = all monthly starts.
IS start <2022, OOS start >=2022. Trials N=6 strategies x 4 horizons=24 cells
(+regime splits, exploratory). Costs 5bps/buy. Cash earns BIL total return;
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
            'C':[(m,1/6) for m in range(6)], 'D':[(m,1/3) for m in range(3)]}.get(strat)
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
    for s in 'ABCDEF':
        o=run(si,s); 
        for h in [12,24,36,60]: r[f'{s}{h}']=o[h]
        r[f'{s}_dd']=o['maxdd1y']
    rows.append(r)
df=pd.DataFrame(rows)
def summ(sub,label):
    print(f"\n== {label} n_starts={len(sub)} ==")
    print("strat | med12 med24 med36 med60 | beatLump12/36 % | p10_36 | medMaxDD1y")
    for s in 'ABCDEF':
        med=[sub[f'{s}{h}'].median() for h in [12,24,36,60]]
        bl=[(sub[f'{s}{h}']>sub[f'A{h}']).mean()*100 if s!='A' else 0 for h in [12,36]]
        print(f"{s} | "+" ".join(f"{m:.3f}" if pd.notna(m) else "  n/a" for m in med)+
              f" | {bl[0]:.0f}/{bl[1]:.0f} | {sub[f'{s}36'].quantile(.1):.3f} | {sub[f'{s}_dd'].median()*100:.1f}%")
    return {s:{str(h):(None if pd.isna(sub[f'{s}{h}'].median()) else round(float(sub[f'{s}{h}'].median()),4)) for h in [12,24,36,60]} for s in 'ABCDEF'}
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
