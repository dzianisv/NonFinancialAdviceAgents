"""Independent audit for H-116: re-implement the grid/martingale
accounting with a separate array-based code path (no shared functions
with test.py) and compare the headline cells for all three windows:
completed cycles, peak capital multiple, max steps, total lots, final
MTM equity, min MTM equity. Floats compared with rel tolerance 1e-9
(counts exact)."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0,
                 parse_dates=True)['SPY'].dropna()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST, STEP, MULT, L0, E0 = 0.0005, 0.02, 2.0, 0.01, 1.0


def sim(closes):
    p = closes.values
    dts = closes.index
    anchor = p[0]
    sh = 0.0
    lvl = 0
    invested_net = 0.0
    peak = 0.0
    peak_dt = dts[0]
    max_lvl = 0
    lots = 0
    done = 0
    eq = np.empty(len(p))
    for t, c in enumerate(p):
        if sh > 0 and c >= anchor:
            invested_net -= sh * c * (1 - COST)
            sh = 0.0
            lvl = 0
            done += 1
            anchor = c
        elif sh == 0 and c > anchor:
            anchor = c
        nxt = anchor * (1 - STEP) ** (lvl + 1)
        while c <= nxt:
            amt = L0 * MULT ** lvl
            sh += amt * (1 - COST) / c
            invested_net += amt
            lvl += 1
            lots += 1
            nxt = anchor * (1 - STEP) ** (lvl + 1)
        if lvl > max_lvl:
            max_lvl = lvl
        if invested_net > peak:
            peak = invested_net
            peak_dt = dts[t]
        eq[t] = E0 - invested_net + sh * c
    return {'completed_cycles': done,
            'peak_capital_multiple': peak / E0,
            'peak_date': str(peak_dt.date()),
            'max_steps_any_cycle': max_lvl,
            'total_lots_bought': lots,
            'final_equity_mtm': float(eq[-1]),
            'min_equity_mtm': float(eq.min()),
            'total_profit': float(eq[-1] - E0)}


windows = {'full': px,
           'IS_standalone': px[px.index <= pd.Timestamp('2021-12-31')],
           'OOS_standalone': px[px.index >= pd.Timestamp('2022-01-01')]}
checks = []
for name, series in windows.items():
    mine = sim(series)
    theirs = res['windows'][name]
    for k in ['completed_cycles', 'max_steps_any_cycle', 'total_lots_bought',
              'peak_date']:
        checks.append((f'{name} {k}', mine[k], theirs[k]))
    for k in ['peak_capital_multiple', 'final_equity_mtm', 'min_equity_mtm',
              'total_profit']:
        checks.append((f'{name} {k}', mine[k], theirs[k]))

ok = True
for name, mine, theirs in checks:
    if isinstance(mine, float):
        match = np.isclose(mine, theirs, rtol=1e-9, atol=1e-9)
    else:
        match = (mine == theirs)
    ok &= bool(match)
    print(f"{'OK ' if match else 'MISMATCH'} {name}: audit={mine} results.json={theirs}")
print('AUDIT', 'PASS' if ok else 'FAIL')
