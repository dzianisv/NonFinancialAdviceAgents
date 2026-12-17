#!/usr/bin/env python3
"""Missed entry: after a dip tranche rallies before you place it, don't chase?

Hypothesis (recorded 2026-12-17 before the run, from live advice Muse gave
that morning): if a fresh -20%/-25% dip tranche was not placed on day 1 and
the price rallied +3/+5/+10% within 1-5 sessions, waiting for a retest of the
setup price (or the next fresh dip alert) beats buying the tranche now at the
rallied price, even after counting episodes where the retest never comes.

Protocol, no look-ahead at decision time: setup = first close <= tier vs
trailing 252d closing high, per episode (re-arm above tier+10pp), Suite 1 /
starter-limits definitions. Decision day = first session k=1..5 where close
>= setup*(1+r), r in 3/5/10%. Episodes that never rally that much are not in
that cell -- the investor never faces the question. Horizon 252 td FROM THE
DECISION DAY, $1, idle BIL, 5bps/buy, close-based fills.
  NOW        buy at rallied decision close
  RET63/126  limit at original setup price; unfilled stays BIL
  RET63F/126F same, forced buy at expiry
  NEXT       next fresh alert: first -20% close after a recovery above -15%
             (drawdown vs trailing 252d high, evaluated after decision day);
             none within horizon = BIL
  HALF       half now, half RET126
  WEIN       T-bills until name above rising 150d MA, then lump
  DAY0       hypothetical on-time buy, marked over same decision window (context)
Flat case (MSFT-like): decision k=2, price within +/-2% of setup; same strats.
Credit: HYG/LQD 21d <0 at setup = widening (proxy, labelled). Universes
Pool30, G2010 (honest), MagW (hindsight). IS <2022 purged, OOS >=2022 headline.
Trials: 9 strategies x 2 tiers x 4 decision cells x 3 universes; credit splits
exploratory but pre-declared (live case is widening). Paired bootstrap vs NOW.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__))
MAGW="AAPL MSFT GOOGL AMZN NVDA META TSLA AVGO TSM ASML AMD PLTR COIN".split()
POOL30=["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX","JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
G2010=("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL C MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
UNIV=[('Pool30',POOL30),('G2010',G2010),('MagW',MAGW)]
COST=0.0005; SPLIT=pd.Timestamp('2022-01-01')
STRATS=['NOW','RET63','RET126','RET63F','RET126F','NEXT','HALF','WEIN','DAY0']
def load(t):
    d=yf.download(t,start='2009-01-01',auto_adjust=True,progress=False)['Close']
    if hasattr(d,'columns'): d=d.iloc[:,0]
    return d.dropna()
tickers=sorted(set(MAGW+POOL30+G2010+['VOO','HYG','LQD','BIL']))
px=pd.DataFrame({t:load(t) for t in tickers})
px=px[px.index>='2010-01-01'].dropna(subset=['VOO','HYG','LQD','BIL'])
dates=px.index; N=len(dates)
ratio=px.HYG/px.LQD; widen=(ratio.pct_change(21)<0).values; bil=px.BIL.values; voo=px.VOO.values
def simulate(i0,p,buys,h=252,init_shares=0.0,init_cash=1.0):
    cash,shares,vals=init_cash,init_shares,[]
    b={}
    for k,f in buys: b[k]=b.get(k,0)+f
    for k in range(h+1):
        i=i0+k
        if k>0: cash*=bil[i]/bil[i-1]
        if k in b:
            amt=min(b[k],cash); shares+=amt*(1-COST)/p[i]; cash-=amt
        vals.append(shares*p[i]+cash)
    v=np.array(vals); peak=np.maximum.accumulate(v)
    return v,float(v[-1]),float((v/peak-1).min())
rows=[]; paths={}
for uname,ts in UNIV:
  for t in ts:
    s=px[t].dropna(); p=np.full(N,np.nan); p[[dates.get_loc(d) for d in s.index]]=s.values
    ser=pd.Series(p); high=ser.rolling(252,min_periods=252).max().values
    ma=ser.rolling(150).mean().values; malag=np.roll(ma,21); malag[:21]=np.nan
    dd=p/high-1
    for tier in (-0.20,-0.25):
      armed=True
      for i0 in range(252,N-260):
        if dates[i0]<pd.Timestamp('2011-01-01') or np.isnan(dd[i0]): continue
        if not armed and dd[i0]>tier+0.10: armed=True
        if not (armed and dd[i0]<=tier and dd[i0-1]>tier): continue
        armed=False
        if np.isnan(p[i0:i0+258]).any(): continue
        p0=p[i0]
        cells={}
        for r in (3,5,10):
            k=next((k for k in range(1,6) if p[i0+k]>=p0*(1+r/100)),None)
            if k: cells[f'rally{r}']=k
        if abs(p[i0+2]/p0-1)<=0.02: cells['flat2']=2
        for cell,kd in cells.items():
            id_=i0+kd
            if id_+252>=N or np.isnan(p[id_:id_+253]).any(): continue
            rec=dict(universe=uname,ticker=t,date=str(dates[i0].date()),dec_date=str(dates[id_].date()),
                     tier=int(-tier*100),cell=cell,kd=int(kd),rally=float(p[id_]/p0-1),
                     widening=bool(widen[i0]),oos=bool(dates[i0]>=SPLIT),
                     purge=bool(dates[i0]<SPLIT and dates[id_+252]>=SPLIT),
                     voo252=float(voo[id_+252]/voo[id_]),bil252=float(bil[id_+252]/bil[id_]))
            def retest(e): return next((k for k in range(1,e+1) if p[id_+k]<=p0),None)
            def nxt():
                recov=False
                for k in range(1,253):
                    if dd[id_+k]>-0.15: recov=True
                    elif recov and dd[id_+k]<=-0.20: return k
                return None
            for st in STRATS:
                filled=None; buys=[]
                if st=='NOW': buys=[(0,1.0)]
                elif st=='DAY0': buys=[]
                elif st in ('RET63','RET126','RET63F','RET126F'):
                    e=int(st[3:].rstrip('F')); k=retest(e); filled=k is not None
                    buys=[(k,1.0)] if k else ([(e,1.0)] if st.endswith('F') else [])
                    rec[st+'_wait']=k
                elif st=='NEXT':
                    k=nxt(); filled=k is not None; buys=[(k,1.0)] if k else []; rec['NEXT_wait']=k
                elif st=='HALF':
                    k=retest(126); filled=k is not None; buys=[(0,0.5)]+([(k,0.5)] if k else [])
                elif st=='WEIN':
                    k=next((k for k in range(1,253) if p[id_+k]>ma[id_+k] and ma[id_+k]>malag[id_+k]),None)
                    filled=k is not None; buys=[(k,1.0)] if k else []
                if st=='DAY0':
                    v,term,maxdd=simulate(id_,p,[],init_shares=(1-COST)/p0,init_cash=0.0)
                    # scale so decision-day value shows rally; terminal per $1 at setup
                else: v,term,maxdd=simulate(id_,p,buys)
                rec[st]=term; rec[st+'_dd']=maxdd; rec[st+'_126']=float(v[126])
                if filled is not None: rec[st+'_fill']=bool(filled)
                if uname=='Pool30' and tier==-0.20 and cell=='rally5' and st in ('NOW','RET126','RET126F','NEXT','HALF','WEIN'):
                    paths.setdefault(st,[]).append(v)
                    if st=='NOW': paths.setdefault('_widen',[]).append(bool(widen[i0])); paths.setdefault('_oos',[]).append(bool(dates[i0]>=SPLIT))
            rows.append(rec)
df=pd.DataFrame(rows); df.to_csv(os.path.join(HERE,'events.csv'),index=False)
rng=np.random.default_rng(7)
def boot(a,b,n=4000):
    d=np.array(a,dtype=float)-np.array(b,dtype=float); d=d[~np.isnan(d)]
    if len(d)<5: return None
    return float((np.median(rng.choice(d,(n,len(d))),axis=1)>0).mean())
def summ(sub):
    out={}
    for st in STRATS:
        x=sub[st].dropna()
        if len(x)==0: continue
        e=dict(n=int(len(x)),mean=round(float(x.mean()),3),med=round(float(x.median()),3),
               p10=round(float(x.quantile(.1)),3),uw12=round(float((x<1).mean()),3),
               maxdd=round(float(sub[st+'_dd'].median()),3))
        if st+'_fill' in sub and sub[st+'_fill'].notna().any():
            f=sub[sub[st+'_fill']==True]; u=sub[sub[st+'_fill']==False]
            e['fillrate']=round(float(sub[st+'_fill'].mean()),3)
            if len(f): e['mean_filled']=round(float(f[st].mean()),3)
            if len(u): e['mean_unfilled']=round(float(u[st].mean()),3); e['now_when_unfilled']=round(float(u['NOW'].mean()),3)
        if st not in ('NOW',): e['P_beats_now']=boot(sub[st],sub['NOW']); e['beats_now']=round(float((sub[st]>sub['NOW']).mean()),3)
        out[st]=e
    out['_bench']=dict(voo_mean=round(float(sub.voo252.mean()),3),voo_med=round(float(sub.voo252.median()),3),
                       bil=round(float(sub.bil252.median()),3),n=int(len(sub)),
                       med_rally=round(float(sub.rally.median()),3))
    return out
res={}
for uname in ('Pool30','G2010','MagW'):
 for tier in (20,25):
  for cell in ('rally3','rally5','rally10','flat2'):
   base=df[(df.universe==uname)&(df.tier==tier)&(df.cell==cell)]
   for lab,sub in [('full',base),('OOS',base[base.oos]),('IS',base[(~base.oos)&(~base.purge)]),
                   ('widen',base[base.widening]),('narrow',base[~base.widening]),
                   ('OOS_widen',base[base.oos&base.widening]),('OOS_narrow',base[base.oos&~base.widening])]:
     if len(sub)>=5: res[f'{uname}_{tier}_{cell}_{lab}']=summ(sub)
# pooled tiers for live case power (episodes may appear in both tiers; labelled)
for cell in ('rally3','rally5','rally10','flat2'):
  base=df[(df.universe=='Pool30')&(df.cell==cell)]
  for lab,sub in [('full',base),('OOS',base[base.oos]),('widen',base[base.widening]),('OOS_widen',base[base.oos&base.widening]),('narrow',base[~base.widening])]:
    if len(sub)>=5: res[f'Pool30_pooled_{cell}_{lab}']=summ(sub)
# audit one RET126 filled event direct
r=df[(df.universe=='Pool30')&(df['RET126_fill']==True)].iloc[0]
i0=dates.get_loc(pd.Timestamp(r.date)); id_=dates.get_loc(pd.Timestamp(r.dec_date)); p=px[r.ticker].values
k=next(k for k in range(1,127) if p[id_+k]<=p[i0])
res['audit']=dict(event=f"{r.ticker} {r.date} {r.cell}",stored=float(r['RET126']),
  recomputed=float(bil[id_+k]/bil[id_]*(1-COST)*p[id_+252]/p[id_+k]))
# beta/alpha: NOW vs VOO episode 252d returns, Pool30 rally5
for lab,sub in [('full',df[(df.universe=='Pool30')&(df.tier==20)&(df.cell=='rally5')]),
                ('OOS',df[(df.universe=='Pool30')&(df.tier==20)&(df.cell=='rally5')&(df.oos)])]:
    if len(sub)>5:
        x=sub.voo252.values-1; y=sub.NOW.values-1; b=np.polyfit(x,y,1)
        res[f'beta_alpha_NOW_{lab}']=dict(beta=round(float(b[0]),2),alpha_252d=round(float(b[1]),3),n=int(len(sub)),rf=0)
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=str)
np.savez(os.path.join(HERE,'paths.npz'),**{k:np.array(v) for k,v in paths.items()})
for key in sorted(res):
    if isinstance(res[key],dict) and '_bench' in res[key] and ('Pool30_20' in key or 'pooled' in key or 'G2010_20_rally5' in key):
        print('\n==',key,res[key]['_bench'])
        for st in STRATS: print(' ',st,res[key].get(st))
print('audit',res['audit']); print({k:v for k,v in res.items() if k.startswith('beta')})
