"""H-116: "Grid & Martingale" sizing scheme from an Instagram
infographic reel (@ea_forexlab, 2026-12-22,
https://www.instagram.com/reel/DhRmgncR_rD/, "6 Popular Algorithmic
Trading Strategies"; panel 6 of 6. Panel 1, Momentum, was tested
separately as H-111.) Reel footer: "Illustrative signals - Not
backtested results."

Claim as posted: a grid of buy levels below price; lot sizes multiply
after adverse moves (L_i = L_0 * m^i) - average down with doubling
lots until price recovers to the anchor, then bank the cycle.

This is a SIZING SCHEME, not a signal. It is graded (pre-declared) on:
- total profit per unit of MAX capital deployed vs buy-and-hold's
  total return per unit of its (fixed) capital;
- the mark-to-market drawdown of the account per $1 of initial equity;
- the peak capital multiple the history demands (peak net cash
  deployed / initial equity) - the ruin proxy;
- and whether the capital demand is bounded in principle.

Operationalization (OUR choices, declared before the run - the reel
specifies only the lot-multiplier shape):
- Asset: SPY daily closes (house test asset; the reel names none).
- Initial equity E0 = $1 (normalized). First lot L_0 = $0.01 (1% of
  E0) - a generous-to-the-scheme small start; larger L_0 scales every
  multiple up proportionally.
- Anchor A: starts at the first close. While flat and close > A, the
  anchor ratchets up to the close (the grid hangs below the latest
  high). Levels: A * 0.98^i for i = 1, 2, ... (2% grid step).
- Buys (at the day's close): for every level newly crossed by the
  close, buy one lot for that level; lot i (i = 1, 2, ...) costs
  L_0 * 2^(i-1) dollars (multiplier m = 2 per step). Several lots can
  fire on one gap-down day, all at that close.
- Reset/sell: while holding and close >= A, sell ALL shares at that
  close; the cycle closes, a new anchor is set at that close.
- Costs: 5 bps on every buy lot and on the cycle-closing sell.
- Capital accounting: the scheme is allowed to draw on an unlimited
  credit line so the full demand is visible. net_invested(t) =
  cumulative buy dollars - cumulative net sell proceeds. Peak capital
  multiple = max net_invested / E0. Mark-to-market equity(t) =
  E0 - net_invested(t) + shares(t) * close(t). An account WITHOUT the
  credit line dies the first day net_invested would exceed its
  capital - reported as the step count / dip depth at which a $1
  account (and, in the readme, a 20x account) is exhausted.
- No parameter selection (step 2% and m = 2 are the spec's), no
  random control: random timing is meaningless for a sizing scheme
  whose "signal" is the price path itself; the benchmark is
  buy-and-hold SPY per unit of ITS capital (fixed $1). Trial count
  N = 1.
- Windows: the full path 2005-01-03..latest is the headline (the
  scheme is path-dependent), plus standalone fresh-start runs on
  IS (<2022) and OOS (>=2022) windows for era detail.
- Alpha/beta are NOT defined for this scheme (there is no fixed
  capital base to take returns on - that is precisely the defect
  being measured), so the chart annotates the capital metrics
  instead. Declared deviation from the usual suite template, per the
  grading spec above.
- Verdict (declared before the run, mechanical): FAIL if ANY of:
  peak capital multiple (full run) > 20x; OR total profit per unit of
  peak capital deployed < buy-and-hold total return per unit capital
  over the same window; OR capital demand is unbounded in principle
  (it is: levels and doubling lots continue without limit). PASS
  would require a bounded, modest multiple AND capital efficiency at
  least equal to buy-and-hold - stated so the rule, not the author,
  decides.
"""
import pandas as pd, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
STEP = 0.02
MULT = 2.0
L0 = 0.01
E0 = 1.0
IS_END = pd.Timestamp('2021-12-31')
OOS_START = pd.Timestamp('2022-01-01')
SEED = 116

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


def simulate(closes):
    """Run the grid/martingale over a close series. Returns metrics
    dict + daily account path (equity MTM, net invested)."""
    dates = closes.index
    p = closes.values
    anchor = p[0]
    shares = 0.0
    steps = 0               # lots bought in the current cycle
    net_invested = 0.0      # cumulative buys - net sell proceeds
    peak_invested = 0.0
    peak_date = dates[0]
    max_steps = 0
    cycles = []             # (close_date, pnl, max_steps_in_cycle)
    cyc_invested = 0.0      # buy dollars in current cycle
    cyc_max_steps = 0
    total_lots = 0
    eq_path = np.empty(len(p))
    inv_path = np.empty(len(p))
    first_death_step = None  # step at which cumulative lots first exceed E0
    for t in range(len(p)):
        c = p[t]
        if shares > 0.0 and c >= anchor:
            proceeds = shares * c * (1 - COST)
            pnl = proceeds - cyc_invested
            cycles.append((dates[t], float(pnl), cyc_max_steps))
            net_invested -= proceeds
            shares = 0.0
            steps = 0
            cyc_invested = 0.0
            cyc_max_steps = 0
            anchor = c
        elif shares == 0.0 and c > anchor:
            anchor = c
        # buy every newly crossed level (right after a sell/ratchet
        # there is nothing to buy: levels sit below the anchor)
        while c <= anchor * (1 - STEP) ** (steps + 1):
                dollars = L0 * (MULT ** steps)
                sh = dollars * (1 - COST) / c
                shares += sh
                net_invested += dollars
                cyc_invested += dollars
                steps += 1
                total_lots += 1
                cyc_max_steps = max(cyc_max_steps, steps)
                if first_death_step is None and net_invested > E0:
                    first_death_step = steps
        max_steps = max(max_steps, steps)
        if net_invested > peak_invested:
            peak_invested = net_invested
            peak_date = dates[t]
        eq_path[t] = E0 - net_invested + shares * c
        inv_path[t] = net_invested
    eq = pd.Series(eq_path, index=dates)
    inv = pd.Series(inv_path, index=dates)
    open_pnl = float(eq.iloc[-1] - E0 - sum(c[1] for c in cycles))
    metrics = {
        'completed_cycles': len(cycles),
        'cycle_win_rate_pct': round(float(np.mean([c[1] > 0 for c in cycles])) * 100, 1) if cycles else None,
        'realized_pnl': float(sum(c[1] for c in cycles)),
        'open_cycle_pnl_mtm': float(open_pnl),
        'total_profit': float(eq.iloc[-1] - E0),
        'final_equity_mtm': float(eq.iloc[-1]),
        'peak_capital_deployed': float(peak_invested),
        'peak_capital_multiple': float(peak_invested / E0),
        'peak_date': str(peak_date.date()),
        'max_steps_any_cycle': int(max_steps),
        'total_lots_bought': int(total_lots),
        'min_equity_mtm': float(eq.min()),
        'max_dd_dollars_per_1': float((eq.cummax() - eq).max()),
        'open_at_end': bool(shares > 0.0),
        'open_steps_at_end': int(steps),
        'first_step_where_capital_exceeds_1x': first_death_step,
    }
    return metrics, eq, inv, cycles


def bh_metrics(closes):
    r = closes.pct_change().fillna(0.0)
    eq = (1 + r).cumprod()
    yrs = (closes.index[-1] - closes.index[0]).days / 365.25
    tot = float(eq.iloc[-1] - 1)
    return {'total_ret_pct': round(tot * 100, 2),
            'cagr_pct': round(float((1 + tot) ** (1 / yrs) - 1) * 100, 2),
            'maxdd_pct': round(float((eq / eq.cummax() - 1).min()) * 100, 2)}


results = {'claim': 'Grid & martingale: buy levels every -2% below a '
                    'ratcheting anchor, lot size doubling per step '
                    '(L_i = L_0 * 2^i), sell all when price recovers '
                    'to the anchor (reel @ea_forexlab 2026-12-22, '
                    'panel 6; mechanics declared in test.py docstring)',
           'asset': 'SPY', 'cost_bps_per_leg': 5, 'trials_N': 1,
           'grid_step_pct': 2.0, 'lot_multiplier': 2.0,
           'first_lot_frac_of_equity': L0,
           'data': {'start': str(START.date()), 'end': str(END.date()),
                    'rows': int(len(px)), 'source': 'Yahoo adjclose via yfinance'}}

full_m, eq_full, inv_full, cycles_full = simulate(px)
is_m, _, _, _ = simulate(px[px.index <= IS_END])
oos_m, _, _, _ = simulate(px[px.index >= OOS_START])
results['windows'] = {
    'full': full_m, 'IS_standalone': is_m, 'OOS_standalone': oos_m}
results['buy_and_hold'] = {
    'full': bh_metrics(px),
    'IS': bh_metrics(px[px.index <= IS_END]),
    'OOS': bh_metrics(px[px.index >= OOS_START])}
for wname, mkey in [('full', 'full'), ('IS', 'IS'), ('OOS', 'OOS')]:
    mm = results['windows'][{'full': 'full', 'IS': 'IS_standalone',
                             'OOS': 'OOS_standalone'}[wname]]
    bh = results['buy_and_hold'][mkey]
    mm['profit_per_unit_peak_capital'] = (
        mm['total_profit'] / mm['peak_capital_deployed']) \
        if mm['peak_capital_deployed'] > 0 else None
    mm['bh_profit_per_unit_capital'] = bh['total_ret_pct'] / 100.0

fm = full_m
fail_reasons = []
if fm['peak_capital_multiple'] > 20:
    fail_reasons.append(
        f"peak capital multiple {fm['peak_capital_multiple']}x > 20x")
if fm['profit_per_unit_peak_capital'] < fm['bh_profit_per_unit_capital']:
    fail_reasons.append(
        'profit per unit of peak capital below buy-and-hold per unit capital')
fail_reasons.append('capital demand unbounded in principle '
                    '(levels and doubling lots have no stop)')
verdict = 'FAIL' if fail_reasons else 'PASS'
results['verdict'] = verdict
results['verdict_inputs'] = {
    'peak_capital_multiple_full': fm['peak_capital_multiple'],
    'profit_per_unit_peak_capital_full': fm['profit_per_unit_peak_capital'],
    'bh_profit_per_unit_capital_full': fm['bh_profit_per_unit_capital'],
    'fail_reasons': fail_reasons}

with open(os.path.join(HERE, 'results.json'), 'w') as f:
    json.dump(results, f, indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

eq_bh = (1 + rets).cumprod()
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(eq_full.index, eq_full.values,
        label=f"Grid/martingale MTM equity per $1 initial (final "
              f"${fm['final_equity_mtm']:.2f}, peak capital demanded "
              f"{fm['peak_capital_multiple']:,.0f}x)", linewidth=1.2)
ax.plot(eq_bh.index, eq_bh.values,
        label=f"Buy-and-hold SPY per $1 (CAGR {results['buy_and_hold']['full']['cagr_pct']}%)",
        linewidth=1.4)
ax.axvline(OOS_START, color='grey', linewidth=0.8)
ax.set_yscale('symlog', linthresh=2.0)
ax.set_title('H-116: SPY grid & martingale (2% steps, lots x2 per step, '
             'L0 = 1% of equity)\n'
             f"Verdict: {verdict} — completed cycles bank small profits; "
             f"one open cycle demands {fm['peak_capital_multiple']:,.0f}x capital")
ax.annotate(f"peak net capital deployed ${fm['peak_capital_deployed']:,.2f} per $1 "
            f"initial ({fm['peak_date']}); max steps in one cycle "
            f"{fm['max_steps_any_cycle']}; a $1 account with no credit line dies at "
            f"step {fm['first_step_where_capital_exceeds_1x']}; capital demand is "
            f"unbounded in principle (doubling lots, no stop)",
            xy=(0.01, 0.02), xycoords='axes fraction', fontsize=8)
ax.set_ylabel('Equity per $1 initial (symlog scale)')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, which='both', alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), format='webp')
print(json.dumps(results, indent=1))
