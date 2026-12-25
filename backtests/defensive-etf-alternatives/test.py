"""H-110: cheaper crisis protection than MOAT? USMV / QUAL / SCHD / RSP / VTV
(and MOAT as reference) vs SPY, judged on Den's objective (less time/%
underwater, smaller drawdowns) — follow-up to H-109 (MOAT vs SPY,
INCONCLUSIVE, OOS CAGR cost 1.40pp/yr, ER 0.49%). Add-ons (Den, same day):
monthly Jensen alpha + beta vs SPY per asset (full common window and OOS),
and VTV (Vanguard Value, ER 0.04%, inception 2004 — common window unchanged,
still set by QUAL 2013-07-18).

Method — IDENTICAL to backtests/moat-vs-sp500-crisis/test.py (H-109), reused
functions (episodes / crisis_table / underwater / stats generalised to N
assets). Pre-declared before the run:
- Data: Yahoo adjclose (yfinance, auto_adjust) for SPY, MOAT, USMV, QUAL,
  SCHD, RSP, each from its own inception, saved as prices.csv.
- ALL headline comparisons on the COMMON window = first date every asset
  trades (youngest fund = QUAL, inception 2013-07-16) -> latest close.
  Pairwise full-history stats (asset vs SPY over the asset's own life) are
  reported secondarily.
- Split: IS = ..2021-12-31, OOS = 2022-01-01.. Headline = OOS.
- Crisis windows: every SPY peak->trough episode >= 10% detected
  mechanically on the common window (same detector as H-109: 2018 Q4, COVID
  2020, 2022 bear, 2025 drawdown, current Oct-2026 episode, plus the two
  smaller IS episodes 2015-16 and 2018-01 the detector also finds). Per asset
  per window: window return (SPY peak date -> SPY trough date), own max DD
  inside the window, trading days from trough back to own peak-date level.
- Stats per period: CAGR, maxDD, annualised vol, beta vs SPY, downside
  capture vs SPY (mean asset monthly return on SPY-down months / SPY's).
- Underwater: monthly lump entries (first trading day of month, full 252td
  ahead required); P(price at +12m below entry), median worst 12m DD.
- Costs: all buy-and-hold; expense ratios are inside the price series.
  ERs verified from issuer pages 2026-12-25 (see ER dict below).
- Verdict per asset (pre-declared): "real cheaper protection" requires ALL
  of, on OOS common window: (1) shallower than SPY (window return > SPY's)
  in the majority of OOS crisis windows; (2) P(underwater 12m) <= SPY's;
  (3) OOS CAGR cost vs SPY strictly smaller than MOAT's H-109 cost of
  1.40pp/yr. Protection only IS, or mixed legs -> INCONCLUSIVE. No OOS
  protection -> FAIL (not protection).
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TICKERS = ['SPY', 'MOAT', 'USMV', 'QUAL', 'SCHD', 'RSP', 'VTV']
ASSETS = ['MOAT', 'USMV', 'QUAL', 'SCHD', 'RSP', 'VTV']
IS_END = pd.Timestamp('2021-12-31')
MOAT_H109_COST_OOS = 1.40  # pp/yr, H-109 headline

ER = {  # verified 2026-12-25 from issuer pages (see readme for source detail)
    'SPY': 0.09, 'MOAT': 0.49, 'USMV': 0.15, 'QUAL': 0.15,
    'SCHD': 0.06, 'RSP': 0.20, 'VTV': 0.04}

CSV = os.path.join(HERE, 'prices.csv')
if os.path.exists(CSV):
    raw = pd.read_csv(CSV, index_col=0, parse_dates=True)
    if not set(TICKERS) <= set(raw.columns):   # new asset added -> refetch
        raw = None
else:
    raw = None
if raw is None:
    import yfinance as yf
    raw = yf.download(TICKERS, start='2003-01-01', auto_adjust=True,
                      progress=False)['Close'][TICKERS]
    raw.to_csv(CSV)
raw = raw.dropna(how='all')
common = raw.dropna()                      # common window: every asset trades
CSTART, END = common.index[0], common.index[-1]


def cagr(s):
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    return float((s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1)


def maxdd(s):
    return float((s / s.cummax() - 1).min())


def stats(df):
    """df must contain SPY + at least one asset. Same formulas as H-109."""
    out = {}
    r = df.pct_change().dropna()
    m = df.resample('ME').last().pct_change().dropna()
    down = m[m['SPY'] < 0]
    for t in df.columns:
        out[t] = {'cagr': round(cagr(df[t]) * 100, 2),
                  'maxdd': round(maxdd(df[t]) * 100, 2),
                  'vol': round(float(r[t].std() * np.sqrt(252)) * 100, 2),
                  'beta': round(float(np.cov(r[t], r['SPY'])[0, 1] / np.var(r['SPY'])), 3),
                  'downside_capture': round(float(down[t].mean() / down['SPY'].mean()), 3)}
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
        for t in df.columns:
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


def month_starts_of(df):
    return list(df.groupby([df.index.year, df.index.month]).apply(lambda g: g.index[0]))


def monthly_alpha_beta(df):
    """Jensen alpha + beta vs SPY from MONTHLY returns (Den add-on):
    regress (R_i - rf) on (R_SPY - rf), OLS intercept = monthly alpha,
    annualised x12. rf per repo convention: 3%/yr before 2020, 4%/yr from
    2020 (AGENTS.md backtest conventions), monthly = annual/12."""
    m = df.resample('ME').last().pct_change().dropna()
    rf = pd.Series(np.where(m.index < '2020-01-01', 0.03, 0.04) / 12, index=m.index)
    x = (m['SPY'] - rf).values
    out = {}
    for t in df.columns:
        y = (m[t] - rf).values
        X = np.column_stack([np.ones(len(x)), x])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        out[t] = {'alpha_ann_pct': round(float(coef[0]) * 12 * 100, 2),
                  'beta_monthly': round(float(coef[1]), 3),
                  'n_months': int(len(x))}
    return out


def period_stats(df):
    out = {}
    for name, sl in [('full', df), ('IS', df.loc[:IS_END]),
                     ('OOS', df.loc['2022-01-01':])]:
        s = stats(sl)
        s['monthly_alpha_beta'] = monthly_alpha_beta(sl)
        out[name] = s
    return out


def uw_block(df):
    ms = month_starts_of(df)
    sets = {'full': [d for d in ms if d <= df.index[-1]],
            'IS': [d for d in ms if d <= IS_END],
            'OOS': [d for d in ms if d > IS_END]}
    return {name: {t: underwater(df[t], ents) for t in df.columns}
            for name, ents in sets.items()}


res = {'data': {'common_start': str(CSTART.date()), 'end': str(END.date()),
                'common_rows': int(len(common)),
                'inceptions': {t: str(raw[t].first_valid_index().date()) for t in TICKERS}},
       'expense_ratios_pct': ER,
       'common': {'periods': period_stats(common),
                  'crisis': crisis_table(common),
                  'underwater': uw_block(common)},
       'pairwise': {}}
for t in ASSETS:
    pw = raw[[t, 'SPY']].dropna()
    res['pairwise'][t] = {'start': str(pw.index[0].date()),
                          'periods': period_stats(pw),
                          'underwater': uw_block(pw)}

# verdicts (pre-declared rule, OOS common window)
oos_crisis = [r for r in res['common']['crisis'] if r['era'] == 'OOS']
spy_oos = res['common']['periods']['OOS']['SPY']
spy_uw = res['common']['underwater']['OOS']['SPY'].get('P_underwater_12m')
res['verdicts'] = {}
for t in ASSETS:
    shal = sum(1 for r in oos_crisis if r[t + '_window_ret'] > r['SPY_window_ret'])
    puw = res['common']['underwater']['OOS'][t].get('P_underwater_12m')
    cost = round(spy_oos['cagr'] - res['common']['periods']['OOS'][t]['cagr'], 2)
    legs = {'oos_windows': len(oos_crisis), 'oos_windows_shallower': shal,
            'majority_shallower': shal > len(oos_crisis) / 2,
            'P_uw_oos': puw, 'P_uw_spy_oos': spy_uw, 'uw_leg': puw <= spy_uw,
            'cagr_cost_oos_pp': cost, 'cheaper_than_moat_h109': cost < MOAT_H109_COST_OOS}
    if legs['majority_shallower'] and legs['uw_leg'] and legs['cheaper_than_moat_h109']:
        v = 'REAL CHEAPER PROTECTION'
    elif not legs['majority_shallower'] and not legs['uw_leg']:
        v = 'FAIL — not protection OOS'
    else:
        v = 'INCONCLUSIVE — mixed / era-conditional legs'
    res['verdicts'][t] = dict(legs, verdict=v)

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(res, f, indent=1, default=str)

# chart: common-window equity curves + drawdown panel, all assets vs SPY
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                             gridspec_kw={'height_ratios': [2, 1]})
for t in TICKERS:
    lw = 1.8 if t == 'SPY' else 1.1
    a1.plot(common.index, common[t] / common[t].iloc[0], label=t, lw=lw)
    a2.plot(common.index, (common[t] / common[t].cummax() - 1) * 100, label=t, lw=lw)
a1.set_title('Defensive ETF alternatives vs SPY — growth of 1.0, common window %s to %s'
             % (CSTART.date(), END.date()))
a1.legend(ncol=3); a1.grid(alpha=.3); a1.set_ylabel('growth of 1.0')
a2.set_ylabel('drawdown %'); a2.grid(alpha=.3); a2.legend(ncol=3)
fig.tight_layout()
os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(res, indent=1, default=str))
