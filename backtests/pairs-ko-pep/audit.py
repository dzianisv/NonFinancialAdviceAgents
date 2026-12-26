"""Independent audit for H-114: recompute the headline OOS cells from
prices.csv with a separate, loop-based code path (no shared functions
with test.py): beta refit by explicit OLS sums on the first trading
day of each month over the prior 252 closes; spread and z built day
by day; state machine at close; weights earning day t = tgt[t-2];
cost 5 bps * (|dW_KO| + |dW_PEP|); episodes compounded from net daily
strategy returns, first held day through the exit day."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True).dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005
OOS = pd.Timestamp('2022-01-01')
A, B = df['KO'].values, df['PEP'].values
dates = df.index
lnA, lnB = np.log(A), np.log(B)
n = len(df)

beta = np.full(n, np.nan)
cur = np.nan
prev_month = None
for t in range(n):
    mkey = (dates[t].year, dates[t].month)
    if mkey != prev_month:
        prev_month = mkey
        if t >= 252:
            x, y = lnB[t - 252:t], lnA[t - 252:t]
            xm, ym = x.mean(), y.mean()
            cur = float(((x - xm) * (y - ym)).sum() / ((x - xm) ** 2).sum())
    beta[t] = cur
s = lnA - beta * lnB

z = np.full(n, np.nan)
for t in range(n):
    if t + 1 >= 60 and not np.isnan(s[t]):
        win = s[t - 59:t + 1]
        if not np.isnan(win).any():
            sd = win.std(ddof=1)
            z[t] = (s[t] - win.mean()) / sd if sd > 0 else 0.0

tgt = np.zeros(n)
state = 0.0
for t in range(n):
    if np.isnan(z[t]):
        continue
    if state == 0.0:
        if z[t] < -2.0:
            state = 1.0
        elif z[t] > 2.0:
            state = -1.0
    elif state == 1.0 and z[t] >= 0.0:
        state = 0.0
    elif state == -1.0 and z[t] <= 0.0:
        state = 0.0
    tgt[t] = state

wA = np.zeros(n)
wB = np.zeros(n)
for t in range(2, n):
    wA[t] = 0.5 * tgt[t - 2]
    wB[t] = -0.5 * tgt[t - 2]

sret = np.zeros(n)
chg = np.zeros(n)
for t in range(1, n):
    chg[t] = abs(wA[t] - wA[t - 1]) + abs(wB[t] - wB[t - 1])
    sret[t] = (wA[t] * (A[t] / A[t - 1] - 1.0)
               + wB[t] * (B[t] / B[t - 1] - 1.0) - chg[t] * COST)

eq_oos, trade_days, cost_units, n_days, gross_sum = 1.0, 0, 0.0, 0, 0.0
for t in range(1, n):
    if dates[t] >= OOS:
        eq_oos *= (1 + sret[t])
        trade_days += 1 if chg[t] > 0 else 0
        cost_units += chg[t]
        n_days += 1
        gross_sum += abs(wA[t]) + abs(wB[t])
got = res['strategy']['periods']['OOS']
checks = [
    ('strategy OOS total_ret_pct', round((eq_oos - 1) * 100, 2),
     got['total_ret_pct']),
    ('strategy OOS trade_days', trade_days, got['trade_days']),
    ('strategy OOS cost_units', round(cost_units, 2), got['cost_units']),
    ('strategy OOS exposure_pct', round(gross_sum / n_days * 100, 1),
     got['exposure_pct']),
]

eps = []
t = 0
sign = np.sign(wA)
while t < n:
    if sign[t] != 0.0:
        start = t
        while t < n and sign[t] == sign[start]:
            t += 1
        end = min(t, n - 1)
        eps.append((dates[start], float(np.prod(1 + sret[start:end + 1]) - 1)))
    else:
        t += 1
eps_oos = [r for d, r in eps if d >= OOS]
checks.append(('strategy OOS episodes n', len(eps_oos),
               res['strategy']['episodes']['OOS']['n']))
checks.append(('strategy OOS episode median_ret_pct',
               round(float(np.median(eps_oos)) * 100, 2),
               res['strategy']['episodes']['OOS']['median_ret_pct']))

ko_oos = df['KO'][df.index >= OOS]
pep_oos = df['PEP'][df.index >= OOS]
pre_ko = df['KO'][df.index < OOS].iloc[-1]
pre_pep = df['PEP'][df.index < OOS].iloc[-1]
bh_tot = (0.5 * ko_oos.iloc[-1] / pre_ko + 0.5 * pep_oos.iloc[-1] / pre_pep - 1)
checks.append(('BH 50/50 OOS total_ret_pct', round(bh_tot * 100, 2),
               res['buy_and_hold_5050']['OOS']['total_ret_pct']))

ok = True
for name, mine, theirs in checks:
    match = (mine == theirs)
    ok &= match
    print(f"{'OK ' if match else 'MISMATCH'} {name}: audit={mine} results.json={theirs}")
print('AUDIT', 'PASS' if ok else 'FAIL')
