"""H-114: "Pairs Trading" spread rule from an Instagram infographic
reel (@ea_forexlab, 2026-12-22, https://www.instagram.com/reel/DhRmgncR_rD/,
"6 Popular Algorithmic Trading Strategies"; panel 4 of 6. Panel 1,
Momentum, was tested separately as H-111.) Reel footer: "Illustrative
signals - Not backtested results."

Claim as posted: s_t = ln P^A - beta * ln P^B; trade the spread's
z-score - long the spread when it is cheap (z < -2), short when rich
(z > +2), exit when it returns to the mean.

Operationalization (OUR choices, declared before the run - not the reel's):
- Pair: KO vs PEP (the classic liquid pair). The reel names no pair,
  no beta window, no z window - all are ours. Trial count N = 1 (one
  pair, one fixed spec; nothing selected on IS, so no selection step).
- beta: OLS slope of ln KO on ln PEP over the trailing 252 trading
  days, refit monthly - at the first trading day of each month beta is
  re-estimated from the 252 closes ending the previous trading day and
  held fixed for the month. No look-ahead.
- Spread s_t uses the beta in force on day t. z_t = (s_t - mean)/std
  of s over the trailing 60 trading days ending at t.
- State machine at close t: flat and z < -2 -> long spread; flat and
  z > +2 -> short spread; long spread exits when z >= 0; short spread
  exits when z <= 0. Dollar-neutral: long spread = +0.50 of equity in
  KO, -0.50 in PEP (gross 1.0); short spread = the mirror. Cash (0%)
  otherwise.
- Execution: signal from completed daily close t; position change
  executed at the NEXT day's close (t+1), so the weights earning day
  d's returns are tgt[d-2]. No look-ahead, no same-bar fill.
- Costs: 5 bps per leg per unit weight change - daily cost =
  5 bps * (|dW_KO| + |dW_PEP|); entering or exiting a position costs
  5 bps of equity in total, a direct flip 10 bps. 2x sensitivity.
- Split (declared before running): IS = 2005-01-03..2021-12-31,
  OOS = 2022-01-01..latest. Headline = OOS.
- Benchmarks: (a) buy-and-hold 50/50 KO+PEP (0.50 of capital in each
  at the start of the measured period, weights drift); (b) random
  control - the strategy's own held spread-sign vector (+1/-1/0)
  permuted within the OOS window (preserves exact exposure mix),
  weights rebuilt from the permuted signs, 5,000 permutations, same
  cost rule; P = fraction of random controls whose OOS total return
  is below the strategy's. Buy-and-hold SPY is reported as context
  and is the alpha/beta reference.
- Episodes: contiguous held stretches; per-episode return = the
  strategy's net daily returns compounded from the first held day
  through the exit day (so entry and exit costs are both inside).
- Alpha/beta: daily Jensen regression vs SPY; rf schedule per repo
  convention (3% 2005-2020, 4% 2020-2026).
- Verdict (house rules, mechanical): FAIL if P <= 0.50 OR strategy OOS
  total return < buy-and-hold 50/50 OOS total return; PASS if
  P >= 0.95 AND OOS n >= 20 AND strategy beats buy-and-hold 50/50 AND
  beats random median; else INCONCLUSIVE.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
BETA_WIN, Z_WIN = 252, 60
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
SEED = 114

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    d = yf.download(['KO', 'PEP', 'SPY'], start='2005-01-01',
                    auto_adjust=True, progress=False)
    close = d['Close'][['KO', 'PEP', 'SPY']].dropna()
    close.to_csv(PRICES)
df = pd.read_csv(PRICES, index_col=0, parse_dates=True).dropna()
ko, pep, spy = df['KO'], df['PEP'], df['SPY']
START, END = df.index[0], df.index[-1]
rko, rpep, rspy = (s.pct_change().fillna(0.0) for s in (ko, pep, spy))

rf_annual = pd.Series(np.where(df.index < '2020-01-01', 0.03, 0.04),
                      index=df.index)
rf_daily = rf_annual / 252.0

# --- beta in force: refit on the first trading day of each month from
# the 252 closes ending the previous trading day (levels regression).
lnA, lnB = np.log(ko.values), np.log(pep.values)
months = df.index.to_period('M')
first_of_month = np.where(np.r_[True, months[1:] != months[:-1]])[0]
beta_in_force = np.full(len(df), np.nan)
cur = np.nan
fi = 0
for t in range(len(df)):
    if fi < len(first_of_month) and t == first_of_month[fi]:
        fi += 1
        if t >= BETA_WIN:
            x = lnB[t - BETA_WIN:t]
            y = lnA[t - BETA_WIN:t]
            cur = float(np.cov(x, y, ddof=1)[0, 1] / np.var(x, ddof=1))
    beta_in_force[t] = cur
spread = pd.Series(lnA - beta_in_force * lnB, index=df.index)
mu = spread.rolling(Z_WIN).mean()
sd = spread.rolling(Z_WIN).std()
z = (spread - mu) / sd


def target_signs():
    tgt = np.zeros(len(df))
    state = 0.0
    zv = z.values
    for t in range(len(df)):
        if np.isnan(zv[t]):
            tgt[t] = 0.0
            continue
        if state == 0.0:
            if zv[t] < -2.0:
                state = 1.0
            elif zv[t] > 2.0:
                state = -1.0
        elif state == 1.0 and zv[t] >= 0.0:
            state = 0.0
        elif state == -1.0 and zv[t] <= 0.0:
            state = 0.0
        tgt[t] = state
    return pd.Series(tgt, index=df.index)


def weights_from_signs(signs):
    wA = 0.5 * signs
    wB = -0.5 * signs
    return wA, wB


def run_from_signs(signs, cost=COST):
    wA_t, wB_t = weights_from_signs(signs)
    wA = wA_t.shift(2).fillna(0.0)  # decided close t, executed close t+1
    wB = wB_t.shift(2).fillna(0.0)
    chg = (wA.diff().abs().fillna(0.0) + wB.diff().abs().fillna(0.0))
    sret = wA * rko + wB * rpep - chg * cost
    return wA, wB, chg, sret


tgt = target_signs()
wA, wB, chg, sret = run_from_signs(tgt)
held_sign = np.sign(wA)


def episodes():
    out = []
    idx = df.index
    hv = held_sign.values
    sr = sret.values
    t = 0
    while t < len(idx):
        if hv[t] != 0.0:
            start = t
            while t < len(idx) and hv[t] == hv[start]:
                t += 1
            end = min(t, len(idx) - 1)  # include the exit day's cost
            prod = float(np.prod(1 + sr[start:end + 1]) - 1)
            out.append((idx[start], idx[end], prod))
        else:
            t += 1
    return out


def period_stats(s, gross, change, lo, hi):
    m = (s.index >= lo) & (s.index <= hi)
    seg = s[m]
    eq = (1 + seg).cumprod()
    yrs = (seg.index[-1] - seg.index[0]).days / 365.25
    tot = float(eq.iloc[-1] - 1)
    out = {
        'total_ret_pct': round(tot * 100, 2),
        'cagr_pct': round(float((1 + tot) ** (1 / yrs) - 1) * 100, 2),
        'maxdd_pct': round(float((eq / eq.cummax() - 1).min()) * 100, 2),
        'vol_pct': round(float(seg.std() * np.sqrt(252)) * 100, 2),
        'exposure_pct': round(float(gross[m].mean()) * 100, 1),
        'trade_days': int((change[m] > 0).sum()),
        'cost_units': round(float(change[m].sum()), 2),
    }
    exc = seg - rf_daily.reindex(seg.index)
    sharpe = float(exc.mean() / exc.std() * np.sqrt(252)) if exc.std() > 0 else 0.0
    out['sharpe_rf_sched'] = round(sharpe, 2)
    return out


def alpha_beta(s, lo, hi):
    m = (s.index >= lo) & (s.index <= hi)
    y = (s[m] - rf_daily[m]).values
    x = (rspy[m] - rf_daily[m]).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


gross = wA.abs() + wB.abs()
periods = {'full': (START, END), 'IS': (START, IS_END), 'OOS': (OOS_START, END)}

# buy-and-hold 50/50: 0.50 of capital in each asset at the START of
# the measured period, weights drift inside the period. The equity
# path is rebuilt (re-based) per period so IS/OOS/full each measure a
# fresh 50/50 started at that period's first close.
eq5050 = 0.5 * ko / ko.iloc[0] + 0.5 * pep / pep.iloc[0]  # full-period path (chart)
ones = pd.Series(1.0, index=df.index)
zero = pd.Series(0.0, index=df.index)


def bh_pair_stats(lo, hi):
    pre = df.index[df.index < lo]
    base = pre[-1] if len(pre) else lo
    seg_idx = df.index[(df.index >= base) & (df.index <= hi)]
    eq = 0.5 * ko.loc[seg_idx] / ko.loc[base] + \
        0.5 * pep.loc[seg_idx] / pep.loc[base]
    r = eq.pct_change().fillna(0.0)
    r = r[r.index >= lo]
    return period_stats(r, pd.Series(1.0, index=r.index),
                        pd.Series(0.0, index=r.index), lo, hi)


def spy_stats(lo, hi):
    return period_stats(rspy, ones, zero, lo, hi)


results = {'claim': 'Pairs trading: s=lnP_KO - beta*lnP_PEP, beta '
                    'trailing 252d refit monthly, z over 60d; long '
                    'spread z<-2, short z>+2, exit at z=0; dollar-neutral '
                    '(reel @ea_forexlab 2026-12-22, panel 4; pair and '
                    'windows are our choices)',
           'assets': ['KO', 'PEP'], 'cost_bps_per_leg': 5,
           'trials_N': 1,
           'data': {'start': str(START.date()), 'end': str(END.date()),
                    'rows': int(len(df)), 'source': 'Yahoo adjclose via yfinance'},
           'strategy': {}, 'buy_and_hold_5050': {}, 'buy_and_hold_spy': {}}

eps = episodes()
strat = {'periods': {}, 'alpha_beta': {}, 'episodes': {}}
for p, (lo, hi) in periods.items():
    strat['periods'][p] = period_stats(sret, gross, chg, lo, hi)
    a, b = alpha_beta(sret, lo, hi)
    strat['alpha_beta'][p] = {'alpha_pct_yr': a, 'beta_vs_spy': b}
    pe = [e for e in eps if lo <= e[0] <= hi]
    er = [e[2] for e in pe]
    strat['episodes'][p] = {
        'n': len(pe),
        'median_ret_pct': round(float(np.median(er)) * 100, 2) if er else None,
        'mean_ret_pct': round(float(np.mean(er)) * 100, 2) if er else None,
        'win_rate_pct': round(float(np.mean([x > 0 for x in er])) * 100, 1) if er else None}
results['strategy'] = strat
results['buy_and_hold_5050'] = {p: bh_pair_stats(*periods[p]) for p in periods}
results['buy_and_hold_spy'] = {p: spy_stats(*periods[p]) for p in periods}

rng = np.random.default_rng(SEED)
m = (df.index >= OOS_START)
sign_oos = held_sign[m].values.copy()
n_perm = 5000
rand_tot = np.empty(n_perm)
for i in range(n_perm):
    sp = rng.permutation(sign_oos)
    wA_p = (0.5 * sp)
    wB_p = (-0.5 * sp)
    chg_p = np.abs(np.diff(np.concatenate([[0.0], wA_p]))) + \
        np.abs(np.diff(np.concatenate([[0.0], wB_p])))
    sr_p = wA_p * rko[m].values + wB_p * rpep[m].values - chg_p * COST
    rand_tot[i] = np.prod(1 + sr_p) - 1
strat_oos_tot = strat['periods']['OOS']['total_ret_pct'] / 100.0
results['random_control_OOS'] = {
    'n_perm': n_perm,
    'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
    'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
    'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
    'P_random_below_strategy': round(float(np.mean(rand_tot < strat_oos_tot)), 4)}

_, _, _, sret2 = run_from_signs(tgt, cost=2 * COST)
results['oos_total_ret_2x_cost_pct'] = period_stats(
    sret2, gross, chg, *periods['OOS'])['total_ret_pct']
results['oos_by_year'] = {}
for y in range(2022, END.year + 1):
    lo, hi = pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31')
    if hi < OOS_START or lo > END:
        continue
    results['oos_by_year'][str(y)] = {
        'strategy_total_ret_pct': period_stats(sret, gross, chg, lo, hi)['total_ret_pct'],
        'bh5050_total_ret_pct': bh_pair_stats(lo, hi)['total_ret_pct'],
        'spy_total_ret_pct': spy_stats(lo, hi)['total_ret_pct']}

P = results['random_control_OOS']['P_random_below_strategy']
n_oos = strat['episodes']['OOS']['n']
beats_bh = (strat['periods']['OOS']['total_ret_pct'] >
            results['buy_and_hold_5050']['OOS']['total_ret_pct'])
beats_rand = (strat['periods']['OOS']['total_ret_pct'] >
              results['random_control_OOS']['median_total_ret_pct'])
if P <= 0.50 or not beats_bh:
    verdict = 'FAIL'
elif P >= 0.95 and n_oos >= 20 and beats_rand:
    verdict = 'PASS'
else:
    verdict = 'INCONCLUSIVE'
results['verdict'] = verdict
results['verdict_inputs'] = {'P_random_below_strategy_OOS': P,
                             'n_episodes_OOS': n_oos,
                             'beats_buy_and_hold_5050_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eq_s = (1 + sret).cumprod()
eq_spy = (1 + rspy).cumprod()
rand_eq = np.empty((500, len(df)))
sign_full = held_sign.values
for i in range(500):
    sp = rng.permutation(sign_full)
    wA_p, wB_p = 0.5 * sp, -0.5 * sp
    chg_p = np.abs(np.diff(np.concatenate([[0.0], wA_p]))) + \
        np.abs(np.diff(np.concatenate([[0.0], wB_p])))
    sr_p = wA_p * rko.values + wB_p * rpep.values - chg_p * COST
    rand_eq[i] = np.cumprod(1 + sr_p)
eq_rand = pd.Series(np.median(rand_eq, axis=0), index=df.index)

ab_f = strat['alpha_beta']['full']
ab_o = strat['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values, label=f"Pairs KO/PEP strategy (CAGR full "
        f"{strat['periods']['full']['cagr_pct']}% / OOS {strat['periods']['OOS']['cagr_pct']}%)",
        linewidth=1.4)
ax.plot(eq5050.index, eq5050.values, label=f"Buy-and-hold 50/50 KO+PEP (CAGR full "
        f"{results['buy_and_hold_5050']['full']['cagr_pct']}% / OOS "
        f"{results['buy_and_hold_5050']['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_spy.index, eq_spy.values, label=f"Buy-and-hold SPY (CAGR full "
        f"{results['buy_and_hold_spy']['full']['cagr_pct']}% / OOS "
        f"{results['buy_and_hold_spy']['OOS']['cagr_pct']}%)", linewidth=1.1)
ax.plot(eq_rand.index, eq_rand.values, label="Random control, same exposure "
        "(median of 500 permutations)", linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_spy.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title(f'H-114: KO/PEP pairs trading (spread z, beta 252d monthly refit)\n'
             f'Verdict: {verdict}')
ax.annotate(f"alpha/beta vs SPY (Jensen, daily, rf 3% pre-2020 / 4% after): "
            f"full alpha {ab_f['alpha_pct_yr']}%/yr, beta {ab_f['beta_vs_spy']}; "
            f"OOS alpha {ab_o['alpha_pct_yr']}%/yr, beta {ab_o['beta_vs_spy']}",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1 (log scale)')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, which='both', alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
