"""Independent audit for H-113: recompute the headline OOS cells from
prices.csv with a separate, loop-based EMA implementation (no shared
functions with test.py): EMA seeded at the first close, updated
recursively with alpha = 2/(span+1) (same recursion as pandas
ewm(span, adjust=False)); sign of fast-minus-slow, flat for the first
`slow` bars; position earning day t = sig[t-2]; cost 5 bps per unit
position change. Checks both variants (long/short, long/flat)."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True)['SPY'].dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005
OOS = pd.Timestamp('2022-01-01')
closes = px.values
dates = px.index
checks = []


def ema_loop(span):
    a = 2.0 / (span + 1.0)
    out = np.empty(len(closes))
    out[0] = closes[0]
    for t in range(1, len(closes)):
        out[t] = a * closes[t] + (1 - a) * out[t - 1]
    return out


for fast, slow in [(10, 50), (20, 100), (50, 200)]:
    ef, es = ema_loop(fast), ema_loop(slow)
    sig = np.zeros(len(closes))
    for t in range(len(closes)):
        if t < slow:
            sig[t] = 0.0
        else:
            sig[t] = 1.0 if ef[t] > es[t] else -1.0
    for variant, name in [(sig, 'long_short'),
                          (np.clip(sig, 0, None), 'long_flat')]:
        held = np.zeros(len(closes))
        for t in range(2, len(closes)):
            held[t] = variant[t - 2]
        eq_oos, n_sw_oos, n_days_oos, n_exp_oos = 1.0, 0.0, 0, 0.0
        for t in range(1, len(closes)):
            day_ret = closes[t] / closes[t - 1] - 1.0
            sw = abs(held[t] - held[t - 1])
            sret = held[t] * day_ret - sw * COST
            if dates[t] >= OOS:
                eq_oos *= (1 + sret)
                n_sw_oos += sw
                n_days_oos += 1
                n_exp_oos += abs(held[t])
        got = res['by_pair'][f'{fast}/{slow}'][name]['periods']['OOS']
        checks.append((f'{fast}/{slow} {name} OOS total_ret_pct',
                       round((eq_oos - 1) * 100, 2), got['total_ret_pct']))
        checks.append((f'{fast}/{slow} {name} OOS switches',
                       int(n_sw_oos), got['switches']))
        checks.append((f'{fast}/{slow} {name} OOS exposure_pct',
                       round(n_exp_oos / n_days_oos * 100, 1),
                       got['exposure_pct']))
        eps = []
        t = 0
        while t < len(closes):
            if held[t] != 0.0:
                start = t
                prod = 1.0
                while t < len(closes) and held[t] == held[start]:
                    if t >= 1:
                        prod *= (1 + held[t] * (closes[t] / closes[t - 1] - 1.0))
                    t += 1
                eps.append((dates[start], prod * (1 - COST) ** 2 - 1))
            else:
                t += 1
        eps_oos = [r for d, r in eps if d >= OOS]
        checks.append((f'{fast}/{slow} {name} OOS episodes n', len(eps_oos),
                       res['by_pair'][f'{fast}/{slow}'][name]['episodes']['OOS']['n']))
        checks.append((f'{fast}/{slow} {name} OOS episode median_ret_pct',
                       round(float(np.median(eps_oos)) * 100, 2),
                       res['by_pair'][f'{fast}/{slow}'][name]['episodes']['OOS']['median_ret_pct']))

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
