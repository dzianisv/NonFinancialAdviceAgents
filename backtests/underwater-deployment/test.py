#!/usr/bin/env python3
"""Underwater-first cash deployment (Den, 2026-12-17).

His words: "the point is to find how to deploy 500k cash for me right
now. just lump sump work on long horizon. i don't want to invest 500k
now and be under the water 1 year... to find the way to not catch the
failing knife and not be under the water a lot for a long year+."
Repo files are NORMALIZED (initial cash = 1 unit; contributions = 0.5
unit/yr); dollars appear only in the chat report.

Objective function (recorded before the run): NOT median terminal
wealth. Primary: P(underwater) at 6/12/24m, months underwater in 36m
(median + worst decile), max drawdown, underwater ulcer (RMS depth
below initial), worst value in year 1. Median 36m is the secondary
constraint = the price of protection.
Hypothesis pre-run: no timing rule keeps P(underwater 12m) low in
today-like starts without holding a lot of cash; confirmation entries
trade the bounce away and still catch slow bears (2000-02, 2008);
the efficient frontier is mostly "how much cash did you keep".

Two windows, never mixed in one ranking:
  LONG   Shiller monthly S&P total return + TB3 cash, starts 1950-2023
         (36m outcomes). Today-like = -8..-15% from 12m high (no credit
         series exists for most of this window; labeled).
  MODERN SPY daily 1993-2026 + HYG/LQD (2007+) + VIX + Mag-7.
         Today-like = -8..-15% from 252d high AND credit widening,
         weekly starts (daily starts overlap almost completely).
Benchmarks: lump = buy-and-hold = S&P 500 itself; random-start
distribution = all starts; T-bill cash = the only true
not-underwater benchmark (inflation caveat). Signals from prior
completed bar; execution at current bar. Costs 5bps/buy.
Trials N=17 long + 18 modern strategy variants x start sets; rules are
round/published parameters, nothing fit; correlated variants, median
variant reported. Cash-secured put ladder dropped: no free historical
option chains; synthetic BS put/collar (modern, VIX) kept and labeled
MODEL, not market (30d IV applied to 1y, no spread/skew).
"""
import json, os, math, urllib.request
import numpy as np, pandas as pd
class norm:
    @staticmethod
    def cdf(x): return 0.5*(1+math.erf(x/math.sqrt(2)))
HERE=os.path.dirname(os.path.abspath(__file__))
CACHE="/tmp/valgate_cache"; os.makedirs(CACHE,exist_ok=True)
COST=0.0005
def get(name,url):
    p=os.path.join(CACHE,name)
    if not os.path.exists(p) or os.path.getsize(p)<1000:
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
        open(p,"wb").write(urllib.request.urlopen(req,timeout=60).read())
    return p

# ---------- generic engine ----------
# D: dict of numpy arrays: eq (total-return index), cashidx, P (price),
#    peak12, maL, maS, maW, maW_lag, cape/credit optional, vix optional
# per = steps per month (1 monthly, 21 daily); horizon 36 months
SCHED={'lump':[(0,1.0)],'split3':[(m,1/3) for m in range(3)],
 'split6':[(m,1/6) for m in range(6)],'split12':[(m,1/12) for m in range(12)],
 'front':[(0,.5),(1,1/6),(2,1/6),(3,1/6)]}
def run(D,s,strat,per,contrib=False,months=36,eq_override=None):
    eq=eq_override if eq_override is not None else D['eq']; ci=D['cashidx']; P=D['P']
    n=months*per; cash,shares=1.0,0.0; path=np.zeros(n+1); money=np.ones(n+1)
    peak0=D['peak'][s-1] if s>0 else D['peak'][s]
    levels=[.10,.15,.20,.25,.30]; ladder_done=[False]*5; deployed=False
    trough=P[s-1]; put=None; contrib_total=0.0
    def buy(amt,i):
        nonlocal cash,shares
        amt=min(amt,cash)
        if amt<=1e-12: return
        shares+=amt*(1-COST)/eq[i]; cash-=amt
    for k in range(n+1):
        i=s+k
        if i>=len(eq): path[k:]=np.nan; break
        if k>0: cash*=ci[i]/ci[i-1]
        m=k/per; prev=max(i-1,0)
        if contrib and k>0 and k%per==0:
            c=0.5/12; contrib_total+=c; cash+=c; buy(c,i)  # income -> equity at once
        # --- strategy actions (signals from prev bar) ---
        if strat in SCHED:
            for mm,f in SCHED[strat]:
                if k==mm*per: buy(f,i)
        elif strat in ('bal50','bal70'):
            w=.5 if strat=='bal50' else .7
            if k% (12*per)==0:
                v=shares*eq[i]+cash; target=w*v; cur=shares*eq[i]
                if target>cur: buy(target-cur,i)
                elif cur>target:
                    sell=cur-target; shares-=sell/eq[i]; cash+=sell*(1-COST)
        elif strat.startswith('ladder') or strat=='half_ladder':
            expiry=24 if strat=='ladder24' else 12
            base=.5 if strat=='half_ladder' else 0.0
            if k==0 and base: buy(base,i)
            frac=(1-base)/5
            for j,lv in enumerate(levels):
                if not ladder_done[j] and P[prev]<=peak0*(1-lv):
                    ladder_done[j]=True; buy(frac,i)
            if k==expiry*per: buy(cash,i)
        elif (strat.startswith('conf_') and strat!='conf_weinstein_nf') or strat=='valuation':
            if not deployed:
                trough=min(trough,P[prev])
                sig=False; forced=24
                if strat=='conf_200d': sig=P[prev]>D['maL'][prev]
                elif strat=='conf_50d': sig=P[prev]>D['maS'][prev]
                elif strat=='conf_weinstein': sig=(P[prev]>D['maW'][prev] and D['maW'][prev]>D['maW_lag'][prev])
                elif strat=='conf_rebound10': sig=P[prev]>=trough*1.10
                elif strat=='conf_credit': sig=bool(D['credit_ok'][prev])
                elif strat=='valuation':
                    sig=not (D['cape'][prev]>25 and P[prev]>peak0*0.80)
                if sig or k>=forced*per:
                    buy(cash,i); deployed=True
        elif strat in ('put95','collar'):
            if k==0:
                vol=float(D['vix'][prev])/100 if np.isfinite(D['vix'][prev]) else .20
                r=float(D['tb'][prev])/100; T=1.0; S=P[i]
                def bs(K,call):
                    d1=(math.log(S/K)+(r+vol**2/2)*T)/(vol*math.sqrt(T)); d2=d1-vol*math.sqrt(T)
                    return (S*norm.cdf(d1)-K*math.exp(-r*T)*norm.cdf(d2)) if call else (K*math.exp(-r*T)*norm.cdf(-d2)-S*norm.cdf(-d1))
                prem=bs(.95*S,False)/S
                if strat=='collar': prem-=bs(1.10*S,True)/S
                cash-=max(prem,0.0); put=(.95*S,1.10*S if strat=='collar' else None,eq[i]/P[i])
                buy(cash,i)
            if k==12*per and put:
                Kp,Kc,conv=put; payoff=max(Kp-P[i],0)
                if Kc: payoff-=max(P[i]-Kc,0)
                amt=payoff*conv*shares  # shares are eq units; approx per-share
                if amt>0: cash+=amt; buy(cash,i)
                elif amt<0:
                    sell=min(-amt,shares*eq[i]*.99); shares-=sell/eq[i]
                put=None
        elif strat=='trend_switch':
            if k%per==0:
                if P[prev]>D['maL'][prev] and cash>0.01: buy(cash,i)
                elif P[prev]<=D['maL'][prev] and shares>0:
                    cash+=shares*eq[i]*(1-COST); shares=0.0
        elif strat in ('half_conf','conf_weinstein_nf'):
            if k==0 and strat=='half_conf': buy(.5,i)
            if not deployed and k>0 or (not deployed and strat=='conf_weinstein_nf'):
                sig=(P[prev]>D['maW'][prev] and D['maW'][prev]>D['maW_lag'][prev])
                forced=99 if strat=='conf_weinstein_nf' else 24
                if sig or k>=forced*per: buy(cash,i); deployed=True
        elif strat=='cash': pass
        elif strat=='dipnames':
            if k==0: buy(cash,i)
        path[k]=shares*eq[i]+cash; money[k]=1.0+contrib_total
    return path,money

def metrics(path,money,per):
    v=path; rel=v/money
    def at(m):
        k=m*per; return float(rel[k]) if k<len(rel) and np.isfinite(rel[k]) else np.nan
    finite=np.isfinite(rel); r=rel[finite]
    uw=r<1.0
    # months underwater (step-weighted), longest spell in months
    months_uw=float(uw.sum()/per); best=cur=0
    for u in uw:
        cur=cur+1 if u else 0; best=max(best,cur)
    peak=np.maximum.accumulate(r); maxdd=float((r/peak-1).min())
    ulcer=float(np.sqrt(np.mean(np.minimum(r-1,0)**2))*100)
    yr1=r[:12*per+1]
    return dict(v6=at(6),v12=at(12),v24=at(24),v36=at(36),
        months_uw=months_uw,longest_uw=best/per,maxdd=maxdd,ulcer=ulcer,
        worst_yr1=float(yr1.min()) if len(yr1) else np.nan)

def summarize(records,strats):
    out={}
    for st in strats:
        df=pd.DataFrame([r[st] for r in records if st in r]).dropna(subset=['v12'])
        if df.empty: continue
        out[st]=dict(n=len(df),
          p_uw6=float((df.v6<1).mean()),p_uw12=float((df.v12<1).mean()),
          p_uw24=float((df.v24<1).mean()) if df.v24.notna().any() else None,
          med_months_uw=float(df.months_uw.median()),p90_months_uw=float(df.months_uw.quantile(.9)),
          med_longest=float(df.longest_uw.median()),
          med_maxdd=float(df.maxdd.median()),p10_maxdd=float(df.maxdd.quantile(.1)),
          ulcer=float(df.ulcer.median()),p10_worst_yr1=float(df.worst_yr1.quantile(.1)),
          med_worst_yr1=float(df.worst_yr1.median()),
          med12=float(df.v12.median()),p10_12=float(df.v12.quantile(.1)),
          med36=float(df.v36.median()) if df.v36.notna().any() else None,
          p10_36=float(df.v36.quantile(.1)) if df.v36.notna().any() else None)
    return out
def show(summ,label):
    print(f"\n== {label} ==")
    print("strat | n | Puw6/12/24 % | monthsUW med/p90 | longest | maxDD med/p10 | ulcer | worstYr1 p10 | med12 p10_12 | med36 p10_36")
    for st,a in summ.items():
        f=lambda x,d=3: 'n/a' if x is None or (isinstance(x,float) and np.isnan(x)) else f"{x:.{d}f}"
        print(f"{st} | {a['n']} | {a['p_uw6']*100:.0f}/{a['p_uw12']*100:.0f}/{f(None if a['p_uw24'] is None else a['p_uw24']*100,0)} | {a['med_months_uw']:.1f}/{a['p90_months_uw']:.1f} | {a['med_longest']:.1f} | {a['med_maxdd']*100:.1f}/{a['p10_maxdd']*100:.1f}% | {a['ulcer']:.1f} | {a['p10_worst_yr1']:.3f} | {a['med12']:.3f} {a['p10_12']:.3f} | {f(a['med36'])} {f(a['p10_36'])}")

# ---------- LONG: Shiller monthly ----------
sh=pd.read_csv(get("shiller.csv","https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"),
               parse_dates=["Date"]).set_index("Date").sort_index()
sh.index=sh.index.to_period("M").to_timestamp()
tb=pd.read_csv(get("tb3.csv","https://fred.stlouisfed.org/graph/fredgraph.csv?id=TB3MS"),
               parse_dates=["observation_date"]).dropna()
tb3=pd.Series(tb["TB3MS"].values,index=tb["observation_date"].dt.to_period("M").dt.to_timestamp())
df=pd.DataFrame(index=sh.index); df['P']=sh['SP500']; df['D']=sh['Dividend'].ffill(limit=6)
df['cape']=sh['PE10']; df=df.dropna(subset=['P'])
df['tb']=tb3.reindex(df.index,method='ffill').fillna(2.0)
ret=df.P.pct_change()+df.D/(12*df.P.shift(1)); df['eq']=(1+ret.fillna(0)).cumprod()
df['cashidx']=(1+df.tb.shift(1).fillna(2)/1200).cumprod()
df['peak']=df.P.rolling(12).max(); df['dd']=df.P/df.peak-1
df['maL']=df.P.rolling(10).mean(); df['maS']=df.P.rolling(3).mean()
df['maW']=df.P.rolling(7).mean(); df['maW_lag']=df.maW.shift(1)
LONG=['lump','split3','split6','split12','front','bal70','bal50','ladder12','ladder24',
      'half_ladder','conf_200d','conf_50d','conf_weinstein','conf_rebound10','conf_weinstein_nf','trend_switch','half_conf','valuation','cash']
D={c:df[c].values.astype(float) for c in ['eq','cashidx','P','peak','maL','maS','maW','maW_lag','cape','tb']}
dates=df.index
starts=[i for i in range(24,len(df)-36) if dates[i]>=pd.Timestamp('1950-01-01')]
def do_starts(D,starts,strats,per,contrib=False):
    recs=[]
    for s in starts:
        r={}
        for st in strats:
            p,mo=run(D,s,st,per,contrib=contrib); r[st]=metrics(p,mo,per)
        recs.append(r)
    return recs
res={}
sets={'long_all':starts,
 'long_today':[i for i in starts if -0.15<=df.dd.iloc[i-1]<=-0.08],
 'long_near_high':[i for i in starts if df.dd.iloc[i-1]>-0.05],
 'long_deep':[i for i in starts if df.dd.iloc[i-1]<=-0.20],
 'long_today_expensive':[i for i in starts if -0.15<=df.dd.iloc[i-1]<=-0.08 and df.cape.iloc[i-1]>25]}
for lab,st_ in sets.items():
    print(f"{lab}: n={len(st_)} starts {[str(dates[i].date()) for i in st_[:3]]}...")
    res[lab]=summarize(do_starts(D,st_,LONG,1),LONG); show(res[lab],lab)
# episodes: first month dd<=-8% in window
eps={}
for name,a,b in [('1966','1966-01','1967-01'),('1973','1973-01','1974-06'),('2000','2000-03','2001-06'),
                 ('2008','2007-10','2008-12'),('2020','2020-02','2020-06'),('2022','2022-01','2022-12')]:
    cand=[i for i in range(len(df)-36) if pd.Timestamp(a)<=dates[i]<=pd.Timestamp(b) and df.dd.iloc[i-1]<=-0.08]
    if cand:
        s=cand[0]; eps[name]={'start':str(dates[s].date()),'dd':float(df.dd.iloc[s-1]),'cape':float(df.cape.iloc[s-1])}
        for st in LONG:
            p,mo=run(D,s,st,1); eps[name][st]=metrics(p,mo,1)
        print(f"\nEPISODE {name} start {eps[name]['start']} dd={eps[name]['dd']*100:.1f}% CAPE={eps[name]['cape']:.0f}")
        for st in LONG:
            a_=eps[name][st]; print(f" {st}: v12={a_['v12']:.3f} v24={a_['v24']:.3f} v36={a_['v36']:.3f} monthsUW={a_['months_uw']:.0f} longest={a_['longest_uw']:.0f} maxDD={a_['maxdd']*100:.0f}% worstYr1={a_['worst_yr1']:.3f}")
res['episodes']=eps
# contributions layer, today-like
KEY=['lump','split6','split12','bal50','half_ladder','conf_200d','conf_rebound10','cash']
res['long_today_contrib']=summarize(do_starts(D,sets['long_today'],KEY,1,contrib=True),KEY)
show(res['long_today_contrib'],'long_today WITH contributions 0.5/yr to equity (value vs money-in)')

# ---------- MODERN: SPY daily ----------
import yfinance as yf
def load(t):
    d=yf.download(t,period='max',auto_adjust=True,progress=False)['Close']
    if hasattr(d,'columns'): d=d.iloc[:,0]
    return d.dropna()
MAG7=['AAPL','MSFT','NVDA','AMZN','GOOGL','META','TSLA']
px=pd.DataFrame({t:load(t) for t in ['SPY','HYG','LQD','^VIX']+MAG7})
px=px[px.index>='1993-02-01'].dropna(subset=['SPY'])
m=pd.DataFrame(index=px.index); m['P']=px.SPY; m['eq']=px.SPY
m['tb']=tb3.reindex(m.index.to_period('M').to_timestamp()).values
m['tb']=pd.Series(m['tb'].values,index=m.index).ffill().fillna(3.0).values
m['cashidx']=(1+pd.Series(m.tb,index=m.index).shift(1).fillna(3)/100/252).cumprod()
m['peak']=m.P.rolling(252).max(); m['dd']=m.P/m.peak-1
m['maL']=m.P.rolling(200).mean(); m['maS']=m.P.rolling(50).mean()
m['maW']=m.P.rolling(150).mean(); m['maW_lag']=m.maW.shift(21)
ratio=px.HYG/px.LQD; m['widen']=(ratio.pct_change(21)<0).reindex(m.index)
m['credit_ok']=(ratio.pct_change(21)>0).reindex(m.index).fillna(False)
m['vix']=px['^VIX'].reindex(m.index); m['cape']=np.nan
MD={c:(m[c].values.astype(bool) if c=='credit_ok' else m[c].values.astype(float))
    for c in ['eq','cashidx','P','peak','maL','maS','maW','maW_lag','cape','tb','vix','credit_ok']}
MOD=['lump','split3','split6','split12','front','bal70','bal50','ladder12','ladder24',
     'half_ladder','conf_200d','conf_50d','conf_weinstein','conf_rebound10','conf_weinstein_nf','trend_switch','half_conf','conf_credit',
     'put95','collar','cash','dipnames']
# dip names: equal-weight Mag7 names <=-20% from 252d high at start, else SPY
name_dd={t:(px[t]/px[t].rolling(252).max()-1).reindex(m.index) for t in MAG7}
def dip_eq(s):
    sel=[t for t in MAG7 if np.isfinite(name_dd[t].iloc[s-1]) and name_dd[t].iloc[s-1]<=-0.20]
    if not sel: return MD['eq'],sel
    arr=np.zeros(len(m))
    for t in sel:
        v=px[t].reindex(m.index).ffill().values; arr+=v/v[s]
    return arr/len(sel)*MD['eq'][s],sel
mdates=m.index
weekly=[i for i in range(252,len(m)-756,5)]
monthly_m=[i for i in range(252,len(m)-756,21)]
msets={'modern_all_monthly':monthly_m,
 'modern_today_credit':[i for i in weekly if -0.15<=m.dd.iloc[i-1]<=-0.08 and bool(m.widen.iloc[i-1]) is True],
 'modern_today_nocredit':[i for i in weekly if -0.15<=m.dd.iloc[i-1]<=-0.08]}
for lab,st_ in msets.items():
    print(f"\n{lab}: n={len(st_)}")
    recs=[]
    for s in st_:
        r={}
        for st in MOD:
            if st=='dipnames':
                e,_=dip_eq(s); p,mo=run(MD,s,st,21,eq_override=e)
            else: p,mo=run(MD,s,st,21)
            r[st]=metrics(p,mo,21)
        recs.append(r)
    res[lab]=summarize(recs,MOD); show(res[lab],lab)
    if lab=='modern_today_credit':
        res['modern_today_starts']=[str(mdates[i].date()) for i in st_]

# beta of 12m cohort returns vs lump (long, today-like) - exposure check
recs=do_starts(D,sets['long_today'],LONG,1)
x=np.array([r['lump']['v12']-1 for r in recs]); betas={}
for st in LONG:
    y=np.array([r[st]['v12']-1 for r in recs])
    betas[st]=round(float(np.cov(y,x)[0,1]/np.var(x)),2) if np.var(x)>0 else None
res['beta_12m_cohort_vs_lump']=betas; print("\nbeta 12m cohort vs lump:",betas)
res['median_variant_long_today_p_uw12']=float(np.median([res['long_today'][s]['p_uw12'] for s in LONG if s!='cash']))
print("median non-cash variant P(uw12) long today:",res['median_variant_long_today_p_uw12'])


# wait times for confirmation rules, long today-like
waits={}
for name,fn in [('conf_200d',lambda i: D['P'][i]>D['maL'][i]),
                ('conf_weinstein',lambda i: D['P'][i]>D['maW'][i] and D['maW'][i]>D['maW_lag'][i])]:
    w=[]
    for s_ in sets['long_today']:
        k=0
        while k<36 and not fn(s_+k-1 if s_+k>0 else s_): k+=1
        w.append(k)
    waits[name]=dict(median=float(np.median(w)),p90=float(np.quantile(w,.9)),max=int(max(w)),
                     pct_forced24=float(np.mean([x>=24 for x in w])))
res['wait_months_long_today']=waits; print("\nwait months long today:",waits)
# ---------- chart ----------
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axs=plt.subplots(2,2,figsize=(13,9))
for ax,lab,title in [(axs[0,0],'long_today','LONG 1950-2023 today-like (-8..-15%): frontier'),
                     (axs[0,1],'modern_today_credit','MODERN SPY today-like + credit widening: frontier')]:
    for st,a in res[lab].items():
        if a['med36'] is None: continue
        ax.scatter(a['p_uw12']*100,a['med36'],s=45)
        ax.annotate(st,(a['p_uw12']*100,a['med36']),fontsize=7,xytext=(3,3),textcoords='offset points')
    ax.set_xlabel('P(underwater at 12m) %  ->'); ax.set_ylabel('median value of 1 at 36m')
    ax.set_title(title,fontsize=10); ax.grid(alpha=.3)
# episode paths 2008 + 2020 (long)
for ax,name in [(axs[1,0],'2008'),(axs[1,1],'2020')]:
    s=[i for i in range(len(df)) if str(dates[i].date())==eps[name]['start']][0]
    for st in ['lump','split12','bal50','half_ladder','conf_200d','conf_rebound10','cash']:
        p,mo=run(D,s,st,1); ax.plot(p,label=st,lw=1.4)
    ax.axhline(1,color='k',lw=.8,ls='--'); ax.set_title(f"Episode {name} start {eps[name]['start']} (dd {eps[name]['dd']*100:.0f}%, CAPE {eps[name]['cape']:.0f})",fontsize=10)
    ax.set_xlabel('months'); ax.set_ylabel('value of 1'); ax.grid(alpha=.3); ax.legend(fontsize=7,ncol=2)
fig.suptitle('Underwater-first deployment: protection vs cost. Lump=buy-and-hold=S&P 500; cash=T-bill.\nBeta (12m cohort vs lump): '+', '.join(f"{k} {v}" for k,v in list(betas.items())[:8]),fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE,'img/chart.webp'),dpi=140)
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=str)
print("\nsaved results.json + chart")
