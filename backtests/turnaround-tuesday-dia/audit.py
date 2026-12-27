"""Independent audit for H-118: recompute headline cells from
prices.csv with a separate code path (vectorized pandas, no shared
functions with test.py). Conventions per test.py docstring: buy at
Tuesday open, stop = prior session low, exit at stop (open if gapped
below) else Tuesday close; net = exit/entry*(1-5bps)^2-1."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True).dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005
OOS = pd.Timestamp('2022-01-01')
CL_LO, CL_HI = pd.Timestamp('2016-01-04'), pd.Timestamp('2026-09-26')

d = df.copy()
d['prev_low'] = d['Low'].shift(1)
d['prev_close'] = d['Close'].shift(1)
d['prev2_close'] = d['Close'].shift(2)
d['is_tue'] = d.index.day_of_week == 1
hit = d['Low'] <= d['prev_low']
exit_px = np.where(hit, np.minimum(d['Open'], d['prev_low']), d['Close'])
d['net'] = exit_px / d['Open'] * (1 - COST) ** 2 - 1


def stats(sub):
    r = sub['net'].values
    wins = r[r > 0].sum()
    losses = -r[r < 0].sum()
    return {'n': int(len(r)),
            'total_ret_pct': round(float(np.prod(1 + r) - 1) * 100, 2),
            'win_rate_pct': round(float(np.mean(r > 0)) * 100, 1),
            'profit_factor': round(float(wins / losses), 2)}


checks = []
prim = d[d['is_tue']].dropna(subset=['net'])
sec = prim[prim['prev_close'] < prim['prev2_close']]
for name, sub, rkey in [
        ('primary', prim, 'primary'), ('down_monday', sec, 'down_monday')]:
    oos = sub[sub.index >= OOS]
    s = stats(oos)
    got = res['variants'][rkey]['trades']['OOS']
    checks.append((f'{name} OOS n', s['n'], got['n']))
    checks.append((f'{name} OOS total_ret_pct', s['total_ret_pct'],
                   got['total_ret_pct']))
    checks.append((f'{name} OOS win_rate_pct', s['win_rate_pct'],
                   got['win_rate_pct']))
    checks.append((f'{name} OOS profit_factor', s['profit_factor'],
                   got['profit_factor']))
cl = prim[(prim.index >= CL_LO) & (prim.index <= CL_HI)]
s = stats(cl)
cr = res['variants']['primary']['claim_reproduction']
checks.append(('claim n_trades', s['n'], cr['n_trades']))
checks.append(('claim win_rate_pct', s['win_rate_pct'], cr['win_rate_pct']))
checks.append(('claim profit_factor', s['profit_factor'], cr['profit_factor']))

bad = 0
for name, mine, theirs in checks:
    ok = (mine == theirs)
    bad += (not ok)
    print(f"{'OK ' if ok else 'MISMATCH'} {name}: audit={mine} results={theirs}")
print(f"AUDIT {'PASS' if bad == 0 else 'FAIL'} ({len(checks) - bad}/{len(checks)} cells)")
