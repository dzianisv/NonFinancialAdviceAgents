#!/usr/bin/env python3
"""Rebalancing with contributions only (no selling).

HYPOTHESIS (written before the run, 2026-12-17): Directing each month's
contribution to the underweight sleeves keeps a portfolio close to target
while income is large relative to the portfolio, and stops working as that
ratio decays. On return I expect contribution-only rebalancing to trail
never-rebalancing in a US-led bull market, because the underweight sleeves
are underweight precisely because they lagged; the payoff, if any, is risk
control (weights, drawdown), not extra return. Sell-rebalancing should
control drift best at every size, at the price of turnover and taxes this
test ignores.

BOOK CLAIM (verifiable wording): William J. Bernstein, "The Rebalancing
Bonus: Theory and Practice" (Efficient Frontier, 1996; the argument carried
into The Four Pillars of Investing, McGraw-Hill 2002, asset-allocation
chapters). His abstract: "The actual return of a rebalanced portfolio
usually exceeds the expected return calculated from the weighted sum of the
component expected returns." Worked example there: 1926-94 stocks 10.19%/yr,
long corporate bonds 5.51%/yr, 50/50 rebalanced annually 8.34%/yr vs 7.85%
weighted average = +0.49%/yr bonus. Note the benchmark: the weighted
average of component compound returns, NOT a drifting buy-and-hold portfolio
(which ends up holding more of the winner). This suite tests both bars, and
whether contribution flow alone captures any of it. I could not verify a
page/chapter number for the Four Pillars wording from a primary copy, so none
is claimed; the 1996 paper text was read directly (URL in readme).

DESIGN (fixed before running, nothing tuned):
- Contributions 1/12 unit on the first trading day of each month (1 unit/yr,
  normalized, no personal dollars). 5 bps on every buy and sell. Taxes
  ignored -- that favors the sell-rebalance rules, stated everywhere.
- Datasets: ETF = VOO/VXUS/BND from Feb 2011 (VXUS inception Jan 2011);
  LONG = SPY/EFA/AGG from Oct 2003 (AGG inception Sep 2003), included
  because 2011-2026 has no 2008 and no bond bull market. Adjusted closes.
- Allocations declared upfront: 70/20/10 US/intl/bond; 60/40 US/bond;
  80/20 US/intl (stock-only). Round book weights, not fitted.
- Starting portfolio at target: 0, 2x, 7x annual contributions. This is the
  key variable: monthly income is 0.69% of a 12-unit portfolio but the whole
  portfolio at the start.
- Rules: FLOW = contribution water-filled into dollar deficits vs target
  (largest deficit first, levelled; never sells). MOST = 100% of the month
  to the single most-underweight sleeve. FIXED = contribution split at
  target weights, never sells. NEVER = contribution split at *current*
  weights, so flow never corrects drift at all. ANNUAL = FIXED flow +
  sell-rebalance to target every 12 months. MONTHLY = sell-rebalance every
  month (drift-control ceiling, maximum turnover).
- Cohorts: rolling 5y/10y monthly starts (overlapping -- bootstrap P is an
  upper bound), plus full path, plus OOS fresh start Jan 2022..end and 3y
  cohorts starting >=2022. IS <2022 / OOS >=2022 declared first; nothing was
  fit on IS, parameters are round numbers, so no purge/embargo is needed for
  fitting, but cohorts crossing the boundary are not called OOS.
- Benchmarks: FIXED is the bar for terminal wealth; US-stock buy-and-hold;
  random-sleeve contributions (500 sims, each month's money to a sleeve
  drawn at target probabilities) as the random benchmark -- random-day
  entry makes no sense when every rule invests on the same day.
- Bernstein leg: lump sum, no contributions, annual/monthly/never vs the
  weighted average of component CAGRs, full + IS + OOS + rolling 10y.
- Metrics: terminal vs FIXED, money-weighted IRR (full/OOS paths),
  unitized-NAV max drawdown (daily on full path, monthly closes in cohorts,
  labelled), drift = sum|w-target|/2 in percentage points (mean/max/end,
  % of months <=2pp), sell turnover, contribution/portfolio ratio decay.
- Trials N = 6 rules x 3 allocations x 3 starting sizes x 2 datasets x
  (5y, 10y, 3y-OOS cohorts + full + OOS path) + Bernstein lump leg. Every
  cell reported; no winner selected from the grid, so no deflation applies
  beyond stating N and showing the whole grid.
- Verdict: this is an allocation-maintenance question, not a timing signal,
  so the house P>=0.95-vs-random rule is reported but the practical verdict
  rests on (a) drift controlled to <=2pp median, (b) terminal cost vs FIXED.
  A rule that loses wealth is FAIL as a return rule even if it controls risk.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
RULES = ['FLOW', 'MOST', 'FIXED', 'NEVER', 'ANNUAL', 'MONTHLY']
ALLOCS = {'70/20/10': (0, 1, 2, [.70, .20, .10]),
          '60/40':    (0, 2, None, [.60, .40]),
          '80/20stk': (0, 1, None, [.80, .20])}
STARTS = [0.0, 2.0, 7.0]
rng_global = np.random.default_rng(7)

def load(t):
    d = yf.download(t, period='max', auto_adjust=True, progress=False)['Close']
    if hasattr(d, 'columns'): d = d.iloc[:, 0]
    return d.dropna()

class Data:
    def __init__(self, name, tickers, since):
        px = pd.DataFrame({t: load(t) for t in tickers}).dropna()
        px = px[px.index >= since]
        self.name, self.tickers, self.px = name, tickers, px
        self.dates = px.index
        # first trading day of each month
        self.midx = [i for i in range(len(px))
                     if i == 0 or self.dates[i].month != self.dates[i-1].month]
        self.mp = px.values[self.midx]                 # monthly prices
        self.md = self.dates[self.midx]

DATA = [Data('ETF', ['VOO', 'VXUS', 'BND'], '2011-02-01'),
        Data('LONG', ['SPY', 'EFA', 'AGG'], '2003-10-01')]

def waterfill(deficits, c):
    """Allocate c into positive deficits, largest first, levelling down."""
    a = np.zeros(len(deficits)); d = np.maximum(deficits, 0.0).copy()
    left = c
    while left > 1e-12 and d.max() > 1e-12:
        act = d >= d.max() - 1e-12
        nxt = d[~act].max() if (~act).any() else 0.0
        step = min(d.max() - nxt, left / act.sum())
        if step <= 1e-14: step = left / act.sum()
        a[act] += step; d[act] -= step; left -= step * act.sum()
    if left > 1e-9:                                     # c > total deficit
        a += left * (np.maximum(deficits,0) / max(np.maximum(deficits,0).sum(),1e-12)
                     if np.maximum(deficits,0).sum() > 0 else np.ones(len(d))/len(d))
    return a

def sim(D, alloc, s, months, start_size, rule, cost=COST, keep=False,
        contrib=1/12, rand=None, end_extra=False):
    """Months s..s+months-1 contribute; value at month s+months close
    (or last daily close if end_extra and s+months is past the grid)."""
    cols = [c for c in ALLOCS[alloc][:3] if c is not None]
    tgt = np.array(ALLOCS[alloc][3], float)
    P = D.mp[:, cols]
    sh = np.zeros(len(cols)); units = 0.0; sells = 0.0
    drifts, navs, vals, ratios, hist = [], [], [], [], []
    def value(m): return float(sh @ P[m])
    # initial portfolio at target, at month s close, before first contribution
    if start_size > 0:
        sh = start_size * (1 - cost) * tgt / P[s]; units = start_size
    for k in range(months):
        m = s + k; c = contrib; v0 = value(m)
        nav = v0 / units if units > 0 else 1.0
        units += c / nav
        cur = sh * P[m]
        if rand is not None:
            a = np.zeros(len(cols)); a[rand.choice(len(cols), p=tgt)] = c
        elif rule in ('FLOW', 'MOST'):
            deficit = tgt * (v0 + c) - cur
            if rule == 'FLOW': a = waterfill(deficit, c)
            else:
                a = np.zeros(len(cols)); a[int(np.argmax(deficit))] = c
        elif rule == 'NEVER' and v0 > 0:
            a = c * cur / v0
        else:
            a = c * tgt
        sh = sh + a * (1 - cost) / P[m]
        if rule == 'MONTHLY' or (rule == 'ANNUAL' and k > 0 and k % 12 == 0):
            v = value(m); want = tgt * v; have = sh * P[m]
            traded = np.abs(want - have).sum()          # buys + sells
            sells += traded / 2
            sh = want * (1 - cost * traded / v) / P[m] if v > 0 else sh
        v = value(m); w = sh * P[m] / v
        drifts.append(np.abs(w - tgt).sum() / 2 * 100)
        navs.append(v / units); vals.append(v)
        ratios.append(12 * c / v if v else np.nan)      # annual income / portfolio
        hist.append((m, sh.copy(), units))
    em = s + months
    if em < len(P):
        v_end = value(em); end_m, end_date = em, D.md[em]
        navs.append(v_end / units)
        w_end = sh * P[em] / v_end
    else:
        p_end = D.px.values[-1, cols]; v_end = float(sh @ p_end)
        end_m, end_date = len(P) - 1, D.dates[-1]
        w_end = sh * p_end / v_end
    nav = np.array(navs)
    out = dict(terminal=float(v_end),
               maxdd=float((nav/np.maximum.accumulate(nav)-1).min()),
               drift_mean=float(np.mean(drifts)), drift_max=float(np.max(drifts)),
               drift_end=float(np.abs(w_end-tgt).sum()/2*100),
               months_le2pp=float(np.mean(np.array(drifts) <= 2) * 100),
               w_end=[float(x) for x in w_end], sells=float(sells),
               ratio_end=float(ratios[-1]), ratio_med=float(np.median(ratios)))
    if keep:
        out.update(_hist=hist, _cols=cols, _tgt=tgt, _drifts=drifts,
                   _ratios=ratios, _vals=vals, _navs=navs, _s=s,
                   _months=months, _end_date=end_date)
    return out

def daily_nav(D, o):
    """Reconstruct daily unitized NAV from monthly share changes."""
    cols, hist = o['_cols'], o['_hist']
    i0 = D.midx[hist[0][0]]; i1 = len(D.dates) - 1
    sh_d = np.zeros((i1 - i0 + 1, len(cols))); un = np.zeros(i1 - i0 + 1)
    for j, (m, sh, units) in enumerate(hist):
        a = D.midx[m] - i0
        b = D.midx[hist[j+1][0]] - i0 if j + 1 < len(hist) else i1 - i0 + 1
        sh_d[a:b] = sh; un[a:b] = units
    vals = (sh_d * D.px.values[i0:i1+1][:, cols]).sum(axis=1)
    return pd.Series(vals / un, index=D.dates[i0:i1+1]), pd.Series(vals, index=D.dates[i0:i1+1])

def irr(cfs):
    t0 = cfs[0][0]
    def npv(r): return sum(a/(1+r)**((d-t0).days/365.0) for d, a in cfs)
    lo, hi = -0.9, 5.0
    for _ in range(80):
        mid = (lo+hi)/2
        if npv(mid) > 0: lo = mid
        else: hi = mid
    return (lo+hi)/2

def boot_p(diffs, n=4000, seed=7):
    d = np.asarray(diffs, float)
    if len(d) < 3: return None
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(d, size=(n, len(d)), replace=True), axis=1)
    return float((meds > 0).mean())

def cohorts(D, alloc, months, size, start_min=None):
    rows = []
    for s in range(len(D.md) - months):
        if start_min and D.md[s] < pd.Timestamp(start_min): continue
        r = {'start': str(D.md[s].date())}
        for rule in RULES:
            o = sim(D, alloc, s, months, size, rule)
            r[rule] = o['terminal']; r[rule+'_dd'] = o['maxdd']
            r[rule+'_drift'] = o['drift_mean']; r[rule+'_dmax'] = o['drift_max']
            r[rule+'_le2'] = o['months_le2pp']
        rows.append(r)
    return pd.DataFrame(rows)

def summarise(df):
    res = {}
    for rule in RULES:
        diff = (df[rule]/df['FIXED'] - 1) * 100
        res[rule] = dict(n=len(df), med_terminal=float(df[rule].median()),
            med_vs_FIXED_pct=float(diff.median()), beat_FIXED_pct=float((diff>0).mean()*100),
            bootP=boot_p(diff) if rule != 'FIXED' else None,
            worst_vs_FIXED=float(diff.min()), best_vs_FIXED=float(diff.max()),
            med_maxdd=float(df[rule+'_dd'].median()),
            med_drift_pp=float(df[rule+'_drift'].median()),
            med_driftmax_pp=float(df[rule+'_dmax'].median()),
            med_months_le2pp=float(df[rule+'_le2'].median()))
    return res

res = {'design': 'see test.py docstring, fixed 2026-12-17 before run',
       'trials': '6 rules x 3 allocations x 3 starting sizes x 2 datasets x '
                 '(5y/10y cohorts + 3y OOS cohorts + full + OOS path) = 540 cells '
                 '+ Bernstein lump leg; all reported, no winner picked',
       'data': {}, 'cohorts': {}, 'full': {}, 'oos': {}, 'bernstein': {},
       'random': {}, 'beta_alpha': {}}
paths = {}

for D in DATA:
    res['data'][D.name] = dict(tickers=D.tickers, start=str(D.md[0].date()),
        end=str(D.dates[-1].date()), months=len(D.md),
        us_buyhold_multiple=float(D.px.values[-1,0]/D.mp[0,0]))
    print(f"\n### {D.name} {D.tickers} {res['data'][D.name]}")
    for alloc in ALLOCS:
        for size in STARTS:
            for label, months, smin in [('5y',60,None), ('10y',120,None),
                                        ('3yOOS',36,'2022-01-01')]:
                df = cohorts(D, alloc, months, size, smin)
                if df.empty: continue
                key = f"{D.name}|{alloc}|start{size:g}x|{label}"
                res['cohorts'][key] = summarise(df)
                print(f"\n== {key}  n={len(df)} starts {df.start.iloc[0]}..{df.start.iloc[-1]} ==")
                print("rule | med term | vs FIXED % | beat% | bootP | worst/best % | medDD(m) | drift pp med/max | mo<=2pp%")
                for rule in RULES:
                    r = res['cohorts'][key][rule]
                    bp = '-' if r['bootP'] is None else f"{r['bootP']:.3f}"
                    print(f"{rule:7} | {r['med_terminal']:.3f} | {r['med_vs_FIXED_pct']:+.2f} | "
                          f"{r['beat_FIXED_pct']:.0f} | {bp} | {r['worst_vs_FIXED']:+.1f}/{r['best_vs_FIXED']:+.1f} | "
                          f"{r['med_maxdd']*100:.1f}% | {r['med_drift_pp']:.2f}/{r['med_driftmax_pp']:.2f} | {r['med_months_le2pp']:.0f}")

# ---- full path + OOS fresh start, IRR, daily DD, turnover, ratio decay
for D in DATA:
    oos_s = int(np.searchsorted(D.md, pd.Timestamp('2022-01-01')))
    for tag, s in [('full', 0), ('oos', oos_s)]:
        months = len(D.md) - s
        for alloc in ALLOCS:
            for size in STARTS:
                key = f"{D.name}|{alloc}|start{size:g}x"
                block = {}
                for rule in RULES:
                    o = sim(D, alloc, s, months, size, rule, keep=True)
                    nav, val = daily_nav(D, o)
                    cfs = ([(D.md[s], -size)] if size else []) + \
                          [(D.md[s+k], -1/12) for k in range(months)] + \
                          [(D.dates[-1], o['terminal'])]
                    r = {k: v for k, v in o.items() if not k.startswith('_')}
                    r['irr'] = float(irr(cfs))
                    r['maxdd_daily'] = float((nav/nav.cummax()-1).min())
                    r['vol_ann'] = float(nav.pct_change().std()*np.sqrt(252))
                    r['contributed'] = months/12
                    block[rule] = r
                    if tag == 'full':
                        paths[(D.name, alloc, size, rule)] = (o, nav, val)
                res[tag][key] = block
                f = block['FIXED']['terminal']
                print(f"\n== {tag.upper()} {key}  {D.md[s].date()}..{D.dates[-1].date()} "
                      f"contributed {months/12:.2f} ==")
                print("rule | terminal | vs FIXED % | IRR% | DDdaily | vol% | drift mean/max/end pp | mo<=2pp% | sells | end w | income/port end%")
                for rule in RULES:
                    r = block[rule]
                    print(f"{rule:7} | {r['terminal']:.3f} | {(r['terminal']/f-1)*100:+.2f} | "
                          f"{r['irr']*100:.2f} | {r['maxdd_daily']*100:.1f}% | {r['vol_ann']*100:.1f} | "
                          f"{r['drift_mean']:.2f}/{r['drift_max']:.2f}/{r['drift_end']:.2f} | "
                          f"{r['months_le2pp']:.0f} | {r['sells']:.2f} | "
                          f"{'/'.join(f'{x*100:.0f}' for x in r['w_end'])} | {r['ratio_end']*100:.1f}")

# ---- ratio decay checkpoints (FLOW, 70/20/10)
print("\n== INCOME / PORTFOLIO DECAY, FLOW 70/20/10 (annual contributions as % of portfolio, year-end) ==")
res['ratio_decay'] = {}
for D in DATA:
    for size in STARTS:
        o = paths[(D.name,'70/20/10',size,'FLOW')][0]
        yrs = {y: float(o['_ratios'][min(y*12-1, len(o['_ratios'])-1)]*100)
               for y in (1,3,5,10,15,20) if y*12-1 < len(o['_ratios'])}
        res['ratio_decay'][f"{D.name}|start{size:g}x"] = yrs
        print(D.name, f"start{size:g}x", {k: round(v,1) for k,v in yrs.items()},
              "drift pp by year:",
              {y: round(float(np.mean(o['_drifts'][(y-1)*12:y*12])),2) for y in yrs})

# ---- random-sleeve benchmark, full path 70/20/10
print("\n== RANDOM-SLEEVE BENCHMARK (500 sims, full path, 70/20/10) ==")
for D in DATA:
    for size in STARTS:
        terms = [sim(D,'70/20/10',0,len(D.md),size,'FIXED',
                     rand=np.random.default_rng(1000+i))['terminal'] for i in range(500)]
        k = f"{D.name}|start{size:g}x"
        res['random'][k] = dict(median=float(np.median(terms)),
            p10=float(np.quantile(terms,.1)), p90=float(np.quantile(terms,.9)))
        b = res['full'][f"{D.name}|70/20/10|start{size:g}x"]
        print(k, f"random med {np.median(terms):.3f} p10 {np.quantile(terms,.1):.3f} "
                 f"p90 {np.quantile(terms,.9):.3f} | FLOW {b['FLOW']['terminal']:.3f} "
                 f"FIXED {b['FIXED']['terminal']:.3f} NEVER {b['NEVER']['terminal']:.3f}")

# ---- Bernstein leg: lump sum, no contributions
print("\n== BERNSTEIN LUMP LEG (1 unit, no contributions; bonus = CAGR - weighted avg component CAGR) ==")
def lump(D, alloc, s, months, rule):
    o = sim(D, alloc, s, months, 1.0, rule, contrib=0.0)
    cols = [c for c in ALLOCS[alloc][:3] if c is not None]; tgt = np.array(ALLOCS[alloc][3])
    yrs = months/12
    em = min(s+months, len(D.mp)-1)
    comp = (D.mp[em, cols]/D.mp[s, cols])**(1/yrs) - 1 if s+months < len(D.mp) else \
           (D.px.values[-1, cols]/D.mp[s, cols])**(1/yrs) - 1
    return o['terminal']**(1/yrs)-1, float(tgt @ comp), [float(x) for x in comp], o
for D in DATA:
    oos_s = int(np.searchsorted(D.md, pd.Timestamp('2022-01-01')))
    periods = [('full', 0, len(D.md)), ('IS<2022', 0, oos_s),
               ('OOS>=2022', oos_s, len(D.md)-oos_s)]
    for alloc in ALLOCS:
        for label, s, months in periods:
            row = {}
            for rule in ['NEVER','ANNUAL','MONTHLY']:
                c, w, comp, o = lump(D, alloc, s, months, rule)
                row[rule] = dict(cagr=float(c), bonus_pp=float((c-w)*100),
                                 maxdd_m=o['maxdd'], w_end=o['w_end'])
            row['weighted_avg_cagr'] = w; row['component_cagrs'] = comp
            res['bernstein'][f"{D.name}|{alloc}|{label}"] = row
            print(f"{D.name} {alloc:9} {label:9} comp {'/'.join(f'{x*100:.1f}' for x in comp)}% "
                  f"wavg {w*100:.2f}% | " + " | ".join(
                  f"{r} {row[r]['cagr']*100:.2f}% bonus {row[r]['bonus_pp']:+.2f}pp DD {row[r]['maxdd_m']*100:.0f}% "
                  f"end {'/'.join(f'{x*100:.0f}' for x in row[r]['w_end'])}"
                  for r in ['NEVER','ANNUAL','MONTHLY']))
        # rolling 10y bonus
        b_a, b_n = [], []
        for s in range(len(D.md)-120):
            ca, w, _, _ = lump(D, alloc, s, 120, 'ANNUAL')
            cn, _, _, _ = lump(D, alloc, s, 120, 'NEVER')
            b_a.append((ca-w)*100); b_n.append((ca-cn)*100)
        res['bernstein'][f"{D.name}|{alloc}|rolling10y"] = dict(n=len(b_a),
            med_bonus_vs_wavg_pp=float(np.median(b_a)), pct_positive=float(np.mean(np.array(b_a)>0)*100),
            med_annual_minus_never_pp=float(np.median(b_n)),
            pct_annual_beats_never=float(np.mean(np.array(b_n)>0)*100))
        print(f"{D.name} {alloc:9} rolling10y n={len(b_a)} med bonus vs wavg {np.median(b_a):+.2f}pp/yr "
              f"({np.mean(np.array(b_a)>0)*100:.0f}% positive) | annual-never {np.median(b_n):+.2f}pp/yr "
              f"(beats never {np.mean(np.array(b_n)>0)*100:.0f}%)")

# does flow capture the bonus? compare IRR gaps (contribution paths, 70/20/10)
print("\n== FLOW CAPTURE CHECK: IRR(FLOW)-IRR(NEVER) vs IRR(ANNUAL)-IRR(NEVER), full path pp/yr ==")
for D in DATA:
    for alloc in ALLOCS:
        for size in STARTS:
            b = res['full'][f"{D.name}|{alloc}|start{size:g}x"]
            print(f"{D.name} {alloc:9} start{size:g}x FLOW-NEVER {(b['FLOW']['irr']-b['NEVER']['irr'])*100:+.2f} "
                  f"ANNUAL-NEVER {(b['ANNUAL']['irr']-b['NEVER']['irr'])*100:+.2f} "
                  f"MONTHLY-NEVER {(b['MONTHLY']['irr']-b['NEVER']['irr'])*100:+.2f} "
                  f"FIXED-NEVER {(b['FIXED']['irr']-b['NEVER']['irr'])*100:+.2f}")

# ---- 2x cost sensitivity, full path primary
print("\n== 2x COST (10 bps), full 70/20/10 vs FIXED % ==")
res['cost2x'] = {}
for D in DATA:
    for size in STARTS:
        t = {r: sim(D,'70/20/10',0,len(D.md),size,r,cost=0.0010)['terminal'] for r in RULES}
        res['cost2x'][f"{D.name}|start{size:g}x"] = {r: float((t[r]/t['FIXED']-1)*100) for r in RULES}
        print(D.name, f"start{size:g}x", {r: round((t[r]/t['FIXED']-1)*100,2) for r in RULES})

# ---- beta/alpha of FLOW NAV vs US index (daily, rf=0)
def beta_alpha(D, nav, since=None):
    r = nav.pct_change().dropna()
    m = D.px.iloc[:,0].pct_change().reindex(r.index)
    if since: r, m = r[r.index>=since], m[m.index>=since]
    b = float(np.cov(r,m)[0,1]/np.var(m,ddof=1))
    return dict(beta=round(b,3), alpha_ann=round(float((r.mean()-b*m.mean())*252),4))
for D in DATA:
    for size in STARTS:
        nav = paths[(D.name,'70/20/10',size,'FLOW')][1]
        res['beta_alpha'][f"{D.name}|FLOW70/20/10|start{size:g}x"] = dict(
            full=beta_alpha(D,nav), oos=beta_alpha(D,nav,'2022-01-01'))
print("\nbeta/alpha FLOW 70/20/10 vs US index, rf=0:", json.dumps(res['beta_alpha'], indent=1))

# ---- audit: independent recomputation, ETF 70/20/10 start7x FLOW + ANNUAL
print("\n== AUDIT (second code path: pandas rows, dict of shares) ==")
def audit(D, weights, cols, size, rule):
    P = D.mp[:, cols]; sh = [size*0.9995*w/P[0][i] for i,w in enumerate(weights)]
    for m in range(len(P)):
        cur = [sh[i]*P[m][i] for i in range(len(cols))]; v = sum(cur); c = 1/12
        if rule == 'FLOW':
            # greedy cent-by-cent-ish: 10000 slices to largest remaining deficit
            a = [0.0]*len(cols); dfc = [weights[i]*(v+c)-cur[i] for i in range(len(cols))]
            for _ in range(10000):
                i = max(range(len(cols)), key=lambda j: dfc[j])
                if dfc[i] <= 0: i = 0
                a[i] += c/10000; dfc[i] -= c/10000
        else:
            a = [c*w for w in weights]
        sh = [sh[i] + a[i]*0.9995/P[m][i] for i in range(len(cols))]
        if rule == 'ANNUAL' and m > 0 and m % 12 == 0:
            cur = [sh[i]*P[m][i] for i in range(len(cols))]; v = sum(cur)
            traded = sum(abs(weights[i]*v-cur[i]) for i in range(len(cols)))
            sh = [weights[i]*v*(1-0.0005*traded/v)/P[m][i] for i in range(len(cols))]
    return sum(sh[i]*D.px.values[-1,cols[i]] for i in range(len(cols)))
res['audit'] = {}
for rule in ['FLOW','ANNUAL']:
    a = audit(DATA[0], [.7,.2,.1], [0,1,2], 7.0, rule)
    main = res['full']['ETF|70/20/10|start7x'][rule]['terminal']
    res['audit'][rule] = dict(main=main, audit=float(a), diff_pct=float((a/main-1)*100))
    print(rule, f"main {main:.6f} audit {a:.6f} diff {(a/main-1)*100:+.4f}%")

# ---- chart
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(3, 1, figsize=(12, 11), sharex=False)
D = DATA[1]                                    # LONG: includes 2008
for rule, c in [('FLOW','#1f77b4'),('FIXED','#2ca02c'),('NEVER','#d62728'),('ANNUAL','#9467bd')]:
    nav = paths[('LONG','70/20/10',7.0,rule)][1]
    ax[0].plot(nav.index, nav/nav.iloc[0], label=f"{rule} 70/20/10 start7x", color=c, lw=1.4)
us = D.px.iloc[:,0]; us = us[us.index>=D.md[0]]
ax[0].plot(us.index, us/us.iloc[0], label='SPY buy-and-hold', color='k', lw=1, ls='--')
ba = res['beta_alpha']['LONG|FLOW70/20/10|start7x']
ax[0].axvline(pd.Timestamp('2022-01-01'), color='grey', ls=':')
ax[0].text(pd.Timestamp('2022-02-01'), ax[0].get_ylim()[0], 'OOS', fontsize=9)
ax[0].set_yscale('log'); ax[0].legend(fontsize=9, ncol=3); ax[0].grid(alpha=.3)
ax[0].set_title(f"Rebalance by contributions — LONG proxy SPY/EFA/AGG 70/20/10, unitized NAV\n"
    f"FLOW beta vs SPY {ba['full']['beta']} alpha {ba['full']['alpha_ann']*100:+.1f}%/yr full; "
    f"beta {ba['oos']['beta']} alpha {ba['oos']['alpha_ann']*100:+.1f}%/yr OOS (rf=0)", fontsize=11)
for size, c in [(0.0,'#1f77b4'),(2.0,'#ff7f0e'),(7.0,'#d62728')]:
    for rule, ls in [('FLOW','-'),('FIXED','--'),('NEVER',':')]:
        o = paths[('LONG','70/20/10',size,rule)][0]
        ax[1].plot(D.md, o['_drifts'], color=c, ls=ls, lw=1.2,
                   label=f"{rule} start{size:g}x")
ax[1].axhline(2, color='grey', lw=.8); ax[1].grid(alpha=.3)
ax[1].set_ylabel('drift from target, pp'); ax[1].legend(fontsize=8, ncol=3)
ax[1].set_title('Drift (sum|w-target|/2): solid=FLOW dashed=FIXED dotted=NEVER', fontsize=11)
for name in ('LONG','ETF'):
    DD = DATA[1] if name=='LONG' else DATA[0]
    for size, c in [(0.0,'#1f77b4'),(2.0,'#ff7f0e'),(7.0,'#d62728')]:
        o = paths[(name,'70/20/10',size,'FLOW')][0]
        ax[2].plot(DD.md, np.array(o['_ratios'])*100, color=c,
                   ls='-' if name=='LONG' else '--', lw=1.3,
                   label=f"{name} start{size:g}x")
ax[2].set_yscale('log'); ax[2].grid(alpha=.3, which='both'); ax[2].legend(fontsize=9, ncol=3)
ax[2].set_ylabel('annual income / portfolio, %')
ax[2].set_title('Why flow stops working: contribution-to-portfolio ratio decay', fontsize=11)
fig.tight_layout()
os.makedirs(f"{HERE}/img", exist_ok=True)
fig.savefig(f"{HERE}/img/chart.webp", dpi=130)
print("\nchart saved")
json.dump(res, open(f"{HERE}/results.json","w"), indent=1, default=float)
print("results.json written")
