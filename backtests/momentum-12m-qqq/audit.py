"""Independent audit for H-120: recompute headline cells from
prices.csv with an explicit month loop (no shared functions with
test.py). Conventions per test.py docstring: held during month m iff
month-end close of m-1 > month-end close of m-13; switch cost 5 bps
charged in the first month a new position is held."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True).dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005
OOS = pd.Timestamp('2022-01-01')

me = px['QQQ'].resample('ME').last().dropna()
closes = list(me.values)
dates = list(me.index)
held = {}
net = {}
prev = 0.0
for i in range(13, len(dates)):
    h = 1.0 if closes[i - 1] > closes[i - 13] else 0.0
    r = h * (closes[i] / closes[i - 1] - 1)
    if h != prev:
        r -= COST * (1 + r)
    held[dates[i]] = h
    net[dates[i]] = r
    prev = h


def total(lo, hi):
    v = 1.0
    for d in dates:
        if lo <= d <= hi and d in net:
            v *= (1 + net[d])
    return round((v - 1) * 100, 2)


def wr_pf_years(lo, hi):
    hm = [net[d] for d in dates if lo <= d <= hi and held.get(d) == 1.0]
    r = np.array(hm)
    wr = round(float(np.mean(r > 0)) * 100, 1)
    pf = round(float(r[r > 0].sum() / -r[r < 0].sum()), 2)
    yrs = {}
    for y in range(lo.year, hi.year + 1):
        v = 1.0
        for d in dates:
            if d.year == y and d in net:
                v *= (1 + net[d])
        yrs[y] = v - 1
    prof = sum(1 for v in yrs.values() if v > 0)
    return wr, pf, f'{prof} of {len(yrs)}'


checks = []
checks.append(('OOS total_ret_pct', total(OOS, dates[-1]),
               res['periods']['OOS']['total_ret_pct']))
checks.append(('full total_ret_pct', total(dates[13], dates[-1]),
               res['periods']['full']['total_ret_pct']))
wr, pf, yrs = wr_pf_years(pd.Timestamp('2016-01-01'),
                          pd.Timestamp('2026-09-30'))
cr = res['claim_reproduction']
checks.append(('claim win_rate_pct', wr, cr['win_rate_holding_months_pct']))
checks.append(('claim profit_factor', pf, cr['profit_factor_holding_months']))
checks.append(('claim profitable_years', yrs, cr['profitable_years']))

bad = 0
for name, mine, theirs in checks:
    ok = (mine == theirs)
    bad += (not ok)
    print(f"{'OK ' if ok else 'MISMATCH'} {name}: audit={mine} results={theirs}")
print(f"AUDIT {'PASS' if bad == 0 else 'FAIL'} ({len(checks) - bad}/{len(checks)} cells)")
