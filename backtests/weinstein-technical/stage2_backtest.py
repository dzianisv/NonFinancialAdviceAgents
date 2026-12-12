"""Suite 3 (weinstein-technical) — stage-2 entry, 30-name universe.

Gap filled (PLAN.md: read the factor seeds first): value_factor_backtest
(price proxies for valuation), quality_factor_backtest (momentum + low-vol
portfolio), momentum_backtest (dual momentum on ETFs) — none of them tests
a per-ticker price-vs-moving-average stage-2 entry/exit rule with weekly
bars, point-in-time, vs random timing, under the plan's bootstrap verdict.
This script is the first to do so, using the canonical stage logic.

Rule (from analyst-weinstein/scripts/stage_check.py, never re-derived):
weekly bars are Friday closes (W-FRI resample); MA30 = 30-week rolling mean
of weekly closes; slope = MA30[w] / MA30[w-10] - 1; rising if slope > 0.5%
(FLAT_BAND = 0.005). Stage 2 = price above a rising MA30.
- Entry: first weekly close above a rising MA30 after the prior week's
  close was below its MA30. Buy at that Friday close (signals on prior
  close only).
- Exit: first weekly close below the MA30 after entry.
Headline entries are ALL weekly crossings (the literal rule as traded);
the sensitivity uses episode entries (>= 21 trading days since the
previous entry on the same ticker) to remove overlapping forward windows.

Spec (backtests/PLAN.md):
- Universe: 30 high-volume large caps (today's liquid leaders — hindsight
  caveat: backtested returns are inflated vs what a 2016 picker held).
- Horizons 21/42/63 trading days. Cost 5 bps per round trip (signal and
  random-timing returns both net of cost).
- Split: IS entries < 2022-01-01, OOS >= 2022-01-01. OOS is headline.
- Confidence: bootstrap, 10,000 resamples of N random entry dates (same
  ticker, same horizon), batched in groups of 1,000; P = fraction where
  random timing's median forward return is below the signal's median.
  Pooled P is stratified by ticker.
- Up/down: % positive, % negative, median move — signal vs random timing.
- Win-rate vs unconditional: two-proportion z-test.
- Verdict (OOS): PASS if P >= 0.95 AND OOS median > unconditional median
  AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < unconditional median.
  Else INCONCLUSIVE. Small n (< 20 OOS) can never PASS.
- Exit leg is descriptive only (no verdict): realized entry->exit return
  vs holding the same entries to 63d.
"""
import json
import math
import os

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
BOOT_BATCH = 1000
FLAT_BAND = 0.005
EPISODE_SEP_DAYS = 21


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
    forward return is below the signal's median. Batched in groups of
    1,000 resamples (suite 2 OOM-killed on the pooled bootstrap)."""
    s = np.asarray(signal_rets, dtype=float)
    a = np.asarray(all_rets, dtype=float)
    n = len(s)
    if n < 2 or len(a) < n:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(s))
    below = 0
    done = 0
    while done < N_BOOT:
        b = min(BOOT_BATCH, N_BOOT - done)
        draws = rng.choice(a, size=(b, n), replace=True)
        below += int((np.median(draws, axis=1) < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def bootstrap_p_pooled(per_ticker_signal, per_ticker_all, seed=42):
    """Stratified pooled bootstrap, batched: per ticker draw an
    (batch, n_t) matrix, concatenate across tickers, median over axis 1.
    P = fraction below the pooled signal median."""
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values()
                          if len(v) > 0])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items() if len(v) > 0]
    below = 0
    done = 0
    while done < N_BOOT:
        b = min(BOOT_BATCH, N_BOOT - done)
        mats = [rng.choice(np.asarray(per_ticker_all[t], dtype=float),
                           size=(b, n), replace=True)
                for t, n in counts]
        below += int((np.median(np.concatenate(mats, axis=1), axis=1)
                      < sig_med).sum())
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


def stage2_entries(weekly):
    """Weekly frame with Close + MA30 + slope. Returns list of (week_pos,
    friday_date) where the close crossed above a rising MA30 after being
    below it the prior week. Same definitions as stage_check.py."""
    w = weekly.copy()
    w["MA30"] = w["Close"].rolling(30).mean()
    w["slope"] = w["MA30"] / w["MA30"].shift(10) - 1
    w = w.dropna()
    entries = []
    for k in range(1, len(w)):
        price = float(w["Close"].iloc[k])
        ma = float(w["MA30"].iloc[k])
        slope = float(w["slope"].iloc[k])
        prev_price = float(w["Close"].iloc[k - 1])
        prev_ma = float(w["MA30"].iloc[k - 1])
        if price > ma and slope > FLAT_BAND and prev_price < prev_ma:
            entries.append((k, w.index[k]))
    return w, entries


def exit_week(weekly, entry_k):
    """First week after entry_k whose close is below its MA30.
    Returns (week_pos, friday_date) or None if never."""
    for k in range(entry_k + 1, len(weekly)):
        if float(weekly["Close"].iloc[k]) < float(weekly["MA30"].iloc[k]):
            return (k, weekly.index[k])
    return None


def episode_filter(entry_daily_pos, sep=EPISODE_SEP_DAYS):
    """Keep entries >= sep trading days after the previous kept entry."""
    kept = []
    last = None
    for i in sorted(entry_daily_pos):
        if last is None or i - last >= sep:
            kept.append(i)
            last = i
    return kept


def build_signals(sig, allr, pooled_sig, pooled_all, pooled_sig_by_t,
                  pooled_all_by_t, t, with_verdict):
    """Assemble the per-horizon stats dicts for one entry set."""
    out = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = sig[h][b], allr[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = (bootstrap_p_pooled(pooled_sig_by_t[h][b],
                                    pooled_all_by_t[h][b])
                 if t is None else bootstrap_p(s, a))
            x1 = int((pd.Series(s) > 0).sum()) if s else 0
            x2 = int((pd.Series(a) > 0).sum()) if a else 0
            entry = {
                "signal": st, "random": at, "up_down_signal": up_down(s),
                "up_down_random": up_down(a), "confidence_P": p,
                "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
            }
            if with_verdict and b == "oos":
                entry["verdict"] = verdict(
                    p, st["median_pct"], at["median_pct"], st["n"])
            out[f"{h}d_{b}"] = entry
    return out


def main():
    data = yf.download(TICKERS, start="2016-01-01", end="2026-12-13",
                       auto_adjust=True, progress=False, group_by="ticker")
    per_ticker = {}
    # headline (all crossings) + sensitivity (episode) pooled accumulators
    sets = ("all", "ep")
    pooled_sig = {s: {h: {"is": [], "oos": []} for h in HORIZONS} for s in sets}
    pooled_all = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_sig_by_t = {s: {h: {"is": {}, "oos": {}} for h in HORIZONS}
                       for s in sets}
    pooled_all_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    exit_pooled = {"is": [], "oos": []}
    exit_hold63 = {"is": [], "oos": []}
    exit_stats_pooled = {"is": {}, "oos": {}}

    for t in TICKERS:
        try:
            close = data[(t, "Close")].dropna()
        except KeyError:
            print(f"{t}: no data")
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        weekly = close.resample("W-FRI").last().dropna().to_frame("Close")
        w, entries = stage2_entries(weekly)
        # map each entry week to its daily position (Friday close)
        entry_daily = []
        for k, fri in entries:
            pos = close.index.searchsorted(fri, side="right") - 1
            if close.index[pos] != fri:
                continue
            entry_daily.append((pos, fri, k))
        ep_daily = episode_filter([p for p, _, _ in entry_daily])
        ep_set = set(ep_daily)

        sig = {s: {h: {"is": [], "oos": []} for h in HORIZONS} for s in sets}
        allr = {h: {"is": [], "oos": []} for h in HORIZONS}
        for pos, fri, k in entry_daily:
            b = "is" if fri < SPLIT else "oos"
            for h in HORIZONS:
                j = pos + h
                if j < len(close):
                    r = float(close.iloc[j] / close.iloc[pos] - 1) - COST
                    sig["all"][h][b].append(r)
                    pooled_sig["all"][h][b].append(r)
                    if pos in ep_set:
                        sig["ep"][h][b].append(r)
                        pooled_sig["ep"][h][b].append(r)
        for s in sets:
            for h in HORIZONS:
                for b in ("is", "oos"):
                    pooled_sig_by_t[s][h][b][t] = sig[s][h][b]
        for h in HORIZONS:
            for i in range(len(close) - h):
                b = "is" if close.index[i] < SPLIT else "oos"
                r = float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                allr[h][b].append(r)
                pooled_all[h][b].append(r)
            pooled_all_by_t[h]["is"][t] = allr[h]["is"]
            pooled_all_by_t[h]["oos"][t] = allr[h]["oos"]

        # exit leg (headline entries only): first weekly close below MA30
        ex_weeks, ex_rets, ex_hold63, ex_censored = [], [], [], 0
        for pos, fri, k in entry_daily:
            b = "is" if fri < SPLIT else "oos"
            ex = exit_week(w, k)
            if ex is None:
                ex_censored += 1
                continue
            ek, efri = ex
            epos = close.index.searchsorted(efri, side="right") - 1
            if close.index[epos] != efri:
                continue
            r = float(close.iloc[epos] / close.iloc[pos] - 1) - COST
            ex_weeks.append(ek - k)
            ex_rets.append(r)
            exit_pooled[b].append(r)
            j = pos + 63
            if j < len(close):
                ex_hold63.append(
                    float(close.iloc[j] / close.iloc[pos] - 1) - COST)
                exit_hold63[b].append(
                    float(close.iloc[j] / close.iloc[pos] - 1) - COST)
        for b in ("is", "oos"):
            pass  # pooled exit stats computed below from exit_pooled

        n_years = (close.index[-1] - close.index[0]).days / 365.25
        bh = float((close.iloc[-1] / close.iloc[0]) ** (1 / n_years) - 1)
        pt = {
            "first_bar": str(close.index[0].date()),
            "last_bar": str(close.index[-1].date()),
            "buy_hold_cagr_pct": round(bh * 100, 2),
            "entries_all": len(entry_daily),
            "entries_episode": len(ep_set),
            "by_horizon": {},
            "exit_leg": {
                "n_exited": len(ex_rets),
                "n_censored_no_exit": ex_censored,
                "median_hold_weeks": (round(float(np.median(ex_weeks)), 1)
                                      if ex_weeks else None),
                "median_realized_return_pct": (
                    round(float(np.median(ex_rets)) * 100, 2)
                    if ex_rets else None),
                "pct_exited_within_63d": (
                    round(float(np.mean(np.array(ex_weeks) <= 9)) * 100, 1)
                    if ex_weeks else None),
                "median_hold63_return_same_entries_pct": (
                    round(float(np.median(ex_hold63)) * 100, 2)
                    if ex_hold63 else None),
            },
        }
        for h in HORIZONS:
            for b in ("is", "oos"):
                s, a = sig["all"][h][b], allr[h][b]
                st, at = fwd_stats(s), fwd_stats(a)
                p = bootstrap_p(s, a)
                x1 = int((pd.Series(s) > 0).sum()) if s else 0
                x2 = int((pd.Series(a) > 0).sum()) if a else 0
                pt["by_horizon"][f"{h}d_{b}"] = {
                    "signal": st, "random": at,
                    "up_down_signal": up_down(s),
                    "up_down_random": up_down(a),
                    "confidence_P": p,
                    "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
                }
        per_ticker[t] = pt
        print(f"{t}: entries all={len(entry_daily)} ep={len(ep_set)} "
              f"exited={len(ex_rets)} censored={ex_censored}")

    signals = build_signals(
        {h: pooled_sig["all"][h] for h in HORIZONS}, pooled_all,
        pooled_sig["all"], pooled_all,
        pooled_sig_by_t["all"], pooled_all_by_t, None, True)
    sensitivity = build_signals(
        {h: pooled_sig["ep"][h] for h in HORIZONS}, pooled_all,
        pooled_sig["ep"], pooled_all,
        pooled_sig_by_t["ep"], pooled_all_by_t, None, True)

    for b in ("is", "oos"):
        exit_stats_pooled[b] = {
            "n_exited": len(exit_pooled[b]),
            "median_realized_return_pct": (
                round(float(np.median(exit_pooled[b])) * 100, 2)
                if exit_pooled[b] else None),
            "median_hold63_return_same_entries_pct": (
                round(float(np.median(exit_hold63[b])) * 100, 2)
                if exit_hold63[b] else None),
        }

    out = {
        "suite": "weinstein-technical",
        "signal": "stage2_entry",
        "spec": "Stage-2 entry: weekly (Friday) close above a rising 30-week "
                "MA after the prior week's close was below its MA; exit on "
                "the first weekly close below the 30-week MA. Horizons "
                "21/42/63 trading days. 5 bps cost on signal and random "
                "returns. IS < 2022-01-01, OOS >= 2022-01-01.",
        "label": "Rule from analyst-weinstein/scripts/stage_check.py "
                 "(W-FRI closes, MA30, slope = MA/MA-10w - 1, rising if "
                 "> 0.5%). Headline = ALL weekly crossings (literal rule "
                 "as traded); sensitivity = episode entries (>= 21 trading "
                 "days apart).",
        "gap": "No existing script tests the Weinstein stage-2 entry/exit "
               "rule per ticker: value_factor uses price proxies for "
               "valuation, quality_factor is a momentum + low-vol portfolio, "
               "momentum is dual momentum on ETFs. None uses weekly bars, "
               "the canonical stage logic, or the plan's bootstrap verdict.",
        "caveats": [
            "Hindsight: the 30-name universe is today's liquid leaders, "
            "not a point-in-time universe — backtested returns are inflated "
            "vs what a 2016 picker would have held.",
            "Random timing = buying the same stock on a random day, same "
            "horizon, net of the same 5 bps cost.",
            "Exit leg is descriptive only (no verdict): it compares the "
            "realized entry->exit return with holding the same entries to "
            "63d.",
        ],
        "verdict_rule": "PASS if P >= 0.95 AND OOS median > random median "
                        "AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < "
                        "random median. Else INCONCLUSIVE.",
        "signals": signals,
        "sensitivity_episode": sensitivity,
        "exit_leg_pooled": exit_stats_pooled,
        "per_ticker": per_ticker,
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "stage2-backtest-2026-12-12.json")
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
    print("episode sensitivity:")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = sensitivity[f"{h}d_{b}"]
            v = e.get("verdict", "-")
            print(f"{h:>4} {b:>4} {e['signal']['n']:>4} "
                  f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                  f"{v:>12}")
    print("exit leg pooled:", json.dumps(exit_stats_pooled))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = [f"{h}d" for h in HORIZONS]
        sig_m = [signals[f"{h}d_oos"]["signal"]["median_pct"] for h in HORIZONS]
        rnd_m = [signals[f"{h}d_oos"]["random"]["median_pct"] for h in HORIZONS]
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(x - 0.2, sig_m, 0.4, label="signal (stage-2 entry)")
        ax.bar(x + 0.2, rnd_m, 0.4, label="random timing")
        ax.set_xticks(x, labels)
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Stage-2 entry vs random timing (OOS, 30 names)")
        ax.legend()
        imgdir = os.path.join(here, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "stage2-oos-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved.")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
