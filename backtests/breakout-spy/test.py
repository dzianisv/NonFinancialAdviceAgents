"""H-115: "Breakout" rule from an Instagram infographic reel
(@ea_forexlab, 2026-12-22, https://www.instagram.com/reel/DhRmgncR_rD/,
"6 Popular Algorithmic Trading Strategies"; panel 5 of 6. Panel 1,
Momentum, was tested separately as H-111.) Reel footer: "Illustrative
signals - Not backtested results."

Claim as posted: enter when price breaks above the prior range high
(close > max close of the prior n days); the panel draws an "Exit"
level below but names no exit rule and no n.

Operationalization (OUR choices, declared before the run - not the reel's):
- Asset: SPY (house test asset). The reel names no asset and no n.
- Entry (at close t, long/flat): flat and close_t > max(close of the
  prior n days, t-n..t-1) -> long.
- Exit (OUR choice, Donchian-style, declared): long and close_t <
  min(close of the prior m days, t-m..t-1) -> flat, with m = n//2
  (n=20 -> 10, n=55 -> 27, n=100 -> 50). The reel shows only an
  "Exit" level; this exit rule is ours.
- Windows: n in {20, 55, 100}. Trial count N = 3. Parameter selected
  on IS only (highest IS CAGR; tie -> fewer switches).
- Execution: signal from completed daily close t; position change
  executed at the NEXT day's close (t+1), so the position earning day
  d's return is sig[d-2]. Entry/exit comparisons use only closes
  strictly before t. No look-ahead, no same-bar fill.
- Costs: 5 bps per switch leg. 2x sensitivity reported. Cash (0%)
  while flat.
- Split (declared before running): IS = 2005-01-03..2021-12-31,
  OOS = 2022-01-01..latest. Headline = OOS.
- Benchmarks: (a) buy-and-hold SPY; (b) random control - the
  strategy's own held-position vector permuted within the OOS window
  (preserves exact time-in-market), 5,000 permutations, same cost
  rule; P = fraction of random controls whose OOS total return is
  below the strategy's.
- Episodes: contiguous held==1 stretches; per-episode return = SPY
  return over the held days net of 2 switch legs (10 bps).
- Alpha/beta: daily Jensen regression vs SPY; rf schedule per repo
  convention (3% 2005-2020, 4% 2020-2026).
- Verdict (house rules, mechanical): FAIL if P <= 0.50 OR strategy
  OOS total return < buy-and-hold OOS total return; PASS if
  P >= 0.95 AND OOS n >= 20 AND strategy beats buy-and-hold AND beats
  random median; else INCONCLUSIVE.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
NS = [20, 55, 100]
COST = 0.0005
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
SEED = 115

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    d = yf.download('SPY', start='2005-01-01', auto_adjust=True,
                    progress=False)
    close = d['Close']
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close = close.dropna()
    close.rename('SPY').to_csv(PRICES)
px = pd.read_csv(PRICES, index_col=0, parse_dates=True)['SPY'].dropna()
START, END = px.index[0], px.index[-1]
rets = px.pct_change().fillna(0.0)

rf_annual = pd.Series(np.where(px.index < '2020-01-01', 0.03, 0.04),
                      index=px.index)
rf_daily = rf_annual / 252.0


def target_positions(n):
    m = n // 2
    hi = px.rolling(n).max().shift(1)   # max of prior n closes
    lo = px.rolling(m).min().shift(1)   # min of prior m closes
    tgt = np.zeros(len(px))
    state = 0.0
    pv, hv, lv = px.values, hi.values, lo.values
    for t in range(len(px)):
        if np.isnan(hv[t]):
            tgt[t] = 0.0
            continue
        if state == 0.0 and pv[t] > hv[t]:
            state = 1.0
        elif state == 1.0 and not np.isnan(lv[t]) and pv[t] < lv[t]:
            state = 0.0
        tgt[t] = state
    return pd.Series(tgt, index=px.index)


def run_strategy(n, cost=COST):
    tgt = target_positions(n)
    held = tgt.shift(2).fillna(0.0)  # decided close t, executed close t+1
    switches = held.diff().abs().fillna(0.0)
    sret = held * rets - switches * cost
    return held, switches, sret


def episodes(held, cost=COST):
    out = []
    idx = held.index
    hv = held.values
    t = 0
    while t < len(idx):
        if hv[t] != 0.0:
            start = t
            prod = 1.0
            while t < len(idx) and hv[t] == hv[start]:
                prod *= (1 + hv[t] * rets.iloc[t])
                t += 1
            out.append((idx[start], idx[t - 1],
                        float(prod * (1 - cost) ** 2 - 1)))
        else:
            t += 1
    return out


def period_stats(sret, held, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    s = sret[m]
    eq = (1 + s).cumprod()
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    tot = float(eq.iloc[-1] - 1)
    out = {
        'total_ret_pct': round(tot * 100, 2),
        'cagr_pct': round(float((1 + tot) ** (1 / yrs) - 1) * 100, 2),
        'maxdd_pct': round(float((eq / eq.cummax() - 1).min()) * 100, 2),
        'vol_pct': round(float(s.std() * np.sqrt(252)) * 100, 2),
        'exposure_pct': round(float(held[m].abs().mean()) * 100, 1),
        'switches': int(held[m].diff().abs().fillna(0).sum()),
    }
    exc = s - rf_daily[m]
    sharpe = float(exc.mean() / exc.std() * np.sqrt(252)) if exc.std() > 0 else 0.0
    out['sharpe_rf_sched'] = round(sharpe, 2)
    return out


def alpha_beta(sret, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    y = (sret[m] - rf_daily[m]).values
    x = (rets[m] - rf_daily[m]).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


def bh_stats(lo, hi):
    m = (rets.index >= lo) & (rets.index <= hi)
    return period_stats(rets, pd.Series(1.0, index=rets.index), lo, hi)


results = {'claim': 'Breakout: enter on close above max close of '
                    'prior n days; exit (our choice) on close below '
                    'min close of prior n//2 days (reel @ea_forexlab '
                    '2026-12-22, panel 5)',
           'asset': 'SPY', 'cost_bps_per_leg': 5,
           'trials_N': len(NS), 'windows_n': NS,
           'exit_windows_m': [n // 2 for n in NS],
           'data': {'start': str(START.date()), 'end': str(END.date()),
                    'rows': int(len(px)), 'source': 'Yahoo adjclose via yfinance'},
           'periods': {}, 'by_n': {}}

periods = {'full': (START, END), 'IS': (START, IS_END), 'OOS': (OOS_START, END)}
bh = {p: bh_stats(*periods[p]) for p in periods}
results['buy_and_hold'] = bh

rng = np.random.default_rng(SEED)
for n in NS:
    held, switches, sret = run_strategy(n)
    eps = episodes(held)
    entry = {'periods': {}, 'alpha_beta': {}, 'episodes': {}}
    for p, (lo, hi) in periods.items():
        entry['periods'][p] = period_stats(sret, held, lo, hi)
        a, b = alpha_beta(sret, lo, hi)
        entry['alpha_beta'][p] = {'alpha_pct_yr': a, 'beta': b}
        pe = [e for e in eps if lo <= e[0] <= hi]
        er = [e[2] for e in pe]
        entry['episodes'][p] = {
            'n': len(pe),
            'median_ret_pct': round(float(np.median(er)) * 100, 2) if er else None,
            'mean_ret_pct': round(float(np.mean(er)) * 100, 2) if er else None,
            'win_rate_pct': round(float(np.mean([x > 0 for x in er])) * 100, 1) if er else None}
    m = (held.index >= OOS_START)
    held_oos = held[m].values.copy()
    rets_oos = rets[m].values
    n_perm = 5000
    rand_tot = np.empty(n_perm)
    for i in range(n_perm):
        hp = rng.permutation(held_oos)
        sw = np.abs(np.diff(np.concatenate([[0.0], hp])))
        sr = hp * rets_oos - sw * COST
        rand_tot[i] = np.prod(1 + sr) - 1
    strat_oos_tot = entry['periods']['OOS']['total_ret_pct'] / 100.0
    entry['random_control_OOS'] = {
        'n_perm': n_perm,
        'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
        'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
        'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
        'P_random_below_strategy': round(float(np.mean(rand_tot < strat_oos_tot)), 4)}
    _, _, sret2 = run_strategy(n, cost=2 * COST)
    entry['oos_total_ret_2x_cost_pct'] = period_stats(
        sret2, held, *periods['OOS'])['total_ret_pct']
    entry['oos_by_year'] = {}
    for y in range(2022, END.year + 1):
        lo, hi = pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y}-12-31')
        if hi < OOS_START or lo > END:
            continue
        entry['oos_by_year'][str(y)] = {
            'strategy_total_ret_pct': period_stats(sret, held, lo, hi)['total_ret_pct'],
            'bh_total_ret_pct': bh_stats(lo, hi)['total_ret_pct']}
    results['by_n'][str(n)] = entry

sel = max(NS, key=lambda n: (results['by_n'][str(n)]['periods']['IS']['cagr_pct'],
                             -results['by_n'][str(n)]['periods']['IS']['switches']))
results['selected_n'] = sel
e = results['by_n'][str(sel)]
P = e['random_control_OOS']['P_random_below_strategy']
n_oos = e['episodes']['OOS']['n']
beats_bh = e['periods']['OOS']['total_ret_pct'] > bh['OOS']['total_ret_pct']
beats_rand = (e['periods']['OOS']['total_ret_pct'] >
              e['random_control_OOS']['median_total_ret_pct'])
if P <= 0.50 or not beats_bh:
    verdict = 'FAIL'
elif P >= 0.95 and n_oos >= 20 and beats_rand:
    verdict = 'PASS'
else:
    verdict = 'INCONCLUSIVE'
results['verdict'] = verdict
results['verdict_inputs'] = {'P_random_below_strategy_OOS': P,
                             'n_episodes_OOS': n_oos,
                             'beats_buy_and_hold_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

held_s, _, sret_s = run_strategy(sel)
eq_s = (1 + sret_s).cumprod()
eq_bh = (1 + rets).cumprod()
held_full = held_s.values
rets_v = rets.values
rand_eq = np.empty((500, len(px)))
for i in range(500):
    hp = rng.permutation(held_full)
    sw = np.abs(np.diff(np.concatenate([[0.0], hp])))
    rand_eq[i] = np.cumprod(1 + hp * rets_v - sw * COST)
eq_rand = pd.Series(np.median(rand_eq, axis=0), index=px.index)

ab_f, ab_o = e['alpha_beta']['full'], e['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values, label=f"Strategy n={sel} (CAGR full "
        f"{e['periods']['full']['cagr_pct']}% / OOS {e['periods']['OOS']['cagr_pct']}%)",
        linewidth=1.4)
ax.plot(eq_bh.index, eq_bh.values, label=f"Buy-and-hold SPY (CAGR full "
        f"{bh['full']['cagr_pct']}% / OOS {bh['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_rand.index, eq_rand.values, label="Random control, same exposure "
        "(median of 500 permutations)", linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_bh.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title(f'H-115: SPY Donchian breakout rule (enter > prior {sel}d high, '
             f'exit < prior {sel // 2}d low), n={sel} selected on IS\nVerdict: {verdict}')
ax.annotate(f"alpha/beta vs SPY (Jensen, daily, rf 3% pre-2020 / 4% after): "
            f"full alpha {ab_f['alpha_pct_yr']}%/yr, beta {ab_f['beta']}; "
            f"OOS alpha {ab_o['alpha_pct_yr']}%/yr, beta {ab_o['beta']}",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1 (log scale)')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, which='both', alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
