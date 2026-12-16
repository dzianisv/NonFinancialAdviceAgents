"""Suite 7 (lynch-agent-walkforward) — scorer.

Scores the 120 monthly Lynch-agent verdicts (runs/<run>/verdicts/)
against forward prices. Written AFTER the verdicts landed, per SPEC §12.
Usage: PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 test.py [run-dir]  (default runs/2026-12-16, the
v2 book-faithful run; pass runs/2026-12-12 to reproduce the v1 score).

PRICE CONVENTION (v2, 2026-12-16): split-adjusted, dividend-UNadjusted
close (yfinance auto_adjust=False) — the IDENTICAL series the bundle
builder writes as price.close / entry_price. Forward returns are price
returns, dividends excluded, 5 bps cost on top, for signal and random
timing alike. (v1 scored with auto_adjust=True against raw bundle
prices: 348/360 entry prices mismatched the scorer series.)

Spec (backtests/lynch-agent-walkforward/README.md §10):
- Signal = BUY verdicts, entry at the month-end close (bundle price.close).
- Forward returns 21/42/63 trading days from the month-end close, net of
  5 bps. Benchmark = buying the same stock on a random day, same horizon.
- Confidence = bootstrap probability the signal helped: 10,000 resamples
  of N random entry dates (same ticker/horizon), batched in groups of
  1,000 (suite 2 OOM-killed once on the pooled bootstrap — batch).
  P = fraction where random timing's median forward return is below the
  signal's. Pooled P is stratified by ticker.
- Plus win-rate (two-proportion test vs unconditional) and up/down
  (% positive, % negative, median move — signal vs random, per horizon).
- IS < 2022-01-01 / OOS >= 2022-01-01; OOS is the headline.
- Verdict (OOS): PASS if P >= 0.95 AND OOS median > unconditional median
  AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < unconditional median.
  Else INCONCLUSIVE. n < 20 OOS can never PASS.
- Negative control: score the DON'T BUY names the same way. If DON'T
  BUYs also beat random timing, the filter does not discriminate.
- Regimes: OOS metrics split by signal-date regime — 2020 COVID crash,
  2022 bear, 2023-24 bull, 2025 drawdown.
- Stress: (a) double the cost to 10 bps; (b) buy at the close one trading
  day after month-end (fill delay).

Notes:
- Forward windows that run past the last available bar are dropped
  (recorded in `dropped`). As of the Dec 12, 2026 run, the Nov 2026
  month-end has no complete forward window at any horizon, and Oct/Sep
  2026 lose the longer horizons — the last signal months are censored,
  not scored as zero.
- Hindsight caveat (SPEC §1): the 30-name universe is today's liquid
  leaders, not a point-in-time universe. Returns are inflated by
  survivorship; the verdict is about relative edge (signal vs random
  timing on the same names), not about an investable universe.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
import yfinance as yf

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_DIR = (sys.argv[1] if len(sys.argv) > 1
           else os.path.join(HERE, "runs", "2026-12-16"))
if not os.path.isabs(RUN_DIR):
    RUN_DIR = os.path.join(HERE, RUN_DIR)
VERDICTS_DIR = os.path.join(RUN_DIR, "verdicts")
BUNDLES_DIR = os.path.join(RUN_DIR, "bundles")

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000
BOOT_BATCH = 1000

# Regime windows by SIGNAL month-end date (SPEC §10).
REGIMES = {
    "2020_covid_crash": ("2020-02-01", "2020-04-30"),
    "2022_bear": ("2022-01-01", "2022-12-31"),
    "2023_24_bull": ("2023-01-01", "2024-12-31"),
    "2025_26": ("2025-01-01", "2026-11-30"),
}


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


def bootstrap_p_pooled(per_ticker_signal, per_ticker_all, seed=42):
    """Stratified pooled bootstrap, batched in groups of BOOT_BATCH
    resamples (SPEC §10; suite 2 OOM-killed once on the pooled bootstrap).
    P = fraction of resamples where the random-timing median is below the
    signal median."""
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values()
                          if len(v) > 0]) if any(
                              len(v) > 0 for v in per_ticker_signal.values()) \
        else np.array([])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items()
              if len(v) > 0]
    below = 0
    done = 0
    while done < N_BOOT:
        b = min(BOOT_BATCH, N_BOOT - done)
        mats = [rng.choice(np.asarray(per_ticker_all[t], dtype=float),
                           size=(b, n), replace=True)
                for t, n in counts]
        meds = np.median(np.concatenate(mats, axis=1), axis=1)
        below += int((meds < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def verdict(p, oos_med, uncond_med, n):
    if oos_med is None or uncond_med is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and oos_med > uncond_med and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or oos_med < uncond_med:
        return "FAIL"
    return "INCONCLUSIVE"


def regime_of(month_end):
    for name, (lo, hi) in REGIMES.items():
        if pd.Timestamp(lo) <= month_end <= pd.Timestamp(hi):
            return name
    return None


def main():
    # ---- load verdicts -------------------------------------------------
    signals = []  # (ticker, month_end, verdict)
    for fn in sorted(os.listdir(VERDICTS_DIR)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(VERDICTS_DIR, fn)) as f:
            d = json.load(f)
        me = pd.Timestamp(d["month_end"])
        for v in d["verdicts"]:
            signals.append((v["ticker"], me, v["verdict"]))
    n_buy = sum(1 for _, _, v in signals if v == "BUY")
    n_dont = sum(1 for _, _, v in signals if v == "DON'T BUY")
    print(f"verdicts: {len(signals)} (BUY {n_buy}, DON'T BUY {n_dont})")
    # ---- integrity verification (never alters a verdict) ---------------
    vfiles = sorted(f for f in os.listdir(VERDICTS_DIR) if f.endswith(".json"))
    verify = {"verdict_files": len(vfiles), "entries_per_file_ok": 0,
              "entry_price_mismatches_vs_bundle": 0, "total_entries": 0,
              "press_gap_total": 0, "press_gap_buy": 0}
    for fn in vfiles:
        d = json.load(open(os.path.join(VERDICTS_DIR, fn)))
        b = json.load(open(os.path.join(BUNDLES_DIR, fn)))
        if len(d["verdicts"]) == 30 and len({v["ticker"] for v in d["verdicts"]}) == 30:
            verify["entries_per_file_ok"] += 1
        for v in d["verdicts"]:
            verify["total_entries"] += 1
            if v.get("press_gap"):
                verify["press_gap_total"] += 1
                if v["verdict"] == "BUY":
                    verify["press_gap_buy"] += 1
            be = b["names"][v["ticker"]]["price"]["entry_price"]
            if v.get("entry") is None or abs(v["entry"] - be) > 1e-9 * max(1.0, abs(be)):
                verify["entry_price_mismatches_vs_bundle"] += 1
    print("verify:", verify)

    # ---- prices --------------------------------------------------------
    # auto_adjust=False: split-adjusted, dividend-unadjusted — the
    # bundle price series (see module docstring). Never True here.
    data = yf.download(TICKERS + ["SPY"], start="2016-01-01", interval="1d",
                       auto_adjust=False, progress=False, group_by="ticker")
    closes = {}
    last_bar = None
    for t in TICKERS + ["SPY"]:
        try:
            close = data[(t, "Close")].dropna()
        except KeyError:
            print(f"{t}: no data")
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        closes[t] = close
        if last_bar is None or close.index[-1] > last_bar:
            last_bar = close.index[-1]
    print(f"last available bar: {last_bar.date()}")
    # cache closes for auditability
    pd.DataFrame(closes).to_csv(os.path.join(RUN_DIR, "closes_cache.csv"))

    def entry_index(t, month_end):
        """Index of the last trading day <= month-end."""
        idx = closes[t].index
        pos = idx.searchsorted(month_end, side="right") - 1
        return pos if pos >= 0 else None

    def fwd_ret(t, i, h, cost=COST, delay=0):
        j = i + delay
        if j + h >= len(closes[t]):
            return None
        return float(closes[t].iloc[j + h] / closes[t].iloc[j] - 1) - cost

    # ---- random-timing universes (all entry dates, per ticker/horizon) -
    allr = {h: {"is": [], "oos": []} for h in HORIZONS}
    allr_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    for t in TICKERS:
        for h in HORIZONS:
            for b in ("is", "oos"):
                allr_by_t[h][b][t] = []
            for i in range(len(closes[t]) - h):
                b = "is" if closes[t].index[i] < SPLIT else "oos"
                r = float(closes[t].iloc[i + h] / closes[t].iloc[i] - 1) - COST
                allr[h][b].append(r)
                allr_by_t[h][b][t].append(r)

    # ---- signal returns ------------------------------------------------
    def score(signal_list, cost=COST, delay=0):
        """signal_list: list of (ticker, month_end). Returns per-horizon
        dicts of IS/OOS signal returns, per-ticker breakdown, dropped."""
        sig = {h: {"is": [], "oos": []} for h in HORIZONS}
        sig_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
        dropped = {h: 0 for h in HORIZONS}
        for t, me in signal_list:
            i = entry_index(t, me)
            if i is None:
                for h in HORIZONS:
                    dropped[h] += 1
                continue
            b = "is" if me < SPLIT else "oos"
            for h in HORIZONS:
                r = fwd_ret(t, i, h, cost=cost, delay=delay)
                if r is None:
                    dropped[h] += 1
                    continue
                sig[h][b].append(r)
                sig_by_t[h][b].setdefault(t, []).append(r)
        return sig, sig_by_t, dropped

    buy_signals = [(t, me) for t, me, v in signals if v == "BUY"]
    dont_signals = [(t, me) for t, me, v in signals if v == "DON'T BUY"]
    buy_sig, buy_by_t, buy_dropped = score(buy_signals)
    dont_sig, dont_by_t, dont_dropped = score(dont_signals)

    def horizon_entry(sig, sig_by_t, h, b, label):
        s = sig[h][b]
        a = allr[h][b]
        st, at = fwd_stats(s), fwd_stats(a)
        p = bootstrap_p_pooled(sig_by_t[h][b], allr_by_t[h][b])
        x1 = int((pd.Series(s) > 0).sum()) if s else 0
        x2 = int((pd.Series(a) > 0).sum()) if a else 0
        e = {"signal": st, "random": at,
             "up_down_signal": up_down(s), "up_down_random": up_down(a),
             "confidence_P": p,
             "win_rate_z": two_prop_z(x1, len(s), x2, len(a))}
        if b == "oos":
            e["verdict"] = verdict(p, st["median_pct"], at["median_pct"],
                                   st["n"])
        return e

    results = {"buy": {}, "dont_buy_negative_control": {}}
    for h in HORIZONS:
        for b in ("is", "oos"):
            results["buy"][f"{h}d_{b}"] = horizon_entry(
                buy_sig, buy_by_t, h, b, "buy")
            results["dont_buy_negative_control"][f"{h}d_{b}"] = horizon_entry(
                dont_sig, dont_by_t, h, b, "dont")
    results["dropped_forward_window_incomplete"] = {
        "buy": buy_dropped, "dont_buy": dont_dropped}

    # ---- per-ticker OOS 42d (BUY) --------------------------------------
    per_ticker = {}
    for t in TICKERS:
        ts = [(me) for (tt, me, v) in signals
              if tt == t and v == "BUY" and me >= SPLIT]
        s = buy_by_t[42]["oos"].get(t, [])
        a = allr_by_t[42]["oos"].get(t, [])
        per_ticker[t] = {
            "oos_buy_signals": len(ts),
            "signal_42d": fwd_stats(s),
            "random_42d": fwd_stats(a),
            "confidence_P_42d": bootstrap_p_pooled(
                {t: s}, {t: a}) if len(s) >= 2 else None,
        }

    # ---- regimes (OOS BUY signals, by signal month) --------------------
    regimes = {}
    for name in REGIMES:
        reg_signals = [(t, me) for t, me in buy_signals
                       if regime_of(me) == name]
        # Regimes do not cross the IS/OOS split: 2020 COVID is IS, the
        # rest are OOS. Score each regime against the random universe of
        # its own split.
        bucket = "is" if pd.Timestamp(REGIMES[name][1]) < SPLIT else "oos"
        rsig, rby_t, rdrop = score(reg_signals)
        entry = {}
        for h in HORIZONS:
            s = rsig[h][bucket]
            a = allr[h][bucket]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p_pooled(rby_t[h][bucket], allr_by_t[h][bucket])
            entry[f"{h}d"] = {"signal": st, "random": at,
                              "confidence_P": p, "n_signals": len(reg_signals),
                              "split": bucket}
        regimes[name] = entry

    # ---- stress --------------------------------------------------------
    stress = {}
    sig10, _, drop10 = score(buy_signals, cost=0.0010)
    sigd, _, dropd = score(buy_signals, delay=1)
    for label, ss in (("cost_10bps", sig10), ("fill_delay_1d", sigd)):
        stress[label] = {}
        for h in HORIZONS:
            s = ss[h]["oos"]
            a = allr[h]["oos"]
            st, at = fwd_stats(s), fwd_stats(a)
            stress[label][f"{h}d_oos"] = {
                "signal": st, "random": at,
                "verdict": verdict(None, st["median_pct"],
                                   at["median_pct"], st["n"])
                if st["median_pct"] is not None else "INCONCLUSIVE"}
    stress["dropped"] = {"cost_10bps": drop10, "fill_delay_1d": dropd}

    n_buy_press_gap = sum(
        1 for fn in sorted(os.listdir(VERDICTS_DIR))
        if fn.endswith(".json")
        for v in json.load(open(os.path.join(VERDICTS_DIR, fn)))["verdicts"]
        if v["verdict"] == "BUY" and v.get("press_gap"))

    # ---- equity curves + beta/alpha ------------------------------------
    # Strategy rule (explicit): at each month-end close, rebalance to an
    # equal-weight basket of that month's BUY names; hold to the next
    # month-end close; 5 bps cost charged on each monthly rebalance
    # (full-basket turnover assumption). No BUYs in a month -> cash (0%).
    # Benchmarks over the identical month-end points: (a) buy-and-hold
    # equal-weight 30-name universe bought at the first month-end, never
    # rebalanced; (b) SPY price return (auto_adjust=False, same series
    # convention). Curve points: first signal month-end .. last signal
    # month-end (the final month's basket has no complete holding period).
    month_ends = sorted({me for _, me, _ in signals})
    buys_by_month = {me: [t for t, m, v in signals if m == me and v == "BUY"]
                     for me in month_ends}

    def close_at(t, me):
        i = entry_index(t, me)
        return float(closes[t].iloc[i])

    strat_m, spy_m, period_starts = [], [], []
    for a, b in zip(month_ends[:-1], month_ends[1:]):
        names = buys_by_month[a]
        if names:
            r = float(np.mean([close_at(t, b) / close_at(t, a) - 1
                               for t in names])) - COST
        else:
            r = 0.0
        strat_m.append(r)
        spy_m.append(close_at("SPY", b) / close_at("SPY", a) - 1)
        period_starts.append(a)
    strat_curve = np.concatenate([[1.0], np.cumprod(1 + np.array(strat_m))])
    spy_curve = np.array([close_at("SPY", me) / close_at("SPY", month_ends[0])
                          for me in month_ends])
    bh_curve = np.array([float(np.mean(
        [close_at(t, me) / close_at(t, month_ends[0]) for t in TICKERS]))
        for me in month_ends])

    def curve_stats(curve, monthly=None):
        yrs = (len(curve) - 1) / 12.0
        peak = np.maximum.accumulate(curve)
        out_c = {"end_value_per_1": round(float(curve[-1]), 3),
                 "cagr_pct": round(float(curve[-1] ** (1 / yrs) - 1) * 100, 2),
                 "max_drawdown_month_end_pct": round(
                     float((curve / peak - 1).min()) * 100, 1)}
        if monthly is not None and len(monthly) > 2:
            out_c["ann_vol_pct"] = round(
                float(np.std(monthly, ddof=1) * math.sqrt(12)) * 100, 1)
        return out_c

    def beta_alpha(mask):
        x = np.array(spy_m)[mask]; y = np.array(strat_m)[mask]
        if len(x) < 3:
            return {"n_months": int(len(x))}
        beta, alpha = np.polyfit(x, y, 1)
        resid = y - (alpha + beta * x)
        return {"n_months": int(len(x)), "beta_vs_spy": round(float(beta), 3),
                "alpha_monthly_pct": round(float(alpha) * 100, 3),
                "alpha_annualized_pct": round(
                    float((1 + alpha) ** 12 - 1) * 100, 2),
                "corr": round(float(np.corrcoef(x, y)[0, 1]), 3),
                "resid_vol_ann_pct": round(
                    float(np.std(resid, ddof=1) * math.sqrt(12)) * 100, 1)}

    # Diagnostics (same monthly-rebalance rule): all-30 EW basket and
    # DON'T-BUY basket — isolates selection from rebalance/concentration.
    def basket_curve(names_by_month):
        ms = []
        for a, b in zip(month_ends[:-1], month_ends[1:]):
            names = names_by_month[a]
            ms.append(float(np.mean([close_at(t, b) / close_at(t, a) - 1
                                     for t in names])) - COST if names else 0.0)
        return np.concatenate([[1.0], np.cumprod(1 + np.array(ms))]), ms
    ew30_curve, ew30_m = basket_curve({me: TICKERS for me in month_ends})
    dont_curve, dont_m = basket_curve(
        {me: [t for t, m, v in signals if m == me and v == "DON'T BUY"]
         for me in month_ends})

    full_mask = np.ones(len(strat_m), dtype=bool)
    oos_mask = np.array([a >= SPLIT for a in period_starts])
    oos_i = next(i for i, me in enumerate(month_ends) if me >= SPLIT) - 1
    equity = {
        "rule": "monthly rebalance at month-end close to equal-weight "
                "current BUY basket, hold to next month-end, 5 bps per "
                "rebalance; cash if no BUYs",
        "points": [str(month_ends[0].date()), str(month_ends[-1].date())],
        "n_monthly_periods": len(strat_m),
        "buys_per_month_min_max_mean": [int(min(len(v) for v in buys_by_month.values())),
                                        int(max(len(v) for v in buys_by_month.values())),
                                        round(float(np.mean([len(v) for v in buys_by_month.values()])), 2)],
        "strategy": curve_stats(strat_curve, strat_m),
        "spy": curve_stats(spy_curve, spy_m),
        "universe_buy_hold_ew30": curve_stats(bh_curve),
        "diagnostic_universe_monthly_rebalanced_ew30": curve_stats(ew30_curve, ew30_m),
        "diagnostic_dont_buy_basket_monthly": curve_stats(dont_curve, dont_m),
        "oos_from_2021_12_month_end": {
            "strategy_end_per_1": round(float(strat_curve[-1] / strat_curve[oos_i]), 3),
            "spy_end_per_1": round(float(spy_curve[-1] / spy_curve[oos_i]), 3),
            "universe_buy_hold_end_per_1": round(float(bh_curve[-1] / bh_curve[oos_i]), 3),
            "ew30_monthly_end_per_1": round(float(ew30_curve[-1] / ew30_curve[oos_i]), 3),
            "dont_buy_basket_end_per_1": round(float(dont_curve[-1] / dont_curve[oos_i]), 3)},
        "beta_alpha_full": beta_alpha(full_mask),
        "beta_alpha_oos": beta_alpha(oos_mask),
        "monthly_returns": [
            {"period_start_month_end": str(a.date()),
             "strategy_pct": round(float(r) * 100, 3),
             "spy_pct": round(float(x) * 100, 3),
             "n_buys": len(buys_by_month[a])}
            for a, r, x in zip(period_starts, strat_m, spy_m)],
    }
    print("equity:", {k: equity[k] for k in
                      ("strategy", "spy", "universe_buy_hold_ew30",
                       "oos_from_2021_12_month_end", "beta_alpha_full",
                       "beta_alpha_oos")})

    out = {
        "suite": "lynch-agent-walkforward",
        "run": os.path.relpath(RUN_DIR, HERE),
        "price_convention": "split-adjusted, dividend-unadjusted close "
                            "(yfinance auto_adjust=False), identical to "
                            "bundle price.close/entry_price",
        "signal": "monthly Lynch-agent BUY verdicts (120 months, "
                  "Dec 2016-Nov 2026), entry at month-end close. "
                  "Horizons 21/42/63 trading days. 5 bps cost on signal "
                  "and random returns. IS < 2022-01-01, OOS >= 2022-01-01.",
        "verdict_rule": "PASS if P >= 0.95 AND OOS median > random median "
                        "AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < "
                        "random median. Else INCONCLUSIVE.",
        "counts": {"verdicts": len(signals), "buy": n_buy,
                   "dont_buy": n_dont,
                   "buy_is": sum(1 for _, me, v in signals
                                 if v == "BUY" and me < SPLIT),
                   "buy_oos": sum(1 for _, me, v in signals
                                  if v == "BUY" and me >= SPLIT),
                   "buy_with_press_gap": n_buy_press_gap,
                   "buy_rate_pct": round(100 * n_buy / len(signals), 2),
                   "press_gap_share_all_pct": round(
                       100 * verify["press_gap_total"] / len(signals), 1),
                   "press_gap_share_buy_pct": round(
                       100 * verify["press_gap_buy"] / n_buy, 1) if n_buy else None},
        "verification": verify,
        "last_available_bar": str(last_bar.date()),
        "caveats": [
            "Hindsight: the 30-name universe is today's liquid leaders, "
            "not a point-in-time universe — backtested returns are inflated "
            "vs what a 2016 picker would have held.",
            "Random timing = buying the same stock on a random day, same "
            "horizon, net of the same 5 bps cost.",
            "Forward windows running past the last available bar are "
            "dropped (see dropped_forward_window_incomplete) — the last "
            "signal months are censored, not scored as zero.",
            f"{n_buy_press_gap} of {n_buy} BUY verdicts carry "
            "press_gap=true (GDELT tier-2 press not fetched); the news "
            "leg for those rests on 8-Ks only per SPEC v2.",
        ],
        "results": results,
        "per_ticker_oos_42d_buy": per_ticker,
        "regimes_buy": regimes,
        "stress_oos_buy": stress,
        "equity": equity,
    }
    path = os.path.join(RUN_DIR, "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)

    print(f"{'leg':>6} {'hor':>4} {'split':>4} {'n':>4} {'sig_med%':>8} "
          f"{'rnd_med%':>8} {'P':>6} {'verdict':>12}")
    for leg in ("buy", "dont_buy_negative_control"):
        for h in HORIZONS:
            for b in ("is", "oos"):
                e = results[leg][f"{h}d_{b}"]
                v = e.get("verdict", "-")
                sm = e["signal"]["median_pct"]
                print(f"{leg[:6]:>6} {h:>4} {b:>4} {e['signal']['n']:>4} "
                      f"{sm if sm is not None else '-':>8} "
                      f"{e['random']['median_pct']:>8} "
                      f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                      f"{v:>12}")
    print("dropped (forward window incomplete):", results["dropped_forward_window_incomplete"])
    for name, reg in regimes.items():
        for h in HORIZONS:
            e = reg[f"{h}d"]
            print(f"regime {name} {h}d n={e['signal']['n']} "
                  f"sig_med={e['signal']['median_pct']} "
                  f"rnd_med={e['random']['median_pct']} P={e['confidence_P']}")
    for label, st in stress.items():
        if label == "dropped":
            continue
        for h in HORIZONS:
            e = st[f"{h}d_oos"]
            print(f"stress {label} {h}d n={e['signal']['n']} "
                  f"sig_med={e['signal']['median_pct']} "
                  f"rnd_med={e['random']['median_pct']} {e['verdict']}")

    # ---- chart: equity curves, one timeline (log scale) ----------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(10, 5.5))
        xs = [me.to_pydatetime() for me in month_ends]
        ax.plot(xs, strat_curve, label=f"Lynch BUY basket, monthly rebalance "
                f"(end {strat_curve[-1]:.2f}x)", linewidth=1.8)
        ax.plot(xs, bh_curve, label=f"30-name universe buy-and-hold EW "
                f"(end {bh_curve[-1]:.2f}x)", linewidth=1.4)
        ax.plot(xs, spy_curve, label=f"S&P 500 (SPY) "
                f"(end {spy_curve[-1]:.2f}x)", linewidth=1.4)
        ax.axvline(pd.Timestamp("2022-01-01"), color="grey", linestyle="--",
                   linewidth=1)
        ax.text(pd.Timestamp("2022-02-01"), 1.15, "OOS ->", color="grey")
        ax.set_yscale("log")
        ax.set_ylabel("growth of $1 (log scale, price return, div excluded)")
        ax.set_title("Suite 7 Lynch-agent walk-forward: strategy vs "
                     "universe buy-and-hold vs S&P 500")
        ax.grid(True, which="both", alpha=0.25)
        ax.legend(loc="upper left")
        imgdir = os.path.join(HERE, "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "chart.webp"), dpi=130,
                    bbox_inches="tight")
        print("chart saved:", os.path.join(imgdir, "chart.webp"))
    except Exception as e:
        print(f"chart skipped: {e}")

if __name__ == "__main__":
    main()
