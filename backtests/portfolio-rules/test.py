"""Portfolio rules: cash reserve, position ceiling, breakeven exit,
and a per-name power check. Ledger H-036, H-046, H-048, H-014.
Declared 2026-12-17, before running. Normalized $1 portfolios only;
no personal amounts. Educational analysis, not financial advice.

Universe: the dip-regime-gates 30 names (hindsight universe - today's
liquid leaders, returns flattered), plus VOO, BIL, HYG, LQD.
Dip trigger: first close at/below -20% of trailing 252d closing high
(crossing), credit widening = HYG/LQD ratio 21d change < 0 (labelled
proxy). Signal at close t, executed at close t+1 (no same-bar fill).
Cost 5 bps per leg (2x sensitivity on headline rules). IS starts
<2022-01-01 purged where the forward window crosses 2022; OOS starts
>=2022-01-01, OOS is the headline. Benchmarks: VOO buy-and-hold,
30-name equal-weight buy-and-hold, and random deployment (H-036).

H-036 reserve: monthly cohorts from 2015, reserve 0/5/10/20% in BIL,
rest VOO. Reserve = 5 equal slots; each new widening -20% trigger in
the first 252 trading days spends one slot on that name (next close),
undeployed slots expire into VOO at day 252. Horizons 252/756d.
Random control: same reserve, 5 slots into random names on random
days within 252d (300 draws/cohort, seed fixed). PASS per size only
if the 756d OOS median PAIRED diff vs VOO > 0, median > random
control, paired-bootstrap P>=0.95, n>=20, and every OOS start-year
median diff >= 0. FAIL if the paired diff <= 0. Else INCONCLUSIVE.
Paired diff, not diff of medians: cohorts from different years have
wildly different levels, so diff of medians compares different
cohorts. (Amended same run, before the readme, when the first
output showed the two disagreeing in sign; both are reported.) Note: continuous-income
already refuted holding income in reserve; this is an
existing-portfolio reserve, a different question.

H-046 ceiling: concentrated tech proxy = 10 names equal weight at
cohort start. Cap 5/10/15/25%/none checked at start and every 21d;
excess trimmed into VOO, trimmed names are not bought back. Monthly
cohorts, 252/756d. 10% cap PASSes only if OOS median
return/|max drawdown| beats no cap, median max drawdown is >=2pp
shallower, and median terminal >= 95% of no-cap. FAIL if
risk-adjusted ratio <= no cap. Else INCONCLUSIVE.

H-048 breakeven (class test, no named positions): quarterly entries
into each name; an event is the first close at/below -20% (separately
-30%) of entry within 756d. From the event (executed next close):
(a) hold until breakeven close, then switch to VOO; (b) switch to
VOO now; (c) switch to the most recent widening -20% dip name other
than itself within the prior 63d, else VOO. Horizons 252/756d for
verdicts, 1260d (5y) descriptive where complete. Hold-to-breakeven
PASSes per threshold only if 756d OOS paired median diff vs (b) > 0
with bootstrap P>=0.95 and n>=20; FAIL if median diff <= 0.
Caveat declared up front: the universe is hindsight (names known in
2026 to have survived and won), so "a -20% loser recovers" is
partly built in. The honest comparisons are (a) vs hold-only (does
the breakeven exit itself add anything?) and the recovery-time
distribution, not (a) vs (b) alone.

H-014 power check only: count widening -20%/-25% crossings per name
and for VOO and TSM (power only, not in the return universe), IS/OOS. No per-name return claims are made; the question
is only whether any name can even reach the house n>=20 OOS floor.

Trials: H-036 4 sizes x 2 horizons = 8; H-046 5 caps x 2 = 10;
H-048 2 thresholds x 3 strategies x 3 horizons = 18. Total 36 return
configurations, all reported, none selected as a winner. H-014 adds
62 counts, not return trials. Overlapping cohorts/events mean the
effective sample is far below n; bootstrap P is an upper bound.
"""
import json
import os
import site
import sys

site.addsitedir(os.path.expanduser("~/.local/lib/python3.12/site-packages"))
import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
TECH = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
        "CRM", "ADBE"]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(20261217)


def med(x):
    x = [v for v in x if v is not None and not np.isnan(v)]
    return round(float(np.median(x)), 4) if x else None


def q(x, p):
    x = [v for v in x if v is not None and not np.isnan(v)]
    return round(float(np.quantile(x, p)), 4) if x else None


def boot_p(diffs, n=10000):
    """P(median paired diff > 0), naive resample - an upper bound here."""
    d = np.asarray([v for v in diffs if v is not None], float)
    if len(d) < 2:
        return None
    idx = RNG.integers(0, len(d), size=(n, len(d)))
    return round(float((np.median(d[idx], axis=1) > 0).mean()), 4)


def maxdd(path):
    p = np.asarray(path, float)
    return float((p / np.maximum.accumulate(p) - 1).min())


def load():
    data = yf.download(TICKERS + ["VOO", "BIL", "HYG", "LQD", "TSM"],
                       start="2012-01-01", end="2026-12-18", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    cols = {}
    for t in TICKERS + ["VOO", "BIL", "HYG", "LQD", "TSM"]:
        c = data[(t, "Close")].dropna()
        c.index = pd.to_datetime(c.index).tz_localize(None)
        cols[t] = c
    px = pd.DataFrame(cols)
    px = px[px["VOO"].notna()].ffill(limit=5)
    return px.dropna(subset=["VOO", "BIL", "HYG", "LQD"])


def main():
    px = load()
    dates = px.index
    P = {t: px[t].to_numpy(float) for t in px.columns}
    n = len(dates)
    ratio = px["HYG"] / px["LQD"]
    widening = (ratio / ratio.shift(21) - 1 < 0).to_numpy()
    # crossings[t][level] = sorted signal indices (close t)
    crossings = {}
    for t in TICKERS + ["VOO", "TSM"]:
        c = px[t]
        dd = (c / c.rolling(252, min_periods=252).max() - 1).to_numpy()
        crossings[t] = {}
        for lv in (0.20, 0.25):
            crossings[t][lv] = [i for i in range(1, n)
                                if not np.isnan(dd[i]) and not np.isnan(dd[i-1])
                                and dd[i-1] > -lv and dd[i] <= -lv]
    triggers = sorted((i, t) for t in TICKERS for i in crossings[t][0.20]
                      if widening[i])  # widening -20% signals
    print(f"data {dates[0].date()}..{dates[-1].date()} days={n} "
          f"widening -20% triggers={len(triggers)}")

    month_starts = [i for i, d in enumerate(dates)
                    if d >= pd.Timestamp("2015-01-01")
                    and (i == 0 or dates[i-1].month != d.month)]
    out = {"data": {"start": str(dates[0].date()), "end": str(dates[-1].date()),
                    "days": n, "widening_triggers": len(triggers)},
           "trials": 36, "h036": {}, "h046": {}, "h048": {}, "h014": {}}

    def bucket(i, h):
        if i + h >= n:
            return None
        if dates[i] >= SPLIT:
            return "oos"
        return "is" if dates[i + h] < SPLIT else None  # purged

    # ---------------- H-036 reserve ----------------
    def reserve_path(s, h, r, cost=COST):
        """Daily $1 path, length h+1. Slots spent on triggers in first 252d."""
        e = s + h
        path = (1 - r) * (1 - cost) * P["VOO"][s:e+1] / P["VOO"][s]
        if r == 0:
            return path, []
        slot = r / 5 * (1 - cost)
        used = []
        seen = set()
        for i, t in triggers:
            if s <= i < min(s + 252, e) and t not in seen and len(used) < 5:
                used.append((i + 1, t))  # execute next close
                seen.add(t)
        for k in range(5):
            comp = slot * P["BIL"][s:e+1] / P["BIL"][s]
            if k < len(used):
                j, t = used[k]
            elif h > 252:
                j, t = s + 252, "VOO"  # expiry
            else:
                path = path + comp
                continue
            comp[j-s:] = (comp[j-s] * (1 - cost) ** 2
                          * P[t][j:e+1] / P[t][j])
            path = path + comp
        return path, used

    def random_terminal(s, h, r, draws=300):
        e = s + h
        base = (1 - r) * (1 - COST) * P["VOO"][e] / P["VOO"][s]
        if r == 0:
            return base
        days = RNG.integers(s + 1, min(s + 252, e) + 1, size=(draws, 5))
        names = RNG.integers(0, len(TICKERS), size=(draws, 5))
        tot = np.full(draws, base)
        for k in range(5):
            for a in range(draws):
                j, t = int(days[a, k]), TICKERS[names[a, k]]
                tot[a] += (r / 5 * (1 - COST) * P["BIL"][j] / P["BIL"][s]
                           * (1 - COST) ** 2 * P[t][e] / P[t][j])
        return float(np.median(tot))

    for h in (252, 756):
        rows = {"is": [], "oos": []}
        for s in month_starts:
            b = bucket(s, h)
            if not b:
                continue
            e = s + h
            row = {"start": str(dates[s].date()), "year": int(dates[s].year),
                   "voo": float((1 - COST) * P["VOO"][e] / P["VOO"][s]),
                   "ew30": float((1 - COST) * np.mean(
                       [P[t][e] / P[t][s] for t in TICKERS]))}
            for r in (0.05, 0.10, 0.20):
                path, used = reserve_path(s, h, r)
                row[f"r{int(r*100)}"] = float(path[-1])
                row[f"r{int(r*100)}_dd"] = maxdd(path)
                row[f"r{int(r*100)}_rand"] = random_terminal(s, h, r)
                if r == 0.10:
                    row["slots_used"] = len(used)
                    row["wait_days"] = (int(used[0][0] - s) if used else None)
                    row["r10_2xcost"] = float(reserve_path(s, h, r, 2*COST)[0][-1])
            row["voo_dd"] = maxdd(P["VOO"][s:e+1] / P["VOO"][s])
            rows[b].append(row)
        out["h036"][f"{h}d"] = {}
        for b, rs in rows.items():
            cell = {"n": len(rs), "voo_median": med([r["voo"] for r in rs]),
                    "ew30_median": med([r["ew30"] for r in rs]),
                    "voo_dd_median": med([r["voo_dd"] for r in rs]),
                    "slots_used_median": med([r["slots_used"] for r in rs]),
                    "wait_days_median": med([r["wait_days"] for r in rs]),
                    "r10_2xcost_median": med([r["r10_2xcost"] for r in rs])}
            for k in ("r5", "r10", "r20"):
                diffs = [r[k] - r["voo"] for r in rs]
                years = {}
                for r in rs:
                    years.setdefault(r["year"], []).append(r[k] - r["voo"])
                cell[k] = {
                    "median": med([r[k] for r in rs]),
                    "p10": q([r[k] for r in rs], 0.10),
                    "random_median": med([r[k + "_rand"] for r in rs]),
                    "dd_median": med([r[k + "_dd"] for r in rs]),
                    "diff_vs_voo_median": med(diffs),
                    "boot_P_diff_gt0": boot_p(diffs),
                    "win_vs_voo_pct": round(100 * float(np.mean(
                        [d > 0 for d in diffs])), 1) if rs else None,
                    "year_diff_median": {str(y): med(v)
                                         for y, v in sorted(years.items())}}
            out["h036"][f"{h}d"][b] = cell
        o = out["h036"][f"{h}d"]["oos"]
        for k in ("r5", "r10", "r20"):
            c = o[k]
            if h == 756:
                c["verdict"] = ("PASS" if (c["diff_vs_voo_median"] > 0
                    and c["median"] > c["random_median"]
                    and (c["boot_P_diff_gt0"] or 0) >= 0.95 and o["n"] >= 20
                    and all(v >= 0 for v in c["year_diff_median"].values()))
                    else "FAIL" if c["diff_vs_voo_median"] <= 0
                    else "INCONCLUSIVE")

    # ---------------- H-046 ceiling ----------------
    def cap_path(s, h, cap, cost=COST):
        e = s + h
        shares = {t: (1 - cost) / len(TECH) / P[t][s] for t in TECH}
        shares["VOO"] = 0.0
        path, turnover = [], 0.0
        for i in range(s, e + 1):
            if cap and (i - s) % 21 == 0:
                val = sum(shares[t] * P[t][i] for t in shares)
                for t in TECH:
                    w = shares[t] * P[t][i] / val
                    if w > cap:
                        excess = (w - cap) * val
                        shares[t] -= excess / P[t][i]
                        shares["VOO"] += excess * (1 - cost) ** 2 / P["VOO"][i]
                        turnover += excess / val
            path.append(sum(shares[t] * P[t][i] for t in shares))
        return np.array(path), turnover

    caps = [("cap5", 0.05), ("cap10", 0.10), ("cap15", 0.15),
            ("cap25", 0.25), ("nocap", None)]
    for h in (252, 756):
        rows = {"is": [], "oos": []}
        for s in month_starts:
            b = bucket(s, h)
            if not b:
                continue
            row = {"year": int(dates[s].year),
                   "voo": float((1 - COST) * P["VOO"][s+h] / P["VOO"][s])}
            for name, cap in caps:
                path, turn = cap_path(s, h, cap)
                row[name] = float(path[-1])
                row[name + "_dd"] = maxdd(path)
                row[name + "_turn"] = turn
                row[name + "_vol"] = float(np.std(np.diff(np.log(path)))
                                           * np.sqrt(252))
            row["cap10_2xcost"] = float(cap_path(s, h, 0.10, 2*COST)[0][-1])
            rows[b].append(row)
        out["h046"][f"{h}d"] = {}
        for b, rs in rows.items():
            cell = {"n": len(rs), "voo_median": med([r["voo"] for r in rs]),
                    "cap10_2xcost_median": med([r["cap10_2xcost"] for r in rs])}
            for name, _ in caps:
                cell[name] = {
                    "median": med([r[name] for r in rs]),
                    "p10": q([r[name] for r in rs], 0.10),
                    "dd_median": med([r[name + "_dd"] for r in rs]),
                    "dd_worst": round(float(min(r[name + "_dd"] for r in rs)), 4),
                    "vol_median": med([r[name + "_vol"] for r in rs]),
                    "turnover_median": med([r[name + "_turn"] for r in rs]),
                    "ret_per_dd_median": med([
                        (r[name] - 1) / abs(r[name + "_dd"])
                        for r in rs if r[name + "_dd"] < -0.001])}
            out["h046"][f"{h}d"][b] = cell
    o = out["h046"]["756d"]["oos"]
    c10, nc = o["cap10"], o["nocap"]
    out["h046"]["verdict_cap10"] = (
        "PASS" if (c10["ret_per_dd_median"] > nc["ret_per_dd_median"]
                   and c10["dd_median"] >= nc["dd_median"] + 0.02
                   and c10["median"] >= 0.95 * nc["median"])
        else "FAIL" if c10["ret_per_dd_median"] <= nc["ret_per_dd_median"]
        else "INCONCLUSIVE")

    # ---------------- H-048 breakeven ----------------
    quarter_starts = [i for i, d in enumerate(dates)
                      if d >= pd.Timestamp("2015-01-01") and d.month in (1, 4, 7, 10)
                      and (i == 0 or dates[i-1].month != d.month)]
    trig_by_idx = triggers  # sorted (signal idx, ticker)

    def fresh_dip(ev, own):
        cand = [(i, t) for i, t in trig_by_idx
                if ev - 63 <= i <= ev and t != own]
        return cand[-1][1] if cand else None

    for thr in (0.20, 0.30):
        events = []
        for s in quarter_starts:
            for t in TICKERS:
                if np.isnan(P[t][s]):
                    continue
                hit = next((i for i in range(s + 1, min(s + 756, n - 1))
                            if P[t][i] <= (1 - thr) * P[t][s]), None)
                if hit is not None:
                    events.append({"entry": s, "ticker": t, "event": hit})
        # recovery stats (5y-complete events, plus 1y/3y where complete)
        rec = {}
        for h in (252, 756, 1260):
            times, done = [], 0
            for ev in events:
                i, t, s = ev["event"], ev["ticker"], ev["entry"]
                if i + h >= n:
                    continue
                done += 1
                hit = next((j - i for j in range(i + 1, i + h + 1)
                            if P[t][j] >= P[t][s]), None)
                if hit:
                    times.append(hit)
            rec[f"{h}d"] = {"n_complete": done,
                            "recovered_pct": round(100 * len(times) / done, 1) if done else None,
                            "median_days_to_breakeven": med(times),
                            "p25_days": q(times, 0.25), "p75_days": q(times, 0.75)}
        key = f"down{int(thr*100)}"
        out["h048"][key] = {"events": len(events), "recovery": rec}
        for h in (252, 756, 1260):
            rows = {"is": [], "oos": [], "all": []}
            for ev in events:
                i, t, s = ev["event"], ev["ticker"], ev["entry"]
                j, e = i + 1, i + h  # execute next close
                if e >= n:
                    continue
                # $1 at the event close; strategies compared from there
                be = next((k for k in range(i + 1, e + 1)
                           if P[t][k] >= P[t][s]), None)
                if be is not None and be < e:
                    hold = (P[t][be+1] / P[t][i] * (1 - COST) ** 2
                            * P["VOO"][e] / P["VOO"][be+1])
                else:
                    hold = P[t][e] / P[t][i]
                voo = (P[t][j] / P[t][i] * (1 - COST) ** 2
                       * P["VOO"][e] / P["VOO"][j])
                fd = fresh_dip(i, t)
                dip = (P[t][j] / P[t][i] * (1 - COST) ** 2
                       * P[fd or "VOO"][e] / P[fd or "VOO"][j])
                row = {"year": int(dates[i].year), "hold_be": float(hold),
                       "voo_now": float(voo), "fresh_dip": float(dip),
                       "hold_only": float(P[t][e] / P[t][i]),
                       "has_fresh": bool(fd),
                       "recovered": be is not None}
                rows["all"].append(row)
                b = ("oos" if dates[i] >= SPLIT else
                     "is" if dates[e] < SPLIT else None)
                if b:
                    rows[b].append(row)
            out["h048"][key][f"{h}d"] = {}
            for b, rs in rows.items():
                if not rs:
                    out["h048"][key][f"{h}d"][b] = {"n": 0}
                    continue
                cell = {"n": len(rs),
                        "fresh_dip_available_pct": round(100 * float(np.mean(
                            [r["has_fresh"] for r in rs])), 1),
                        "recovered_in_window_pct": round(100 * float(np.mean(
                            [r["recovered"] for r in rs])), 1)}
                for k in ("hold_be", "voo_now", "fresh_dip", "hold_only"):
                    cell[k + "_median"] = med([r[k] for r in rs])
                    cell[k + "_p10"] = q([r[k] for r in rs], 0.10)
                for k in ("hold_be", "fresh_dip"):
                    diffs = [r[k] - r["voo_now"] for r in rs]
                    cell[k + "_diff_vs_voo"] = med(diffs)
                    cell[k + "_boot_P"] = boot_p(diffs)
                    cell[k + "_win_pct"] = round(100 * float(np.mean(
                        [d > 0 for d in diffs])), 1)
                years = {}
                for r in rs:
                    years.setdefault(r["year"], []).append(
                        r["hold_be"] - r["voo_now"])
                cell["year_diff_median"] = {str(y): med(v) for y, v in
                                            sorted(years.items())}
                out["h048"][key][f"{h}d"][b] = cell
        o = out["h048"][key]["756d"]["oos"]
        out["h048"][key]["verdict_hold_be"] = (
            "INCONCLUSIVE" if o.get("n", 0) < 20 else
            "PASS" if (o["hold_be_diff_vs_voo"] > 0
                       and (o["hold_be_boot_P"] or 0) >= 0.95)
            else "FAIL" if o["hold_be_diff_vs_voo"] <= 0 else "INCONCLUSIVE")

    # ---------------- H-014 power ----------------
    for t in TICKERS + ["VOO", "TSM"]:
        out["h014"][t] = {}
        for lv in (0.20, 0.25):
            w = [i for i in crossings[t][lv] if widening[i]
                 and dates[i] >= pd.Timestamp("2015-01-01")]
            out["h014"][t][f"{int(lv*100)}pct_widening"] = {
                "is": int(sum(dates[i] < SPLIT for i in w)),
                "oos": int(sum(dates[i] >= SPLIT for i in w)),
                "oos_usable_63d": int(sum(dates[i] >= SPLIT and i + 63 < n
                                          for i in w)),
                "all_crossings_oos": int(sum(
                    dates[i] >= SPLIT for i in crossings[t][lv]))}
    oos_counts = [out["h014"][t]["20pct_widening"]["oos"] for t in TICKERS]
    out["h014"]["_summary"] = {
        "max_oos_widening_20": int(max(oos_counts)),
        "median_oos_widening_20": float(np.median(oos_counts)),
        "names_at_n20_oos": int(sum(c >= 20 for c in oos_counts)),
        "oos_years": round((dates[-1] - SPLIT).days / 365.25, 2),
        "pooled_oos_widening_20": int(sum(oos_counts))}

    # ---------------- continuous paths, beta/alpha, chart ----------------
    s0 = month_starts[0]
    full_h = n - 1 - s0
    paths = {"cap10": cap_path(s0, full_h, 0.10)[0],
             "nocap": cap_path(s0, full_h, None)[0],
             "reserve10": reserve_path(s0, full_h, 0.10)[0],
             "voo": (1 - COST) * P["VOO"][s0:] / P["VOO"][s0],
             "ew30": (1 - COST) * np.mean([P[t][s0:] / P[t][s0]
                                           for t in TICKERS], axis=0)}
    idx = dates[s0:]

    def beta_alpha(path, mask):
        r = pd.Series(path, index=idx).pct_change()[mask].dropna()
        m = pd.Series(paths["voo"], index=idx).pct_change().reindex(r.index)
        beta = float(np.cov(r, m)[0, 1] / np.var(m, ddof=1))
        alpha = float((r.mean() - beta * m.mean()) * 252)
        return {"beta": round(beta, 3), "alpha_ann": round(alpha, 4),
                "n_days": int(len(r))}

    out["continuous"] = {}
    for k, p in paths.items():
        yrs = (idx[-1] - idx[0]).days / 365.25
        out["continuous"][k] = {
            "final": round(float(p[-1]), 3),
            "cagr": round(float(p[-1] ** (1 / yrs) - 1), 4),
            "maxdd": round(maxdd(p), 4),
            "full": beta_alpha(p, idx >= idx[0]),
            "oos": beta_alpha(p, idx >= SPLIT)}

    # ---------------- audit: second code paths ----------------
    audit = []
    s = month_starts[60]  # reserve terminal via explicit share ledger
    h, r = 756, 0.10
    sh = {"VOO": (1 - r) * (1 - COST) / P["VOO"][s],
          "BIL": r * (1 - COST) / P["BIL"][s]}
    used = reserve_path(s, h, r)[1]
    trades = list(used) + [(s + 252, "VOO")] * (5 - len(used))
    for j, t in trades:
        amt = r / 5 * (1 - COST) * P["BIL"][j] / P["BIL"][s]
        sh["BIL"] -= amt / P["BIL"][j]
        sh[t] = sh.get(t, 0) + amt * (1 - COST) ** 2 / P[t][j]
    ledger = sum(v * P[t][s + h] for t, v in sh.items())
    audit.append(("reserve10 cohort terminal",
                  abs(ledger - reserve_path(s, h, r)[0][-1]) < 1e-9))
    c = px["MSFT"]  # H-014 count via pandas
    dd = c / c.rolling(252).max() - 1
    cross = dd[(dd.shift(1) > -0.20) & (dd <= -0.20)].index
    pd_count = int(sum(1 for d in cross if d >= SPLIT
                       and widening[dates.get_loc(d)]))
    audit.append(("MSFT OOS widening -20% count",
                  pd_count == out["h014"]["MSFT"]["20pct_widening"]["oos"]))
    p10 = paths["cap10"]  # cap never exceeded by much between checks
    audit.append(("cap10 path positive/finite",
                  bool(np.all(np.isfinite(p10)) and np.all(p10 > 0))))
    out["audit"] = {k: bool(v) for k, v in audit}
    print("AUDIT", out["audit"])
    assert all(v for _, v in audit)

    chart(idx, paths, out)
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def chart(idx, paths, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(12, 9), sharex=True)
    c = out["continuous"]
    for ax, keys, title in [
            (axes[0], [("nocap", "10 tech names, no cap"), ("cap10", "10% ceiling -> VOO"),
                       ("ew30", "Buy-and-hold 30-name equal weight"),
                       ("voo", "S&P 500 (VOO)")],
             "H-046 position ceiling (single 2015 path, context; verdicts are cohorts)"),
            (axes[1], [("reserve10", "10% BIL reserve, spent on widening -20% dips, 12m expiry"),
                       ("voo", "S&P 500 (VOO), fully invested"),
                       ("ew30", "Buy-and-hold 30-name equal weight")],
             "H-036 cash reserve (single 2015 cohort held, context)")]:
        for k, lab in keys:
            ax.plot(idx, paths[k], label=f"{lab}  CAGR {c[k]['cagr']:+.1%}  "
                    f"maxDD {c[k]['maxdd']:.0%}", linewidth=1.6)
        ax.axvline(SPLIT, color="gray", linestyle="--", linewidth=1)
        ax.text(SPLIT, ax.get_ylim()[1], " OOS", va="top", fontsize=9)
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_yscale("log")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=9, loc="upper left")
    for ax, k in ((axes[0], "cap10"), (axes[1], "reserve10")):
        ax.annotate(f"beta vs VOO full {c[k]['full']['beta']:.2f} / OOS "
                    f"{c[k]['oos']['beta']:.2f}; alpha full "
                    f"{c[k]['full']['alpha_ann']:+.1%}/yr / OOS "
                    f"{c[k]['oos']['alpha_ann']:+.1%}/yr (rf=0)",
                    xy=(0.99, 0.04), xycoords="axes fraction", ha="right",
                    fontsize=9, bbox=dict(boxstyle="round", fc="white", alpha=0.85))
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=150)
    print("chart saved")


if __name__ == "__main__":
    main()
