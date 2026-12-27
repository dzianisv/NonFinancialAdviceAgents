"""Independent audit for H-119: recompute headline cells from
prices.csv with a separate implementation (per-bar row iteration, no
shared functions with test.py). Conventions per test.py docstring:
opening range = first session bar (09:30-10:30 ET); buy stop at range
high / sell stop at range low from the second bar on; first fill
cancels the other; both-trigger bar resolved toward the trigger
closer to the bar open; exit at last session bar close; 5 bps/leg."""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
bars = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0)
bars.index = pd.to_datetime(bars.index, utc=True).tz_convert('America/New_York')
bars = bars.sort_index()
res = json.load(open(os.path.join(HERE, 'results.json')))
COST = 0.0005

mins = bars.index.hour * 60 + bars.index.minute
sess = bars[(mins >= 570) & (mins <= 930)]

rets = []
amb = 0
ndays = 0
for date, g in sess.groupby(sess.index.date):
    rows = list(g.itertuples())
    if len(rows) < 3:
        continue
    ndays += 1
    hi0, lo0 = rows[0].High, rows[0].Low
    exit_px = rows[-1].Close
    for r in rows[1:]:
        up = r.High >= hi0
        dn = r.Low <= lo0
        if not (up or dn):
            continue
        if up and dn:
            amb += 1
            if (hi0 - r.Open) <= (r.Open - lo0):
                d, fill = 1, max(r.Open, hi0)
            else:
                d, fill = -1, min(r.Open, lo0)
        elif up:
            d, fill = 1, max(r.Open, hi0)
        else:
            d, fill = -1, min(r.Open, lo0)
        raw = exit_px / fill - 1 if d == 1 else fill / exit_px - 1
        rets.append((1 + raw) * (1 - COST) ** 2 - 1)
        break

r = np.array(rets)
tot = float(np.prod(1 + r) - 1)
wins = r[r > 0].sum()
losses = -r[r < 0].sum()
checks = [
    ('session_days', ndays, res['data']['session_days']),
    ('n_trades', len(r), res['strategy']['n_trades']),
    ('ambiguous_days', amb, res['strategy']['ambiguous_both_trigger_days']),
    ('total_ret_pct', round(tot * 100, 2), res['strategy']['total_ret_pct']),
    ('win_rate_pct', round(float(np.mean(r > 0)) * 100, 1),
     res['strategy']['win_rate_pct']),
    ('profit_factor', round(float(wins / losses), 2),
     res['strategy']['profit_factor']),
]
bad = 0
for name, mine, theirs in checks:
    ok = (mine == theirs)
    bad += (not ok)
    print(f"{'OK ' if ok else 'MISMATCH'} {name}: audit={mine} results={theirs}")
print(f"AUDIT {'PASS' if bad == 0 else 'FAIL'} ({len(checks) - bad}/{len(checks)} cells)")
