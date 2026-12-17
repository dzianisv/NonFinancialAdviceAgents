#!/usr/bin/env python3
"""Destination timing: monthly income never waits, but WHERE it goes depends
on dip triggers. Does routing contributions to names at a fresh -20% close
beat plain VOO DCA -- and if it does, is that timing or just the universe?

HYPOTHESIS (written before the run, 2026-12-17): In a hindsight universe
(Mag-7) the rule will look good against VOO, because the names themselves
beat VOO enormously. Against the honest control -- equal-weight DCA into the
same universe every month, no timing at all -- the dip routing should add
little or nothing, because a monthly contribution is small, triggers cluster
in crashes when VOO is also cheap, and never selling means early VOO buys
dominate. In a 2010-vintage large-cap universe (GE, IBM, CSCO, banks -- names
that were big THEN) routing to fresh -20% names may well lose to VOO, because
-20% there often marked real deterioration. If the edge lives only in Mag-7,
the verdict is hindsight, not strategy.

DESIGN (fixed before running, nothing tuned):
- Contributions identical to continuous-income: 1/12 unit on the first
  trading day of each month, Oct 2010..last close, 5 bps/buy, no cash ever,
  no selling, no rebalancing. Signals from prior closes only; trades at
  today's close. Drawdown = close vs trailing 252-day closing high.
  A "first -X% close" = a crossing (prior day above -X%, today at/below).
  Credit widening = HYG/LQD 21-day ratio change < 0 at the prior close
  (dip-regime-gates definition), evaluated at contribution time.
- IS/OOS declared first: round parameters, nothing fit on IS. OOS judge =
  fresh contributor 2022-01..end + complete 3y cohorts starting >=2022.
  IS 3y cohorts end before 2022 (purged). 5y (n=135) / 10y cohorts are
  context + consistency. Overlapping cohorts: bootstrap P is an upper bound.
- Trials: 7 rules x 3 universes + A = 22 configurations x cohort horizons.
  All reported; no winner selected without the field beside it.
- Benchmarks: A immediate VOO DCA (the bar), EW equal-weight DCA into the
  SAME universe (the universe control -- beats VOO but loses to EW means
  the names did it, not the timing), VOO buy-and-hold for scale.
- Verdict (house): PASS needs OOS cohort median > A AND > EW, P>=0.95,
  n>=20, not carried by one universe/sub-period. Losing to EW = timing
  adds nothing whatever it does vs VOO.

RULES (per universe)
A      100% VOO monthly (benchmark)
EW     equal-weight all available universe names monthly (universe control)
B      if any name crossed -20% within last 21 trading days AND credit
       widening: whole contribution split equally among trigger names; else VOO
B25    same, -25% trigger
BNG    B without the credit gate
BCAP   B, but no name may exceed 15% of post-contribution portfolio value;
       excess goes to VOO (cap binds hard early, when portfolio is small)
C      50% VOO always; 50% to B trigger names when present, else VOO
D      knife: whole contribution to the deepest-drawdown name if it is
       <=-20% (no freshness, no credit gate), else VOO

UNIVERSES (the whole ballgame, stated loud)
MAG7   AAPL MSFT GOOGL AMZN NVDA META TSLA. Pure hindsight: chosen in 2026
       because they won. META listed 2012, TSLA 2010; names enter when they
       have 252d history (triggers) / a price (EW).
G2010  ~30 names that were among the largest US companies around 2010
       (XOM GE IBM CSCO BAC C INTC PFE T VZ...). Approximate point-in-time
       list from 2010 index heavyweights, hand-assembled, still survivorship-
       biased (all still listed; no Lehman/Enron-style zeros, GE is the
       closest). This is the closest thing to "what a 2010 investor would
       have called quality large caps."
SP100  ~90 current S&P 100-ish large caps, hand-assembled Dec 2026. Current
       membership = hindsight too (survivors, promoted winners), but broad
       enough to contain plenty of mediocre names. Spin-offs (ABBV 2013 etc.)
       enter when priced.

Drawdown on unitized NAV (inflows hide losses in raw value). IRR full path.
Concentration: max single-name weight reached on full path, end weights.
"""
import json, os, pickle
import numpy as np, pandas as pd, yfinance as yf

HERE=os.path.dirname(os.path.abspath(__file__)); COST=0.0005
MAG7="AAPL MSFT GOOGL AMZN NVDA META TSLA".split()
G2010=("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL C "
       "MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
SP100=("AAPL MSFT NVDA AMZN GOOGL META BRK-B AVGO TSLA JPM LLY V XOM UNH MA COST HD "
       "PG JNJ ABBV NFLX BAC CVX MRK CRM ORCL WMT AMD KO PEP CSCO ACN MCD TMO ABT "
       "LIN DHR WFC TXN QCOM PM INTU GE CAT VZ AMGN IBM SPGI NOW HON UNP BKNG AXP "
       "PFE LOW NEE TJX MS GS BLK DE SBUX ADP GILD C MSFT ADI LMT MDT SYK BA VRTX "
       "REGN BSX SCHW CB MMC ETN PLD AMT SO DUK CL MO MMM INTC F GM DAL NKE TGT "
       "USB PNC TFC EMR FDX UPS COP EOG SLB MPC PSX").split()
SP100=sorted(set(SP100))
UNIV={"MAG7":MAG7,"G2010":G2010,"SP100":SP100}
RULES=["EW","B","B25","BNG","BCAP","C","D"]
ALL=sorted(set(MAG7+G2010+SP100+["VOO","HYG","LQD"]))

cache="/tmp/destination_timing_px.pkl"
if os.path.exists(cache):
    px=pickle.load(open(cache,"rb"))
else:
    d=yf.download(ALL,period="max",auto_adjust=True,progress=False)["Close"]
    px=d.copy(); pickle.dump(px,open(cache,"wb"))
px=px[px.index>="2009-01-01"].sort_index()
# trading calendar = VOO days from Sep 2010, but keep history for 252d signals
sig_px=px.copy()
dates_all=sig_px.index
voo_days=[d for d in dates_all if d>=pd.Timestamp("2010-09-01") and pd.notna(sig_px.at[d,"VOO"])]
px=sig_px.loc[voo_days]
dates=px.index; N=len(dates)
ratio=(sig_px.HYG/sig_px.LQD); widen_all=(ratio.pct_change(21)<0)
widen=widen_all.reindex(dates).fillna(False).values
# drawdowns computed on full history, then reindexed
DD={}; CROSS={}
for t in ALL:
    s=sig_px[t].dropna()
    dd=s/s.rolling(252).max()-1
    DD[t]=dd.reindex(dates).values
    for thr in (0.20,0.25):
        c=(dd<=-thr)&(dd.shift(1)>-thr)
        CROSS[(t,thr)]=c.reindex(dates).fillna(False).values
P={t:px[t].values for t in ALL}
CONTRIB=[i for i in range(N) if (i==0 or dates[i].month!=dates[i-1].month)
         and dates[i]>=pd.Timestamp("2010-10-01")]

def triggers(univ,i,thr=0.20,gate=True):
    """Names crossing -thr in the 21 trading days ending at prior close i-1."""
    if gate and not widen[i-1]: return []
    lo=max(0,i-21)
    return [t for t in univ if CROSS[(t,thr)][lo:i].any() and np.isfinite(P[t][i])]

def allocation(rule,univ,i,holdings=None,port_val=0.0,c=1/12):
    """Return dict ticker->dollars for contribution c at day i."""
    if rule=="A": return {"VOO":c}
    if rule=="EW":
        av=[t for t in univ if np.isfinite(P[t][i])]
        return {t:c/len(av) for t in av}
    if rule=="D":
        cand=[(DD[t][i-1],t) for t in univ if np.isfinite(DD[t][i-1]) and np.isfinite(P[t][i])]
        if cand and min(cand)[0]<=-0.20: return {min(cand)[1]:c}
        return {"VOO":c}
    thr=0.25 if rule=="B25" else 0.20
    tr=triggers(univ,i,thr,gate=(rule!="BNG"))
    if not tr: return {"VOO":c}
    if rule=="C":
        a={"VOO":c/2}
        for t in tr: a[t]=a.get(t,0)+c/2/len(tr)
        return a
    if rule=="BCAP":
        total=port_val+c; a={}; left=c
        for t in tr:
            cur=holdings.get(t,0.0)*P[t][i]
            room=max(0.0,0.15*total-cur)
            give=min(c/len(tr),room); 
            if give>1e-12: a[t]=give; left-=give
        if left>1e-12: a["VOO"]=a.get("VOO",0)+left
        return a
    return {t:c/len(tr) for t in tr}

def sim(s,n_months,end_i,rule,univ=None,keep=False):
    holdings={}; units=0.0; money=0.0; navs=[]; nav_dates=[]
    max_w=(0.0,None); trig_months=0; to_names=0.0
    days=[CONTRIB[s+k] for k in range(n_months)]
    bounds=days+[end_i+1]
    vals_path=[]
    for k,i in enumerate(days):
        v0=sum(sh*P[t][i] for t,sh in holdings.items() if np.isfinite(P[t][i]))
        c=1/12; units+= c/(v0/units) if units>0 and v0>0 else c; money+=c
        a=allocation(rule,univ,i,holdings,v0,c)
        if any(t!="VOO" for t in a): trig_months+=1
        to_names+=sum(v for t,v in a.items() if t!="VOO")
        for t,d in a.items():
            if np.isfinite(P[t][i]): holdings[t]=holdings.get(t,0.0)+d*(1-COST)/P[t][i]
        # daily value until next contribution (shares constant)
        seg=np.arange(i,min(bounds[k+1],end_i+1))
        if len(seg):
            v=np.zeros(len(seg))
            for t,sh in holdings.items():
                p=P[t][seg]; v+=sh*np.where(np.isfinite(p),p,0.0)
            navs.append(v/units); nav_dates.append(dates[seg]); vals_path.append(v)
            if keep:  # concentration at segment start
                for t,sh in holdings.items():
                    if t!="VOO" and v[0]>0 and sh*P[t][i]/v[0]>max_w[0]:
                        max_w=(float(sh*P[t][i]/v[0]),t)
    nav=np.concatenate(navs) if navs else np.array([1.0])
    idx=nav_dates[0].append(nav_dates[1:]) if len(nav_dates)>1 else nav_dates[0]
    v=sum(sh*P[t][end_i] for t,sh in holdings.items() if np.isfinite(P[t][end_i]))
    out=dict(terminal=float(v),contributed=float(money),per_unit=float(v/money),
             maxdd_nav=float((nav/np.maximum.accumulate(nav)-1).min()),
             trig_months=trig_months,n_months=n_months,
             pct_to_names=float(to_names/money),max_weight=max_w[0],max_weight_name=max_w[1],
             end_weights={t:float(sh*P[t][end_i]/v) for t,sh in holdings.items()
                          if np.isfinite(P[t][end_i]) and sh*P[t][end_i]/v>0.02})
    if keep:
        out["_nav"]=pd.Series(nav,index=idx)
        out["_val"]=pd.Series(np.concatenate(vals_path),index=idx)
        # IRR
        cfs=[(dates[d],-1/12) for d in days]+[(dates[end_i],v)]; t0=cfs[0][0]
        def npv(r): return sum(a/(1+r)**((d-t0).days/365.0) for d,a in cfs)
        lo,hi=-0.9,5.0
        for _ in range(80):
            mid=(lo+hi)/2
            if npv(mid)>0: lo=mid
            else: hi=mid
        out["irr"]=float((lo+hi)/2)
    return out

def boot_p(d,n=10000,seed=7):
    d=np.asarray(d); rng=np.random.default_rng(seed)
    return float((np.median(rng.choice(d,size=(n,len(d)),replace=True),axis=1)>0).mean())

CONFIGS=[("A","-")]+[(r,u) for u in UNIV for r in RULES]
def key(r,u): return "A" if r=="A" else f"{u}:{r}"

def cohorts(months,start_min=None,end_before=None):
    rows=[]
    for s in range(len(CONTRIB)):
        if s+months>=len(CONTRIB): break
        d=dates[CONTRIB[s]]; end_i=CONTRIB[s+months]
        if start_min and d<pd.Timestamp(start_min): continue
        if end_before and dates[end_i]>=pd.Timestamp(end_before): continue
        r={"start":str(d.date())}
        for rule,u in CONFIGS:
            o=sim(s,months,end_i,rule,UNIV.get(u))
            r[key(rule,u)]=o["terminal"]; r[key(rule,u)+"_dd"]=o["maxdd_nav"]
        rows.append(r)
    return pd.DataFrame(rows)

def table(df,label,months):
    print(f"\n== {label}: n={len(df)}, {months//12}y, contributed {months/12:.0f} units ==")
    print("config | med terminal | med vs A % | beat A | bootP vs A | med vs EW(same univ) % | beat EW | med NAV DD | worst vs A % | worst cohort")
    res={}
    for rule,u in CONFIGS:
        k=key(rule,u); vsA=df[k]/df["A"]-1
        ew=df[f"{u}:EW"] if u!="-" else df["A"]; vsE=df[k]/ew-1
        r=dict(med=float(df[k].median()),vsA=float(vsA.median()),beatA=float((vsA>0).mean()),
               pA=boot_p(vsA.values) if k!="A" else None,vsEW=float(vsE.median()),
               beatEW=float((vsE>0).mean()),dd=float(df[k+"_dd"].median()),
               worst_vsA=float(vsA.min()),best_vsA=float(vsA.max()),
               worst=float(df[k].min()),worst_start=str(df.loc[df[k].idxmin(),"start"]))
        res[k]=r
        print(f"{k:12s} | {r['med']:.3f} | {r['vsA']*100:+.2f} | {r['beatA']*100:.0f}% | "
              f"{('%.3f'%r['pA']) if r['pA'] is not None else '  -  '} | {r['vsEW']*100:+.2f} | {r['beatEW']*100:.0f}% | "
              f"{r['dd']*100:.1f}% | {r['worst_vsA']*100:+.1f} | {r['worst']:.3f} ({r['worst_start']})")
    return res

if __name__=="__main__":
    results={"data":dict(start=str(dates[CONTRIB[0]].date()),end=str(dates[-1].date()),
             n_contributions=len(CONTRIB),universes={k:len(v) for k,v in UNIV.items()},
             sp100=SP100,g2010=G2010)}
    print("data",results["data"]["start"],results["data"]["end"],"contribs",len(CONTRIB),
          "univ sizes",results["data"]["universes"])
    print("trials: 7 rules x 3 universes + A = 22 configurations")
    end=N-1
    full={}
    print("\n== FULL PATH Oct2010..end ==")
    print("config | terminal | per unit | vs A % | vs EW % | IRR % | NAV DD | trigger months | % $ to names | max name weight")
    paths={}
    for rule,u in CONFIGS:
        o=sim(0,len(CONTRIB),end,rule,UNIV.get(u),keep=True); paths[key(rule,u)]=o
    for rule,u in CONFIGS:
        k=key(rule,u); o=paths[k]
        ew=paths[f"{u}:EW"]["terminal"] if u!="-" else o["terminal"]
        full[k]={x:o[x] for x in ("terminal","per_unit","maxdd_nav","trig_months","n_months",
                 "pct_to_names","max_weight","max_weight_name","end_weights","irr")}
        full[k]["vsA"]=o["terminal"]/paths["A"]["terminal"]-1
        full[k]["vsEW"]=o["terminal"]/ew-1
        print(f"{k:12s} | {o['terminal']:.2f} | {o['per_unit']:.2f} | {full[k]['vsA']*100:+.1f} | "
              f"{full[k]['vsEW']*100:+.1f} | {o['irr']*100:.2f} | {o['maxdd_nav']*100:.1f}% | "
              f"{o['trig_months']}/{o['n_months']} | {o['pct_to_names']*100:.0f}% | "
              f"{o['max_weight']*100:.1f}% {o['max_weight_name']}")
    results["full"]=full
    voo_bh=P["VOO"][end]/P["VOO"][CONTRIB[0]]
    print(f"VOO buy-hold x{voo_bh:.3f}; contributed {len(CONTRIB)/12:.2f} units")
    results["voo_buyhold"]=float(voo_bh)
    # beta/alpha NAV vs VOO
    vr=paths["A"]["_nav"].pct_change().dropna()
    ba={}
    for k,o in paths.items():
        r=o["_nav"].pct_change().reindex(vr.index).dropna(); x=vr.reindex(r.index)
        def f(r,x):
            b=float(np.cov(r,x)[0,1]/np.var(x,ddof=1)); a=float((r.mean()-b*x.mean())*252)
            return dict(beta=round(b,3),alpha_ann=round(a,4))
        ba[k]=dict(full=f(r,x),oos=f(r[r.index>="2022-01-01"],x[x.index>="2022-01-01"]))
    results["beta_alpha"]=ba; print("\nbeta/alpha NAV vs VOO rf=0:",json.dumps(ba))
    for label,months,kw in [("ROLLING 5Y",60,{}),("ROLLING 10Y",120,{}),
                            ("OOS 3Y starts>=2022",36,dict(start_min="2022-01-01")),
                            ("IS 3Y purged (ends<2022)",36,dict(end_before="2022-01-01"))]:
        df=cohorts(months,**kw); results[label]=table(df,label,months)
        if months==60: df.to_csv(os.path.join(HERE,"cohorts_5y.csv"),index=False)
    # fresh contributor 2022 + episodes
    for label,start,nm in [("OOS fresh 2022-01..end","2022-01-01",None),
                           ("2020 COVID 36m","2020-01-01",36),("2022 bear 36m","2022-01-01",36),
                           ("2011 euro 36m","2011-01-01",36)]:
        s=next(i for i,c in enumerate(CONTRIB) if dates[c]>=pd.Timestamp(start))
        nm=nm or (len(CONTRIB)-s); end_i=CONTRIB[s+nm] if s+nm<len(CONTRIB) else end
        print(f"\n== {label}: start {dates[CONTRIB[s]].date()} end {dates[end_i].date()} {nm} contribs ==")
        ep={}
        base=sim(s,nm,end_i,"A",None,keep=True)
        for rule,u in CONFIGS:
            o=sim(s,nm,end_i,rule,UNIV.get(u),keep=True); k=key(rule,u)
            ep[k]=dict(terminal=o["terminal"],vsA=o["terminal"]/base["terminal"]-1,
                       maxdd_nav=o["maxdd_nav"],irr=o["irr"],trig_months=o["trig_months"],
                       pct_to_names=o["pct_to_names"],max_weight=o["max_weight"],
                       max_weight_name=o["max_weight_name"])
            print(f"{k:12s} | {o['terminal']:.3f} | vsA {ep[k]['vsA']*100:+.2f}% | DD {o['maxdd_nav']*100:.1f}% | "
                  f"IRR {o['irr']*100:.1f}% | trig {o['trig_months']}/{nm} | names {o['pct_to_names']*100:.0f}% | maxw {o['max_weight']*100:.0f}% {o['max_weight_name']}")
        results[label]=ep
    # audit: independent recomputation of A full + MAG7 B full by share sums
    def audit(rule,univ):
        h={}
        for i in CONTRIB:
            v0=sum(sh*P[t][i] for t,sh in h.items() if np.isfinite(P[t][i]))
            for t,d in allocation(rule,univ,i,h,v0).items():
                h[t]=h.get(t,0)+d*(1-COST)/P[t][i]
        return float(sum(sh*P[t][end] for t,sh in h.items()))
    results["audit"]=dict(A=audit("A",None),MAG7_B=audit("B",MAG7),G2010_B=audit("B",G2010))
    print("\naudit share-sum:",results["audit"],"vs full A",full["A"]["terminal"],
          "MAG7:B",full["MAG7:B"]["terminal"],"G2010:B",full["G2010:B"]["terminal"])
    # 10bps sensitivity full (approx: rerun via COST global)
    json.dump(results,open(os.path.join(HERE,"results.json"),"w"),indent=1,default=str)
    pickle.dump({k:(o["_nav"],o["_val"]) for k,o in paths.items()},open("/tmp/dt_paths.pkl","wb"))
    print("done")
