"""Independent audit for H-117: recompute headline cells from
prices.csv with a separate loop-based code path (no shared functions
with test.py). Conventions per test.py docstring: IBS from the
completed bar; buy at signal close when IBS<0.20, sell at signal
close when IBS>0.50; a round trip nets (1-5bps)^2; daily equity marks
held days (day after buy close .. exit close) at SPY returns minus
5 bps on each position-change day of the held vector."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True).dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005
OOS = pd.Timestamp('2022-01-01')
CL_LO, CL_HI = pd.Timestamp('2016-01-04'), pd.Timestamp('2026-09-26')
H, L, C = df['High'].values, df['Low'].values, df['Close'].values
dates = df.index
n = len(df)

state = 0.0
sig = np.zeros(n)
trades = []
entry = None
for t in range(n):
    rng = H[t] - L[t]
    ibs = (C[t] - L[t]) / rng if rng > 0 else 0.5
    if state == 0.0 and ibs < 0.20:
        state = 1.0
        entry = t
    elif state == 1.0 and ibs > 0.50:
        state = 0.0
        trades.append((dates[entry], dates[t],
                       C[t] / C[entry] * (1 - COST) ** 2 - 1))
        entry = None
    sig[t] = state
if entry is not None:
    trades.append((dates[entry], dates[-1],
                   C[-1] / C[entry] * (1 - COST) ** 2 - 1))

held = np.zeros(n)
for t in range(1, n):
    held[t] = sig[t - 1]
eq_oos, eq_full = 1.0, 1.0
peak_oos, maxdd_oos = 1.0, 0.0
prev = 0.0
for t in range(1, n):
    r = C[t] / C[t - 1] - 1
    sw = abs(held[t] - prev)
    prev = held[t]
    sr = held[t] * r - sw * COST
    eq_full *= (1 + sr)
    if dates[t] >= OOS:
        eq_oos *= (1 + sr)
        peak_oos = max(peak_oos, eq_oos)
        maxdd_oos = min(maxdd_oos, eq_oos / peak_oos - 1)

oos_tr = [x for x in trades if x[1] >= OOS]
cl_tr = [x for x in trades if CL_LO <= x[1] <= CL_HI]


def wr_pf(tr):
    r = np.array([x[2] for x in tr])
    return (round(float(np.mean(r > 0)) * 100, 1),
            round(float(r[r > 0].sum() / -r[r < 0].sum()), 2))


checks = []
checks.append(('OOS total_ret_pct', round((eq_oos - 1) * 100, 2),
               res['periods']['OOS']['total_ret_pct']))
checks.append(('OOS maxdd_pct', round(maxdd_oos * 100, 2),
               res['periods']['OOS']['maxdd_pct']))
checks.append(('full total_ret_pct', round((eq_full - 1) * 100, 2),
               res['periods']['full']['total_ret_pct']))
checks.append(('OOS n_trades', len(oos_tr), res['trades']['OOS']['n']))
w, pf = wr_pf(oos_tr)
checks.append(('OOS win_rate_pct', w, res['trades']['OOS']['win_rate_pct']))
checks.append(('OOS profit_factor', pf, res['trades']['OOS']['profit_factor']))
cw, cpf = wr_pf(cl_tr)
checks.append(('claim n_trades', len(cl_tr), res['claim_reproduction']['n_trades']))
checks.append(('claim win_rate_pct', cw, res['claim_reproduction']['win_rate_pct']))
checks.append(('claim profit_factor', cpf, res['claim_reproduction']['profit_factor']))

bad = 0
for name, mine, theirs in checks:
    ok = (mine == theirs)
    bad += (not ok)
    print(f"{'OK ' if ok else 'MISMATCH'} {name}: audit={mine} results={theirs}")
print(f"AUDIT {'PASS' if bad == 0 else 'FAIL'} ({len(checks) - bad}/{len(checks)} cells)")
