#!/usr/bin/env python3
"""Options term structure v2 — all IVs INVERTED from option mid prices
(yfinance's impliedVolatility field proved unreliable: AVGO ~0%, GOOGL 12M cliff).
Smile = inverted IVs of OTM puts (K<spot) and OTM calls (K>spot), mid>0.05,
spread/mid < 1.0, strikes within [0.5S, 2S]. Max pain over strikes in [0.6S, 1.5S].
"""
import json, math
from datetime import date
import yfinance as yf

R = 0.045
TODAY = date(2026, 11, 20)
TARGET_DAYS = [(30, "1M"), (90, "3M"), (180, "6M"), (365, "12M")]
LEVELS = {
    "NVDA": [("above trim shelf $185", 185.0), ("below add level $128", 128.0)],
    "GOOGL": [("above trim zone $300", 300.0), ("below add zone $272", 272.0)],
    "AVGO": [("below entry $320", 320.0), ("below entry $300", 300.0)],
    "TSM": [("above post-print consensus $563", 563.0)],
}

def N(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def bs_price(F, K, T, s, kind):
    if T <= 0 or s <= 0:
        return max(0.0, (F - K) if kind == "C" else (K - F)) * math.exp(-R * T)
    d1 = (math.log(F / K) + 0.5 * s * s * T) / (s * math.sqrt(T))
    d2 = d1 - s * math.sqrt(T)
    df = math.exp(-R * T)
    return df * (F * N(d1) - K * N(d2)) if kind == "C" else df * (K * N(-d2) - F * N(-d1))

def invert_iv(price, F, K, T, kind):
    if price <= 0:
        return None
    lo, hi = 0.01, 3.0
    if bs_price(F, K, T, hi, kind) < price or bs_price(F, K, T, lo, kind) > price:
        return None
    for _ in range(50):
        mm = (lo + hi) / 2
        if bs_price(F, K, T, mm, kind) < price:
            lo = mm
        else:
            hi = mm
    return (lo + hi) / 2

def mid_spread(row):
    b, a, last = float(row.get("bid") or 0), float(row.get("ask") or 0), float(row.get("lastPrice") or 0)
    if b > 0 and a > b:
        return (b + a) / 2.0, (a - b)
    return last, None

def pick_expiries(opts):
    out = {}
    for days, label in TARGET_DAYS:
        best, bestd = None, 1e9
        for o in opts:
            y, m, d = map(int, o.split("-"))
            dd = (date(y, m, d) - TODAY).days
            if dd >= 7 and abs(dd - days) < bestd:
                best, bestd = o, abs(dd - days)
        if best:
            out[label] = best
    return out

def analyse(ticker):
    tk = yf.Ticker(ticker)
    try:
        spot = float(tk.fast_info.last_price)
    except Exception:
        spot = float(tk.history(period="1d")["Close"].iloc[-1])
    q = 0.0
    try:
        dy = tk.info.get("dividendYield")
        if dy:
            q = float(dy) if float(dy) < 0.2 else float(dy) / 100.0
    except Exception:
        pass
    horizons = {}
    for label, exp in pick_expiries(tk.options).items():
        y, m, d = map(int, exp.split("-"))
        days = (date(y, m, d) - TODAY).days
        T = days / 365.0
        ch = tk.option_chain(exp)
        calls, puts = ch.calls, ch.puts
        F = spot * math.exp((R - q) * T)
        # ATM straddle from mids
        k0 = float(calls.iloc[(calls.strike - spot).abs().argsort().iloc[0]].strike)
        crow = calls[calls.strike == k0].iloc[0]
        prow = puts[puts.strike == k0].iloc[0]
        cm, _ = mid_spread(crow); pm, _ = mid_spread(prow)
        strad = cm + pm
        atm_iv = invert_iv(strad / 2, F, k0, T, "C")  # rough; refined below via both legs
        iv_c = invert_iv(cm, F, k0, T, "C"); iv_p = invert_iv(pm, F, k0, T, "P")
        atm_iv = (iv_c + iv_p) / 2 if (iv_c and iv_p) else (iv_c or iv_p or 0)
        # smile from inverted OTM prices
        pts = []
        for _, r_ in puts.iterrows():
            K = float(r_.strike)
            if 0.5 * spot <= K < spot:
                m_, s_ = mid_spread(r_)
                if m_ > 0.05 and (s_ is None or s_ / m_ < 1.0):
                    v = invert_iv(m_, F, K, T, "P")
                    if v: pts.append((K, v))
        for _, r_ in calls.iterrows():
            K = float(r_.strike)
            if spot < K <= 2.0 * spot:
                m_, s_ = mid_spread(r_)
                if m_ > 0.05 and (s_ is None or s_ / m_ < 1.0):
                    v = invert_iv(m_, F, K, T, "C")
                    if v: pts.append((K, v))
        pts.append((k0, atm_iv))
        pts = sorted(set(pts))
        def iv_at(K):
            if K <= pts[0][0]: return pts[0][1]
            if K >= pts[-1][0]: return pts[-1][1]
            for i in range(len(pts) - 1):
                if pts[i][0] <= K <= pts[i + 1][0]:
                    k1, v1 = pts[i]; k2, v2 = pts[i + 1]
                    return v1 + (v2 - v1) * (K - k1) / (k2 - k1) if k2 > k1 else v1
            return atm_iv
        def p_above(K):
            s = min(max(iv_at(K), 0.05), 3.0)
            d2 = (math.log(F / K) - 0.5 * s * s * T) / (s * math.sqrt(T))
            return N(d2)
        lo, hi = spot * 0.3, spot * 3.0
        for _ in range(60):
            mm = (lo + hi) / 2
            if p_above(mm) > 0.5: lo = mm
            else: hi = mm
        median = (lo + hi) / 2
        cw = calls[calls.strike > spot].sort_values("openInterest", ascending=False)
        pw = puts[puts.strike < spot].sort_values("openInterest", ascending=False)
        call_wall = (float(cw.iloc[0].strike), int(cw.iloc[0].openInterest)) if len(cw) else (None, 0)
        put_wall = (float(pw.iloc[0].strike), int(pw.iloc[0].openInterest)) if len(pw) else (None, 0)
        c_oi = {float(r_.strike): float(r_.openInterest or 0) for _, r_ in calls.iterrows()}
        p_oi = {float(r_.strike): float(r_.openInterest or 0) for _, r_ in puts.iterrows()}
        strikes = sorted(set(c_oi) | set(p_oi))  # ALL strikes, per skill max-pain rule; >40% from spot = legacy-skewed, indicative only
        best_k, best_pain = None, None
        for K in strikes:
            pain = sum(oi * max(0.0, K - k) for k, oi in c_oi.items()) + \
                   sum(oi * max(0.0, k - K) for k, oi in p_oi.items())
            if best_pain is None or pain < best_pain:
                best_pain, best_k = pain, K
        def delta_call(K):
            s = min(max(iv_at(K), 0.05), 3.0)
            d1 = (math.log(F / K) + 0.5 * s * s * T) / (s * math.sqrt(T))
            return N(d1)
        iv_c25 = iv_p25 = None
        for K, _ in pts:
            if K > spot and abs(delta_call(K) - 0.25) < 0.03: iv_c25 = iv_at(K); break
        for K, _ in pts:
            if K < spot and abs(delta_call(K) - 0.75) < 0.03: iv_p25 = iv_at(K); break
        skew = round((iv_p25 - iv_c25) * 100, 1) if (iv_c25 and iv_p25) else None
        probs = {}
        for lab, K in LEVELS.get(ticker, []):
            p = p_above(K)
            probs[lab] = round((p if lab.startswith("above") else 1 - p) * 100, 1)
        horizons[label] = {
            "expiry": exp, "days": days, "atm_strike": k0, "straddle": round(strad, 2),
            "range": [round(k0 - strad, 2), round(k0 + strad, 2)], "median": round(median, 2),
            "atm_iv_pct": round(atm_iv * 100, 1), "call_wall": call_wall, "put_wall": put_wall,
            "max_pain": best_k, "skew_pp": skew, "probs": probs, "smile_pts": len(pts),
        }
    return {"ticker": ticker, "spot": round(spot, 2), "div_yield": q, "horizons": horizons}

out = {}
for t in ["NVDA", "GOOGL", "AVGO", "TSM"]:
    try:
        out[t] = analyse(t)
    except Exception as e:
        out[t] = {"error": f"{type(e).__name__}: {e}"}
print(json.dumps(out, indent=1))
