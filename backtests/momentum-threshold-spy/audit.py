"""Independent audit for H-111: recompute the headline OOS cells from
prices.csv with a separate, loop-based code path (no shared functions
with test.py), using the conventions stated in test.py's docstring:
position earning day t's return = sig[t-2]; cost = 5 bps return drag on
each day the held position changes; episode = maximal run of held==1 in
the full series, entry date = first held day of the run."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True)['SPY'].dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
THETA, COST = 0.015, 0.0005
OOS = pd.Timestamp('2022-01-01')
closes = px.values
dates = px.index
checks = []

for k in [10, 21, 63]:
    sig = np.zeros(len(closes))
    for t in range(k, len(closes)):
        sig[t] = 1.0 if closes[t] / closes[t - k] - 1.0 > THETA else 0.0
    held = np.zeros(len(closes))
    for t in range(2, len(closes)):
        held[t] = sig[t - 2]
    eq_oos, prev_held = 1.0, 0.0
    n_switch_oos, n_days_oos, n_long_oos = 0, 0, 0
    for t in range(1, len(closes)):
        day_ret = closes[t] / closes[t - 1] - 1.0
        sw = abs(held[t] - held[t - 1])
        sret = held[t] * day_ret - sw * COST
        if dates[t] >= OOS:
            eq_oos *= (1 + sret)
            n_switch_oos += int(sw)
            n_days_oos += 1
            n_long_oos += held[t]
    got = res['by_k'][str(k)]['periods']['OOS']
    checks.append((f'k={k} OOS total_ret_pct',
                   round((eq_oos - 1) * 100, 2), got['total_ret_pct']))
    checks.append((f'k={k} OOS switches', n_switch_oos, got['switches']))
    checks.append((f'k={k} OOS exposure_pct',
                   round(n_long_oos / n_days_oos * 100, 1),
                   got['exposure_pct']))
    # episodes: maximal runs of held==1 over the full series
    eps = []
    t = 0
    while t < len(closes):
        if held[t] == 1.0:
            start = t
            prod = 1.0
            while t < len(closes) and held[t] == 1.0:
                if t >= 1:
                    prod *= (1 + closes[t] / closes[t - 1] - 1.0)
                t += 1
            eps.append((dates[start], prod * (1 - COST) ** 2 - 1))
        else:
            t += 1
    eps_oos = [r for d, r in eps if d >= OOS]
    checks.append((f'k={k} OOS episodes n', len(eps_oos),
                   res['by_k'][str(k)]['episodes']['OOS']['n']))
    checks.append((f'k={k} OOS episode median_ret_pct',
                   round(float(np.median(eps_oos)) * 100, 2),
                   res['by_k'][str(k)]['episodes']['OOS']['median_ret_pct']))

seg = px[px.index >= OOS]
pre = px[px.index < OOS].iloc[-1]
checks.append(('BH OOS total_ret_pct', round((seg.iloc[-1] / pre - 1) * 100, 2),
               res['buy_and_hold']['OOS']['total_ret_pct']))

ok = True
for name, mine, theirs in checks:
    match = (mine == theirs)
    ok &= match
    print(f"{'OK ' if match else 'MISMATCH'} {name}: audit={mine} results.json={theirs}")
print('AUDIT', 'PASS' if ok else 'FAIL')
