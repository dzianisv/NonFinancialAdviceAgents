#!/usr/bin/env python3
"""Tranche rules: stop-add (-35/-40%) and second-tranche trigger, 50/50 plans.

Hypothesis (recorded 2026-12-17, before the run): (1) a stop-add that withholds
tranche 2 after the dip passes -35%/-40% from the 252d high protects the worst
decile at a small median cost, because names that fall that far keep falling;
(2) a price-OR-date tranche-2 trigger (-25% level or ~4 weeks, whichever first)
beats price-only (often never deploys) and date-only (ignores a cheaper entry),
and sits near the 50/25/25 hybrid from drop-deployment. Both rules came from
live 50/50 buy plans written 2026-12-16 and neither had been tested directly.

Definitions reused from drop-deployment / dip-regime-gates / deep-dip:
event = first close <= -20% vs trailing 252d closing high, per episode
(re-arm after recovery above -10%); reference high = that 252d high, and every
later level (-25/-35/-40%) is measured against it, as a live plan would.
Credit: HYG/LQD ratio 21d change < 0 = widening (proxy, labeled).
Universes: Mag-7 (drop-deployment) and the 30-name pool (deep-dip), the second
one because Mag-7 alone gives too few deep episodes to judge a stop-add.

Structural point the test has to handle: with a -25%-or-date trigger, tranche 2
normally fires BEFORE -35% is reachable, so a stop-add bolted onto the live
trigger can only catch a gap-through day. The suite therefore tests the stop
three ways: as written on the live trigger (LIVE_S35/S40), on a date-triggered
add where it can actually bind (DATE_S35/S40), and conditionally -- what
happened after every -35%/-40% crossing, add vs stay in BIL.

Deploy $1 per event, idle cash in BIL, 5 bps per buy, horizons 126/252d:
  LUMP      100% at event (buy-and-hold from event)
  LIVE      50% event; 50% at first close <= -25% or +20td, whichever first
  PRICE     50% event; 50% only at first close <= -25% (else BIL to horizon)
  DATE      50% event; 50% at +20td, always
  HYBRID    drop-deployment D: 50% event, 25% at -25% or +21d, 25% at -30% or +63d
  DEEP      ladder-into-deep: 50% event, 25% at -25% or +20d, 25% reserved
            for -35% within 126d, else forced at +126d
  LIVE_S35/S40, DATE_S35/S40: as LIVE/DATE, but tranche 2 is withheld for good
            (stays in BIL) if the dip has passed -35%/-40% at or before the
            day the add would fire; the stop is checked before the buy.
  Neighbors: LIVE10, LIVE40 (date cap 10/40td), LIVE_P27 (price level -27.5%).

IS event <2022 (purged: 252d window crossing 2022 dropped), OOS >=2022 headline.
Trials N = 13 strategies x 2 universes x 2 horizons = 52 primary cells, plus
credit splits and the conditional deep cohort (exploratory). Benchmarks: lump,
same-asset random-day lump, VOO same windows. Verdicts are relative within event
(paired bootstrap of strategy minus its comparator); the house PASS rule vs
random-day entry belongs to the entry rule, which dip suites already judged --
this suite judges deployment rules, so a rule "works" only if it beats its
comparator on median without giving up the worst decile, in OOS and not in one
sub-period alone. Same-close execution (prior suites' convention) with a
next-close sensitivity. Hindsight-universe caveat applies throughout.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf

HERE = os.path.dirname(os.path.abspath(__file__))
MAG7 = ['AAPL','MSFT','GOOGL','AMZN','NVDA','META','TSLA']
POOL30 = ["NVDA","MSFT","AAPL","AVGO","GOOGL","META","AMZN","NFLX",
 "JPM","BAC","GS","UNH","JNJ","LLY","CAT","HON","GE","HD","WMT","PG",
 "PEP","XOM","CVX","LIN","NEE","AMGN","CRM","ORCL","ADBE","COST"]
UNIVERSES = [('Mag7', MAG7), ('Pool30', POOL30)]
TICKERS = sorted(set(MAG7 + POOL30 + ['VOO','HYG','LQD','BIL']))
COST = 0.0005
SPLIT = pd.Timestamp('2022-01-01')
MAIN = ['LUMP','LIVE','PRICE','DATE','HYBRID','DEEP','LIVE_S35','LIVE_S40','DATE_S35','DATE_S40']
NEIGH = ['LIVE10','LIVE40','LIVE_P27']
STRATS = MAIN + NEIGH

def load(t):
    d = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False)['Close']
    if hasattr(d, 'columns'): d = d.iloc[:, 0]
    return d.dropna()

px = pd.DataFrame({t: load(t) for t in TICKERS}).dropna()
px = px[px.index >= '2015-01-01']
dates = px.index; N = len(dates)
ratio = px.HYG / px.LQD
widen = (ratio.pct_change(21) < 0).values
bil = px.BIL.values

def events_for(ticker, tier=-0.20):
    p = px[ticker].values
    high = pd.Series(p).rolling(252).max().values
    dd = p / high - 1
    ev, armed = [], True
    for i in range(252, N):
        if dates[i] < pd.Timestamp('2016-01-01'): continue
        if not armed and dd[i] > tier + 0.10: armed = True
        if armed and dd[i] <= tier and dd[i-1] > tier:
            ev.append((i, high[i])); armed = False
    return ev

def schedule(strat, i0, p, ref):
    """(buys=[(offset, fraction)], trigger_label). Levels vs reference high.
    Tranche-2 monitoring starts the day after the event."""
    def dd(k): return p[i0+k] / ref - 1 if i0+k < N else None
    def first_hit(level, cap, start=1):
        for k in range(start, cap+1):
            if i0+k < N and dd(k) <= level: return k
        return None
    def live(cap=20, level=-0.25, stop=None):
        for k in range(1, cap+1):
            if i0+k >= N: break
            if stop is not None and dd(k) <= stop:
                return [(0, 0.5)], 'stopped'
            if dd(k) <= level:
                return [(0, 0.5), (k, 0.5)], 'price'
        return [(0, 0.5), (cap, 0.5)], 'date'
    if strat == 'LUMP': return [(0, 1.0)], 'lump'
    if strat == 'LIVE': return live()
    if strat == 'LIVE10': return live(cap=10)
    if strat == 'LIVE40': return live(cap=40)
    if strat == 'LIVE_P27': return live(level=-0.275)
    if strat == 'LIVE_S35': return live(stop=-0.35)
    if strat == 'LIVE_S40': return live(stop=-0.40)
    if strat == 'PRICE':
        k = first_hit(-0.25, 252)
        return ([(0,0.5),(k,0.5)], 'price') if k else ([(0,0.5)], 'never')
    if strat in ('DATE','DATE_S35','DATE_S40'):
        stop = {'DATE': None, 'DATE_S35': -0.35, 'DATE_S40': -0.40}[strat]
        if stop is not None and first_hit(stop, 20) is not None:
            return [(0, 0.5)], 'stopped'
        return [(0,0.5),(20,0.5)], 'date'
    if strat == 'HYBRID':
        out = [(0, 0.5)]
        for lv, cap in [(-0.25, 21), (-0.30, 63)]:
            k = first_hit(lv, cap)
            out.append((k if k is not None else cap, 0.25))
        return out, 'hybrid'
    if strat == 'DEEP':
        k1 = first_hit(-0.25, 20)
        k2 = first_hit(-0.35, 126)
        return [(0,0.5), (k1 if k1 else 20, 0.25), (k2 if k2 else 126, 0.25)], \
               ('deep_hit' if k2 else 'deep_forced')
    raise ValueError(strat)

def simulate(i0, p, buys, horizon, cost=COST, shift=0):
    """Value path 0..horizon. Buys beyond the horizon simply never happen."""
    cash, shares, vals = 1.0, 0.0, []
    b = {}
    for k, f in buys: b[k+shift] = b.get(k+shift, 0) + f
    full_day, deployed = None, 0.0
    for k in range(horizon+1):
        i = i0 + k
        if k > 0: cash *= bil[i] / bil[i-1]
        if k in b:
            amt = min(b[k], cash); shares += amt*(1-cost)/p[i]; cash -= amt
            deployed += b[k]
            if deployed >= 0.999 and full_day is None: full_day = k
        vals.append(shares*p[i] + cash)
    vals = np.array(vals)
    w = vals[:127]; peak = np.maximum.accumulate(w)
    return vals, float(vals[-1]), float((w/peak-1).min()), full_day

rows, paths, deep_rows = [], {}, []
for universe, tickers in UNIVERSES:
    for t in tickers:
        p = px[t].values
        for i0, ref in events_for(t):
            if i0 + 126 >= N: continue
            rec = {'universe': universe, 'ticker': t, 'date': str(dates[i0].date()),
                   'widening': bool(widen[i0]), 'oos': bool(dates[i0] >= SPLIT),
                   'purge_is': bool(dates[i0] < SPLIT and dates[min(i0+252, N-1)] >= SPLIT),
                   'dd_event': round(float(p[i0]/ref-1), 4)}
            rec['voo126'] = float(px.VOO.values[i0+126]/px.VOO.values[i0]-1)
            rec['voo252'] = float(px.VOO.values[i0+252]/px.VOO.values[i0]-1) if i0+252 < N else None
            # how deep did the episode get, and how fast
            for lv, lab in [(-0.25,'25'), (-0.35,'35'), (-0.40,'40')]:
                k = next((k for k in range(1, 253) if i0+k < N and p[i0+k]/ref-1 <= lv), None)
                rec[f'day_m{lab}'] = k
            for s in STRATS:
                buys, trig = schedule(s, i0, p, ref)
                rec[f'{s}_trig'] = trig
                for h in (126, 252):
                    if i0+h >= N: rec[f'{s}{h}'] = None; continue
                    vals, term, maxdd, full = simulate(i0, p, buys, h)
                    rec[f'{s}{h}'] = term
                    if h == 252:
                        rec[f'{s}_maxdd126'] = maxdd; rec[f'{s}_fullday'] = full
                        if universe == 'Pool30':
                            paths.setdefault(s, []).append((rec['date'], rec['widening'], rec['oos'], vals))
                    elif f'{s}_fullday' not in rec:
                        rec[f'{s}_maxdd126'] = maxdd; rec[f'{s}_fullday'] = full
            rows.append(rec)
            # conditional deep cohort: crossing of -35/-40 within 63d of event
            for lv, lab in [(-0.35,'35'), (-0.40,'40')]:
                k = next((k for k in range(1, 64) if i0+k < N and p[i0+k]/ref-1 <= lv), None)
                if k is None: continue
                j = i0 + k
                d = {'universe': universe, 'ticker': t, 'event': rec['date'], 'level': lab,
                     'cross_day': k, 'cross_date': str(dates[j].date()),
                     'widening_event': rec['widening'], 'widening_cross': bool(widen[j]),
                     'oos': rec['oos']}
                for h in (126, 252):
                    if j+h < N:
                        d[f'asset{h}'] = float(p[j+h]/p[j]*(1-COST))     # $1 added at crossing
                        d[f'bil{h}'] = float(bil[j+h]/bil[j])             # $1 left in BIL
                        seg = p[j:j+h+1]/p[j]
                        d[f'mae{h}'] = float(seg.min()-1)                 # worst after crossing
                        d[f'recover{h}'] = bool((p[j:j+h+1] >= p[i0]).any())  # back to event price
                    else:
                        d[f'asset{h}'] = d[f'bil{h}'] = d[f'mae{h}'] = d[f'recover{h}'] = None
                # ladder-into-deep on the reserved half: half at crossing, half at
                # -45%/-50% (level-10pp) within 126d else +63d from crossing
                k2 = next((m for m in range(1, 127) if j+m < N and p[j+m]/ref-1 <= lv-0.10), None)
                buys = [(0,0.5), (k2 if k2 else 63, 0.5)]
                for h in (126, 252):
                    d[f'ladder{h}'] = simulate(j, p, buys, h)[1] if j+h < N else None
                deep_rows.append(d)

df = pd.DataFrame(rows); deep = pd.DataFrame(deep_rows)
rng = np.random.default_rng(7)

def paired_p(sub, a, b, h=252):
    """P(mean of a-b > 0) by paired bootstrap over events."""
    d = (sub[f'{a}{h}'] - sub[f'{b}{h}']).dropna().values
    if len(d) < 5 or np.all(d == 0): return None
    # mean, not median: nested rules are identical in most events, so the
    # paired median difference is 0 by construction and says nothing
    ms = [np.mean(rng.choice(d, len(d), replace=True)) for _ in range(2000)]
    return round(float((np.array(ms) > 0).mean()), 3)

def q(s, x):
    s = s.dropna(); return None if len(s)==0 else round(float(s.quantile(x)), 4)

res = {}
def summ(sub, label, strats=STRATS):
    print(f"\n== {label} n={len(sub)} (252d n={int(sub['LUMP252'].notna().sum())}) ==")
    print("strat | med126 p10_126 | med252 p10_252 mean252 | maxDD126 | fullDay never% | P>LUMP P>LIVE")
    out = {}
    for s in strats:
        r = {'n252': int(sub[f'{s}252'].notna().sum()),
             'med126': q(sub[f'{s}126'],.5), 'p10_126': q(sub[f'{s}126'],.1),
             'med252': q(sub[f'{s}252'],.5), 'p10_252': q(sub[f'{s}252'],.1),
             'mean252': None if sub[f'{s}252'].isna().all() else round(float(sub[f'{s}252'].mean()),4),
             'med_maxdd126': q(sub[f'{s}_maxdd126'],.5),
             'med_fullday': None if sub[f'{s}_fullday'].isna().all() else float(sub[f'{s}_fullday'].median()),
             'never_full_pct': round(float(sub[f'{s}_fullday'].isna().mean())*100,1),
             'p_beat_lump252': paired_p(sub,s,'LUMP') if s!='LUMP' else None,
             'p_beat_live252': paired_p(sub,s,'LIVE') if s not in ('LIVE',) else None,
             'triggers': sub[f'{s}_trig'].value_counts().to_dict()}
        out[s] = r
        f = lambda x: ' n/a ' if x is None else f"{x:.3f}"
        fd = 'n/a' if r['med_fullday'] is None else f"{r['med_fullday']:.0f}d"
        print(f"{s:9s} | {f(r['med126'])} {f(r['p10_126'])} | {f(r['med252'])} {f(r['p10_252'])} {f(r['mean252'])} | "
              f"{r['med_maxdd126']*100:.1f}% | {fd} {r['never_full_pct']:.0f}% | {f(r['p_beat_lump252'])} {f(r['p_beat_live252'])}  {r['triggers']}")
    res[label] = out; return out

for universe, _ in UNIVERSES:
    base = df[df.universe == universe]
    summ(base[base.oos], f"{universe} OOS")
    summ(base[base.oos & base.widening], f"{universe} OOS widening")
    summ(base[base.oos & ~base.widening], f"{universe} OOS narrowing")
    summ(base[(~base.oos) & (~base.purge_is)], f"{universe} IS(purged)", MAIN)
    summ(base[base.widening], f"{universe} FULL widening", MAIN)
    summ(base[~base.widening], f"{universe} FULL narrowing", MAIN)

# ---- how often the stop can even fire, and episode depth ----
print("\n== episode depth / stop reach ==")
reach = {}
for universe, _ in UNIVERSES:
    for lab, sub in [('OOS', df[(df.universe==universe)&df.oos]), ('FULL', df[df.universe==universe])]:
        r = {'n': len(sub)}
        for lv in ('25','35','40'):
            for cap in (20, 63, 126, 252):
                r[f'm{lv}_by{cap}_pct'] = round(float((sub[f'day_m{lv}'] <= cap).mean())*100,1)
            r[f'med_day_m{lv}'] = None if sub[f'day_m{lv}'].isna().all() else float(sub[f'day_m{lv}'].median())
        reach[f"{universe} {lab}"] = r; print(universe, lab, r)
res['reach'] = reach

# ---- stopped subset: stop vs always-add vs deep ladder, same events ----
print("\n== stopped subset (DATE stop fired): same events, $1 ==")
stopped = {}
for universe, _ in UNIVERSES:
    for lab, col in [('S35','DATE_S35'), ('S40','DATE_S40')]:
        for per, m in [('OOS', df.oos), ('FULL', pd.Series(True, index=df.index))]:
            sub = df[(df.universe==universe) & m & (df[f'{col}_trig']=='stopped')]
            if len(sub) == 0: continue
            r = {'n': len(sub), 'n252': int(sub['LUMP252'].notna().sum()),
                 'events': [f"{a} {b}" for a,b in zip(sub.ticker, sub.date)]}
            for s in ['LUMP','LIVE','DATE',col,'DEEP','HYBRID']:
                r[s] = {'med126': q(sub[f'{s}126'],.5), 'med252': q(sub[f'{s}252'],.5),
                        'p10_252': q(sub[f'{s}252'],.1),
                        'mean252': None if sub[f'{s}252'].isna().all() else round(float(sub[f'{s}252'].mean()),4)}
            d = (sub[f'{col}252'] - sub['DATE252']).dropna()
            r['stop_saved_pct_events'] = round(float((d>0).mean())*100,1) if len(d) else None
            r['med_stop_minus_add252'] = round(float(d.median()),4) if len(d) else None
            stopped[f"{universe} {lab} {per}"] = r
            print(f"{universe} {lab} {per} n={r['n']} n252={r['n252']} stop-add med252 {r[col]['med252']} "
                  f"vs always-add {r['DATE']['med252']} vs DEEP {r['DEEP']['med252']} vs LUMP {r['LUMP']['med252']} | "
                  f"stop saved in {r['stop_saved_pct_events']}% of events, med diff {r['med_stop_minus_add252']}")
            print("   ", r['events'])
res['stopped_subset'] = stopped

# ---- conditional deep cohort: add $1 at -35/-40 crossing vs BIL vs ladder ----
print("\n== conditional: $1 at deep crossing (within 63d of -20% event) ==")
cond = {}
for universe, _ in UNIVERSES:
    for lv in ('35','40'):
        for per, m in [('OOS', deep.oos if len(deep) else None), ('FULL', None)]:
            sub = deep[(deep.universe==universe) & (deep.level==lv)]
            if per == 'OOS': sub = sub[sub.oos]
            if len(sub) == 0: continue
            r = {'n': len(sub), 'med_cross_day': float(sub.cross_day.median()),
                 'widening_cross_pct': round(float(sub.widening_cross.mean())*100,1)}
            for h in (126, 252):
                s = sub.dropna(subset=[f'asset{h}'])
                r[f'h{h}'] = {'n': len(s), 'add_med': q(s[f'asset{h}'],.5), 'add_p10': q(s[f'asset{h}'],.1),
                              'add_mean': round(float(s[f'asset{h}'].mean()),4) if len(s) else None,
                              'bil_med': q(s[f'bil{h}'],.5), 'ladder_med': q(s[f'ladder{h}'],.5),
                              'ladder_p10': q(s[f'ladder{h}'],.1),
                              'pct_add_beat_bil': round(float((s[f'asset{h}']>s[f'bil{h}']).mean())*100,1) if len(s) else None,
                              'pct_ladder_beat_add': round(float((s[f'ladder{h}']>s[f'asset{h}']).mean())*100,1) if len(s) else None,
                              'med_mae': q(s[f'mae{h}'],.5),
                              'pct_fell_another_10': round(float((s[f'mae{h}']<=-0.10).mean())*100,1) if len(s) else None,
                              'pct_fell_another_20': round(float((s[f'mae{h}']<=-0.20).mean())*100,1) if len(s) else None,
                              'pct_back_to_event_price': round(float(s[f'recover{h}'].astype(float).mean())*100,1) if len(s) else None}
            cond[f"{universe} -{lv}% {per}"] = r
            print(f"{universe} -{lv}% {per} n={r['n']} cross~{r['med_cross_day']:.0f}d widening {r['widening_cross_pct']}%")
            for h in (126,252): print(f"   +{h}d", r[f'h{h}'])
            if per=='OOS':
                print("   events:", [f"{a} {b} (+{c}d)" for a,b,c in zip(sub.ticker, sub.event, sub.cross_day)])
res['conditional_deep'] = cond

# ---- the stop by credit regime: capitulation crash vs calm-credit slide ----
print("\n== stop / deep cohort by credit regime ==")
reg = {}
for universe, _ in UNIVERSES:
    sub0 = df[(df.universe==universe) & (df['DATE_S35_trig']=='stopped')]
    for lab, sub in [('widening', sub0[sub0.widening]), ('narrowing', sub0[~sub0.widening])]:
        if len(sub)==0: continue
        d = (sub['DATE_S35252']-sub['DATE252']).dropna()
        reg[f"stopped {universe} {lab}"] = {'n':len(sub),'stop_med252':q(sub['DATE_S35252'],.5),
            'add_med252':q(sub['DATE252'],.5),'deep_med252':q(sub['DEEP252'],.5),
            'saved_pct':round(float((d>0).mean())*100,1) if len(d) else None,
            'med_diff':round(float(d.median()),4) if len(d) else None,
            'events':[f"{a} {b}" for a,b in zip(sub.ticker,sub.date)]}
        print(f"stopped {universe} {lab}", {k:v for k,v in reg[f'stopped {universe} {lab}'].items() if k!='events'})
        print("   ", reg[f"stopped {universe} {lab}"]['events'])
    for lv in ('35','40'):
        sub0 = deep[(deep.universe==universe)&(deep.level==lv)]
        for lab, sub in [('widening_cross', sub0[sub0.widening_cross]), ('narrowing_cross', sub0[~sub0.widening_cross])]:
            s252 = sub.dropna(subset=['asset252'])
            if len(s252)==0: continue
            reg[f"deep-{lv} {universe} {lab}"] = {'n':len(sub),'n252':len(s252),
                'add_med252':q(s252['asset252'],.5),'add_p10_252':q(s252['asset252'],.1),
                'ladder_med252':q(s252['ladder252'],.5),'bil_med252':q(s252['bil252'],.5),
                'pct_add_beat_bil':round(float((s252['asset252']>s252['bil252']).mean())*100,1),
                'add_med126':q(sub.dropna(subset=['asset126'])['asset126'],.5)}
            print(f"deep-{lv} {universe} {lab}", reg[f"deep-{lv} {universe} {lab}"])
res['stop_by_regime'] = reg

# ---- benchmarks, beta/alpha, sub-period ----
rand = {}
for universe, tickers in UNIVERSES:
    for lab, lo in [('full','2016-01-01'), ('oos','2022-01-01')]:
        rets = []
        for t in tickers:
            p = px[t].values
            rets += [p[i+252]/p[i]*(1-COST) for i in range(252, N-252) if dates[i] >= pd.Timestamp(lo)]
        rand[f"{universe}_{lab}"] = {'n_days': len(rets), 'med252': round(float(np.median(rets)),4),
                                     'p10_252': round(float(np.quantile(rets,.1)),4)}
print("\nRandom-day lump 252d:", rand); res['random_day'] = rand

ba = {}
for universe, _ in UNIVERSES:
    for lab, sub in [('full', df[df.universe==universe]), ('oos', df[(df.universe==universe)&df.oos])]:
        ba[f"{universe}_{lab}"] = {}
        for s in MAIN:
            d = sub[[f'{s}252','voo252']].dropna()
            y, x = d[f'{s}252'].values-1, d['voo252'].values
            beta = float(np.cov(x,y)[0,1]/np.var(x)); alpha = float(y.mean()-beta*x.mean())
            ba[f"{universe}_{lab}"][s] = {'beta': round(beta,3), 'alpha_252': round(alpha,4), 'n': len(d)}
print("Beta/alpha vs VOO (rf=0):", json.dumps(ba)); res['beta_alpha'] = ba

sp = {}
for universe, _ in UNIVERSES:
    sub = df[(df.universe==universe) & df.oos].copy()
    sub['year'] = pd.to_datetime(sub.date).dt.year
    print(f"\nOOS sub-period {universe} med252 by event year:")
    for y, g in sub.groupby('year'):
        sp[f"{universe} {y}"] = {'n': len(g), 'n252': int(g['LUMP252'].notna().sum()),
                                 **{s: q(g[f'{s}252'],.5) for s in ['LUMP','LIVE','PRICE','DATE','HYBRID','DEEP','DATE_S35']}}
        print(y, sp[f"{universe} {y}"])
res['subperiod'] = sp

# ---- sensitivities: 10 bps and next-close execution, Pool30 OOS ----
sens = {}
base = df[(df.universe=='Pool30') & df.oos]
for lab, kw in [('cost10bps', {'cost': 0.001}), ('next_close', {'shift': 1})]:
    sens[lab] = {}
    for s in MAIN:
        vals = []
        for _, r in base.iterrows():
            i0 = dates.get_loc(pd.Timestamp(r.date)); p = px[r.ticker].values
            ref = pd.Series(p).rolling(252).max().values[i0]
            buys, _ = schedule(s, i0, p, ref)
            if i0+252 < N: vals.append(simulate(i0, p, buys, 252, **kw)[1])
        sens[lab][s] = round(float(np.median(vals)),4) if vals else None
    print(lab, "Pool30 OOS med252:", sens[lab])
res['sensitivity'] = sens

# ---- audit: independent recomputation of headline cells ----
# Second code path: closed-form $1 value from buy list (no daily loop), read back
# from raw prices; then medians compared to the loop simulator's table.
def closed_form(i0, p, buys, h):
    # simulator spends nominal f of a BIL-grown cash pile; residual recomputed here
    cash = 1.0; prev = 0
    for k, f in sorted([(k,f) for k,f in buys if k <= h]):
        cash *= bil[i0+k]/bil[i0+prev]; cash -= min(f, cash); prev = k
    cash *= bil[i0+h]/bil[i0+prev]
    shares_val = sum(f*(1-COST)*p[i0+h]/p[i0+k] for k,f in buys if k <= h)
    return shares_val + cash

audit = {}
for universe, s in [('Pool30','LIVE'), ('Pool30','DATE_S35'), ('Mag7','HYBRID'), ('Mag7','PRICE')]:
    sub = df[(df.universe==universe) & df.oos]; vals = []
    for _, r in sub.iterrows():
        i0 = dates.get_loc(pd.Timestamp(r.date)); p = px[r.ticker].values
        ref = pd.Series(p).rolling(252).max().values[i0]
        buys, _ = schedule(s, i0, p, ref)
        if i0+252 < N: vals.append(closed_form(i0, p, buys, 252))
    a = round(float(np.median(vals)),4); b = res[f"{universe} OOS"][s]['med252']
    audit[f"{universe} OOS {s} med252"] = {'closed_form': a, 'simulator': b, 'match': abs(a-b) < 5e-4, 'n': len(vals)}
    print("AUDIT", universe, s, audit[f"{universe} OOS {s} med252"])
res['audit'] = audit
res['meta'] = {'events': len(df), 'range': [df.date.min(), df.date.max()],
               'data_end': str(dates[-1].date()), 'trials_N': 52,
               'counts': {f"{u}|oos={o}": int(c) for (u,o), c in df.groupby(['universe','oos']).size().items()}}
print("\n", res['meta'])

df.to_csv(os.path.join(HERE,'events.csv'), index=False)
deep.to_csv(os.path.join(HERE,'deep_events.csv'), index=False)
json.dump(res, open(os.path.join(HERE,'results.json'),'w'), indent=1, default=str)

# ---- chart ----
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(12,8), gridspec_kw={'height_ratios':[3,1.6]})
ax = axes[0]
labels = {'LUMP':'lump (buy-and-hold)','LIVE':'50/50 price-or-date','PRICE':'50/50 price-only',
          'DATE':'50/50 date-only','HYBRID':'50/25/25 hybrid','DEEP':'ladder-into-deep',
          'DATE_S35':'date + stop-add -35%'}
for s in labels:
    arr = np.array([v for d,w,o,v in paths[s] if o and len(v)==253])
    med = np.median(arr, axis=0)
    ax.plot(med, label=f"{labels[s]} med252 {med[-1]:.3f} (n={len(arr)})", lw=1.8)
voo_paths = []
for _, r in df[(df.universe=='Pool30') & df.oos].iterrows():
    i0 = dates.get_loc(pd.Timestamp(r.date))
    if i0+252 < N: voo_paths.append(px.VOO.values[i0:i0+253]/px.VOO.values[i0])
ax.plot(np.median(np.array(voo_paths),axis=0), 'k--', lw=1.5, label='VOO lump same windows (S&P 500)')
ax.axhline(1, color='gray', lw=.8); ax.grid(alpha=.3); ax.legend(fontsize=8, ncol=2)
ax.set_ylabel('$1 deployed, median value'); ax.set_xlabel('trading days since -20% event')
b, bf = ba['Pool30_oos'], ba['Pool30_full']
ax.set_title("Tranche rules at 30-name -20% events, OOS 2022+: median cohort path\n"
             f"beta/alpha252 vs VOO (rf=0) OOS: lump {b['LUMP']['beta']}/{b['LUMP']['alpha_252']:+.3f}  "
             f"live {b['LIVE']['beta']}/{b['LIVE']['alpha_252']:+.3f}  hybrid {b['HYBRID']['beta']}/{b['HYBRID']['alpha_252']:+.3f}  "
             f"stop35 {b['DATE_S35']['beta']}/{b['DATE_S35']['alpha_252']:+.3f}\n"
             f"full: lump {bf['LUMP']['beta']}/{bf['LUMP']['alpha_252']:+.3f}  live {bf['LIVE']['beta']}/{bf['LIVE']['alpha_252']:+.3f}  "
             f"stop35 {bf['DATE_S35']['beta']}/{bf['DATE_S35']['alpha_252']:+.3f}", fontsize=9)

ax2 = axes[1]
for lv, color in [('35','crimson'), ('40','darkorange')]:
    sub = deep[(deep.universe=='Pool30') & (deep.level==lv)]
    arr, barr = [], []
    for _, r in sub.iterrows():
        j = dates.get_loc(pd.Timestamp(r.cross_date)); p = px[r.ticker].values
        if j+252 < N:
            arr.append(p[j:j+253]/p[j]); barr.append(bil[j:j+253]/bil[j])
    if not arr: continue
    arr = np.array(arr)
    ax2.plot(np.median(arr,axis=0), color=color, lw=2,
             label=f"add at -{lv}% crossing, median (n={len(arr)}, full period)")
    ax2.fill_between(range(253), np.quantile(arr,.1,axis=0), np.quantile(arr,.9,axis=0),
                     color=color, alpha=.12, label=f"-{lv}% p10-p90")
    if lv == '35':
        ax2.plot(np.median(np.array(barr),axis=0), 'k--', lw=1.4, label='stayed in BIL (stop-add)')
ax2.axhline(1, color='gray', lw=.8); ax2.grid(alpha=.3); ax2.legend(fontsize=8, ncol=2)
ax2.set_ylabel('$1 at crossing'); ax2.set_xlabel('trading days since deep crossing')
ax2.set_title('What the stop-add withholds: $1 added at the -35%/-40% crossing vs BIL', fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(HERE,'img','chart.webp'), dpi=130)
fig.savefig(os.path.join(HERE,'img','chart.png'), dpi=130)
print("chart saved")
