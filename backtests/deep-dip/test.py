"""Deep-dip tiers + recovery time (Dec 16, 2026).

Question (Den): what about -30%, -50%? He bought NVDA $175 (~-28% from
$243.37 high), now ~$119-122 (-51%), underwater. Per backtest, how
long to bounce?

Method: knife-stack/Suite 1 crossing logic exactly — first daily close
at/below -X% of trailing 252d closing high, buy at crossing close,
5bps, same 30-name universe, yfinance auto_adjust=True, 11y.
Tiers 20/25 (reference) and 30/35/40/50 (new). Horizons
21/42/63/126/252d. OOS >=2022-01-01 headline + full sample.
Benchmark same-stock random day, bootstrap P 10,000 batched 1,000,
stratified by ticker. Verdict PASS P>=0.95+median>random+n>=20 OOS;
FAIL P<=0.50 or median<random; else INCONCLUSIVE.

Recovery: trading days from entry close until first close >= entry
(breakeven), >=1.10x, >=1.25x entry. Censored = not reached by data
end. Conditional: -25/-30% entries that later closed at/below -50%
of the same trailing-high basis before breakeven recovery.
NVDA episodes: running-peak drawdowns >=30%, peak >=2016.
"""
import json, os
import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX",
 "JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG",
 "PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
TIERS = [0.20,0.25,0.30,0.35,0.40,0.50]
HORIZONS = [21,42,63,126,252]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
N_BOOT = 10000
HERE = os.path.dirname(os.path.abspath(__file__))

def stats(rets):
    r = pd.Series(rets, dtype=float)
    if len(r)==0: return {"n":0,"median_pct":None,"mean_pct":None,"win_rate_pct":None}
    return {"n":int(len(r)),"median_pct":round(float(r.median())*100,2),
            "mean_pct":round(float(r.mean())*100,2),
            "win_rate_pct":round(float((r>0).mean())*100,1)}

def boot_p(sig_by_t, pool_by_t, seed=42):
    counts=[(t,len(v)) for t,v in sig_by_t.items() if len(v)>0]
    if sum(n for _,n in counts)<2: return None
    sig=np.concatenate([np.asarray(sig_by_t[t],float) for t,_ in counts])
    med=float(np.median(sig)); rng=np.random.default_rng(seed)
    pools={t:np.asarray(pool_by_t[t],float) for t,_ in counts}
    below=done=0
    while done<N_BOOT:
        b=min(1000,N_BOOT-done)
        mats=[rng.choice(pools[t],size=(b,n),replace=True) for t,n in counts]
        below+=int((np.median(np.concatenate(mats,axis=1),axis=1)<med).sum())
        done+=b
    return round(below/N_BOOT,4)

def verdict(p,med,rnd,n):
    if med is None or rnd is None: return "INCONCLUSIVE"
    if p is not None and p>=0.95 and med>rnd and n>=20: return "PASS"
    if (p is not None and p<=0.50) or med<rnd: return "FAIL"
    return "INCONCLUSIVE"

def days_to(close_vals, i, target):
    """first j>i with close>=target; return j-i or None (censored)."""
    seg = close_vals[i+1:]
    hit = np.nonzero(seg >= target)[0]
    return int(hit[0]+1) if len(hit) else None

def recov_summary(records):
    """records: list of (days_or_None, days_available)."""
    n=len(records)
    if n==0: return {"n":0}
    done=[d for d,_ in records if d is not None]
    out={"n":n,"recovered":len(done),"censored_never_by_data_end":n-len(done)}
    if done:
        s=pd.Series(done)
        out.update({"median_days":float(s.median()),
                    "p25_days":float(s.quantile(.25)),
                    "p75_days":float(s.quantile(.75))})
    for H in (63,126,252):
        elig=[d for d,avail in records if avail>=H]
        out[f"pct_recovered_within_{H}d_of_eligible"] = (
            round(100*sum(1 for d in elig if d is not None and d<=H)/len(elig),1)
            if elig else None)
        out[f"eligible_{H}d"]=len(elig)
    return out

def main():
    print("Downloading 30 names 11y + NVDA long...")
    data=yf.download(TICKERS,period="11y",interval="1d",auto_adjust=True,
                     progress=False,group_by="ticker")
    closes={}
    for t in TICKERS:
        c=data[(t,"Close")].dropna()
        c.index=pd.to_datetime(c.index).tz_localize(None)
        closes[t]=c
    last_date=max(c.index[-1] for c in closes.values())
    print("last bar",last_date.date())

    # random pools per horizon per split(full/oos)
    pools={h:{"full":{},"oos":{}} for h in HORIZONS}
    for t,c in closes.items():
        v=c.values
        for h in HORIZONS:
            pools[h]["full"][t]=[float(v[i+h]/v[i]-1)-COST for i in range(len(v)-h)]
            pools[h]["oos"][t]=[float(v[i+h]/v[i]-1)-COST for i in range(len(v)-h)
                                 if c.index[i]>=SPLIT]

    entries={lv:[] for lv in TIERS}  # (ticker,i,date,price,dd_series_vals)
    for t,c in closes.items():
        roll=c.rolling(WINDOW,min_periods=WINDOW).max()
        dd=(c/roll-1.0).values
        for lv in TIERS:
            for i in range(1,len(c)):
                if np.isnan(dd[i]) or np.isnan(dd[i-1]): continue
                if dd[i-1]>-lv and dd[i]<=-lv:
                    entries[lv].append((t,i,c.index[i],float(c.values[i])))

    results={}
    for lv in TIERS:
        key=f"{int(lv*100)}pct"; results[key]={}
        for h in HORIZONS:
            for split in ("oos","full"):
                by_t={}
                for t,i,date,price in entries[lv]:
                    if split=="oos" and date<SPLIT: continue
                    v=closes[t].values
                    if i+h<len(v):
                        by_t.setdefault(t,[]).append(float(v[i+h]/v[i]-1)-COST)
                sig=[r for rs in by_t.values() for r in rs]
                rnd=[r for rs in pools[h][split].values() for r in rs]
                st,rt=stats(sig),stats(rnd)
                p=boot_p(by_t,pools[h][split])
                row={"signal":st,"random":rt,"confidence_P":p}
                if split=="oos": row["verdict"]=verdict(p,st["median_pct"],rt["median_pct"],st["n"])
                results[key][f"{h}d_{split}"]=row
        results[key]["entry_counts"]={
            "full":len(entries[lv]),
            "oos":sum(1 for _,_,d,_ in entries[lv] if d>=SPLIT)}

    # recovery distributions (full sample + OOS breakeven)
    recovery={}
    for lv in TIERS:
        key=f"{int(lv*100)}pct"; recovery[key]={}
        for label,mult in (("breakeven",1.0),("plus10pct",1.10),("plus25pct",1.25)):
            recs=[]; recs_oos=[]
            for t,i,date,price in entries[lv]:
                v=closes[t].values
                d=days_to(v,i,price*mult)
                recs.append((d,len(v)-1-i))
                if date>=SPLIT: recs_oos.append((d,len(v)-1-i))
            recovery[key][label]=recov_summary(recs)
            if label=="breakeven":
                recovery[key]["breakeven_oos"]=recov_summary(recs_oos)

    # conditional: -25/-30 entry -> hits -50% (same trailing basis)
    # before breakeven recovery; then from first -50% close.
    conditional={}
    for lv in (0.25,0.30):
        key=f"from_{int(lv*100)}pct"; tot=0; hit=0
        fwd={h:[] for h in HORIZONS}; recs=[]; recs_entry=[]
        for t,i,date,price in entries[lv]:
            c=closes[t]; v=c.values
            roll=c.rolling(WINDOW,min_periods=WINDOW).max()
            dd=(c/roll-1.0).values
            be=days_to(v,i,price)
            be_idx=i+be if be is not None else len(v)
            seg=dd[i+1:be_idx]
            hits=np.nonzero(seg<=-0.50)[0]
            tot+=1
            if len(hits):
                hit+=1; j=i+1+int(hits[0])
                for h in HORIZONS:
                    if j+h<len(v): fwd[h].append(float(v[j+h]/v[j]-1)-COST)
                recs.append((days_to(v,j,float(v[j])),len(v)-1-j))
                recs_entry.append((days_to(v,j,price),len(v)-1-j))
        conditional[key]={
            "entries_full":tot,"fell_to_minus50_before_breakeven":hit,
            "pct":round(100*hit/tot,1) if tot else None,
            "from_minus50_point_fwd":{f"{h}d":stats(fwd[h]) for h in HORIZONS},
            "from_minus50_breakeven_to_that_price":recov_summary(recs),
            "from_minus50_back_to_original_entry":recov_summary(recs_entry)}

    # NVDA episodes >=30% from running peak, peak>=2016
    nv=yf.download("NVDA",start="2014-01-01",interval="1d",
                   auto_adjust=True,progress=False)
    if isinstance(nv.columns,pd.MultiIndex):
        nv.columns=nv.columns.get_level_values(0)
    nc=nv["Close"].dropna(); nc.index=pd.to_datetime(nc.index).tz_localize(None)
    v=nc.values; dates=nc.index
    episodes=[]; peak_i=0
    i=1
    while i<len(v):
        if v[i]>=v[peak_i]: peak_i=i; i+=1; continue
        # in drawdown; find trough until recovery to peak or new peak
        trough_i=i; j=i
        while j<len(v) and v[j]<v[peak_i]:
            if v[j]<v[trough_i]: trough_i=j
            j+=1
        depth=float(v[trough_i]/v[peak_i]-1)
        if depth<=-0.30 and dates[peak_i]>=pd.Timestamp("2016-01-01"):
            entry72=0.72*v[peak_i]
            # days trough -> first close >=0.72 peak (after trough)
            d72=days_to(v,trough_i,entry72)
            episodes.append({
                "peak_date":str(dates[peak_i].date()),
                "peak_price_adj":round(float(v[peak_i]),2),
                "trough_date":str(dates[trough_i].date()),
                "trough_price_adj":round(float(v[trough_i]),2),
                "depth_pct":round(depth*100,1),
                "days_peak_to_trough_td":int(trough_i-peak_i),
                "recovery_to_prior_peak_date":(str(dates[j].date()) if j<len(v) else None),
                "days_trough_to_prior_peak_td":(int(j-trough_i) if j<len(v) else None),
                "days_peak_to_prior_peak_td":(int(j-peak_i) if j<len(v) else None),
                "days_trough_to_minus28_entry_breakeven_td":d72,
                "open":bool(j>=len(v))})
        if j>=len(v): break
        peak_i=j; i=j+1


    # --- conditional v2 (episode-based): -25/-30 entry reaches -50%
    # before drawdown recovers above -15% (Den's path definition).
    # Plus adverse excursion from entry.
    conditional_episode={}
    adverse={}
    for lv in TIERS:
        mae=[]; fell10=fell20=0; tot=0
        for t,i,date,price in entries[lv]:
            v=closes[t].values; seg=v[i+1:i+253]
            if len(seg)<21: continue
            tot+=1; worst=float(seg.min()/price-1); mae.append(worst)
            fell10+= worst<=-0.10; fell20+= worst<=-0.20
        adverse[f"{int(lv*100)}pct"]={"n_eligible":tot,
            "median_worst_252d_pct":round(float(np.median(mae))*100,1) if mae else None,
            "pct_fell_another_10pct":round(100*fell10/tot,1) if tot else None,
            "pct_fell_another_20pct":round(100*fell20/tot,1) if tot else None}
    for lv in (0.25,0.30):
        tot=hit=0; fwd={h:[] for h in HORIZONS}; rec_entry=[]; days_to50=[]
        for t,i,date,price in entries[lv]:
            c=closes[t]; v=c.values
            roll=c.rolling(WINDOW,min_periods=WINDOW).max()
            dd=(c/roll-1.0).values
            tot+=1; j=None
            for k in range(i+1,len(v)):
                if dd[k]<=-0.50: j=k; break
                if dd[k]>-0.15: break
            if j is not None:
                hit+=1; days_to50.append(j-i)
                for h in HORIZONS:
                    if j+h<len(v): fwd[h].append(float(v[j+h]/v[j]-1)-COST)
                rec_entry.append((days_to(v,j,price),len(v)-1-j))
        conditional_episode[f"from_{int(lv*100)}pct"]={
            "entries_full":tot,"reached_minus50_before_recovering_above_minus15":hit,
            "pct":round(100*hit/tot,1) if tot else None,
            "median_days_entry_to_minus50":float(np.median(days_to50)) if days_to50 else None,
            "from_minus50_fwd":{f"{h}d":stats(fwd[h]) for h in HORIZONS},
            "from_minus50_back_to_original_entry":recov_summary(rec_entry)}

    # --- Mag-7 per ticker (TSLA not in 30-name pool; fetched extra)
    MAG7=["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA"]
    tsla=yf.download("TSLA",period="11y",interval="1d",auto_adjust=True,progress=False)
    if isinstance(tsla.columns,pd.MultiIndex): tsla.columns=tsla.columns.get_level_values(0)
    tc=tsla["Close"].dropna(); tc.index=pd.to_datetime(tc.index).tz_localize(None)
    mag_closes=dict(closes); mag_closes["TSLA"]=tc
    def episodes_for(c):
        v=c.values; dates=c.index; eps=[]; peak_i=0; i=1
        while i<len(v):
            if v[i]>=v[peak_i]: peak_i=i; i+=1; continue
            trough_i=i; j=i
            while j<len(v) and v[j]<v[peak_i]:
                if v[j]<v[trough_i]: trough_i=j
                j+=1
            depth=float(v[trough_i]/v[peak_i]-1)
            if depth<=-0.30 and dates[peak_i]>=pd.Timestamp("2016-01-01"):
                eps.append({"peak_date":str(dates[peak_i].date()),
                    "peak_price_adj":round(float(v[peak_i]),2),
                    "trough_date":str(dates[trough_i].date()),
                    "trough_price_adj":round(float(v[trough_i]),2),
                    "depth_pct":round(depth*100,1),
                    "days_peak_to_trough_td":int(trough_i-peak_i),
                    "days_trough_to_prior_peak_td":(int(j-trough_i) if j<len(v) else None),
                    "days_trough_to_minus28_entry_breakeven_td":days_to(v,trough_i,0.72*v[peak_i]),
                    "open":bool(j>=len(v))})
            if j>=len(v): break
            peak_i=j; i=j+1
        return eps
    mag7={}
    for t in MAG7:
        c=mag_closes[t]; v=c.values
        roll=c.rolling(WINDOW,min_periods=WINDOW).max()
        dd=(c/roll-1.0).values
        mag7[t]={"tiers":{},"episodes_ge30pct":episodes_for(c)}
        for lv in (0.20,0.25,0.30,0.40,0.50):
            idx=[i for i in range(1,len(v)) if not np.isnan(dd[i]) and not np.isnan(dd[i-1]) and dd[i-1]>-lv and dd[i]<=-lv]
            tier={"entries_full":len(idx),
                  "entries_oos":sum(1 for i in idx if c.index[i]>=SPLIT),
                  "fwd_full":{},"fwd_oos":{},"recovery":{}}
            for h in HORIZONS:
                tier["fwd_full"][f"{h}d"]=stats([float(v[i+h]/v[i]-1)-COST for i in idx if i+h<len(v)])
                tier["fwd_oos"][f"{h}d"]=stats([float(v[i+h]/v[i]-1)-COST for i in idx if i+h<len(v) and c.index[i]>=SPLIT])
            for label,mult in (("breakeven",1.0),("plus10pct",1.10),("plus25pct",1.25)):
                tier["recovery"][label]=recov_summary([(days_to(v,i,float(v[i])*mult),len(v)-1-i) for i in idx])
            mag7[t]["tiers"][f"{int(lv*100)}pct"]=tier

    den={"entry":175.10,"ref_close_2026_12_15":119.22,
         "pct_below_entry":round((119.22/175.10-1)*100,2),
         "pct_gain_needed_breakeven":round((175.10/119.22-1)*100,2)}

    out={"suite":"deep-dip","date":"2026-12-16","last_bar":str(last_date.date()),
         "spec":"First close <=-X% trailing 252d closing high, buy crossing close, 5bps, 30 names, yfinance adj. OOS>=2022 headline.",
         "tiers":results,"recovery":recovery,"conditional":conditional,
         "nvda_episodes_ge30pct":episodes,"conditional_episode":conditional_episode,"adverse_excursion_252d":adverse,"mag7":mag7,"den_position_math":den,
         "caveats":[
          "Hindsight universe: today's 30 leaders; deep-dip survivors overrepresented, returns/recovery flattered.",
          "Pooled, entries cluster in crashes (2022, 2025-26); effective independence << n, esp. -40/-50%.",
          "Median is a distribution center, not a promise; censored entries had not recovered by data end.",
          "252d trailing-high basis: in long bear markets the high rolls off, so -50% vs trailing high != -50% vs all-time peak.",
          "NVDA episode prices dividend/split-adjusted; current raw high $243.37 (Oct 6 2026) differs slightly."]}
    path=os.path.join(HERE,"deep-dip-2026-12-16.json")
    json.dump(out,open(path,"w"),indent=2)
    print("wrote",path)
    for lv in TIERS:
        k=f"{int(lv*100)}pct"
        print(f"\n-{k} entries full={results[k]['entry_counts']['full']} oos={results[k]['entry_counts']['oos']}")
        for h in HORIZONS:
            e=results[k][f"{h}d_oos"]; s,r=e["signal"],e["random"]
            print(f" {h:>3}d OOS n={s['n']:>4} med={s['median_pct']} rnd={r['median_pct']} P={e['confidence_P']} {e['verdict']}")
        b=recovery[k]["breakeven"]
        print(f" recovery BE full n={b['n']} median={b.get('median_days')}d p25={b.get('p25_days')} p75={b.get('p75_days')} censored={b['censored_never_by_data_end']} within63/126/252={b.get('pct_recovered_within_63d_of_eligible')}/{b.get('pct_recovered_within_126d_of_eligible')}/{b.get('pct_recovered_within_252d_of_eligible')}%")
    print("\nconditional",json.dumps(conditional,indent=1)[:2000])
    print("\nNVDA episodes")
    for e in episodes: print(e)
    print("\nDen",den)

if __name__=="__main__" and "--chart" not in __import__("sys").argv:
    main()


# --- Chart/log/beta-alpha (backtest skill layout, Den Dec 16 2026) ---
# Run: python3 test.py --chart  -> img/chart.webp + prints beta/alpha/CAGR
# Strategy line: equal-weight portfolio of open signal positions (fully
# invested when >=1 position open, cash 0% otherwise), entry at signal
# close, held HOLD trading days, 5bps cost per entry. Buy-and-hold line:
# equal-weight universe, daily rebalanced. S&P 500 line: VOO.
CHART_CONFIG = {'kind': 'dip', 'level': 0.3, 'hold': 126, 'tickers': ['NVDA', 'MSFT', 'AAPL', 'AVGO', 'GOOGL', 'META', 'AMZN', 'NFLX', 'JPM', 'BAC', 'GS', 'UNH', 'JNJ', 'LLY', 'CAT', 'HON', 'GE', 'HD', 'WMT', 'PG', 'PEP', 'XOM', 'CVX', 'LIN', 'NEE', 'AMGN', 'CRM', 'ORCL', 'ADBE', 'COST'], 'start': '2015-01-01', 'chart_start': '2016-01-01', 'strategy_label': 'Strategy: buy -30% dip, hold 126d', 'bh_label': 'Buy-and-hold: 30-name universe equal-weight', 'title': 'Deep-dip: -30% tier vs buy-and-hold vs S&P 500'}

def _chart_entries(closes):
    """Return list of (ticker, entry_index) for the chart strategy."""
    kind = CHART_CONFIG["kind"]
    entries = []
    if kind in ("dip", "dip_credit"):
        lv = CHART_CONFIG["level"]
        ratio_chg = None
        if kind == "dip_credit":
            import yfinance as _yf
            _d = _yf.download(["HYG", "LQD"], period="12y", interval="1d",
                              auto_adjust=True, progress=False,
                              group_by="ticker")
            _h = _d[("HYG", "Close")].dropna()
            _l = _d[("LQD", "Close")].dropna()
            _h.index = pd.to_datetime(_h.index).tz_localize(None)
            _l.index = pd.to_datetime(_l.index).tz_localize(None)
            _r = (_h / _l).dropna()
            ratio_chg = _r / _r.shift(21) - 1
        for t, close in closes.items():
            dd = close / close.rolling(252, min_periods=252).max() - 1.0
            for i in range(1, len(close)):
                if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                    continue
                if dd.iloc[i - 1] > -lv and dd.iloc[i] <= -lv:
                    if ratio_chg is not None:
                        chg = ratio_chg.asof(close.index[i])
                        if pd.isna(chg) or chg >= 0:
                            continue
                    entries.append((t, i))
    elif kind == "weinstein_base":
        for t, close in closes.items():
            w = weekly_frame(close)
            wc = w["Close"].to_numpy(dtype=float)
            wma = w["MA30"].to_numpy(dtype=float)
            wslope = w["slope"].to_numpy(dtype=float)
            for k in range(1, len(w)):
                if w.index[k] < SIGNAL_START:
                    continue
                if wc[k] > wma[k] and wc[k - 1] < wma[k - 1] \
                        and wslope[k] > -FLAT_BAND:
                    streak, j = 0, k - 1
                    while j >= 0 and wc[j] < wma[j]:
                        streak += 1
                        j -= 1
                    if streak >= 4:
                        ex = int(close.index.searchsorted(
                            w.index[k], side="right"))
                        if ex < len(close):
                            entries.append((t, ex))
    elif kind == "insider_officer":
        ciks = issuer_ciks()
        df = load_form4(ciks)
        signals = find_officer_buys(df)
        for t, close in closes.items():
            for sd in signals.get(t, []):
                i = int(close.index.searchsorted(sd, side="right"))
                if i < len(close):
                    entries.append((t, i))
    return entries

def _equity_from_entries(closes, entries, hold, index):
    """Daily strategy returns on `index` from equal-weight open positions."""
    pos = pd.Series(0.0, index=index)
    cnt = pd.Series(0.0, index=index)
    for t, i in entries:
        close = closes[t]
        rets = close.pct_change()
        for j in range(i + 1, min(i + hold + 1, len(close))):
            d = close.index[j]
            if d in pos.index:
                pos[d] += float(rets.iloc[j]) - (0.0005 if j == i + 1 else 0.0)
                cnt[d] += 1
    strat = (pos / cnt.replace(0, np.nan)).fillna(0.0)
    return strat

def _cagr(curve):
    yrs = (curve.index[-1] - curve.index[0]).days / 365.25
    return float(curve.iloc[-1] ** (1 / yrs) - 1) if yrs > 0 else float("nan")

def _beta_alpha(strat_ret, bench_ret, mask):
    s, b = strat_ret[mask], bench_ret[mask]
    df = pd.concat([s, b], axis=1).dropna()
    if len(df) < 30 or df.iloc[:, 1].var() == 0:
        return float("nan"), float("nan"), len(df)
    beta = float(df.cov().iloc[0, 1] / df.iloc[:, 1].var())
    alpha_d = float(df.iloc[:, 0].mean() - beta * df.iloc[:, 1].mean())
    return beta, alpha_d * 252, len(df)

def make_chart():
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import yfinance as _yf
    cfg = CHART_CONFIG
    tickers = cfg["tickers"]
    data = _yf.download(tickers + ["VOO"], start=cfg["start"],
                        interval="1d", auto_adjust=True, progress=False,
                        group_by="ticker")
    closes = {}
    for t in tickers:
        try:
            c = data[(t, "Close")].dropna()
        except KeyError:
            continue
        c.index = pd.to_datetime(c.index).tz_localize(None)
        if len(c) > 300:
            closes[t] = c
    voo = data[("VOO", "Close")].dropna()
    voo.index = pd.to_datetime(voo.index).tz_localize(None)
    entries = _chart_entries(closes)
    start = pd.Timestamp(cfg["chart_start"])
    index = voo.index[voo.index >= start]
    strat_ret = _equity_from_entries(closes, entries, cfg["hold"], index)
    uni_ret = pd.concat([c.pct_change() for c in closes.values()],
                        axis=1).reindex(index).mean(axis=1).fillna(0.0)
    voo_ret = voo.pct_change().reindex(index).fillna(0.0)
    curves = {
        cfg["strategy_label"]: (1 + strat_ret).cumprod(),
        cfg["bh_label"]: (1 + uni_ret).cumprod(),
        "S&P 500 (VOO)": (1 + voo_ret).cumprod(),
    }
    split = pd.Timestamp("2022-01-01")
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for label, curve in curves.items():
        ax.plot(curve.index, curve.values,
                label=f"{label}  CAGR {_cagr(curve):+.1%}")
    ax.axvline(split, color="gray", linestyle="--", linewidth=1)
    ax.text(split, ax.get_ylim()[1], " OOS →", va="top", fontsize=9)
    ax.set_yscale("log")
    ax.set_title(cfg["title"])
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="upper left")
    _bf, _af, _ = _beta_alpha(strat_ret, voo_ret, index >= index[0])
    _bo, _ao, _ = _beta_alpha(strat_ret, voo_ret, index >= split)
    ax.text(0.98, 0.04,
            f"Beta vs S&P 500 (VOO): full {_bf:.2f}, OOS {_bo:.2f}\n"
            f"Alpha (ann., rf=0): full {_af:+.1%}, OOS {_ao:+.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
            bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
    fig.tight_layout()
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "img"), exist_ok=True)
    out = os.path.join(here, "img", "chart.webp")
    fig.savefig(out, format="webp", dpi=130)
    plt.close(fig)
    n_oos = sum(1 for t, i in entries if closes[t].index[i] >= split)
    print(f"chart: {out}")
    print(f"entries total={len(entries)} oos={n_oos} hold={cfg['hold']}d")
    for label, curve in curves.items():
        oos_curve = curve[curve.index >= split]
        oos_curve = oos_curve / oos_curve.iloc[0]
        print(f"{label}: CAGR full {_cagr(curve):+.2%} "
              f"OOS {_cagr(oos_curve):+.2%} final ${curve.iloc[-1]:.2f}")
    for name, mask in (("full", index >= index[0]), ("OOS", index >= split)):
        beta, alpha, n = _beta_alpha(strat_ret, voo_ret, mask)
        print(f"beta/alpha vs VOO ({name}, daily, rf=0, n={n}): "
              f"beta {beta:.3f} alpha {alpha:+.2%}/yr")

if __name__ == "__main__" and "--chart" in __import__("sys").argv:
    make_chart()
