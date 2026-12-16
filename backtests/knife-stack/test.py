"""Knife-stack test — do knife-test filters add or subtract vs raw
drawdown-tier entry? (Dec 16, 2026)

Question (Den, Dec 16): the dip alert now fires on the backtested
-20%/-25% tiers (Suite 1 PASS) with knife-test facts attached. Do the
knife-test filters themselves help, hurt, or neither?

Base signal: Suite 1 definition exactly — first daily close at least
L% below the trailing 252-trading-day closing high (crossing), buy at
that close, L = 20 / 25. (Suite 1 entry convention is the crossing
close, not next-day; matched here for comparability.)

Variants, each vs base and vs random timing:
  a  base only
  b  base + cheap at level: trailing PEG < 1 (Suite 2 method: TTM EPS
     from yfinance reported quarterly EPS, point-in-time, available
     first trading day after report; PEG = (price/TTM EPS)/(growth %);
     invalid report clears PEG)
  c  base + earnings holding: TTM EPS YoY growth >= 0 at entry
     (same point-in-time EPS; TTM <= 0 or missing = not holding)
  d  base + no congress exit: no House PTR member sell filing for the
     ticker in the 45 days before entry (Suite 4 cache; filing date is
     the known date). Cache starts 2020-01-02, so d/e entries are
     restricted to >= 2020-02-16; a2020 = base on the same window for
     a like-for-like comparison.
  e  base + all filters (b + c + d), same 2020+ restriction.

Spec (backtests/PLAN.md): 30-name universe (hindsight caveat), horizons
21/42/63 trading days, 5 bps cost, IS < 2022-01-01 / OOS >= 2022-01-01
(OOS headline), benchmark = same stock random day same horizon,
bootstrap P 10,000 resamples batched by 1,000, stratified by ticker.
Verdict: PASS P>=0.95 + OOS median > random + n>=20; FAIL P<=0.50 or
median < random; else INCONCLUSIVE.
"""
import gzip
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
LEVELS = [0.20, 0.25]
HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
N_BOOT = 10000
PTR_START = pd.Timestamp("2020-02-16")  # 45d after cache start 2020-01-02
HERE = os.path.dirname(os.path.abspath(__file__))
PTR_CACHE = os.path.join(HERE, "..", "ptr", "data",
                         "ptr-trades-2020-2026.json.gz")


def fwd_stats(rets):
    r = pd.Series(rets)
    if len(r) == 0:
        return {"n": 0, "mean_pct": None, "median_pct": None,
                "win_rate_pct": None}
    return {"n": int(len(r)),
            "mean_pct": round(float(r.mean()) * 100, 2),
            "median_pct": round(float(r.median()) * 100, 2),
            "win_rate_pct": round(float((r > 0).mean()) * 100, 1)}


def bootstrap_p_pooled(per_ticker_signal, per_ticker_all, seed=42):
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values() if len(v) > 0]) \
        if any(len(v) > 0 for v in per_ticker_signal.values()) else np.array([])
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
    """Suite 2 fetch, verbatim convention."""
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
            eps = eps[eps.index <= pd.Timestamp("2026-12-16")]
            return eps, ""
        except Exception as e:
            last_err = repr(e)[:100]
            time.sleep(2 * (attempt + 1))
    return None, f"fetch failed: {last_err}"


def build_daily_fundamentals(close, eps):
    """Daily (peg, growth) aligned to close.index, Suite 2 point-in-time
    rules. PEG valid only when TTM>0, prior TTM>0, growth>0 (Suite 2).
    Growth series keeps negative values (for the earnings-holding
    filter) but is NaN when TTM<=0 or prior TTM<=0 or data missing.
    An invalid report clears both until the next report."""
    eps = eps.dropna()
    peg_daily = pd.Series(np.nan, index=close.index)
    growth_daily = pd.Series(np.nan, index=close.index)
    if len(eps) < 8:
        return peg_daily, growth_daily
    ttm = eps.rolling(4).sum()
    growth = ttm / ttm.shift(4) - 1
    pts = {}
    for i in range(7, len(eps)):
        avail = close.index.searchsorted(eps.index[i], side="right")
        if avail >= len(close):
            continue
        t, tp, g = ttm.iloc[i], ttm.shift(4).iloc[i], growth.iloc[i]
        if pd.notna(t) and pd.notna(tp) and t > 0 and tp > 0 and pd.notna(g):
            pts[avail] = (float(t), float(g))
        else:
            pts[avail] = None
    vals_t = np.full(len(close), np.nan)
    vals_g = np.full(len(close), np.nan)
    cur = None
    for idx in range(len(close)):
        if idx in pts:
            cur = pts[idx]
        if cur is not None:
            vals_t[idx], vals_g[idx] = cur
    ttm_daily = pd.Series(vals_t, index=close.index)
    growth_daily = pd.Series(vals_g, index=close.index)
    peg = (close / ttm_daily) / (growth_daily * 100)
    peg_daily = peg.where(growth_daily > 0)
    return peg_daily, growth_daily


def load_congress_sells():
    """ticker -> sorted list of sell filing dates (House PTR cache)."""
    with gzip.open(PTR_CACHE, "rt") as f:
        d = json.load(f)
    sells = {}
    for t in d["trades"]:
        asset = t.get("asset") or {}
        txn = t.get("transaction") or {}
        if asset.get("type") != "ST":
            continue
        if (txn.get("category") or "").strip().lower() != "sell":
            continue
        ticker = (asset.get("ticker") or "").strip().upper().replace(".", "-")
        fdate = txn.get("filingDate")
        if not ticker or not fdate:
            continue
        sells.setdefault(ticker, []).append(pd.Timestamp(fdate))
    for v in sells.values():
        v.sort()
    return sells


def main():
    print("Downloading prices (30 names, 11y)...")
    data = yf.download(TICKERS, period="11y", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    sells = load_congress_sells()
    variants = ["a_base", "a2020_base_window", "b_cheap", "c_earnings",
                "d_no_congress_exit", "e_all_filters"]
    # pooled[variant][level][horizon][split] = {ticker: [rets]}
    pooled = {v: {lv: {h: {"is": {}, "oos": {}} for h in HORIZONS}
                  for lv in LEVELS} for v in variants}
    pooled_all = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    entry_counts = {v: {lv: {"is": 0, "oos": 0} for lv in LEVELS}
                    for v in variants}
    dropped = {}
    for t in TICKERS:
        try:
            close = data[(t, "Close")].dropna()
        except KeyError:
            dropped[t] = "no price data"
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        eps, note = fetch_reported_eps(t)
        if eps is None:
            peg_daily = pd.Series(np.nan, index=close.index)
            growth_daily = pd.Series(np.nan, index=close.index)
            dropped[t] = f"EPS: {note} (filters b/c exclude all entries)"
        else:
            peg_daily, growth_daily = build_daily_fundamentals(close, eps)
        time.sleep(0.3)
        roll_high = close.rolling(WINDOW, min_periods=WINDOW).max()
        dd = close / roll_high - 1.0
        for h in HORIZONS:
            for b in ("is", "oos"):
                pooled_all[h][b][t] = [
                    float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                    for i in range(len(close) - h)
                    if (close.index[i] < SPLIT) == (b == "is")]
        sell_dates = sells.get(t, [])
        for lv in LEVELS:
            for i in range(1, len(close)):
                if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                    continue
                if not (dd.iloc[i - 1] > -lv and dd.iloc[i] <= -lv):
                    continue
                date = close.index[i]
                split = "is" if date < SPLIT else "oos"
                peg = peg_daily.iloc[i]
                growth = growth_daily.iloc[i]
                cheap = pd.notna(peg) and peg < 1.0
                earn = pd.notna(growth) and growth >= 0
                in_ptr_window = date >= PTR_START
                recent_sell = any(
                    date - pd.Timedelta(days=45) <= sd <= date
                    for sd in sell_dates)
                member = {
                    "a_base": True,
                    "a2020_base_window": in_ptr_window,
                    "b_cheap": cheap,
                    "c_earnings": earn,
                    "d_no_congress_exit": in_ptr_window and not recent_sell,
                    "e_all_filters": in_ptr_window and cheap and earn
                                     and not recent_sell,
                }
                for v, ok in member.items():
                    if not ok:
                        continue
                    entry_counts[v][lv][split] += 1
                    for h in HORIZONS:
                        j = i + h
                        if j < len(close):
                            r = float(close.iloc[j] / close.iloc[i] - 1) - COST
                            pooled[v][lv][h][split].setdefault(t, []).append(r)

    results = {}
    for v in variants:
        results[v] = {}
        for lv in LEVELS:
            results[v][f"{int(lv*100)}pct"] = {}
            for h in HORIZONS:
                for split in ("is", "oos"):
                    sig_by_t = pooled[v][lv][h][split]
                    sig = [r for rs in sig_by_t.values() for r in rs]
                    allr = [r for rs in pooled_all[h][split].values()
                            for r in rs]
                    st, at = fwd_stats(sig), fwd_stats(allr)
                    p = bootstrap_p_pooled(sig_by_t, pooled_all[h][split])
                    row = {"signal": st, "random": at, "confidence_P": p}
                    if split == "oos":
                        row["verdict"] = verdict(p, st["median_pct"],
                                                 at["median_pct"], st["n"])
                    results[v][f"{int(lv*100)}pct"][f"{h}d_{split}"] = row

    out = {
        "suite": "knife-stack",
        "question": "Do knife-test filters add or subtract vs raw "
                    "-20%/-25% drawdown-tier entry?",
        "spec": "Base = Suite 1 crossing close at/below -20%/-25% of "
                "trailing 252d closing high, buy at crossing close. "
                "b: trailing PEG<1 (Suite 2 method). c: TTM EPS YoY "
                ">=0 point-in-time. d: no House PTR sell filing prior "
                "45d (entries >=2020-02-16 only, cache limit). "
                "e: b+c+d. Horizons 21/42/63d, 5bps, IS<2022/OOS>=2022.",
        "entry_counts": {v: {f"{int(lv*100)}pct": entry_counts[v][lv]
                             for lv in LEVELS} for v in variants},
        "dropped_or_degraded": dropped,
        "caveats": [
            "Hindsight universe: today's 30 liquid leaders, returns "
            "inflated vs a 2016 picker.",
            "Pooled across tickers, not per-ticker; entries cluster in "
            "market-wide selloffs (2022, 2025-26), so effective "
            "independence is lower than n suggests.",
            "Congress filter uses House PTR filings only (no Senate), "
            "filing date known-date, cache from 2020-01-02; d/e "
            "restricted to entries >=2020-02-16 and compared against "
            "a2020 base on the same window.",
            "PEG/earnings from yfinance reported (non-GAAP) EPS, "
            "Suite 2 convention; missing/invalid EPS excludes the "
            "entry from b/c/e (counts in entry_counts).",
            "Random benchmark pool is all days in the split, including "
            "pre-2020 days for d/e IS rows.",
        ],
        "verdict_rule": "PASS P>=0.95 + OOS median>random + n>=20; "
                        "FAIL P<=0.50 or median<random; else INCONCLUSIVE.",
        "results": results,
    }
    path = os.path.join(HERE, "knife-stack-backtest-2026-12-16.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    for lv in LEVELS:
        print(f"\n=== -{int(lv*100)}% tier, OOS ===")
        print(f"{'variant':>20} {'hor':>4} {'n':>4} {'med%':>7} "
              f"{'rnd%':>7} {'P':>7} {'verdict':>12}")
        for v in variants:
            for h in HORIZONS:
                e = results[v][f"{int(lv*100)}pct"][f"{h}d_oos"]
                print(f"{v:>20} {h:>4} {e['signal']['n']:>4} "
                      f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>7} "
                      f"{e['random']['median_pct']:>7} "
                      f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>7} "
                      f"{e['verdict']:>12}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels, meds, rnds = [], [], []
        for lv in LEVELS:
            for v in variants:
                e = results[v][f"{int(lv*100)}pct"]["42d_oos"]
                labels.append(f"-{int(lv*100)}% {v}")
                meds.append(e["signal"]["median_pct"] or 0)
                rnds.append(e["random"]["median_pct"])
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.bar(x - 0.2, meds, 0.4, label="variant median")
        ax.bar(x + 0.2, rnds, 0.4, label="random timing")
        ax.set_xticks(x, labels, rotation=45, ha="right")
        ax.set_ylabel("OOS median 42d forward return %")
        ax.set_title("Knife-stack variants vs random timing (OOS 42d)")
        ax.legend()
        fig.savefig(os.path.join(HERE, "report", "img",
                                 "knife-stack-oos-42d-median.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__" and "--chart" not in __import__("sys").argv:
    main()


# --- Chart/log/beta-alpha (backtest skill layout, Den Dec 16 2026) ---
# Run: python3 test.py --chart  -> img/chart.webp + prints beta/alpha/CAGR
# Strategy line: equal-weight portfolio of open signal positions (fully
# invested when >=1 position open, cash 0% otherwise), entry at signal
# close, held HOLD trading days, 5bps cost per entry. Buy-and-hold line:
# equal-weight universe, daily rebalanced. S&P 500 line: VOO.
CHART_CONFIG = {'kind': 'dip', 'level': 0.2, 'hold': 42, 'tickers': ['NVDA', 'MSFT', 'AAPL', 'AVGO', 'GOOGL', 'META', 'AMZN', 'NFLX', 'JPM', 'BAC', 'GS', 'UNH', 'JNJ', 'LLY', 'CAT', 'HON', 'GE', 'HD', 'WMT', 'PG', 'PEP', 'XOM', 'CVX', 'LIN', 'NEE', 'AMGN', 'CRM', 'ORCL', 'ADBE', 'COST'], 'start': '2015-01-01', 'chart_start': '2016-01-01', 'strategy_label': 'Strategy: buy -20% dip, hold 42d (base, no filters)', 'bh_label': 'Buy-and-hold: 30-name universe equal-weight', 'title': 'Knife-stack: -20% dip base vs buy-and-hold vs S&P 500'}

def _chart_entries(closes):
    """Return list of (ticker, entry_index) for the chart strategy."""
    kind = CHART_CONFIG["kind"]
    entries = []
    if kind in ("dip", "dip_credit"):
        lv = CHART_CONFIG["level"]
        ratio_chg = None
        if kind == "dip_credit":
            import yfinance as _yf
            _d = _yf.download(["HYG", "LQD"], period="12y", interval="1d",
                              auto_adjust=True, progress=False,
                              group_by="ticker")
            _h = _d[("HYG", "Close")].dropna()
            _l = _d[("LQD", "Close")].dropna()
            _h.index = pd.to_datetime(_h.index).tz_localize(None)
            _l.index = pd.to_datetime(_l.index).tz_localize(None)
            _r = (_h / _l).dropna()
            ratio_chg = _r / _r.shift(21) - 1
        for t, close in closes.items():
            dd = close / close.rolling(252, min_periods=252).max() - 1.0
            for i in range(1, len(close)):
                if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                    continue
                if dd.iloc[i - 1] > -lv and dd.iloc[i] <= -lv:
                    if ratio_chg is not None:
                        chg = ratio_chg.asof(close.index[i])
                        if pd.isna(chg) or chg >= 0:
                            continue
                    entries.append((t, i))
    elif kind == "weinstein_base":
        for t, close in closes.items():
            w = weekly_frame(close)
            wc = w["Close"].to_numpy(dtype=float)
            wma = w["MA30"].to_numpy(dtype=float)
            wslope = w["slope"].to_numpy(dtype=float)
            for k in range(1, len(w)):
                if w.index[k] < SIGNAL_START:
                    continue
                if wc[k] > wma[k] and wc[k - 1] < wma[k - 1] \
                        and wslope[k] > -FLAT_BAND:
                    streak, j = 0, k - 1
                    while j >= 0 and wc[j] < wma[j]:
                        streak += 1
                        j -= 1
                    if streak >= 4:
                        ex = int(close.index.searchsorted(
                            w.index[k], side="right"))
                        if ex < len(close):
                            entries.append((t, ex))
    elif kind == "insider_officer":
        ciks = issuer_ciks()
        df = load_form4(ciks)
        signals = find_officer_buys(df)
        for t, close in closes.items():
            for sd in signals.get(t, []):
                i = int(close.index.searchsorted(sd, side="right"))
                if i < len(close):
                    entries.append((t, i))
    return entries

def _equity_from_entries(closes, entries, hold, index):
    """Daily strategy returns on `index` from equal-weight open positions."""
    pos = pd.Series(0.0, index=index)
    cnt = pd.Series(0.0, index=index)
    for t, i in entries:
        close = closes[t]
        rets = close.pct_change()
        for j in range(i + 1, min(i + hold + 1, len(close))):
            d = close.index[j]
            if d in pos.index:
                pos[d] += float(rets.iloc[j]) - (0.0005 if j == i + 1 else 0.0)
                cnt[d] += 1
    strat = (pos / cnt.replace(0, np.nan)).fillna(0.0)
    return strat

def _cagr(curve):
    yrs = (curve.index[-1] - curve.index[0]).days / 365.25
    return float(curve.iloc[-1] ** (1 / yrs) - 1) if yrs > 0 else float("nan")

def _beta_alpha(strat_ret, bench_ret, mask):
    s, b = strat_ret[mask], bench_ret[mask]
    df = pd.concat([s, b], axis=1).dropna()
    if len(df) < 30 or df.iloc[:, 1].var() == 0:
        return float("nan"), float("nan"), len(df)
    beta = float(df.cov().iloc[0, 1] / df.iloc[:, 1].var())
    alpha_d = float(df.iloc[:, 0].mean() - beta * df.iloc[:, 1].mean())
    return beta, alpha_d * 252, len(df)

def make_chart():
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import yfinance as _yf
    cfg = CHART_CONFIG
    tickers = cfg["tickers"]
    data = _yf.download(tickers + ["VOO"], start=cfg["start"],
                        interval="1d", auto_adjust=True, progress=False,
                        group_by="ticker")
    closes = {}
    for t in tickers:
        try:
            c = data[(t, "Close")].dropna()
        except KeyError:
            continue
        c.index = pd.to_datetime(c.index).tz_localize(None)
        if len(c) > 300:
            closes[t] = c
    voo = data[("VOO", "Close")].dropna()
    voo.index = pd.to_datetime(voo.index).tz_localize(None)
    entries = _chart_entries(closes)
    start = pd.Timestamp(cfg["chart_start"])
    index = voo.index[voo.index >= start]
    strat_ret = _equity_from_entries(closes, entries, cfg["hold"], index)
    uni_ret = pd.concat([c.pct_change() for c in closes.values()],
                        axis=1).reindex(index).mean(axis=1).fillna(0.0)
    voo_ret = voo.pct_change().reindex(index).fillna(0.0)
    curves = {
        cfg["strategy_label"]: (1 + strat_ret).cumprod(),
        cfg["bh_label"]: (1 + uni_ret).cumprod(),
        "S&P 500 (VOO)": (1 + voo_ret).cumprod(),
    }
    split = pd.Timestamp("2022-01-01")
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for label, curve in curves.items():
        ax.plot(curve.index, curve.values,
                label=f"{label}  CAGR {_cagr(curve):+.1%}")
    ax.axvline(split, color="gray", linestyle="--", linewidth=1)
    ax.text(split, ax.get_ylim()[1], " OOS →", va="top", fontsize=9)
    ax.set_yscale("log")
    ax.set_title(cfg["title"])
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="upper left")
    _bf, _af, _ = _beta_alpha(strat_ret, voo_ret, index >= index[0])
    _bo, _ao, _ = _beta_alpha(strat_ret, voo_ret, index >= split)
    ax.text(0.98, 0.04,
            f"Beta vs S&P 500 (VOO): full {_bf:.2f}, OOS {_bo:.2f}\n"
            f"Alpha (ann., rf=0): full {_af:+.1%}, OOS {_ao:+.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
            bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
    fig.tight_layout()
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "img"), exist_ok=True)
    out = os.path.join(here, "img", "chart.webp")
    fig.savefig(out, format="webp", dpi=130)
    plt.close(fig)
    n_oos = sum(1 for t, i in entries if closes[t].index[i] >= split)
    print(f"chart: {out}")
    print(f"entries total={len(entries)} oos={n_oos} hold={cfg['hold']}d")
    for label, curve in curves.items():
        oos_curve = curve[curve.index >= split]
        oos_curve = oos_curve / oos_curve.iloc[0]
        print(f"{label}: CAGR full {_cagr(curve):+.2%} "
              f"OOS {_cagr(oos_curve):+.2%} final ${curve.iloc[-1]:.2f}")
    for name, mask in (("full", index >= index[0]), ("OOS", index >= split)):
        beta, alpha, n = _beta_alpha(strat_ret, voo_ret, mask)
        print(f"beta/alpha vs VOO ({name}, daily, rf=0, n={n}): "
              f"beta {beta:.3f} alpha {alpha:+.2%}/yr")

if __name__ == "__main__" and "--chart" in __import__("sys").argv:
    make_chart()
