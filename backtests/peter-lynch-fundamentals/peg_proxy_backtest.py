"""Suite 2 (peter-lynch-fundamentals) — trailing-PEG proxy entry, 30-name universe.

Gap filled (see backtests/PLAN.md): no existing script tests an
earnings-based value signal with point-in-time quarterly data.
value_factor_backtest.py tests PRICE proxies only (distance from 52-week
high, 12m relative performance) — no EPS anywhere. quality_factor tests
momentum + low vol. momentum tests ETFs. No script builds a TTM EPS series
or tests Lynch's PEG rule. This script fills that gap.

Hypothesis: buying when the trailing-PEG proxy falls below 1.0 beats buying
the same stock on a random day (Lynch, One Up On Wall Street: PEG < 1 =
fairly priced or better; PEG > 2 = overpriced, the exit leg).

PROXY, not forward PEG: forward PEG history (consensus forward EPS and
growth) is not free data. Trailing-PEG proxy = (price / TTM EPS) /
(TTM EPS YoY growth %). TTM EPS from yfinance reported quarterly EPS
(the street/non-GAAP number, NOT GAAP Diluted EPS — yfinance quarterly
financials only go back ~5 quarters, so GAAP TTM is unbuildable for a
2016-2026 backtest). Reported EPS is split-adjusted to current share
terms — verified: NVDA May 2024 $0.61 = $6.12 pre-split / 10;
AAPL Apr 2020 $0.64 = $2.55 pre-split / 4; AVGO Mar 2024 $1.10 =
$10.99 pre-split / 10. Prices are auto-adjusted, so P/E is consistent.

Point-in-time: TTM EPS as of day D uses only reports whose earnings date
is strictly before D. Availability = first trading day AFTER the report
date (earnings are released after the close). No restated future data,
no look-ahead. A quarter with missing reported EPS breaks the TTM until
4 consecutive non-NaN reports exist again.

Spec (backtests/PLAN.md):
- Universe: 30 high-volume large caps (today's liquid leaders — hindsight
  caveat: backtested returns are inflated vs what a 2016 picker held).
- Entry: PEG proxy crosses below 1.0 (first day < 1.0 after >= 1.0 or
  no prior PEG), with a 21-trading-day minimum separation between
  entries — one entry per episode. Without the separation the daily
  crossing fires on price noise (NVDA: 1,771 crossings in 11y) and the
  entries overlap so heavily the bootstrap's independence assumption
  breaks. Buy at the entry day's close.
  The literal daily-crossing version (no separation) is computed as a
  sensitivity and reported alongside — it FAILS at all horizons OOS.
- Exit leg (secondary, descriptive only): hold from entry until the
  first day PEG > 2.0 or entry + 63 trading days, whichever first.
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
import os
import time

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
HORIZONS = [21, 42, 63]
EXIT_HORIZON = 63
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000
HERE = os.path.dirname(os.path.abspath(__file__))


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
    forward return is below the signal's median. Computed in batches of
    1,000 resamples — a single (10000, n) draw OOMs the VM when n is
    large (daily-crossing entries)."""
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
        b = min(1000, N_BOOT - done)
        draws = rng.choice(a, size=(b, n), replace=True)
        below += int((np.median(draws, axis=1) < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def bootstrap_p_pooled(per_ticker_signal, per_ticker_all, seed=42):
    """Stratified pooled bootstrap, batched by 1,000 resamples: per
    ticker draw a (batch, n_t) matrix, concatenate across tickers, median
    over axis 1. P = fraction below the pooled signal median. Batching
    keeps peak memory ~100x lower than one (10000, N) draw."""
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values()
                          if len(v) > 0])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items() if len(v) > 0]
    pools = {t: np.asarray(per_ticker_all[t], dtype=float) for t, _ in counts}
    below = 0
    done = 0
    while done < N_BOOT:
        b = min(1000, N_BOOT - done)
        mats = [rng.choice(pools[t], size=(b, n), replace=True)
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


def fetch_reported_eps(ticker, tries=3):
    """Reported quarterly EPS series (yfinance earnings dates), tz-naive,
    sorted, deduped, future dates removed. Returns (eps_series, note)."""
    last_err = None
    for attempt in range(tries):
        try:
            tk = yf.Ticker(ticker)
            ed = tk.get_earnings_dates(limit=100)
            if ed is None or ed.empty or "Reported EPS" not in ed.columns:
                return None, "no earnings dates"
            eps = ed["Reported EPS"].copy()
            eps.index = pd.to_datetime(eps.index).tz_localize(None)
            eps = eps.sort_index()
            eps = eps[~eps.index.duplicated(keep="last")]
            eps = eps[eps.index <= pd.Timestamp("2026-12-12")]
            return eps, ""
        except Exception as e:
            last_err = repr(e)[:100]
            time.sleep(2 * (attempt + 1))
    return None, f"fetch failed: {last_err}"


def build_peg_series(close, eps):
    """Daily trailing-PEG proxy series aligned to close.index.

    TTM at report i = sum of reported EPS[i-3..i] (all 4 non-NaN).
    Growth at report i = TTM_i / TTM_{i-4} - 1 (needs i >= 7).
    PEG becomes available on the first trading day AFTER the report date.
    Returns (peg_series, first_peg_date, n_reports, n_ttm_reports).
    """
    eps = eps.dropna()
    if len(eps) < 8:
        return None, None, len(eps), 0
    ttm = eps.rolling(4).sum()
    # ttm at index i uses reports i-3..i; growth uses ttm 4 reports earlier
    growth = ttm / ttm.shift(4) - 1
    valid = ttm.notna() & growth.notna() & (ttm > 0) & (ttm.shift(4) > 0) \
        & (growth > 0)
    peg_points = []  # (avail_trading_idx, ttm_or_None, growth_or_None)
    n_ttm = 0
    for i in range(len(eps)):
        if i < 7:
            continue
        report_date = eps.index[i]
        # first trading day strictly after the report date
        avail = close.index.searchsorted(report_date, side="right")
        if avail >= len(close):
            continue
        if valid.iloc[i]:
            n_ttm += 1
            peg_points.append((avail, float(ttm.iloc[i]), float(growth.iloc[i])))
        else:
            # an invalid report (loss, no growth) clears the PEG until
            # the next valid report — never carry a stale PEG past it
            peg_points.append((avail, None, None))
    if not peg_points:
        return None, None, len(eps), n_ttm
    # daily PEG: forward-fill (ttm, growth) from availability, divide by close
    # daily (ttm, growth): walk trading days; each report's availability
    # sets the current value, or clears it (None) until the next valid
    # report. A plain ffill would wrongly carry a stale PEG past a bad
    # report, so this is explicit.
    pts = {}
    for avail, t, g in peg_points:
        pts[avail] = (t, g)
    vals_t = np.full(len(close), np.nan)
    vals_g = np.full(len(close), np.nan)
    cur_t, cur_g = np.nan, np.nan
    for idx in range(len(close)):
        if idx in pts:
            t, g = pts[idx]
            cur_t = np.nan if t is None else t
            cur_g = np.nan if g is None else g
        vals_t[idx] = cur_t
        vals_g[idx] = cur_g
    ttm_daily = pd.Series(vals_t, index=close.index)
    g_daily = pd.Series(vals_g, index=close.index)
    pe = close / ttm_daily
    peg = pe / (g_daily * 100)
    peg = peg[ttm_daily.notna() & g_daily.notna()]
    first = str(peg.index[0].date()) if len(peg) else None
    return peg, first, len(eps), n_ttm


def eval_entries(entry_idx, close):
    """Forward returns for a set of entry indices, by horizon and split."""
    sig = {h: {"is": [], "oos": []} for h in HORIZONS}
    for i in entry_idx:
        b = "is" if close.index[i] < SPLIT else "oos"
        for h in HORIZONS:
            j = i + h
            if j < len(close):
                sig[h][b].append(float(close.iloc[j] / close.iloc[i] - 1) - COST)
    return sig


def horizon_rows(sig, allr):
    """Per-horizon stats + bootstrap P + win-rate z for one entry set."""
    rows = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = sig[h][b], allr[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p(s, a)
            x1 = int((pd.Series(s) > 0).sum()) if s else 0
            x2 = int((pd.Series(a) > 0).sum()) if a else 0
            rows[f"{h}d_{b}"] = {
                "signal": st, "random": at, "up_down_signal": up_down(s),
                "up_down_random": up_down(a),
                "confidence_P": p,
                "win_rate_z": two_prop_z(x1, len(s), x2, len(a)),
            }
    return rows


def main():
    print("Downloading prices (30 names, 11y)...")
    data = yf.download(TICKERS, period="11y", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    per_ticker = {}
    dropped = {}
    pooled_sig = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_sig_daily = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_all = {h: {"is": [], "oos": []} for h in HORIZONS}
    pooled_sig_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    pooled_sig_daily_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    pooled_all_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    pooled_exits = {"is": [], "oos": []}
    pooled_exit_holds = {"is": [], "oos": []}

    for t in TICKERS:
        try:
            close = data[(t, "Close")].dropna()
        except KeyError:
            dropped[t] = "no price data"
            print(f"{t}: no price data")
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        if len(close) < 500:
            dropped[t] = f"only {len(close)} bars"
            print(f"{t}: only {len(close)} bars")
            continue
        eps, note = fetch_reported_eps(t)
        if eps is None:
            dropped[t] = note
            print(f"{t}: {note}")
            continue
        peg, first_peg, n_reports, n_ttm = build_peg_series(close, eps)
        if peg is None or len(peg) < 100:
            dropped[t] = (f"PEG series too short "
                          f"(reports={n_reports}, ttm_reports={n_ttm})")
            print(f"{t}: {dropped[t]}")
            continue
        time.sleep(0.5)
        # entries, headline (episode): PEG crosses below 1.0, with a
        # 21-trading-day minimum separation between entries — one entry
        # per episode. The literal daily crossing (no separation) is kept
        # as a sensitivity: it fires on price noise (NVDA: 1,771).
        below = (peg < 1.0)
        prev = below.shift(1)
        cross_mask = below & (~prev.fillna(False))
        daily_idx = [close.index.get_loc(d) for d in peg.index[cross_mask]]
        entry_idx = []
        last_entry = -10**9
        for i in daily_idx:
            if i - last_entry >= 21:
                entry_idx.append(i)
                last_entry = i
        # exit-rule trades (secondary, episode entries): exit at first
        # PEG > 2.0 or +63d
        peg_full = peg.reindex(close.index)
        exits = {"is": [], "oos": []}
        holds = {"is": [], "oos": []}
        for i in entry_idx:
            b = "is" if close.index[i] < SPLIT else "oos"
            end = min(i + EXIT_HORIZON, len(close) - 1)
            exit_i = end
            for j in range(i + 1, end + 1):
                v = peg_full.iloc[j] if j < len(peg_full) else np.nan
                if pd.notna(v) and v > 2.0:
                    exit_i = j
                    break
            r = float(close.iloc[exit_i] / close.iloc[i] - 1) - COST
            exits[b].append(r)
            holds[b].append(exit_i - i)
            pooled_exits[b].append(r)
            pooled_exit_holds[b].append(exit_i - i)
        allr = {h: {"is": [], "oos": []} for h in HORIZONS}
        for h in HORIZONS:
            for i in range(len(close) - h):
                b = "is" if close.index[i] < SPLIT else "oos"
                r = float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                allr[h][b].append(r)
                pooled_all[h][b].append(r)
            pooled_all_by_t[h]["is"][t] = allr[h]["is"]
            pooled_all_by_t[h]["oos"][t] = allr[h]["oos"]
        sig_ep = eval_entries(entry_idx, close)
        sig_daily = eval_entries(daily_idx, close)
        for h in HORIZONS:
            for b in ("is", "oos"):
                pooled_sig[h][b].extend(sig_ep[h][b])
                pooled_sig_daily[h][b].extend(sig_daily[h][b])
                pooled_sig_by_t[h][b][t] = sig_ep[h][b]
                pooled_sig_daily_by_t[h][b][t] = sig_daily[h][b]
        n_years = (close.index[-1] - close.index[0]).days / 365.25
        bh = float((close.iloc[-1] / close.iloc[0]) ** (1 / n_years) - 1)
        per_ticker[t] = {
            "first_bar": str(close.index[0].date()),
            "last_bar": str(close.index[-1].date()),
            "first_peg_date": first_peg,
            "n_reports": int(n_reports),
            "n_ttm_reports": int(n_ttm),
            "peg_days": int(len(peg)),
            "buy_hold_cagr_pct": round(bh * 100, 2),
            "entries": len(entry_idx),
            "entries_is": int(sum(1 for i in entry_idx
                                  if close.index[i] < SPLIT)),
            "entries_oos": int(sum(1 for i in entry_idx
                                   if close.index[i] >= SPLIT)),
            "entries_daily_crossing": len(daily_idx),
            "by_horizon": horizon_rows(sig_ep, allr),
            "by_horizon_daily_crossing": horizon_rows(sig_daily, allr),
            "exit_rule_trades": {
                b: {"n": len(exits[b]),
                    "median_pct": round(float(pd.Series(exits[b]).median()) * 100, 2)
                    if exits[b] else None,
                    "mean_pct": round(float(pd.Series(exits[b]).mean()) * 100, 2)
                    if exits[b] else None,
                    "win_rate_pct": round(float((pd.Series(exits[b]) > 0).mean()) * 100, 1)
                    if exits[b] else None,
                    "median_hold_days": int(pd.Series(holds[b]).median())
                    if holds[b] else None}
                for b in ("is", "oos")
            },
        }
        print(f"{t}: PEG from {first_peg}, episode entries={len(entry_idx)} "
              f"(IS {per_ticker[t]['entries_is']}, "
              f"OOS {per_ticker[t]['entries_oos']}), "
              f"daily crossings={len(daily_idx)}")

    def pooled_table(sig_pool, sig_by_t):
        tbl = {}
        for h in HORIZONS:
            for b in ("is", "oos"):
                s, a = sig_pool[h][b], pooled_all[h][b]
                st, at = fwd_stats(s), fwd_stats(a)
                p = bootstrap_p_pooled(sig_by_t[h][b], pooled_all_by_t[h][b])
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
                tbl[f"{h}d_{b}"] = entry
        return tbl

    signals = pooled_table(pooled_sig, pooled_sig_by_t)
    signals_daily = pooled_table(pooled_sig_daily, pooled_sig_daily_by_t)

    exit_rule = {}
    for b in ("is", "oos"):
        r = pooled_exits[b]
        exit_rule[b] = {
            "n": len(r),
            "median_pct": round(float(pd.Series(r).median()) * 100, 2) if r else None,
            "mean_pct": round(float(pd.Series(r).mean()) * 100, 2) if r else None,
            "win_rate_pct": round(float((pd.Series(r) > 0).mean()) * 100, 1) if r else None,
            "median_hold_days": int(pd.Series(pooled_exit_holds[b]).median())
            if pooled_exit_holds[b] else None,
        }

    out = {
        "suite": "peter-lynch-fundamentals",
        "signal": "peg_proxy_lt_1",
        "spec": "Trailing-PEG proxy = (price / TTM EPS) / (TTM EPS YoY "
                "growth %). TTM EPS from yfinance reported quarterly EPS, "
                "point-in-time (available first trading day after the "
                "report date). Headline entry = PEG crosses below 1.0 with "
                "a 21-trading-day minimum separation between entries (one "
                "entry per episode), buy at close. Sensitivity = literal "
                "daily crossing with no separation. Horizons 21/42/63 "
                "trading days. 5 bps cost on signal and random returns. "
                "IS < 2022-01-01, OOS >= 2022-01-01.",
        "label": "PROXY — trailing PEG from reported (street/non-GAAP) "
                 "quarterly EPS, NOT forward PEG. Forward PEG history is "
                 "not free data; GAAP Diluted EPS history in yfinance only "
                 "goes back ~5 quarters.",
        "gap_filled": "No existing script tests an earnings-based value "
                      "signal with point-in-time quarterly data. "
                      "value_factor_backtest.py tests price proxies only "
                      "(distance from 52w high, 12m relative performance). "
                      "quality_factor tests momentum + low vol. momentum "
                      "tests ETFs.",
        "caveats": [
            "Hindsight: the 30-name universe is today's liquid leaders, "
            "not a point-in-time universe — backtested returns are inflated "
            "vs what a 2016 picker would have held.",
            "Random timing = buying the same stock on a random day, same "
            "horizon, net of the same 5 bps cost.",
            "Reported EPS is the street/non-GAAP number; a GAAP-based PEG "
            "would differ. Split-adjusted to current share terms (verified "
            "on NVDA/AAPL/AVGO).",
            "PEG is undefined when TTM EPS <= 0, prior TTM <= 0, or growth "
            "<= 0 — those days produce no signal.",
        ],
        "verdict_rule": "PASS if P >= 0.95 AND OOS median > random median "
                        "AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < "
                        "random median. Else INCONCLUSIVE.",
        "dropped_tickers": dropped,
        "signals": signals,
        "sensitivity_daily_crossing": {
            "note": "Literal daily crossing with no separation between "
                    "entries (first run, Dec 12 2026 — see "
                    "peg-proxy-daily-crossing-2026-12-12.json for the "
                    "full first-run output). Entries overlap heavily "
                    "(NVDA 1,771 crossings in 11y), so the bootstrap "
                    "independence assumption is strained and P is "
                    "overconfident; the median gaps are the robust part.",
            "signals": signals_daily,
        },
        "exit_rule_trades_pooled": exit_rule,
        "per_ticker": per_ticker,
    }
    path = os.path.join(HERE, "peg-proxy-backtest-2026-12-12.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    print("EPISODE entries (headline):")
    print(f"{'hor':>4} {'split':>4} {'n':>4} {'sig_med%':>8} "
          f"{'rnd_med%':>8} {'P':>6} {'verdict':>12}")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = signals[f"{h}d_{b}"]
            v = e.get("verdict", "-")
            sm = e["signal"]["median_pct"]
            print(f"{h:>4} {b:>4} {e['signal']['n']:>4} "
                  f"{sm if sm is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                  f"{v:>12}")
    print("DAILY-CROSSING sensitivity:")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = signals_daily[f"{h}d_{b}"]
            v = e.get("verdict", "-")
            sm = e["signal"]["median_pct"]
            print(f"{h:>4} {b:>4} {e['signal']['n']:>4} "
                  f"{sm if sm is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                  f"{v:>12}")
    print("exit-rule trades (buy <1.0, exit >2.0 or +63d):", exit_rule)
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
        ax.bar(x - 0.2, sig_m, 0.4, label="signal (PEG proxy < 1.0)")
        ax.bar(x + 0.2, rnd_m, 0.4, label="random timing")
        ax.set_xticks(x, labels)
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Trailing-PEG proxy < 1.0 vs random timing (OOS, 30 names)")
        ax.legend()
        imgdir = os.path.join(HERE, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "peg-proxy-oos-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved.")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
