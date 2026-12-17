#!/usr/bin/env python3
"""Starter limits: does waiting for a further limit price beat buying the tranche now?

Hypothesis (recorded 2026-12-17 before the run): when a name is already at a
proven dip trigger (first -20%/-25% close), a limit 5-20% below the setup price
improves the entry enough to beat buying now, even after counting unfilled limits.
Origin: live analyst look levels ~16% and ~21% below a Stage-4 dip name (H-050).

Setups: first close <= -20% / -25% vs trailing 252d closing high, per episode
(re-arm above tier+10pp), Suite 1 / tranche-rules definitions. Credit at setup:
HYG/LQD 21d change <0 = widening (labelled proxy). Universes: Pool30 (Suite 1),
G2010 2010-vintage giants (honest), Mag7+watchlist (hindsight, labelled).
$1 tranche, idle cash BIL, 5bps/buy, horizon 252d from setup (126d secondary).
Limit fill = first CLOSE <= limit (conservative; intraday touches ignored),
bought at that close. Strategies:
  NOW            buy at setup close
  L{d}_{e}       limit d% below setup, expiry e td; unfilled stays BIL to horizon
  L{d}_{e}F      same, forced buy at expiry if unfilled
  SPLIT15        half now, half limit -15% 126d (unfilled BIL)
  WEIN           T-bills until name above rising 150d MA (Weinstein 30-week,
                 underwater-deployment def), then lump; never = BIL
Primary metrics include unfilled episodes. IS <2022 purged, OOS >=2022 headline.
Trials: 27 strategies x 2 tiers x 3 universes; credit/Stage-4 splits exploratory.
Benchmarks: NOW, VOO same windows, BIL. Paired bootstrap vs NOW.
"""
import json, os, sys
import numpy as np, pandas as pd, yfinance as yf

HERE=os.path.dirname(os.path.abspath(__file__))
MAGW="AAPL MSFT GOOGL AMZN NVDA META TSLA AVGO TSM ASML AMD PLTR COIN".split()
POOL30=["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX","JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
G2010=("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL C MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
UNIV=[('Pool30',POOL30),('G2010',G2010),('MagW',MAGW)]
COST=0.0005; SPLIT=pd.Timestamp('2022-01-01')
DEPTHS=[5,10,15,20]; EXPS=[63,126,252]
STRATS=['NOW']+[f'L{d}_{e}{s}' for d in DEPTHS for e in EXPS for s in ('','F')]+['SPLIT15','WEIN']

def load(t):
    d=yf.download(t,start='2009-01-01',auto_adjust=True,progress=False)['Close']
    if hasattr(d,'columns'): d=d.iloc[:,0]
    return d.dropna()
tickers=sorted(set(MAGW+POOL30+G2010+['VOO','HYG','LQD','BIL']))
px=pd.DataFrame({t:load(t) for t in tickers})
px=px[px.index>='2010-01-01'].dropna(subset=['VOO','HYG','LQD','BIL'])
dates=px.index; N=len(dates)
ratio=px.HYG/px.LQD; widen=(ratio.pct_change(21)<0).values; bil=px.BIL.values; voo=px.VOO.values

def simulate(i0,p,buys,h=252):
    cash,shares,vals=1.0,0.0,[]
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
    s=px[t].dropna(); idx=[dates.get_loc(d) for d in s.index]
    full=np.full(N,np.nan); full[idx]=s.values; p=full
    ser=pd.Series(p); high=ser.rolling(252,min_periods=252).max().values
    ma=ser.rolling(150).mean().values; malag=np.roll(ma,21); malag[:21]=np.nan
    dd=p/high-1
    for tier in (-0.20,-0.25):
      armed=True
      for i0 in range(252,N-252):
        if dates[i0]<pd.Timestamp('2011-01-01') or np.isnan(dd[i0]) or np.isnan(p[i0+252]): continue
        if not armed and dd[i0]>tier+0.10: armed=True
        if not (armed and dd[i0]<=tier and dd[i0-1]>tier): continue
        armed=False
        if np.isnan(p[i0:i0+253]).any(): continue
        rec=dict(universe=uname,ticker=t,date=str(dates[i0].date()),tier=int(-tier*100),
                 widening=bool(widen[i0]),oos=bool(dates[i0]>=SPLIT),
                 purge=bool(dates[i0]<SPLIT and dates[i0+252]>=SPLIT),
                 stage4=bool(p[i0]<ma[i0] and ma[i0]<malag[i0]),
                 voo252=float(voo[i0+252]/voo[i0]), bil252=float(bil[i0+252]/bil[i0]))
        p0=p[i0]
        for st in STRATS:
            filled=None
            if st=='NOW': buys=[(0,1.0)]
            elif st=='SPLIT15':
                k=next((k for k in range(1,127) if p[i0+k]<=p0*0.85),None); filled=k is not None
                buys=[(0,0.5)]+([(k,0.5)] if k else [])
            elif st=='WEIN':
                k=next((k for k in range(1,253) if p[i0+k]>ma[i0+k] and ma[i0+k]>malag[i0+k]),None)
                filled=k is not None; buys=[(k,1.0)] if k else []
                rec['WEIN_wait']=k
            else:
                body=st[1:]; forced=body.endswith('F'); body=body.rstrip('F')
                d,e=[int(x) for x in body.split('_')]
                k=next((k for k in range(1,e+1) if p[i0+k]<=p0*(1-d/100)),None)
                filled=k is not None
                buys=[(k,1.0)] if k else ([(e,1.0)] if forced else [])
            v,term,maxdd=simulate(i0,p,buys)
            rec[st]=term; rec[st+'_dd']=maxdd; rec[st+'_126']=float(v[126])
            if filled is not None: rec[st+'_fill']=bool(filled)
            if uname=='Pool30' and tier==-0.20 and st in ('NOW','L15_126','L15_126F','SPLIT15','WEIN'):
                paths.setdefault(st,[]).append(v)
        rows.append(rec)
df=pd.DataFrame(rows); df.to_csv(os.path.join(HERE,'events.csv'),index=False)
rng=np.random.default_rng(7)
def boot(a,b,n=4000):
    d=np.array(a)-np.array(b)
    if len(d)<5: return None
    return float((np.median(rng.choice(d,(n,len(d))),axis=1)>0).mean())
def summ(sub):
    out={}
    for st in STRATS:
        x=sub[st].dropna()
        if len(x)==0: continue
        e=dict(n=int(len(x)),med=round(float(x.median()),3),p10=round(float(x.quantile(.1)),3),
               uw12=round(float((x<1).mean()),3),maxdd=round(float(sub[st+'_dd'].median()),3),
               med126=round(float(sub[st+'_126'].median()),3))
        if st+'_fill' in sub and sub[st+'_fill'].notna().any():
            f=sub[sub[st+'_fill']==True]; u=sub[sub[st+'_fill']==False]
            e['fillrate']=round(float(sub[st+'_fill'].mean()),3)
            if len(f): e['med_filled']=round(float(f[st].median()),3)
            if len(u): e['med_unfilled']=round(float(u[st].median()),3); e['now_when_unfilled']=round(float(u['NOW'].median()),3)
        if st!='NOW': e['P_beats_now']=boot(sub[st],sub['NOW']); e['beats_now']=round(float((sub[st]>sub['NOW']).mean()),3)
        out[st]=e
    out['_bench']=dict(voo=round(float(sub.voo252.median()),3),bil=round(float(sub.bil252.median()),3))
    return out
res={}
for uname in ('Pool30','G2010','MagW'):
 for tier in (20,25):
  base=df[(df.universe==uname)&(df.tier==tier)]
  for lab,sub in [('full',base),('OOS',base[base.oos]),('IS',base[(~base.oos)&(~base.purge)]),
                  ('OOS_widen',base[base.oos&base.widening]),('OOS_narrow',base[base.oos&~base.widening]),
                  ('widen',base[base.widening]),('narrow',base[~base.widening]),
                  ('stage4',base[base.stage4]),('OOS_stage4',base[base.oos&base.stage4])]:
    if len(sub)>=5: res[f'{uname}_{tier}_{lab}']=summ(sub)
res['counts']=df.groupby(['universe','tier','oos']).size().astype(int).to_dict()
res['counts']={str(k):v for k,v in res['counts'].items()}
res['avgo_events']=df[(df.ticker=='AVGO')&(df.universe=='Pool30')][['date','tier','widening','oos','stage4']].to_dict('records')
# audit: recompute one L15_126 event by direct arithmetic
r=df[(df.universe=='Pool30')&(df['L15_126_fill']==True)].iloc[0]
i0=dates.get_loc(pd.Timestamp(r.date)); p=px[r.ticker].values
k=next(k for k in range(1,127) if p[i0+k]<=p[i0]*0.85)
audit=float(bil[i0+k]/bil[i0]*(1-COST)*p[i0+252]/p[i0+k])
res['audit']=dict(event=f"{r.ticker} {r.date}",stored=float(r['L15_126']),recomputed=audit)
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=str)
np.savez(os.path.join(HERE,'paths.npz'),**{k:np.array(v) for k,v in paths.items()})
for key in ('Pool30_20_OOS','Pool30_25_OOS','Pool30_20_full','G2010_20_OOS','MagW_20_OOS','Pool30_20_OOS_widen','Pool30_20_OOS_narrow','Pool30_25_stage4'):
    if key not in res: continue
    print('\n==',key,res[key]['_bench'])
    for st in ['NOW','L5_63','L10_126','L15_126','L15_126F','L20_126','L15_252','SPLIT15','WEIN']:
        print(st,res[key].get(st))
print('\ncounts',res['counts']); print('audit',res['audit']); print('avgo',res['avgo_events'])
