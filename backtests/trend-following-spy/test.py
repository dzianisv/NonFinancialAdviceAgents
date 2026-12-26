"""H-113: "Trend Following" EMA-crossover rule from an Instagram
infographic reel (@ea_forexlab, 2026-12-22,
https://www.instagram.com/reel/DhRmgncR_rD/, "6 Popular Algorithmic
Trading Strategies"; panel 3 of 6. Panel 1, Momentum, was tested
separately as H-111.) Reel footer: "Illustrative signals - Not
backtested results."

Claim as posted: s_t = sign(EMA_fast - EMA_slow) - ride the trend,
LONG when fast EMA is above slow EMA, SHORT when below.

Operationalization (OUR choices, declared before the run - not the reel's):
- Asset: SPY (house test asset). The reel names no asset and no EMA pair.
- PRIMARY variant = long/short exactly as drawn: position = +1 while
  EMA_fast > EMA_slow, -1 while below. Always in the market once the
  slow EMA exists (position 0 before that).
- SECONDARY variant (same suite, reported for every pair): long/flat -
  +1 while EMA_fast > EMA_slow, cash (0%) otherwise. It is a reporting
  variant, NOT part of parameter selection.
- EMA pairs: (fast, slow) in {(10,50), (20,100), (50,200)}. Trial count
  N = 3 parameter sets. Parameter selected on IS only, by the PRIMARY
  variant's IS CAGR (highest; tie -> fewer switches).
- Execution: signal from completed daily close t; position change
  executed at the NEXT day's close (t+1), so the position earning day
  d's return is sig[d-2]. No look-ahead, no same-bar fill.
- Costs: 5 bps per unit position change (a long<->short flip costs
  2 units = 10 bps). 2x sensitivity reported.
- Split (declared before running): IS = 2005-01-03..2021-12-31,
  OOS = 2022-01-01..latest. Headline = OOS.
- Benchmarks: (a) buy-and-hold SPY; (b) random control - the variant's
  own held-position vector permuted within the OOS window (preserves
  exact time-in-market / long-short mix), 5,000 permutations, same cost
  rule; P = fraction of random controls whose OOS total return is below
  the strategy's.
- Episodes: contiguous stretches at one held sign; per-episode return
  = SPY return over the held days in the position's direction, net of
  2 switch legs (for the primary, an episode boundary is a flip).
- Alpha/beta: daily Jensen regression vs SPY; rf schedule per repo
  convention (3% 2005-2020, 4% 2020-2026).
- Verdict (house rules, mechanical, on the PRIMARY variant): FAIL if
  P <= 0.50 OR strategy OOS total return < buy-and-hold OOS total
  return; PASS if P >= 0.95 AND OOS n >= 20 AND strategy beats
  buy-and-hold AND beats random median; else INCONCLUSIVE.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = [(10, 50), (20, 100), (50, 200)]
COST = 0.0005
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
SEED = 113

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


def sign_series(fast, slow):
    ef = px.ewm(span=fast, adjust=False).mean()
    es = px.ewm(span=slow, adjust=False).mean()
    s = np.sign(ef - es)
    s.iloc[:slow] = 0.0  # slow EMA not meaningful yet; stay flat
    return s


def run_variant(fast, slow, long_short=True, cost=COST):
    s = sign_series(fast, slow)
    tgt = s if long_short else s.clip(lower=0.0)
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


def variant_block(fast, slow, long_short, rng):
    held, switches, sret = run_variant(fast, slow, long_short)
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
    _, _, sret2 = run_variant(fast, slow, long_short, cost=2 * COST)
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
    return entry


results = {'claim': 'Trend following: s=sign(EMA_fast-EMA_slow), '
                    'long/short as drawn (reel @ea_forexlab 2026-12-22, '
                    'panel 3); long/flat reported as secondary variant',
           'asset': 'SPY', 'cost_bps_per_leg': 5,
           'trials_N': len(PAIRS), 'ema_pairs': [list(p) for p in PAIRS],
           'data': {'start': str(START.date()), 'end': str(END.date()),
                    'rows': int(len(px)), 'source': 'Yahoo adjclose via yfinance'},
           'periods': {}, 'by_pair': {}}

periods = {'full': (START, END), 'IS': (START, IS_END), 'OOS': (OOS_START, END)}
bh = {p: bh_stats(*periods[p]) for p in periods}
results['buy_and_hold'] = bh

rng = np.random.default_rng(SEED)
for fast, slow in PAIRS:
    key = f'{fast}/{slow}'
    results['by_pair'][key] = {
        'long_short': variant_block(fast, slow, True, rng),
        'long_flat': variant_block(fast, slow, False, rng)}

sel = max(PAIRS, key=lambda pr: (
    results['by_pair'][f'{pr[0]}/{pr[1]}']['long_short']['periods']['IS']['cagr_pct'],
    -results['by_pair'][f'{pr[0]}/{pr[1]}']['long_short']['periods']['IS']['switches']))
results['selected_pair'] = list(sel)
e = results['by_pair'][f'{sel[0]}/{sel[1]}']['long_short']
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
results['verdict_variant'] = 'long_short (primary, as drawn)'
results['verdict_inputs'] = {'P_random_below_strategy_OOS': P,
                             'n_episodes_OOS': n_oos,
                             'beats_buy_and_hold_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

held_s, _, sret_s = run_variant(sel[0], sel[1], True)
_, _, sret_lf = run_variant(sel[0], sel[1], False)
eq_s = (1 + sret_s).cumprod()
eq_lf = (1 + sret_lf).cumprod()
eq_bh = (1 + rets).cumprod()
held_full = held_s.values
rets_v = rets.values
rand_eq = np.empty((500, len(px)))
for i in range(500):
    hp = rng.permutation(held_full)
    sw = np.abs(np.diff(np.concatenate([[0.0], hp])))
    rand_eq[i] = np.cumprod(1 + hp * rets_v - sw * COST)
eq_rand = pd.Series(np.median(rand_eq, axis=0), index=px.index)

lf = results['by_pair'][f'{sel[0]}/{sel[1]}']['long_flat']
ab_f, ab_o = e['alpha_beta']['full'], e['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values, label=f"Strategy L/S {sel[0]}/{sel[1]} (CAGR full "
        f"{e['periods']['full']['cagr_pct']}% / OOS {e['periods']['OOS']['cagr_pct']}%)",
        linewidth=1.4)
ax.plot(eq_lf.index, eq_lf.values, label=f"Secondary long/flat {sel[0]}/{sel[1]} (CAGR full "
        f"{lf['periods']['full']['cagr_pct']}% / OOS {lf['periods']['OOS']['cagr_pct']}%)",
        linewidth=1.1)
ax.plot(eq_bh.index, eq_bh.values, label=f"Buy-and-hold SPY (CAGR full "
        f"{bh['full']['cagr_pct']}% / OOS {bh['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_rand.index, eq_rand.values, label="Random control, same exposure "
        "(median of 500 permutations)", linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_bh.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title(f'H-113: SPY EMA-crossover trend following, {sel[0]}/{sel[1]} '
             f'selected on IS (primary = long/short as drawn)\nVerdict: {verdict}')
ax.annotate(f"alpha/beta vs SPY, primary L/S (Jensen, daily, rf 3% pre-2020 / 4% after): "
            f"full alpha {ab_f['alpha_pct_yr']}%/yr, beta {ab_f['beta']}; "
            f"OOS alpha {ab_o['alpha_pct_yr']}%/yr, beta {ab_o['beta']}",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1 (log scale)')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, which='both', alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
