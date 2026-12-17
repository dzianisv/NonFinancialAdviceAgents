#!/usr/bin/env python3
"""Book proposals for investing continuous income, head-to-head (Den, 2026-12-17).

HYPOTHESIS (written before the run): rules that hold less equity than 100%
(Graham 50/50, Kitces-Pfau, 60/40) will cut drawdown and lose terminal wealth
roughly in proportion to the equity they give up -- they are risk choices, not
return improvements, for a contributor whose horizon is long. Trend rules
(Faber, Antonacci) should cut drawdown a lot in 1973-74/2000-02/2008 cohorts
and pay for it with whipsaws in bull cohorts; whether the trade nets positive
for a MONTHLY CONTRIBUTOR is genuinely open, because contributions keep
arriving at low prices whether or not the rule sold. Value averaging should
look good on IRR and ordinary-or-worse on terminal wealth once the side fund
is honestly capped (Hayley's critique). Asness "sin a little" is the only
rule here that ever holds MORE than 100% equity, so it is the only plausible
terminal-wealth winner, at the price of deeper drawdowns.

DESIGN (fixed before running; author parameters, nothing tuned by us)
- Contributor: 1/12 unit every month (1 unit/year, normalized, no dollars).
  Portfolio rules receive contributions per their current target/signal;
  that adaptation is stated per rule below. 5 bps on non-cash traded
  notional (10 bps sensitivity). Idle cash earns the T-bill rate.
- Two windows, never ranked against each other:
  LONG: Shiller monthly S&P total return (price = monthly average, a known
  smoothing caveat), 10y bond proxy priced monthly from Shiller's long rate
  (10y par coupon bond held one month), FRED TB3MS cash. Jan 1950-Nov 2026.
  ETF: SPY/EFA/IEF/DBC/VNQ/AGG/BIL adjusted month-end closes (total return),
  Jan 2010-Nov 2026 complete months, signals from 2008-09 data.
- Signals: ETF month-end close signals trade at that close (next-day open
  approximation, standard). Shiller price signals are LAGGED one month,
  because a monthly-average price is only known at month-end and you cannot
  trade at it -- unlagged, trend rules get to sell at the average of a falling
  month, which inflates them badly (first run: Faber +68%; that run was wrong).
  CAPE is lagged one month (earnings aren't known instantly). No full-sample
  medians anywhere: expanding/rolling windows ending at the signal date.
- Trials N=10 long lines + 4 ETF lines. These are the AUTHORS' published
  rules, not our search, so our selection bias is small -- but publication
  bias is not: authors publish rules that worked on the data they had. The
  honest OOS test is therefore post-publication performance per rule, which
  is reported beside the full path. A 2022 split is also shown (house OOS),
  but 5 years cannot judge rules whose cycle is a decade.
- Cohorts: every monthly start, 10y/20y/30y long, 5y/10y ETF. Overlapping
  cohorts are not independent; beat-rates are descriptive, not p-values.
- Benchmarks: immediate 100% S&P DCA (the bar), 60/40, S&P buy-and-hold lump
  (context; income can't replicate it). Random-day entry doesn't apply --
  income arrival isn't a choice; random DELAY was tested in continuous-income
  and lost. Random start = the cohort distribution itself.
- Drawdown on unitized NAV (contributions hide losses in raw value).
  IRR money-weighted. Terminal wealth per unit contributed is the headline;
  IRR alone flatters rules that keep money out (Hayley on value averaging).
- Taxes ignored everywhere. That flatters Faber/GEM/VA a lot in a taxable
  account and is stated in every verdict it touches.

RULES (author parameters; adaptations labeled)
1 dca        Maggiulli/Malkiel: each contribution 100% S&P immediately.
2 60/40      Contributions 60/40 stocks/bonds, rebalance to 60/40 yearly.
3 graham     Graham, Intelligent Investor ch.4: 50/50, rebalance to 50/50
             when drift hits 55/45 (checked monthly; contributions 50/50).
             His 25-75% range has NO authored trigger table -- UNTESTABLE as
             written, so only the constant-ratio rule he actually specified
             is tested. Anyone selling a "Graham CAPE table" invented it.
4 kitces     Kitces-Pfau 2015: CAPE > 4/3 x expanding median = 30% stocks,
             < 2/3 = 60%, else 45%; rest bonds; annual check. Authored for
             RETIREES spending down; applying it to an accumulator (whose
             future contributions are themselves a huge bond-like asset) is
             our adaptation, labeled as such.
5 asness     Asness-Ilmanen-Maloney 2017 "sin a little": equity weight =
             100% + (trimmed CAPE earnings yield - median)/(95th-5th range),
             floored 50%, capped 150%, expanding window then rolling 60y,
             monthly. Rest is cash; leverage financed at T-bill + 1%/yr
             (paper's futures financing is ~T-bill; retail margin costs more,
             so this is generous to the rule).
5b asness+mo 50/50 blend of the value weight and a momentum weight (150% if
             trailing 12m S&P total return beat cash, else 50%). The paper
             combines value and momentum; this exact momentum mapping is our
             reconstruction, not a quoted parameter -- secondary line.
6 va         Edleson value averaging: stock target path grows by each
             contribution + 0.5%/month assumed return; trade quarterly to
             hit the path; uninvested money sits in a T-bill side fund.
             HONEST CAP: you can't invest more than side fund + income on
             hand. How often the path was unaffordable is reported.
7 faber      Faber 2007: S&P above its 10-month SMA = 100% stocks, below =
             T-bills, monthly check. Contributions follow the signal.
8 lump1y     Vanguard-style control: save 12 contributions in T-bills,
             invest the lot in S&P on the 12th. Prices the drag of waiting.
8b redirect  60/40 by income redirection only: each contribution goes to
             the underweight asset; never sell anything.
ETF era:
9 gtaa5      Faber GTAA: 5 x 20% (SPY, EFA, IEF, DBC, VNQ), each sleeve held
             only above its own 10m SMA, else BIL; monthly.
10 gem       Antonacci GEM: SPY vs BIL on 12m return first; if stocks pass,
             hold the SPY/EFA 12m winner; else AGG. Monthly, 100% one asset.
"""
import json, os, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = "/tmp/bookproposals_cache"; os.makedirs(CACHE, exist_ok=True)
COST = 0.0005
C = 1/12  # monthly contribution, normalized

def get(name, url):
    p = os.path.join(CACHE, name)
    vg = os.path.join("/tmp/valgate_cache", name)  # reuse valuation-gate data
    if os.path.exists(vg) and os.path.getsize(vg) > 1000: return vg
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return p

# ---------- long data ----------
sh = pd.read_csv(get("shiller.csv", "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"),
                 parse_dates=["Date"]).set_index("Date").sort_index()
sh.index = sh.index.to_period("M").to_timestamp()
d = pd.DataFrame(index=sh.index)
d["P"] = sh["SP500"]; d["D"] = sh["Dividend"].ffill(limit=6)
d["CAPE"] = sh["PE10"]; d["L10"] = sh["Long Interest Rate"]
d = d.dropna(subset=["P"])
tb = pd.read_csv(get("tb3.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=TB3MS"),
                 parse_dates=["observation_date"]).dropna()
d["TB3"] = pd.Series(tb["TB3MS"].values, index=tb["observation_date"].dt.to_period("M").dt.to_timestamp()
                     ).reindex(d.index, method="ffill").fillna(2.0)
# S&P total return (valuation-gate formula), return from month i to i+1
tr_gross = d["P"].shift(-1)/d["P"] + d["D"].shift(-1)/(12*d["P"])
d["rS"] = tr_gross - 1
d["TR"] = (d["P"]/d["P"].shift(1) + d["D"]/(12*d["P"].shift(1))).fillna(1).cumprod()
def bond_ret(y0, y1):  # 10y par coupon bond, monthly coupons, held 1 month
    c, r, n = y0/1200*100, y1/1200, 119
    price = c*(1-(1+r)**-n)/r + 100*(1+r)**-n if r else c*n+100
    return (price + c)/100 - 1
d["rB"] = [bond_ret(a, b) if np.isfinite(a) and np.isfinite(b) else 0.0
           for a, b in zip(d["L10"], d["L10"].shift(-1))]
d["rC"] = d["TB3"]/1200
# signals (CAPE lagged 1m; windows end at signal date)
cape = d["CAPE"].shift(1)
d["kitces_w"] = np.where(cape > 4/3*cape.expanding(min_periods=120).median(), 0.30,
                np.where(cape < 2/3*cape.expanding(min_periods=120).median(), 0.60, 0.45))
ey = 1/cape
roll = ey.rolling(720, min_periods=120)  # expanding, then rolling 60y
med, p5, p95 = roll.median(), roll.quantile(0.05), roll.quantile(0.95)
d["asness_w"] = (1 + (ey.clip(p5, p95) - med)/(p95 - p5)).clip(0.5, 1.5)
d["faber_on"] = (d["P"] > d["P"].rolling(10).mean()).shift(1)  # avg price known only at month-end
d["mom_on"] = ((d["TR"]/d["TR"].shift(12) - 1) > d["rC"]*12).shift(1)
L = d[(d.index >= "1949-01-01") & (d.index <= "2026-11-01")].copy()

# ---------- ETF data ----------
etf_path = os.path.join(CACHE, "etf_monthly.csv")
TICK = ["SPY", "EFA", "IEF", "DBC", "VNQ", "AGG", "BIL"]
if os.path.exists(etf_path):
    E = pd.read_csv(etf_path, parse_dates=["Date"]).set_index("Date")
else:
    import yfinance as yf
    raw = {}
    for t in TICK:
        x = yf.download(t, start="2007-01-01", auto_adjust=True, progress=False)["Close"]
        if hasattr(x, "columns"): x = x.iloc[:, 0]
        raw[t] = x.dropna()
    px = pd.DataFrame(raw).dropna()
    E = px.groupby(px.index.to_period("M")).last()
    E.index = E.index.to_timestamp()
    E.to_csv(etf_path, index_label="Date")
E = E[E.index <= "2026-11-01"].copy()  # complete months only

# ---------- generic simulator ----------
def sim(rets, rule, s, n, cash_i, cost=COST, keep=False, fin_spread=0.0):
    """rets[i,a] = return month i->i+1. rule(state)->None mutates holdings via
    helpers. Contributions months s..s+n-1, valued at s+n."""
    na = rets.shape[1]
    h = np.zeros(na); units = 0.0; navs = []; turn = []; weights = []
    extra = {"unaffordable": 0, "va_trades": 0, "switches": 0}
    st = {"h": h, "extra": extra, "target_w": None, "va_path": 0.0, "prev_sig": None}
    for k in range(n):
        i = s + k
        v0 = h.sum()
        nav = v0/units if units > 0 else 1.0
        navs.append(nav); units += C/nav
        h[cash_i] += C
        before = h.copy()
        def allocate(w):  # invest this month's contribution per weights w
            w = np.asarray(w, float); gross = C*(1-w[cash_i])
            h[cash_i] -= C; h[:] += (C - cost*gross)*w
        def rebalance(w):  # whole portfolio to weights w (w may lever: sum=1)
            w = np.asarray(w, float); V = h.sum()
            gross = sum(abs(V*w[a]-h[a]) for a in range(na) if a != cash_i)
            h[:] = (V - cost*gross)*w
        def move(a, amt):  # buy amt of a from cash (amt<0 = sell), cost on |amt|
            amt = float(amt); h[a] += amt - cost*abs(amt) if amt > 0 else amt
            h[cash_i] -= amt + (cost*abs(amt) if amt < 0 else 0)
            if h[cash_i] < 0 and amt > 0: h[a] += h[cash_i]; h[cash_i] = 0
        st.update(i=i, k=k, allocate=allocate, rebalance=rebalance, move=move, C=C)
        rule(st)
        V = h.sum()
        gross = sum(abs(h[a]-before[a]) for a in range(na) if a != cash_i)
        turn.append(max(0.0, gross - C)/V if V > 0 else 0)
        weights.append(h/V if V else h)
        for a in range(na):
            r = rets[i, a]
            if a == cash_i and h[a] < 0: r += fin_spread/12
            h[a] *= (1 + r)
    term = float(h.sum()); navs.append(term/units)
    navs = np.array(navs); nav_r = navs[1:]/navs[:-1] - 1
    out = {"terminal": term, "per_unit": term/(n/12),
           "maxdd": float(np.min(navs/np.maximum.accumulate(navs) - 1)),
           "turnover_ann": float(np.mean(turn)*12),
           "avg_w": np.mean(weights, axis=0).tolist(), **extra}
    out["irr"] = irr(n, term)
    if keep: out.update(nav=navs, nav_r=nav_r, weights=np.array(weights))
    return out

def irr(n, term):
    lo, hi = -0.05, 0.10
    f = lambda r: (C*(1+r)*((1+r)**n-1)/r if abs(r) > 1e-12 else C*n) - term
    if f(lo) > 0 or f(hi) < 0: return float("nan")
    for _ in range(80):
        m = (lo+hi)/2
        if f(m) > 0: hi = m
        else: lo = m
    return float((1+(lo+hi)/2)**12 - 1)

# ---------- long rules: assets 0=S&P 1=bonds 2=cash ----------
def long_rules():
    kit = L["kitces_w"].values; asn = L["asness_w"].values
    fab = L["faber_on"].values; mom = L["mom_on"].values
    R = {}
    R["dca"] = lambda st: st["allocate"]([1, 0, 0])
    def r6040(st):
        st["allocate"]([.6, .4, 0])
        if st["k"] % 12 == 0 and st["k"]: st["rebalance"]([.6, .4, 0])
    R["60/40"] = r6040
    def graham(st):
        st["allocate"]([.5, .5, 0]); h = st["h"]; w = h[0]/h.sum()
        if w >= .55 or w <= .45: st["rebalance"]([.5, .5, 0]); st["extra"]["switches"] += 1
    R["graham"] = graham
    def kitces(st):
        if st["k"] % 12 == 0: st["target_w"] = float(kit[st["i"]])
        w = st["target_w"]
        if st["k"] % 12 == 0 and st["k"]: st["rebalance"]([w, 1-w, 0])
        else: st["allocate"]([w, 1-w, 0])
    R["kitces"] = kitces
    def asness(st):
        w = float(asn[st["i"]]); st["rebalance"]([w, 0, 1-w])
    R["asness"] = asness
    def asness_mo(st):
        w = 0.5*float(asn[st["i"]]) + 0.5*(1.5 if mom[st["i"]] else 0.5)
        st["rebalance"]([w, 0, 1-w])
    R["asness+mom"] = asness_mo
    def va(st):
        st["va_path"] = st["va_path"]*1.005 + C if st["k"] else C
        if st["k"] % 3 == 0:
            h = st["h"]; st["extra"]["va_trades"] += 1
            want = st["va_path"]
            if want > h[0] + h[2] + 1e-12: st["extra"]["unaffordable"] += 1
            st["move"](0, min(want, h[0]+h[2]) - h[0])
    R["va"] = va
    def faber(st):
        on = bool(fab[st["i"]])
        if st["prev_sig"] is not None and on != st["prev_sig"]: st["extra"]["switches"] += 1
        st["prev_sig"] = on
        st["rebalance"]([1, 0, 0] if on else [0, 0, 1])
    R["faber10m"] = faber
    def lump(st):
        if (st["k"]+1) % 12 == 0: st["move"](0, st["h"][2])
    R["lump1y"] = lump
    def redirect(st):
        h = st["h"]; V = h.sum()
        deficit_s = max(0.0, .6*V - h[0]); to_s = min(C, deficit_s)
        st["allocate"]([to_s/C, 1-to_s/C, 0])
    R["redirect"] = redirect
    return R

# ---------- ETF rules: SPY EFA IEF DBC VNQ AGG BIL ----------
def etf_rules():
    sma_on = {t: (E[t] > E[t].rolling(10).mean()).values for t in TICK}
    r12 = {t: (E[t]/E[t].shift(12) - 1).values for t in TICK}
    R = {"dca_spy": lambda st: st["allocate"]([1,0,0,0,0,0,0])}
    def r6040(st):
        st["allocate"]([.6,0,0,0,0,.4,0])
        if st["k"] % 12 == 0 and st["k"]: st["rebalance"]([.6,0,0,0,0,.4,0])
    R["60/40"] = r6040
    def gtaa(st):
        w = np.zeros(7)
        for j, t in enumerate(["SPY","EFA","IEF","DBC","VNQ"]):
            w[j if sma_on[t][st["i"]] else 6] += .2
        st["rebalance"](w)
    R["gtaa5"] = gtaa
    def gem(st):
        i = st["i"]; w = np.zeros(7)
        if r12["SPY"][i] > r12["BIL"][i]:
            w[0 if r12["SPY"][i] >= r12["EFA"][i] else 1] = 1
        else: w[5] = 1
        pick = int(np.argmax(w))
        if st["prev_sig"] is not None and pick != st["prev_sig"]: st["extra"]["switches"] += 1
        st["prev_sig"] = pick; st["rebalance"](w)
    R["gem"] = gem
    return R

def idx(df, date): return int(df.index.get_loc(pd.Timestamp(date)))
def cohorts(rets, rules, cash_i, starts, n, bench, fin=0.0):
    res = {name: [] for name in rules}; dds = {name: [] for name in rules}
    for s in starts:
        for name, rule in rules.items():
            o = sim(rets, rule, s, n, cash_i, fin_spread=fin if "asness" in name else 0)
            res[name].append(o["terminal"]); dds[name].append(o["maxdd"])
    b = np.array(res[bench]); out = {}
    for name in rules:
        t = np.array(res[name])
        out[name] = {"n": len(starts), "med_terminal": float(np.median(t)),
            "med_per_unit": float(np.median(t)/(n/12)), "worst": float(t.min()),
            "p10": float(np.percentile(t, 10)), "beat_bench_pct": float(np.mean(t > b+1e-9)*100),
            "med_vs_bench_pct": float(np.median(t/b-1)*100),
            "med_maxdd": float(np.median(dds[name])), "worst_maxdd": float(np.min(dds[name])),
            "terminals": t.tolist()}
    return out

def beta_alpha(nav_r, bench_r):
    m = np.isfinite(nav_r) & np.isfinite(bench_r); y, x = nav_r[m], bench_r[m]
    b = np.cov(y, x)[0,1]/np.var(x); a = y.mean() - b*x.mean()
    return {"beta": round(float(b), 3), "alpha_ann": round(float(a*12), 4)}

results = {"design": {"contribution": "1/12 unit/month", "cost_bps": 5,
           "trials": "10 long + 4 ETF published lines; authors' parameters, no tuning"}}
paths = {}

# LONG run
retsL = L[["rS","rB","rC"]].values
RL = long_rules(); s0, send = idx(L, "1950-01-01"), idx(L, "2026-11-01")
nfull = send - s0
long_full = {}
for name, rule in RL.items():
    o = sim(retsL, rule, s0, nfull, 2, keep=True, fin_spread=0.01 if "asness" in name else 0)
    o10 = sim(retsL, rule, s0, nfull, 2, cost=0.001, fin_spread=0.01 if "asness" in name else 0)
    paths[("long", name)] = o
    spx = retsL[s0:s0+nfull, 0]; oos_m = idx(L, "2022-01-01") - s0
    long_full[name] = {k: o[k] for k in ("terminal","per_unit","irr","maxdd","turnover_ann",
                        "avg_w","unaffordable","va_trades","switches")}
    long_full[name].update(terminal_10bps=o10["terminal"],
        beta_alpha_full=beta_alpha(o["nav_r"], spx),
        beta_alpha_oos2022=beta_alpha(o["nav_r"][oos_m:], spx[oos_m:]))
results["long"] = {"window": f"1950-01..2026-11 ({nfull} contributions, {nfull/12:.2f} units)",
  "sp500_lump_multiple": float(np.prod(1+retsL[s0:s0+nfull,0])),
  "bond_lump_multiple": float(np.prod(1+retsL[s0:s0+nfull,1])),
  "cash_lump_multiple": float(np.prod(1+retsL[s0:s0+nfull,2])), "full": long_full}
for yrs in (10, 20, 30):
    n = yrs*12; starts = list(range(s0, send-n+1))
    co = cohorts(retsL, RL, 2, starts, n, "dca", fin=0.01)
    results["long"][f"cohorts_{yrs}y"] = {k: {a: b for a, b in v.items() if a != "terminals"}
                                          for k, v in co.items()}
    if yrs == 10:  # era split by cohort start + keep terminals for audit of eras
        eras = {"1950-79": (1950,1980), "1980-99": (1980,2000), "2000-16": (2000,2017)}
        years = np.array([L.index[s].year for s in starts]); b = np.array(co["dca"]["terminals"])
        results["long"]["cohorts_10y_by_era"] = {
          e: {name: {"n": int(((years>=a)&(years<b_)).sum()),
                     "med_vs_dca_pct": float(np.median(np.array(co[name]["terminals"])[(years>=a)&(years<b_)]/b[(years>=a)&(years<b_)]-1)*100),
                     "beat_dca_pct": float(np.mean(np.array(co[name]["terminals"])[(years>=a)&(years<b_)] > b[(years>=a)&(years<b_)]+1e-9)*100)}
              for name in RL} for e,(a,b_) in eras.items()}
        wi = int(np.argmin(b)); results["long"]["worst_10y_start_dca"] = str(L.index[starts[wi]].date())
# post-publication fresh contributor (the honest OOS) + 2022 OOS
pub = {"graham": "1950-01-01", "va": "1989-01-01", "faber10m": "2008-01-01",
       "kitces": "2016-01-01", "asness": "2018-01-01", "asness+mom": "2018-01-01"}
pp = {}
for name, dt in pub.items():
    s = idx(L, dt); n = send - s
    o = sim(retsL, RL[name], s, n, 2, fin_spread=0.01 if "asness" in name else 0)
    b = sim(retsL, RL["dca"], s, n, 2); b6 = sim(retsL, RL["60/40"], s, n, 2)
    pp[name] = {"from": dt[:7], "years": round(n/12,1), "per_unit": o["per_unit"],
        "dca_per_unit": b["per_unit"], "60/40_per_unit": b6["per_unit"],
        "vs_dca_pct": (o["terminal"]/b["terminal"]-1)*100, "maxdd": o["maxdd"],
        "dca_maxdd": b["maxdd"], "irr": o["irr"], "dca_irr": b["irr"]}
va_co = [sim(retsL, RL["va"], s, 120, 2) for s in range(s0, send-120+1)]
results["long"]["va_unaffordable_10y"] = {"cohorts_with_any": float(np.mean([o["unaffordable"]>0 for o in va_co])*100),
  "med_unaffordable_trades_of_40": float(np.median([o["unaffordable"] for o in va_co])),
  "max": int(max(o["unaffordable"] for o in va_co))}
results["long"]["post_publication"] = pp
s22 = idx(L, "2022-01-01")
results["long"]["oos_2022"] = {name: {k: sim(retsL, r, s22, send-s22, 2,
    fin_spread=0.01 if "asness" in name else 0)[k] for k in ("per_unit","irr","maxdd")}
    for name, r in RL.items()}

# ETF run
retsE = np.column_stack([(E[t].shift(-1)/E[t]-1).values for t in TICK])
RE = etf_rules(); e0, eend = idx(E, "2010-01-01"), idx(E, "2026-11-01"); nef = eend-e0
etf_full = {}
for name, rule in RE.items():
    o = sim(retsE, rule, e0, nef, 6, keep=True)
    o10 = sim(retsE, rule, e0, nef, 6, cost=0.001); paths[("etf", name)] = o
    spx = retsE[e0:e0+nef, 0]; om = idx(E, "2022-01-01")-e0
    etf_full[name] = {k: o[k] for k in ("terminal","per_unit","irr","maxdd","turnover_ann","avg_w","switches")}
    etf_full[name].update(terminal_10bps=o10["terminal"], beta_alpha_full=beta_alpha(o["nav_r"], spx),
                          beta_alpha_oos2022=beta_alpha(o["nav_r"][om:], spx[om:]))
results["etf"] = {"window": f"2010-01..2026-11 ({nef} contributions, {nef/12:.2f} units)",
  "tickers": TICK, "spy_lump_multiple": float(np.prod(1+retsE[e0:e0+nef,0])), "full": etf_full}
for yrs in (5, 10):
    n = yrs*12; starts = list(range(e0, eend-n+1))
    co = cohorts(retsE, RE, 6, starts, n, "dca_spy")
    results["etf"][f"cohorts_{yrs}y"] = {k: {a: b for a, b in v.items() if a != "terminals"}
                                         for k, v in co.items()}
    if yrs == 5:
        results["etf"]["worst_5y_start_dca"] = str(E.index[starts[int(np.argmin(co["dca_spy"]["terminals"]))]].date())
pp = {}
for name, dt in {"gtaa5": "2010-01-01", "gem": "2015-01-01"}.items():
    s = idx(E, dt); n = eend-s
    o = sim(retsE, RE[name], s, n, 6); b = sim(retsE, RE["dca_spy"], s, n, 6)
    pp[name] = {"from": dt[:7], "years": round(n/12,1), "per_unit": o["per_unit"],
        "dca_per_unit": b["per_unit"], "vs_dca_pct": (o["terminal"]/b["terminal"]-1)*100,
        "maxdd": o["maxdd"], "dca_maxdd": b["maxdd"], "irr": o["irr"], "dca_irr": b["irr"]}
results["etf"]["post_publication"] = pp
s22 = idx(E, "2022-01-01")
results["etf"]["oos_2022"] = {name: {k: sim(retsE, r, s22, eend-s22, 6)[k]
    for k in ("per_unit","irr","maxdd")} for name, r in RE.items()}

# ---------- audit: independent code paths ----------
audit = {}
tr = L["TR"].values  # closed form DCA: sum of contributions grown by TR ratio
cf = sum(C*(1-COST)*tr[send]/tr[i] for i in range(s0, send))
audit["long_dca_closed_form"] = {"sim": long_full["dca"]["terminal"], "closed_form": float(cf),
                                 "rel_diff": float(abs(cf/long_full["dca"]["terminal"]-1))}
spy = E["SPY"].values
cf = sum(C*(1-COST)*spy[eend]/spy[i] for i in range(e0, eend))
audit["etf_dca_closed_form"] = {"sim": etf_full["dca_spy"]["terminal"], "closed_form": float(cf),
                                "rel_diff": float(abs(cf/etf_full["dca_spy"]["terminal"]-1))}
# Faber long, vectorized NAV: monthly return = signal? rS : rC, minus switch cost
sig = L["faber_on"].values[s0:send].astype(float)
r = sig*retsL[s0:send,0] + (1-sig)*retsL[s0:send,2]
sw = np.abs(np.diff(np.r_[sig[0], sig]))  # 1 in switch months (not first)
nav_cf = float(np.prod((1+r)*(1-COST*sw)) * (1-COST*sig[0]))
audit["faber_nav_vectorized"] = {"sim_nav_end": float(paths[("long","faber10m")]["nav"][-1]),
    "vectorized": nav_cf, "note": "sim also pays 5bps on each new contribution bought into stocks, so sim <= vectorized by <0.5%",
    "rel_diff": float(paths[("long","faber10m")]["nav"][-1]/nav_cf-1)}
# VA path check: final target vs formula
n = nfull; path = sum(C*1.005**(n-1-k) for k in range(n))
audit["va_target_path_end"] = float(path)
results["audit"] = audit
json.dump(results, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)

# ---------- chart ----------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(13, 10))
for ax, (key, df, s, n, full, bench, title) in zip(axes, [
    ("long", L, s0, nfull, long_full, "dca", "LONG 1950-2026: Shiller S&P / 10y bond proxy / T-bills — unitized NAV (log)"),
    ("etf", E, e0, nef, etf_full, "dca_spy", "ETF ERA 2010-2026: SPY EFA IEF DBC VNQ AGG BIL — unitized NAV (log); never rank vs long")]):
    dates = df.index[s:s+n+1]
    for name in full:
        ba = full[name]["beta_alpha_full"]
        ax.plot(dates, paths[(key,name)]["nav"], lw=2.2 if name==bench else 1.3,
                color="black" if name==bench else None,
                label=f"{name}: {full[name]['per_unit']:.2f}/unit, DD {full[name]['maxdd']*100:.0f}%, β{ba['beta']:.2f} α{ba['alpha_ann']*100:+.1f}%/yr")
    ax.set_yscale("log"); ax.grid(alpha=.3, which="both"); ax.set_title(title, fontsize=11, loc="left")
    ax.legend(fontsize=8, ncol=2, loc="upper left")
    ax.axvline(pd.Timestamp("2022-01-01"), color="gray", ls="--", lw=1)
fig.suptitle("Book proposals for continuous income — 1/12 unit/month, 5bps, taxes ignored. NAV removes contributions; β/α vs S&P, rf=0, full window (OOS in readme)",
             fontsize=11, x=.02, ha="left")
fig.tight_layout(rect=[0,0,1,.97])
fig.savefig(os.path.join(HERE, "img/chart.webp"), dpi=130)

def show(title, full, bench, assets):
    print(f"\n== {title} ==")
    print("rule | per unit | vs bench % | IRR % | maxDD | turn/yr | avg w " + "/".join(assets) + " | 10bps per unit")
    for k, v in full.items():
        print(f"{k} | {v['per_unit']:.3f} | {(v['terminal']/full[bench]['terminal']-1)*100:+.1f} | "
              f"{v['irr']*100:.2f} | {v['maxdd']*100:.1f}% | {v['turnover_ann']:.2f} | " +
              "/".join(f"{w*100:.0f}" for w in v['avg_w']) + f" | switches={v.get('switches',0)}")
show(results["long"]["window"], long_full, "dca", ["S","B","C"])
print("lumps S/B/C:", [round(results["long"][k],2) for k in ("sp500_lump_multiple","bond_lump_multiple","cash_lump_multiple")])
print("VA unaffordable", long_full["va"]["unaffordable"], "of", long_full["va"]["va_trades"], "quarterly trades")
for yrs in (10,20,30):
    print(f"\n-- long {yrs}y cohorts (med/unit, med vs dca %, beat %, worst, medDD, worstDD) n={results['long'][f'cohorts_{yrs}y']['dca']['n']}")
    for k,v in results["long"][f"cohorts_{yrs}y"].items():
        print(f"{k} | {v['med_per_unit']:.3f} | {v['med_vs_bench_pct']:+.1f} | {v['beat_bench_pct']:.0f}% | {v['worst']:.2f} | {v['med_maxdd']*100:.0f}% | {v['worst_maxdd']*100:.0f}%")
print("\n10y by era med vs dca %:", json.dumps({e:{k:round(v['med_vs_dca_pct'],1) for k,v in d.items()} for e,d in results["long"]["cohorts_10y_by_era"].items()}))
print("worst 10y dca start", results["long"]["worst_10y_start_dca"])
print("\npost-publication long:", json.dumps(results["long"]["post_publication"], indent=1))
print("OOS2022 long:", json.dumps(results["long"]["oos_2022"]))
show(results["etf"]["window"], etf_full, "dca_spy", TICK)
for yrs in (5,10):
    print(f"\n-- ETF {yrs}y cohorts n={results['etf'][f'cohorts_{yrs}y']['dca_spy']['n']}")
    for k,v in results["etf"][f"cohorts_{yrs}y"].items():
        print(f"{k} | {v['med_per_unit']:.3f} | {v['med_vs_bench_pct']:+.1f} | {v['beat_bench_pct']:.0f}% | {v['worst']:.2f} | {v['med_maxdd']*100:.0f}% | {v['worst_maxdd']*100:.0f}%")
print("\npost-pub ETF:", json.dumps(results["etf"]["post_publication"], indent=1))
print("OOS2022 ETF:", json.dumps(results["etf"]["oos_2022"]))
print("\nbeta/alpha long:", json.dumps({k:(v['beta_alpha_full'],v['beta_alpha_oos2022']) for k,v in long_full.items()}))
print("beta/alpha etf:", json.dumps({k:(v['beta_alpha_full'],v['beta_alpha_oos2022']) for k,v in etf_full.items()}))
print("VA 10y unaffordable:", results["long"]["va_unaffordable_10y"])
print("\nAUDIT:", json.dumps(audit, indent=1))
