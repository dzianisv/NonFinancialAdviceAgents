import json, os, pickle, sys
import numpy as np, pandas as pd
import yfinance as yf
POOL30=["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX","JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
G2010=("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL C MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
BANKS=("JPM BAC C WFC GS MS USB PNC TFC COF AXP SCHW BK STT FITB KEY RF MTB CFG HBAN ZION CMA WAL SIVB FRC SBNY LEH WB BSC").split()
TECH=("MSFT AAPL GOOGL AMZN META NVDA AVGO ORCL CRM ADBE CSCO INTC IBM QCOM TXN AMAT NFLX").split()
EXTRA=["SPY","VOO","HYG","LQD","^VIX"]
ALL=sorted(set(POOL30+G2010+BANKS+TECH+EXTRA))
CACHE="/tmp/dipaudit/prices.pkl"
if os.path.exists(CACHE):
    CLOSE,OPEN=pickle.load(open(CACHE,'rb'))
else:
    data=yf.download(ALL,start="2005-01-01",end="2026-12-19",interval="1d",auto_adjust=True,progress=False,group_by="ticker",threads=True)
    CLOSE={};OPEN={}
    for t in ALL:
        try:
            c=data[(t,"Close")].dropna(); o=data[(t,"Open")].dropna()
        except Exception as e:
            print("missing",t,e); continue
        c.index=pd.to_datetime(c.index).tz_localize(None); o.index=pd.to_datetime(o.index).tz_localize(None)
        if len(c)>50: CLOSE[t]=c; OPEN[t]=o
        print(t,len(c), c.index.min() if len(c) else None, c.index.max() if len(c) else None)
    pickle.dump((CLOSE,OPEN),open(CACHE,'wb'))
print("tickers ok",sorted(CLOSE))
print("missing",[t for t in ALL if t not in CLOSE])
for t in ["SIVB","FRC","SBNY","LEH","WB","BSC","HYG","LQD","SPY","META"]:
    if t in CLOSE: print(t,CLOSE[t].index.min(),CLOSE[t].index.max(),len(CLOSE[t]))
SPLIT=pd.Timestamp("2022-01-01"); COST=0.0005
ratio=(CLOSE["HYG"]/CLOSE["LQD"]).dropna()
RCHG={w: ratio/ratio.shift(w)-1 for w in (5,10,21,42,63)}
SPY=CLOSE["SPY"]; SPY21=SPY/SPY.shift(21)-1; HYG21=CLOSE["HYG"]/CLOSE["HYG"].shift(21)-1
VIX=CLOSE["^VIX"]
def asof(s,d):
    v=s.asof(d); return float(v) if pd.notna(v) else np.nan

def entries(univ, level=0.20, end="2026-12-16", start_data=None, rearm=None, cooldown=0):
    end=pd.Timestamp(end); rows=[]
    for t in univ:
        if t not in CLOSE: continue
        c=CLOSE[t]; c=c[c.index<=end]
        if start_data: c=c[c.index>=pd.Timestamp(start_data)]
        dd=c/c.rolling(252,min_periods=252).max()-1
        o=OPEN[t].reindex(c.index)
        armed=True; last=-10**9
        for i in range(1,len(c)):
            if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i-1]): continue
            if rearm is not None and dd.iloc[i]>-rearm: armed=True
            if not (dd.iloc[i-1]>-level and dd.iloc[i]<=-level): continue
            if rearm is not None and not armed: continue
            if i-last<cooldown: continue
            armed=False; last=i
            d=c.index[i]; r=dict(ticker=t,date=d,i=i,dd=float(dd.iloc[i]),
                chg21=asof(RCHG[21],d), spy21=asof(SPY21,d), hyg21=asof(HYG21,d), vix=asof(VIX,d),
                own21=float(c.iloc[i]/c.iloc[i-21]-1) if i>=21 else np.nan,
                spy_dd=np.nan)
            for w in (5,10,42,63): r[f"chg{w}"]=asof(RCHG[w],d)
            # SPY position
            si=int(SPY.index.searchsorted(d,side='right'))-1
            r['spy_i']=si
            for h in (21,42,63,126,252):
                r[f"r{h}"]=float(c.iloc[i+h]/c.iloc[i]-1)-COST if i+h<len(c) else np.nan
                r[f"rn{h}"]=float(c.iloc[i+1+h]/c.iloc[i+1]-1)-COST if i+1+h<len(c) else np.nan  # next close
                r[f"ro{h}"]=float(c.iloc[i+h]/o.iloc[i+1]-1)-COST if i+h<len(c) and i+1<len(c) and pd.notna(o.iloc[i+1]) else np.nan
                r[f"spy{h}"]=float(SPY.iloc[si+h]/SPY.iloc[si]-1) if 0<=si and si+h<len(SPY) and SPY.index[si+h]<=end+pd.Timedelta(days=4) else np.nan
                if pd.isna(r[f"r{h}"]): r[f"spy{h}"]=np.nan
            r['mae126']=float(c.iloc[i:i+127].min()/c.iloc[i]-1) if i+126<len(c) else np.nan
            r['mae63']=float(c.iloc[i:i+64].min()/c.iloc[i]-1) if i+63<len(c) else np.nan
            rows.append(r)
    df=pd.DataFrame(rows)
    if len(df): df=df.dropna(subset=['chg21']).reset_index(drop=True)
    if len(df): df['wide']=df.chg21<0; df['month']=df.date.dt.to_period('M').astype(str); df['year']=df.date.dt.year
    return df

def S(df,col='r63'):
    x=df[col].dropna()
    if len(x)==0: return dict(n=0)
    return dict(n=int(len(x)),med=round(float(x.median()*100),2),mean=round(float(x.mean()*100),2),
      p10=round(float(x.quantile(.1)*100),2),p25=round(float(x.quantile(.25)*100),2),
      uw=round(float((x<0).mean()*100),1),worst=round(float(x.min()*100),1))
def line(label,df,cols=('r63','r126','r252')):
    print(label, " | ".join(f"{c} n={S(df,c).get('n')} med={S(df,c).get('med')} mean={S(df,c).get('mean')} p10={S(df,c).get('p10')} uw={S(df,c).get('uw')}%" for c in cols))
def random_med(univ,h,lo,hi,end="2026-12-16",start_data=None):
    vals=[]
    for t in univ:
        if t not in CLOSE: continue
        c=CLOSE[t]; c=c[c.index<=pd.Timestamp(end)]
        if start_data: c=c[c.index>=pd.Timestamp(start_data)]
        r=(c.shift(-h)/c-1-COST); vals.append(r[(r.index>=pd.Timestamp(lo))&(r.index<pd.Timestamp(hi))].dropna().values)
    v=np.concatenate(vals); return dict(n=len(v),med=round(float(np.median(v)*100),2),mean=round(float(np.mean(v)*100),2),p10=round(float(np.quantile(v,.1)*100),2))

out={}
print("\n=== EXACT REPRODUCTION (data cut 2026-12-16, full history for 252d; OOS unaffected by start) ===")
E=entries(POOL30)
E.to_pickle("/tmp/dipaudit/pool30.pkl")
for per,df in [("OOS",E[E.date>=SPLIT]),("IS2015-21",E[(E.date<SPLIT)&(E.date>="2015-12-01")]),("ISfull",E[E.date<SPLIT])]:
    for lab,d in [("base",df),("wide",df[df.wide]),("narr",df[~df.wide])]: line(f"{per} {lab}",d,('r21','r42','r63','r126','r252'))
print("random OOS",{h:random_med(POOL30,h,"2022-01-01","2027-01-01") for h in (63,126,252)})
print("random ISfull",{h:random_med(POOL30,h,"2006-01-01","2022-01-01") for h in (63,126,252)})
# exact original IS: data start 12y before 2026-12-16 approx
for sd in ("2014-12-16","2014-12-17","2014-12-15"):
    e=entries(POOL30,start_data=sd); d=e[e.date<SPLIT]
    print("orig-start",sd,"IS base63",S(d),"wide",S(d[d.wide]),"first entry",e.date.min())
# live refetch to Dec18?
print("last bars", {t:str(CLOSE[t].index.max().date()) for t in ('SPY','MSFT','HYG')})
E18=entries(POOL30,end="2026-12-18"); d=E18[(E18.date>=SPLIT)&E18.wide]; print("through Dec18 wide OOS63",S(d))

print("\n=== EXECUTION: same close vs next open/close (wide OOS) ===")
W=E[(E.date>=SPLIT)&E.wide]
for h in (63,126): print(h,"same",S(W,f'r{h}'),"nextopen",S(W,f'ro{h}'),"nextclose",S(W,f'rn{h}'))
print("chg21 known same close; using prior-day chg21 label would flip how many?")
# prior trading day ratio chg
prev=[]
for _,r in E.iterrows():
    s=RCHG[21]; pos=int(s.index.searchsorted(r.date,side='left'))-1; prev.append(float(s.iloc[pos]) if pos>=0 else np.nan)
E['chg21_prev']=prev
o=E[E.date>=SPLIT]; print("OOS flips",int(((o.chg21<0)!=(o.chg21_prev<0)).sum()),"of",len(o))
line("OOS wide by PREV day",o[o.chg21_prev<0]); line("OOS wide-prev, nextclose",o[o.chg21_prev<0],('rn63','rn126'))

print("\n=== CLUSTERING OOS wide (63d complete) ===")
W63=W.dropna(subset=['r63'])
print("n",len(W63),"months",W63.month.nunique(),"dates",W63.date.nunique(),"tickers",W63.ticker.nunique())
print(W63.groupby('month').agg(n=('r63','size'),med=('r63',lambda x:round(x.median()*100,1)),tickers=('ticker',lambda x:','.join(sorted(set(x))))).to_string())
print("\nby year base/wide/narr")
for y in range(2007,2027):
    d=E[E.year==y]
    if len(d.dropna(subset=['r63']))==0: continue
    print(y,"base",S(d),"wide",S(d[d.wide]),"narr",S(d[~d.wide]),"wide126",S(d[d.wide],'r126'))
# repeat crossings
print("\nrepeat crossings same ticker (base OOS):")
o2=E[E.date>=SPLIT].sort_values(['ticker','date'])
gaps=[]
for t,d in o2.groupby('ticker'): gaps+=list(np.diff(d.i.values))
gaps=np.array(gaps); print("gaps td: <=5",int((gaps<=5).sum()),"<=21",int((gaps<=21).sum()),"<=63",int((gaps<=63).sum()),"of",len(gaps),"median gap",float(np.median(gaps)) if len(gaps) else None)
print("entries per ticker OOS",o2.ticker.value_counts().to_dict())

print("\n=== DEDUP: cooldown / re-arm ===")
for lab,kw in [("raw",{}),("cooldown63td",dict(cooldown=63)),("cooldown126td",dict(cooldown=126)),("rearm -10%",dict(rearm=0.10)),("rearm -5%",dict(rearm=0.05))]:
    e=entries(POOL30,**kw)
    for per,df in [("OOS",e[e.date>=SPLIT]),("pre2022",e[e.date<SPLIT]),("2007-09",e[e.year<=2009])]:
        line(f"{lab} {per} base",df,('r63','r126','r252')); line(f"{lab} {per} WIDE",df[df.wide],('r63','r126','r252')); line(f"{lab} {per} narr",df[~df.wide],('r63','r126'))

print("\n=== SAME-DATE SPY EXCESS ===")
for per,df in [("OOS",E[E.date>=SPLIT]),("pre2022",E[E.date<SPLIT]),("2007-09",E[E.year<=2009]),("2020",E[E.year==2020])]:
    for lab,d in [("wide",df[df.wide]),("narr",df[~df.wide]),("base",df)]:
        for h in (63,126,252):
            x=d.dropna(subset=[f'r{h}',f'spy{h}'])
            if len(x): print(per,lab,h,"n",len(x),"stock med/mean",round(x[f'r{h}'].median()*100,2),round(x[f'r{h}'].mean()*100,2),"SPY same dates med/mean",round(x[f'spy{h}'].median()*100,2),round(x[f'spy{h}'].mean()*100,2),"excess med/mean",round((x[f'r{h}']-x[f'spy{h}']).median()*100,2),round((x[f'r{h}']-x[f'spy{h}']).mean()*100,2),"beatSPY%",round(float((x[f'r{h}']>x[f'spy{h}']).mean()*100),1))

print("\n=== CLUSTER BOOTSTRAP (months) vs iid ===")
rng=np.random.default_rng(7)
def cluster_boot(df,col='r63',B=4000,unit='month'):
    d=df.dropna(subset=[col]); groups=[g[col].values for _,g in d.groupby(unit)]
    meds=np.empty(B); means=np.empty(B)
    for b in range(B):
        idx=rng.integers(0,len(groups),len(groups)); x=np.concatenate([groups[i] for i in idx]); meds[b]=np.median(x); means[b]=np.mean(x)
    # iid
    x=d[col].values; im=np.array([np.mean(rng.choice(x,len(x))) for _ in range(2000)])
    return dict(n=len(d),clusters=len(groups),med=round(float(np.median(x)*100),2),
      med_CI=[round(float(np.quantile(meds,q)*100),2) for q in (.025,.5,.975)],
      P_med_gt0=round(float((meds>0).mean()),4),P_med_gt_random361=round(float((meds>0.0361).mean()),4),
      mean=round(float(np.mean(x)*100),2),mean_CI=[round(float(np.quantile(means,q)*100),2) for q in (.025,.975)],
      P_mean_gt0=round(float((means>0).mean()),4),
      SE_cluster_pp=round(float(means.std()*100),2),SE_iid_pp=round(float(im.std()*100),2),
      eff_n=round(float(len(x)*(im.std()/means.std())**2),1) if means.std() else None)
for col in ('r63','r126','r252'): print("wide OOS",col,cluster_boot(W,col))
W2=W.copy(); W2['ex63']=W2.r63-W2.spy63; W2['ex126']=W2.r126-W2.spy126; W2['quarter']=W2.date.dt.to_period('Q').astype(str)
for col in ('ex63','ex126'): print("wide OOS excess",col,cluster_boot(W2,col))
print("quarter clusters r63",cluster_boot(W2,'r63',unit='quarter'))
print("quarter excess63",cluster_boot(W2,'ex63',unit='quarter'))
# joint diff wide-narr by month
def diff_boot(df,col='r63',B=4000,unit='month'):
    d=df.dropna(subset=[col]); gs=[(g[g.wide][col].values,g[~g.wide][col].values) for _,g in d.groupby(unit)]; dm=np.empty(B); dmean=np.empty(B)
    for b in range(B):
        idx=rng.integers(0,len(gs),len(gs))
        a=np.concatenate([gs[i][0] for i in idx if len(gs[i][0])]); c=np.concatenate([gs[i][1] for i in idx if len(gs[i][1])])
        dm[b]=np.median(a)-np.median(c); dmean[b]=a.mean()-c.mean()
    return dict(clusters=len(gs),med_diff_pp=round(float((d[d.wide][col].median()-d[~d.wide][col].median())*100),2),
      CI=[round(float(np.quantile(dm,q)*100),2) for q in (.025,.975)],P_diff_gt0=round(float((dm>0).mean()),4),
      mean_diff=round(float((d[d.wide][col].mean()-d[~d.wide][col].mean())*100),2),
      meanCI=[round(float(np.quantile(dmean,q)*100),2) for q in (.025,.975)],P_mean_gt0=round(float((dmean>0).mean()),4))
o=E[E.date>=SPLIT].copy(); o['quarter']=o.date.dt.to_period('Q').astype(str); o['ex63']=o.r63-o.spy63; o['ex126']=o.r126-o.spy126
for col in ('r63','r126','ex63','ex126'): print("OOS wide-narr month",col,diff_boot(o,col))
for col in ('r63','ex63'): print("OOS wide-narr QUARTER",col,diff_boot(o,col,unit='quarter'))
pre=E[E.date<SPLIT].copy(); pre['ex63']=pre.r63-pre.spy63
for col in ('r63','ex63'): print("pre2022 wide-narr month",col,diff_boot(pre,col))
allE=E.copy(); allE['ex63']=allE.r63-allE.spy63
print("ALL wide-narr",diff_boot(allE,'r63'),diff_boot(allE,'ex63'))
# iid permutation-ish P diff for contrast (resample entries)
print("iid wide r63 boot eff check done above")

print("\n=== PLACEBO GATES (base entries) ===")
gates={
 "credit wide (HYG/LQD21<0)": lambda d:d.chg21<0,
 "SPY21<0": lambda d:d.spy21<0,
 "SPY21<-3%": lambda d:d.spy21<-0.03,
 "SPY21<-5%": lambda d:d.spy21<-0.05,
 "HYG21<0": lambda d:d.hyg21<0,
 "VIX>25": lambda d:d.vix>25,
 "VIX>30": lambda d:d.vix>30,
 "own21<-5%": lambda d:d.own21<-0.05,
 "credit strong <-1%": lambda d:d.chg21<-0.01,
 "wide AND SPY21>=0": lambda d:(d.chg21<0)&(d.spy21>=0),
 "wide AND SPY21<0": lambda d:(d.chg21<0)&(d.spy21<0),
 "SPY21<0 AND narr": lambda d:(d.chg21>=0)&(d.spy21<0),
}
for per,df in [("OOS",E[E.date>=SPLIT]),("pre2022",E[E.date<SPLIT]),("2010-21",E[(E.date>='2010-01-01')&(E.date<SPLIT)])]:
    print("--",per,"base",S(df),S(df,'r126'))
    for lab,f in gates.items():
        d=df[f(df)]; x=d.dropna(subset=['r63','spy63'])
        print(f" {lab}: 63d {S(d)} 126d med={S(d,'r126').get('med')} excess63 med={round(float((x.r63-x.spy63).median()*100),2) if len(x) else None} mean={round(float((x.r63-x.spy63).mean()*100),2) if len(x) else None}")
print("corr chg21 vs spy21 at entries OOS",round(float(E[E.date>=SPLIT][['chg21','spy21']].corr().iloc[0,1]),3),
      "pre",round(float(E[E.date<SPLIT][['chg21','spy21']].corr().iloc[0,1]),3),
      "daily",round(float(pd.concat([RCHG[21],SPY21],axis=1).dropna().corr().iloc[0,1]),3))

print("\n=== PLATEAU ===")
for w in (5,10,21,42,63):
    col='chg21' if w==21 else f'chg{w}'
    for per,df in [("OOS",E[E.date>=SPLIT]),("pre",E[E.date<SPLIT])]:
        print(f"ratio {w}d<0 {per} wide63",S(df[df[col]<0]),"126med",S(df[df[col]<0],'r126').get('med'),"narr63med",S(df[df[col]>=0]).get('med'))
for lv in (0.15,0.18,0.20,0.22,0.25,0.30):
    e=entries(POOL30,level=lv)
    for per,df in [("OOS",e[e.date>=SPLIT]),("pre",e[e.date<SPLIT])]:
        print(f"level -{int(lv*100)}% {per} base63",S(df),"wide63",S(df[df.wide]),"narr med",S(df[~df.wide]).get('med'),"wide126med",S(df[df.wide],'r126').get('med'))

print("\n=== UNIVERSES ===")
for name,univ in [("POOL30",POOL30),("G2010",G2010),("BANKS",BANKS),("TECH",TECH)]:
    e=entries(univ); e.to_pickle(f"/tmp/dipaudit/{name}.pkl")
    print(f"\n{name} avail={[t for t in univ if t in CLOSE]} missing={[t for t in univ if t not in CLOSE]}")
    for per,df in [("OOS22+",e[e.date>=SPLIT]),("2010-21",e[(e.date>='2010-01-01')&(e.date<SPLIT)]),("2007-09",e[e.year<=2009]),("2020",e[e.year==2020]),("2023",e[e.year==2023]),("ALL",e)]:
        if len(df)==0: continue
        line(f"{name} {per} base",df); line(f"{name} {per} WIDE",df[df.wide]); line(f"{name} {per} narr",df[~df.wide],('r63','r126'))
        x=df[df.wide].dropna(subset=['r63','spy63'])
        if len(x): print(f"  wide excess63 med {round(float((x.r63-x.spy63).median()*100),2)} mean {round(float((x.r63-x.spy63).mean()*100),2)} mae126 med {round(float(df[df.wide].mae126.median()*100),1) if df[df.wide].mae126.notna().any() else None} p10mae {round(float(df[df.wide].mae126.quantile(.1)*100),1) if df[df.wide].mae126.notna().any() else None}")
    print(name,"random OOS63",random_med(univ,63,"2022-01-01","2027-01-01"),"2010-21",random_med(univ,63,"2010-01-01","2022-01-01"),"2007-09",random_med(univ,63,"2007-01-01","2010-01-01"))
    # dedup rearm
    e2=entries(univ,rearm=0.10)
    for per,df in [("OOS",e2[e2.date>=SPLIT]),("2007-09",e2[e2.year<=2009]),("ALL",e2)]:
        line(f"{name} REARM10 {per} WIDE",df[df.wide]); line(f"{name} REARM10 {per} base",df,('r63','r126'))

print("\n=== BANKS worst widening entries ===")
b=pd.read_pickle("/tmp/dipaudit/BANKS.pkl")
bw=b[b.wide].dropna(subset=['r126']).nsmallest(25,'r126')
print(bw[['ticker','date','dd','chg21','r63','r126','r252','mae126']].to_string(index=False))
print("\nbank entries 2023 Jan-Apr")
print(b[(b.date>='2023-01-01')&(b.date<='2023-06-30')][['ticker','date','wide','chg21','r63','r126','r252']].to_string(index=False))
print("\nJPM all -20 crossings")
print(b[b.ticker=='JPM'][['date','wide','chg21','r63','r126','r252','mae126']].to_string(index=False))
print("\nMSFT crossings")
print(E[E.ticker=='MSFT'][['date','wide','chg21','r63','r126','r252','mae126']].to_string(index=False))
print("\nPOOL30 worst wide OOS 126")
print(W.dropna(subset=['r126']).nsmallest(15,'r126')[['ticker','date','r63','r126','r252','mae126']].to_string(index=False))
print("\nPOOL30 worst wide ALL 252")
print(E[E.wide].dropna(subset=['r252']).nsmallest(15,'r252')[['ticker','date','r63','r126','r252','mae126']].to_string(index=False))

print("\n=== SUBPERIOD OOS ===")
for lab,df in [("2022",E[E.year==2022]),("2023-24",E[E.year.isin([2023,2024])]),("2025-26",E[E.year>=2025]),("2023+",E[E.year>=2023])]:
    line(f"{lab} base",df); line(f"{lab} WIDE",df[df.wide]); line(f"{lab} narr",df[~df.wide],('r63','r126'))
    x=df[df.wide].dropna(subset=['r63','spy63']); print(" wide excess63 med/mean",round(float((x.r63-x.spy63).median()*100),2) if len(x) else None, round(float((x.r63-x.spy63).mean()*100),2) if len(x) else None)
# leave-one-month/quarter out
print("\nleave-one-month-out wide OOS63 median range")
vals=[]
for m in W63.month.unique(): vals.append((m,round(float(W63[W63.month!=m].r63.median()*100),2),int((W63.month==m).sum())))
print(sorted(vals,key=lambda x:x[1]))
print("drop top3 months by n")
top=W63.month.value_counts().head(3).index.tolist(); print(top,S(W63[~W63.month.isin(top)]))
print("costs: 5bps in; +20bps roundtrip shifts medians by -0.20pp mechanically")
# CAGR universe flattery
for name,univ in [("POOL30",POOL30),("G2010",G2010)]:
    rets=pd.concat([CLOSE[t].pct_change() for t in univ if t in CLOSE],axis=1)
    for lo,hi in [("2015-01-01","2026-12-16"),("2022-01-01","2026-12-16"),("2010-01-01","2026-12-16")]:
        r=rets.loc[lo:hi].mean(axis=1).dropna(); yrs=len(r)/252; print(name,lo,"EW CAGR",round(float(((1+r).prod())**(1/yrs)-1)*100,2))
r=SPY.pct_change().loc["2022-01-01":"2026-12-16"].dropna(); print("SPY OOS CAGR",round(float(((1+r).prod())**(252/len(r))-1)*100,2))
# original bootstrap P replication quick? skip - method described
# % widening days
print("widening share of days OOS",round(float((RCHG[21].loc['2022':]<0).mean()*100),1),"pre",round(float((RCHG[21].loc[:'2021']<0).mean()*100),1))
print("chg21 at wide OOS entries median/p25",round(float(W.chg21.median()*100),2),round(float(W.chg21.quantile(.25)*100),2))
E.to_pickle("/tmp/dipaudit/pool30_full.pkl")
