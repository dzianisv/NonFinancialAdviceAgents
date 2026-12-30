"""H-108: 31-day COIN park hedge — which parking asset best preserves COIN share count?
Sell COIN at t, park proceeds in hedge asset, rebuy COIN at t+23 trading days (~32 calendar days, wash-safe).
Metric: shares ratio = (hedge growth) / (COIN growth) over the window. 1.00 = same shares back.
Windows: every 5th trading day from COIN listing (2021-04-14) to last full window.
Costs: 5bp per leg x2 applied to hedge strategies. Benchmarks: cash, BTC-only, buy-and-hold COIN (=1.00 line).
Split declared before run: headline = windows starting >= 2024-01-01 (post-spot-ETF regime); full sample also shown.
Data: Yahoo chart API adjclose, fetched 2026-12-19, saved prices.csv beside this file.
"""
import pandas as pd, numpy as np, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
px=pd.read_csv(os.path.join(HERE,'prices.csv'), index_col=0, parse_dates=True)
HOLD=23  # trading days
STEP=5
COST=0.001  # 2 legs x 5bp
MIX_W={'MSTR':0.32,'BTC-USD':0.68}  # beta-matched to COIN 90d beta 1.14: 0.32*1.44+0.68*1.00=1.14
def growth(tkr, i, j):
    s=px[tkr].dropna()
    try:
        a,b=s.iloc[i],s.iloc[j]
    except IndexError:
        return None
    return b/a
coin=px['COIN'].dropna()
idx=coin.index
rows=[]
for k in range(0, len(idx)-HOLD, STEP):
    t0=idx[k]
    cg=growth('COIN',k,k+HOLD)
    if cg is None or cg<=0: continue
    row={'start':t0,'coin_g':cg}
    row['cash']=1.0/cg
    for name,tkr in [('BTC','BTC-USD'),('MSTR','MSTR'),('ETH','ETH-USD'),('MARA','MARA'),('HOOD','HOOD')]:
        g=growth(tkr, *coin_i(coin,px,tkr,k)) if False else None
    # align hedge assets on COIN trading-day grid via date lookup
    for name,tkr in [('BTC','BTC-USD'),('MSTR','MSTR'),('ETH','ETH-USD'),('MARA','MARA'),('HOOD','HOOD')]:
        s=px[tkr]
        try:
            a=s.asof(t0); b=s.asof(idx[k+HOLD])
            row[name]=(b/a)*(1-COST)/cg if a and b else np.nan
        except Exception:
            row[name]=np.nan
    # mix on same dates
    gm=0.0; ok=True
    for tkr,w in MIX_W.items():
        s=px[tkr]; a=s.asof(t0); b=s.asof(idx[k+HOLD])
        if not a or not b: ok=False; break
        gm+=w*(b/a)
    row['MIX32']=gm*(1-COST)/cg if ok else np.nan
    row['cash']=(1.0)/cg
    rows.append(row)
df=pd.DataFrame(rows).set_index('start')
strats=['cash','BTC','MIX32','MSTR','ETH','MARA','HOOD']
def summ(d):
    out={}
    for s in strats:
        x=d[s].dropna()
        out[s]={'n':int(len(x)),'median':round(float(x.median()),3),'mean':round(float(x.mean()),3),
                'p10':round(float(x.quantile(0.10)),3),'p90':round(float(x.quantile(0.90)),3),
                'P_ge_1':round(float((x>=1).mean()),3)}
    return out
res={'all':summ(df),'oos_2024plus':summ(df[df.index>='2024-01-01']),'is_pre2024':summ(df[df.index<'2024-01-01'])}
print(json.dumps(res,indent=1))
df.to_csv(os.path.join(HERE,'windows.csv'))
json.dump(res, open(os.path.join(HERE,'results.json'),'w'), indent=1)
