"""H-109: MOAT (VanEck Morningstar Wide Moat ETF) vs SPY — does the wide-moat
ETF protect in crises / bubble pops enough to justify switching S&P 500
exposure to it, judged on Den's objective (less time/% underwater, smaller
drawdowns) rather than median wealth?

Identity: Den dictated "MOD / Morningstar ETF". MOD = Modine Manufacturing
(single stock). The Morningstar wide-moat ETF is MOAT (VanEck, inception
2012-04-24/25, tracks Morningstar Wide Moat Focus Index). MOAT is tested.

Method (pre-declared before run):
- Data: Yahoo adjclose (auto_adjust) MOAT + SPY, 2012-04-25 -> latest close,
  saved prices.csv beside this file.
- Split: IS = inception..2021-12-31, OOS = 2022-01-01..latest. Headline = OOS.
- Crisis windows: every SPY peak->trough episode with drawdown >= 10%
  (mechanical, from the data — includes 2018Q4, 2020 COVID, 2022 bear, the
  2025 drawdown and the current Oct-2026 episode). Per window: window return
  (peak date -> trough date), own max drawdown inside the window, and trading
  days from trough back to the pre-crash peak level (own price on peak date).
- Stats per period: CAGR, max drawdown, annualised vol, beta (daily),
  downside capture (mean MOAT monthly return on SPY-down months / mean SPY).
- Underwater (Den's metric): monthly lump entries (first trading day of each
  month, entries with a full 252 trading days ahead); P(price at +12m below
  entry) and median worst drawdown within the 12m window.
- Costs: both assets are buy-and-hold; the only cost is a one-way 5bp switch
  SPY->MOAT, noted, not modelled as recurring drag.
- Benchmarks: SPY is the benchmark asset itself; buy-and-hold MOAT vs
  buy-and-hold SPY equity curves ARE the comparison. No random-day control:
  there is no timing rule here, only an asset choice, so a random-entry
  control would answer a question nobody asked.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, 'prices.csv'), index_col=0, parse_dates=True)
px = px.dropna()
START, END = px.index[0], px.index[-1]
IS_END = pd.Timestamp('2021-12-31')


def cagr(s):
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    return float((s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1)


def maxdd(s):
    return float((s / s.cummax() - 1).min())


def stats(df):
    out = {}
    r = df.pct_change().dropna()
    for t in ['MOAT', 'SPY']:
        out[t] = {'cagr': round(cagr(df[t]) * 100, 2),
                  'maxdd': round(maxdd(df[t]) * 100, 2),
                  'vol': round(float(r[t].std() * np.sqrt(252)) * 100, 2)}
    out['MOAT']['beta'] = round(float(np.cov(r['MOAT'], r['SPY'])[0, 1] / np.var(r['SPY'])), 3)
    m = df.resample('ME').last().pct_change().dropna()
    down = m[m['SPY'] < 0]
    out['MOAT']['downside_capture'] = round(float(down['MOAT'].mean() / down['SPY'].mean()), 3)
    out['n_down_months'] = int(len(down))
    return out


def episodes(spy, thresh=-0.10):
    eps, peak_val, peak_date, trough_val, trough_date, in_dd = [], spy.iloc[0], spy.index[0], None, None, False
    for d, v in spy.items():
        if v >= peak_val:
            if in_dd and trough_val is not None and trough_val / peak_val - 1 <= thresh:
                eps.append((peak_date, trough_date, d))
            peak_val, peak_date, trough_val, in_dd = v, d, None, False
        else:
            in_dd = True
            if trough_val is None or v < trough_val:
                trough_val, trough_date = v, d
    if in_dd and trough_val is not None and trough_val / peak_val - 1 <= thresh:
        eps.append((peak_date, trough_date, None))
    return eps


def crisis_table(df):
    rows = []
    for pk, tr, rec in episodes(df['SPY']):
        w = df.loc[pk:tr]
        row = {'peak': str(pk.date()), 'trough': str(tr.date()),
               'era': 'IS' if pk <= IS_END else 'OOS'}
        for t in ['MOAT', 'SPY']:
            row[t + '_window_ret'] = round(float(w[t].iloc[-1] / w[t].iloc[0] - 1) * 100, 2)
            row[t + '_maxdd_in_window'] = round(maxdd(w[t]) * 100, 2)
            target = df[t].asof(pk)
            after = df[t].loc[tr:]
            hit = after[after >= target]
            row[t + '_recovery_td'] = (int(df.index.get_loc(hit.index[0]) - df.index.get_loc(tr))
                                       if len(hit) else 'not recovered')
        rows.append(row)
    return rows


def underwater(s, entries_idx):
    uw, worst = [], []
    pos = {d: i for i, d in enumerate(s.index)}
    for d in entries_idx:
        i = pos[d]
        if i + 252 >= len(s):
            break
        win = s.iloc[i:i + 253]
        uw.append(bool(win.iloc[-1] < win.iloc[0]))
        worst.append(float((win / win.iloc[0] - 1).min()))
    if not uw:
        return {'n': 0}
    return {'n': len(uw), 'P_underwater_12m': round(float(np.mean(uw)) * 100, 1),
            'median_maxdd_12m': round(float(np.median(worst)) * 100, 2)}


month_starts = px.groupby([px.index.year, px.index.month]).apply(lambda g: g.index[0])
entry_sets = {
    'full': [d for d in month_starts if d <= END],
    'IS': [d for d in month_starts if d <= IS_END],
    'OOS': [d for d in month_starts if d > IS_END],
}

res = {'data': {'start': str(START.date()), 'end': str(END.date()), 'rows': int(len(px))},
       'periods': {}, 'crisis': crisis_table(px), 'underwater': {}}
for name, sl in [('full', px), ('IS', px.loc[:IS_END]), ('OOS', px.loc['2022-01-01':])]:
    res['periods'][name] = stats(sl)
for name, ents in entry_sets.items():
    res['underwater'][name] = {t: underwater(px[t], ents) for t in ['MOAT', 'SPY']}

# verdict inputs
oos_crisis = [r for r in res['crisis'] if r['era'] == 'OOS']
moat_shallower = sum(1 for r in oos_crisis if r['MOAT_window_ret'] > r['SPY_window_ret'])
res['verdict_inputs'] = {
    'oos_windows': len(oos_crisis), 'oos_windows_moat_shallower': moat_shallower,
    'oos_P_uw_moat': res['underwater']['OOS']['MOAT'].get('P_underwater_12m'),
    'oos_P_uw_spy': res['underwater']['OOS']['SPY'].get('P_underwater_12m'),
    'cagr_cost_full_pp': round(res['periods']['full']['SPY']['cagr'] - res['periods']['full']['MOAT']['cagr'], 2),
    'cagr_cost_oos_pp': round(res['periods']['OOS']['SPY']['cagr'] - res['periods']['OOS']['MOAT']['cagr'], 2)}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(res, f, indent=1, default=str)

# chart: equity curves + drawdown panel
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                             gridspec_kw={'height_ratios': [2, 1]})
for t, lbl in [('MOAT', 'MOAT (wide moat)'), ('SPY', 'SPY (S&P 500)')]:
    a1.plot(px.index, px[t] / px[t].iloc[0], label=lbl)
    a2.plot(px.index, (px[t] / px[t].cummax() - 1) * 100, label=lbl)
a1.set_title('MOAT vs SPY — buy-and-hold growth of 1.0, 2012-04-25 to %s' % END.date())
a1.legend(); a1.grid(alpha=.3); a1.set_ylabel('growth of 1.0')
a2.set_ylabel('drawdown %'); a2.grid(alpha=.3); a2.legend()
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(res, indent=1, default=str))
