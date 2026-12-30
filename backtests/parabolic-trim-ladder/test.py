#!/usr/bin/env python3
"""Parabolic-run trim ladder — the EXACT variant proposed live 2026-12-19, tested
against the standing ban. Ledger H-107 (this suite); neighbours H-045/H-050
(sell-rules: trim ladders into strength from a -30% close, +37/41/44% rungs,
TESTED FAIL) and H-092 (decided exit sells now, TESTED FAIL). Those are
NEIGHBOURS, not proof of this variant: sell-rules conditioned on a deep
drawdown and sold thirds at modest recovery rungs; this rule conditions on
cost, sells quarters at +50%/+100% during a parabolic run, and adds a
trailing-stop leg. Question: does the parabolic shape differ, or does it
re-confirm the ban?

DESIGN DECLARED 2026-12-19 BEFORE RUNNING (no parameter tuned on results):
Universe (8 names, chosen BECAUSE they had parabolic runs — selection bias
stated, flatters ladders since rungs only fire in winners): COIN, MSTR, HOOD,
MARA, TSLA, PLTR, NVDA, SMCI. Benchmark VOO (S&P 500); BIL not used, cash
sensitivity instead. Daily adjusted closes, yfinance, from 2009-01-01.
Episodes: ALL monthly entry starts per name (first trading-day close of each
calendar month, from the name's first available month) — no cherry-picked
tops or entries. Horizon 756 trading days; PRIMARY sample = entries with a
complete 756d window (recent entries without one are counted and excluded,
no censored mixing). $1 per episode, normalized units only.
Subsets: (a) ALL entries (unconditional — rule mostly dormant), (b) PARABOLIC
entries reaching >=2x cost on a close within the horizon (conditioned on the
future run having happened — this is the live question's shape, and the
conditioning is hindsight; labelled as such everywhere).
Arms, exact mechanics:
  HOLD    buy-and-hold the name to horizon.
  LADDER  sell 25% of ORIGINAL shares at 1.50x cost on first close >=1.50x
          (limit fill at rung price); sell another 25% of original at 2.00x
          on first close >=2.00x; trailing leg armed once a close >=2.00x:
          on the last trading day of each ISO week thereafter, if that close
          <= 0.80 x trailing closing high (max close from entry through that
          day), sell 1/3 of REMAINING shares at that close, ONCE only;
          remainder held to horizon. Proceeds to VOO same close.
  LADDER_CASH  same, proceeds held as cash (0%) — sensitivity.
  TRAIL   no rungs; same armed trailing leg only (sell 1/3 of remainder once).
  VOO     $1 in VOO from entry close to horizon.
Costs 5bps per leg (entry 5bps all arms; each sale 5bps + VOO buy 5bps).
10bps/leg sensitivity for LADDER. Taxes ignored (favours ladder).
IS = entry <2022-01-01 with 756d window purged at the boundary (window must
end <2022-01-01); OOS = entry >=2022-01-01, headline. OOS sub-periods by
entry year. Benchmarks: HOLD (buy-and-hold), VOO, and same-asset random-day
entry (all daily starts, same horizon, HOLD terminal median).
Metrics per arm/subset/period: n, median/mean/p10 terminal per $1, median
peak-capture (terminal-1)/(peak_hold-1) and median give-back (peak_hold -
terminal) on parabolic subset, rung/trailing fire rates, paired bootstrap
P(LADDER beats HOLD) on median and mean paired diff (4000 resamples; episodes
overlap heavily so P is an upper bound) + entry-month cluster bootstrap.
Beta/alpha vs VOO: OLS of episode terminal excess (arm-1) on VOO terminal
excess (VOO-1), rf=0, alpha per 756d; full + OOS, parabolic subset.
Verdict (house): PASS needs OOS P>=0.95 AND OOS median > benchmark (HOLD is
the relevant benchmark for a trim rule; also reported vs VOO/random) AND
OOS n>=20; FAIL if P<=0.50 or OOS median < HOLD median; else INCONCLUSIVE.
OOS n<20 => INCONCLUSIVE by rule. Trials: 1 exact rule, no tuning; arms x
subsets x periods all reported, no winner selected (5 arms x 2 subsets).
Caveats mandatory in readme: hindsight name selection, survivorship (all 8
alive), parabolic subset conditions on the future, overlapping monthly
entries (effective n << n), one macro era OOS, close-based fills.
Audit: headline OOS parabolic medians recomputed by an independent brute-force
path at the end; assert match.
"""
import json, os
import numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["COIN", "MSTR", "HOOD", "MARA", "TSLA", "PLTR", "NVDA", "SMCI"]
H = 756; COST = 0.0005; SPLIT = pd.Timestamp("2022-01-01")
CACHE = "/tmp/parabolic_trim_px.pkl"
if os.path.exists(CACHE):
    px = pd.read_pickle(CACHE)
else:
    def load(t):
        d = yf.download(t, start="2009-01-01", auto_adjust=True, progress=False)["Close"]
        if hasattr(d, "columns"): d = d.iloc[:, 0]
        return d.dropna()
    px = pd.DataFrame({t: load(t) for t in NAMES + ["VOO"]})
    px = px.dropna(subset=["VOO"]); px.to_pickle(CACHE)
dates = px.index; voo = px["VOO"].values
print("data", dates[0].date(), dates[-1].date(), len(dates), {t: str(px[t].dropna().index[0].date()) for t in NAMES})

def run_episode(p, v, i0, arm, cost=COST):
    """p,v: full arrays aligned to dates; entry index i0. Returns terminal, path."""
    p0 = p[i0]; sh = (1 - cost) / p0; sh0 = sh; vsh = 0.0; cash = 0.0
    if arm == "VOO":
        vsh = (1 - cost) / v[i0]; sh = 0.0
    rung1 = rung2 = trail_done = False; armed = False; th = p0
    fired = {"r1": False, "r2": False, "trail": False}
    path = np.empty(H + 1)
    for k in range(H + 1):
        i = i0 + k; c = p[i]
        if k > 0 and arm in ("LADDER", "LADDER_CASH", "TRAIL"):
            def sell(nsh, price):
                nonlocal sh, vsh, cash
                amt = nsh * price * (1 - cost); sh -= nsh
                if arm == "LADDER_CASH": cash += amt
                else: vsh += amt * (1 - cost) / v[i]
            if arm in ("LADDER", "LADDER_CASH"):
                if not rung1 and c >= 1.5 * p0:
                    sell(0.25 * sh0, 1.5 * p0); rung1 = fired["r1"] = True
                if not rung2 and c >= 2.0 * p0:
                    sell(0.25 * sh0, 2.0 * p0); rung2 = fired["r2"] = True
            if c >= 2.0 * p0: armed = True
            th = max(th, c)
            # weekly check: last trading day of ISO week = next day is new week (or horizon end excluded)
            is_week_end = (i + 1 < len(dates)) and (dates[i + 1].isocalendar()[1] != dates[i].isocalendar()[1]
                                                    or dates[i + 1].year != dates[i].year)
            if armed and not trail_done and is_week_end and c <= 0.80 * th:
                sell(sh / 3.0, c); trail_done = fired["trail"] = True
        path[k] = sh * c + vsh * v[i] + cash
    return path[-1], path, fired

ARMS = ["HOLD", "LADDER", "LADDER_CASH", "TRAIL", "VOO"]
eps = []; excluded_recent = 0
for t in NAMES:
    s = px[t].dropna()
    idx = [dates.get_loc(d) for d in s.index]
    p = np.full(len(dates), np.nan); p[idx] = s.values
    months = {}
    for d in s.index: months.setdefault((d.year, d.month), d)
    for (y, m), d in sorted(months.items()):
        i0 = dates.get_loc(d)
        if i0 + H >= len(dates) or np.isnan(p[i0:i0 + H + 1]).any():
            excluded_recent += 1; continue
        seg = p[i0:i0 + H + 1]; peak = seg.max() / p[i0]
        rec = {"ticker": t, "entry": str(d.date()), "i0": int(i0), "peak": float(peak),
               "parabolic": bool(peak >= 2.0),
               "period": "OOS" if d >= SPLIT else ("IS" if dates[i0 + H] < SPLIT else "PURGE")}
        for arm in ARMS:
            term, path, fired = run_episode(p, voo, i0, arm)
            rec[arm] = float(term)
            if arm in ("LADDER", "TRAIL"): rec[arm + "_fired"] = fired
            if arm in ("HOLD", "LADDER", "VOO"): rec[arm + "_path"] = path
        rec["LADDER_10bp"] = float(run_episode(p, voo, i0, "LADDER", cost=0.001)[0])
        eps.append(rec)
print("episodes", len(eps), "excluded_no_full_756d", excluded_recent,
      "parabolic", sum(e["parabolic"] for e in eps))

# random-day benchmark: all daily starts, HOLD terminal, per period pooled
rand = {"IS": [], "OOS": [], "full": []}
for t in NAMES:
    s = px[t].dropna(); p = s.values; ds = s.index
    for j in range(len(p) - H):
        term = (1 - COST) * p[j + H] / p[j]
        rand["full"].append(term)
        if ds[j] >= SPLIT: rand["OOS"].append(term)
        elif ds[j + H] < SPLIT: rand["IS"].append(term)
rand_med = {k: float(np.median(v)) for k, v in rand.items()}
rand_n = {k: len(v) for k, v in rand.items()}

rng = np.random.default_rng(20261219)
def boot_p(diff, clusters=None, B=4000):
    diff = np.asarray(diff, float); n = len(diff)
    if clusters is None:
        idx = rng.integers(0, n, size=(B, n)); samp = diff[idx]
    else:
        uniq = np.unique(clusters); by = {u: diff[clusters == u] for u in uniq}
        samp = []
        for _ in range(B):
            pick = rng.choice(uniq, size=len(uniq), replace=True)
            samp.append(np.concatenate([by[u] for u in pick]))
        meds = np.array([np.median(s) for s in samp]); means = np.array([s.mean() for s in samp])
        return float((meds > 0).mean()), float((means > 0).mean())
    return float((np.median(samp, axis=1) > 0).mean()), float((samp.mean(axis=1) > 0).mean())

def stats(rows, arm):
    x = np.array([r[arm] for r in rows])
    return {"n": len(rows), "med": round(float(np.median(x)), 4), "mean": round(float(x.mean()), 4),
            "p10": round(float(np.percentile(x, 10)), 4), "p90": round(float(np.percentile(x, 90)), 4)}

res = {"data_end": str(dates[-1].date()), "excluded_recent": excluded_recent,
       "random_day_hold_med": {k: round(v, 4) for k, v in rand_med.items()}, "random_day_n": rand_n,
       "cells": {}}
for subset in ("all", "parabolic"):
    for period in ("IS", "OOS", "full"):
        rows = [e for e in eps if (subset == "all" or e["parabolic"])
                and (period == "full" or e["period"] == period)]
        if not rows: continue
        cell = {"n": len(rows), "by_ticker": {t: sum(r["ticker"] == t for r in rows) for t in NAMES}}
        for arm in ARMS + ["LADDER_10bp"]: cell[arm] = stats(rows, arm)
        for arm in ("LADDER", "TRAIL"):
            diff = [r[arm] - r["HOLD"] for r in rows]
            pm, pmean = boot_p(diff)
            cl = np.array([r["entry"][:7] for r in rows])
            cm, cmean = boot_p(diff, clusters=cl)
            cell[arm + "_vs_HOLD"] = {"paired_med": round(float(np.median(diff)), 4),
                "paired_mean": round(float(np.mean(diff)), 4),
                "beats_hold_frac": round(float(np.mean(np.array(diff) > 0)), 4),
                "ties_frac": round(float(np.mean(np.abs(diff) < 1e-9)), 4),
                "P_med": round(pm, 4), "P_mean": round(pmean, 4),
                "P_med_cluster_month": round(cm, 4), "P_mean_cluster_month": round(cmean, 4)}
        if subset == "parabolic":
            for arm in ("HOLD", "LADDER", "TRAIL"):
                cap = [(r[arm] - 1) / (r["peak"] - 1) for r in rows]
                gb = [r["peak"] - r[arm] for r in rows]
                cell[arm + "_peak"] = {"capture_med": round(float(np.median(cap)), 4),
                                       "giveback_med": round(float(np.median(gb)), 4),
                                       "peak_med": round(float(np.median([r["peak"] for r in rows])), 4)}
            cell["fire_rates"] = {k: round(float(np.mean([r["LADDER_fired"][k] for r in rows])), 4)
                                  for k in ("r1", "r2", "trail")}
            cell["trail_fire_rate"] = round(float(np.mean([r["TRAIL_fired"]["trail"] for r in rows])), 4)
        # beta/alpha vs VOO (episode terminal excess, rf=0)
        xv = np.array([r["VOO"] - 1 for r in rows])
        for arm in ("HOLD", "LADDER", "TRAIL"):
            y = np.array([r[arm] - 1 for r in rows])
            beta = float(np.cov(y, xv, ddof=0)[0, 1] / np.var(xv)) if np.var(xv) > 0 else float("nan")
            cell[arm + "_beta_alpha"] = {"beta": round(beta, 3),
                                         "alpha_per_756d": round(float(y.mean() - beta * xv.mean()), 4)}
        res["cells"][f"{subset}_{period}"] = cell
        print(f"\n== {subset} {period} n={len(rows)} by_ticker={cell['by_ticker']}")
        for arm in ARMS:
            extra = ""
            if arm in ("LADDER", "TRAIL"):
                d = cell[arm + "_vs_HOLD"]
                extra = f" paired_med {d['paired_med']:+.3f} mean {d['paired_mean']:+.3f} beats {d['beats_hold_frac']:.1%} P_med {d['P_med']:.3f} P_mean {d['P_mean']:.3f} Pcl_med {d['P_med_cluster_month']:.3f}"
            print(f"  {arm:12s} med {cell[arm]['med']:.3f} mean {cell[arm]['mean']:.3f} p10 {cell[arm]['p10']:.3f}{extra}")
        if subset == "parabolic":
            print("  fire", cell["fire_rates"], "trail_only_fire", cell["trail_fire_rate"],
                  "peak_med", cell["HOLD_peak"]["peak_med"],
                  "capture HOLD/LADDER/TRAIL", [cell[a + "_peak"]["capture_med"] for a in ("HOLD", "LADDER", "TRAIL")],
                  "giveback", [cell[a + "_peak"]["giveback_med"] for a in ("HOLD", "LADDER", "TRAIL")])
        print("  beta/alpha", {a: cell[a + "_beta_alpha"] for a in ("HOLD", "LADDER", "TRAIL")},
              "random_day_hold_med", res["random_day_hold_med"].get(period))

# OOS sub-periods by entry year (parabolic + all)
for subset in ("all", "parabolic"):
    for yr in (2022, 2023):
        rows = [e for e in eps if e["period"] == "OOS" and e["entry"].startswith(str(yr))
                and (subset == "all" or e["parabolic"])]
        if rows:
            res["cells"][f"{subset}_OOS_{yr}"] = {"n": len(rows),
                **{a: stats(rows, a) for a in ("HOLD", "LADDER", "TRAIL", "VOO")}}
            print(f"sub {subset} OOS {yr} n={len(rows)}",
                  {a: res['cells'][f'{subset}_OOS_{yr}'][a]['med'] for a in ('HOLD', 'LADDER', 'TRAIL', 'VOO')})

# ---- independent audit: brute-force recomputation, separate code path ----
def audit_terminal(ticker, entry_date, arm):
    s = px[ticker].dropna(); v = px["VOO"]
    i0 = dates.get_loc(pd.Timestamp(entry_date)); p0 = px[ticker].iloc[i0]
    shares = 0.9995 / p0; orig = shares; vshares = 0.0; done = set(); high = p0; armed = False
    for k in range(1, H + 1):
        i = i0 + k; c = px[ticker].iloc[i]
        if arm == "LADDER":
            if "r1" not in done and c >= 1.5 * p0:
                vshares += 0.25 * orig * 1.5 * p0 * 0.9995 * 0.9995 / v.iloc[i]; shares -= 0.25 * orig; done.add("r1")
            if "r2" not in done and c >= 2.0 * p0:
                vshares += 0.25 * orig * 2.0 * p0 * 0.9995 * 0.9995 / v.iloc[i]; shares -= 0.25 * orig; done.add("r2")
        if c >= 2.0 * p0: armed = True
        high = max(high, c)
        wk_end = i + 1 < len(dates) and dates[i + 1].isocalendar()[:2] != dates[i].isocalendar()[:2]
        if arm in ("LADDER", "TRAIL") and armed and "tr" not in done and wk_end and c <= 0.8 * high:
            n = shares / 3; vshares += n * c * 0.9995 * 0.9995 / v.iloc[i]; shares -= n; done.add("tr")
    i = i0 + H
    return shares * px[ticker].iloc[i] + vshares * v.iloc[i]

audit = {}
for subset, filt in (("parabolic_OOS", lambda e: e["parabolic"] and e["period"] == "OOS"),
                     ("all_OOS", lambda e: e["period"] == "OOS")):
    rows = [e for e in eps if filt(e)]
    for arm in ("HOLD", "LADDER", "TRAIL"):
        if arm == "HOLD":
            vals = [0.9995 * px[e["ticker"]].iloc[e["i0"] + H] / px[e["ticker"]].iloc[e["i0"]] for e in rows]
        else:
            vals = [audit_terminal(e["ticker"], e["entry"], arm) for e in rows]
        med = float(np.median(vals)); ref = res["cells"][subset][arm]["med"]
        audit[f"{subset}_{arm}_med"] = {"audit": round(med, 4), "reported": ref, "match": abs(round(med, 4) - ref) < 5e-5}
        assert audit[f"{subset}_{arm}_med"]["match"], (subset, arm, med, ref)
res["audit"] = audit; print("\nAUDIT", audit)

# ---- chart: event-time median paths, parabolic OOS + full; alpha/beta annotated ----
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
for ax, period in zip(axes, ("full", "OOS")):
    rows = [e for e in eps if e["parabolic"] and (period == "full" or e["period"] == period)]
    x = np.arange(H + 1)
    for arm, col in (("HOLD", "#888888"), ("LADDER", "#c0392b"), ("VOO", "#2471a3")):
        med_path = np.median(np.array([r[arm + "_path"] for r in rows]), axis=0)
        ax.plot(x, med_path, label=f"{arm} (med term {np.median([r[arm] for r in rows]):.2f})", color=col, lw=1.8)
    c = res["cells"][f"parabolic_{period}"]
    ax.set_title(f"Parabolic (>=2x), {period} n={len(rows)}\n"
                 f"LADDER b={c['LADDER_beta_alpha']['beta']} a={c['LADDER_beta_alpha']['alpha_per_756d']:+.2f}/756d | "
                 f"HOLD b={c['HOLD_beta_alpha']['beta']} a={c['HOLD_beta_alpha']['alpha_per_756d']:+.2f} (vs VOO, rf=0)", fontsize=9)
    ax.set_xlabel("trading days since monthly entry"); ax.grid(alpha=.3); ax.legend(fontsize=8)
axes[0].set_ylabel("median value per $1 (event time)")
fig.suptitle("Parabolic trim ladder (+50% sell 1/4, +100% sell 1/4, -20% weekly trailing sell 1/3 of rest)\n"
             "vs buy-and-hold vs S&P 500 (VOO) — 8 hindsight parabolic names, monthly entries, 756d", fontsize=10)
fig.tight_layout(); os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
fig.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=150)
with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(res, f, indent=1)
print("wrote results.json + img/chart.webp")
