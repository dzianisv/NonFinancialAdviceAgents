"""H-117: "Internal Bar Strength" (IBS) rule from an Instagram reel by
@italian_founder (Giacomo Ghinelli), posted 2026-12-16
(https://www.instagram.com/reel/DhArJgdox8I/).

Claim as printed on screen: S&P 500, win rate 62%, profit factor 1.40,
profitable 10 of 11 years, his backtest 2016-2026 on tick data with real
broker costs. Rules as printed: at 15:55 New York, IBS = where price
sits in today's range (0 = the low, 1 = the high); IBS below 0.20 ->
buy; sell at a later 15:55 check above 0.5; no stop, no target.

Operationalization (OUR choices, declared before the run):
- Asset: SPY daily bars (he trades the S&P 500 index/CFD; SPY is the
  house test asset). The daily CLOSE stands in for the 15:55 check
  (declared): IBS = (close - low) / (high - low) of the completed bar;
  a zero-range bar counts as IBS 0.5.
- Execution: at the signal day's close. The reel's decision is made at
  15:55, five minutes before the close, on a nearly-complete bar; the
  close is the only daily-bar price consistent with that. This is the
  one deliberate deviation from the house next-close convention, and a
  next-close-execution sensitivity row is reported so the gap is
  visible (it is a robustness row, not a selected variant).
- Rule: flat -> buy at close when IBS < 0.20; long -> sell at close
  when IBS > 0.50. No stop, no target (as printed).
- Costs: 5 bps per leg (house floor; his claim used real broker costs
  incl. spread/swap/slippage - not identical, gap noted). Sensitivity
  at 10 bps/leg reported. Cash earns 0% (stated).
- Trials N = 1. The rule is fully specified by the reel - zero
  parameters selected, zero variants screened. The next-close row is
  not counted as a trial because nothing is selected on it.
- Split (declared before running): IS = 2005-01-03..2021-12-31,
  OOS = 2022-01-01..latest. Headline = OOS. Full period = context.
- Claim reproduction (separate from the grade): win rate, profit
  factor and profitable-year count computed on HIS window
  2016-01-04..2026-09-26 from completed round trips (win rate / PF)
  and calendar-year strategy returns (profitable years, of 11).
- Benchmarks: (a) buy-and-hold SPY; (b) random control - the strategy's
  own held vector permuted within the window (same time-in-market),
  5,000 permutations, same cost model; P = fraction of random totals
  below the strategy's.
- Trades: one round trip flat->long->flat = one trade/episode. Win
  rate and PF from per-trade net returns.
- Alpha/beta: daily Jensen regression vs SPY (the asset itself is SPY,
  so this is the timing overlay's alpha at its beta); rf schedule per
  repo convention (5% 1999-2005, 3% 2005-2020, 4% 2020-2026).
- Verdict (house rules, mechanical): FAIL if P <= 0.50 OR strategy OOS
  total < buy-and-hold OOS total (losing to buy-and-hold = failing as
  a return strategy); PASS if P >= 0.95 AND OOS n >= 20 AND strategy
  beats buy-and-hold AND beats the random median; else INCONCLUSIVE.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BUY_TH, SELL_TH = 0.20, 0.50
COST = 0.0005
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
CLAIM_LO, CLAIM_HI = pd.Timestamp('2016-01-04'), pd.Timestamp('2026-09-26')
SEED = 117

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    d = yf.download('SPY', start='2005-01-01', auto_adjust=True,
                    progress=False)
    ohlc = pd.DataFrame({c: d[c]['SPY'] for c in ['Open', 'High', 'Low', 'Close']})
    ohlc = ohlc.dropna()
    ohlc.to_csv(PRICES)
df = pd.read_csv(PRICES, index_col=0, parse_dates=True).dropna()
O, H, L, C = df['Open'], df['High'], df['Low'], df['Close']
START, END = df.index[0], df.index[-1]
rets = C.pct_change().fillna(0.0)

rf_annual = pd.Series(np.select(
    [df.index < '2005-01-01', df.index < '2020-01-01'], [0.05, 0.03], 0.04),
    index=df.index)
rf_daily = rf_annual / 252.0

rng_ibs = (C - L) / (H - L)
ibs = rng_ibs.where((H - L) > 0, 0.5)


def run_strategy(cost=COST, lag=0):
    """lag=0: trade at the signal day's close (primary).
    lag=1: trade at the next day's close (sensitivity)."""
    held = pd.Series(0.0, index=df.index)
    state = 0.0
    sig = pd.Series(0.0, index=df.index)  # position decided at close t
    for t in range(len(df)):
        if state == 0.0 and ibs.iloc[t] < BUY_TH:
            state = 1.0
        elif state == 1.0 and ibs.iloc[t] > SELL_TH:
            state = 0.0
        sig.iloc[t] = state
    if lag == 0:
        # bought at close t -> earns returns from t+1; held vector marks
        # days whose return is earned (day t+1 .. exit day inclusive of
        # the exit day's return? No: sold at exit close, so the exit
        # day's return IS earned). held[t] = sig[t-1] with the exit day
        # still earning: sig drops to 0 at exit close, so the day AFTER
        # exit is the first unheld day. held[t] = sig[t-1] achieves it.
        held = sig.shift(1).fillna(0.0)
        # switches (for costs) happen on the position-change days:
        # cost charged on the first held day (entry leg) and on the
        # first unheld day after exit (exit leg) -> approximate by
        # charging on changes of sig shifted by one day as well.
        sw = sig.shift(1).fillna(0.0).diff().abs().fillna(sig.iloc[0])
        # entry leg: day after buy close is first held day (sw=1 there);
        # exit leg: day after sell close is first unheld day (sw=1).
    else:
        held = sig.shift(2).fillna(0.0)
        sw = held.diff().abs().fillna(0.0)
    sret = held * rets - sw * cost
    return held, sw, sret, sig


def trades_from_sig(sig, cost=COST):
    """Round trips from the decision series (lag=0 pricing: buy/sell at
    the signal closes). Returns list of (entry_date, exit_date, net)."""
    out = []
    entry = None
    for t in range(len(df)):
        prev = sig.iloc[t - 1] if t > 0 else 0.0
        if sig.iloc[t] == 1.0 and prev == 0.0:
            entry = t
        elif sig.iloc[t] == 0.0 and prev == 1.0 and entry is not None:
            gross = C.iloc[t] / C.iloc[entry]
            out.append((df.index[entry], df.index[t],
                        float(gross * (1 - cost) ** 2 - 1)))
            entry = None
    if entry is not None:
        gross = C.iloc[-1] / C.iloc[entry]
        out.append((df.index[entry], df.index[-1],
                    float(gross * (1 - cost) ** 2 - 1)))
    return out


def wr_pf(tr):
    if not tr:
        return None, None
    r = np.array([x[2] for x in tr])
    wins = r[r > 0].sum()
    losses = -r[r < 0].sum()
    pf = float(wins / losses) if losses > 0 else float('inf')
    return round(float(np.mean(r > 0)) * 100, 1), round(pf, 2)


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
        'exposure_pct': round(float(held[m].mean()) * 100, 1),
        'switches': int(held[m].diff().abs().fillna(0).sum()),
    }
    exc = s - rf_daily[m]
    out['sharpe_rf_sched'] = round(
        float(exc.mean() / exc.std() * np.sqrt(252)) if exc.std() > 0 else 0.0, 2)
    return out


def alpha_beta(sret, bench, lo, hi):
    m = (sret.index >= lo) & (sret.index <= hi)
    y = (sret[m] - rf_daily[m]).values
    x = (bench[m] - rf_daily[m]).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


def bh_stats(lo, hi):
    return period_stats(rets, pd.Series(1.0, index=df.index), lo, hi)


def year_returns(sret, lo, hi):
    out = {}
    for y in range(lo.year, hi.year + 1):
        a, b = max(lo, pd.Timestamp(f'{y}-01-01')), min(hi, pd.Timestamp(f'{y}-12-31'))
        m = (sret.index >= a) & (sret.index <= b)
        if m.sum() > 0:
            out[str(y)] = round(float((1 + sret[m]).prod() - 1) * 100, 2)
    return out


held, sw, sret, sig = run_strategy()
trades = trades_from_sig(sig)
periods = {'full': (START, END), 'IS': (START, IS_END), 'OOS': (OOS_START, END)}
bh = {p: bh_stats(*periods[p]) for p in periods}

results = {
    'hypothesis': 'H-117',
    'claim': 'Internal Bar Strength, S&P 500: IBS<0.20 buy, IBS>0.50 sell '
             '(reel @italian_founder 2026-12-16)',
    'claimed_stats': {'win_rate_pct': 62, 'profit_factor': 1.40,
                      'profitable_years': '10 of 11', 'window': '2016-2026 tick, real costs'},
    'asset': 'SPY', 'cost_bps_per_leg': 5, 'trials_N': 1,
    'data': {'start': str(START.date()), 'end': str(END.date()),
             'rows': int(len(df)), 'source': 'Yahoo adj OHLC via yfinance'},
    'periods': {}, 'alpha_beta': {}, 'trades': {},
    'buy_and_hold': bh}

for p, (lo, hi) in periods.items():
    results['periods'][p] = period_stats(sret, held, lo, hi)
    a, b = alpha_beta(sret, rets, lo, hi)
    results['alpha_beta'][p] = {'alpha_pct_yr': a, 'beta': b}
    ptr = [t for t in trades if lo <= t[1] <= hi]
    er = [t[2] for t in ptr]
    w, pf = wr_pf(ptr)
    results['trades'][p] = {
        'n': len(ptr),
        'median_ret_pct': round(float(np.median(er)) * 100, 2) if er else None,
        'win_rate_pct': w, 'profit_factor': pf}

# random control on OOS: permute held vector inside the OOS window
rng = np.random.default_rng(SEED)
m = (held.index >= OOS_START)
held_oos = held[m].values.copy()
rets_oos = rets[m].values
n_perm = 5000
rand_tot = np.empty(n_perm)
for i in range(n_perm):
    hp = rng.permutation(held_oos)
    swp = np.abs(np.diff(np.concatenate([[0.0], hp])))
    rand_tot[i] = np.prod(1 + hp * rets_oos - swp * COST) - 1
strat_oos = results['periods']['OOS']['total_ret_pct'] / 100.0
P = float(np.mean(rand_tot < strat_oos))
results['random_control_OOS'] = {
    'n_perm': n_perm,
    'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
    'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
    'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
    'P_random_below_strategy': round(P, 4)}

# sensitivities: 2x costs, next-close execution
_, _, sret2, _ = run_strategy(cost=2 * COST)
results['oos_total_ret_2x_cost_pct'] = period_stats(sret2, held, *periods['OOS'])['total_ret_pct']
held1, _, sret1, _ = run_strategy(lag=1)
results['next_close_execution'] = {
    'OOS': period_stats(sret1, held1, *periods['OOS']),
    'note': 'robustness row only - nothing selected on it'}

results['oos_by_year'] = {}
bh_y = year_returns(rets, OOS_START, END)
st_y = year_returns(sret, OOS_START, END)
for y in st_y:
    results['oos_by_year'][y] = {'strategy_total_ret_pct': st_y[y],
                                 'bh_total_ret_pct': bh_y[y]}

# --- claim reproduction on HIS window 2016-01-04..2026-09-26
ctr = [t for t in trades if CLAIM_LO <= t[1] <= CLAIM_HI]
cw, cpf = wr_pf(ctr)
cy = year_returns(sret, CLAIM_LO, CLAIM_HI)
prof = sum(1 for v in cy.values() if v > 0)
results['claim_reproduction'] = {
    'window': '2016-01-04..2026-09-26', 'n_trades': len(ctr),
    'win_rate_pct': cw, 'profit_factor': cpf,
    'profitable_years': f'{prof} of {len(cy)}',
    'by_year_ret_pct': cy,
    'note': 'SPY daily bars, close stands in for the 15:55 check, '
            '5 bps/leg house costs (his: real broker costs on tick data)'}

n_oos = results['trades']['OOS']['n']
beats_bh = results['periods']['OOS']['total_ret_pct'] > bh['OOS']['total_ret_pct']
beats_rand = strat_oos * 100 > results['random_control_OOS']['median_total_ret_pct']
if P <= 0.50 or not beats_bh:
    verdict = 'FAIL'
elif P >= 0.95 and n_oos >= 20 and beats_rand:
    verdict = 'PASS'
else:
    verdict = 'INCONCLUSIVE'
results['verdict'] = verdict
results['verdict_inputs'] = {'P_random_below_strategy_OOS': round(P, 4),
                             'n_trades_OOS': n_oos,
                             'beats_buy_and_hold_OOS': beats_bh,
                             'beats_random_median_OOS': beats_rand}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

# --- chart
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eq_s = (1 + sret).cumprod()
eq_bh = (1 + rets).cumprod()
rand_eq = np.empty((500, len(df)))
hv, rv = held.values, rets.values
for i in range(500):
    hp = rng.permutation(hv)
    swp = np.abs(np.diff(np.concatenate([[0.0], hp])))
    rand_eq[i] = np.cumprod(1 + hp * rv - swp * COST)
eq_rand = pd.Series(np.median(rand_eq, axis=0), index=df.index)

ab_f, ab_o = results['alpha_beta']['full'], results['alpha_beta']['OOS']
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values,
        label=f"Strategy IBS (CAGR full {results['periods']['full']['cagr_pct']}% / "
              f"OOS {results['periods']['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_bh.index, eq_bh.values,
        label=f"Buy-and-hold SPY (CAGR full {bh['full']['cagr_pct']}% / "
              f"OOS {bh['OOS']['cagr_pct']}%)", linewidth=1.4)
ax.plot(eq_rand.index, eq_rand.values, label='Random control, same exposure '
        '(median of 500 permutations)', linewidth=1.0, linestyle='--')
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.annotate('OOS starts\n2022-01-01', xy=(OOS_START, eq_bh.max() * 0.92),
            fontsize=8, color='grey')
ax.set_yscale('log')
ax.set_title('H-117: SPY Internal Bar Strength (buy IBS<0.20, sell IBS>0.50)\n'
             f'Verdict: {verdict}')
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
