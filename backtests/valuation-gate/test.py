#!/usr/bin/env python3
"""Valuation gate for deploying cash / continuous income (Den, 2026-12-17).

Hypothesis recorded before the run: valuation predicts 10y returns
(Shiller), but gating contributions on valuation will NOT reliably beat
immediate monthly DCA, because gates stay on for years (1996-2000,
2013-2021) and cash drag compounds. A gate may win in 1966/2000-type
cohorts and cut drawdown; that would price it as insurance, not return.

Data: Shiller monthly S&P (price = monthly average, dividends annual
rate, earnings, CAPE/PE10, long rate) via the datasets mirror of
ie_data.xls; FRED NCBEILQ027S (nonfinancial corporate equities, $m),
GDP ($bn SAAR), TB3MS (3m T-bill). Total return TR_t/TR_{t-1} =
P_t/P_{t-1} + D_t/(12*P_{t-1}). Signals use prior months only (last
known value t-1; rolling/expanding windows ending t-1, never
full-sample). Buffett ratio lagged for publication: a quarter's Z.1
value is usable 6 months after quarter start (~10 weeks after quarter
end). GDP is current-vintage (revisions = mild look-ahead, caveated).
ERP = 1/CAPE - 10y nominal long rate. Costs 5bps/buy. Cash earns TB3.
Practical window 1950-2026; eras 1950-79 / 1980-99 / 2000-26 declared
upfront (valuation regimes are decades; a 2022 OOS split is void here,
fixed round parameters, nothing fit). Benchmarks: immediate DCA /
lump now (= buy-and-hold S&P total return); random-start distribution
= all monthly cohorts. Indicators are highly correlated: effective
trials far below nominal N.
"""
import json, os, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = "/tmp/valgate_cache"; os.makedirs(CACHE, exist_ok=True)
URLS = {
 "shiller.csv": "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv",
 "gdp.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDP",
 "nc.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NCBEILQ027S",
 "tb3.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=TB3MS",
}
def get(name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        req = urllib.request.Request(URLS[name], headers={"User-Agent":"Mozilla/5.0"})
        open(p,"wb").write(urllib.request.urlopen(req, timeout=60).read())
    return p

sh = pd.read_csv(get("shiller.csv"), parse_dates=["Date"]).set_index("Date").sort_index()
sh.index = sh.index.to_period("M").to_timestamp()
df = pd.DataFrame(index=sh.index)
df["P"] = sh["SP500"]; df["D"] = sh["Dividend"].ffill(limit=6)
df["E"] = sh["Earnings"]; df["CAPE"] = sh["PE10"]; df["L10"] = sh["Long Interest Rate"]
df = df.dropna(subset=["P"])
def fred(name, col):
    x = pd.read_csv(get(name), parse_dates=["observation_date"]).dropna()
    return pd.Series(x[col].values, index=x["observation_date"].dt.to_period("M").dt.to_timestamp())
gdp, nc, tb3 = fred("gdp.csv","GDP"), fred("nc.csv","NCBEILQ027S"), fred("tb3.csv","TB3MS")
# Buffett: quarterly equities($m)/1000 / GDP($bn); usable +6m from quarter start
buff_q = (nc/1000.0 / gdp.reindex(nc.index)).dropna()
buff = pd.Series(buff_q.values, index=buff_q.index + pd.DateOffset(months=6))
df["BUFF"] = buff.reindex(df.index, method="ffill")
df["TB3"] = tb3.reindex(df.index, method="ffill").fillna(2.0)
df["PE"] = df["P"]/df["E"]
df["ERP"] = 1.0/df["CAPE"] - df["L10"]/100.0
ret = df["P"]/df["P"].shift(1) + df["D"]/(12*df["P"].shift(1))
df["TR"] = ret.fillna(1).cumprod()
df["DD"] = df["P"]/df["P"].cummax() - 1   # drawdown from prior peak (price)

def gate_gt(col, kind, n=None, q=None, abs_=None):
    v = df[col].shift(1)  # last known
    if abs_ is not None: return (v > abs_)
    if kind == "med": thr = v.rolling(n, min_periods=n//2).median()
    elif kind == "exp": thr = v.expanding(min_periods=120).median()
    elif kind == "pct": thr = v.rolling(n, min_periods=n//2).quantile(q)
    return v > thr
def gate_lt(col, n=None, abs_=None):
    v = df[col].shift(1)
    if abs_ is not None: return v < abs_
    return v < v.rolling(n, min_periods=n//2).median()

S = {}
for n,lab in [(120,"10y"),(240,"20y")]:
    S[f"CAPE>med{lab}"] = gate_gt("CAPE","med",n)
    S[f"PE>med{lab}"] = gate_gt("PE","med",n)
    S[f"BUFF>med{lab}"] = gate_gt("BUFF","med",n)
S["CAPE>medExp"] = gate_gt("CAPE","exp"); S["BUFF>medExp"] = gate_gt("BUFF","exp")
for q in (0.70,0.80,0.90): S[f"CAPE>p{int(q*100)}_20y"] = gate_gt("CAPE","pct",240,q)
S["BUFF>p80_20y"] = gate_gt("BUFF","pct",240,0.80)
for a in (20,25,30): S[f"CAPE>{a}"] = gate_gt("CAPE",None,abs_=a)
S["ERP<0"] = gate_lt("ERP",abs_=0); S["ERP<med20y"] = gate_lt("ERP",240)
near = df["DD"].shift(1) > -0.10
S["CAPE>p80 & nearHigh"] = S["CAPE>p80_20y"] & near
S["CAPE>25 & nearHigh"] = S["CAPE>25"] & near
S["BUFF>p80 & nearHigh"] = S["BUFF>p80_20y"] & near
SIG = {k: v.fillna(False).values.astype(bool) for k,v in S.items()}
DIP = (df["DD"].shift(1) <= -0.15).fillna(False).values
TR = df["TR"].values; CASHR = df["TB3"].values/100/12; DATES = df.index
COST = 0.0005
def ix(d): return int(DATES.searchsorted(pd.Timestamp(d)))
START, END = ix("1950-01-01"), len(df)-1

def simulate(s, L, gate=None, variant="dca", track=False):
    """Monthly contribution 1/12 for L months from s; value at s+L.
    variant: dca|hold|half|f12|f24. Reserve deploys when gate off or
    dip<=-15%, or lot age hits forced limit."""
    shares, lots = 0.0, []  # lots: [month, amount]
    forced = {"f12":12,"f24":24}.get(variant)
    rets, vals, cashfrac, prev = [], [], [], None
    maxdd, peak = 0.0, 0.0
    for i in range(s, s+L):
        if track and prev:
            cur = shares*TR[i] + sum(a for _,a in lots); rets.append(cur/prev-1)
        g = bool(gate[i]) if gate is not None else False
        deploy = (not g) or DIP[i]
        keep = []
        for m,a in lots:
            if deploy or (forced and i-m >= forced): shares += a*(1-COST)/TR[i]
            else: keep.append([m,a])
        lots = keep
        c = 1/12
        if variant == "dca" or deploy: shares += c*(1-COST)/TR[i]
        elif variant == "half":
            shares += c/2*(1-COST)/TR[i]; lots.append([i, c/2])
        else: lots.append([i, c])
        v = shares*TR[i] + sum(a for _,a in lots)
        if track:
            prev = v; vals.append(v); cashfrac.append(sum(a for _,a in lots)/v if v else 0)
            # drawdown of unit portfolio: use return index
        for lot in lots: lot[1] *= (1+CASHR[i])
    e = s+L
    final = shares*TR[e] + sum(a for _,a in lots)
    if track:
        r = np.array(rets); idx = np.cumprod(1+r)
        maxdd = float(np.min(idx/np.maximum.accumulate(idx)-1)) if len(r) else 0
        return final, r, np.array(vals), np.array(cashfrac), maxdd
    return final

def lump(s, H, gate, forced=None):
    """$1 at s; wait while gate on (dip releases); value at s+H, wait months."""
    cash, i = 1.0, s
    while i < s+H and gate[i] and not DIP[i] and (forced is None or i-s < forced):
        cash *= (1+CASHR[i]); i += 1
    if i >= s+H: return cash, i-s
    return cash*(1-COST)/TR[i]*TR[s+H], i-s

R = {"signals": {}, "predictive": {}, "cohorts_named": {}, "current": {}}
# gate frequency / wait runs 1950-2026
for k,g in SIG.items():
    gg = g[START:END]; runs, cur = [], 0
    for x in gg:
        cur = cur+1 if x else (runs.append(cur) or 0)
    if cur: runs.append(cur)
    runs = [r for r in runs if r]
    R["signals"][k] = {"pct_months_overvalued_1950_2026": round(float(gg.mean()*100),1),
        "gate_episodes": len(runs), "median_episode_m": int(np.median(runs)) if runs else 0,
        "max_episode_m": int(max(runs)) if runs else 0}
# correlations of gates
G = pd.DataFrame({k: v[START:END].astype(float) for k,v in SIG.items()})
R["gate_corr_median_pairwise"] = round(float(G.corr().where(np.triu(np.ones(G.shape[1:],bool),1)).stack().median()),2)

VARIANTS = ["hold","half","f12","f24"]
for L,lab in [(120,"10y"),(240,"20y")]:
    starts = list(range(START, END-L+1))
    dca = {s: simulate(s,L) for s in starts}
    for k,g in SIG.items():
        for v in VARIANTS:
            rel = np.array([simulate(s,L,g,v)/dca[s] for s in starts])
            yrs = np.array([DATES[s].year for s in starts])
            eras = {}
            for lo,hi,el in [(1950,1979,"1950-79"),(1980,1999,"1980-99"),(2000,2026,"2000+")]:
                m = (yrs>=lo)&(yrs<=hi)
                eras[el] = round(float(np.median(rel[m])),3) if m.sum() else None
            R["signals"][k].setdefault("income",{})[f"{v}_{lab}"] = {
                "median_rel_dca": round(float(np.median(rel)),3),
                "pct_beat_dca": round(float((rel>1).mean()*100)),
                "p10": round(float(np.quantile(rel,.1)),3), "p90": round(float(np.quantile(rel,.9)),3),
                "n_cohorts": len(starts), "eras_median_rel": eras}
# lump cash
for H,lab in [(60,"5y"),(120,"10y")]:
    starts = list(range(START, END-H+1))
    base = {s: (1-COST)/TR[s]*TR[s+H] for s in starts}
    for k,g in SIG.items():
        gated = [s for s in starts if g[s] and not DIP[s]]
        for f,fl in [(None,"wait"),(24,"wait24")]:
            out = [lump(s,H,g,f) for s in gated]
            rel = np.array([o[0]/base[s] for o,s in zip(out,gated)]) if gated else np.array([])
            waits = np.array([o[1] for o in out])
            R["signals"][k].setdefault("lump",{})[f"{fl}_{lab}"] = {
                "n_gated_starts": len(gated),
                "median_rel_deploy_now": round(float(np.median(rel)),3) if len(rel) else None,
                "pct_beat_now": round(float((rel>1).mean()*100)) if len(rel) else None,
                "wait_m_median": int(np.median(waits)) if len(waits) else None,
                "wait_m_p90": int(np.quantile(waits,.9)) if len(waits) else None,
                "wait_m_max": int(waits.max()) if len(waits) else None}
# named cohorts: 10y from 1966/2000; 2021 to latest (censored)
for d,lab in [("1966-01-01","1966_10y"),("2000-01-01","2000_10y"),("2021-01-01","2021_to_2026")]:
    s = ix(d); L = min(120, END-s)
    R["cohorts_named"][lab] = {"months": L, "dca_final": round(float(simulate(s,L)),3),
        "rel_dca": {k: {v: round(float(simulate(s,L,g,v)/simulate(s,L)),3) for v in ("hold","half","f24")}
                    for k,g in SIG.items()}}
# full path 1950-2026, drawdown, time in cash, beta/alpha
L = END-START
full = {}
for name, g, v in [("DCA",None,"dca")] + [(f"{k}|{v}",SIG[k],v) for k in
        ["CAPE>p80_20y","CAPE>med20y","BUFF>p80_20y","ERP<0","CAPE>25 & nearHigh"] for v in ("hold","half")]:
    f,r,vals,cf,mdd = simulate(START,L,g,v,track=True); full[name]=(f,r,vals,cf,mdd)
tr_r = TR[START+1:END]/TR[START:END-1]-1
def ba(r, sl=slice(None)):
    x,y = tr_r[sl], r[sl]; b = np.cov(y,x)[0,1]/np.var(x); a=(y.mean()-b*x.mean())*12
    return round(float(b),2), round(float(a*100),2)
oos = slice(ix("2000-01-01")-START-1, None)
R["full_path_1950_2026"] = {k: {"final": round(float(v[0]),2),
    "rel_dca": round(float(v[0]/full['DCA'][0]),3), "maxdd_unit": round(float(v[4]),3),
    "avg_cash_frac": round(float(np.mean(v[3])),3),
    "beta_alpha_pct_full": ba(v[1]), "beta_alpha_pct_2000plus": ba(v[1],oos)} for k,v in full.items()}
# predictive: CAPE absolute buckets + prior-20y percentile quintiles vs fwd 10y
cape = df["CAPE"].shift(1)
rank = cape.rolling(240, min_periods=120).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
fwd = pd.Series([ (TR[i+120]/TR[i])**0.1-1 if i+120 <= END else np.nan for i in range(len(df))], index=df.index)
sel = (DATES >= "1950-01-01")
for lo,hi in [(0,15),(15,20),(20,25),(25,30),(30,99)]:
    m = sel & (cape>=lo)&(cape<hi) & fwd.notna()
    R["predictive"][f"CAPE {lo}-{hi}"] = {"n": int(m.sum()),
        "fwd10y_ann_median_pct": round(float(fwd[m].median()*100),1) if m.sum() else None}
for q in range(5):
    m = sel & (rank>=q/5)&(rank<(q+1)/5 if q<4 else rank<=1) & fwd.notna()
    R["predictive"][f"CAPE pct20y quintile {q+1}"] = {"n": int(m.sum()),
        "fwd10y_ann_median_pct": round(float(fwd[m].median()*100),1) if m.sum() else None}
# current readings
i = END
for col in ["CAPE","PE","BUFF","ERP","DD"]:
    v = df[col].shift(1)
    R["current"][col] = {"value_prior_month": round(float(v.iloc[i]),3) if pd.notna(v.iloc[i]) else None,
        "med10y": round(float(v.rolling(120,min_periods=60).median().iloc[i]),3),
        "med20y": round(float(v.rolling(240,min_periods=120).median().iloc[i]),3),
        "p80_20y": round(float(v.rolling(240,min_periods=120).quantile(.8).iloc[i]),3),
        "exp_med": round(float(v.expanding(min_periods=120).median().iloc[i]),3)}
R["current"]["date"] = str(DATES[i].date())
R["current"]["gates_on_now"] = [k for k,g in SIG.items() if g[i]]
R["trials"] = {"signals": len(SIG), "income_variants": 4, "lump_variants": 2,
  "horizons": 2, "nominal_cells": len(SIG)*(4*2+2*2),
  "note": "gates highly correlated (median pairwise corr in results); effective trials << nominal; nothing fit, round parameters"}
# audit: independent DCA 2000 10y by direct sum; TR check
s = ix("2000-01-01")
audit_dca = sum((1/12)*(1-COST)/TR[s+j]*TR[s+120] for j in range(120))
R["audit"] = {"dca_2000_10y_sim": round(float(simulate(s,120)),6),
              "dca_2000_10y_direct_sum": round(float(audit_dca),6),
              "cape_dec2026_raw": float(df['CAPE'].iloc[-1]),
              "data_span": [str(DATES[0].date()), str(DATES[-1].date())]}
# median trial (deflation): income hold 10y across signals
meds = [R["signals"][k]["income"]["hold_10y"]["median_rel_dca"] for k in SIG]
R["median_signal_hold10y_rel"] = round(float(np.median(meds)),3)
json.dump(R, open(os.path.join(HERE,"results.json"),"w"), indent=1, default=str)

print(f"signals={len(SIG)} nominal cells={R['trials']['nominal_cells']} gate corr median={R['gate_corr_median_pairwise']}")
print(f"{'signal':22} {'%over':>5} {'maxEp':>5} | income10y hold/half/f12/f24 (med rel, %beat) | lump10y wait med/beat/waitM | 2000cohort hold")
for k in SIG:
    a=R["signals"][k]; inc=a["income"]; lu=a["lump"]["wait_10y"]
    f=lambda v: f"{inc[v+'_10y']['median_rel_dca']:.3f}/{inc[v+'_10y']['pct_beat_dca']:.0f}%"
    print(f"{k:22} {a['pct_months_overvalued_1950_2026']:5} {a['max_episode_m']:5} | {f('hold')} {f('half')} {f('f12')} {f('f24')} | {lu['median_rel_deploy_now']}/{lu['pct_beat_now']}%/{lu['wait_m_median']}m(p90 {lu['wait_m_p90']},max {lu['wait_m_max']}) | {R['cohorts_named']['2000_10y']['rel_dca'][k]['hold']}")
print("\n20y income hold/half, eras(10y hold):")
for k in SIG:
    inc=R["signals"][k]["income"]
    print(k, inc["hold_20y"]["median_rel_dca"], inc["hold_20y"]["pct_beat_dca"], inc["half_20y"]["median_rel_dca"], inc["hold_10y"]["eras_median_rel"])
print("\npredictive", json.dumps(R["predictive"],indent=0))
print("\nfull", json.dumps(R["full_path_1950_2026"],indent=0))
print("\nnamed DCA", {k:(v['months'],v['dca_final']) for k,v in R['cohorts_named'].items()})
for lab in R['cohorts_named']:
    print(lab, {k:R['cohorts_named'][lab]['rel_dca'][k] for k in ["CAPE>p80_20y","CAPE>25","BUFF>p80_20y","ERP<0","CAPE>med20y"]})
print("\ncurrent", json.dumps(R["current"],indent=0)); print("audit", R["audit"], "median signal", R["median_signal_hold10y_rel"])

# chart
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(3,1,figsize=(13,11), sharex=True)
x = DATES[START:END]
ax[0].plot(x, df["CAPE"].values[START:END], label="CAPE (Shiller)")
ax[0].plot(x, df["CAPE"].shift(1).rolling(240,min_periods=120).median().values[START:END], label="rolling 20y median (prior only)")
ax[0].plot(x, df["CAPE"].shift(1).rolling(240,min_periods=120).quantile(.8).values[START:END], label="rolling 20y p80")
g = SIG["CAPE>p80_20y"][START:END]
ax[0].fill_between(x, 0, 50, where=g, color="red", alpha=.12, label="gate ON: CAPE>p80")
ax[0].set_ylim(0,50); ax[0].legend(fontsize=8,ncol=2); ax[0].set_title("Valuation gates 1950-2026 — CAPE stays 'overvalued' for years")
ax[1].plot(x, df["BUFF"].values[START:END]*100, label="Buffett: nonfin. equities/GDP % (Z.1, publication-lagged)")
ax[1].plot(x, df["BUFF"].shift(1).rolling(240,min_periods=120).median().values[START:END]*100, label="rolling 20y median")
ax[1].axhline(100,color="gray",ls="--",lw=1); ax[1].legend(fontsize=8)
for name in ["DCA","CAPE>p80_20y|hold","CAPE>p80_20y|half","BUFF>p80_20y|hold","CAPE>25 & nearHigh|half"]:
    v=full[name]; ax[2].plot(x, v[2], label=f"{name} final {v[0]:.0f} (rel DCA {v[0]/full['DCA'][0]:.2f}, maxDD {v[4]*100:.0f}%)")
ax[2].set_yscale("log"); ax[2].legend(fontsize=8)
ax[2].set_title("Continuous income: 1 unit/yr monthly, 1950-2026 (same contributions; log scale)")
b,a = R["full_path_1950_2026"]["CAPE>p80_20y|half"]["beta_alpha_pct_full"]
b2,a2 = R["full_path_1950_2026"]["CAPE>p80_20y|half"]["beta_alpha_pct_2000plus"]
fig.text(.01,.005,f"CAPE>p80 half vs S&P TR: beta {b} alpha {a}%/yr full; beta {b2} alpha {a2}%/yr 2000+ (rf=0). Benchmark DCA = buy-and-hold S&P total return on each contribution. Shiller monthly avg prices; costs 5bps; cash=TB3.",fontsize=8)
plt.tight_layout(rect=[0,.02,1,1]); plt.savefig(os.path.join(HERE,"img/chart.webp"), dpi=130)
print("chart saved")
