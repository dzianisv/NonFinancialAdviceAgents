"""Independent audit for H-110: recompute headline cells from prices.csv with
a separate implementation and compare against results.json.
Cells: (1) OOS CAGR per asset on the common window; (2) 2022 crisis window
own max drawdown per asset (SPY peak->trough dates taken from results.json,
drawdown recomputed via log-return cumsum method, not the cummax code path).
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
raw = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0, parse_dates=True)
res = json.load(open(os.path.join(HERE, 'results.json')))
common = raw.dropna()
TICKERS = ['SPY', 'MOAT', 'USMV', 'QUAL', 'SCHD', 'RSP', 'VTV']
fails = []

# (1) OOS CAGR via summed log returns (independent of ratio-of-endpoints)
oos = common.loc['2022-01-01':]
yrs = (oos.index[-1] - oos.index[0]).days / 365.25
for t in TICKERS:
    lr = np.log(oos[t]).diff().dropna().sum()
    c = round(float(np.exp(lr / yrs) - 1) * 100, 2)
    ref = res['common']['periods']['OOS'][t]['cagr']
    ok = abs(c - ref) <= 0.02
    print(f"OOS CAGR {t}: audit {c} vs results {ref} -> {'OK' if ok else 'MISMATCH'}")
    if not ok:
        fails.append((t, 'cagr', c, ref))

# (2) 2022 window own maxDD via drawdown of exp(cumsum log returns)
w22 = [r for r in res['common']['crisis'] if r['peak'].startswith('2022')][0]
pk, tr = pd.Timestamp(w22['peak']), pd.Timestamp(w22['trough'])
w = common.loc[pk:tr]
for t in TICKERS:
    lr = np.log(w[t]).diff().fillna(0).cumsum()
    dd = round(float((np.exp(lr - lr.cummax()) - 1).min()) * 100, 2)
    ref = w22[t + '_maxdd_in_window']
    ok = abs(dd - ref) <= 0.02
    print(f"2022 maxDD {t}: audit {dd} vs results {ref} -> {'OK' if ok else 'MISMATCH'}")
    if not ok:
        fails.append((t, 'maxdd22', dd, ref))

# (3) Monthly Jensen alpha / beta vs SPY, closed-form (independent of lstsq):
# beta = cov(y,x)/var(x); alpha = mean(y) - beta*mean(x), on excess returns.
def ab_check(df, period_key):
    m = df.resample('ME').last().pct_change().dropna()
    rf = np.where(m.index < '2020-01-01', 0.03, 0.04) / 12
    x = m['SPY'].values - rf
    for t in TICKERS:
        y = m[t].values - rf
        b = float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1))
        a = round(float((y.mean() - b * x.mean())) * 12 * 100, 2)
        ref = res['common']['periods'][period_key]['monthly_alpha_beta'][t]
        ok = abs(a - ref['alpha_ann_pct']) <= 0.02 and abs(round(b, 3) - ref['beta_monthly']) <= 0.002
        print(f"{period_key} alpha/beta {t}: audit a={a} b={round(b,3)} vs results "
              f"a={ref['alpha_ann_pct']} b={ref['beta_monthly']} -> {'OK' if ok else 'MISMATCH'}")
        if not ok:
            fails.append((t, 'ab_' + period_key, a, ref['alpha_ann_pct']))


ab_check(common, 'full')
ab_check(common.loc['2022-01-01':], 'OOS')

print('AUDIT', 'PASS' if not fails else f'FAIL {fails}')
