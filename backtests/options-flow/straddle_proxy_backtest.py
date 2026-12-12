"""Suite 1 (options-flow) — straddle-low proxy entry, 30-name universe.

Extends the seed hidden_files/straddle-proxy-backtest.py (Dec 12, 2026):
same entry rule, universe expanded 12 -> 30 names, plus the plan's
confidence bootstrap, up/down stats, two-proportion test, and verdict rule.

Hypothesis: buying when the price reaches the nearest-monthly-expiry
straddle low beats buying the same stock on a random day.

PROXY, not actual options prices: historical options chains are paid data
(yfinance has current chains only). Straddle ~= 0.8 * sigma30 * sqrt(T) * S
(ATM straddle, normal model), sigma30 = 30-trading-day realized vol,
annualized. A proxy PASS is suggestive only; a proxy FAIL means the rule
as stated is unproven. The true straddle version is untestable with free data.

Spec (backtests/PLAN.md):
- Universe: 30 high-volume large caps (today's liquid leaders — hindsight
  caveat: backtested returns are inflated vs what a 2016 picker held).
- Entry: at each monthly expiry E (third Friday), anchor A = E - 21
  calendar days. Level = close(A) * (1 - 0.8 * sigma30(A) * sqrt(21/365)).
  Buy at the first close in (A, E] at or below the level (buy at close;
  signals on prior close only).
- Horizons 21/42/63 trading days. Cost 5 bps per round trip (signal and
  random-timing returns both net of cost).
- Split: IS entries < 2022-01-01, OOS >= 2022-01-01. OOS is headline.
- Confidence: bootstrap, 10,000 resamples of N random entry dates (same
  ticker, same horizon); P = fraction where random timing's median forward
  return is below the signal's median. Pooled P is stratified by ticker.
- Up/down: % positive, % negative, median move — signal vs random timing.
- Win-rate vs unconditional: two-proportion z-test.
- Verdict (OOS): PASS if P >= 0.95 AND OOS median > unconditional median
  AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < unconditional median.
  Else INCONCLUSIVE. Small n (< 20 OOS) can never PASS.
"""
import calendar
import json
import math
from datetime import date

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000


def fwd_stats(rets):
    r = pd.Series(rets)
    if len(r) == 0:
        return {"n": 0, "mean_pct": None, "median_pct": None,
                "win_rate_pct": None, "min_pct": None, "max_pct": None}
    return {"n": int(len(r)),
            "mean_pct": round(float(r.mean()) * 100, 2),
            "median_pct": round(float(r.median()) * 100, 2),
            "win_rate_pct": round(float((r > 0).mean()) * 100, 1),
            "min_pct": round(float(r.min()) * 100, 2),
            "max_pct": round(float(r.max()) * 100, 2)}


def up_down(rets):
    r = pd.Series(rets)
    if len(r) == 0:
        return {"n": 0, "pct_up": None, "pct_down": None, "pct_flat": None,
                "median_pct": None}
    return {"n": int(len(r)),
            "pct_up": round(float((r > 0).mean()) * 100, 1),
            "pct_down": round(float((r < 0).mean()) * 100, 1),
            "pct_flat": round(float((r == 0).mean()) * 100, 1),
            "median_pct": round(float(r.median()) * 100, 2)}


def two_prop_z(x1, n1, x2, n2):
    if n1 == 0 or n2 == 0:
        return {"z": None, "p_two_sided": None}
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return {"z": 0.0, "p_two_sided": 1.0}
    z = (p1 - p2) / se
    return {"z": round(float(z), 2),
            "p_two_sided": round(float(math.erfc(abs(z) / math.sqrt(2))), 4)}


def bootstrap_p(signal_rets, all_rets, seed=42):
    """P = fraction of 10,000 resamples where random timing's median
    forward return is below the signal's median."""
    s = np.asarray(signal_rets, dtype=float)
    a = np.asarray(all_rets, dtype=float)
    n = len(s)
    if n < 2 or len(a) < n:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(s))
    draws = rng.choice(a, size=(N_BOOT, n), replace=True)
    meds = np.median(draws, axis=1)
    return round(float((meds < sig_med).mean()), 4)


def bootstrap_p_pooled(per_ticker_signal, per_ticker_all, seed=42):
    """Stratified pooled bootstrap, vectorized: per ticker draw an
    (N_BOOT, n_t) matrix, concatenate across tickers, median over axis 1.
    P = fraction below the pooled signal median."""
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values()
                          if len(v) > 0])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items() if len(v) > 0]
    mats = [rng.choice(np.asarray(per_ticker_all[t], dtype=float),
                       size=(N_BOOT, n), replace=True)
            for t, n in counts]
    meds = np.median(np.concatenate(mats, axis=1), axis=1)
    return round(float((meds < sig_med).mean()), 4)


def verdict(p, oos_med, uncond_med, n):
    if oos_med is None or uncond_med is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and oos_med > uncond_med and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or oos_med < uncond_med:
        return "FAIL"
    return "INCONCLUSIVE"


def third_fridays(start, end):
    out = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        c = calendar.monthcalendar(y, m)
        fridays = [week[4] for week in c if week[4] != 0]
        out.append(date(y, m, fridays[2]))
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return [d for d in out if start <= d <= end]


def main():
    data = yf.download(TICKERS, period="11y", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    per_ticker = {}
    pooled_sig = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_all = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_sig_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    pooled_all_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    for t in TICKERS:
        try:
            close = data[(t, "Close")].dropna()
            high = data[(t, "High")].dropna()
        except KeyError:
            print(f"{t}: no data")
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        high.index = pd.to_datetime(high.index).tz_localize(None)
        close, high = close.align(high, join="inner")
        logret = np.log(close / close.shift(1))
        sigma30 = logret.rolling(30).std() * np.sqrt(252)
        exps = third_fridays(date(2016, 1, 1), date(2026, 11, 30))
        entries = []
        for e in exps:
            e_ts = pd.Timestamp(e)
            anchor = e_ts - pd.Timedelta(days=21)
            a_pos = close.index.searchsorted(anchor, side="right") - 1
            if a_pos < 31:
                continue
            s_a = float(sigma30.iloc[a_pos])
            if np.isnan(s_a):
                continue
            level = float(close.iloc[a_pos]) * (1 - 0.8 * s_a * np.sqrt(21 / 365))
            e_pos = close.index.searchsorted(e_ts, side="right") - 1
            for i in range(a_pos + 1, min(e_pos + 1, len(close))):
                if float(close.iloc[i]) <= level:
                    entries.append((i, close.index[i]))
                    break
        sig = {h: {"is": [], "oos": []} for h in HORIZONS}
        allr = {h: {"is": [], "oos": []} for h in HORIZONS}
        for i, d in entries:
            b = "is" if d < SPLIT else "oos"
            for h in HORIZONS:
                j = i + h
                if j < len(close):
                    r = float(close.iloc[j] / close.iloc[i] - 1) - COST
                    sig[h][b].append(r)
                    pooled_sig[h][b].append(r)
                    pooled_sig_by_t[h][b][t] = sig[h][b]
        for h in HORIZONS:
            for i in range(len(close) - h):
                b = "is" if close.index[i] < SPLIT else "oos"
                r = float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                allr[h][b].append(r)
                pooled_all[h][b].append(r)
            pooled_all_by_t[h]["is"][t] = allr[h]["is"]
            pooled_all_by_t[h]["oos"][t] = allr[h]["oos"]
        n_years = (close.index[-1] - close.index[0]).days / 365.25
        bh = float((close.iloc[-1] / close.iloc[0]) ** (1 / n_years) - 1)
        per_ticker[t] = {
            "first_bar": str(close.index[0].date()),
            "last_bar": str(close.index[-1].date()),
            "buy_hold_cagr_pct": round(bh * 100, 2),
            "entries": len(entries),
            "by_horizon": {},
        }
        for h in HORIZONS:
            for b in ("is", "oos"):
                s, a = sig[h][b], allr[h][b]
                st, at = fwd_stats(s), fwd_stats(a)
                p = bootstrap_p(s, a)
                x1 = int((pd.Series(s) > 0).sum()) if s else 0
                x2 = int((pd.Series(a) > 0).sum()) if a else 0
                per_ticker[t]["by_horizon"][f"{h}d_{b}"] = {
                    "signal": st, "random": at, "up_down_signal": up_down(s),
                    "up_down_random": up_down(a),
                    "confidence_P": p,
                    "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
                }

    signals = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = pooled_sig[h][b], pooled_all[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p_pooled(pooled_sig_by_t[h][b], pooled_all_by_t[h][b])
            x1 = int((pd.Series(s) > 0).sum()) if s else 0
            x2 = int((pd.Series(a) > 0).sum()) if a else 0
            entry = {
                "signal": st, "random": at, "up_down_signal": up_down(s),
                "up_down_random": up_down(a), "confidence_P": p,
                "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
            }
            if b == "oos":
                entry["verdict"] = verdict(
                    p, st["median_pct"], at["median_pct"], st["n"])
            signals[f"{h}d_{b}"] = entry

    out = {
        "suite": "options-flow",
        "signal": "straddle_proxy",
        "spec": "Straddle-low proxy entry (0.8 * 30d realized vol * sqrt(T)), "
                "monthly expiries, anchor E-21d. Horizons 21/42/63 trading "
                "days. 5 bps cost on signal and random returns. "
                "IS < 2022-01-01, OOS >= 2022-01-01.",
        "label": "PROXY — realized-vol proxy of the straddle, NOT actual "
                 "options prices. Historical options chains are paid data.",
        "caveats": [
            "Hindsight: the 30-name universe is today's liquid leaders, "
            "not a point-in-time universe — backtested returns are inflated "
            "vs what a 2016 picker would have held.",
            "Random timing = buying the same stock on a random day, same "
            "horizon, net of the same 5 bps cost.",
        ],
        "verdict_rule": "PASS if P >= 0.95 AND OOS median > random median "
                        "AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < "
                        "random median. Else INCONCLUSIVE.",
        "signals": signals,
        "per_ticker": per_ticker,
    }
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "straddle-proxy-backtest-2026-12-12.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    print(f"{'hor':>4} {'split':>4} {'n':>4} {'sig_med%':>8} "
          f"{'rnd_med%':>8} {'P':>6} {'verdict':>12}")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = signals[f"{h}d_{b}"]
            v = e.get("verdict", "-")
            print(f"{h:>4} {b:>4} {e['signal']['n']:>4} "
                  f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                  f"{v:>12}")
    # chart: pooled OOS median, signal vs random
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = [f"{h}d" for h in HORIZONS]
        sig_m = [signals[f"{h}d_oos"]["signal"]["median_pct"] for h in HORIZONS]
        rnd_m = [signals[f"{h}d_oos"]["random"]["median_pct"] for h in HORIZONS]
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(x - 0.2, sig_m, 0.4, label="signal (straddle proxy)")
        ax.bar(x + 0.2, rnd_m, 0.4, label="random timing")
        ax.set_xticks(x, labels)
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Straddle proxy vs random timing (OOS, 30 names)")
        ax.legend()
        imgdir = os.path.join(here, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "straddle-proxy-oos-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved.")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
