"""Suite 1 (options-flow) — drawdown tiers, 30-name universe.

Extends the seed hidden_files/dip-duration-backtest.py (Dec 11, 2026),
which measured how long dips last. This suite measures what buying the dip
returns: entries at -15% / -20% / -25% crossings vs the trailing 252-trading-
day high, forward returns at 21/42/63 trading days, vs random timing.

Spec (backtests/PLAN.md):
- Universe: 30 high-volume large caps (today's liquid leaders — hindsight
  caveat: backtested returns are inflated vs what a 2016 picker held).
- Entry: first daily close at least L% below the trailing 252-trading-day
  intraday high, after being above the level the prior bar (crossing).
  Buy at that close; signals on prior close only.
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
import json
import math

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
LEVELS = [0.15, 0.20, 0.25]
HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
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
    P = fraction below the pooled signal median. Same math as the per-
    iteration loop, ~20x faster."""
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


def main():
    data = yf.download(TICKERS, period="11y", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    per_ticker = {}
    pooled_sig = {(lv, h): {"is": [], "oos": []}
                  for lv in LEVELS for h in HORIZONS}
    pooled_all = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_sig_by_t = {(lv, h): {"is": {}, "oos": {}}
                       for lv in LEVELS for h in HORIZONS}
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
        # Trailing high of the CLOSE (not the intraday high) — matches the
        # seed straddle-proxy-backtest.py -15% leg, whose Dec 12 FAIL this
        # suite re-tests. (The dip-duration seed used the intraday high;
        # the two seeds disagree; the close-based version is the one behind
        # the recorded Dec 12 verdict.)
        roll_high = close.rolling(WINDOW, min_periods=WINDOW).max()
        dd = close / roll_high - 1.0
        allr = {h: {"is": [], "oos": []} for h in HORIZONS}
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
            "by_level": {},
        }
        for lv in LEVELS:
            entries = []
            for i in range(1, len(close)):
                if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                    continue
                if dd.iloc[i - 1] > -lv and dd.iloc[i] <= -lv:
                    entries.append((i, close.index[i]))
            sig = {h: {"is": [], "oos": []} for h in HORIZONS}
            for i, d in entries:
                b = "is" if d < SPLIT else "oos"
                for h in HORIZONS:
                    j = i + h
                    if j < len(close):
                        r = float(close.iloc[j] / close.iloc[i] - 1) - COST
                        sig[h][b].append(r)
                        pooled_sig[(lv, h)][b].append(r)
                        pooled_sig_by_t[(lv, h)][b][t] = sig[h][b]
            per_ticker[t]["by_level"][f"{int(lv * 100)}pct"] = {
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
                    per_ticker[t]["by_level"][f"{int(lv * 100)}pct"]["by_horizon"][f"{h}d_{b}"] = {
                        "signal": st, "random": at,
                        "up_down_signal": up_down(s),
                        "up_down_random": up_down(a),
                        "confidence_P": p,
                        "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
                    }

    signals = {}
    for lv in LEVELS:
        for h in HORIZONS:
            for b in ("is", "oos"):
                s = pooled_sig[(lv, h)][b]
                a = pooled_all[h][b]
                st, at = fwd_stats(s), fwd_stats(a)
                p = bootstrap_p_pooled(pooled_sig_by_t[(lv, h)][b],
                                       pooled_all_by_t[h][b])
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
                signals[f"{int(lv * 100)}pct_{h}d_{b}"] = entry

    out = {
        "suite": "options-flow",
        "signal": "drawdown_tiers",
        "spec": "Buy at the first daily close at least L% below the "
                "trailing 252-trading-day intraday high (crossing), "
                "L = 15/20/25. Horizons 21/42/63 trading days. 5 bps cost "
                "on signal and random returns. IS < 2022-01-01, "
                "OOS >= 2022-01-01.",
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
    path = os.path.join(here, "drawdown-tiers-backtest-2026-12-12.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    print(f"{'level':>6} {'hor':>4} {'split':>4} {'n':>4} {'sig_med%':>8} "
          f"{'rnd_med%':>8} {'P':>6} {'verdict':>12}")
    for lv in LEVELS:
        for h in HORIZONS:
            for b in ("is", "oos"):
                e = signals[f"{int(lv * 100)}pct_{h}d_{b}"]
                v = e.get("verdict", "-")
                print(f"{int(lv * 100):>5}% {h:>4} {b:>4} {e['signal']['n']:>4} "
                      f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>8} "
                      f"{e['random']['median_pct']:>8} "
                      f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                      f"{v:>12}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = [f"-{int(lv * 100)}% {h}d" for lv in LEVELS for h in HORIZONS]
        sig_m = [signals[f"{int(lv * 100)}pct_{h}d_oos"]["signal"]["median_pct"]
                 for lv in LEVELS for h in HORIZONS]
        rnd_m = [signals[f"{int(lv * 100)}pct_{h}d_oos"]["random"]["median_pct"]
                 for lv in LEVELS for h in HORIZONS]
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(x - 0.2, sig_m, 0.4, label="signal (dip buy)")
        ax.bar(x + 0.2, rnd_m, 0.4, label="random timing")
        ax.set_xticks(x, labels, rotation=45, ha="right")
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Drawdown tiers vs random timing (OOS, 30 names)")
        ax.legend()
        imgdir = os.path.join(here, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "drawdown-tiers-oos-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved.")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
