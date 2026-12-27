"""H-120: "12-month momentum" rule from an Instagram reel by
@italian_founder (Giacomo Ghinelli), posted 2026-12-16
(https://www.instagram.com/reel/DhArJgdox8I/).

Claim as printed on screen: Nasdaq 100, win rate 61%, profit factor
1.64, profitable 8 of 11 years, his backtest 2016-2026 on tick data
with real broker costs. Rule as printed: first of the month - hold it
only if last month closed above the close 12 months earlier; no stop,
no target.

Operationalization (OUR choices, declared before the run):
- Asset: QQQ (Nasdaq 100 proxy). Monthly simulation on month-end
  closes (adjusted).
- Signal at month-end t: hold during month t+1 iff close_t >
  close_{t-12m} (the close 12 month-ends earlier). Position changes
  are effective from month t+1; the switch cost (5 bps, one leg per
  switch) is charged in the first month the new position is held.
  Signal uses completed months only - no look-ahead.
- Costs: 5 bps per switch leg (house floor; his: real broker costs -
  gap noted). This rule switches rarely, so costs are near-irrelevant
  (2x sensitivity still reported). Cash earns 0% (stated).
- Trials N = 1. Rule fully specified by the reel; zero parameters
  selected.
- Split (declared before running): IS = months held Jan 2005..Dec
  2021, OOS = months held Jan 2022..latest. Headline = OOS.
- Claim reproduction (separate from the grade), on HIS window
  (months held Jan 2016..Sep 2026): win rate = share of HOLDING
  months with positive net return; profit factor = sum of positive
  holding-month net returns / |sum of negative|; profitable years =
  calendar years (of 2016..2026, 11) with positive strategy return.
  Declared definitions - his per-trade definitions are not printed.
- Benchmarks: (a) buy-and-hold QQQ; (b) random control - the OOS
  held-month vector permuted (same time-in-market), 5,000 draws,
  switch costs recomputed per draw; P = fraction of random OOS
  totals below the strategy's. (c) SPY buy-and-hold for context and
  alpha/beta.
- Episodes: contiguous held stretches; n for the verdict = OOS
  episodes (holding months also reported).
- Alpha/beta: daily strategy returns (monthly position mapped onto
  daily bars; switch cost booked on the first day of the switch
  month) vs SPY daily, Jensen regression; rf schedule per repo
  convention (5% pre-2005, 3% 2005-2020, 4% after).
- Verdict (house rules, mechanical): FAIL if P <= 0.50 OR strategy
  OOS total < buy-and-hold OOS total; PASS if P >= 0.95 AND OOS
  episodes n >= 20 AND beats buy-and-hold AND beats the random
  median; else INCONCLUSIVE. Max drawdown and time-in-market are
  reported so the drawdown trade-off is visible, per the task spec.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
CLAIM_LO, CLAIM_HI = pd.Timestamp('2016-01-01'), pd.Timestamp('2026-09-30')
SEED = 120

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    out = {}
    for t in ['QQQ', 'SPY']:
        d = yf.download(t, start='2004-01-01', auto_adjust=True, progress=False)
        out[t] = d['Close'][t]
    px = pd.DataFrame(out).dropna()
    px.to_csv(PRICES)
px = pd.read_csv(PRICES, index_col=0, parse_dates=True).dropna()
Q, S = px['QQQ'], px['SPY']
START, END = px.index[0], px.index[-1]
q_rets = Q.pct_change().fillna(0.0)
s_rets = S.pct_change().fillna(0.0)

rf_annual = pd.Series(np.select(
    [px.index < '2005-01-01', px.index < '2020-01-01'], [0.05, 0.03], 0.04),
    index=px.index)
rf_daily = rf_annual / 252.0

# --- monthly frame: month-end closes; a "held month" m earns the
# return from month-end m-1 to month-end m.
me = Q.resample('ME').last().dropna()
me_ret = me.pct_change()
months = me.index[13:]  # first month with a 12m signal + a return
sig = {}
for i in range(13, len(me)):
    sig[me.index[i]] = 1.0 if me.iloc[i - 1] > me.iloc[i - 13] else 0.0
held_m = pd.Series({m: sig[m] for m in months})
raw_m = me_ret.loc[months]


def simulate(held_vec, cost=COST):
    """Monthly net returns for a held vector aligned to `months`."""
    out = {}
    prev = 0.0
    for m in months:
        h = held_vec[m]
        r = h * raw_m[m]
        if h != prev:
            r -= cost * (1 + r)  # one switch leg on the switched capital
        out[m] = float(r)
        prev = h
    return pd.Series(out)


net_m = simulate(held_m)
bh_m = raw_m.copy()  # buy-and-hold monthly returns


def mstats(net, held_vec, lo, hi):
    m = (net.index >= lo) & (net.index <= hi)
    s = net[m]
    eq = (1 + s).cumprod()
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    tot = float(eq.iloc[-1] - 1)
    # episodes = contiguous held stretches (entry month in window)
    eps, in_ep = [], False
    for d in net.index:
        if held_vec[d] == 1.0 and not in_ep:
            in_ep, start = True, d
        elif held_vec[d] == 0.0 and in_ep:
            eps.append(start)
            in_ep = False
    if in_ep:
        eps.append(start)
    eps_in = [e for e in eps if lo <= e <= hi]
    hm = s[held_vec[m] == 1.0]
    wins = hm[hm > 0].sum()
    losses = -hm[hm < 0].sum()
    return {
        'total_ret_pct': round(tot * 100, 2),
        'cagr_pct': round(float((1 + tot) ** (1 / yrs) - 1) * 100, 2),
        'maxdd_pct': round(float((eq / eq.cummax() - 1).min()) * 100, 2),
        'exposure_pct': round(float(held_vec[m].mean()) * 100, 1),
        'holding_months': int((held_vec[m] == 1.0).sum()),
        'episodes_n': len(eps_in),
        'median_holding_month_ret_pct':
            round(float(hm.median()) * 100, 2) if len(hm) else None,
        'win_rate_holding_months_pct':
            round(float((hm > 0).mean()) * 100, 1) if len(hm) else None,
        'profit_factor_holding_months':
            round(float(wins / losses), 2) if losses > 0 else None,
        'switches': int(held_vec[m].diff().abs().fillna(held_vec[m].iloc[0]).sum())}


periods = {'full': (months[0], months[-1]), 'IS': (months[0], IS_END),
           'OOS': (OOS_START, months[-1])}
results = {
    'hypothesis': 'H-120',
    'claim': '12-month momentum, Nasdaq 100: hold only if last month '
             'closed above the close 12 months earlier '
             '(reel @italian_founder 2026-12-16)',
    'claimed_stats': {'win_rate_pct': 61, 'profit_factor': 1.64,
                      'profitable_years': '8 of 11', 'window': '2016-2026 tick, real costs'},
    'asset': 'QQQ', 'cost_bps_per_leg': 5, 'trials_N': 1,
    'data': {'start': str(START.date()), 'end': str(END.date()),
             'rows': int(len(px)), 'source': 'Yahoo adjclose via yfinance'},
    'periods': {}, 'buy_and_hold': {}, 'alpha_beta': {}}

for p, (lo, hi) in periods.items():
    results['periods'][p] = mstats(net_m, held_m, lo, hi)
    results['buy_and_hold'][p] = mstats(bh_m, pd.Series(1.0, index=months), lo, hi)

# daily mapping for alpha/beta + chart
held_d = pd.Series(0.0, index=px.index)
for m in months:
    held_d[(px.index.year == m.year) & (px.index.month == m.month)] = held_m[m]
sw_d = held_d.diff().abs().fillna(0.0)
# book the switch cost on the first held/unheld day of a switch month
sret_d = held_d * q_rets - sw_d * COST


def alpha_beta(sret, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    y = (sret[m] - rf_daily[m]).values
    x = (s_rets[m] - rf_daily[m]).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


for p, (lo, hi) in {'full': (START, END), 'IS': (START, IS_END),
                   'OOS': (OOS_START, END)}.items():
    a, b = alpha_beta(sret_d, lo, hi)
    results['alpha_beta'][p] = {'alpha_pct_yr': a, 'beta': b}

# random control on OOS: permute held months inside the OOS window
rng = np.random.default_rng(SEED)
oos_months = [m for m in months if m >= OOS_START]
held_oos = held_m.loc[oos_months].values.copy()
strat_oos_tot = results['periods']['OOS']['total_ret_pct'] / 100.0
n_perm = 5000
rand_tot = np.empty(n_perm)
for i in range(n_perm):
    hv = pd.Series(rng.permutation(held_oos), index=oos_months)
    full_hv = held_m.copy()
    full_hv.loc[oos_months] = hv.values
    tot = float((1 + simulate(full_hv).loc[oos_months]).prod() - 1)
    rand_tot[i] = tot
P = float(np.mean(rand_tot < strat_oos_tot))
results['random_control_OOS'] = {
    'n_perm': n_perm,
    'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
    'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
    'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
    'P_random_below_strategy': round(P, 4)}

net2 = simulate(held_m, cost=2 * COST)
results['oos_total_ret_2x_cost_pct'] = mstats(net2, held_m, *periods['OOS'])['total_ret_pct']

results['oos_by_year'] = {}
for y in range(2022, months[-1].year + 1):
    lo, hi = pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31')
    results['oos_by_year'][str(y)] = {
        'strategy_total_ret_pct': mstats(net_m, held_m, lo, hi)['total_ret_pct'],
        'bh_total_ret_pct': mstats(bh_m, pd.Series(1.0, index=months), lo, hi)['total_ret_pct']}

# --- claim reproduction on HIS window: held months Jan 2016..Sep 2026
cm = (net_m.index >= CLAIM_LO) & (net_m.index <= CLAIM_HI)
cs = mstats(net_m, held_m, CLAIM_LO, CLAIM_HI)
cy = {}
for y in range(2016, 2027):
    lo, hi = pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31')
    cy[str(y)] = mstats(net_m, held_m, lo, hi)['total_ret_pct']
prof = sum(1 for v in cy.values() if v > 0)
results['claim_reproduction'] = {
    'window': 'held months 2016-01..2026-09',
    'win_rate_holding_months_pct': cs['win_rate_holding_months_pct'],
    'profit_factor_holding_months': cs['profit_factor_holding_months'],
    'profitable_years': f'{prof} of {len(cy)}',
    'holding_months': cs['holding_months'],
    'by_year_ret_pct': cy,
    'note': 'Definitions declared in test.py docstring: win rate / PF '
            'over completed holding months; his per-trade definitions '
            'are not printed in the reel'}

n_oos = results['periods']['OOS']['episodes_n']
beats_bh = (results['periods']['OOS']['total_ret_pct'] >
            results['buy_and_hold']['OOS']['total_ret_pct'])
beats_rand = strat_oos_tot * 100 > results['random_control_OOS']['median_total_ret_pct']
if P <= 0.50 or not beats_bh:
    verdict = 'FAIL'
elif P >= 0.95 and n_oos >= 20 and beats_rand:
    verdict = 'PASS'
else:
    verdict = 'INCONCLUSIVE'
results['verdict'] = verdict
results['verdict_inputs'] = {'P_random_below_strategy_OOS': round(P, 4),
                             'n_episodes_OOS': n_oos,
                             'beats_buy_and_hold_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

# --- chart (daily equity)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eq_s = (1 + sret_d).cumprod()
eq_q = (1 + q_rets).cumprod()
eq_spy = (1 + s_rets).cumprod()
ab_f, ab_o = results['alpha_beta']['full'], results['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values,
        label=f"Strategy 12M momentum QQQ (CAGR full "
              f"{results['periods']['full']['cagr_pct']}% / OOS "
              f"{results['periods']['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_q.index, eq_q.values,
        label=f"Buy-and-hold QQQ (CAGR full "
              f"{results['buy_and_hold']['full']['cagr_pct']}% / OOS "
              f"{results['buy_and_hold']['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_spy.index, eq_spy.values, label='S&P 500 (SPY buy-and-hold)',
        linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_q.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title('H-120: QQQ 12-month momentum (hold only if close > close '
             f'12m ago)\nVerdict: {verdict}')
ax.annotate(f"alpha/beta vs SPY (Jensen, daily, rf 5% pre-2005 / 3% 2005-2020 / 4% after): "
            f"full alpha {ab_f['alpha_pct_yr']}%/yr, beta {ab_f['beta']}; "
            f"OOS alpha {ab_o['alpha_pct_yr']}%/yr, beta {ab_o['beta']}",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1 (log scale)')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, which='both', alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
