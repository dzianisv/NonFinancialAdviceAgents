"""Macro gates — DXY, credit levels, Weinstein gaps, breadth/trend
(Den Dec 17, 2026: "include dxy indicator, credit cycle, weinstein,
options, dca into voo, lump sump into voo in different times, dip
buying on credit widening, etc." Options/valuation = other suites.)

HYPOTHESIS RECORDED BEFORE RUN (Dec 17, 2026, before any results seen):
The one proven dip modifier is credit widening (dip-regime-gates,
Dec 16: HYG/LQD 21d down => -20% dip median roughly doubles at 126d
OOS). This suite asks whether any OTHER macro gate adds information,
under an explicit warning: this is a wide gate search, so some gates
WILL look good by chance. A winner from mining ~25 splits is not a
discovery. Predeclared survival bar for a new gate (family A, primary
126d): (1) OOS ON median > ungated base, (2) IS direction agrees
(ON > OFF), (3) ON-vs-OFF bootstrap p survives Bonferroni for the
family (0.05/N splits), (4) OOS n >= 20, (5) not carried by one OOS
sub-period. Anything short of that = watch-only, however pretty.

Stress-bounce hypothesis fixes the ON side a priori for stress
markers (DXY rising/spiking, spreads wide/widening, breadth washed
out, SPY below 200d): dips during active market stress bounce;
stock-specific dips in calm markets keep falling (the Dec 16 credit
finding). Trend markers keep their book direction where the book is
the claim (Weinstein slope rising, Stage 4->1 transition, DXY below
200d = weak-dollar tailwind). OFF sides are reported but an OFF-side
win is exploratory, not a PASS.

FAMILIES (trial counting):
A. Gate splits on first -20% dip entries (dip-regime-gates definition
   exactly: crossing close <= -20% of trailing 252d closing high,
   same 30 names; history extended to 2009 download vs their 12y, so
   base counts differ — credit widening + VIX>30 rerun as reference
   rows, excluded from new-trial N). 24 new splits, primary 126d,
   secondary 63d. N_primary_A = 24.
B. Same gates (history permitting) on monthly VOO purchases (first
   trading day/month), forward 252d primary / 756d context. This is
   the DCA-tilt question: does conditioning the monthly buy help?
C. Faber trend portfolio (The Ivy Portfolio, 10-month MA, SPY vs
   cash) and SPY lump-sum slices missing from lump-vs-split (ATH
   starts, recession months, <=-20% with 1994+ history). Book-fixed
   parameters, 1 trial each; recession slice is DESCRIPTIVE ONLY
   (NBER dates known 6-12 months later — not tradable).

Already tested, cited not rerun: Weinstein market stage at dip entry
(dip-regime-gates: no consistent gate), VIX terciles/spike, credit
proxy level (broken, nonstationary ratio), tranches; Weinstein
stage2 base/dip/full-rule/stage4-exit timing (weinstein suite: not
proven); lump vs split by drawdown/credit/episodes (lump-vs-split:
lump wins median, split = drawdown insurance; credit-accelerated
split E FAIL). Missing Weinstein pieces tested here: Stage 4->1
transition at dip entry, 30-week MA slope sign alone.

DATA + PUBLICATION LAGS (no look-ahead):
- FRED DTWEXBGS (broad dollar, 2006+; UUP exists 2007+ but is a
  futures ETF with roll drag — DTWEXBGS primary), T10Y3M, DFF,
  DAAA/DBAA/DGS10 (Moody's yields, 1993+): all lagged 1 observation
  (published next business day).
- FRED ICE OAS BAMLH0A0HYM2 / BAMLC0A0CM: capped at trailing ~3y
  (verified Dec 17: 2023-12-18+ only, ICE licensing). HY OAS 4/5/6%
  levels + change therefore testable only on a censored 2024-2026
  slice — reported, but cannot PASS the IS/OOS bar by construction.
  Long-history real-spread substitute: Moody's Baa minus 10y.
- UNRATE: value for month M treated as known 45 days after month
  start (conservative; actual release ~5th of M+1). Sahm indicator
  computed on lagged series. USREC descriptive only (above).
- Prices yfinance adjusted. Breadth = % of weinstein-suite 100 names
  above own 200d MA (proxy, hindsight universe, stated).
- NOT PURSUED: ISM PMI (proprietary, no free point-in-time history;
  FRED NAPM discontinued 2016), AAII sentiment (history paywalled,
  weekly survey revisions), FINRA margin debt (monthly, publication
  lag not documented point-in-time, levels nonstationary), options
  and valuation (other suites).

Benchmarks: ungated -20% entries / unconditional monthly VOO,
same-stock random-day (bootstrap P, 2,000, stratified by ticker),
buy-and-hold (universe EW / SPY / VOO on chart + Faber table). 5bps
per buy. IS <2022 / OOS >=2022 declared here; nothing fit on IS
except the DXY spike quintile threshold (IS-only, frozen), purge:
IS entries whose 126d window crosses 2022 dropped from IS stats.
Entry bootstrap p-values ignore clustering => optimistic, stated.
"""
import json, os, subprocess, sys
import numpy as np, pandas as pd, yfinance as yf

TICKERS = ["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX",
 "JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG",
 "PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
BREADTH100 = ["AAPL","MSFT","NVDA","AVGO","GOOGL","META","AMZN","NFLX",
 "CRM","ORCL","ADBE","AMD","INTC","CSCO","IBM","QCOM","TXN","AMAT","MU",
 "ADI","LRCX","KLAC","SNPS","CDNS","INTU","NOW","PANW","CRWD","DIS",
 "JPM","BAC","GS","MS","WFC","C","AXP","SCHW","BLK","SPGI","CME","ICE",
 "PGR","TRV","CB","UNH","JNJ","LLY","ABBV","MRK","PFE","AMGN","GILD",
 "ISRG","TMO","DHR","ABT","BMY","CVS","HD","WMT","PG","PEP","COST","MCD",
 "NKE","SBUX","LOW","TGT","TJX","BKNG","MAR","GM","F","CAT","HON","GE",
 "RTX","UNP","UPS","DE","MMM","BA","LMT","XOM","CVX","COP","SLB","EOG",
 "LIN","NEE","DUK","SO","WM","CMCSA","T","VZ","MA","V","PYPL","ACN"]
COST=0.0005; SPLIT=pd.Timestamp("2022-01-01"); HERE=os.path.dirname(os.path.abspath(__file__))
CACHE="/tmp/macro_gates_cache"; os.makedirs(CACHE,exist_ok=True)
rng=np.random.default_rng(42)

def fred(s):
    p=f"{CACHE}/{s}.csv"
    if not os.path.exists(p) or os.path.getsize(p)<500:
        subprocess.run(["curl","-s","-o",p,
          f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1993-01-01"],check=True)
    df=pd.read_csv(p); df.columns=["d","v"]
    df=df[pd.to_numeric(df.v,errors="coerce").notna()]
    return pd.Series(df.v.astype(float).values,index=pd.to_datetime(df.d)).sort_index()

def prices(tickers,start):
    p=f"{CACHE}/px_{start}_{len(tickers)}.pkl"
    if os.path.exists(p) and "--fresh" not in sys.argv: return pd.read_pickle(p)
    d=yf.download(tickers,start=start,interval="1d",auto_adjust=True,
                  progress=False,group_by="ticker")
    out={}
    for t in tickers:
        c=d[(t,"Close")].dropna(); c.index=pd.to_datetime(c.index).tz_localize(None); out[t]=c
    pd.to_pickle(out,p); return out

def stats(r):
    r=np.asarray(r,float)
    if len(r)==0: return {"n":0}
    return {"n":int(len(r)),"med":round(float(np.median(r))*100,2),
            "p10":round(float(np.quantile(r,.1))*100,2),
            "win":round(float((r>0).mean())*100,1)}

def p_diff(on,off,nb=4000):
    on,off=np.asarray(on,float),np.asarray(off,float)
    if len(on)<5 or len(off)<5: return None
    d=np.median(rng.choice(on,(nb,len(on))),axis=1)-np.median(rng.choice(off,(nb,len(off))),axis=1)
    return round(float((d<=0).mean()),4)

def main():
    F={s:fred(s) for s in ["DTWEXBGS","BAMLH0A0HYM2","BAMLC0A0CM","T10Y3M",
                           "DFF","UNRATE","USREC","DAAA","DBAA","DGS10"]}
    for s,v in F.items(): print(s,v.index[0].date(),v.index[-1].date(),len(v))
    all_t=sorted(set(TICKERS+BREADTH100+["SPY","VOO","HYG","LQD","^VIX"]))
    P=prices(all_t,"2009-01-01"); spy,voo=P["SPY"],P["VOO"]

    # ---- gate series, publication-lagged ----
    dxy=F["DTWEXBGS"].shift(1)
    hy=F["BAMLH0A0HYM2"].shift(1); ig=F["BAMLC0A0CM"].shift(1)
    baa=(F["DBAA"]-F["DGS10"]).dropna().shift(1)
    curve=F["T10Y3M"].shift(1); dff=F["DFF"].shift(1)
    un=F["UNRATE"].copy(); un.index=un.index+pd.Timedelta(days=45)  # known date
    un3=un.rolling(3).mean(); sahm=un3-un3.shift(1).rolling(12).min()
    ratio=(P["HYG"]/P["LQD"]).dropna(); rchg21=ratio/ratio.shift(21)-1
    dxy21=dxy/dxy.shift(21)-1
    spike_thr=float(dxy21[dxy21.index<SPLIT].quantile(.8))
    print(f"DXY spike IS 80th pct 21d change: {spike_thr*100:.2f}%")
    closes=pd.DataFrame({t:P[t] for t in BREADTH100})
    breadth=(closes>closes.rolling(200).mean()).sum(axis=1)/closes.rolling(200).mean().notna().sum(axis=1)
    wk=spy.resample("W-FRI").last().dropna(); ma30=wk.rolling(30).mean()
    slope=ma30-ma30.shift(4)
    stage4=((wk<ma30)&(slope<0))
    def wein(date):
        pos=wk.index.searchsorted(date,side="left")-1
        if pos<34: return None,None
        trans=bool(stage4.iloc[max(0,pos-8):pos].any() and not stage4.iloc[pos])
        return trans,bool(slope.iloc[pos]>0)

    def gates(date):
        g={}
        def a(s):
            v=s.asof(date); return None if pd.isna(v) else float(v)
        d,d200,c21,c63=a(dxy),a(dxy.rolling(200).mean()),a(dxy21),a(dxy/dxy.shift(63)-1)
        wid = None if pd.isna(rchg21.asof(date)) else bool(rchg21.asof(date)<0)
        g["dxy_below200d"]=None if d is None or d200 is None else d<d200
        g["dxy_up21"]=None if c21 is None else c21>0
        g["dxy_up63"]=None if c63 is None else c63>0
        g["dxy_spike"]=None if c21 is None else c21>=spike_thr
        g["dxy_up_and_widening"]=None if c21 is None or wid is None else (c21>0 and wid)
        g["dxy_spike_and_widening"]=None if c21 is None or wid is None else (c21>=spike_thr and wid)
        h,h21,i21=a(hy),a(hy-hy.shift(21)),a(ig-ig.shift(21))
        g["hy_oas_ge4"]=None if h is None else h>=4
        g["hy_oas_ge5"]=None if h is None else h>=5
        g["hy_oas_ge6"]=None if h is None else h>=6
        g["hy_oas_widening21"]=None if h21 is None else h21>0
        g["ig_oas_widening21"]=None if i21 is None else i21>0
        b,b21=a(baa),a(baa-baa.shift(21))
        g["baa_spread_ge2.5"]=None if b is None else b>=2.5
        g["baa_widening21"]=None if b21 is None else b21>0
        cv=a(curve)
        g["curve_inverted"]=None if cv is None else cv<0
        hist=curve[curve.index<=date].tail(127)
        g["curve_uninverting"]=None if cv is None or len(hist)<127 else bool((hist.iloc[:-1]<0).any() and cv>=0)
        f6=a(dff-dff.shift(126))
        g["fed_cutting"]=None if f6 is None else f6<-0.25
        g["fed_hiking"]=None if f6 is None else f6>0.25
        tr,sl=wein(date); g["weinstein_4to1"]=tr; g["weinstein_slope_up"]=sl
        br=a(breadth)
        g["breadth_washed_lt40"]=None if br is None else br<0.40
        g["breadth_strong_ge70"]=None if br is None else br>=0.70
        s,s200=a(spy),a(spy.rolling(200).mean())
        g["spy_below200d"]=None if s is None or s200 is None else s<s200
        sh,u6=a(sahm),a(un-un.shift(6))
        g["sahm_triggered"]=None if sh is None else sh>=0.5
        g["unrate_rising"]=None if u6 is None else u6>0.2
        g["_ref_credit_widening"]=wid
        v=a(P["^VIX"]); g["_ref_vix_gt30"]=None if v is None else v>30
        return g

    # ---- family A entries ----
    H=[63,126]; entries=[]; pooled_all={h:{"is":{},"oos":{}} for h in H}
    for t in TICKERS:
        c=P[t]; dd=c/c.rolling(252,min_periods=252).max()-1
        for h in H:
            for b in ("is","oos"):
                pooled_all[h][b][t]=np.array([c.iloc[i+h]/c.iloc[i]-1-COST
                    for i in range(len(c)-h) if (c.index[i]<SPLIT)==(b=="is")])
        for i in range(1,len(c)):
            if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i-1]): continue
            if dd.iloc[i-1]>-0.20 and dd.iloc[i]<=-0.20:
                e={"t":t,"date":c.index[i],"i":i,"g":gates(c.index[i])}
                for h in H: e[h]=float(c.iloc[i+h]/c.iloc[i]-1-COST) if i+h<len(c) else None
                entries.append(e)
    print("dip entries",len(entries),entries[0]["date"].date(),entries[-1]["date"].date())
    gate_names=[k for k in entries[0]["g"]]
    def boot_p_random(es,h,split,nb=2000):
        by={}
        for e in es: by.setdefault(e["t"],[]).append(e[h])
        if sum(len(v) for v in by.values())<5: return None
        med=np.median([r for v in by.values() for r in v])
        meds=np.median(np.concatenate([rng.choice(pooled_all[h][split][t],(nb,len(v)))
                                        for t,v in by.items()],axis=1),axis=1)
        return round(float((meds<med).mean()),4)

    res={"meta":{"spike_thr_pct":round(spike_thr*100,2),
                 "fred_windows":{s:[str(v.index[0].date()),str(v.index[-1].date())] for s,v in F.items()}},
         "A":{},"B":{}}
    for h in H:
        purge=pd.Timedelta(days=int(h*1.45)+10)
        base={"is":[e for e in entries if e[h] is not None and e["date"]<SPLIT-purge],
              "oos":[e for e in entries if e[h] is not None and e["date"]>=SPLIT]}
        res["A"][f"base_{h}"]={b:{**stats([e[h] for e in v]),
            "months":int(len(set(e['date'].to_period('M') for e in v))),
            "P_random":boot_p_random(v,h,b) if b=="oos" else None,
            "random_med":round(float(np.median(np.concatenate(list(pooled_all[h][b].values()))))*100,2)}
            for b,v in base.items()}
        print(f"\nBASE {h}d",res["A"][f"base_{h}"])
        rows=[]
        for gname in gate_names:
            row={}
            for b,v in base.items():
                on=[e[h] for e in v if e["g"][gname] is True]
                off=[e[h] for e in v if e["g"][gname] is False]
                row[b]={"on":stats(on),"off":stats(off),"p_on_gt_off":p_diff(on,off)}
            if h==126:
                on_oos=[e for e in base["oos"] if e["g"][gname] is True]
                row["oos_sub"]={lab:stats([e[h] for e in on_oos if lo<=e["date"]<hi])
                    for lab,lo,hi in [("2022-23",SPLIT,pd.Timestamp("2024-01-01")),
                      ("2024-25",pd.Timestamp("2024-01-01"),pd.Timestamp("2026-01-01")),
                      ("2026",pd.Timestamp("2026-01-01"),pd.Timestamp("2027-01-01"))]}
                row["oos_on_months"]=int(len(set(e['date'].to_period('M') for e in on_oos)))
                row["oos_P_random"]=boot_p_random(on_oos,h,"oos")
            res["A"].setdefault(gname,{})[h]=row; rows.append((gname,row))
        bm=res["A"][f"base_{h}"]["oos"]["med"]
        print(f"{'gate':26s} {'OOSon n/med':>14s} {'OFF med':>8s} {'dBase':>7s} {'p>off':>7s} {'ISon n/med':>14s} {'ISoff':>7s}")
        for gname,r in sorted(rows,key=lambda x:-(x[1]['oos']['on'].get('med',-99))):
            o,i=r["oos"],r["is"]
            print(f"{gname:26s} {o['on']['n']:4d}/{o['on'].get('med')} {str(o['off'].get('med')):>8s} "
                  f"{'' if 'med' not in o['on'] else round(o['on']['med']-bm,2)!s:>7s} {str(o['p_on_gt_off']):>7s} "
                  f"{i['on']['n']:4d}/{i['on'].get('med')} {str(i['off'].get('med')):>7s}")
    new=[g for g in gate_names if not g.startswith("_ref")]
    deltas=[res["A"][g][126]["oos"]["on"]["med"]-res["A"]["base_126"]["oos"]["med"]
            for g in new if "med" in res["A"][g][126]["oos"]["on"]]
    res["A"]["trials"]={"N_new_splits":len(new),"bonferroni_p":round(0.05/len(new),4),
        "median_gate_delta_oos126_pp":round(float(np.median(deltas)),2),
        "gates_with_oos_on_n":len(deltas),
        "expected_false_pos_at_5pct":round(len(new)*0.05,2)}
    print("\nA trials",res["A"]["trials"])
    # decomposition (not new gates): OOS sub-period base + era overlap of
    # the prettiest OOS rows, to check one-era carrying
    v=[e for e in entries if e[126] is not None and e["date"]>=SPLIT]
    subs=[("2022-23",SPLIT,pd.Timestamp("2024-01-01")),("2024-25",pd.Timestamp("2024-01-01"),pd.Timestamp("2026-01-01")),("2026",pd.Timestamp("2026-01-01"),pd.Timestamp("2027-01-01"))]
    res["A"]["base_oos_sub126"]={l:stats([e[126] for e in v if lo<=e["date"]<hi]) for l,lo,hi in subs}
    for g in ["curve_inverted","dxy_spike_and_widening","dxy_up_and_widening","fed_hiking","_ref_credit_widening","breadth_washed_lt40","spy_below200d","baa_widening21"]:
        on=[e for e in v if e["g"][g] is True]
        res["A"][g]["overlap_credit_widening"]=int(sum(1 for e in on if e["g"]["_ref_credit_widening"] is True))
        res["A"][g]["oos_on_date_range"]=[str(min(e["date"] for e in on).date()),str(max(e["date"] for e in on).date())] if on else None
    print("base OOS sub 126",res["A"]["base_oos_sub126"])
    for g in ["curve_inverted","dxy_spike_and_widening","fed_hiking","_ref_credit_widening","breadth_washed_lt40"]:
        print(g,"sub",res["A"][g][126]["oos_sub"],"overlap_wid",res["A"][g]["overlap_credit_widening"],"range",res["A"][g]["oos_on_date_range"],"months",res["A"][g][126]["oos_on_months"])

    # ---- family B: monthly VOO ----
    months=voo.groupby(voo.index.to_period("M")).head(1)
    idx={d:i for i,d in enumerate(voo.index)}; bent=[]
    for d in months.index:
        i=idx[d]; e={"date":d,"g":gates(d)}
        for h in (252,756): e[h]=float(voo.iloc[i+h]/voo.iloc[i]-1-COST) if i+h<len(voo) else None
        bent.append(e)
    for h in (252,756):
        v={"is":[e for e in bent if e[h] is not None and e["date"]<SPLIT],
           "oos":[e for e in bent if e[h] is not None and e["date"]>=SPLIT]}
        res["B"][f"base_{h}"]={b:stats([e[h] for e in x]) for b,x in v.items()}
        print(f"\nB monthly VOO base {h}d",res["B"][f"base_{h}"])
        for gname in gate_names:
            row={}
            for b,x in v.items():
                on=[e[h] for e in x if e["g"][gname] is True]; off=[e[h] for e in x if e["g"][gname] is False]
                row[b]={"on":stats(on),"off":stats(off),"p_on_gt_off":p_diff(on,off)}
            res["B"].setdefault(gname,{})[h]=row
            o,i=row["oos"],row["is"]
            print(f"{gname:26s} OOS {o['on']['n']:3d}/{o['on'].get('med')} off {o['off'].get('med')} p {o['p_on_gt_off']} | IS {i['on']['n']:3d}/{i['on'].get('med')} off {i['off'].get('med')}")

    # ---- family C: Faber + SPY slices, 1994+ ----
    spyL=prices(["SPY"],"1993-01-01")["SPY"]
    me=spyL.resample("M").last().dropna(); ma10=me.rolling(10).mean()
    hold=(me>ma10).shift(1).fillna(False); mr=me.pct_change().fillna(0)
    switch=hold.ne(hold.shift(1)).fillna(False)
    strat=pd.Series(np.where(hold,mr,0.0),index=me.index)-switch*COST
    def perf(r,lo=None):
        r=r[r.index>=lo] if lo else r; eq=(1+r).cumprod()
        yrs=len(r)/12
        return {"cagr":round(float(eq.iloc[-1]**(1/yrs)-1)*100,2),
                "maxdd":round(float((eq/eq.cummax()-1).min())*100,1),"months":len(r)}
    m0=ma10.first_valid_index()
    res["C"]={"faber":{"start":str(m0.date()),
        "strat_full":perf(strat[strat.index>m0]),"spy_full":perf(mr[mr.index>m0]),
        "strat_is":perf(strat[(strat.index>m0)&(strat.index<SPLIT)]),
        "spy_is":perf(mr[(mr.index>m0)&(mr.index<SPLIT)]),
        "strat_oos":perf(strat,SPLIT),"spy_oos":perf(mr,SPLIT),
        "switches":int(switch[switch.index>m0].sum()),
        "months_in_cash":int((~hold[hold.index>m0]).sum())}}
    ddL=spyL/spyL.rolling(252).max()-1
    firsts=spyL.groupby(spyL.index.to_period("M")).head(1); idxL={d:i for i,d in enumerate(spyL.index)}
    usrec=F["USREC"]
    slices={"all_months":[],"ath_within1pct":[],"dd_le_20":[],"dd_10_20":[],"recession_months_descriptive":[]}
    for d in firsts.index:
        i=idxL[d]
        if pd.isna(ddL.iloc[i]): continue
        e={"date":str(d.date())}
        for h in (252,756): e[h]=float(spyL.iloc[i+h]/spyL.iloc[i]-1-COST) if i+h<len(spyL) else None
        slices["all_months"].append(e)
        if ddL.iloc[i]>=-0.01: slices["ath_within1pct"].append(e)
        if ddL.iloc[i]<=-0.20: slices["dd_le_20"].append(e)
        if -0.20<ddL.iloc[i]<=-0.10: slices["dd_10_20"].append(e)
        if usrec.asof(d)==1: slices["recession_months_descriptive"].append(e)
    res["C"]["spy_slices"]={k:{str(h):stats([e[h] for e in v if e[h] is not None]) for h in (252,756)}
                            for k,v in slices.items()}
    res["C"]["recession_months"]=[e["date"] for e in slices["recession_months_descriptive"]]
    print("\nC",json.dumps(res["C"],indent=1))

    # ---- chart + beta/alpha ----
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    uni=pd.DataFrame({t:P[t] for t in TICKERS}).loc["2010-01-01":]
    rets=uni.pct_change()
    def dip_portfolio(cond):
        open_by_day={}
        for e in entries:
            if not cond(e): continue
            c=P[e["t"]]
            for j in range(e["i"]+1,min(e["i"]+127,len(c))):
                open_by_day.setdefault(c.index[j],[]).append((e["t"],j==e["i"]+1))
        r=pd.Series(0.0,index=rets.index)
        for d,ps in open_by_day.items():
            if d not in r.index: continue
            vals=[rets.at[d,t]-(COST if new else 0) for t,new in ps if pd.notna(rets.at[d,t])]
            if vals: r.at[d]=np.mean(vals)
        return r
    gated=dip_portfolio(lambda e:e["g"]["_ref_credit_widening"] is True)
    ungated=dip_portfolio(lambda e:True)
    ew=rets.mean(axis=1).fillna(0); vr=voo.pct_change().reindex(rets.index).fillna(0)
    def ba(r,b,lo=None,hi=None):
        m=pd.Series(True,index=r.index)
        if lo: m&=r.index>=lo
        if hi: m&=r.index<hi
        x,y=b[m],r[m]; beta=float(np.cov(y,x)[0,1]/np.var(x,ddof=1))
        alpha=float((y.mean()-beta*x.mean())*252)
        return {"beta":round(beta,3),"alpha_ann_pct":round(alpha*100,2),"days":int(m.sum())}
    def cagr(r,lo=None):
        r=r[r.index>=lo] if lo else r; return round(float((1+r).prod()**(252/len(r))-1)*100,2)
    res["chart"]={k:{"cagr_full":cagr(r),"cagr_oos":cagr(r,SPLIT)}
                  for k,r in [("dip+credit_widening",gated),("dip_ungated",ungated),
                              ("universe_EW",ew),("VOO",vr)]}
    res["chart"]["beta_alpha_gated_vs_VOO_rf0"]={"full":ba(gated,vr),"oos":ba(gated,vr,SPLIT)}
    res["chart"]["beta_alpha_ungated_vs_VOO_rf0"]={"full":ba(ungated,vr),"oos":ba(ungated,vr,SPLIT)}
    print(res["chart"])
    fig,ax=plt.subplots(figsize=(11,6))
    for r,lab in [(gated,f"Dip+credit widening (CAGR {cagr(gated)}% / OOS {cagr(gated,SPLIT)}%)"),
                  (ungated,f"Dip ungated ({cagr(ungated)}% / {cagr(ungated,SPLIT)}%)"),
                  (ew,f"Buy-hold 30-name EW ({cagr(ew)}% / {cagr(ew,SPLIT)}%)"),
                  (vr,f"S&P 500 VOO ({cagr(vr)}% / {cagr(vr,SPLIT)}%)")]:
        ax.plot((1+r).cumprod(),label=lab,lw=1.4)
    ax.axvline(SPLIT,color="gray",ls="--",lw=1); ax.text(SPLIT,ax.get_ylim()[0]*1.2," OOS 2022")
    bf,bo=res["chart"]["beta_alpha_gated_vs_VOO_rf0"].values()
    ax.set_yscale("log"); ax.legend(fontsize=9,loc="upper left"); ax.grid(alpha=.3)
    ax.set_title("Macro gates: -20% dip ± credit widening vs buy-hold vs VOO\n"
        f"Gated beta vs VOO {bf['beta']} full / {bo['beta']} OOS; alpha {bf['alpha_ann_pct']}%/yr / "
        f"{bo['alpha_ann_pct']}%/yr (rf=0). Hindsight 30-name universe.",fontsize=10)
    fig.tight_layout(); fig.savefig(f"{HERE}/img/chart.webp",dpi=130)
    json.dump(res,open(f"{HERE}/results.json","w"),indent=1,default=str)
    print("written results.json + chart")

if __name__=="__main__": main()
