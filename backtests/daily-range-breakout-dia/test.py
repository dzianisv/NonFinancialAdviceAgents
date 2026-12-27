"""H-119: "Daily Range Breakout" rule from an Instagram reel by
@italian_founder (Giacomo Ghinelli), posted 2026-12-16
(https://www.instagram.com/reel/DhArJgdox8I/).

Claim as printed on screen: US30 ("Daily 30"), win rate 61%, profit
factor 1.52, profitable 9 of 11 years, his backtest 2016-2026 on tick
data with real broker costs. Rules as printed: 09:00-09:30 record the
high and low of the first half-hour; buy stop at the high, sell stop
at the low, the first fill cancels the other; exit at 21:00.

DATA LIMIT - READ FIRST. This rule needs intraday bars. Free data
(yfinance) gives DIA 1h bars for only ~2 years (730 days back from the
run date; this run: 2024-01-30..2026-12-24). Consequences, all
declared before the run:
- The whole available window sits inside the house OOS era (>= 2022).
  There is NO in-sample period, so the IS/OOS split cannot be run.
- HOURLY BARS CANNOT SEE THE FIRST HALF-HOUR. The opening range here
  is the first HOURLY bar (09:30-10:30 ET) - a different, wider range
  than his 09:00-09:30 (his US30 CFD window also starts an hour
  before the US cash open; DIA trades from 09:30). This is an
  approximation of the rule's shape, NOT his tick test.
- Intrabar stop order is unknowable from hourly bars: when one bar
  crosses BOTH triggers, the side whose trigger is closer to that
  bar's open is assumed to fill first (declared; such days counted).
- His "exit at 21:00" is broker-server time on a CFD; ours is the
  close of the last hourly bar of the cash session (16:00 ET).
- His claimed 2016-2026 stats CANNOT be reproduced: no free intraday
  data exists for 2016-2023. Claim check = NOT REPRODUCIBLE with
  available data.
- Verdict is therefore capped at INCONCLUSIVE-by-data before the run,
  whatever the numbers say. The numbers are shown; no PASS/FAIL is
  forced on ~2.9 years of approximated bars.

Operationalization (declared):
- Asset: DIA 1h bars, auto-adjusted. Session = bars starting
  09:30..15:30 ET; days with >= 3 session bars kept (half days exit
  at their last bar).
- Opening range = first session bar's high/low. From the second bar
  on, a buy stop sits at the range high and a sell stop at the range
  low; first fill cancels the other (one trade per day max). Stop
  fill = the trigger level, or the bar's open if the bar gaps past
  it. Exit at the last session bar's close.
- Costs: 5 bps per leg (house floor; his: real broker costs on tick
  data - gap noted). Short side charged the same (borrow ignored -
  stated). Cash earns 0%.
- Trials N = 1 (rule as printed; no parameters exist to select).
- Benchmarks: (a) buy-and-hold DIA over the same window (daily
  bars); (b) random control - on each session day, enter long or
  short (coin flip) at the open of a uniformly random bar from the
  second bar on, exit at the session close, same costs; 5,000
  full-window draws; P = fraction of random totals below the
  strategy's. Matched on trade count (<= 1/day) and hold-to-close
  structure; average holding time is shorter in the control - noted.
- Alpha/beta: daily strategy returns (trade net booked on its day)
  vs SPY daily, Jensen regression, rf 4% (window is 2024-2026).
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
SEED = 119

PRICES = os.path.join(HERE, 'prices.csv')
if not os.path.exists(PRICES):
    import yfinance as yf
    d = yf.download('DIA', period='730d', interval='1h',
                    auto_adjust=True, progress=False)
    ohlc = pd.DataFrame({c: d[c]['DIA'] for c in ['Open', 'High', 'Low', 'Close']})
    ohlc = ohlc.dropna()
    ohlc.index.name = 'Datetime'
    ohlc.to_csv(PRICES)
bars = pd.read_csv(PRICES, index_col=0)
bars.index = pd.to_datetime(bars.index, utc=True).tz_convert('America/New_York')
bars = bars.sort_index()

# regular-session bars only: starts 09:30..15:30 ET
mins = bars.index.hour * 60 + bars.index.minute
sess = bars[(mins >= 570) & (mins <= 930)]
days = {}
for date, g in sess.groupby(sess.index.date):
    if len(g) >= 3:
        days[date] = g

DATES = sorted(days)
START_D, END_D = DATES[0], DATES[-1]


def run_day(g, cost=COST):
    """g = (O,H,L,C) numpy arrays for one session.
    Returns (direction, fill, exit_px, ambiguous) or None."""
    Oa, Ha, La, Ca = g
    or_hi, or_lo = Ha[0], La[0]
    exit_px = Ca[-1]
    for j in range(1, len(Oa)):
        o, h, l = Oa[j], Ha[j], La[j]
        up, dn = h >= or_hi, l <= or_lo
        if up and dn:
            direction = 1 if (or_hi - o) <= (o - or_lo) else -1
            fill = max(o, or_hi) if direction == 1 else min(o, or_lo)
            return direction, fill, exit_px, True
        if up:
            return 1, max(o, or_hi), exit_px, False
        if dn:
            return -1, min(o, or_lo), exit_px, False
    return None


def trade_net(direction, fill, exit_px, cost=COST):
    raw = (exit_px / fill - 1) if direction == 1 else (fill / exit_px - 1)
    return float((1 + raw) * (1 - cost) ** 2 - 1)


day_bars = [(days[d]['Open'].values, days[d]['High'].values,
             days[d]['Low'].values, days[d]['Close'].values) for d in DATES]

trades = []
amb_days = 0
for date, g in zip(DATES, day_bars):
    r = run_day(g)
    if r is None:
        continue
    direction, fill, exit_px, amb = r
    amb_days += int(amb)
    trades.append({'date': pd.Timestamp(date), 'direction': direction,
                   'net_ret': trade_net(direction, fill, exit_px),
                   'ambiguous': amb})

tr = np.array([t['net_ret'] for t in trades])
wins = tr[tr > 0].sum()
losses = -tr[tr < 0].sum()
strat_total = float(np.prod(1 + tr) - 1)

sret = pd.Series(0.0, index=pd.bdate_range(START_D, END_D))
for t in trades:
    sret.loc[t['date']] = t['net_ret']
sret = sret[[d for d in sret.index if d.date() in set(DATES)]]

# daily DIA / SPY over the same window (benchmarks + alpha/beta)
import yfinance as yf
dl = {}
for t in ['DIA', 'SPY']:
    d = yf.download(t, start=str(START_D), end='2027-01-01',
                    auto_adjust=True, progress=False)
    dl[t] = d['Close'][t]
dia_c = dl['DIA'].dropna()
spy_c = dl['SPY'].reindex(dia_c.index).ffill().dropna()
dia_rets = dia_c.pct_change().fillna(0.0)
spy_rets = spy_c.pct_change().fillna(0.0)
sret = sret.reindex(dia_c.index).fillna(0.0)

bh_tot = float((1 + dia_rets).prod() - 1)
eq_s = (1 + sret).cumprod()
yrs = (dia_c.index[-1] - dia_c.index[0]).days / 365.25
rf_daily = pd.Series(0.04 / 252.0, index=dia_c.index)


def ab(s, bench):
    y = (s - rf_daily).values
    x = (bench - rf_daily).values
    X = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return round(float(coef[0] * 252) * 100, 2), round(float(coef[1]), 3)


a_spy, b_spy = ab(sret, spy_rets)

# random control: random bar + random direction each day, exit at close
rng = np.random.default_rng(SEED)
n_perm = 5000
rand_tot = np.empty(n_perm)
for j in range(n_perm):
    tot = 1.0
    for Oa, Ha, La, Ca in day_bars:
        k = rng.integers(1, len(Oa))
        direction = 1 if rng.random() < 0.5 else -1
        net = trade_net(direction, Oa[k], Ca[-1])
        tot *= (1 + net)
    rand_tot[j] = tot - 1
P = float(np.mean(rand_tot < strat_total))

results = {
    'hypothesis': 'H-119',
    'claim': 'Daily Range Breakout, US30: OR 09:00-09:30, stop entries '
             'both sides, exit 21:00 (reel @italian_founder 2026-12-16)',
    'claimed_stats': {'win_rate_pct': 61, 'profit_factor': 1.52,
                      'profitable_years': '9 of 11', 'window': '2016-2026 tick, real costs'},
    'claim_reproduction': 'NOT REPRODUCIBLE - no free intraday data for '
                          '2016-2023; his window cannot be rebuilt',
    'asset': 'DIA 1h bars (approximation - see readme data limits)',
    'cost_bps_per_leg': 5, 'trials_N': 1,
    'data': {'start': str(START_D), 'end': str(END_D),
             'session_days': len(DATES), 'bars': int(len(sess)),
             'source': 'Yahoo 1h via yfinance (max ~730d)'},
    'strategy': {
        'n_trades': len(trades),
        'days_traded_pct': round(len(trades) / len(DATES) * 100, 1),
        'ambiguous_both_trigger_days': amb_days,
        'total_ret_pct': round(strat_total * 100, 2),
        'cagr_pct': round(float((1 + strat_total) ** (1 / yrs) - 1) * 100, 2),
        'maxdd_pct': round(float((eq_s / eq_s.cummax() - 1).min()) * 100, 2),
        'median_trade_ret_pct': round(float(np.median(tr)) * 100, 3),
        'win_rate_pct': round(float(np.mean(tr > 0)) * 100, 1),
        'profit_factor': round(float(wins / losses), 2) if losses > 0 else None},
    'buy_and_hold_DIA_same_window': {
        'total_ret_pct': round(bh_tot * 100, 2),
        'maxdd_pct': round(float(((1 + dia_rets).cumprod() /
                    (1 + dia_rets).cumprod().cummax() - 1).min()) * 100, 2)},
    'random_control': {
        'n_perm': n_perm,
        'median_total_ret_pct': round(float(np.median(rand_tot)) * 100, 2),
        'p10_total_ret_pct': round(float(np.percentile(rand_tot, 10)) * 100, 2),
        'p90_total_ret_pct': round(float(np.percentile(rand_tot, 90)) * 100, 2),
        'P_random_below_strategy': round(P, 4)},
    'alpha_beta_vs_SPY': {'alpha_pct_yr': a_spy, 'beta': b_spy},
    'verdict': 'INCONCLUSIVE',
    'verdict_reason': 'Capped by data before the run: window 2024-01-30..'
                      '2026-12-24 lies entirely inside the OOS era (no IS '
                      'exists), hourly bars approximate the 30-minute '
                      'opening range and cannot resolve intrabar stop '
                      'order. Mechanical numbers reported, no PASS/FAIL '
                      'forced.'}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

# --- chart
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eq_bh = (1 + dia_rets).cumprod()
eq_spy = (1 + spy_rets).cumprod()
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_s.index, eq_s.values,
        label=f"Strategy range breakout, hourly approx (total "
              f"{results['strategy']['total_ret_pct']}%)", linewidth=1.4)
ax.plot(eq_bh.index, eq_bh.values,
        label=f"Buy-and-hold DIA (total {round(bh_tot * 100, 2)}%)",
        linewidth=1.4)
ax.plot(eq_spy.index, eq_spy.values, label='S&P 500 (SPY buy-and-hold)',
        linewidth=1.0, linestyle='--')
ax.set_title('H-119: DIA daily range breakout (1h-bar approximation, '
             '2024-2026 only)\nVerdict: INCONCLUSIVE - capped by data '
             '(no IS, hourly != tick)')
ax.annotate(f"alpha/beta vs SPY (Jensen, daily, rf 4%): alpha "
            f"{a_spy}%/yr, beta {b_spy} (window 2024-2026 only)",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
