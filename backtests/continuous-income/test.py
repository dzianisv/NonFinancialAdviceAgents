#!/usr/bin/env python3
"""Continuous-income investing: does any timing/reserve rule beat investing
each monthly contribution immediately into VOO?

HYPOTHESIS (written before the run, 2026-12-17): No. Income cannot be
invested before it exists, so a reserve is cash deliberately idled after it
arrives. Markets rise more often than they fall (Maggiulli, Just Keep Buying,
ch.14), so idle cash should cost more on median than dip discounts repay.
Reserve rules should cut drawdown a little, mostly early when the portfolio
is small relative to contributions; later the portfolio dwarfs income and
the reserve becomes a rounding error. Dip-wait without forced deployment
should be worst.

DESIGN (fixed before running, nothing tuned):
- Contributions: 1/12 unit on the first trading day of each month
  (1 unit/year; amounts normalized, scale-free). VOO from Oct 2010
  (first full month after inception) to the last close. Idle cash in BIL.
  5 bps per buy. Drawdown signal from SPY 252-day closing high (VOO has no
  252d history in 2010; same index). Credit widening = HYG/LQD 21-day
  ratio change < 0. Signals from the PRIOR close, trades at today's close.
- IS/OOS declared first: rules are fixed/book-round parameters, nothing fit
  on IS. OOS judge = fresh contributor 2022-01..end + complete 3y cohorts
  starting >=2022. Full path and rolling 5y/10y cohorts are context +
  consistency (no complete 5y cohort starts >=2022 yet).
- Trials N=13 strategies (below) x 3 cohort horizons. All reported, median
  trial shown; no winner selected without deflation note.
- Benchmarks: A immediate DCA (the bar), VOO buy-and-hold (NAV), random-delay
  (each contribution delayed uniform 0-252 trading days, 500 sims).
- Verdict (house): a rule PASSes only if OOS cohort median > A, bootstrap
  P(median diff>0)>=0.95, n>=20, and it is not carried by one sub-period.
  Median diff <=0 = FAIL as a return rule. Overlapping cohorts make P an
  upper bound on confidence.

STRATEGIES
A        immediate: 100% each month into VOO
B10/15/20    dip-wait: all cash in BIL, deploy everything whenever prior
             close drawdown <= -10/-15/-20% (first such close deploys; cash
             arriving while still at/below also deploys)
B10f/15f/20f same + each cash lot forced in after 12 months
C80/C50  base+reserve 80/20 and 50/50: base immediate; reserve ladder
         1/3 at -10%, 1/2 of remainder at -15%, all at -20% (tiers re-arm
         when drawdown recovers above -5%; reserve arriving at <=-20%
         deploys at once); reserve lots expire into VOO after 12 months
D80/D50  same ladder, but a tier fires only if credit is also widening
E        3-month buffer: contributions first refill a BIL buffer to 0.25
         unit while drawdown > -10%, rest immediate; whole buffer deploys
         at <=-15%. No expiry (buffer is the point).
F        annual lump: save 12 contributions, invest on the 12th (drag control)

Portfolio drawdown is measured on unitized NAV (contributions buy units at
NAV), because raw portfolio value hides losses behind inflows. IRR is
money-weighted; CAGR of portfolio value would be meaningless with inflows.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
STRATS = ['A','B10','B15','B20','B10f','B15f','B20f','C80','C50','D80','D50','E','F']

def load(t):
    d = yf.download(t, period='max', auto_adjust=True, progress=False)['Close']
    if hasattr(d, 'columns'): d = d.iloc[:, 0]
    return d.dropna()

px = pd.DataFrame({t: load(t) for t in ['VOO','SPY','HYG','LQD','BIL']})
spy = px.SPY.dropna()
dd_all = spy/spy.rolling(252).max() - 1
px = px.dropna()
px = px[px.index >= '2010-09-01']
dates = px.index
voo, bil = px.VOO.values, px.BIL.values
dd = dd_all.reindex(dates).values
ratio = (px.HYG/px.LQD)
widen = (ratio.pct_change(21) < 0).values
N = len(dates)
# monthly contribution days: first trading day of month, from Oct 2010
CONTRIB = [i for i in range(N) if (i == 0 or dates[i].month != dates[i-1].month)
           and dates[i] >= pd.Timestamp('2010-10-01')]
EXPIRY = {i: int(dates.searchsorted(dates[i] + pd.DateOffset(months=12))) for i in range(N)}

def sim(s, n_months, end_i, strat, cost=COST, keep_path=False):
    """Contributions CONTRIB[s:s+n_months], evaluate close of end_i.
    Cash lots: [bil_shares, birth_i]. Returns stats dict."""
    contrib = {CONTRIB[s+k]: k for k in range(n_months)}
    start_i = CONTRIB[s]
    shares, lots, units, money = 0.0, [], 0.0, 0.0
    tiers = [False, False, False]          # -10/-15/-20 used this episode
    spent = wait_dd = deployed = 0.0        # voo $ spent, $-days waited, $ deployed from cash
    navs, vals, cashpct = [], [], []
    thr = {'B10':.10,'B15':.15,'B20':.20,'B10f':.10,'B15f':.15,'B20f':.20}.get(strat)
    base = {'C80':.8,'D80':.8,'C50':.5,'D50':.5}.get(strat)

    def buy(dollars, i):
        nonlocal shares, spent
        if dollars <= 1e-12: return
        shares += dollars*(1-cost)/voo[i]; spent += dollars
    def deploy_lots(i, frac=1.0, which=None):
        nonlocal wait_dd, deployed
        total = 0.0; keep = []
        for j, (bsh, bi) in enumerate(lots):
            if which is not None and j not in which:
                keep.append([bsh, bi]); continue
            d = bsh*frac*bil[i]; total += d
            wait_dd += d*(dates[i]-dates[bi]).days; deployed += d
            if frac < 1.0: keep.append([bsh*(1-frac), bi])
        lots[:] = [l for l in keep if l[0] > 1e-14]
        buy(total, i)
    def cash_val(i): return sum(bsh*bil[i] for bsh, _ in lots)

    for i in range(start_i, end_i+1):
        pdd = dd[i-1] if i > 0 else 0.0            # prior close signal
        pw  = bool(widen[i-1]) if i > 0 else False
        if i in contrib:
            k = contrib[i]; c = 1/12
            v0 = shares*voo[i] + cash_val(i)
            units += c/(v0/units) if units > 0 else c
            money += c
            if strat == 'A': buy(c, i)
            elif strat == 'E':
                room = max(0.0, 0.25 - cash_val(i)) if pdd > -0.10 else 0.0
                to_buf = min(c, room)
                if to_buf > 0: lots.append([to_buf/bil[i], i])
                buy(c - to_buf, i)
            elif base is not None:
                buy(c*base, i); lots.append([c*(1-base)/bil[i], i])
            else:
                lots.append([c/bil[i], i])
                if strat == 'F' and k % 12 == 11: deploy_lots(i)
        # expiry / forced (12 months per lot)
        if strat.endswith('f') or base is not None:
            old = {j for j, (_, bi) in enumerate(lots) if i >= EXPIRY[bi]}
            if old: deploy_lots(i, which=old)
        # dip deployment
        if thr is not None and lots and pdd <= -thr:
            deploy_lots(i)
        elif strat == 'E' and lots and pdd <= -0.15:
            deploy_lots(i)
        elif base is not None:
            if pdd > -0.05: tiers = [False, False, False]
            gate = pw if strat.startswith('D') else True
            if gate and lots:
                if pdd <= -0.20:
                    deploy_lots(i); tiers = [True, True, True]
                else:
                    if pdd <= -0.10 and not tiers[0]: deploy_lots(i, 1/3); tiers[0] = True
                    if pdd <= -0.15 and not tiers[1]: deploy_lots(i, 1/2); tiers[1] = True
        v = shares*voo[i] + cash_val(i)
        if keep_path:
            navs.append(v/units if units else 1.0); vals.append(v)
            cashpct.append(cash_val(i)/v if v else 0.0)
        elif i % 5 == 0 or i == end_i:
            navs.append(v/units if units else 1.0); cashpct.append(cash_val(i)/v if v else 0.0)
    v = shares*voo[end_i] + cash_val(end_i)
    nav = np.array(navs)
    maxdd = float((nav/np.maximum.accumulate(nav) - 1).min())
    # IRR: bisection, annual, actual/365
    cfs = [(dates[CONTRIB[s+k]], -1/12) for k in range(n_months)] + [(dates[end_i], v)]
    t0 = cfs[0][0]
    def npv(r): return sum(a/(1+r)**((d-t0).days/365.0) for d, a in cfs)
    lo, hi = -0.9, 5.0
    for _ in range(80):
        mid = (lo+hi)/2
        if npv(mid) > 0: lo = mid
        else: hi = mid
    out = dict(terminal=float(v), contributed=float(money), per_unit=float(v/money),
               irr=float((lo+hi)/2), maxdd_nav=maxdd,
               cash_end=float(cash_val(end_i)), avg_cash_pct=float(np.mean(cashpct)),
               avg_wait_days=float(wait_dd/deployed) if deployed else 0.0,
               avg_cost=float(spent/shares) if shares else None, shares=float(shares))
    if keep_path:
        ix = dates[start_i:end_i+1]
        out['_nav'] = pd.Series(navs, index=ix); out['_val'] = pd.Series(vals, index=ix)
        out['_cashpct'] = pd.Series(cashpct, index=ix)
    return out

def cohorts(months, start_min=None, start_max=None):
    rows = []
    for s in range(len(CONTRIB)):
        if s + months >= len(CONTRIB): break
        d = dates[CONTRIB[s]]
        if start_min and d < pd.Timestamp(start_min): continue
        if start_max and d > pd.Timestamp(start_max): continue
        end_i = CONTRIB[s+months]           # evaluate that close, before its contribution
        r = {'start': str(d.date())}
        for st in STRATS:
            o = sim(s, months, end_i, st)
            r[st] = o['terminal']; r[st+'_dd'] = o['maxdd_nav']; r[st+'_irr'] = o['irr']
        rows.append(r)
    return pd.DataFrame(rows)

def boot_p(diffs, n=10000, seed=7):
    d = np.asarray(diffs); rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(d, size=(n, len(d)), replace=True), axis=1)
    return float((meds > 0).mean())

def cohort_table(df, label, months):
    print(f"\n== {label}: n={len(df)} cohorts, {months//12}y, contributed {months/12:.0f} units ==")
    print("strat | med terminal | med vs A % | beat A % | bootP | worst vs A % | best vs A % | med NAVmaxDD | worst cohort terminal")
    res = {}
    for st in STRATS:
        diff = (df[st]/df['A'] - 1)*100
        res[st] = dict(n=len(df), med_terminal=float(df[st].median()),
                       med_vs_A_pct=float(diff.median()), beat_A_pct=float((diff > 0).mean()*100),
                       bootP=boot_p(diff) if st != 'A' else None,
                       worst_vs_A_pct=float(diff.min()), best_vs_A_pct=float(diff.max()),
                       med_maxdd=float(df[st+'_dd'].median()), worst_terminal=float(df[st].min()),
                       med_irr=float(df[st+'_irr'].median()))
        r = res[st]
        print(f"{st:5} | {r['med_terminal']:.3f} | {r['med_vs_A_pct']:+.2f} | {r['beat_A_pct']:.0f} | "
              f"{r['bootP'] if r['bootP'] is None else round(r['bootP'],3)} | {r['worst_vs_A_pct']:+.2f} | {r['best_vs_A_pct']:+.2f} | "
              f"{r['med_maxdd']*100:.1f}% | {r['worst_terminal']:.3f}")
    return res

res = {'data': dict(start=str(dates[CONTRIB[0]].date()), end=str(dates[-1].date()),
                    n_contributions=len(CONTRIB), voo_last=float(voo[-1])),
       'trials': '13 strategies x 3 cohort horizons (3y OOS, 5y, 10y) + full path + episodes; parameters fixed pre-run, nothing tuned'}

# ---- full path ----
print(f"data {res['data']}")
full = {}
print("\n== FULL PATH Oct2010..end, monthly 1/12 ==")
print("strat | terminal | per unit contrib | vs A % | IRR % | NAVmaxDD | avg cash % | avg wait d | cash end | avg cost vs A %")
paths = {}
for st in STRATS:
    o = sim(0, len(CONTRIB), N-1, st, keep_path=True)
    paths[st] = o; full[st] = {k: v for k, v in o.items() if not k.startswith('_')}
for st in STRATS:
    o = full[st]
    print(f"{st:5} | {o['terminal']:.3f} | {o['per_unit']:.3f} | {(o['terminal']/full['A']['terminal']-1)*100:+.2f} | "
          f"{o['irr']*100:.2f} | {o['maxdd_nav']*100:.1f}% | {o['avg_cash_pct']*100:.1f} | {o['avg_wait_days']:.0f} | "
          f"{o['cash_end']:.3f} | {(o['avg_cost']/full['A']['avg_cost']-1)*100:+.1f}")
res['full'] = full
print(f"contributed {full['A']['contributed']:.3f} units; VOO buy-hold Oct2010..end x{voo[-1]/voo[CONTRIB[0]]:.3f} "
      f"(CAGR {((voo[-1]/voo[CONTRIB[0]])**(365/(dates[-1]-dates[CONTRIB[0]]).days)-1)*100:.1f}%)")
res['voo_buyhold_multiple'] = float(voo[-1]/voo[CONTRIB[0]])

# random-delay benchmark, full path
rng = np.random.default_rng(11); terms = []
for _ in range(500):
    sh = cash = 0.0
    for i in CONTRIB:
        j = i + int(rng.integers(0, 253))
        if j >= N: cash += (1/12)*bil[-1]/bil[i]
        else: sh += (1/12)*(bil[j]/bil[i])*(1-COST)/voo[j]
    terms.append(sh*voo[-1] + cash)
res['random_delay'] = dict(median=float(np.median(terms)), p10=float(np.quantile(terms,.1)),
                           p90=float(np.quantile(terms,.9)))
print(f"random-delay (0-252d each contribution, 500 sims) median {np.median(terms):.3f} "
      f"p10 {np.quantile(terms,.1):.3f} p90 {np.quantile(terms,.9):.3f} vs A {full['A']['terminal']:.3f}")

# beta/alpha of NAV vs VOO (daily, rf=0 stated; BIL is inside the strategies)
def beta_alpha(nav, since=None):
    r = nav.pct_change().dropna()
    m = px.VOO.pct_change().reindex(r.index)
    if since: r, m = r[r.index >= since], m[m.index >= since]
    b = float(np.cov(r, m)[0,1]/np.var(m, ddof=1))
    a = float((r.mean() - b*m.mean())*252)
    return dict(beta=round(b,3), alpha_ann=round(a,4))
res['beta_alpha'] = {st: dict(full=beta_alpha(paths[st]['_nav']),
                              oos=beta_alpha(paths[st]['_nav'], '2022-01-01')) for st in ['A','C80','C50','D80','B15f','E','F']}
print("\nbeta/alpha NAV vs VOO (rf=0):", json.dumps(res['beta_alpha']))

# ---- cohorts ----
c5 = cohorts(60); res['cohorts_5y'] = cohort_table(c5, 'ROLLING 5Y (all starts)', 60)
c10 = cohorts(120); res['cohorts_10y'] = cohort_table(c10, 'ROLLING 10Y', 120)
c3o = cohorts(36, start_min='2022-01-01'); res['cohorts_3y_oos'] = cohort_table(c3o, 'OOS 3Y starts>=2022 (overlap! effective n << n)', 36)
c3i = cohorts(36, start_max='2018-12-31'); res['cohorts_3y_is'] = cohort_table(c3i, 'IS 3Y starts<=2018 (purged: windows end <2022)', 36)
c5.to_csv(os.path.join(HERE,'cohorts_5y.csv'), index=False)

# fresh OOS contributor 2022-01..end
s22 = next(s for s in range(len(CONTRIB)) if dates[CONTRIB[s]] >= pd.Timestamp('2022-01-01'))
print(f"\n== OOS FRESH CONTRIBUTOR {dates[CONTRIB[s22]].date()}..end ({len(CONTRIB)-s22} contributions) ==")
oos = {}
for st in STRATS:
    o = sim(s22, len(CONTRIB)-s22, N-1, st); oos[st] = o
for st in STRATS:
    o = oos[st]
    print(f"{st:5} | terminal {o['terminal']:.3f} | vs A {(o['terminal']/oos['A']['terminal']-1)*100:+.2f}% | IRR {o['irr']*100:.2f}% | "
          f"NAVmaxDD {o['maxdd_nav']*100:.1f}% | avg cash {o['avg_cash_pct']*100:.1f}% | cash end {o['cash_end']:.3f}")
res['oos_fresh'] = oos

# sub-period NAV returns, full path (seasoned portfolio)
print("\n== SUB-PERIOD NAV return % (full path, seasoned) ==")
periods = [('2011-19','2011-01-01','2019-12-31'),('2020','2020-01-01','2020-12-31'),
           ('2021','2021-01-01','2021-12-31'),('2022','2022-01-01','2022-12-31'),
           ('2023-24','2023-01-01','2024-12-31'),('2025','2025-01-01','2025-12-31'),
           ('2026YTD','2026-01-01','2026-12-31')]
sub = {}
for lab, a, b in periods:
    sub[lab] = {}
    for st in ['A','C80','C50','D80','B15f','B20','E','F']:
        nav = paths[st]['_nav']; seg = nav[(nav.index >= a) & (nav.index <= b)]
        prev = nav[nav.index < a]
        base_v = prev.iloc[-1] if len(prev) else seg.iloc[0]
        sub[lab][st] = float(seg.iloc[-1]/base_v - 1)
    print(lab, " ".join(f"{st} {sub[lab][st]*100:+.1f}" for st in sub[lab]))
res['subperiods'] = sub

# ---- episodes: fresh contributor, reserve starts EMPTY (understates reserve) ----
print("\n== EPISODES fresh contributor (reserve empty at start) ==")
eps = {}
for lab, d0 in [('2020 COVID','2020-01-01'), ('2022 bear','2022-01-01'), ('2025-26','2025-01-01')]:
    s = next(s for s in range(len(CONTRIB)) if dates[CONTRIB[s]] >= pd.Timestamp(d0))
    months = min(36, len(CONTRIB)-s)
    end_i = CONTRIB[s+months] if s+months < len(CONTRIB) else N-1
    cens = months < 36
    print(f"-- {lab}: start {dates[CONTRIB[s]].date()}, {months} contributions, eval {dates[end_i].date()}"
          f"{' CENSORED (not 36m)' if cens else ' (+36m)'}; VOO {voo[CONTRIB[s]]:.1f} -> {voo[end_i]:.1f}")
    eps[lab] = {}
    for st in ['A','B15f','B20f','C80','C50','D80','E','F']:
        o = sim(s, months, end_i, st); eps[lab][st] = o
    for st, o in eps[lab].items():
        print(f"   {st:5} terminal {o['terminal']:.3f} vs A {(o['terminal']/eps[lab]['A']['terminal']-1)*100:+.2f}% "
              f"IRR {o['irr']*100:+.1f}% NAVmaxDD {o['maxdd_nav']*100:.1f}% avgCost {o['avg_cost']:.1f} "
              f"({(o['avg_cost']/eps[lab]['A']['avg_cost']-1)*100:+.1f}% vs A) cashEnd {o['cash_end']:.3f}")
res['episodes'] = eps

# seasoned-reserve check: start 3y before each crash, evaluate crash+36m window end
print("\n== EPISODES seasoned (start 36m before, eval 36m after episode start where possible) ==")
seas = {}
for lab, d0 in [('2020 COVID','2020-01-01'), ('2022 bear','2022-01-01'), ('2025-26','2025-01-01')]:
    se = next(s for s in range(len(CONTRIB)) if dates[CONTRIB[s]] >= pd.Timestamp(d0))
    s = se - 36; months = min(72, len(CONTRIB)-s)
    end_i = CONTRIB[s+months] if s+months < len(CONTRIB) else N-1
    print(f"-- {lab}: start {dates[CONTRIB[s]].date()}, {months} contributions, eval {dates[end_i].date()}")
    seas[lab] = {st: sim(s, months, end_i, st) for st in ['A','B15f','C80','C50','D80','E']}
    for st, o in seas[lab].items():
        print(f"   {st:5} terminal {o['terminal']:.3f} vs A {(o['terminal']/seas[lab]['A']['terminal']-1)*100:+.2f}% "
              f"NAVmaxDD {o['maxdd_nav']*100:.1f}% avgCash {o['avg_cash_pct']*100:.1f}%")
res['episodes_seasoned'] = seas

# cost sensitivity 10bps
res['cost_10bps'] = {st: sim(0, len(CONTRIB), N-1, st, cost=0.0010)['terminal'] for st in ['A','C80','B15f']}
print("\n10bps full terminal:", {k: round(v,3) for k,v in res['cost_10bps'].items()})

# ---- audit: independent recomputation of A full + one C80 cohort ----
sh = sum((1/12)*(1-COST)/voo[i] for i in CONTRIB)
audit_A = sh*voo[-1]
print(f"\nAUDIT A full independent {audit_A:.6f} vs sim {full['A']['terminal']:.6f} diff {abs(audit_A-full['A']['terminal']):.2e}")
# A cohort 2020-01 5y by direct sum
s = next(s for s in range(len(CONTRIB)) if dates[CONTRIB[s]] >= pd.Timestamp('2020-01-01'))
direct = sum((1/12)*(1-COST)/voo[CONTRIB[s+k]] for k in range(60))*voo[CONTRIB[s+60]]
row = c5[c5.start == str(dates[CONTRIB[s]].date())].iloc[0]
print(f"AUDIT A 5y cohort {row.start} direct {direct:.6f} vs table {row.A:.6f}")
res['audit'] = dict(A_full_direct=float(audit_A), A_cohort_direct=float(direct), A_cohort_table=float(row.A))

json.dump(res, open(os.path.join(HERE,'results.json'),'w'), indent=1, default=float)

# ---- chart ----
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12,8), height_ratios=[3,2], sharex=True)
money_in = pd.Series(np.nan, index=dates[CONTRIB[0]:])
m = 0.0
cs = set(CONTRIB)
vals_m = []
for i in range(CONTRIB[0], N):
    if i in cs: m += 1/12
    vals_m.append(m)
ax.plot(dates[CONTRIB[0]:], vals_m, 'k--', lw=1, label='money contributed')
show = ['A','C80','C50','D80','B15f','B20','E','F']
labels = {'A':'A immediate monthly','C80':'C80 80/20 ladder','C50':'C50 50/50 ladder',
          'D80':'D80 credit-gated 80/20','B15f':'B15f wait -15% (12m force)','B20':'B20 wait -20% no force',
          'E':'E 3-month buffer','F':'F annual lump'}
for st in show:
    v = paths[st]['_val']
    ax.plot(v.index, v, lw=1.6 if st=='A' else 1.1, label=f"{labels[st]}  {full[st]['terminal']:.2f}")
    ax2.plot(v.index, (v/paths['A']['_val']-1)*100, lw=1.1, label=st)
for a in (ax, ax2): a.axvline(pd.Timestamp('2022-01-01'), color='gray', ls=':', lw=1)
ax.text(pd.Timestamp('2022-02-01'), ax.get_ylim()[1]*0.05, 'OOS ->', fontsize=9, color='gray')
ba = res['beta_alpha']
ax.set_title('Continuous income into VOO: 1 unit/year monthly, Oct 2010 - Dec 2026\n'
             f"NAV beta/alpha vs VOO (rf=0): C80 full {ba['C80']['full']['beta']}/{ba['C80']['full']['alpha_ann']*100:+.2f}%  "
             f"OOS {ba['C80']['oos']['beta']}/{ba['C80']['oos']['alpha_ann']*100:+.2f}% | "
             f"B15f full {ba['B15f']['full']['beta']}/{ba['B15f']['full']['alpha_ann']*100:+.2f}%  "
             f"OOS {ba['B15f']['oos']['beta']}/{ba['B15f']['oos']['alpha_ann']*100:+.2f}%", fontsize=10)
ax.set_ylabel('portfolio (units)'); ax.legend(fontsize=8, ncol=3, loc='upper left'); ax.grid(alpha=.3)
ax2.axhline(0, color='k', lw=.8); ax2.set_ylabel('vs immediate A (%)'); ax2.grid(alpha=.3)
ax2.legend(fontsize=8, ncol=8, loc='lower left')
fig.tight_layout()
fig.savefig(os.path.join(HERE,'img','chart.webp'), dpi=140)
print("chart saved; results.json saved")
