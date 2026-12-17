#!/usr/bin/env python3
"""Sell-side rules: (1) trim ladder into strength from deep drawdown, (2) exit execution.

Hypotheses (recorded 2026-12-17 before the run; ledger H-045 trim zones, H-050 ladder):
Q1: Holding a name at its first -30% (secondary -40%) close vs trailing 252d closing
high, pre-committing to sell thirds at recovery rungs beats holding all and beats
selling all into VOO now, on 252/504d terminal value and/or tail (p10, underwater,
max drawdown). Live shape: a -47% Stage-4 mega-cap held locked, proposed sell levels
+37/+41/+44% above current -- that exact tight cluster is one strategy (LAD_CLUSTER).
Q2: Once an exit is decided for a name ~-19% from its high and not in Stage 4, a limit
+5/+10% above market (or simply waiting 21/63d) beats selling at market now, counting
unfilled limits. This tests execution timing ONLY; whether a thesis is broken is
judgment and is not in this data.

Method (reuses starter-limits/missed-entry/portfolio-rules definitions):
Universes Pool30 (Suite 1, hindsight leaders) and G2010 (2010-vintage giants, honest).
$1 in the name at setup close. Sale proceeds go to VOO same close (primary, stated;
LAD_HIGH_BIL is the T-bill-proceeds sensitivity). 5bps per leg (sell + VOO buy = 10bps).
Limit/rung fills: first CLOSE at/above the rung, sold AT THE RUNG PRICE (a real limit
fills at its price; close-based triggering misses intraday touches, roughly offsetting).
Unfilled rungs stay in the stock -- no episode is dropped. IS <2022 purged by horizon,
OOS >=2022 headline. Paired bootstrap vs the relevant base (HOLD for Q1, NOW for Q2),
4000 resamples, P on median and mean paired difference. Credit: HYG/LQD 21d <0 =
widening (labelled proxy), exploratory slice only.

Q1 setups: first close <= tier per episode (re-arm above tier+10pp), 2011+. Horizons
252d (primary n) and 504d (subset with data). Strategies:
  HOLD        hold all (buy-and-hold benchmark)
  SELLNOW     sell all into VOO at setup
  LAD_HIGH    thirds at frozen setup high x 0.75/0.85/0.95 (-25/-15/-5% from high)
  LAD_WIDE    thirds at +20/+40/+60% from setup
  LAD_CLUSTER thirds at +37/+41/+44% from setup (the exact live proposal shape)
  SELL40      sell all at +40% if reached, else hold
  HALF40      sell half at +40%, hold the rest (trim, not exit)
  WEIN_HOLD   hold; if Stage 2 is reclaimed (above rising 150d MA) and the name later
              relapses to Stage 4 (below falling 150d MA), sell all to VOO then
  WEIN_RE     Weinstein exit-and-reclaim: sell to VOO now, rebuy the name in full on
              first Stage 2 close, hold after
  LAD_HIGH_BIL LAD_HIGH with proceeds in BIL
Q2 setups: decision points every 21td where drawdown in [-25%,-15%], deduped to >=126td
per ticker; primary cell excludes Stage 4 (CVNA shape Stage 2/3), all-stage reported.
Horizons 252d primary, 63d secondary. Strategies:
  NOW sell market now; HOLD context; WAIT21/WAIT63 sell market then;
  LIM5_21/LIM5_63/LIM10_21/LIM10_63 limit +5/+10%, FORCED market sale at expiry if
  unfilled (the exit was decided); LIM5_63H unfilled drifts in the stock to horizon;
  HALFLIM half now, half LIM10_63.
Benchmarks: VOO and BIL same windows, HOLD (buy-and-hold), unconditional random-day
252d name return per universe/period. Trials: Q1 10 strats x 2 tiers x 2 universes x
2 horizons; Q2 10 strats x 2 stage cells x 2 universes; credit/Stage-4 slices
exploratory. No winner selected from the grid; all reported. No personal amounts.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__))
POOL30=["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX","JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
G2010=("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL C MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
UNIV=[('Pool30',POOL30),('G2010',G2010)]
COST=0.0005; SPLIT=pd.Timestamp('2022-01-01')
Q1=['HOLD','SELLNOW','LAD_HIGH','LAD_WIDE','LAD_CLUSTER','SELL40','HALF40','WEIN_HOLD','WEIN_RE','LAD_HIGH_BIL']
Q2=['NOW','HOLD','WAIT21','WAIT63','LIM5_21','LIM5_63','LIM10_21','LIM10_63','LIM5_63H','HALFLIM']
CACHE='/tmp/sell_rules_px.pkl'
if os.path.exists(CACHE): px=pd.read_pickle(CACHE)
else:
    def load(t):
        d=yf.download(t,start='2009-01-01',auto_adjust=True,progress=False)['Close']
        if hasattr(d,'columns'): d=d.iloc[:,0]
        return d.dropna()
    tickers=sorted(set(POOL30+G2010+['VOO','HYG','LQD','BIL']))
    px=pd.DataFrame({t:load(t) for t in tickers})
    px=px[px.index>='2010-01-01'].dropna(subset=['VOO','HYG','LQD','BIL']); px.to_pickle(CACHE)
dates=px.index; N=len(dates)
ratio=px.HYG/px.LQD; widen=(ratio.pct_change(21)<0).values
bil=px.BIL.values; voo=px.VOO.values
print('data',dates[0].date(),dates[-1].date(),N)

def simulate(i0,p,actions,h,dest='VOO'):
    # actions: dict k -> list of (kind, frac_of_initial_shares or None, price or None)
    # kinds: 'sell' (frac of initial), 'sellall', 'rebuy' (all dest -> stock)
    sh=1.0/p[i0]; sh0=sh; dsh=0.0; cash=0.0; vals=[]
    dpx = voo if dest=='VOO' else bil
    for k in range(h+1):
        i=i0+k
        for kind,frac,price in actions.get(k,[]):
            if kind=='rebuy':
                amt=dsh*dpx[i]*(1-COST); dsh=0.0; sh+=amt*(1-COST)/p[i]
            else:
                n = sh if kind=='sellall' else min(frac*sh0, sh)
                pr = p[i] if price is None else price
                sh-=n; dsh+= n*pr*(1-COST)*(1-COST)/dpx[i]
        vals.append(sh*p[i]+dsh*dpx[i]+cash)
    v=np.array(vals); peak=np.maximum.accumulate(v)
    return v,float((v/peak-1).min())

def series(t):
    s=px[t].dropna(); full=np.full(N,np.nan)
    full[[dates.get_loc(d) for d in s.index]]=s.values
    ser=pd.Series(full)
    high=ser.rolling(252,min_periods=252).max().values
    ma=ser.rolling(150).mean().values; malag=np.roll(ma,21); malag[:21]=np.nan
    return full,high,ma,malag,full/high-1

def q1_actions(st,i0,p,high0,ma,malag,h):
    p0=p[i0]; fills=[]
    def rung(level,frac):
        k=next((k for k in range(1,h+1) if p[i0+k]>=level),None)
        fills.append(k is not None)
        return {k:[('sell',frac,level)]} if k else {}
    def merge(*ds):
        o={}
        for d in ds:
            for k,v in d.items(): o.setdefault(k,[]).extend(v)
        return o
    if st=='HOLD': return {},[]
    if st=='SELLNOW': return {0:[('sellall',None,None)]},[]
    if st in ('LAD_HIGH','LAD_HIGH_BIL'): a=merge(*[rung(high0*x,1/3) for x in (.75,.85,.95)])
    elif st=='LAD_WIDE': a=merge(*[rung(p0*x,1/3) for x in (1.20,1.40,1.60)])
    elif st=='LAD_CLUSTER': a=merge(*[rung(p0*x,1/3) for x in (1.37,1.41,1.44)])
    elif st=='SELL40': a=rung(p0*1.40,1.0)
    elif st=='HALF40': a=rung(p0*1.40,0.5)
    elif st=='WEIN_HOLD':
        s2=next((k for k in range(1,h+1) if p[i0+k]>ma[i0+k] and ma[i0+k]>malag[i0+k]),None)
        k=next((k for k in range(s2+1,h+1) if p[i0+k]<ma[i0+k] and ma[i0+k]<malag[i0+k]),None) if s2 else None
        fills=[s2 is not None,k is not None]; a={k:[('sellall',None,None)]} if k else {}
    elif st=='WEIN_RE':
        s2=next((k for k in range(1,h+1) if p[i0+k]>ma[i0+k] and ma[i0+k]>malag[i0+k]),None)
        fills=[s2 is not None]; a={0:[('sellall',None,None)]}
        if s2: a[s2]=[('rebuy',None,None)]
    return a,fills

def q2_actions(st,i0,p,h):
    p0=p[i0]
    if st=='NOW': return {0:[('sellall',None,None)]},None
    if st=='HOLD': return {},None
    if st in ('WAIT21','WAIT63'):
        e=int(st[4:]); return ({e:[('sellall',None,None)]} if e<=h else {}),None
    if st=='HALFLIM':
        lev=p0*1.10; k=next((k for k in range(1,min(63,h)+1) if p[i0+k]>=lev),None)
        a={0:[('sell',0.5,None)]}
        if k: a.setdefault(k,[]).append(('sell',0.5,lev))
        elif h>=63: a[63]=[('sellall',None,None)]
        return a,k is not None
    body=st[3:]; drift=body.endswith('H'); body=body.rstrip('H')
    d,e=[int(x) for x in body.split('_')]; lev=p0*(1+d/100)
    k=next((k for k in range(1,min(e,h)+1) if p[i0+k]>=lev),None)
    if k: return {k:[('sell',1.0,lev)]},True
    return ({} if (drift or e>h) else {e:[('sellall',None,None)]}),False

rows1,rows2,paths=[],[],{}
for uname,ts in UNIV:
  for t in ts:
    p,high,ma,malag,dd=series(t)
    # Q1
    for tier in (-0.30,-0.40):
      armed=True
      for i0 in range(252,N-252):
        if dates[i0]<pd.Timestamp('2011-01-01') or np.isnan(dd[i0]): continue
        if not armed and dd[i0]>tier+0.10: armed=True
        if not (armed and dd[i0]<=tier and dd[i0-1]>tier): continue
        armed=False
        if np.isnan(p[i0:i0+253]).any(): continue
        h504 = i0+504<N and not np.isnan(p[i0:i0+505]).any()
        rec=dict(universe=uname,ticker=t,date=str(dates[i0].date()),tier=int(-tier*100),
                 dd0=round(float(dd[i0]),3),widening=bool(widen[i0]),oos=bool(dates[i0]>=SPLIT),
                 stage4=bool(p[i0]<ma[i0] and ma[i0]<malag[i0]),
                 purge252=bool(dates[i0]<SPLIT and dates[i0+252]>=SPLIT),
                 purge504=bool(dates[i0]<SPLIT and i0+504<N and dates[i0+504]>=SPLIT),
                 voo252=float(voo[i0+252]/voo[i0]),bil252=float(bil[i0+252]/bil[i0]),
                 voo504=float(voo[i0+504]/voo[i0]) if h504 else np.nan)
        for st in Q1:
            dest='BIL' if st=='LAD_HIGH_BIL' else 'VOO'
            a,f=q1_actions(st,i0,p,high[i0],ma,malag,252)
            v,mdd=simulate(i0,p,a,252,dest)
            rec[st]=float(v[-1]); rec[st+'_dd']=mdd
            if f: rec[st+'_rungs']=float(np.mean(f)); rec[st+'_anyfill']=bool(any(f))
            if h504:
                a5,f5=q1_actions(st,i0,p,high[i0],ma,malag,504)
                v5,m5=simulate(i0,p,a5,504,dest); rec[st+'_504']=float(v5[-1]); rec[st+'_504dd']=m5
                if f5: rec[st+'_rungs504']=float(np.mean(f5))
            if uname=='Pool30' and tier==-0.30 and st in ('HOLD','SELLNOW','LAD_HIGH','LAD_CLUSTER','HALF40','WEIN_RE'):
                paths.setdefault('q1_'+st,[]).append(v)
        if uname=='Pool30' and tier==-0.30:
            paths.setdefault('q1__oos',[]).append(rec['oos'])
            paths.setdefault('q1_VOO',[]).append(voo[i0:i0+253]/voo[i0])
        rows1.append(rec)
    # Q2
    last=-10**9
    for i0 in range(252,N-252,21):
        if dates[i0]<pd.Timestamp('2011-01-01') or np.isnan(dd[i0]) or np.isnan(p[i0:i0+253]).any(): continue
        if not (-0.25<=dd[i0]<=-0.15) or i0-last<126: continue
        last=i0
        rec=dict(universe=uname,ticker=t,date=str(dates[i0].date()),dd0=round(float(dd[i0]),3),
                 widening=bool(widen[i0]),oos=bool(dates[i0]>=SPLIT),
                 stage4=bool(p[i0]<ma[i0] and ma[i0]<malag[i0]),
                 stage2=bool(p[i0]>ma[i0] and ma[i0]>malag[i0]),
                 purge252=bool(dates[i0]<SPLIT and dates[i0+252]>=SPLIT),
                 voo252=float(voo[i0+252]/voo[i0]),bil252=float(bil[i0+252]/bil[i0]))
        for st in Q2:
            a,f=q2_actions(st,i0,p,252); v,mdd=simulate(i0,p,a,252)
            rec[st]=float(v[-1]); rec[st+'_dd']=mdd; rec[st+'_63']=float(v[63])
            if f is not None: rec[st+'_fill']=bool(f)
            if uname=='Pool30' and not rec['stage4'] and st in ('NOW','HOLD','LIM5_63','LIM10_63','WAIT63'):
                paths.setdefault('q2_'+st,[]).append(v)
        if uname=='Pool30' and not rec['stage4']:
            paths.setdefault('q2__oos',[]).append(rec['oos'])
        rows2.append(rec)

d1,d2=pd.DataFrame(rows1),pd.DataFrame(rows2)
d1.to_csv(os.path.join(HERE,'events_q1.csv'),index=False); d2.to_csv(os.path.join(HERE,'events_q2.csv'),index=False)
rng=np.random.default_rng(7)
def boot(d):
    d=np.asarray(d,dtype=float); d=d[~np.isnan(d)]
    if len(d)<5: return None,None
    s=rng.choice(d,(4000,len(d)))
    return round(float((np.median(s,axis=1)>0).mean()),3),round(float((s.mean(axis=1)>0).mean()),3)
def summ(sub,strats,base,suffix='',ddsuffix='_dd'):
    out={}
    for st in strats:
        c=st+suffix
        if c not in sub: continue
        x=sub[c].dropna()
        if len(x)<5: continue
        s=sub.loc[x.index]
        e=dict(n=int(len(x)),mean=round(float(x.mean()),3),med=round(float(x.median()),3),
               p10=round(float(x.quantile(.1)),3),p90=round(float(x.quantile(.9)),3),
               uw=round(float((x<1).mean()),3))
        if st+ddsuffix in s: e['maxdd_med']=round(float(s[st+ddsuffix].median()),3)
        for fc,lab in [(st+'_rungs'+('504' if suffix=='_504' else ''),'rungs_filled'),(st+'_fill','fillrate'),(st+'_anyfill','anyfill')] if not suffix else [(st+'_rungs504','rungs_filled')]:
            if fc in s and s[fc].notna().any(): e[lab]=round(float(s[fc].mean()),3)
        if st+'_fill' in s and s[st+'_fill'].notna().any() and not suffix:
            f=s[s[st+'_fill']==True]; u=s[s[st+'_fill']==False]
            if len(f): e['mean_filled']=round(float(f[c].mean()),3)
            if len(u): e['mean_unfilled']=round(float(u[c].mean()),3); e['base_when_unfilled']=round(float(u[base].mean()),3)
        if st!=base:
            diff=s[c]-s[base+suffix]
            e['paired_mean']=round(float(diff.mean()),3); e['paired_med']=round(float(diff.median()),3)
            e['P_med'],e['P_mean']=boot(diff); e['beats_base']=round(float((diff>0).mean()),3)
        out[st]=e
    return out
res={'data':[str(dates[0].date()),str(dates[-1].date())]}
for uname in ('Pool30','G2010'):
  for tier in (30,40):
    b=d1[(d1.universe==uname)&(d1.tier==tier)]
    cells=[('full',b),('OOS',b[b.oos]),('IS',b[(~b.oos)&(~b.purge252)]),
           ('OOS_widen',b[b.oos&b.widening]),('OOS_narrow',b[b.oos&~b.widening]),
           ('stage4',b[b.stage4]),('OOS_stage4',b[b.oos&b.stage4]),
           ('OOS_2022',b[b.oos&(b.date<'2023')]),('OOS_2023plus',b[b.date>='2023'])]
    for lab,sub in cells:
        if len(sub)>=5:
            res[f'Q1_{uname}_{tier}_{lab}']=dict(n=int(len(sub)),voo_mean=round(float(sub.voo252.mean()),3),
                voo_med=round(float(sub.voo252.median()),3),bil=round(float(sub.bil252.mean()),3),
                med_dd0=round(float(sub.dd0.median()),3),**summ(sub,Q1,'HOLD'))
        sub5=sub[sub['HOLD_504'].notna()] if 'HOLD_504' in sub else sub.iloc[0:0]
        if lab in ('full','OOS','IS') and len(sub5)>=5:
            if lab=='IS': sub5=sub5[~sub5.purge504]
            res[f'Q1_{uname}_{tier}_{lab}_504']=dict(n=int(len(sub5)),voo_mean=round(float(sub5.voo504.mean()),3),
                voo_med=round(float(sub5.voo504.median()),3),**summ(sub5,Q1,'HOLD','_504','_504dd'))
  b=d2[d2.universe==uname]
  for cell,bb in [('notS4',b[~b.stage4]),('all',b),('S4',b[b.stage4])]:
    for lab,sub in [('full',bb),('OOS',bb[bb.oos]),('IS',bb[(~bb.oos)&(~bb.purge252)]),
                    ('OOS_widen',bb[bb.oos&bb.widening]),('OOS_narrow',bb[bb.oos&~bb.widening]),
                    ('OOS_2022',bb[bb.oos&(bb.date<'2023')]),('OOS_2023plus',bb[bb.date>='2023'])]:
        if len(sub)>=5:
            res[f'Q2_{uname}_{cell}_{lab}']=dict(n=int(len(sub)),voo_mean=round(float(sub.voo252.mean()),3),
                med_dd0=round(float(sub.dd0.median()),3),**summ(sub,Q2,'NOW'))
            res[f'Q2_{uname}_{cell}_{lab}_63d']=summ(sub,Q2,'NOW','_63','_dd')
# random-day benchmark: unconditional 252d name return, 21d-spaced starts
for uname,ts in UNIV:
  for lab,cond in [('full',lambda d: True),('OOS',lambda d: d>=SPLIT),('IS',lambda d: d<SPLIT)]:
    vals=[]
    for t in ts:
        p=series(t)[0]
        for i0 in range(252,N-252,21):
            if dates[i0]>=pd.Timestamp('2011-01-01') and cond(dates[i0]) and not np.isnan(p[i0]) and not np.isnan(p[i0+252]):
                vals.append(p[i0+252]/p[i0])
    res[f'random_{uname}_{lab}']=dict(n=len(vals),mean=round(float(np.mean(vals)),3),med=round(float(np.median(vals)),3))
# beta/alpha of HOLD and LAD_HIGH event returns vs VOO same window (rf=0)
for key,sub in [('Q1_Pool30_30',d1[(d1.universe=='Pool30')&(d1.tier==30)]),
                ('Q1_Pool30_30_OOS',d1[(d1.universe=='Pool30')&(d1.tier==30)&d1.oos])]:
    for st in ('HOLD','LAD_HIGH'):
        x=sub.voo252.values-1; y=sub[st].values-1
        beta=float(np.cov(x,y)[0,1]/np.var(x)); alpha=float(y.mean()-beta*x.mean())
        res[f'beta_alpha_{key}_{st}']=dict(beta=round(beta,2),alpha_252d=round(alpha,3),n=int(len(x)),rf=0)
# audit: recompute one LAD_CLUSTER and one LIM10_63 event by direct arithmetic
r=d1[(d1.universe=='Pool30')&(d1.LAD_CLUSTER_rungs>0)].iloc[0]
i0=dates.get_loc(pd.Timestamp(r.date)); p=px[r.ticker].values; tot=0.0; left=1.0
for x in (1.37,1.41,1.44):
    k=next((k for k in range(1,253) if p[i0+k]>=p[i0]*x),None)
    if k: tot+=(1/3)*x*(1-COST)**2*voo[i0+252]/voo[i0+k]; left-=1/3
tot+=left*p[i0+252]/p[i0]
res['audit_q1']=dict(event=f"{r.ticker} {r.date}",stored=float(r.LAD_CLUSTER),recomputed=float(tot))
r=d2[(d2.universe=='Pool30')&(d2.LIM10_63_fill==True)].iloc[0]
i0=dates.get_loc(pd.Timestamp(r.date)); p=px[r.ticker].values
k=next(k for k in range(1,64) if p[i0+k]>=p[i0]*1.10)
res['audit_q2']=dict(event=f"{r.ticker} {r.date}",stored=float(r.LIM10_63),
                     recomputed=float(1.10*(1-COST)**2*voo[i0+252]/voo[i0+k]))
res['counts']=dict(q1={str(k):int(v) for k,v in d1.groupby(['universe','tier','oos']).size().items()},
                   q2={str(k):int(v) for k,v in d2.groupby(['universe','stage4','oos']).size().items()})
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=str)
np.savez(os.path.join(HERE,'paths.npz'),**{k:np.array(v) for k,v in paths.items()})
for key in res:
    if isinstance(res[key],dict) and any(s in res[key] for s in ('HOLD','NOW')):
        print('\n==',key,{k:v for k,v in res[key].items() if not isinstance(v,dict)})
        for st in (Q1 if key.startswith('Q1') else Q2):
            if st in res[key]: print(' ',st,res[key][st])
print('\nrandom/bench',{k:v for k,v in res.items() if k.startswith(('random','beta','audit','counts'))})
