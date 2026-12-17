#!/usr/bin/env python3
"""Story-break selling (ledger H-045): sell a holding when the filing breaks the story?

Hypothesis recorded 2026-12-17 BEFORE the run. Lynch, One Up On Wall Street: sell when the
original story breaks (earnings deteriorate, growth stalls), not on price. The sell audit's
live cases were filed breaks: impairment + revenue decline + guidance cut. True guidance-cut
history is paid data (no free point-in-time consensus/guidance archive), so this tests the
nearest honest filed proxy and labels that gap loudly:

Event (quarter 10-Q or annual 10-K, earliest-filed values per period = as first reported,
SEC EDGAR companyfacts; announcement date = the 8-K item 2.02 earnings release for that
period when one exists after period-end and on/before the periodic filing, else filing date):
  A IMPAIR  impairment charge (goodwill/intangible/long-lived/asset) >= 2% of period revenue
  B DECLINE revenue YoY <= -3% AND operating margin down >= 3pp YoY
  C COLLAPSE operating income down >= 50% YoY (prior > 0) AND revenue down YoY
  Primary = ANY of A/B/C. Episodes deduped >=252 trading days per ticker (first break only).
Action: sell all at the close of the FIRST session after announcement, into VOO, 5bps/leg.
Benchmarks: HOLD the name (buy-and-hold), VOO same window (=sell leg before costs),
random-day same-universe forward return. Horizons 63/126/252d, 252 primary.
Universe: the 100-name Weinstein list (hindsight survivors -- bias AGAINST selling, since
delisted/bankrupt names where selling saved everything are absent; stated, not fixable free).
IS <2022 (purged by horizon), OOS >=2022 headline. Paired bootstrap 10000 on sell-hold.
Verdict (house, adapted to paired sell-vs-hold): PASS if OOS 252d bootstrap P(mean diff>0)
>=0.95 AND median diff >0 AND n>=20; FAIL if P<=0.50 or median diff <0; else INCONCLUSIVE.
Trials: 4 event definitions x 3 horizons = 12 cells, primary declared here; legs descriptive.
No personal amounts. Costs sensitivity: 2x costs change diff by -10bps flat (reported).
"""
import json, os, time, urllib.request
import numpy as np, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.path.expanduser('~/workspace/backtest/.cache/storybreak'); os.makedirs(CACHE,exist_ok=True)
TICKERS=("AAPL MSFT NVDA AVGO GOOGL META AMZN NFLX CRM ORCL ADBE AMD INTC CSCO IBM QCOM TXN AMAT MU ADI LRCX KLAC SNPS CDNS INTU NOW PANW CRWD DIS "
"JPM BAC GS MS WFC C AXP SCHW BLK SPGI CME ICE PGR TRV CB UNH JNJ LLY ABBV MRK PFE AMGN GILD ISRG TMO DHR ABT BMY CVS "
"HD WMT PG PEP COST MCD NKE SBUX LOW TGT TJX BKNG MAR GM F CAT HON GE RTX UNP UPS DE MMM BA LMT XOM CVX COP SLB EOG LIN NEE DUK SO WM CMCSA T VZ MA V PYPL ACN").split()
assert len(TICKERS)==100
COST=.0005; SPLIT=pd.Timestamp('2022-01-01'); HZ=[63,126,252]
UA={'User-Agent':'NonFinancialAdviceAgents research dzianisv@example.com','Accept-Encoding':'gzip'}
def get(url,fn):
    p=os.path.join(CACHE,fn)
    if os.path.exists(p): return json.load(open(p))
    import gzip
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=60) as r:
        raw=r.read(); 
        if r.headers.get('Content-Encoding')=='gzip': raw=gzip.decompress(raw)
    d=json.loads(raw); json.dump(d,open(p,'w')); time.sleep(.12); return d
tick=get('https://www.sec.gov/files/company_tickers.json','tickers.json')
cik={v['ticker']:str(v['cik_str']).zfill(10) for v in tick.values()}
REV=['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax']
IMP=['GoodwillAndIntangibleAssetImpairment','GoodwillImpairmentCharges','AssetImpairmentCharges','ImpairmentOfLongLivedAssetsHeldForUse','ImpairmentOfIntangibleAssetsExcludingGoodwill','TangibleAssetImpairmentCharges']
def series(facts,tags):
    # earliest-filed entry per (end,duration-class); first tag with data per key wins by tag order
    out={}
    for ti,tag in enumerate(tags):
        for e in facts.get(tag,{}).get('units',{}).get('USD',[]):
            if e.get('form') not in ('10-Q','10-K') or 'start' not in e: continue
            dur=(pd.Timestamp(e['end'])-pd.Timestamp(e['start'])).days
            cls='Q' if 60<=dur<=120 else 'Y' if 330<=dur<=400 else None
            if not cls: continue
            k=(e['end'],cls); cur=out.get(k)
            if cur is None or (ti<cur[2]) or (ti==cur[2] and e['filed']<cur[1]):
                # keep earliest filing of preferred tag; but don't let later restatement replace
                if cur is None or ti<cur[2] or e['filed']<cur[1]: out[k]=(e['val'],e['filed'],ti,e['form'])
    return out
def yoy(d,end,cls):
    t=pd.Timestamp(end)-pd.Timedelta(days=365); best=None
    for (e,c),v in d.items():
        if c!=cls: continue
        dd=abs((pd.Timestamp(e)-t).days)
        if dd<=25 and (best is None or dd<best[0]): best=(dd,v)
    return best[1] if best else None
events=[]; coverage={}
for t in TICKERS:
    if t not in cik: coverage[t]='no CIK'; continue
    try: cf=get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik[t]}.json",f"cf_{t}.json")
    except Exception as ex: coverage[t]=f'fetch fail {ex}'; continue
    facts=cf.get('facts',{}).get('us-gaap',{})
    rev,op,imp=series(facts,REV),series(facts,['OperatingIncomeLoss','IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments']),series(facts,IMP)
    # 8-K 2.02 dates
    ek=[]
    try:
        sub=get(f"https://data.sec.gov/submissions/CIK{cik[t]}.json",f"sub_{t}.json")
        files=[sub['filings']['recent']]
        for extra in sub['filings'].get('files',[]):
            if extra['filingTo']>='2010-01-01': files.append(get(f"https://data.sec.gov/submissions/{extra['name']}",extra['name']))
        for f in files:
            for form,dt,items in zip(f['form'],f['filingDate'],f.get('items',['']*len(f['form']))):
                if form=='8-K' and '2.02' in (items or ''): ek.append(dt)
    except Exception: pass
    coverage[t]={'rev_periods':len(rev),'op_periods':len(op),'imp_periods':len(imp),'8k202':len(ek)}
    for (end,cls),(r,filed,_,form) in sorted(rev.items()):
        if filed<'2011-01-01' or r<=0: continue
        pr=yoy(rev,end,cls); o=op.get((end,cls)); po=yoy(op,end,cls) if o else None
        im=imp.get((end,cls)); legs=[]
        if im and abs(im[0])>=.02*r: legs.append('IMPAIR')
        if pr and o and po:
            rg=r/pr[0]-1; mg=o[0]/r-po[0]/pr[0]
            if rg<=-.03 and mg<=-.03: legs.append('DECLINE')
            if po[0]>0 and o[0]<=.5*po[0] and rg<0: legs.append('COLLAPSE')
        else: rg=mg=None
        if not legs: continue
        ann=[d for d in ek if end<d<=filed]
        events.append(dict(ticker=t,end=end,cls=cls,form=form,filed=filed,ann=max(ann) if ann else filed,
            via8k=bool(ann),legs=legs,rev_yoy=None if not pr else round(r/pr[0]-1,4),
            margin_chg=None if mg is None else round(float(mg),4),
            impair_pct_rev=None if not im else round(abs(im[0])/r,4)))
print('raw events',len(events),'via8k',sum(e['via8k'] for e in events))
pxc=os.path.expanduser('~/workspace/backtest/.cache/storybreak_px.pkl')
if os.path.exists(pxc): px=pd.read_pickle(pxc)
else:
    d=yf.download(TICKERS+['VOO'],start='2010-01-01',auto_adjust=True,progress=False)['Close']
    px=d.dropna(subset=['VOO']); px.to_pickle(pxc)
dates=px.index; voo=px.VOO.values
print('prices',dates[0].date(),dates[-1].date(),len(dates))
def episodes(leg=None):
    ev=[e for e in events if leg is None or leg in e['legs']]; out=[]
    for t in TICKERS:
        last=-10**9
        for e in sorted([x for x in ev if x['ticker']==t],key=lambda x:x['ann']):
            i=dates.searchsorted(pd.Timestamp(e['ann'])+pd.Timedelta(days=1))  # first session AFTER ann
            if i>=len(dates) or i-last<252 or pd.isna(px[t].values[i]): continue
            last=i; out.append({**e,'i':int(i),'trade':str(dates[i].date())})
    return out
rng=np.random.default_rng(7)
def score(eps):
    res={}
    for h in HZ:
        rows=[]
        for e in eps:
            i=e['i']
            if i+h>=len(dates): continue
            p=px[e['ticker']].values
            if np.isnan(p[i+h]): continue
            hold=p[i+h]/p[i]; sell=(1-COST)**2*voo[i+h]/voo[i]
            rows.append(dict(ticker=e['ticker'],trade=e['trade'],legs='+'.join(e['legs']),hold=float(hold),sell=float(sell),diff=float(sell-hold),
                             hold_dd=float(np.nanmin(p[i:i+h+1])/p[i]-1)))
        for per,sel in [('IS',lambda r: pd.Timestamp(r['trade'])<SPLIT-pd.Timedelta(days=int(h*1.6))),
                        ('OOS',lambda r: pd.Timestamp(r['trade'])>=SPLIT),('FULL',lambda r: True)]:
            rr=[r for r in rows if sel(r)]
            if len(rr)<3: res[f'{per}_{h}']={'n':len(rr)}; continue
            d=np.array([r['diff'] for r in rr]); hd=np.array([r['hold'] for r in rr]); sl=np.array([r['sell'] for r in rr])
            bs=rng.choice(d,(10000,len(d)),replace=True)
            res[f'{per}_{h}']=dict(n=len(rr),P_sell_beats_hold=float((d>0).mean()),
                bootP_mean=float((bs.mean(1)>0).mean()),bootP_median=float((np.median(bs,1)>0).mean()),
                diff_median=float(np.median(d)),diff_mean=float(d.mean()),
                hold_median=float(np.median(hd)),hold_mean=float(hd.mean()),sell_median=float(np.median(sl)),sell_mean=float(sl.mean()),
                P_hold_underwater=float((hd<1).mean()),P_sell_underwater=float((sl<1).mean()),
                hold_p10=float(np.quantile(hd,.1)),sell_p10=float(np.quantile(sl,.1)),
                median_hold_maxdd=float(np.median([r['hold_dd'] for r in rr])),
                by_year={y:dict(n=int(sum(r['trade'][:4]==y for r in rr)),
                    diff_mean=float(np.mean([r['diff'] for r in rr if r['trade'][:4]==y]))) for y in sorted({r['trade'][:4] for r in rr})} if per=='OOS' else None)
        res[f'rows_{h}']=rows
    return res
# random-day benchmark: all universe name-days forward 252 (sampled grid every 5d)
rand={}
for per,lo,hi in [('IS','2011','2020'),('OOS','2022','2026')]:
    vals=[]
    idx=[i for i,d in enumerate(dates) if lo<=str(d.year)<=hi and i+252<len(dates)][::5]
    for t in TICKERS:
        p=px[t].values; vals += [p[i+252]/p[i] for i in idx if not np.isnan(p[i]) and not np.isnan(p[i+252])]
    rand[per]=dict(n=len(vals),median=float(np.median(vals)),mean=float(np.mean(vals)),P_underwater=float((np.array(vals)<1).mean()))
out={'coverage_missing_op':[t for t,v in coverage.items() if isinstance(v,dict) and v['op_periods']==0],'random252':rand,'cells':{}}
eps_all={}
for name,leg in [('ANY',None),('IMPAIR','IMPAIR'),('DECLINE','DECLINE'),('COLLAPSE','COLLAPSE')]:
    eps=episodes(leg); eps_all[name]=eps; out['cells'][name]=score(eps)
    print(name,'episodes',len(eps))
    for h in HZ:
        for per in ('IS','OOS'):
            c=out['cells'][name][f'{per}_{h}']
            if c['n']>=3: print(f" {per} {h}d n={c['n']} P(sell>hold)={c['P_sell_beats_hold']:.1%} bootPmean={c['bootP_mean']:.3f} diff med {c['diff_median']:+.3f} mean {c['diff_mean']:+.3f} hold med {c['hold_median']:.3f} sell med {c['sell_median']:.3f} uw hold {c['P_hold_underwater']:.0%} sell {c['P_sell_underwater']:.0%}")
# chart: average $1 path, OOS ANY episodes 252d (complete windows) + IS inset data in json
def paths(eps,per,h=252):
    H,S=[],[]
    for e in eps:
        i=e['i']
        if i+h>=len(dates) or (per=='OOS')!=(dates[i]>=SPLIT): continue
        p=px[e['ticker']].values
        if np.isnan(p[i:i+h+1]).any(): continue
        H.append(p[i:i+h+1]/p[i]); S.append((1-COST)**2*voo[i:i+h+1]/voo[i])
    return np.array(H),np.array(S)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,2,figsize=(13,5),sharey=True)
stats={}
for ax,per in zip(axs,['IS','OOS']):
    H,S=paths(eps_all['ANY'],per); stats[per]=len(H)
    for A,c,l in [(H,'#c0392b','Hold broken name'),(S,'#2471a3','Sell next session → VOO')]:
        ax.plot(np.median(A,0),color=c,lw=2,label=f"{l} (median)")
        ax.plot(np.mean(A,0),color=c,lw=1,ls='--',label=f"{l} (mean)")
        ax.fill_between(range(253),np.quantile(A,.25,0),np.quantile(A,.75,0),color=c,alpha=.12)
    ax.axhline(1,color='k',lw=.7); ax.set_title(f"{per} {'<2022' if per=='IS' else '≥2022'}  n={len(H)} episodes"); ax.set_xlabel('trading days after story break'); ax.legend(fontsize=8); ax.grid(alpha=.3)
axs[0].set_ylabel('$1 at break')
fig.suptitle('Filed story break (impairment / revenue+margin decline / op-income collapse): sell vs hold\n100 survivor large-caps, EDGAR as-first-reported, 5bps/leg. Shading=IQR. Beta/alpha n/a: event paths, VOO is the sell leg itself',fontsize=11)
fig.tight_layout(); fig.savefig(f'{HERE}/img/chart.webp',dpi=130); print('chart',stats)
json.dump({'events_ANY':eps_all['ANY'],**out},open(f'{HERE}/results.json','w'),indent=1,default=str)
# independent audit: recompute OOS 252 ANY from rows via pandas
r=pd.DataFrame(out['cells']['ANY']['rows_252']); o=r[r.trade>='2022-01-01']
print('AUDIT OOS252 n',len(o),'diff med',round(o['diff'].median(),4),'mean',round(o['diff'].mean(),4),'P',round((o['diff']>0).mean(),4))
print('random252',rand); print('missing op income:',out['coverage_missing_op'])
print('OOS ANY 252 by_year',out['cells']['ANY']['OOS_252'].get('by_year'))
