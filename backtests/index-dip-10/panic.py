"""H-127 panic vs knife at the S&P -10% close, and H-128 partial tranche.
Dec 30, 2026. Reuses H-126 episode rule from test.py.

Outcome (pre-declared in ledger H-127):
- PANIC = episode trough stays above -20% (vs trailing 252d closing high)
  AND the close regains the pre-drop trailing-252d high within 252 trading
  days after the -10% signal.
- REAL KNIFE = otherwise (trough <= -20%, or high not regained within 252d).
- Episodes whose 252d window is not complete are marked OPEN and excluded
  from rates.

Conditions at the signal close (point-in-time, last value dated <= signal):
- VIX (^VIX 1990-, FRED VXOCLS 1986-1989): level, >30 flag, falling over
  5 trading days.
- Credit: Baa - 10y Treasury spread. Daily FRED BAA10Y 1986-; before 1986
  monthly FRED BAA minus GS10, using the month before the signal month
  (monthly average, publication lag). Level, 21d and 42d change (daily) or
  1-month / 2-month change (monthly). Widening = change > 0
  (credit-regime-dip-deployment convention). HY OAS (BAMLH0A0HYM2) is only
  served by FRED from 2023-12 now, so it covers 2023+ only. HYG/LQD 21d
  ratio change (proxy, 2007-) recorded as well.
- Curve: 10y - 3m. Daily FRED T10Y3M 1982-; before 1982 monthly GS10 minus
  TB3MS (prior month). Inverted = < 0.
- Dollar: DX-Y.NYB from 1971, close vs its 10-week average.
- Weinstein: weekly close vs 30-week MA, 30w MA slope over 10 weeks.
- Speed: trading days from the date of the trailing 252d closing high to
  the -10% signal.
- USREC recession flag in the signal month (context only; NBER dates are
  announced long after the fact, not point-in-time).

Buckets use fixed thresholds (30 VIX, 0 change, 0 curve, MA side) or the
median of 1950-1989 episodes (speed, credit level), never 2022+ data.
Era split: 1950-1989 (IS), 1990-2021, 2022+ (OOS).

H-128 tranche: 1/3 at the -10% episode close; remaining 2/3 at the first of
(-20% close, knife-buy confirmation) inside the episode; if neither before
the episode reset (close within 3% of high), the rest is bought at the
reset close. Compared with all-in at -10%, and with monthly DCA (1/12 of
cash per month-end for 12 months starting the -10% month). Value 252
trading days after the -10% signal, idle cash 0%, 5 bps per buy.
"""
import json, os
import numpy as np
import pandas as pd
import test as T

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = T.DATA
COST = 0.0005


def fred(name):
    df = pd.read_csv(os.path.join(DATA, name + ".csv"))
    df.columns = ["date", "v"]
    df["date"] = pd.to_datetime(df["date"])
    df["v"] = pd.to_numeric(df["v"], errors="coerce")
    return df.dropna().set_index("date")["v"]


def asof(s, d):
    s2 = s[s.index <= d]
    return float(s2.iloc[-1]) if len(s2) else np.nan


def asof_back(s, d, n):
    s2 = s[s.index <= d]
    return float(s2.iloc[-1 - n]) if len(s2) > n else np.nan


def prev_month(d):
    return (d.replace(day=1) - pd.Timedelta(days=1)).replace(day=1)


def monthly_asof(s, d, back=0):
    m = prev_month(d) - pd.DateOffset(months=back)
    s2 = s[s.index <= m]
    return float(s2.iloc[-1]) if len(s2) else np.nan


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (round(100 * (c - h), 1), round(100 * (c + h), 1))


def fisher_p(a, b, c, d):
    """Two-sided Fisher exact for [[a,b],[c,d]] (panic/knife x bucket)."""
    from math import comb
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2
    def pr(x):
        return comb(r1, x) * comb(r2, c1 - x) / comb(n, c1)
    p0 = pr(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return round(sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p0 * (1 + 1e-9)), 4)


def weekly_close(s):
    return s.resample("W-FRI").last().dropna()


def build():
    g = T.load("GSPC", "Close", "1950-01-03")
    sig, dd = T.episode_signals(g, 0.10)
    high = g.rolling(252, min_periods=252).max()
    v = g.values
    vix = T.load("VIX", "Close")
    vxo = fred("VXOCLS")
    baa10 = fred("BAA10Y")
    baa_m, gs10_m, tb3_m = fred("BAA"), fred("GS10"), fred("TB3MS")
    credit_m = (baa_m - gs10_m).dropna()
    hy = fred("BAMLH0A0HYM2")
    t10y3m = fred("T10Y3M")
    curve_m = (gs10_m - tb3_m).dropna()
    usrec = fred("USREC")
    dxy = T.load("DX_YNYB", "Close")
    dxy_w = weekly_close(dxy)
    dxy_ma = dxy_w.rolling(10).mean()
    gw = weekly_close(g)
    ma30 = gw.rolling(30).mean()
    slope10 = ma30 - ma30.shift(10)
    hyg = T.load("HYG", "Close")
    lqd = T.load("LQD", "Close")
    ratio = (hyg / lqd).dropna()
    kb_weeks = T.knife_buy_weeks("GSPC")

    rows = []
    for i in sig:
        d = g.index[i]
        e = T.episode_end(dd, i)
        trough = float(dd.values[i:e + 1].min())
        H = float(high.iloc[i])
        # date of the trailing high
        win = g.iloc[i - 251:i + 1]
        hdate_pos = i - 251 + int(np.argmax(win.values))
        speed = i - hdate_pos
        rec = None
        for j in range(i + 1, len(v)):
            if v[j] >= H:
                rec = j - i
                break
        complete = i + 252 < len(v)
        if not complete and rec is None:
            outcome = "OPEN"
        elif trough <= -0.20 or rec is None or rec > 252:
            outcome = "KNIFE"
        else:
            outcome = "PANIC"
        # further drawdown from entry to episode trough
        further = float(v[i:e + 1].min() / v[i] - 1)
        r = {"date": d.date().isoformat(), "close": round(float(v[i]), 2),
             "high_252": round(H, 2), "signal_dd_pct": round(float(dd.iloc[i]) * 100, 2),
             "trough_dd_pct": round(trough * 100, 2),
             "further_to_trough_pct": round(further * 100, 2),
             "days_to_regain_high": rec, "episode_end": g.index[e].date().isoformat(),
             "speed_days_high_to_signal": int(speed), "outcome": outcome,
             "fwd": {str(h) + "d": (round(float(v[i + h] / v[i] - 1) * 100, 2) if i + h < len(v) else None)
                     for h in [126, 252]}}
        # VIX / VXO
        if d >= pd.Timestamp("1990-01-02"):
            src, vs = "VIX", vix
        elif d >= pd.Timestamp("1986-01-02"):
            src, vs = "VXO", vxo
        else:
            src, vs = None, None
        if vs is not None:
            lvl = asof(vs, d)
            prev = asof_back(vs, d, 5)
            r.update({"vol_src": src, "vol_level": round(lvl, 2), "vol_gt30": bool(lvl > 30),
                      "vol_falling_5d": bool(lvl < prev) if not np.isnan(prev) else None})
        else:
            r.update({"vol_src": None, "vol_level": None, "vol_gt30": None, "vol_falling_5d": None})
        # credit
        if d >= pd.Timestamp("1986-01-02"):
            lvl = asof(baa10, d)
            c21 = lvl - asof_back(baa10, d, 21)
            c42 = lvl - asof_back(baa10, d, 42)
            csrc = "BAA10Y daily"
        else:
            lvl = monthly_asof(credit_m, d)
            c21 = lvl - monthly_asof(credit_m, d, 1)
            c42 = lvl - monthly_asof(credit_m, d, 2)
            csrc = "BAA-GS10 monthly"
        r.update({"credit_src": csrc, "credit_level": round(lvl, 2),
                  "credit_chg_short": round(c21, 2), "credit_chg_long": round(c42, 2),
                  "credit_widening_short": bool(c21 > 0), "credit_widening_long": bool(c42 > 0)})
        if d >= hy.index[0]:
            hl = asof(hy, d)
            r.update({"hy_oas": round(hl, 2), "hy_oas_chg21": round(hl - asof_back(hy, d, 21), 2)})
        if d >= ratio.index[0] + pd.Timedelta(days=40):
            rr = asof(ratio, d)
            r.update({"hyglqd_chg21_pct": round((rr / asof_back(ratio, d, 21) - 1) * 100, 2)})
        # curve
        if d >= pd.Timestamp("1982-01-04"):
            cv, cvs = asof(t10y3m, d), "T10Y3M"
        else:
            cv, cvs = monthly_asof(curve_m, d), "GS10-TB3MS monthly"
        r.update({"curve_src": cvs, "curve": round(cv, 2), "curve_inverted": bool(cv < 0)})
        # dollar
        if d >= dxy_w.index[0] + pd.Timedelta(weeks=11):
            dw = dxy_w[dxy_w.index <= d + pd.Timedelta(days=0)]
            # last completed week on/before signal
            k = dxy_w.index.searchsorted(d, side="right") - 1
            sp = float(dxy_w.iloc[k] / dxy_ma.iloc[k] - 1) if k >= 9 and not np.isnan(dxy_ma.iloc[k]) else np.nan
            r.update({"dxy_vs_10w_pct": None if np.isnan(sp) else round(sp * 100, 2),
                      "dxy_below_10w": None if np.isnan(sp) else bool(sp < 0)})
        else:
            r.update({"dxy_vs_10w_pct": None, "dxy_below_10w": None})
        # Weinstein weekly
        k = gw.index.searchsorted(d, side="right") - 1
        # weekly bar containing d may be incomplete midweek; use last completed week <= d
        if gw.index[k] > d:
            k -= 1
        r.update({"above_30w": bool(gw.iloc[k] > ma30.iloc[k]),
                  "ma30_rising": bool(slope10.iloc[k] > 0),
                  "vs_30w_pct": round(float(gw.iloc[k] / ma30.iloc[k] - 1) * 100, 2)})
        # recession context
        mstart = d.replace(day=1)
        r["usrec"] = int(asof(usrec, mstart)) if len(usrec[usrec.index <= mstart]) else None
        # H-128 tranche path
        sig20 = None
        for j in range(i, e + 1):
            if dd.values[j] <= -0.20:
                sig20 = j
                break
        kbw = None
        for wk in kb_weeks:
            if d <= wk <= g.index[e]:
                kbw = g.index.searchsorted(wk, side="right") - 1
                break
        cands = [x for x in [sig20, kbw] if x is not None and x >= i]
        if cands:
            j2, why = min(cands), ("-20%" if (sig20 is not None and min(cands) == sig20) else "knife-buy")
        else:
            j2, why = e, "episode reset"
        r["tranche2"] = {"date": g.index[j2].date().isoformat(), "why": why,
                         "dd_pct": round(float(dd.iloc[j2]) * 100, 2)}
        rows.append((i, j2, r))
    return g, dd, rows


def tranche_eval(close, rows, h=252):
    v = close.values
    out = []
    for i, j2, r in rows:
        if i + h >= len(v):
            continue
        end = v[i + h]
        allin = end / v[i] * (1 - COST)
        # tranche
        w = end / v[i] * (1 - COST) / 3
        if j2 <= i + h:
            w += 2 / 3 * end / v[j2] * (1 - COST)
        else:
            w += 2 / 3  # still cash at horizon
        # monthly DCA: 1/12 at each of 12 month-end closes starting with the
        # month-end of the signal month
        me = close.iloc[i:].groupby([close.iloc[i:].index.year, close.iloc[i:].index.month]).tail(1)
        buys = [close.index.get_loc(x) for x in me.index[:12]]
        dca = 0.0
        for b in buys:
            if b <= i + h:
                dca += (1 / 12) * end / v[b] * (1 - COST)
            else:
                dca += 1 / 12
        dca += (12 - len(buys)) / 12
        out.append({"date": r["date"], "outcome": r["outcome"],
                    "all_in_10": round((allin - 1) * 100, 2),
                    "tranche": round((w - 1) * 100, 2),
                    "monthly_dca": round((dca - 1) * 100, 2),
                    "tranche2": r["tranche2"]})
    return out


def summarize(vals):
    a = np.array(vals)
    return {"n": int(len(a)), "median_pct": round(float(np.median(a)), 2) if len(a) else None,
            "mean_pct": round(float(np.mean(a)), 2) if len(a) else None,
            "worst_pct": round(float(np.min(a)), 2) if len(a) else None,
            "p10_pct": round(float(np.percentile(a, 10)), 2) if len(a) else None}


def boot_diff(x, y, n=10000, seed=7):
    """Paired bootstrap: P(median(x - y) > 0)."""
    x, y = np.array(x), np.array(y)
    if len(x) < 2:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    meds = np.median((x - y)[idx], axis=1)
    return round(float((meds > 0).mean()), 4)


def bucket_table(df, col, eras):
    res = {}
    for val in sorted(df[col].dropna().unique().tolist(), key=str):
        res[str(val)] = {}
        for era, mask in eras.items():
            sub = df[mask & (df[col] == val) & df["outcome"].isin(["PANIC", "KNIFE"])]
            k = int((sub["outcome"] == "PANIC").sum())
            n = int(len(sub))
            res[str(val)][era] = {"panic": k, "n": n,
                                  "p_panic_pct": round(100 * k / n, 1) if n else None,
                                  "wilson95": wilson(k, n)}
    return res


def separation(df, col, mask):
    sub = df[mask & df["outcome"].isin(["PANIC", "KNIFE"]) & df[col].notna()]
    vals = sorted(sub[col].unique().tolist(), key=str)
    if len(vals) != 2:
        return None
    a = sub[sub[col] == vals[0]]
    b = sub[sub[col] == vals[1]]
    pa, pb = int((a.outcome == "PANIC").sum()), int((b.outcome == "PANIC").sum())
    return {"bucket_" + str(vals[0]): [pa, len(a)], "bucket_" + str(vals[1]): [pb, len(b)],
            "fisher_p": fisher_p(pa, len(a) - pa, pb, len(b) - pb)}


def main():
    g, dd, rows = build()
    df = pd.DataFrame([r for _, _, r in rows])
    df["dt"] = pd.to_datetime(df["date"])
    # speed bucket by IS median (1950-1989)
    is_mask = df["dt"] < pd.Timestamp("1990-01-01")
    sp_med = float(df[is_mask]["speed_days_high_to_signal"].median())
    df["fast_drop"] = df["speed_days_high_to_signal"] <= sp_med
    # credit level bucket by IS median
    cl_med = float(df[is_mask]["credit_level"].median())
    df["credit_high"] = df["credit_level"] > cl_med
    eras = {"IS_1950_1989": df["dt"] < pd.Timestamp("1990-01-01"),
            "ERA_1990_2021": (df["dt"] >= pd.Timestamp("1990-01-01")) & (df["dt"] < pd.Timestamp("2022-01-01")),
            "OOS_2022plus": df["dt"] >= pd.Timestamp("2022-01-01"),
            "ALL": df["dt"] == df["dt"]}
    base = {}
    for era, m in eras.items():
        sub = df[m & df["outcome"].isin(["PANIC", "KNIFE"])]
        k = int((sub.outcome == "PANIC").sum())
        base[era] = {"panic": k, "n": int(len(sub)), "p_panic_pct": round(100 * k / len(sub), 1) if len(sub) else None,
                     "wilson95": wilson(k, len(sub)), "open": int((df[m].outcome == "OPEN").sum())}
    metrics = ["vol_gt30", "vol_falling_5d", "credit_widening_short", "credit_widening_long", "credit_high",
               "curve_inverted", "dxy_below_10w", "above_30w", "ma30_rising", "fast_drop", "usrec"]
    buckets = {c: bucket_table(df, c, eras) for c in metrics}
    seps = {c: {era: separation(df, c, m) for era, m in eras.items()} for c in metrics}
    # simple score: count of conditions that favoured panic in IS. Direction
    # chosen on IS only (1950-1989); evaluated on later eras.
    dirs = {}
    for c in metrics:
        if c == "usrec":
            continue
        s = seps[c]["IS_1950_1989"]
        if not s:
            continue
        keys = [k for k in s if k.startswith("bucket_")]
        rates = {}
        for k in keys:
            p, n = s[k]
            rates[k] = p / n if n else None
        if any(x is None for x in rates.values()):
            continue
        best = max(rates, key=rates.get)
        if rates[keys[0]] != rates[keys[1]]:
            dirs[c] = best.replace("bucket_", "")
    def fav(row, c):
        val = row[c]
        if val is None or (isinstance(val, float) and np.isnan(val)):
            return None
        want = dirs[c]
        return str(val) == want
    scores = []
    for _, row in df.iterrows():
        got = [fav(row, c) for c in dirs]
        known = [x for x in got if x is not None]
        scores.append({"score": sum(known), "known": len(known)})
    df["score"] = [s["score"] for s in scores]
    df["score_known"] = [s["known"] for s in scores]
    score_tab = {}
    for era, m in eras.items():
        sub = df[m & df.outcome.isin(["PANIC", "KNIFE"])]
        score_tab[era] = {}
        for s in sorted(sub.score.unique()):
            ss = sub[sub.score == s]
            k = int((ss.outcome == "PANIC").sum())
            score_tab[era][str(int(s))] = {"panic": k, "n": int(len(ss)), "p_panic_pct": round(100 * k / len(ss), 1)}
        # high vs low score split at IS median score
    # tranche
    tr = tranche_eval(g, rows)
    tdf = pd.DataFrame(tr)
    tdf["dt"] = pd.to_datetime(tdf["date"])
    tranche = {}
    for era, (a, b) in {"IS_1950_1989": ("1950", "1990"), "ERA_1990_2021": ("1990", "2022"),
                        "OOS_2022plus": ("2022", "2100"), "ALL": ("1950", "2100")}.items():
        sub = tdf[(tdf.dt >= a) & (tdf.dt < b)]
        tranche[era] = {k: summarize(sub[k].tolist()) for k in ["all_in_10", "tranche", "monthly_dca"]}
        tranche[era]["tranche_minus_allin_median_pct"] = round(float((sub.tranche - sub.all_in_10).median()), 2) if len(sub) else None
        tranche[era]["tranche_beats_allin_share_pct"] = round(100 * float((sub.tranche > sub.all_in_10).mean()), 1) if len(sub) else None
        tranche[era]["boot_P_tranche_gt_allin"] = boot_diff(sub.tranche, sub.all_in_10)
        tranche[era]["tranche_minus_dca_median_pct"] = round(float((sub.tranche - sub.monthly_dca).median()), 2) if len(sub) else None
        tranche[era]["boot_P_tranche_gt_dca"] = boot_diff(sub.tranche, sub.monthly_dca)
        tranche[era]["allin_minus_dca_median_pct"] = round(float((sub.all_in_10 - sub.monthly_dca).median()), 2) if len(sub) else None
        for oc in ["PANIC", "KNIFE"]:
            s2 = sub[sub.outcome == oc]
            tranche[era]["by_outcome_" + oc] = {k: summarize(s2[k].tolist()) for k in ["all_in_10", "tranche", "monthly_dca"]}
    tranche["episodes"] = tr
    # NDX tranche
    ndx = T.load("NDX", "Close")
    sigN, ddN = T.episode_signals(ndx, 0.10)
    kbN = T.knife_buy_weeks("NDX")
    rowsN = []
    highN = ndx.rolling(252, min_periods=252).max()
    for i in sigN:
        e = T.episode_end(ddN, i)
        d = ndx.index[i]
        sig20 = next((j for j in range(i, e + 1) if ddN.values[j] <= -0.20), None)
        kbw = None
        for wk in kbN:
            if d <= wk <= ndx.index[e]:
                kbw = ndx.index.searchsorted(wk, side="right") - 1
                break
        cands = [x for x in [sig20, kbw] if x is not None and x >= i]
        if cands:
            j2, why = min(cands), ("-20%" if (sig20 is not None and min(cands) == sig20) else "knife-buy")
        else:
            j2, why = e, "episode reset"
        trough = float(ddN.values[i:e + 1].min())
        H = float(highN.iloc[i])
        fut = ndx.values[i + 1:i + 253]
        rec = bool((fut >= H).any())
        complete = i + 252 < len(ndx)
        outcome = "OPEN" if (not complete and not rec) else ("KNIFE" if (trough <= -0.20 or not rec) else "PANIC")
        rowsN.append((i, j2, {"date": d.date().isoformat(), "outcome": outcome,
                              "tranche2": {"date": ndx.index[j2].date().isoformat(), "why": why}}))
    trN = tranche_eval(ndx, rowsN)
    tN = pd.DataFrame(trN)
    tN["dt"] = pd.to_datetime(tN["date"])
    tranche_ndx = {}
    for era, (a, b) in {"IS_pre2022": ("1950", "2022"), "OOS_2022plus": ("2022", "2100"), "ALL": ("1950", "2100")}.items():
        sub = tN[(tN.dt >= a) & (tN.dt < b)]
        tranche_ndx[era] = {k: summarize(sub[k].tolist()) for k in ["all_in_10", "tranche", "monthly_dca"]}
        tranche_ndx[era]["tranche_minus_allin_median_pct"] = round(float((sub.tranche - sub.all_in_10).median()), 2) if len(sub) else None
        tranche_ndx[era]["boot_P_tranche_gt_allin"] = boot_diff(sub.tranche, sub.all_in_10)
        tranche_ndx[era]["tranche_minus_dca_median_pct"] = round(float((sub.tranche - sub.monthly_dca).median()), 2) if len(sub) else None
        tranche_ndx[era]["boot_P_tranche_gt_dca"] = boot_diff(sub.tranche, sub.monthly_dca)
    tranche_ndx["episodes"] = trN
    ndx_outcomes = pd.Series([r["outcome"] for _, _, r in rowsN]).value_counts().to_dict()

    cols = ["date", "close", "high_252", "signal_dd_pct", "trough_dd_pct", "further_to_trough_pct",
            "days_to_regain_high", "speed_days_high_to_signal", "outcome", "fwd", "vol_src", "vol_level",
            "vol_gt30", "vol_falling_5d", "credit_src", "credit_level", "credit_chg_short", "credit_chg_long",
            "credit_widening_short", "credit_widening_long", "hy_oas", "hy_oas_chg21", "hyglqd_chg21_pct",
            "curve", "curve_inverted", "dxy_vs_10w_pct", "dxy_below_10w", "above_30w", "ma30_rising",
            "vs_30w_pct", "usrec", "fast_drop", "credit_high", "score", "score_known", "tranche2", "episode_end"]
    ep = df.reindex(columns=cols).to_dict(orient="records")
    out = {"spec": "H-127 panic vs knife; H-128 tranche", "episodes": ep,
           "base_rates": base, "buckets": buckets, "separation": seps,
           "score_directions_from_IS": dirs, "score_table": score_tab,
           "speed_is_median_days": sp_med, "credit_level_is_median": cl_med,
           "tranche_gspc": tranche, "tranche_ndx": tranche_ndx, "ndx_outcomes": ndx_outcomes}
    with open(os.path.join(HERE, "panic_results.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else str(o))
    print("done", len(df))


if __name__ == "__main__":
    main()
