"""H-118: "Turnaround Tuesday" rule from an Instagram reel by
@italian_founder (Giacomo Ghinelli), posted 2026-12-16
(https://www.instagram.com/reel/DhArJgdox8I/).

Claim as printed on screen: US30, win rate 68%, profit factor 1.19,
profitable 9 of 11 years, his backtest 2016-2026 on tick data with real
broker costs. Rules as printed: Monday from 09:30, track the high and
low of the first six hourly bars; buy Tuesday at 09:30; stop on the
other side; no target. The reel does NOT print an exit rule or any
Monday-direction condition.

Operationalization (OUR choices, declared before the run):
- Asset: DIA daily bars (US30 proxy; he trades the index/CFD).
- "Monday's first six hourly bars" range is approximated by Monday's
  full DAILY high/low (declared - daily bars are what free data
  gives; the first-six-hours range is narrower, so our stop is wider
  than his). If Monday is a holiday, the previous trading session
  stands in for Monday.
- PRIMARY (as printed): buy EVERY Tuesday at the open. Stop = Monday's
  daily low. Exit: if Tuesday's low <= stop, exit at the stop (at the
  open if Tuesday gaps below it); otherwise exit at Tuesday's close
  (the exit the reel leaves unprinted - declared as our choice; "no
  target" is honored: no profit target anywhere).
- SECONDARY (1 extra trial, disclosed): the classic Turnaround
  Tuesday variant - buy only after a down Monday (Monday close <
  Friday close). Trial count N = 2.
- Costs: 5 bps per leg (entry + exit/stop), house floor; his claim
  used real broker costs - gap noted. Sensitivity at 10 bps/leg on the
  primary. Cash earns 0% (stated).
- Split (declared before running): IS = trades exiting
  2005-01-03..2021-12-31, OOS = exits >= 2022-01-01. Headline = OOS.
- Claim reproduction (separate from the grade): win rate, profit
  factor, profitable years on HIS window 2016-01-04..2026-09-26,
  primary variant (the one matching the printed rules).
- Benchmarks: (a) buy-and-hold DIA; (b) random control - the same
  trade machinery (buy at open, stop at prior session's low, exit at
  close/stop) run on the same NUMBER of randomly chosen non-Tuesday
  trading days in the window, 5,000 draws; P = fraction of random
  total returns below the strategy's. This matches trade count and
  stop mechanics, isolating the Tuesday choice itself.
- Trades: one Tuesday = one trade. Win rate / PF from per-trade net
  returns. n for the verdict = OOS trades.
- Alpha/beta: daily strategy returns (trade return booked on the
  Tuesday, 0 elsewhere) vs SPY daily returns, Jensen regression;
  rf schedule per repo convention (5% pre-2005, 3% 2005-2020, 4%
  after).
- Verdict (house rules, mechanical, on the PRIMARY): FAIL if
  P <= 0.50 OR strategy OOS total < buy-and-hold OOS total (losing
  to buy-and-hold = failing as a return strategy); PASS if
  P >= 0.95 AND OOS n >= 20 AND beats buy-and-hold AND beats the
  random median; else INCONCLUSIVE.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
CLAIM_LO, CLAIM_HI = pd.Timestamp('2016-01-04'), pd.Timestamp('2026-09-26')
SEED = 118

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    out = {}
    for t in ['DIA', 'SPY']:
        d = yf.download(t, start='2005-01-01', auto_adjust=True, progress=False)
        out[t] = pd.DataFrame({c: d[c][t] for c in ['Open', 'High', 'Low', 'Close']})
    dia = out['DIA'].dropna()
    spy_close = out['SPY']['Close'].reindex(dia.index).ffill()
    dia['SPY'] = spy_close
    dia.to_csv(PRICES)
df = pd.read_csv(PRICES, index_col=0, parse_dates=True).dropna()
O, H, L, C = df['Open'], df['High'], df['Low'], df['Close']
SPY = df['SPY']
START, END = df.index[0], df.index[-1]
rets = C.pct_change().fillna(0.0)
spy_rets = SPY.pct_change().fillna(0.0)

rf_annual = pd.Series(np.select(
    [df.index < '2005-01-01', df.index < '2020-01-01'], [0.05, 0.03], 0.04),
    index=df.index)
rf_daily = rf_annual / 252.0

idx = df.index
wd = np.array(idx.day_of_week)  # Mon=0 ... Tue=1
Ov, Hv, Lv, Cv = O.values, H.values, L.values, C.values


def make_trade(i, cost=COST):
    """Buy at open of day i, stop = low of day i-1, exit close/stop."""
    entry = Ov[i]
    stop = Lv[i - 1]
    if Lv[i] <= stop:
        exit_px = min(entry, stop)  # gap below stop -> out at the open
        stopped = True
    else:
        exit_px = Cv[i]
        stopped = False
    net = exit_px / entry * (1 - cost) ** 2 - 1
    return {'date': idx[i], 'net_ret': float(net), 'stopped': stopped}


def build_trades(variant, cost=COST):
    tr = []
    for i in range(2, len(df)):
        if wd[i] != 1:  # Tuesdays only
            continue
        if variant == 'down_monday':
            # Monday = previous session (i-1); its "Friday" = i-2
            if not (Cv[i - 1] < Cv[i - 2]):
                continue
        tr.append(make_trade(i, cost))
    return tr


def trade_stats(tr):
    if not tr:
        return {'n': 0, 'median_ret_pct': None, 'win_rate_pct': None,
                'profit_factor': None, 'total_ret_pct': 0.0,
                'stopped_pct': None}
    r = np.array([t['net_ret'] for t in tr])
    wins = r[r > 0].sum()
    losses = -r[r < 0].sum()
    return {
        'n': len(tr),
        'median_ret_pct': round(float(np.median(r)) * 100, 2),
        'win_rate_pct': round(float(np.mean(r > 0)) * 100, 1),
        'profit_factor': round(float(wins / losses), 2) if losses > 0 else None,
        'total_ret_pct': round(float(np.prod(1 + r) - 1) * 100, 2),
        'stopped_pct': round(float(np.mean([t['stopped'] for t in tr])) * 100, 1)}


def daily_series(tr):
    s = pd.Series(0.0, index=idx)
    for t in tr:
        s.loc[t['date']] = t['net_ret']
    return s


def period_stats(sret, bench_rets, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    s = sret[m]
    eq = (1 + s).cumprod()
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    tot = float(eq.iloc[-1] - 1)
    exc = s - rf_daily[m]
    return {
        'total_ret_pct': round(tot * 100, 2),
        'cagr_pct': round(float((1 + tot) ** (1 / yrs) - 1) * 100, 2),
        'maxdd_pct': round(float((eq / eq.cummax() - 1).min()) * 100, 2),
        'sharpe_rf_sched': round(
            float(exc.mean() / exc.std() * np.sqrt(252)) if exc.std() > 0 else 0.0, 2)}


def alpha_beta(sret, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    y = (sret[m] - rf_daily[m]).values
    x = (spy_rets[m] - rf_daily[m]).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


def bh_stats(lo, hi):
    return period_stats(rets, rets, lo, hi)


def year_returns(sret, lo, hi):
    out = {}
    for y in range(lo.year, hi.year + 1):
        a, b = max(lo, pd.Timestamp(f'{y}-01-01')), min(hi, pd.Timestamp(f'{y}-12-31'))
        m = (sret.index >= a) & (sret.index <= b)
        if m.sum() > 0:
            out[str(y)] = round(float((1 + sret[m]).prod() - 1) * 100, 2)
    return out


periods = {'full': (START, END), 'IS': (START, IS_END), 'OOS': (OOS_START, END)}
bh = {p: bh_stats(*periods[p]) for p in periods}

results = {
    'hypothesis': 'H-118',
    'claim': 'Turnaround Tuesday, US30: buy Tuesday 09:30, stop = other '
             'side of Monday range (reel @italian_founder 2026-12-16)',
    'claimed_stats': {'win_rate_pct': 68, 'profit_factor': 1.19,
                      'profitable_years': '9 of 11', 'window': '2016-2026 tick, real costs'},
    'asset': 'DIA', 'cost_bps_per_leg': 5, 'trials_N': 2,
    'trials_note': 'primary (as printed) + secondary down-Monday variant',
    'data': {'start': str(START.date()), 'end': str(END.date()),
             'rows': int(len(df)), 'source': 'Yahoo adj OHLC via yfinance'},
    'variants': {}, 'buy_and_hold': bh}

rng = np.random.default_rng(SEED)
for variant in ['primary', 'down_monday']:
    tr = build_trades(variant)
    sret = daily_series(tr)
    entry = {'periods': {}, 'trades': {}, 'alpha_beta': {}}
    for p, (lo, hi) in periods.items():
        entry['periods'][p] = period_stats(sret, rets, lo, hi)
        a, b = alpha_beta(sret, lo, hi)
        entry['alpha_beta'][p] = {'alpha_pct_yr': a, 'beta': b}
        entry['trades'][p] = trade_stats([t for t in tr if lo <= t['date'] <= hi])
    # random control on OOS: same machinery, random non-Tuesday days
    oos_tr = [t for t in tr if t['date'] >= OOS_START]
    n_oos = len(oos_tr)
    strat_tot = np.prod([1 + t['net_ret'] for t in oos_tr]) - 1 if oos_tr else 0.0
    cand = [i for i in range(2, len(df))
            if wd[i] != 1 and idx[i] >= OOS_START]
    n_perm = 5000
    rand_tot = np.empty(n_perm)
    for j in range(n_perm):
        pick = rng.choice(cand, size=n_oos, replace=False)
        rr = [make_trade(int(i))['net_ret'] for i in pick]
        rand_tot[j] = np.prod(1 + np.array(rr)) - 1
    entry['random_control_OOS'] = {
        'n_perm': n_perm, 'n_trades_matched': n_oos,
        'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
        'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
        'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
        'P_random_below_strategy': round(float(np.mean(rand_tot < strat_tot)), 4)}
    if variant == 'primary':
        tr2 = build_trades('primary', cost=2 * COST)
        oos2 = [t for t in tr2 if t['date'] >= OOS_START]
        entry['oos_total_ret_2x_cost_pct'] = trade_stats(oos2)['total_ret_pct']
        entry['oos_by_year'] = {}
        sy = year_returns(sret, OOS_START, END)
        by = year_returns(rets, OOS_START, END)
        for y in sy:
            entry['oos_by_year'][y] = {'strategy_total_ret_pct': sy[y],
                                       'bh_total_ret_pct': by[y]}
        ctr = [t for t in tr if CLAIM_LO <= t['date'] <= CLAIM_HI]
        cs = trade_stats(ctr)
        cy = year_returns(sret, CLAIM_LO, CLAIM_HI)
        prof = sum(1 for v in cy.values() if v > 0)
        entry['claim_reproduction'] = {
            'window': '2016-01-04..2026-09-26', 'n_trades': cs['n'],
            'win_rate_pct': cs['win_rate_pct'],
            'profit_factor': cs['profit_factor'],
            'profitable_years': f'{prof} of {len(cy)}',
            'by_year_ret_pct': cy,
            'note': 'DIA daily bars; Monday daily low stands in for the '
                    'first-six-hours low (wider stop than his); exit at '
                    'Tuesday close is our choice - the reel prints none'}
    results['variants'][variant] = entry

prim = results['variants']['primary']
P = prim['random_control_OOS']['P_random_below_strategy']
n_oos = prim['trades']['OOS']['n']
beats_bh = prim['periods']['OOS']['total_ret_pct'] > bh['OOS']['total_ret_pct']
beats_rand = (prim['periods']['OOS']['total_ret_pct'] >
              prim['random_control_OOS']['median_total_ret_pct'])
if P <= 0.50 or not beats_bh:
    verdict = 'FAIL'
elif P >= 0.95 and n_oos >= 20 and beats_rand:
    verdict = 'PASS'
else:
    verdict = 'INCONCLUSIVE'
results['verdict'] = verdict
results['verdict_inputs'] = {'variant_judged': 'primary',
                             'P_random_below_strategy_OOS': P,
                             'n_trades_OOS': n_oos,
                             'beats_buy_and_hold_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

# --- chart (primary variant)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

tr_p = build_trades('primary')
eq_s = (1 + daily_series(tr_p)).cumprod()
eq_bh = (1 + rets).cumprod()
eq_spy = (1 + spy_rets).cumprod()
ab_f, ab_o = prim['alpha_beta']['full'], prim['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values,
        label=f"Strategy Turnaround Tuesday, primary (CAGR full "
              f"{prim['periods']['full']['cagr_pct']}% / OOS "
              f"{prim['periods']['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_bh.index, eq_bh.values,
        label=f"Buy-and-hold DIA (CAGR full {bh['full']['cagr_pct']}% / "
              f"OOS {bh['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_spy.index, eq_spy.values, label='S&P 500 (SPY buy-and-hold)',
        linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_bh.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title('H-118: DIA Turnaround Tuesday (buy Tue open, stop = Mon low, '
             f'exit Tue close)\nVerdict: {verdict}')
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
