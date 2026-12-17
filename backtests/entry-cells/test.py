#!/usr/bin/env python3
"""Entry cells: (A) a deep limit on a name NOT in a dip, vs buy-now / VOO /
the proven fresh -20% trigger; (B) the exact live 50/50 tranche cells.

Hypotheses (recorded 2026-12-17, before the run):

A. A Stage-2 name only shallowly below its high (the live shape: -9.7% vs the
252d closing high, Stage 2, analyst entry 14.5% below the current price,
which would be about -23% drawdown if reached) is worth waiting for at that
limit, because the limit roughly coincides with a proven -20% dip entry.
Starter-limits (H-050 FAIL) tested limits BELOW a fresh -20%/-25% trigger and
missed-entry (H-091 FAIL) tested waiting after a trigger fired and rallied.
Neither tested this cell: no trigger has fired yet, so "wait for the trigger"
is a genuinely different alternative from "wait for a fixed price", and the
suite has to price the difference. A fixed limit and a rolling trigger are
not the same instrument. The trigger re-bases when the stock rises first (a
-20% close off a new high can sit far above the old limit) and when the old
high rolls out of the 252d window; the limit never moves.

B. The two exact 50/50 cells in the live buy plans (50% now + 50% at the
-25% level OR 28 calendar days, whichever first; and 50% now + 50% at 23
calendar days, date only) sit on the deployment plateau rather than being
dominated. Tranche-rules (4ab811f, H-037) tested the generic price-or-date
form at a 20-trading-day cap, which is a neighbour, not proof of these exact
calendar cells -- 28 calendar days over the year-end holidays is 18 trading
days, and the 23-day date-only cell was never run at all. Drop-deployment
(bea875b, H-031) supplies the 50/25/25 hybrid comparator.

Untestable legs, stated up front: the monthly-revenue check attached to the
23-day date tranche has no defined threshold, no free point-in-time consensus
to judge a print against, and one name, so only its date leg is tested here.
Position size as a share of a portfolio is the owner's choice, not a market
hypothesis, and no suite can test it. The stop-add clause is H-038 (FAIL /
dead letter on a -25%-or-date trigger) and is not re-run; requiring widening
credit again before tranche 2 fires is H-039, still untested, and is not part
of these cells.

Method. $1 per cohort, idle cash in BIL, 5 bps per buy, 252d horizon (126d
secondary), close-based fills bought at that close (starter-limits convention;
intraday touches ignored, so fill rates are slightly understated). Credit is
the HYG/LQD 21d change, a labelled proxy. IS <2022 with the 252d purge,
OOS >=2022 headline. Paired bootstrap on the MEAN difference, because
unfilled cohorts cluster at BIL and a median alone hides them.

A cohorts: month-end decision points from 2011 where the name is Stage 2
(close above the 150d mean, mean above its level 21d earlier -- Weinstein's
30-week line) and 5-15% below its trailing 252d closing high. A tight band
(7.5-12.5%, around the live -9.7%) is reported beside it. Month-ends, not
every day, so n is decision points rather than overlapping days; cohorts
still cluster in selloffs and forward windows still overlap.
  NOW         buy the name now (buy-and-hold from the decision)
  VOO         buy VOO now and stop waiting
  LIMIT145    fixed limit 14.5% below the decision close, resting 252d,
              unfilled stays in BIL (the exact live shape)
  LIMIT15     15% below (round neighbour)
  LIMIT126    same limit, 126d expiry, then BIL
  LIMIT126F   same limit, forced buy at 126d if unfilled
  HALF        half now, half at the 14.5% limit
  LIMIT_VOO   park in VOO instead of BIL, switch into the name on a fill
  TRIG20      BIL until the first close <= -20% vs the ROLLING 252d high,
              then lump; never fires = BIL (the H-001 rule as a waiting rule)
  FIXED20     BIL until the first close <= 80% of the high as it stood on the
              decision day (a price, like the limit, but at the -20% level)
  TRIG_HYB    TRIG20, then the drop-deployment 50/25/25 hybrid from the
              trigger instead of a lump
Universes: Pool30 (Suite 1), MagW (Mag-7 + watchlist, hindsight, higher vol --
closest to the live name), G2010 (2010-vintage giants, honest).

B episodes: fresh -20% closes from 2016, tranche-rules definitions unchanged
(re-arm above -10%, every later level vs the episode's reference high).
Headline is widening-credit episodes pooled, because both live plans require
widening at the start; all-credit and narrowing sit beside it as context.
Calendar triggers fire on the first trading day on or after decision+Nd.
  LUMP, GEN20 (-25% or 20td, the 4ab811f generic), DATE20, PRICE (-25% only),
  HYBRID (50/25/25: -25% or 21td, -30% or 63td),
  MSFT_X (50/50, -25% or +28 calendar days), TSM_X (50/50, +23 calendar days),
  neighbours MSFT_14c/42c/P225/P275, TSM_14c/35c/49c, and ratio neighbours
  MSFT_75/25, TSM_75/25 (first tranche 75% or 25%, same trigger).

Trials: A 11 strategies x 3 universes x 2 bands = 66 cells; B 18 strategies
x 2 universes x 3 credit slices = 108 cells; horizons and sub-periods are
reported, not selected on. No parameter was chosen by looking at OOS -- every
number above comes from a live plan, a prior suite, or a round neighbour.
Benchmarks: buy-now / lump, VOO over the same windows, BIL, and same-asset
random-day entry. Hindsight-universe caveat applies to Pool30 and MagW.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
MAG7 = ['AAPL','MSFT','GOOGL','AMZN','NVDA','META','TSLA']
MAGW = "AAPL MSFT GOOGL AMZN NVDA META TSLA AVGO TSM ASML AMD PLTR COIN".split()
POOL30 = ["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX","JPM","BAC",
 "GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG","PEP","XOM","CVX",
 "LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
G2010 = ("XOM AAPL MSFT BRK-B PG JNJ GE JPM WMT CVX IBM BAC PFE CSCO ORCL GOOGL "
 "C MRK PEP KO T VZ INTC HD UNH MCD ABT AMZN GS SLB DIS").split()
COST = 0.0005
SPLIT = pd.Timestamp('2022-01-01')
A_STRATS = ['NOW','VOO','LIMIT145','LIMIT15','LIMIT126','LIMIT126F','HALF',
            'LIMIT_VOO','TRIG20','FIXED20','TRIG_HYB']
B_STRATS = ['LUMP','MSFT_X','TSM_X','HYBRID','GEN20','DATE20','PRICE',
            'MSFT_14c','MSFT_42c','MSFT_P225','MSFT_P275','TSM_14c','TSM_35c',
            'TSM_49c','MSFT_75','MSFT_25','TSM_75','TSM_25']

def load(t):
    d = yf.download(t, start='2009-01-01', auto_adjust=True, progress=False)['Close']
    if hasattr(d, 'columns'): d = d.iloc[:, 0]
    return d.dropna()

tickers = sorted(set(MAGW + POOL30 + G2010 + MAG7 + ['VOO','HYG','LQD','BIL']))
px = pd.DataFrame({t: load(t) for t in tickers})
px = px[px.index >= '2010-01-01'].dropna(subset=['VOO','HYG','LQD','BIL'])
dates = px.index; N = len(dates)
ratio = px.HYG / px.LQD
widen = (ratio.pct_change(21) < 0).values
bil = px.BIL.values; voo = px.VOO.values

def series(t):
    s = px[t].dropna(); p = np.full(N, np.nan)
    p[[dates.get_loc(d) for d in s.index]] = s.values
    ser = pd.Series(p)
    high = ser.rolling(252, min_periods=252).max().values
    ma = ser.rolling(150).mean().values
    malag = np.roll(ma, 21); malag[:21] = np.nan
    return p, high, ma, malag

DATA = {t: series(t) for t in sorted(set(MAGW + POOL30 + G2010 + MAG7))}

def simulate(i0, p, buys, h=252, cash_series=None, cash0=1.0):
    """Value path 0..h. Buys beyond the horizon simply never happen."""
    cs = bil if cash_series is None else cash_series
    cash, shares, vals = cash0, 0.0, []
    b = {}
    for k, f in buys:
        if k is not None and k <= h: b[k] = b.get(k, 0) + f * cash0
    for k in range(h + 1):
        i = i0 + k
        if k > 0: cash *= cs[i] / cs[i-1]
        if k in b:
            amt = min(b[k] * (cs[i] / cs[i0]), cash) if cash_series is not None else min(b[k], cash)
            # BIL leg: the reserved fraction is a fraction of the original $1,
            # capped by cash on hand, matching tranche-rules. VOO leg: the
            # whole parked balance switches.
            if cash_series is not None: amt = cash
            shares += amt * (1 - COST) / p[i]; cash -= amt
        vals.append(shares * p[i] + cash)
    v = np.array(vals); peak = np.maximum.accumulate(v[:127])
    return v, float(v[-1]), float((v[:127] / peak - 1).min())

def cal_offset(i0, days):
    target = dates[i0] + pd.Timedelta(days=days)
    j = dates.searchsorted(target)
    return int(j - i0) if j < N else None

# ---------------------------------------------------------------- part A
month_ends = [dates.get_loc(d) for d in
              pd.Series(dates, index=dates).groupby([dates.year, dates.month]).max()]
a_rows, a_paths = [], {}
for uname, ts in [('Pool30', POOL30), ('MagW', MAGW), ('G2010', G2010)]:
    for t in ts:
        p, high, ma, malag = DATA[t]
        dd = p / high - 1
        for i0 in month_ends:
            if i0 + 252 >= N or dates[i0] < pd.Timestamp('2011-01-01'): continue
            if np.isnan(dd[i0]) or np.isnan(ma[i0]) or np.isnan(malag[i0]): continue
            if not (-0.15 <= dd[i0] <= -0.05): continue
            if not (p[i0] > ma[i0] and ma[i0] > malag[i0]): continue   # Stage 2
            if np.isnan(p[i0:i0+253]).any(): continue
            p0, ref = p[i0], high[i0]
            rec = dict(universe=uname, ticker=t, date=str(dates[i0].date()),
                       dd0=round(float(dd[i0]), 4),
                       tight=bool(-0.125 <= dd[i0] <= -0.075),
                       widening=bool(widen[i0]), oos=bool(dates[i0] >= SPLIT),
                       purge=bool(dates[i0] < SPLIT and dates[i0+252] >= SPLIT),
                       voo252=float(voo[i0+252]/voo[i0]), bil252=float(bil[i0+252]/bil[i0]),
                       limit_dd_vs_ref=round(float(p0*0.855/ref - 1), 4))
            def first(pred, cap=252):
                return next((k for k in range(1, cap+1) if pred(k)), None)
            k_lim  = first(lambda k: p[i0+k] <= p0 * 0.855)
            k_lim15= first(lambda k: p[i0+k] <= p0 * 0.85)
            k_lim126 = k_lim if (k_lim is not None and k_lim <= 126) else None
            k_trig = first(lambda k: p[i0+k] / high[i0+k] - 1 <= -0.20)
            k_fix  = first(lambda k: p[i0+k] <= 0.80 * ref)
            rec.update(k_limit=k_lim, k_trig=k_trig, k_fixed=k_fix,
                       limit_fill=k_lim is not None, trig_fire=k_trig is not None,
                       fixed_fire=k_fix is not None)
            if k_lim: rec['limit_entry_rel'] = float(p[i0+k_lim]/p0)
            if k_trig:
                rec['trig_entry_rel'] = float(p[i0+k_trig]/p0)
                rec['trig_dd_vs_ref'] = float(p[i0+k_trig]/ref - 1)
                rec['trig_widening'] = bool(widen[i0+k_trig])
            if k_fix: rec['fixed_entry_rel'] = float(p[i0+k_fix]/p0)
            buys = {
                'NOW': ([(0, 1.0)], p, None, 1.0),
                'VOO': ([(0, 1.0)], voo, None, 1.0),
                'LIMIT145': ([(k_lim, 1.0)] if k_lim else [], p, None, 1.0),
                'LIMIT15': ([(k_lim15, 1.0)] if k_lim15 else [], p, None, 1.0),
                'LIMIT126': ([(k_lim126, 1.0)] if k_lim126 else [], p, None, 1.0),
                'LIMIT126F': ([(k_lim126 or 126, 1.0)], p, None, 1.0),
                'HALF': ([(0, .5)] + ([(k_lim, .5)] if k_lim else []), p, None, 1.0),
                'LIMIT_VOO': ([(k_lim, 1.0)] if k_lim else [], p, voo, 1 - COST),
                'TRIG20': ([(k_trig, 1.0)] if k_trig else [], p, None, 1.0),
                'FIXED20': ([(k_fix, 1.0)] if k_fix else [], p, None, 1.0),
            }
            if k_trig:
                tref = high[i0+k_trig]
                hyb = [(k_trig, .5)]
                for lv, cap in [(-0.25, 21), (-0.30, 63)]:
                    kk = next((k for k in range(1, cap+1)
                               if i0+k_trig+k < N and p[i0+k_trig+k]/tref - 1 <= lv), None)
                    hyb.append((k_trig + (kk if kk is not None else cap), .25))
                buys['TRIG_HYB'] = (hyb, p, None, 1.0)
            else:
                buys['TRIG_HYB'] = ([], p, None, 1.0)
            for st in A_STRATS:
                b, asset, cs, c0 = buys[st]
                v, term, maxdd = simulate(i0, asset, b, cash_series=cs, cash0=c0)
                rec[st] = term; rec[st+'_126'] = float(v[126]); rec[st+'_dd'] = maxdd
                if uname == 'Pool30':
                    a_paths.setdefault(st, []).append((rec['date'], rec['oos'], v))
            a_rows.append(rec)
A = pd.DataFrame(a_rows)

# ---------------------------------------------------------------- part B
def b_schedule(st, i0, p, ref):
    def hit(level, cap):
        return next((k for k in range(1, cap+1)
                     if i0+k < N and p[i0+k]/ref - 1 <= level), None)
    def pod(cap, level=-0.25, f1=0.5):          # price-or-date
        k = hit(level, cap)
        return [(0, f1), (k if k else cap, 1-f1)], ('price' if k else 'date')
    if st == 'LUMP': return [(0, 1.0)], 'lump'
    if st == 'MSFT_X': return pod(cal_offset(i0, 28))
    if st == 'MSFT_14c': return pod(cal_offset(i0, 14))
    if st == 'MSFT_42c': return pod(cal_offset(i0, 42))
    if st == 'MSFT_P225': return pod(cal_offset(i0, 28), level=-0.225)
    if st == 'MSFT_P275': return pod(cal_offset(i0, 28), level=-0.275)
    if st == 'MSFT_75': return pod(cal_offset(i0, 28), f1=0.75)
    if st == 'MSFT_25': return pod(cal_offset(i0, 28), f1=0.25)
    if st == 'GEN20': return pod(20)
    if st == 'TSM_X': return [(0,.5),(cal_offset(i0,23),.5)], 'date'
    if st == 'TSM_14c': return [(0,.5),(cal_offset(i0,14),.5)], 'date'
    if st == 'TSM_35c': return [(0,.5),(cal_offset(i0,35),.5)], 'date'
    if st == 'TSM_49c': return [(0,.5),(cal_offset(i0,49),.5)], 'date'
    if st == 'TSM_75': return [(0,.75),(cal_offset(i0,23),.25)], 'date'
    if st == 'TSM_25': return [(0,.25),(cal_offset(i0,23),.75)], 'date'
    if st == 'DATE20': return [(0,.5),(20,.5)], 'date'
    if st == 'PRICE':
        k = hit(-0.25, 252)
        return ([(0,.5),(k,.5)], 'price') if k else ([(0,.5)], 'never')
    if st == 'HYBRID':
        out = [(0, .5)]
        for lv, cap in [(-0.25, 21), (-0.30, 63)]:
            k = hit(lv, cap); out.append((k if k is not None else cap, .25))
        return out, 'hybrid'
    raise ValueError(st)

b_rows, b_paths = [], {}
for uname, ts in [('Pool30', POOL30), ('Mag7', MAG7)]:
    for t in ts:
        p, high, ma, malag = DATA[t]
        dd = p / high - 1; armed = True
        for i0 in range(252, N):
            if dates[i0] < pd.Timestamp('2016-01-01') or np.isnan(dd[i0]): continue
            if not armed and dd[i0] > -0.10: armed = True
            if not (armed and dd[i0] <= -0.20 and dd[i0-1] > -0.20): continue
            armed = False
            if i0 + 126 >= N or np.isnan(p[i0:i0+127]).any(): continue
            ref = high[i0]
            rec = dict(universe=uname, ticker=t, date=str(dates[i0].date()),
                       widening=bool(widen[i0]), oos=bool(dates[i0] >= SPLIT),
                       purge=bool(dates[i0] < SPLIT and dates[min(i0+252, N-1)] >= SPLIT),
                       has252=bool(i0+252 < N and not np.isnan(p[i0:i0+253]).any()),
                       cap28_td=cal_offset(i0, 28), cap23_td=cal_offset(i0, 23),
                       voo126=float(voo[i0+126]/voo[i0]),
                       voo252=float(voo[i0+252]/voo[i0]) if i0+252 < N else None)
            for st in B_STRATS:
                buys, trig = b_schedule(st, i0, p, ref)
                rec[st+'_trig'] = trig
                rec[st+'_fullday'] = max([k for k, f in buys]) if sum(f for _, f in buys) > .999 else None
                v, term, maxdd = simulate(i0, p, buys, h=252) if rec['has252'] else (None, None, None)
                v126, t126, dd126 = simulate(i0, p, buys, h=126)
                rec[st] = term; rec[st+'_126'] = t126; rec[st+'_dd'] = dd126
                if uname == 'Pool30' and v is not None:
                    b_paths.setdefault(st, []).append((rec['date'], rec['oos'], rec['widening'], v))
            if uname == 'Pool30' and rec['has252']:
                b_paths.setdefault('VOO', []).append(
                    (rec['date'], rec['oos'], rec['widening'], voo[i0:i0+253]/voo[i0]))
            b_rows.append(rec)
B = pd.DataFrame(b_rows)
A.to_csv(os.path.join(HERE, 'cohorts_limit.csv'), index=False)
B.to_csv(os.path.join(HERE, 'events_tranches.csv'), index=False)

# ---------------------------------------------------------------- scoring
rng = np.random.default_rng(11)
def boot(a, b, n=4000):
    d = (np.array(a, float) - np.array(b, float)); d = d[~np.isnan(d)]
    if len(d) < 5: return None
    return round(float((rng.choice(d, (n, len(d))).mean(axis=1) > 0).mean()), 3)
def r3(x): return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 3)
def summ(sub, strats, comp):
    out = {'n': int(len(sub)), 'n252': int(sub[strats[0]].notna().sum())}
    for st in strats:
        x = sub[st].dropna()
        if len(x) == 0: continue
        e = dict(n=int(len(x)), mean=r3(x.mean()), med=r3(x.median()),
                 p10=r3(x.quantile(.1)), uw=r3((x < 1).mean()),
                 mean126=r3(sub[st+'_126'].mean()), med126=r3(sub[st+'_126'].median()),
                 maxdd126=r3(sub[st+'_dd'].median()))
        if st != comp:
            s2 = sub.dropna(subset=[st, comp])
            e['P_beats_'+comp] = boot(s2[st], s2[comp])
            e['beats_'+comp] = r3((s2[st] > s2[comp]).mean())
            e['mean_diff'] = r3((s2[st] - s2[comp]).mean())
        out[st] = e
    return out
def beta_alpha(sub, strats):
    out = {}
    for st in strats:
        s2 = sub.dropna(subset=[st, 'voo252'])
        if len(s2) < 8: continue
        x, y = s2.voo252.values - 1, s2[st].values - 1
        beta = float(np.cov(y, x, ddof=1)[0,1] / np.var(x, ddof=1))
        out[st] = dict(beta=round(beta, 3), alpha252=round(float(y.mean() - beta*x.mean()), 3),
                       n=int(len(s2)))
    return out

res = {'data_end': str(dates[-1].date()), 'trials_A_cells': 66, 'trials_B_cells': 108}
for uname in ('Pool30', 'MagW', 'G2010'):
    base = A[A.universe == uname]
    for lab, sub in [('OOS', base[base.oos]), ('IS', base[(~base.oos) & (~base.purge)]),
                     ('full', base), ('OOS_tight', base[base.oos & base.tight]),
                     ('OOS_widen', base[base.oos & base.widening]),
                     ('OOS_narrow', base[base.oos & ~base.widening]),
                     ('OOS_tight_widen', base[base.oos & base.tight & base.widening])]:
        if len(sub) >= 5: res[f'A_{uname}_{lab}'] = summ(sub, A_STRATS, 'NOW')
    res[f'A_{uname}_beta_alpha'] = {'OOS': beta_alpha(base[base.oos], A_STRATS),
                                    'full': beta_alpha(base, A_STRATS)}

def sequencing(sub):
    f, u = sub[sub.limit_fill], sub[~sub.limit_fill]
    both = sub[sub.limit_fill & sub.trig_fire]
    return dict(
        n=int(len(sub)),
        limit_fill_rate=r3(sub.limit_fill.mean()), limit_unfilled=int(len(u)),
        trig_fire_rate=r3(sub.trig_fire.mean()), trig_never=int((~sub.trig_fire).sum()),
        fixed_fire_rate=r3(sub.fixed_fire.mean()),
        limit_fill_by_126=r3((sub.k_limit <= 126).mean()),
        median_days_to_limit=r3(f.k_limit.median()) if len(f) else None,
        median_days_to_trig=r3(sub[sub.trig_fire].k_trig.median()) if sub.trig_fire.any() else None,
        trig_before_limit_when_both=r3((both.k_trig < both.k_limit).mean()) if len(both) else None,
        trig_same_day_when_both=r3((both.k_trig == both.k_limit).mean()) if len(both) else None,
        limit_before_trig_when_both=r3((both.k_limit < both.k_trig).mean()) if len(both) else None,
        n_both=int(len(both)),
        median_days_trig_earlier=r3((both.k_limit - both.k_trig).median()) if len(both) else None,
        median_trig_entry_rel=r3(sub[sub.trig_fire].trig_entry_rel.median()) if sub.trig_fire.any() else None,
        median_trig_entry_rel_when_limit_filled=r3(both.trig_entry_rel.median()) if len(both) else None,
        median_limit_entry_rel=r3(f.limit_entry_rel.median()) if len(f) else None,
        trig_fired_but_limit_never=int((sub.trig_fire & ~sub.limit_fill).sum()),
        trig_entry_above_decision_price=r3((sub[sub.trig_fire].trig_entry_rel > 1).mean()) if sub.trig_fire.any() else None,
        trig_widening_at_fire=r3(sub[sub.trig_fire].trig_widening.mean()) if sub.trig_fire.any() else None,
        now_mean_when_limit_filled=r3(f.NOW.mean()) if len(f) else None,
        now_mean_when_limit_unfilled=r3(u.NOW.mean()) if len(u) else None,
        now_med_when_limit_filled=r3(f.NOW.median()) if len(f) else None,
        now_med_when_limit_unfilled=r3(u.NOW.median()) if len(u) else None,
        limit_mean_filled=r3(f.LIMIT145.mean()) if len(f) else None,
        trig_mean_when_fired=r3(sub[sub.trig_fire].TRIG20.mean()) if sub.trig_fire.any() else None,
        now_mean_when_trig_fired=r3(sub[sub.trig_fire].NOW.mean()) if sub.trig_fire.any() else None,
        now_mean_when_trig_never=r3(sub[~sub.trig_fire].NOW.mean()) if (~sub.trig_fire).any() else None,
        dd0_median=r3(sub.dd0.median()), limit_dd_vs_ref_median=r3(sub.limit_dd_vs_ref.median()))
for uname in ('Pool30', 'MagW', 'G2010'):
    base = A[A.universe == uname]
    for lab, sub in [('OOS', base[base.oos]), ('OOS_tight', base[base.oos & base.tight]),
                     ('OOS_widen', base[base.oos & base.widening]),
                     ('full', base), ('IS', base[(~base.oos) & (~base.purge)])]:
        if len(sub) >= 5: res[f'A_seq_{uname}_{lab}'] = sequencing(sub)
res['A_OOS_by_year_Pool30'] = {
    str(y): dict(n=int(len(s)), **{st: r3(s[st].mean()) for st in
              ['NOW','VOO','LIMIT145','TRIG20','HALF','LIMIT_VOO']},
              fill=r3(s.limit_fill.mean()), trig=r3(s.trig_fire.mean()))
    for y, s in A[(A.universe=='Pool30') & A.oos].groupby(
        pd.to_datetime(A[(A.universe=='Pool30') & A.oos].date).dt.year)}

for uname in ('Pool30', 'Mag7'):
    base = B[B.universe == uname]
    for lab, sub in [('OOS_widen', base[base.oos & base.widening]),
                     ('OOS', base[base.oos]), ('OOS_narrow', base[base.oos & ~base.widening]),
                     ('full_widen', base[base.widening]), ('full', base),
                     ('IS_widen', base[(~base.oos) & (~base.purge) & base.widening])]:
        if len(sub) >= 4:
            e = summ(sub, B_STRATS, 'LUMP')
            e['voo252_mean'] = r3(sub.voo252.mean()); e['voo252_med'] = r3(sub.voo252.median())
            for st in B_STRATS:
                if st in e:
                    e[st]['trig'] = sub[st+'_trig'].value_counts().to_dict()
                    e[st]['fullday_med'] = r3(sub[st+'_fullday'].median())
                    s2 = sub.dropna(subset=[st, 'HYBRID'])
                    e[st]['P_beats_HYBRID'] = boot(s2[st], s2.HYBRID) if st != 'HYBRID' else None
            res[f'B_{uname}_{lab}'] = e
    res[f'B_{uname}_beta_alpha'] = {'OOS_widen': beta_alpha(base[base.oos & base.widening], B_STRATS[:7]),
                                    'full': beta_alpha(base, B_STRATS[:7])}
res['B_OOS_widen_by_year_Pool30'] = {
    str(y): dict(n=int(len(s)), n252=int(s.LUMP.notna().sum()),
                 **{st: r3(s[st].median()) for st in ['LUMP','MSFT_X','TSM_X','HYBRID','GEN20']})
    for y, s in B[(B.universe=='Pool30') & B.oos & B.widening].groupby(
        pd.to_datetime(B[(B.universe=='Pool30') & B.oos & B.widening].date).dt.year)}
res['B_calendar_caps'] = dict(cap28_td_median=r3(B.cap28_td.median()),
                              cap28_td_range=[int(B.cap28_td.min()), int(B.cap28_td.max())],
                              cap23_td_median=r3(B.cap23_td.median()),
                              cap23_td_range=[int(B.cap23_td.min()), int(B.cap23_td.max())],
                              live_note='2026-12-16 +28c = 2027-01-13 = 18 trading days '
                              '(20 weekdays less Dec 25 and Jan 1); +23c = 2027-01-08 = 15td')

# random-day benchmark, same assets
rand = {}
for uname, ts in [('Pool30', POOL30), ('MagW', MAGW)]:
    for lab, lo, hi in [('OOS', SPLIT, None), ('full', pd.Timestamp('2011-01-01'), None)]:
        vals = []
        for t in ts:
            p = DATA[t][0]
            idx = [i for i in range(N-252) if dates[i] >= lo and not np.isnan(p[i])
                   and not np.isnan(p[i+252])]
            vals += list(p[np.array(idx)+252] / p[np.array(idx)])
        rand[f'{uname}_{lab}'] = dict(n_days=len(vals), mean252=r3(np.mean(vals)),
                                      med252=r3(np.median(vals)))
res['random_day'] = rand

# audit: closed-form recomputation, second code path
aud = {}
r = A[(A.universe=='Pool30') & A.limit_fill & A.oos].iloc[3]
i0 = dates.get_loc(pd.Timestamp(r.date)); p = DATA[r.ticker][0]; k = int(r.k_limit)
aud['A_limit_event'] = dict(event=f"{r.ticker} {r.date}", stored=float(r.LIMIT145),
    recomputed=float(bil[i0+k]/bil[i0]*(1-COST)*p[i0+252]/p[i0+k]) if False else
    float((1.0*(1-COST)/p[i0+k])*p[i0+252] + (bil[i0+252]/bil[i0] - bil[i0+252]/bil[i0+k])))
# the simulator spends the reserved $1 (not the BIL-grown balance) and leaves
# the BIL accrual in cash, hence the second term; both paths state it openly.
sub = B[(B.universe=='Pool30') & B.oos & B.widening].dropna(subset=['MSFT_X'])
vals = []
for _, r in sub.iterrows():
    i0 = dates.get_loc(pd.Timestamp(r.date)); p, high = DATA[r.ticker][0], DATA[r.ticker][1]
    cap = cal_offset(i0, 28)
    k = next((k for k in range(1, cap+1) if p[i0+k]/high[i0] - 1 <= -0.25), cap)
    vals.append(0.5*(1-COST)*p[i0+252]/p[i0] + 0.5*(1-COST)*p[i0+252]/p[i0+k]
                + 0.5*(bil[i0+252]/bil[i0] - bil[i0+252]/bil[i0+k]))
aud['B_MSFT_X_OOS_widen_Pool30'] = dict(n=int(len(sub)), stored_median=r3(sub.MSFT_X.median()),
    recomputed_median=r3(np.median(vals)), stored_mean=r3(sub.MSFT_X.mean()),
    recomputed_mean=r3(np.mean(vals)))
res['audit'] = aud

def paired(df, a, b):
    s = df.dropna(subset=[a, b]); d = (s[a] - s[b]).values
    return dict(n=int(len(d)), mean_diff=r3(d.mean()), med_diff=r3(np.median(d)),
                P_mean_gt0=boot(s[a], s[b]), wins=r3((d > 1e-9).mean()),
                ties=r3((np.abs(d) <= 1e-9).mean()))
res['paired'] = {}
for lab, df, pairs in [
    ('A_Pool30_OOS', A[(A.universe=='Pool30') & A.oos],
     [('TRIG20','LIMIT145'),('TRIG20','FIXED20'),('FIXED20','LIMIT145'),
      ('NOW','TRIG20'),('NOW','LIMIT145'),('LIMIT_VOO','VOO')]),
    ('A_Pool30_OOS_tight', A[(A.universe=='Pool30') & A.oos & A.tight],
     [('TRIG20','LIMIT145'),('NOW','TRIG20')]),
    ('A_MagW_OOS', A[(A.universe=='MagW') & A.oos],
     [('TRIG20','LIMIT145'),('NOW','TRIG20'),('LIMIT_VOO','VOO')]),
    ('A_G2010_OOS', A[(A.universe=='G2010') & A.oos],
     [('TRIG20','LIMIT145'),('NOW','TRIG20'),('LIMIT_VOO','VOO')]),
    ('A_Pool30_full', A[A.universe=='Pool30'],
     [('TRIG20','LIMIT145'),('NOW','TRIG20')]),
    ('B_Pool30_OOS_widen', B[(B.universe=='Pool30') & B.oos & B.widening],
     [('MSFT_X','TSM_X'),('MSFT_X','GEN20'),('MSFT_X','HYBRID'),('TSM_X','HYBRID'),
      ('LUMP','MSFT_X'),('LUMP','TSM_X'),('MSFT_75','MSFT_X'),('TSM_75','TSM_X')]),
    ('B_Pool30_full_widen', B[(B.universe=='Pool30') & B.widening],
     [('MSFT_X','TSM_X'),('LUMP','MSFT_X'),('LUMP','TSM_X')]),
    ('B_Mag7_OOS_widen', B[(B.universe=='Mag7') & B.oos & B.widening],
     [('MSFT_X','TSM_X'),('LUMP','MSFT_X'),('LUMP','TSM_X')])]:
    res['paired'][lab] = {f'{a}-{b}': paired(df, a, b) for a, b in pairs}
res['clustering'] = dict(
    A_Pool30_OOS_month_ends=int(A[(A.universe=='Pool30') & A.oos].date.nunique()),
    A_Pool30_OOS_max_one_month=int(A[(A.universe=='Pool30') & A.oos].groupby('date').size().max()),
    B_Pool30_OOS_widen_dates=int(B[(B.universe=='Pool30') & B.oos & B.widening].date.nunique()),
    B_Pool30_OOS_widen_by_year={str(k): int(v) for k, v in
        B[(B.universe=='Pool30') & B.oos & B.widening].groupby(
            B[(B.universe=='Pool30') & B.oos & B.widening].date.str[:4]).size().items()})
json.dump(res, open(os.path.join(HERE, 'results.json'), 'w'), indent=1, default=str)

# ---------------------------------------------------------------- chart
fig, axes = plt.subplots(1, 2, figsize=(15, 5.6))
ax = axes[0]
cols = {'NOW':'#1a7f37','VOO':'black','LIMIT145':'crimson','TRIG20':'#0969da',
        'FIXED20':'#8250df','HALF':'darkorange','LIMIT_VOO':'#666666'}
for st in ['NOW','VOO','LIMIT145','TRIG20','FIXED20','HALF','LIMIT_VOO']:
    arr = np.array([v for d, o, v in a_paths[st] if o])
    ax.plot(arr.mean(axis=0), color=cols[st], lw=2 if st in ('NOW','LIMIT145','TRIG20') else 1.3,
            ls='--' if st == 'VOO' else '-',
            label=f"{st} (mean {arr[:,-1].mean():.3f})")
nA = res['A_Pool30_OOS']['n']
ba = res['A_Pool30_beta_alpha']['OOS']
ax.axhline(1, color='gray', lw=.8); ax.grid(alpha=.3); ax.legend(fontsize=8, ncol=2)
ax.set_xlabel('trading days since decision'); ax.set_ylabel('mean $1 (unfilled counted)')
ax.set_title(f"A. Stage-2, 5-15% below high: -14.5% limit vs -20% trigger\n"
             f"Pool30 month-ends OOS 2022+, n={nA}\n"
             f"beta/alpha252 vs VOO (rf=0): NOW {ba['NOW']['beta']}/{ba['NOW']['alpha252']:+.3f}  "
             f"LIMIT {ba['LIMIT145']['beta']}/{ba['LIMIT145']['alpha252']:+.3f}  "
             f"TRIG {ba['TRIG20']['beta']}/{ba['TRIG20']['alpha252']:+.3f}", fontsize=9)
ax = axes[1]
cols2 = {'LUMP':'black','MSFT_X':'#0969da','TSM_X':'crimson','HYBRID':'#1a7f37',
         'GEN20':'darkorange','VOO':'#888888'}
for st in ['LUMP','MSFT_X','TSM_X','HYBRID','GEN20','VOO']:
    arr = np.array([v for d, o, w, v in b_paths[st] if o and w])
    ax.plot(np.median(arr, axis=0), color=cols2[st], lw=2 if st in ('MSFT_X','TSM_X','HYBRID') else 1.3,
            ls='--' if st in ('VOO','LUMP') else '-',
            label=f"{st} (med {np.median(arr[:,-1]):.3f})")
nB = res['B_Pool30_OOS_widen']['n252']
bb = res['B_Pool30_beta_alpha']['OOS_widen']
ax.axhline(1, color='gray', lw=.8); ax.grid(alpha=.3); ax.legend(fontsize=8, ncol=2)
ax.set_xlabel('trading days since fresh -20% close'); ax.set_ylabel('median $1')
ax.set_title(f"B. Exact 50/50 cells, fresh -20% + widening\n"
             f"Pool30 OOS n={nB} (252d)\n"
             f"beta/alpha252 vs VOO (rf=0): LUMP {bb['LUMP']['beta']}/{bb['LUMP']['alpha252']:+.3f}  "
             f"MSFT_X {bb['MSFT_X']['beta']}/{bb['MSFT_X']['alpha252']:+.3f}  "
             f"TSM_X {bb['TSM_X']['beta']}/{bb['TSM_X']['alpha252']:+.3f}", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'img', 'chart.webp'), dpi=130)
fig.savefig(os.path.join(HERE, 'img', 'chart.png'), dpi=130)

for key in [k for k in res if k.startswith(('A_Pool30','A_MagW','A_G2010')) and 'beta' not in k]:
    e = res[key]; print(f"\n== {key} n={e['n']}")
    for st in A_STRATS: print(' ', st, e.get(st))
for key in [k for k in res if k.startswith('A_seq')]:
    print('\n==', key, json.dumps(res[key]))
print('\n== A by year', json.dumps(res['A_OOS_by_year_Pool30'], indent=1))
for key in [k for k in res if k.startswith('B_') and 'beta' not in k and 'year' not in k and 'cal' not in k]:
    e = res[key]; print(f"\n== {key} n={e['n']} n252={e['n252']} voo {e.get('voo252_mean')}/{e.get('voo252_med')}")
    for st in B_STRATS: print(' ', st, e.get(st))
print('\n== B by year', json.dumps(res['B_OOS_widen_by_year_Pool30'], indent=1))
print('caps', res['B_calendar_caps']); print('random', rand); print('audit', aud)
print('beta A', json.dumps(res['A_Pool30_beta_alpha']))
print('beta B', json.dumps(res['B_Pool30_beta_alpha']))
print('data_end', res['data_end'], 'A cohorts', len(A), 'B events', len(B))
