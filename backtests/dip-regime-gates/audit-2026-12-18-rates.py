import pickle, numpy as np, pandas as pd, yfinance as yf
E=pd.read_pickle("/tmp/dipaudit/pool30_full.pkl")
CLOSE,OPEN=pickle.load(open("/tmp/dipaudit/prices.pkl",'rb'))
d=yf.download(["TLT","IEF","^TNX","SHY"],start="2005-01-01",end="2026-12-19",auto_adjust=True,progress=False,group_by="ticker")
S={}
for t in ["TLT","IEF","^TNX","SHY"]:
    c=d[(t,"Close")].dropna(); c.index=pd.to_datetime(c.index).tz_localize(None); S[t]=c
for t in ("HYG","LQD","SPY"): S[t]=CLOSE[t]
def add(df):
    for t in ("TLT","IEF","HYG","LQD"):
        s=S[t]/S[t].shift(21)-1; df[t.lower()+"21"]=[float(s.asof(x)) if pd.notna(s.asof(x)) else np.nan for x in df.date]
    s=S["^TNX"]-S["^TNX"].shift(21); df['tnx21']=[float(s.asof(x)) if pd.notna(s.asof(x)) else np.nan for x in df.date]
    return df
E=add(E); E.to_pickle("/tmp/dipaudit/pool30_rates.pkl")
def st(df,c='r63'):
    x=df[c].dropna(); return f"n={len(x)} med={x.median()*100:.2f} mean={x.mean()*100:.2f} p10={x.quantile(.1)*100:.2f} uw={(x<0).mean()*100:.0f}%" if len(x) else "n=0"
gates={"HYG/LQD21<0 (rule)":lambda d:d.chg21<0,"LQD21>0 (IG bonds up)":lambda d:d.lqd21>0,
"TLT21>0 (long Treasuries up)":lambda d:d.tlt21>0,"IEF21>0":lambda d:d.ief21>0,
"10y yield down 21d":lambda d:d.tnx21<0,"10y down >20bp":lambda d:d.tnx21<-0.20,
"HYG21<0":lambda d:d.hyg21<0,"HYG21>LQD? narr":lambda d:d.chg21>=0,
"TLT21<=0 (rates rising)":lambda d:d.tlt21<=0,
"rule AND TLT>0":lambda d:(d.chg21<0)&(d.tlt21>0),"rule AND TLT<=0":lambda d:(d.chg21<0)&(d.tlt21<=0),
"HYG down AND TLT down (true panic?)":lambda d:(d.hyg21<0)&(d.tlt21<0)}
for per,df in [("OOS",E[E.date>='2022-01-01']),("2022",E[E.year==2022]),("pre2022",E[E.date<'2022-01-01']),("2010-21",E[(E.date>='2010-01-01')&(E.date<'2022-01-01')]),("2007-09",E[E.year<=2009])]:
    print("\n",per,"base",st(df),st(df,'r126'))
    for k,f in gates.items():
        x=df[f(df)]; e=x.dropna(subset=['r63','spy63'])
        print(f" {k}: 63 {st(x)} | 126 med={x.r126.median()*100:.2f} | excess63 med={(e.r63-e.spy63).median()*100:.2f} mean={(e.r63-e.spy63).mean()*100:.2f}" if len(e) else k)
    w=df[df.wide]
    print(f" at widening entries: median HYG21 {w.hyg21.median()*100:.2f}% LQD21 {w.lqd21.median()*100:.2f}% TLT21 {w.tlt21.median()*100:.2f}% TNX21 {w.tnx21.median():.2f}pp SPY21 {w.spy21.median()*100:.2f}% VIX {w.vix.median():.1f}; share TLT>0 {(w.tlt21>0).mean()*100:.0f}% HYG<0 {(w.hyg21<0).mean()*100:.0f}%")
    n=df[~df.wide]
    print(f" at narrowing entries: median HYG21 {n.hyg21.median()*100:.2f}% LQD21 {n.lqd21.median()*100:.2f}% TLT21 {n.tlt21.median()*100:.2f}% TNX21 {n.tnx21.median():.2f}pp SPY21 {n.spy21.median()*100:.2f}% VIX {n.vix.median():.1f}")
print("\ndaily corr chg21(HYG/LQD) vs TLT21, TNX21")
r=(S['HYG']/S['LQD']).dropna(); a=r/r.shift(21)-1; b=S['TLT']/S['TLT'].shift(21)-1; c=S['^TNX']-S['^TNX'].shift(21); sp=S['SPY']/S['SPY'].shift(21)-1
df=pd.concat([a,b,c,sp],axis=1,keys=['ratio','tlt','tnx','spy']).dropna()
for per,x in [("all",df),("2022+",df.loc['2022':]),("pre",df.loc[:'2021'])]: print(per,x.corr().round(2).to_string())
# episode clusters gap
for lab,df in [("wide OOS",E[(E.date>='2022-01-01')&E.wide].dropna(subset=['r63'])),("base OOS",E[E.date>='2022-01-01'].dropna(subset=['r63']))]:
    dates=np.array(sorted(df.date.unique()))
    for gap in (30,63,90,126):
        eps=1+int((np.diff(dates).astype('timedelta64[D]').astype(int)>gap).sum()) if len(dates) else 0
        print(lab,f"market episodes gap>{gap}cal days:",eps)
    print(lab,"months",df.month.nunique(),"quarters",df.date.dt.to_period('Q').nunique(),"top5 months share",round(float(df.month.value_counts().head(5).sum()/len(df)*100),1))
# banks rates too
B=add(pd.read_pickle("/tmp/dipaudit/BANKS.pkl"))
for per,df in [("BANKS OOS",B[B.date>='2022-01-01']),("BANKS pre",B[B.date<'2022-01-01'])]:
    print(per,"rule",st(df[df.wide]),"TLT>0",st(df[df.tlt21>0]),"TNXdown",st(df[df.tnx21<0]))
# what governs JPM/MSFT today? last crossings
print("\nlast ratio chg",a.tail(3))
# original IS agreement with full history: IS in suite starts 2015-12
print("\nSuite IS window actually 2015-12-17..2021; 2020 share of wide IS entries")
d0=E[(E.date>='2015-12-17')&(E.date<'2022-01-01')]
print(d0[d0.wide].year.value_counts().sort_index().to_dict(), "total wide",int(d0.wide.sum()))
# drop 2020 from IS
for lab,df in [("IS suite",d0),("IS ex2020",d0[d0.year!=2020]),("2010-19",E[(E.year>=2010)&(E.year<=2019)]),("2010-21 ex2020",E[(E.date>='2010-01-01')&(E.date<'2022-01-01')&(E.year!=2020)])]:
    print(lab,"base",st(df),"wide",st(df[df.wide]),"narr",st(df[~df.wide]),"wide126",st(df[df.wide],'r126'))
    x=df[df.wide].dropna(subset=['r63','spy63']); print("  wide excess63 med/mean",round(float((x.r63-x.spy63).median()*100),2),round(float((x.r63-x.spy63).mean()*100),2))
# walkforward-ish: each era diff
print("\nEra wide-narr 63 med diff (Pool/G2010/Banks/Tech)")
for name in ("POOL30","G2010","BANKS","TECH"):
    e=pd.read_pickle(f"/tmp/dipaudit/{name}.pkl")
    for lab,df in [("07-09",e[e.year<=2009]),("10-15",e[(e.year>=2010)&(e.year<=2015)]),("16-19",e[(e.year>=2016)&(e.year<=2019)]),("2020-21",e[e.year.isin([2020,2021])]),("2022",e[e.year==2022]),("23-24",e[e.year.isin([2023,2024])]),("25-26",e[e.year>=2025])]:
        w,n=df[df.wide].r63.dropna(),df[~df.wide].r63.dropna()
        print(name,lab,f"w n={len(w)} {w.median()*100:.1f} narr n={len(n)} {n.median()*100:.1f} diff {(w.median()-n.median())*100:+.1f}pp")
