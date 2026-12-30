"""Index -10% dip alert tier (H-126). Dec 30, 2026.

Question: should a broad-index dip alert fire as a buy-opportunity signal at
-10% from the 52-week closing high, or stay at -15%? -20%/-25% PASS on
single stocks (Suite 1); index-dips (H-011, Dec 16) found no VOO/QQQ tier
proven OOS.

Method (reuses index-dips / Suite 1 conventions):
- Tiers -10/-15/-20/-25%: first daily close at/below -X% of the trailing
  252-trading-day closing high. Buy at the crossing close. Cost 5 bps
  (signal and benchmark both net).
- Primary episode rule (pre-declared): one signal per drawdown episode;
  the tier re-arms only when the close is back within 3% of the trailing
  252d closing high (dd >= -3%).
- Sensitivity: index-dips convention, tier re-arms as soon as the close is
  back above the tier (counts re-crossings).
- Data: Yahoo Finance ^GSPC daily closes 1950-01-03..2026-12-29 (price
  index, no dividends), ^NDX 1985-10-01..2026-12-29. SPY/QQQ adjusted
  closes (dividends) as a labeled sensitivity. Last bar = Dec 29, 2026
  (Dec 30 session incomplete at run time).
- Horizons 21/42/63/126/252 trading days.
- Benchmarks: (a) same-index random-day entry, same horizon, same period;
  (b) buy-and-hold of the index (event study: the h-day buy-and-hold
  return IS the random-day pool, so (a) and (b) coincide per horizon;
  strategy-level buy-and-hold CAGR reported beside); (c) S&P 500 = ^GSPC
  itself for the S&P, and ^GSPC for ^NDX.
  Extra: month-end (DCA-style) entries median.
- Bootstrap P: 10,000 resamples batched by 1,000; P = fraction of random
  medians below the signal median. Win rate vs unconditional: two-
  proportion z-test.
- IS < 2022-01-01 / OOS >= 2022-01-01, OOS headline. IS purge: IS entries
  whose forward window ends on/after 2022-01-01 dropped.
- Independent windows: greedy non-overlapping subset per horizon (next
  entry kept only if >= h trading days after the previous kept entry).
  Verdict uses the non-overlapping OOS set.
- Verdict: PASS P>=0.95 + median > random + n>=20; FAIL P<=0.50 or
  median < random; else INCONCLUSIVE. n<20 never PASS.
- Further drawdown: lowest close from the day after entry until the close
  regains the entry close (or data end), relative to entry close; and
  within the next 252 trading days.
- Escalation: a -10% episode "became -20%" if the close fell to <= -20%
  of the trailing 252d high before the episode reset (dd >= -3%).
- Knife-buy variant: after a -10% episode starts, entry at the close of
  the first completed week (on/after the crossing day, before episode
  reset) that meets alert-stocks-uptrend KNIFE-BUY: knife gate (weekly
  dd <= -10% from 52w high OR close below falling 30w MA) AND VIX fade
  (weekly VIX > 30 prior week and falling, first completion) AND weekly
  close location >= 0.67 of the week's high-low range AND DXY weekly
  close below its 10-week MA. ^VIX from 1990, so variant starts 1990.
"""
import json, math, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("DIP10_DATA", "/workspace/dip10")
TIERS = [0.10, 0.15, 0.20, 0.25]
HORIZONS = [21, 42, 63, 126, 252]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
N_BOOT = 10000
RESET = -0.03


FILES = {"GSPC": "^GSPC", "NDX": "^NDX", "SPY": "SPY", "QQQ": "QQQ", "VIX": "^VIX", "DX_YNYB": "DX-Y.NYB"}


def ensure_data():
    """Download Yahoo Finance daily bars (through the last completed session)
    when the cache folder has no copy."""
    os.makedirs(DATA, exist_ok=True)
    missing = [n for n in FILES if not os.path.exists(os.path.join(DATA, n + ".csv"))]
    if not missing:
        return
    import yfinance as yf
    today = pd.Timestamp.today().normalize()
    for n in missing:
        d = yf.download(FILES[n], period="max", auto_adjust=False, progress=False)
        d.columns = [c[0] for c in d.columns]
        d = d[d.index < today]
        d.to_csv(os.path.join(DATA, n + ".csv"))


def load(name, col="Close", start=None):
    df = pd.read_csv(os.path.join(DATA, name + ".csv"), index_col=0, parse_dates=True)
    s = df[col].astype(float).dropna()
    s = s[s > 0]
    if start:
        s = s[s.index >= start]
    return s


def ohlc(name):
    df = pd.read_csv(os.path.join(DATA, name + ".csv"), index_col=0, parse_dates=True)
    return df[["Open", "High", "Low", "Close"]].astype(float).dropna(subset=["Close"])


def drawdown(close):
    high = close.rolling(WINDOW, min_periods=WINDOW).max()
    return close / high - 1.0, high


def episode_signals(close, tier, reset=RESET):
    dd, _ = drawdown(close)
    d = dd.values
    out, armed = [], True
    for i in range(len(d)):
        if np.isnan(d[i]):
            continue
        if armed and d[i] <= -tier:
            out.append(i)
            armed = False
        elif not armed and d[i] >= reset:
            armed = True
    return out, dd


def recross_signals(close, tier):
    dd, _ = drawdown(close)
    below = dd <= -tier
    cross = below & ~below.shift(1, fill_value=False)
    return list(np.where(cross.fillna(False).values)[0]), dd


def episode_end(dd, i, reset=RESET):
    d = dd.values
    for j in range(i, len(d)):
        if d[j] >= reset:
            return j
    return len(d) - 1


def nonoverlap(idx, h):
    keep, last = [], -10**9
    for i in idx:
        if i - last >= h:
            keep.append(i)
            last = i
    return keep


def fwd(close, idx, h, cost=COST):
    v = close.values
    return [v[i + h] / v[i] - 1.0 - cost for i in idx if i + h < len(v)]


def random_pool(close, h, period, cost=COST):
    v = close.values
    dates = close.index
    out = []
    for i in range(WINDOW, len(v) - h):
        if period == "OOS" and dates[i] < SPLIT:
            continue
        if period == "IS" and dates[i + h] >= SPLIT:
            continue
        out.append(v[i + h] / v[i] - 1.0 - cost)
    return np.array(out)


def month_end_pool(close, h, period, cost=COST):
    me = close.groupby([close.index.year, close.index.month]).tail(1)
    pos = [close.index.get_loc(d) for d in me.index]
    v = close.values
    out = []
    for i in pos:
        if i < WINDOW or i + h >= len(v):
            continue
        if period == "OOS" and close.index[i] < SPLIT:
            continue
        if period == "IS" and close.index[i + h] >= SPLIT:
            continue
        out.append(v[i + h] / v[i] - 1.0 - cost)
    return np.array(out)


def bootstrap_p(sig, pool, seed=42):
    if len(sig) < 2 or len(pool) < 10:
        return None
    rng = np.random.default_rng(seed)
    m = np.median(sig)
    below = 0
    for _ in range(N_BOOT // 1000):
        draws = rng.choice(pool, size=(1000, len(sig)), replace=True)
        below += int((np.median(draws, axis=1) < m).sum())
    return round(below / N_BOOT, 4)


def two_prop(sig, pool):
    if len(sig) == 0 or len(pool) == 0:
        return None
    x1, n1 = int((np.array(sig) > 0).sum()), len(sig)
    x2, n2 = int((pool > 0).sum()), len(pool)
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return None
    return round((x1 / n1 - x2 / n2) / se, 2)


def verdict(n, med, rmed, p):
    if n == 0 or med is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rmed and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rmed:
        return "FAIL"
    return "INCONCLUSIVE"


def select(close, idx, h, period):
    dates = close.index
    if period == "OOS":
        return [i for i in idx if dates[i] >= SPLIT]
    if period == "IS":
        return [i for i in idx if dates[i] < SPLIT and i + h < len(close)
                and dates[i + h] < SPLIT]
    return list(idx)


def cell(close, idx, h, period, pools, independent=False, cost=COST):
    sel = select(close, idx, h, period)
    if independent:
        sel = nonoverlap(sel, h)
    rets = fwd(close, sel, h, cost)
    pool = pools[(h, period)]
    rmed = float(np.median(pool)) if len(pool) else None
    med = float(np.median(rets)) if rets else None
    p = bootstrap_p(rets, pool)
    me = month_end_pool(close, h, period, cost)
    return {"n": len(rets),
            "median_pct": None if med is None else round(med * 100, 2),
            "mean_pct": None if not rets else round(float(np.mean(rets)) * 100, 2),
            "random_median_pct": None if rmed is None else round(rmed * 100, 2),
            "month_end_median_pct": None if not len(me) else round(float(np.median(me)) * 100, 2),
            "win_rate_pct": None if not rets else round(float((np.array(rets) > 0).mean()) * 100, 1),
            "random_win_rate_pct": None if not len(pool) else round(float((pool > 0).mean()) * 100, 1),
            "win_z": two_prop(rets, pool),
            "worst_pct": None if not rets else round(float(np.min(rets)) * 100, 2),
            "P": p,
            "verdict": verdict(len(rets), med, rmed, p)}


def further_dd(close, idx):
    v = close.values
    rows = []
    for i in idx:
        rec = None
        for j in range(i + 1, len(v)):
            if v[j] >= v[i]:
                rec = j
                break
        end = rec if rec is not None else len(v) - 1
        lo = float(v[i + 1:end + 1].min() / v[i] - 1) if end > i else 0.0
        w_end = min(len(v) - 1, i + 252)
        lo252 = float(v[i + 1:w_end + 1].min() / v[i] - 1) if w_end > i else 0.0
        rows.append({"date": close.index[i].date().isoformat(),
                     "further_to_recovery_pct": round(min(lo, 0.0) * 100, 2),
                     "further_252d_pct": round(min(lo252, 0.0) * 100, 2),
                     "days_to_recover": None if rec is None else rec - i})
    return rows


def escalation(close, sig10, dd):
    d = dd.values
    rows = []
    for i in sig10:
        e = episode_end(dd, i)
        trough = float(d[i:e + 1].min())
        rows.append({"date": close.index[i].date().isoformat(),
                     "episode_end": close.index[e].date().isoformat(),
                     "trough_dd_pct": round(trough * 100, 2),
                     "reached_15": bool(trough <= -0.15),
                     "reached_20": bool(trough <= -0.20),
                     "reached_25": bool(trough <= -0.25),
                     "open": bool(e == len(d) - 1 and d[e] < RESET)})
    return rows


def decade_counts(close, idx):
    out = {}
    for i in idx:
        dec = str(close.index[i].year // 10 * 10) + "s"
        out[dec] = out.get(dec, 0) + 1
    return out


def weekly(df):
    return df.resample("W-FRI").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()


def knife_buy_weeks(name):
    w = weekly(ohlc(name))
    close = w["Close"]
    ma30 = close.rolling(30).mean()
    slope10 = ma30 - ma30.shift(10)
    hi52 = close.rolling(52).max()
    dd = close / hi52 - 1
    knife = ((dd <= -0.10) | ((slope10 < 0) & (close < ma30))).fillna(False)
    rng = (w["High"] - w["Low"])
    loc = ((w["Close"] - w["Low"]) / rng.where(rng > 0)).fillna(0.5)
    vix = weekly(ohlc("VIX"))["Close"]
    v = vix.reindex(w.index, method="ffill", limit=1)
    vraw = ((v.shift(1) > 30) & (v < v.shift(1))).fillna(False)
    vfade = vraw & (~vraw.shift(1).fillna(False).astype(bool))
    dxy = weekly(ohlc("DX_YNYB"))["Close"]
    dxy_below = (dxy / dxy.rolling(10).mean() - 1 < 0)
    db = dxy_below.reindex(w.index, method="ffill", limit=1).fillna(False).astype(bool)
    kb = knife & vfade & (loc >= 0.67) & db
    return w.index[kb.values]


def knife_variant_entries(close, name, sig10, dd):
    kb_weeks = knife_buy_weeks(name)
    entries, detail = [], []
    for i in sig10:
        e = episode_end(dd, i)
        d0, d1 = close.index[i], close.index[e]
        cand = [wk for wk in kb_weeks if d0 <= wk <= d1]
        if cand and d0 >= pd.Timestamp("1990-01-01"):
            wk = cand[0]
            j = close.index.searchsorted(wk, side="right") - 1
            if j >= i:
                entries.append(j)
                detail.append({"episode": d0.date().isoformat(), "knife_buy_week": wk.date().isoformat(),
                               "entry": close.index[j].date().isoformat(),
                               "entry_dd_pct": round(float(dd.iloc[j]) * 100, 2)})
                continue
        detail.append({"episode": d0.date().isoformat(), "knife_buy_week": None,
                       "pre_vix": bool(d0 < pd.Timestamp("1990-01-01"))})
    return entries, detail, [wk.date().isoformat() for wk in kb_weeks]


def cagr(close):
    yrs = (close.index[-1] - close.index[0]).days / 365.25
    return round(float((close.iloc[-1] / close.iloc[0]) ** (1 / yrs) - 1) * 100, 2)


def overlay(close, idx, hold=63):
    v = close.values
    pos = np.zeros(len(v))
    for i in idx:
        pos[i + 1:i + 1 + hold] = 1.0
    r = pd.Series(v, index=close.index).pct_change().fillna(0).values
    sr = pos * r
    eq = pd.Series(np.cumprod(1 + sr), index=close.index)
    return eq, pd.Series(sr, index=close.index), pd.Series(r, index=close.index)


def beta_alpha(sr, br, start=None):
    df = pd.concat([sr, br], axis=1).dropna()
    if start is not None:
        df = df[df.index >= start]
    if len(df) < 30 or df.iloc[:, 1].var() == 0:
        return None, None
    b = float(np.cov(df.iloc[:, 0], df.iloc[:, 1])[0, 1] / df.iloc[:, 1].var())
    a = float((df.iloc[:, 0].mean() - b * df.iloc[:, 1].mean()) * 252)
    return round(b, 2), round(a * 100, 2)


def eq_stats(eq):
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    return {"cagr_pct": round(float(eq.iloc[-1] ** (1 / yrs) - 1) * 100, 2),
            "maxdd_pct": round(float((eq / eq.cummax() - 1).min()) * 100, 1)}


def run_series(label, close, knife_name=None, cost=COST):
    pools = {(h, p): random_pool(close, h, p, cost) for h in HORIZONS for p in ["IS", "OOS", "FULL"]}
    res = {"start": close.index[0].date().isoformat(), "end": close.index[-1].date().isoformat(),
           "buy_hold_cagr_pct": cagr(close), "tiers": {}}
    for t in TIERS:
        key = "-" + str(int(t * 100)) + "%"
        sig, dd = episode_signals(close, t)
        rc, _ = recross_signals(close, t)
        tr = {"episode_dates": [close.index[i].date().isoformat() for i in sig],
              "n_episodes": len(sig), "n_recrossings": len(rc),
              "episodes_by_decade": decade_counts(close, sig),
              "recrossings_by_decade": decade_counts(close, rc)}
        for mode, ids in [("episode", sig), ("recross", rc)]:
            tr[mode] = {}
            for per in ["OOS", "IS", "FULL"]:
                tr[mode][per] = {str(h) + "d": cell(close, ids, h, per, pools, cost=cost) for h in HORIZONS}
            for per in ["OOS", "IS", "FULL"]:
                tr[mode][per + "_independent"] = {str(h) + "d": cell(close, ids, h, per, pools, independent=True, cost=cost)
                                                  for h in HORIZONS}
        fd = further_dd(close, sig)
        tr["further_drawdown"] = fd
        vals = [r["further_to_recovery_pct"] for r in fd]
        vals252 = [r["further_252d_pct"] for r in fd]
        rec_days = [r["days_to_recover"] for r in fd if r["days_to_recover"] is not None]
        tr["further_summary"] = {
            "median_to_recovery_pct": round(float(np.median(vals)), 2) if vals else None,
            "worst_to_recovery_pct": round(float(np.min(vals)), 2) if vals else None,
            "worst_to_recovery_date": fd[int(np.argmin(vals))]["date"] if vals else None,
            "median_252d_pct": round(float(np.median(vals252)), 2) if vals else None,
            "worst_252d_pct": round(float(np.min(vals252)), 2) if vals else None,
            "median_days_to_recover": int(np.median(rec_days)) if rec_days else None,
            "not_recovered": sum(r["days_to_recover"] is None for r in fd)}
        ft = []
        for i in sig:
            e = episode_end(dd, i)
            ft.append(round(min(float(close.values[i:e + 1].min() / close.values[i] - 1), 0.0) * 100, 2))
        tr["further_summary"]["median_to_episode_trough_pct"] = round(float(np.median(ft)), 2) if ft else None
        tr["further_summary"]["worst_to_episode_trough_pct"] = round(float(np.min(ft)), 2) if ft else None
        tr["further_summary"]["worst_to_episode_trough_date"] = close.index[sig[int(np.argmin(ft))]].date().isoformat() if ft else None
        tr["further_summary"]["share_fell_5pct_more"] = round(100 * float(np.mean([x <= -5 for x in ft])), 1) if ft else None
        tr["further_summary"]["share_fell_10pct_more"] = round(100 * float(np.mean([x <= -10 for x in ft])), 1) if ft else None
        tr["further_to_episode_trough_pct"] = ft
        if t == 0.10:
            esc = escalation(close, sig, dd)
            tr["escalation"] = {"episodes": esc, "n": len(esc),
                                "reached_15": sum(r["reached_15"] for r in esc),
                                "reached_20": sum(r["reached_20"] for r in esc),
                                "reached_25": sum(r["reached_25"] for r in esc),
                                "open": sum(r["open"] for r in esc)}
        eq, sr, br = overlay(close, sig)
        st = eq_stats(eq)
        st["beta_full"], st["alpha_full_pct"] = beta_alpha(sr, br)
        st["beta_oos"], st["alpha_oos_pct"] = beta_alpha(sr, br, start=SPLIT)
        bh = pd.Series(close.values / close.values[0], index=close.index)
        st["buy_hold"] = eq_stats(bh)
        tr["overlay_63d"] = st
        res["tiers"][key] = tr
    if knife_name:
        sig10, dd = episode_signals(close, 0.10)
        ent, detail, kb_all = knife_variant_entries(close, knife_name, sig10, dd)
        kv = {"entries": detail, "n_entries": len(ent), "all_knife_buy_weeks": kb_all}
        for per in ["OOS", "IS", "FULL"]:
            kv[per] = {str(h) + "d": cell(close, ent, h, per, pools, cost=cost) for h in HORIZONS}
        kv["FULL_independent"] = {str(h) + "d": cell(close, ent, h, "FULL", pools, independent=True, cost=cost) for h in HORIZONS}
        kv["further_drawdown"] = further_dd(close, ent)
        s90 = [i for i in sig10 if close.index[i] >= pd.Timestamp("1990-01-01")]
        kv["base_minus10_since1990_FULL"] = {str(h) + "d": cell(close, s90, h, "FULL", pools, cost=cost) for h in HORIZONS}
        kv["episodes_since_1990"] = len(s90)
        res["knife_variant"] = kv
    return res


def main():
    ensure_data()
    out = {"spec": "H-126 index -10% dip alert tier", "cost_bps": 5, "series": {}}
    gspc = load("GSPC", "Close", "1950-01-03")
    ndx = load("NDX", "Close")
    spy = load("SPY", "Adj Close")
    qqq = load("QQQ", "Adj Close")
    out["series"]["^GSPC"] = run_series("^GSPC", gspc, "GSPC")
    out["series"]["^NDX"] = run_series("^NDX", ndx, "NDX")
    out["series"]["SPY_adj"] = run_series("SPY_adj", spy)
    out["series"]["QQQ_adj"] = run_series("QQQ_adj", qqq)
    out["cost10"] = {"^GSPC": {k: v["episode"]["OOS_independent"] for k, v in run_series("^GSPC", gspc, None, cost=0.001)["tiers"].items()},
                     "^NDX": {k: v["episode"]["OOS_independent"] for k, v in run_series("^NDX", ndx, None, cost=0.001)["tiers"].items()}}
    out["trials"] = {"primary": 40, "recross_sensitivity": 40, "independent_sets": 40,
                     "spy_qqq_sensitivity": 40, "knife_variant": 10}
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    print("done")


if __name__ == "__main__":
    main()
