"""Suite 4 (ptr) — Pelosi / Trump / other members' trades, signal = filing date.

Gap filled (PLAN.md: read the seed first): backtests/congressional_backtest.py
tests a buy-and-hold copy PORTFOLIO (Pelosi 20.0% CAGR, McCaul 28.3%,
2020-2026) against VOO lump sum / DCA with a 30-day disclosure lag and
position caps. It does NOT test the per-trade signal against random timing,
it does NOT use the actual filing date as the signal date, and it does NOT
cover Trump OGE or the wider member set. This script is the first to do so:
every filed buy is one entry, signal date = filing date, benchmark = buying
the same stock on a random day, same horizon, under the plan's bootstrap
verdict. The seed's VOO comparison is superseded for the verdict (kept in
the README as the prior result, not reproduced).

Data: House PTR filings 2020-2026 parsed from the Clerk of the House by
crnicholson/capitol-api (public_disc/ptr-pdfs), cache frozen at
data/ptr-trades-2020-2026.json. Trump OGE 278-T trades are NOT in the House
cache; the seven buy signals below are hard-coded from the Nov 16-17, 2026
daily reports (fourweekmba, vlsi.kr, Reuters Oct 8, 2026; stocks-report
skill Nov 16 update), with the filing's public date as the signal date.

Signal (House): a member's filed BUY of a common stock (asset type ST).
One signal per (member, ticker, filingDate) — multiple buys of the same
ticker in one filing count once. Entry = close of the first trading day
AFTER the filing date (the filing is public on filingDate but its posting
time is unknown, so the filing-day close risks look-ahead; the next day's
close is safe). Sensitivity = entry at the filing-day close.
Headline = pooled all-members buys; secondary = pooled task-named members
(Pelosi, McCaul, Green, Khanna, Salazar, McGuire, Hageman, Taylor, Wied,
Meuser — named by the task, not selected by outcome); per-member tables
where n allows. Sells are a descriptive leg only (no verdict).

Spec (backtests/PLAN.md):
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
- Universe is the members' traded names, NOT the plan's 30-name universe.
"""
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000
BOOT_BATCH = 1000

# Task-named House members (last name -> full name as filed). Named by the
# task, not selected by outcome. Rand Paul is a Senator: Senate EFD filings
# are a separate system, not in the House PTR cache — recorded as a gap.
NAMED = {
    "Pelosi": "Nancy Pelosi",
    "McCaul": "Michael McCaul",
    "Green": "Mark Green",
    "Khanna": "Ro Khanna",
    "Salazar": "Maria Elvira Salazar",
    "McGuire": "John McGuire",
    "Hageman": "Harriet Hageman",
    "Taylor": "Taylor",
    "Wied": "Michael Wied",
    "Meuser": "Dan Meuser",
}

# Trump OGE 278-T buy signals (ticker, filing-public date). Sources:
# 2026-11-16/17 daily reports; Aug 2026 filing signed Sep 17, 2026, made
# public Oct 8, 2026 (fourweekmba, vlsi.kr, Reuters Oct 8, 2026); Q1 2026
# filing released May 14, 2026 (stocks-report skill Nov 16 update).
# Q1 MSFT/AMZN buy counts and trade dates are unverified — one signal each,
# flagged. White House: the accounts are run by third-party managers
# following indexes. All seven signals are OOS 2026; n < 20, can never PASS.
TRUMP_BUYS = [
    ("GOOGL", "2026-05-14"),  # Q1 2026: 11 buys, ~$2.0-4.2M total
    ("COIN", "2026-05-14"),   # Q1 2026: 9 buys, no verified trade dates
    ("MSFT", "2026-05-14"),   # Q1 2026: buys, count unverified
    ("AMZN", "2026-05-14"),   # Q1 2026: buys, count unverified
    ("NVDA", "2026-10-08"),   # Aug 2026: 5 buys, $767,005-$1,580,000
    ("META", "2026-10-08"),   # Aug 2026: 1 buy Aug 21, $5,000,001-$25,000,000
    ("MSFT", "2026-10-08"),   # Aug 2026: 1 buy Aug 10, $1,000,001-$5,000,000
]
TRUMP_SELLS = [
    ("MSFT", "2026-05-14"), ("AMZN", "2026-05-14"),  # Q1: Feb 10 sales $5-25M
    ("NVDA", "2026-10-08"), ("AMD", "2026-10-08"),   # Aug 21 sales
    ("AVGO", "2026-10-08"), ("MRVL", "2026-10-08"),  # Aug 21 sales
]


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
    (batch, n_t) matrix into a preallocated (batch, N) array, median over
    axis 1. P = fraction below the pooled signal median."""
    sig_parts = [np.asarray(v, dtype=float)
                 for v in per_ticker_signal.values() if len(v) > 0]
    if not sig_parts:
        return None
    sig = np.concatenate(sig_parts)
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items()
              if len(v) > 0 and len(per_ticker_all.get(t) or []) > 0]
    if not counts:
        return None
    n_total = sum(n for _, n in counts)
    below = 0
    done = 0
    while done < N_BOOT:
        b = min(BOOT_BATCH, N_BOOT - done)
        mat = np.empty((b, n_total), dtype=float)
        col = 0
        for t, n in counts:
            mat[:, col:col + n] = rng.choice(
                np.asarray(per_ticker_all[t], dtype=float),
                size=(b, n), replace=True)
            col += n
        below += int((np.median(mat, axis=1) < sig_med).sum())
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


def load_trades(path):
    import gzip
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as f:
        d = json.load(f)
    trades = d["trades"] if isinstance(d, dict) else d
    rows = []
    skipped = {"no_ticker": 0, "no_filing_date": 0, "not_stock": 0,
               "not_buy_sell": 0, "bad_date": 0}
    for t in trades:
        try:
            asset = t.get("asset") or {}
            txn = t.get("transaction") or {}
            person = t.get("person") or {}
        except AttributeError:
            continue
        ticker = (asset.get("ticker") or "").strip().upper()
        # PTR filings write class shares as BRK.B / BF.B; yfinance wants BRK-B.
        ticker = ticker.replace(".", "-")
        if not ticker or ticker in ("N/A", "NA", "--"):
            skipped["no_ticker"] += 1
            continue
        if asset.get("type") != "ST":
            skipped["not_stock"] += 1
            continue
        cat = (txn.get("category") or "").strip().lower()
        if cat not in ("buy", "sell"):
            skipped["not_buy_sell"] += 1
            continue
        fdate = txn.get("filingDate")
        if not fdate:
            skipped["no_filing_date"] += 1
            continue
        try:
            fdate = pd.Timestamp(fdate)
        except (ValueError, TypeError):
            skipped["bad_date"] += 1
            continue
        rows.append({
            "ticker": ticker,
            "category": cat,
            "filing_date": fdate,
            "member": person.get("name") or "",
            "last_name": person.get("lastName") or "",
            "doc_id": (t.get("filing") or {}).get("docId"),
        })
    return rows, skipped, d.get("metadata", {}) if isinstance(d, dict) else {}


def entry_pos(close_idx, filing_date, next_day=True):
    """Daily position of the entry close. Headline: first trading day AFTER
    the filing date. Sensitivity (next_day=False): the filing-day close
    itself (first trading day on/after the filing date).
    NOTE (Dec 12, 2026 fix): the Yahoo chart index carries intraday
    timestamps (14:30 UTC), so a midnight filing date searchsorted 'right'
    returned the filing day itself, not the next day — headline and
    sensitivity were identical in the first final run. Normalize both sides
    to calendar dates before comparing."""
    norm = close_idx.normalize()
    f = pd.Timestamp(filing_date).normalize()
    if next_day:
        pos = norm.searchsorted(f, side="right")
    else:
        pos = norm.searchsorted(f, side="left")
    return pos if pos < len(close_idx) else None


def evaluate(signals, closes, next_day=True):
    """signals: list of dicts with ticker + entry filing_date.
    Returns (per-horizon stats, per-ticker signal/all dicts)."""
    sig = {h: {"is": [], "oos": []} for h in HORIZONS}
    allr = {h: {"is": [], "oos": []} for h in HORIZONS}
    sig_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    all_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    used_tickers = sorted({s["ticker"] for s in signals})
    # random benchmark per ticker (all valid entry positions)
    for t in used_tickers:
        close = closes.get(t)
        if close is None:
            continue
        idx = close.index
        for h in HORIZONS:
            rets = {"is": [], "oos": []}
            for i in range(len(close) - h):
                b = "is" if idx[i] < SPLIT else "oos"
                entry = close.iloc[i]
                exit_ = close.iloc[i + h]
                # Guard: zero/NaN prices (delisted names can carry 0.0
                # adjusted closes) are dropped from the benchmark, not imputed.
                if not (np.isfinite(entry) and entry > 0
                        and np.isfinite(exit_) and exit_ > 0):
                    continue
                rets[b].append(float(exit_ / entry - 1) - COST)
            allr[h]["is"].extend(rets["is"])
            allr[h]["oos"].extend(rets["oos"])
            all_by_t[h]["is"][t] = rets["is"]
            all_by_t[h]["oos"][t] = rets["oos"]
    n_no_price = 0
    for s in signals:
        close = closes.get(s["ticker"])
        if close is None:
            n_no_price += 1
            continue
        pos = entry_pos(close.index, s["filing_date"], next_day=next_day)
        if pos is None:
            continue
        b = "is" if close.index[pos] < SPLIT else "oos"
        for h in HORIZONS:
            j = pos + h
            if j < len(close):
                entry = close.iloc[pos]
                exit_ = close.iloc[j]
                if not (np.isfinite(entry) and entry > 0
                        and np.isfinite(exit_) and exit_ > 0):
                    continue
                r = float(exit_ / entry - 1) - COST
                sig[h][b].append(r)
                sig_by_t[h][b].setdefault(s["ticker"], []).append(r)
    return sig, allr, sig_by_t, all_by_t, n_no_price


def build_stats(sig, allr, sig_by_t, all_by_t, with_verdict):
    out = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = sig[h][b], allr[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p_pooled(sig_by_t[h][b], all_by_t[h][b])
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


def build_member_stats(signals, closes, next_day=True):
    """Per-member stats (headline entry timing only)."""
    out = {}
    by_member = {}
    for s in signals:
        by_member.setdefault(s["member"], []).append(s)
    for member, ms in sorted(by_member.items()):
        sig, allr, sig_by_t, all_by_t, _ = evaluate(ms, closes, next_day)
        # per-member bootstrap is unstratified on that member's own signals
        entry = {}
        for h in HORIZONS:
            for b in ("is", "oos"):
                s, a = sig[h][b], allr[h][b]
                st, at = fwd_stats(s), fwd_stats(a)
                p = bootstrap_p(s, a)
                x1 = int((pd.Series(s) > 0).sum()) if s else 0
                x2 = int((pd.Series(a) > 0).sum()) if a else 0
                e = {"signal": st, "random": at,
                     "up_down_signal": up_down(s),
                     "up_down_random": up_down(a), "confidence_P": p,
                     "win_rate_z": two_prop_z(x1, len(s), x2, len(a))}
                if b == "oos":
                    e["verdict"] = verdict(
                        p, st["median_pct"], at["median_pct"], st["n"])
                entry[f"{h}d_{b}"] = e
        out[member] = entry
    return out


def fetch_one_close(ticker):
    """One ticker's adjusted daily closes from the Yahoo Finance chart API
    (query2 v8), via curl_cffi. This is the same endpoint and the same
    adjclose series yfinance reads for auto_adjust=True — spot-checked
    identical to yfinance closes (NVDA 2026-12-11: $127.53 both). The
    direct call is used because yfinance's batch downloader stalls on
    delisted tickers from this VM (first 200-ticker batch unfinished after
    12+ min on Dec 12, 2026). Returns (ticker, Series or None)."""
    from curl_cffi import requests
    p1 = int(pd.Timestamp("2016-01-01").timestamp())
    p2 = int(pd.Timestamp("2026-12-13").timestamp())
    url = (f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"
           f"?period1={p1}&period2={p2}&interval=1d"
           f"&includePrePost=false&events=div,split")
    for attempt in range(2):
        try:
            r = requests.get(url, impersonate="chrome136", timeout=30)
            d = r.json()
            res = (d.get("chart") or {}).get("result")
            if not res:
                return ticker, None
            res = res[0]
            ts = res.get("timestamp") or []
            if not ts:
                return ticker, None
            ind = res.get("indicators") or {}
            adj = (ind.get("adjclose") or [{}])[0].get("adjclose")
            if not adj or all(v is None for v in adj):
                adj = (ind.get("quote") or [{}])[0].get("close")
            idx = pd.to_datetime(ts, unit="s").tz_localize(None)
            s = pd.Series(adj, index=idx, dtype=float).dropna()
            return ticker, (s if len(s) else None)
        except Exception:
            if attempt == 0:
                time.sleep(2)
    return ticker, None


def download_closes(tickers):
    """Threaded direct chart-API download. Returns {ticker: close Series}."""
    import concurrent.futures
    tickers = sorted(set(tickers))
    closes = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as ex:
        futs = {ex.submit(fetch_one_close, t): t for t in tickers}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            t, s = fut.result()
            done += 1
            if s is not None:
                closes[t] = s
            if done % 200 == 0:
                print(f"closes: {len(closes)}/{len(tickers)} tickers "
                      f"(processed {done})")
    print(f"closes: {len(closes)}/{len(tickers)} tickers with price data")
    return closes


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    trades_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        here, "data", "ptr-trades-2020-2026.json")
    rows, skipped, meta = load_trades(trades_path)
    print(f"loaded {len(rows)} stock buy/sell rows from {trades_path}")
    print(f"skipped: {skipped}")
    print(f"cache metadata: {meta}")

    # Dedupe: one signal per (member, ticker, filingDate, category)
    seen = set()
    buys, sells = [], []
    for r in rows:
        key = (r["member"], r["ticker"], r["filing_date"], r["category"])
        if key in seen:
            continue
        seen.add(key)
        (buys if r["category"] == "buy" else sells).append(r)
    print(f"signals after dedupe: buys={len(buys)} sells={len(sells)}")

    named_buys = [b for b in buys if b["last_name"] in NAMED]
    print(f"named-member buys: {len(named_buys)}")

    trump_buys = [{"ticker": t, "filing_date": pd.Timestamp(d),
                   "member": "Trump (OGE 278-T)", "last_name": "Trump"}
                  for t, d in TRUMP_BUYS]
    trump_sells = [{"ticker": t, "filing_date": pd.Timestamp(d),
                    "member": "Trump (OGE 278-T)", "last_name": "Trump"}
                   for t, d in TRUMP_SELLS]

    tickers = {s["ticker"] for s in buys + sells + trump_buys + trump_sells}
    # Price cache: the Yahoo download is ~25 min for 2,638 tickers. Cache
    # the closes to disk so a stats-only re-run (e.g. after an entry-date
    # fix) does not re-download. Delete the file to force a refresh.
    cache_path = os.path.join(os.path.dirname(__file__),
                              "data", "closes-cache.pkl")
    closes = {}
    missing_known = set()
    if os.path.exists(cache_path):
        try:
            saved = pd.read_pickle(cache_path)
            closes = saved.get("closes", {})
            missing_known = set(saved.get("missing", []))
            print(f"loaded {len(closes)} tickers from price cache "
                  f"({len(missing_known)} known-missing)")
        except Exception as e:
            print(f"price cache unreadable ({e}); re-downloading")
            closes, missing_known = {}, set()
    todo = (tickers - set(closes)) - missing_known
    if todo:
        fresh = download_closes(todo)
        closes.update(fresh)
        missing_known |= (todo - set(fresh))
        pd.to_pickle({"closes": closes, "missing": sorted(missing_known)},
                     cache_path)
        print(f"price cache saved ({len(closes)} tickers, "
              f"{len(missing_known)} known-missing)")
    missing = tickers - set(closes)
    print(f"tickers with no price data: {len(missing)} "
          f"(sample: {sorted(missing)[:10]})")

    # Headline: pooled all-members buys, entry next trading day after filing
    sig, allr, sig_by_t, all_by_t, n_no_price = evaluate(buys, closes, True)
    signals = build_stats(sig, allr, sig_by_t, all_by_t, True)
    print(f"pooled buys: signals without price data: {n_no_price}")

    # Sensitivity: entry at the filing-day close
    sig2, allr2, sig_by_t2, all_by_t2, _ = evaluate(buys, closes, False)
    sensitivity = build_stats(sig2, allr2, sig_by_t2, all_by_t2, True)

    # Secondary: pooled task-named members' buys
    nsig, nallr, nsig_by_t, nall_by_t, _ = evaluate(named_buys, closes, True)
    named = build_stats(nsig, nallr, nsig_by_t, nall_by_t, True)

    # Sells: descriptive only (no verdict)
    ssig, sallr, ssig_by_t, sall_by_t, _ = evaluate(sells, closes, True)
    sells_out = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = ssig[h][b], sallr[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p_pooled(ssig_by_t[h][b], sall_by_t[h][b])
            sells_out[f"{h}d_{b}"] = {
                "signal": st, "random": at, "up_down_signal": up_down(s),
                "up_down_random": up_down(a), "confidence_P": p,
                "note": "descriptive only: median forward return AFTER a "
                        "filed sale vs random timing (no verdict).",
            }

    # Trump OGE: descriptive (n < 20, can never PASS)
    tsig, tallr, tsig_by_t, tall_by_t, _ = evaluate(trump_buys, closes, True)
    trump_out = {}
    for h in HORIZONS:
        for b in ("is", "oos"):
            s, a = tsig[h][b], tallr[h][b]
            st, at = fwd_stats(s), fwd_stats(a)
            p = bootstrap_p(s, a)
            trump_out[f"{h}d_{b}"] = {
                "signal": st, "random": at, "up_down_signal": up_down(s),
                "up_down_random": up_down(a), "confidence_P": p,
                "note": "descriptive only: n < 20, can never PASS.",
            }

    per_member = build_member_stats(named_buys, closes, True)

    out = {
        "suite": "ptr",
        "signal": "ptr_buy_filing_date",
        "spec": "House PTR filed BUY of a common stock (asset type ST); "
                "one signal per (member, ticker, filingDate). Entry = close "
                "of the first trading day AFTER the filing date. Horizons "
                "21/42/63 trading days. 5 bps cost on signal and random "
                "returns. IS < 2022-01-01, OOS >= 2022-01-01.",
        "label": "Signal date = filing date (the date the trade becomes "
                 "public), never the trade date. Benchmark = buying the "
                 "same stock on a random day, same horizon. Headline = "
                 "pooled all-members buys; sensitivity = entry at the "
                 "filing-day close.",
        "gap": "No existing script tests the per-trade PTR signal against "
               "random timing with the actual filing date: "
               "congressional_backtest.py simulates a buy-and-hold copy "
               "portfolio (Pelosi 20.0% / McCaul 28.3% CAGR vs VOO, 30-day "
               "lag, position caps) — a different construction and a "
               "different benchmark. This script extends it (same seed "
               "members covered per-member) and adds Trump OGE and the "
               "wider member set.",
        "data": {
            "source": "House PTR filings 2020-2026, Clerk of the House "
                      "public_disc/ptr-pdfs, parsed by crnicholson/capitol-api; "
                      "cache frozen at data/ptr-trades-2020-2026.json",
            "cache_metadata": meta,
            "rows_loaded": len(rows),
            "skipped": skipped,
            "buys_after_dedupe": len(buys),
            "sells_after_dedupe": len(sells),
            "named_buys": len(named_buys),
            "tickers_no_price_data": len(missing),
            "trump_buys_n": len(trump_buys),
            "trump_sells_n": len(trump_sells),
        },
        "caveats": [
            "PTR filing lags (up to 45 days) mean the signal is stale by "
            "design: the trade happened weeks before the filing date.",
            "Universe is the members' traded names, not the plan's 30-name "
            "universe — no hindsight-universe caveat applies, but the "
            "names are whatever members chose to trade.",
            "Entry at the next trading day's close assumes the filing is "
            "actionable the day after it is filed; the filing-day-close "
            "sensitivity shows the difference.",
            "Random timing = buying the same stock on a random day, same "
            "horizon, net of the same 5 bps cost.",
            "Trump OGE: 7 buy signals, all OOS 2026, n < 20 — can never "
            "PASS. White House: the accounts are run by third-party "
            "managers following indexes. Sep 2026 OGE filing (4 buys, "
            "1 sale) excluded: tickers not verified in the sources used. "
            "Senate PTRs (e.g. Rand Paul) not covered: Senate EFD is a "
            "separate system, not fetched in this suite.",
            "Sells leg and Trump leg are descriptive only (no verdict).",
        ],
        "verdict_rule": "PASS if P >= 0.95 AND OOS median > random median "
                        "AND OOS n >= 20. FAIL if P <= 0.50 OR OOS median < "
                        "random median. Else INCONCLUSIVE.",
        "signals": signals,
        "sensitivity_filing_day_close": sensitivity,
        "named_members_pooled": named,
        "per_member": per_member,
        "sells_descriptive": sells_out,
        "trump_oge_descriptive": trump_out,
    }
    path = os.path.join(here, "ptr-backtest-2026-12-12.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    print(f"{'hor':>4} {'split':>4} {'n':>5} {'sig_med%':>8} "
          f"{'rnd_med%':>8} {'P':>6} {'verdict':>12}")
    for label, table in (("pooled buys", signals),
                         ("named pooled", named),
                         ("sensitivity", sensitivity)):
        print(label + ":")
        for h in HORIZONS:
            for b in ("is", "oos"):
                e = table[f"{h}d_{b}"]
                v = e.get("verdict", "-")
                sm = e["signal"]["median_pct"]
                print(f"{h:>4} {b:>4} {e['signal']['n']:>5} "
                      f"{sm if sm is not None else '-':>8} "
                      f"{e['random']['median_pct']:>8} "
                      f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6} "
                      f"{v:>12}")
    print("sells (descriptive):")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = sells_out[f"{h}d_{b}"]
            print(f"{h:>4} {b:>4} {e['signal']['n']:>5} "
                  f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6}")
    print("trump (descriptive):")
    for h in HORIZONS:
        for b in ("is", "oos"):
            e = trump_out[f"{h}d_{b}"]
            print(f"{h:>4} {b:>4} {e['signal']['n']:>5} "
                  f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>8} "
                  f"{e['random']['median_pct']:>8} "
                  f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>6}")
    print("per-member OOS 42d:")
    for m, t in sorted(per_member.items()):
        e = t["42d_oos"]
        print(f"  {m:30s} n={e['signal']['n']:>4} "
              f"med={e['signal']['median_pct']} rnd={e['random']['median_pct']} "
              f"P={e['confidence_P']} {e.get('verdict', '-')}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = [f"{h}d" for h in HORIZONS]
        sig_m = [signals[f"{h}d_oos"]["signal"]["median_pct"] for h in HORIZONS]
        rnd_m = [signals[f"{h}d_oos"]["random"]["median_pct"] for h in HORIZONS]
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(x - 0.2, sig_m, 0.4, label="signal (PTR buy, filing date)")
        ax.bar(x + 0.2, rnd_m, 0.4, label="random timing")
        ax.set_xticks(x, labels)
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("PTR buy (filing date) vs random timing (OOS, all members)")
        ax.legend()
        imgdir = os.path.join(here, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "ptr-oos-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved.")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
