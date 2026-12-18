"""Trader Joe liquidity warning H-097 (Dec 18, 2026).

Primary test = H-097 exactly as pre-declared in backtests/hypotheses.md
on 2026-12-17 (DXY +>=2% 21d AND BTC ->=15% 21d AND KRE-SPY <=-5pp 21d).
2-of-3 and each leg alone were declared in readme.md on Dec 18 before any
return was computed. No threshold tuning. Dip episodes, universe, credit
proxy, random-day bootstrap reused from dip-regime-gates.

Run: python3 test.py   (downloads yfinance, caches in /tmp, writes
results.json + img/chart.webp, prints all tables + audit)
"""
import json, os, pickle
import numpy as np, pandas as pd

TICKERS = ["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX",
 "JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP",
 "XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
MACRO = ["SPY","QQQ","IWM","KRE","HYG","LQD","VOO","DX-Y.NYB","BTC-USD"]
HORIZONS=[21,63,126,252]; COST=0.0005; SPLIT=pd.Timestamp("2022-01-01")
START="2014-12-16"; END="2026-12-19"  # dip-regime-gates 12y window
HERE=os.path.dirname(os.path.abspath(__file__))
CACHE="/tmp/trader_joe_liquidity_cache.pkl"

def download():
    if os.path.exists(CACHE):
        with open(CACHE,"rb") as f: return pickle.load(f)
    import yfinance as yf
    out={}
    for t in TICKERS+MACRO:
        # macro needs warmup before first dip / 21d legs; stocks keep the
        # dip-regime-gates start so episodes match that suite
        start = START if t in TICKERS else "2014-01-01"
        d=yf.download(t,start=start,end=END,interval="1d",auto_adjust=True,
                      progress=False)
        c=d["Close"]
        if isinstance(c,pd.DataFrame): c=c.iloc[:,0]
        c=c.dropna(); c.index=pd.to_datetime(c.index).tz_localize(None)
        out[t]=c; print(t,len(c),c.index[0].date(),c.index[-1].date())
    with open(CACHE,"wb") as f: pickle.dump(out,f)
    return out

def stats(rets):
    r=np.asarray([x for x in rets if x is not None and not np.isnan(x)],float)
    if len(r)==0: return {"n":0}
    return {"n":int(len(r)),"median_pct":round(float(np.median(r))*100,2),
      "mean_pct":round(float(np.mean(r))*100,2),
      "p10_pct":round(float(np.quantile(r,.10))*100,2),
      "underwater_pct":round(float((r<0).mean())*100,1)}

def bootstrap_p(sig_by_t, all_by_t, seed=42, n_boot=10000):
    sig=np.concatenate([np.asarray(v,float) for v in sig_by_t.values() if len(v)]) \
        if any(len(v) for v in sig_by_t.values()) else np.array([])
    if len(sig)<2: return None
    rng=np.random.default_rng(seed); med=float(np.median(sig))
    counts=[(t,len(v)) for t,v in sig_by_t.items() if len(v)]
    pools={t:np.asarray(all_by_t[t],float) for t,_ in counts}
    below=done=0
    while done<n_boot:
        b=min(1000,n_boot-done)
        meds=np.median(np.concatenate(
            [rng.choice(pools[t],size=(b,n),replace=True) for t,n in counts],axis=1),axis=1)
        below+=int((meds<med).sum()); done+=b
    return round(below/n_boot,4)

def main():
    px=download()
    spy=px["SPY"]; cal=spy.index
    def on_cal(s):  # as-of value on each equity trading day
        return pd.Series([s.asof(d) for d in cal],index=cal,dtype=float)
    dxy,btc,kre=on_cal(px["DX-Y.NYB"]),on_cal(px["BTC-USD"]),on_cal(px["KRE"])
    r21=lambda s: s/s.shift(21)-1
    legs=pd.DataFrame(index=cal)
    legs["dxy_r21"],legs["btc_r21"]=r21(dxy),r21(btc)
    legs["kre_minus_spy21"]=r21(kre)-r21(spy)
    legs["leg_dxy"]=legs.dxy_r21>=0.02
    legs["leg_btc"]=legs.btc_r21<=-0.15
    legs["leg_kre"]=legs.kre_minus_spy21<=-0.05
    legs.loc[legs[["dxy_r21","btc_r21","kre_minus_spy21"]].isna().any(axis=1),
             ["leg_dxy","leg_btc","leg_kre"]]=np.nan
    legs["nlegs"]=legs[["leg_dxy","leg_btc","leg_kre"]].sum(axis=1,min_count=3)
    legs["strict"]=legs.nlegs==3; legs["two_of_3"]=legs.nlegs>=2
    ratio=(px["HYG"]/px["LQD"]).dropna(); ratio_chg21=ratio/ratio.shift(21)-1
    print("\nWarning day counts (defined days):")
    d=legs.dropna(subset=["nlegs"])
    for name,m in [("strict",d.strict),("2of3",d.two_of_3),("dxy",d.leg_dxy==True),
                   ("btc",d.leg_btc==True),("kre",d.leg_kre==True)]:
        print(f"  {name}: {int(m.sum())} of {len(d)} days "
              f"(IS {int(m[d.index<SPLIT].sum())}, OOS {int(m[d.index>=SPLIT].sum())})")
    print("  leg-count days:",d.nlegs.value_counts().sort_index().to_dict())
    print("  BTC-USD first:",px["BTC-USD"].index[0].date(),
          "| warning defined from:",d.index[0].date())

    # ---- dip episodes, dip-regime-gates code unchanged ----
    eps=[]; closes={t:px[t] for t in TICKERS}
    for t in TICKERS:
        c=closes[t]
        dd=c/c.rolling(252,min_periods=252).max()-1.0
        for i in range(1,len(c)):
            if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i-1]): continue
            if dd.iloc[i-1]>-0.20 and dd.iloc[i]<=-0.20:
                date=c.index[i]
                if date not in legs.index or pd.isna(legs.at[date,"nlegs"]): continue
                chg=ratio_chg21.asof(date)
                eps.append(dict(ticker=t,i=i,date=date,
                    nlegs=int(legs.at[date,"nlegs"]),
                    strict=bool(legs.at[date,"strict"]),
                    two_of_3=bool(legs.at[date,"two_of_3"]),
                    leg_dxy=bool(legs.at[date,"leg_dxy"]),
                    leg_btc=bool(legs.at[date,"leg_btc"]),
                    leg_kre=bool(legs.at[date,"leg_kre"]),
                    widening=bool(chg<0) if pd.notna(chg) else None))
    print(f"\nDip episodes: {len(eps)} "
          f"(IS {sum(e['date']<SPLIT for e in eps)}, OOS {sum(e['date']>=SPLIT for e in eps)}); "
          f"first {min(e['date'] for e in eps).date()}")
    for k in ["strict","two_of_3","leg_dxy","leg_btc","leg_kre","widening"]:
        print(f"  {k} ON at entry: IS {sum(e[k] and e['date']<SPLIT for e in eps)}, "
              f"OOS {sum(e[k] and e['date']>=SPLIT for e in eps)}")
    print("  strict-ON entry dates:",
          sorted({str(e['date'].date()) for e in eps if e['strict']}))
    print("  2of3-ON entry months:",
          sorted({str(e['date'])[:7] for e in eps if e['two_of_3']}))

    spy_pos={d:i for i,d in enumerate(cal)}
    def fwd(e,h):
        c=closes[e['ticker']]
        return float(c.iloc[e['i']+h]/c.iloc[e['i']]-1)-COST if e['i']+h<len(c) else None
    def fwd_spy(e,h):
        j=spy_pos[e['date']]
        return float(spy.iloc[j+h]/spy.iloc[j]-1) if j+h<len(spy) else None
    def eligible(e,h,split):
        if fwd(e,h) is None: return False
        if split=="oos": return e['date']>=SPLIT
        c=closes[e['ticker']]
        return e['date']<SPLIT and c.index[e['i']+h]<SPLIT  # purge
    # random-day pools, same convention (IS pool purged the same way)
    pools={h:{s:{} for s in ("is","oos")} for h in HORIZONS}
    for t in TICKERS:
        c=closes[t]
        for h in HORIZONS:
            pools[h]["is"][t]=[float(c.iloc[i+h]/c.iloc[i]-1)-COST
                for i in range(len(c)-h) if c.index[i]<SPLIT and c.index[i+h]<SPLIT]
            pools[h]["oos"][t]=[float(c.iloc[i+h]/c.iloc[i]-1)-COST
                for i in range(len(c)-h) if c.index[i]>=SPLIT]

    R={"day_counts":{k:int(v) for k,v in d.nlegs.value_counts().items()},
       "dip":{}, "skip":{}, "cross":{}, "index":{}}
    def cell(sub,h,split,boot=True):
        rets=[fwd(e,h) for e in sub]
        sp=[fwd_spy(e,h) for e in sub]
        pairs=[a-b for a,b in zip(rets,sp) if b is not None]
        out=stats(rets); out["spy_same_dates"]=stats(sp)
        out["paired_excess_vs_spy"]=stats(pairs)
        if boot and sub:
            by={}
            for e in sub: by.setdefault(e['ticker'],[]).append(fwd(e,h))
            out["P_median_above_random"]=bootstrap_p(by,pools[h][split])
            allr=[r for rs in pools[h][split].values() for r in rs]
            out["random_median_pct"]=round(float(np.median(allr))*100,2)
        return out

    VARIANTS=["strict","two_of_3","leg_dxy","leg_btc","leg_kre"]
    for split in ("is","oos"):
        for h in HORIZONS:
            E=[e for e in eps if eligible(e,h,split)]
            key=f"{split}_{h}d"; R["dip"][key]={"all":cell(E,h,split)}
            for v in VARIANTS:
                R["dip"][key][v+"_on"]=cell([e for e in E if e[v]],h,split)
                R["dip"][key][v+"_off"]=cell([e for e in E if not e[v]],h,split,boot=False)
            for k in range(4):
                R["dip"][key][f"nlegs{k}"]=cell([e for e in E if e['nlegs']==k],h,split,boot=False)
            # skip / delay, $1 per episode, cash 0%
            R["skip"][key]={}
            for v in ("strict","two_of_3"):
                buy=[fwd(e,h) for e in E]
                skip=[0.0 if e[v] else fwd(e,h) for e in E]
                delay=[]
                for e in E:
                    if not e[v]: delay.append(fwd(e,h)); continue
                    c=closes[e['ticker']]; cap=min(63,h); got=0.0
                    for k in range(1,cap+1):
                        dt=c.index[e['i']+k] if e['i']+k<len(c) else None
                        if dt is not None and dt in legs.index and not bool(legs.at[dt,v]):
                            got=float(c.iloc[e['i']+h]/c.iloc[e['i']+k]-1)-COST; break
                    delay.append(got)
                R["skip"][key][v]={"buy_all":stats(buy),"skip":stats(skip),
                                   "delay_until_off":stats(delay),
                                   "n_warning":int(sum(e[v] for e in E))}
                # inside credit widening only (must beat H-004)
                W=[e for e in E if e['widening']]
                R["skip"][key][v+"_within_widening"]={
                    "buy_all":stats([fwd(e,h) for e in W]),
                    "skip":stats([0.0 if e[v] else fwd(e,h) for e in W]),
                    "n_warning":int(sum(e[v] for e in W))}
            R["cross"][key]={}
            for cr,lab in [(True,"widening"),(False,"narrowing")]:
                for v in ("strict","two_of_3"):
                    for on in (True,False):
                        sub=[e for e in E if e['widening']==cr and e[v]==on]
                        R["cross"][key][f"{lab}+{v}_{'on' if on else 'off'}"]=cell(sub,h,split,boot=False)

    # ---- index episodes: first ON day after >=21 days OFF ----
    for v in ("strict","two_of_3"):
        on=legs[v].fillna(False).astype(bool).values
        starts=[]; off_run=10**6
        for i,x in enumerate(on):
            if x and off_run>=21 and pd.notna(legs.nlegs.iloc[i]): starts.append(i)
            off_run=0 if x else off_run+1
        R["index"][v]={"episode_starts":[str(cal[i].date()) for i in starts]}
        print(f"\nIndex {v} episodes ({len(starts)}):",R["index"][v]["episode_starts"])
        for split in ("is","oos"):
            for h in HORIZONS:
                def ok(i):
                    return (cal[i]>=SPLIT) if split=="oos" else (cal[i]<SPLIT and i+h<len(cal) and cal[i+h]<SPLIT)
                row={}
                S=[i for i in starts if i+h<len(cal) and ok(i)]
                A=[i for i in range(len(cal)-h) if pd.notna(legs.nlegs.iloc[i]) and ok(i)]
                for a in ("SPY","QQQ","IWM"):
                    s=on_cal(px[a])
                    f=lambda i: float(s.iloc[i+h]/s.iloc[i]-1)
                    row[a]={"episodes":stats([f(i) for i in S]),"all_days":stats([f(i) for i in A])}
                    if a!="SPY":
                        g=lambda i: f(i)-float(spy.iloc[i+h]/spy.iloc[i]-1)
                        row[a+"-SPY"]={"episodes":stats([g(i) for i in S]),
                                       "all_days":stats([g(i) for i in A])}
                # max drawdown within horizon for SPY episodes
                mdd=[float(spy.iloc[i:i+h+1].min()/spy.iloc[i]-1) for i in S]
                row["SPY_maxdd_within"]=stats(mdd)
                R["index"][v][f"{split}_{h}d"]=row

    with open(os.path.join(HERE,"results.json"),"w") as f: json.dump(R,f,indent=1,default=str)

    # ---- print tables ----
    fmt=lambda c: ("n=0" if c.get("n",0)==0 else
        f"n={c['n']} med {c['median_pct']:+.2f} mean {c['mean_pct']:+.2f} "
        f"uw {c['underwater_pct']:.0f}% p10 {c['p10_pct']:+.1f} "
        f"SPYmed {c['spy_same_dates'].get('median_pct',float('nan')):+.2f} "
        f"excessMed {c['paired_excess_vs_spy'].get('median_pct',float('nan')):+.2f}"
        + (f" P>{c['P_median_above_random']} rnd {c['random_median_pct']:+.2f}"
           if "P_median_above_random" in c else ""))
    for split in ("oos","is"):
        print(f"\n===== DIP {split.upper()} =====")
        for h in HORIZONS:
            k=f"{split}_{h}d"; print(f"\n-- {h}d  ALL: {fmt(R['dip'][k]['all'])}")
            for v in VARIANTS:
                print(f"   {v:8s} ON : {fmt(R['dip'][k][v+'_on'])}")
                print(f"   {v:8s} OFF: {fmt(R['dip'][k][v+'_off'])}")
            print("   nlegs:", " | ".join(f"{j}: {fmt(R['dip'][k][f'nlegs{j}'])}" for j in range(4)))
            for v in ("strict","two_of_3"):
                s=R["skip"][k][v]; w=R["skip"][k][v+"_within_widening"]
                print(f"   SKIP {v} (warn n={s['n_warning']}): buy-all mean {s['buy_all']['mean_pct']:+.2f} med {s['buy_all']['median_pct']:+.2f} | "
                      f"skip mean {s['skip']['mean_pct']:+.2f} med {s['skip']['median_pct']:+.2f} uw {s['skip']['underwater_pct']:.0f}% | "
                      f"delay mean {s['delay_until_off']['mean_pct']:+.2f} med {s['delay_until_off']['median_pct']:+.2f}")
                print(f"   SKIP {v} within widening (n={w['buy_all']['n']}, warn {w['n_warning']}): buy mean {w['buy_all']['mean_pct']:+.2f} med {w['buy_all']['median_pct']:+.2f} | skip mean {w['skip']['mean_pct']:+.2f} med {w['skip']['median_pct']:+.2f}")
            for name,c in R["cross"][k].items(): print(f"   CROSS {name}: {fmt(c)}")
    for v in ("strict","two_of_3"):
        print(f"\n===== INDEX {v} episodes vs all days =====")
        for split in ("oos","is"):
            for h in HORIZONS:
                row=R["index"][v][f"{split}_{h}d"]; print(f"\n-- {split} {h}d")
                for a in ("SPY","QQQ","IWM","QQQ-SPY","IWM-SPY"):
                    e,al=row[a]["episodes"],row[a]["all_days"]
                    if e.get("n",0)==0: print(f"   {a}: no episodes"); continue
                    print(f"   {a:8s} ep n={e['n']} med {e['median_pct']:+.2f} mean {e['mean_pct']:+.2f} uw {e['underwater_pct']:.0f}% | "
                          f"all n={al['n']} med {al['median_pct']:+.2f} mean {al['mean_pct']:+.2f} uw {al['underwater_pct']:.0f}%")
                print(f"   SPY maxDD within: {row['SPY_maxdd_within']}")

    print("\n===== OOS BY YEAR, 2-of-3 (descriptive, clustered) =====")
    for h in (63,126):
        E=[e for e in eps if eligible(e,h,"oos")]
        for y in sorted({e['date'].year for e in E}):
            on=[fwd(e,h) for e in E if e['date'].year==y and e['two_of_3']]
            off=[fwd(e,h) for e in E if e['date'].year==y and not e['two_of_3']]
            print(f"  {h}d {y}: ON {stats(on)} | OFF {stats(off)}")
    print("\nCurrent legs (last 8 trading days):")
    print(legs.tail(8).round(4).to_string())
    print("Credit HYG/LQD 21d last:",round(float(ratio_chg21.dropna().iloc[-1])*100,2),"% on",ratio_chg21.dropna().index[-1].date())

    # ---- audit: independent recompute, raw loops, no shared helpers ----
    print("\n===== AUDIT (second code path) =====")
    def audit(v,split,h,want_on=True):
        vals=[]
        for t in TICKERS:
            c=px[t]; arr=c.values; idx=list(c.index)
            for i in range(252,len(c)):
                hi=max(arr[i-251:i+1]); hi0=max(arr[i-252:i])
                if arr[i-1]/hi0-1>-0.20 and arr[i]/hi-1<=-0.20:
                    dt=idx[i]
                    if dt not in legs.index or pd.isna(legs.at[dt,"nlegs"]): continue
                    if bool(legs.at[dt,v])!=want_on: continue
                    if i+h>=len(c): continue
                    if split=="oos" and dt<SPLIT: continue
                    if split=="is" and not (dt<SPLIT and idx[i+h]<SPLIT): continue
                    vals.append(arr[i+h]/arr[i]-1-0.0005)
        vals=sorted(vals); n=len(vals)
        med=(vals[n//2] if n%2 else (vals[n//2-1]+vals[n//2])/2)*100 if n else None
        print(f"audit {v} {'ON' if want_on else 'OFF'} {split} {h}d: n={n} median {med if med is None else round(med,2)} "
              f"mean {round(sum(vals)/n*100,2) if n else None}")
    for v in ("strict","two_of_3"):
        for h in (63,126): audit(v,"oos",h); audit(v,"oos",h,False)
    audit("two_of_3","is",63)

    make_chart(px,closes,eps,legs)
    return R

def make_chart(px,closes,eps,legs):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    voo=px["VOO"]; start=pd.Timestamp("2016-01-01")
    index=voo.index[voo.index>=start]
    def equity(sub,hold=126):
        pos=pd.Series(0.0,index=index); cnt=pd.Series(0.0,index=index)
        for e in sub:
            c=closes[e['ticker']]; rets=c.pct_change()
            for j in range(e['i']+1,min(e['i']+hold+1,len(c))):
                d=c.index[j]
                if d in pos.index:
                    pos[d]+=float(rets.iloc[j])-(COST if j==e['i']+1 else 0); cnt[d]+=1
        # fixed 1/30 sleeve per episode, rest cash 0%: skipping a dip
        # leaves cash idle instead of silently reweighting the survivors
        # (equal-weight-open-positions would hide the cash drag, which is
        # the whole question). BH/VOO lines stay fully invested.
        return pos/90.0  # max 87 open, so never levered; mostly cash
    series={"Buy all -20% dips, hold 126d":equity(eps),
            "Skip strict Joe warning":equity([e for e in eps if not e['strict']]),
            "Skip 2-of-3 warning":equity([e for e in eps if not e['two_of_3']]),
            "Credit-widening dips only (H-004)":equity([e for e in eps if e['widening']])}
    uni=pd.concat([c.pct_change() for c in closes.values()],axis=1).reindex(index).mean(axis=1).fillna(0)
    vr=voo.pct_change().reindex(index).fillna(0)
    series["Buy-and-hold 30-name universe"]=uni; series["S&P 500 (VOO)"]=vr
    def cagr(curve):
        yrs=(curve.index[-1]-curve.index[0]).days/365.25
        return float(curve.iloc[-1]**(1/yrs)-1)
    def ba(s,b,mask):
        df=pd.concat([s[mask],b[mask]],axis=1).dropna()
        beta=float(df.cov().iloc[0,1]/df.iloc[:,1].var())
        return beta,float(df.iloc[:,0].mean()-beta*df.iloc[:,1].mean())*252,len(df)
    fig,ax=plt.subplots(figsize=(12.5,6.5))
    print("\n===== CHART / BETA-ALPHA (rf=0) =====")
    for lab,r in series.items():
        curve=(1+r).cumprod()
        ax.plot(curve.index,curve.values,label=f"{lab}  CAGR {cagr(curve):+.1%}",
                linewidth=2.2 if "2-of-3" in lab else 1.4)
        o=curve[curve.index>=SPLIT]; o=o/o.iloc[0]
        bf,af,nf=ba(r,vr,index>=index[0]); bo,ao,no=ba(r,vr,index>=SPLIT)
        print(f"{lab}: CAGR full {cagr(curve):+.2%} OOS {cagr(o):+.2%} final ${curve.iloc[-1]:.2f} | "
              f"beta full {bf:.3f} OOS {bo:.3f} | alpha full {af:+.2%}/yr OOS {ao:+.2%}/yr (n {nf}/{no})")
    r=series["Skip 2-of-3 warning"]
    bf,af,_=ba(r,vr,index>=index[0]); bo,ao,_=ba(r,vr,index>=SPLIT)
    ax.axvline(SPLIT,color="gray",ls="--",lw=1); ax.text(SPLIT,0.97," OOS →",va="top",transform=ax.get_xaxis_transform())
    ax.set_yscale("log"); ax.set_yticks([1,1.5,2,3,4,6,8]); ax.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.set_ylabel("Growth of $1 (log)"); ax.grid(True,which="both",alpha=.3)
    ax.set_title("H-097 Joe liquidity warning as a dip skip-gate vs H-004, buy-and-hold, S&P 500")
    ax.legend(loc="upper left",fontsize=9)
    ax.text(.98,.04,f"Skip 2-of-3: beta vs VOO full {bf:.2f}, OOS {bo:.2f}\nAlpha (ann., rf=0): full {af:+.1%}, OOS {ao:+.1%}\n"
            "Each dip = 1/90 sleeve, rest cash 0% (skip cash drag included); BH/VOO fully invested",
            transform=ax.transAxes,ha="right",va="bottom",fontsize=9,
            bbox=dict(fc="white",ec="gray",alpha=.85,pad=4))
    fig.tight_layout(); os.makedirs(os.path.join(HERE,"img"),exist_ok=True)
    fig.savefig(os.path.join(HERE,"img","chart.webp"),format="webp",dpi=130)
    print("chart: img/chart.webp")

if __name__=="__main__": main()
