"""Suite 5 (insider) — open-market Form 4 buy clusters, 30-name universe.

Hypothesis (PLAN.md): insider buy clusters predict returns above random
timing. Cluster = 3+ distinct reporting owners with open-market buys
(transaction code P, acquired) whose FILINGS arrive within a rolling
30-calendar-day window, with no officer sale (code S by an officer)
filed in the same window. Signal date = filing date that completes the
cluster (point-in-time: only filings known that day count). Entry =
next trading day close after signal date. One entry per episode:
30-day suppression after a cluster fires for the same ticker.
10b5-1: filings flagged AFF10B5ONE=1 in the SEC dataset are excluded
(flag exists in recent quarters; older quarters lack it — stated gap).

Variant: single-officer buy >= $500K (officer code P, filing total),
entry next trading day close, 21-day suppression per ticker.

Data: SEC Insider Transactions Data Sets (quarterly bulk TSV, free),
2016Q1-2026Q3, filtered to the 30-name universe by issuer CIK.
Prices: yfinance 11y auto-adjusted (Suites 1/2 convention).

Spec (backtests/PLAN.md): horizons 21/42/63 trading days, 5 bps cost,
IS < 2022-01-01 / OOS >= 2022-01-01 (OOS headline), benchmark = same
stock random day same horizon, bootstrap P 10,000 batched by 1,000,
stratified by ticker. Verdict: PASS P>=0.95 + OOS median > random +
n>=20; FAIL P<=0.50 or median < random; else INCONCLUSIVE; n<20 never
PASS.
"""
import io
import json
import os
import time
import urllib.request
import zipfile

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
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data")
UA = {"User-Agent": "VibeTechnologies research admin@vibebrowser.app",
      "Accept-Encoding": "gzip, deflate", "Host": "www.sec.gov"}
QUARTERS = [f"{y}q{q}" for y in range(2016, 2027) for q in range(1, 5)
            if not (y == 2026 and q == 4)]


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
    if not any(len(v) > 0 for v in per_ticker_signal.values()):
        return None
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values() if len(v) > 0])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items() if len(v) > 0]
    pools = {t: np.asarray(per_ticker_all[t], dtype=float) for t, _ in counts}
    below = done = 0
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


def fetch(url, host="www.sec.gov"):
    import gzip as gz
    req = urllib.request.Request(url, headers={**UA, "Host": host})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b" and not url.endswith(".zip"):
        raw = gz.decompress(raw)
    return raw


def issuer_ciks():
    """ticker -> CIK from EDGAR company_tickers.json."""
    cache = os.path.join(CACHE, "company_tickers.json")
    if os.path.exists(cache):
        raw = open(cache, "rb").read()
    else:
        raw = fetch("https://www.sec.gov/files/company_tickers.json")
        open(cache, "wb").write(raw)
    d = json.loads(raw)
    by_ticker = {v["ticker"]: int(v["cik_str"]) for v in d.values()}
    return {t: by_ticker[t] for t in TICKERS if t in by_ticker}


def load_form4(cik_to_ticker):
    """All Form 4 non-derivative transactions for universe issuers.
    Returns DataFrame: ticker, filing_date, owner_cik, relationship,
    code, shares, price, value, aff10b51."""
    os.makedirs(CACHE, exist_ok=True)
    frames = []
    aff_quarters = []
    for q in QUARTERS:
        path = os.path.join(CACHE, f"{q}_form345.zip")
        if not os.path.exists(path):
            url = ("https://www.sec.gov/files/structureddata/data/"
                   f"insider-transactions-data-sets/{q}_form345.zip")
            try:
                raw = fetch(url)
            except Exception as e:
                print(f"{q}: download failed {e}")
                continue
            open(path, "wb").write(raw)
            time.sleep(0.2)
        z = zipfile.ZipFile(path)
        def read_tsv(name):
            return pd.read_csv(io.BytesIO(z.read(name)), sep="\t",
                               dtype=str, low_memory=False)
        sub = read_tsv("SUBMISSION.tsv")
        sub = sub[(sub["DOCUMENT_TYPE"] == "4")]
        sub["ISSUERCIK"] = pd.to_numeric(sub["ISSUERCIK"], errors="coerce")
        sub = sub[sub["ISSUERCIK"].isin(cik_to_ticker.keys())]
        if sub.empty:
            continue
        if "AFF10B5ONE" in sub.columns:
            aff_quarters.append(q)
        else:
            sub["AFF10B5ONE"] = None
        own = read_tsv("REPORTINGOWNER.tsv")
        trans = read_tsv("NONDERIV_TRANS.tsv")
        m = trans.merge(sub[["ACCESSION_NUMBER", "FILING_DATE",
                             "ISSUERCIK", "AFF10B5ONE"]],
                        on="ACCESSION_NUMBER", how="inner")
        m = m.merge(own[["ACCESSION_NUMBER", "RPTOWNERCIK",
                         "RPTOWNER_RELATIONSHIP"]],
                    on="ACCESSION_NUMBER", how="left")
        frames.append(m)
    df = pd.concat(frames, ignore_index=True)
    df["ticker"] = df["ISSUERCIK"].map(cik_to_ticker)
    df["filing_date"] = pd.to_datetime(df["FILING_DATE"], errors="coerce")
    df["shares"] = pd.to_numeric(df["TRANS_SHARES"], errors="coerce")
    df["price"] = pd.to_numeric(df["TRANS_PRICEPERSHARE"], errors="coerce")
    df["value"] = df["shares"] * df["price"]
    df = df.dropna(subset=["filing_date", "ticker"])
    print(f"Form 4 transactions: {len(df)}, "
          f"{df['filing_date'].min().date()}..{df['filing_date'].max().date()}, "
          f"AFF10B5ONE quarters: {len(aff_quarters)}/{len(QUARTERS)}")
    return df, aff_quarters


def find_clusters(df):
    """Per ticker: cluster signal dates (filing date completing 3+
    distinct P-buyers in 30d, no officer S filing in window)."""
    buys = df[(df["TRANS_CODE"] == "P") &
              (df["TRANS_ACQUIRED_DISP_CD"] == "A") &
              (~df["AFF10B5ONE"].fillna("0").astype(str).str.lower().isin(["1", "true"]))]
    officer_sales = df[(df["TRANS_CODE"] == "S") &
                       (df["RPTOWNER_RELATIONSHIP"].fillna("")
                        .str.contains("Officer"))]
    signals = {}  # ticker -> [signal dates]
    detail = []
    for t in TICKERS:
        b = buys[buys["ticker"] == t].sort_values("filing_date")
        s = officer_sales[officer_sales["ticker"] == t]
        # one row per (filing_date, owner): first buy filing per owner-day
        b = b.drop_duplicates(subset=["filing_date", "RPTOWNERCIK"])
        dates = list(b["filing_date"])
        owners = list(b["RPTOWNERCIK"])
        sale_dates = sorted(s["filing_date"])
        sigs = []
        last_fire = None
        for i in range(len(dates)):
            if last_fire is not None and \
                    (dates[i] - last_fire).days <= 30:
                continue
            window_start = dates[i] - pd.Timedelta(days=30)
            window_owners = {owners[j] for j in range(i + 1)
                             if dates[j] >= window_start}
            if len(window_owners) < 3:
                continue
            if any(window_start <= sd <= dates[i] for sd in sale_dates):
                continue
            sigs.append(dates[i])
            last_fire = dates[i]
            detail.append({"ticker": t, "signal_date": str(dates[i].date()),
                           "owners": len(window_owners)})
        signals[t] = sigs
    return signals, detail


def find_officer_buys(df):
    """Single-officer P-buy filings totaling >= $500K."""
    buys = df[(df["TRANS_CODE"] == "P") &
              (df["TRANS_ACQUIRED_DISP_CD"] == "A") &
              (~df["AFF10B5ONE"].fillna("0").astype(str).str.lower().isin(["1", "true"])) &
              (df["RPTOWNER_RELATIONSHIP"].fillna("")
               .str.contains("Officer"))]
    g = buys.groupby(["ticker", "ACCESSION_NUMBER", "filing_date"],
                     as_index=False)["value"].sum()
    g = g[g["value"] >= 500_000].sort_values("filing_date")
    signals = {}
    for t in TICKERS:
        dates = list(g[g["ticker"] == t]["filing_date"])
        sigs, last = [], None
        for d in dates:
            if last is not None and (d - last).days <= 21:
                continue
            sigs.append(d)
            last = d
        signals[t] = sigs
    return signals


def score(signals, closes):
    """Entry = next trading day close after signal date."""
    pooled = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    pooled_all = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    entries = {"is": 0, "oos": 0}
    for t in TICKERS:
        close = closes.get(t)
        if close is None:
            continue
        for h in HORIZONS:
            for split in ("is", "oos"):
                pooled_all[h][split][t] = [
                    float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                    for i in range(len(close) - h)
                    if (close.index[i] < SPLIT) == (split == "is")]
        for sd in signals.get(t, []):
            i = close.index.searchsorted(sd, side="right")
            if i >= len(close):
                continue
            split = "is" if close.index[i] < SPLIT else "oos"
            entries[split] += 1
            for h in HORIZONS:
                j = i + h
                if j < len(close):
                    r = float(close.iloc[j] / close.iloc[i] - 1) - COST
                    pooled[h][split].setdefault(t, []).append(r)
    rows = {}
    for h in HORIZONS:
        for split in ("is", "oos"):
            sig_by_t = pooled[h][split]
            sig = [r for rs in sig_by_t.values() for r in rs]
            allr = [r for rs in pooled_all[h][split].values() for r in rs]
            st, at = fwd_stats(sig), fwd_stats(allr)
            p = bootstrap_p_pooled(sig_by_t, pooled_all[h][split])
            row = {"signal": st, "random": at, "confidence_P": p}
            if split == "oos":
                row["verdict"] = verdict(p, st["median_pct"],
                                         at["median_pct"], st["n"])
            rows[f"{h}d_{split}"] = row
    return rows, entries


def main():
    os.makedirs(CACHE, exist_ok=True)
    ciks = issuer_ciks()
    print("CIKs resolved:", len(ciks), "missing:",
          [t for t in TICKERS if t not in ciks])
    cik_to_ticker = {v: k for k, v in ciks.items()}
    df, aff_quarters = load_form4(cik_to_ticker)
    df.to_csv(os.path.join(CACHE, "form4-universe.csv.gz"), index=False)

    print("Downloading prices (30 names, 11y)...")
    data = yf.download(TICKERS, period="11y", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    closes = {}
    for t in TICKERS:
        try:
            c = data[(t, "Close")].dropna()
            c.index = pd.to_datetime(c.index).tz_localize(None)
            closes[t] = c
        except KeyError:
            print(f"{t}: no price data")

    cluster_signals, detail = find_clusters(df)
    officer_signals = find_officer_buys(df)
    print("clusters per ticker:",
          {t: len(v) for t, v in cluster_signals.items() if v})
    print("officer buys per ticker:",
          {t: len(v) for t, v in officer_signals.items() if v})

    results = {}
    for name, sigs in [("cluster_3plus", cluster_signals),
                       ("officer_buy_500k", officer_signals)]:
        rows, entries = score(sigs, closes)
        results[name] = {"entries": entries, "rows": rows}

    out = {
        "suite": "insider",
        "spec": "Cluster = 3+ distinct owners code-P buy filings within "
                "30d, no officer code-S filing in window, AFF10B5ONE "
                "excluded where flagged; signal = completing filing "
                "date; entry next trading day close; 30d suppression. "
                "Variant: single-officer P-buy filing >=$500K, 21d "
                "suppression. Horizons 21/42/63d, 5bps, IS<2022/OOS>=2022.",
        "data": "SEC Insider Transactions Data Sets 2016Q1-2026Q1 "
                "available at run time (2026Q2/Q3 unpublished, 404), "
                "Form 4, universe by issuer CIK. "
                f"AFF10B5ONE flag present in {len(aff_quarters)}/"
                f"{len(QUARTERS)} quarters "
                f"({aff_quarters[0] if aff_quarters else 'none'}.."
                f"{aff_quarters[-1] if aff_quarters else 'none'}); "
                "10b5-1 buys before that are not excluded (gap).",
        "cluster_detail": detail,
        "caveats": [
            "Hindsight universe: today's 30 liquid leaders; mega-cap "
            "insider open-market buying is rare, so n is small and "
            "clusters concentrate in a few names/periods.",
            "Filing-date signal (known date), not trade date; Form 4 "
            "due within 2 business days, so signal lags trade slightly.",
            "10b5-1 exclusion only where AFF10B5ONE flag exists; "
            "earlier planned buys remain in sample.",
            "Pooled across tickers, not per-ticker.",
        ],
        "verdict_rule": "PASS P>=0.95 + OOS median>random + n>=20; "
                        "FAIL P<=0.50 or median<random; else INCONCLUSIVE.",
        "results": results,
    }
    path = os.path.join(HERE, "insider-cluster-backtest-2026-12-16.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    for name in results:
        print(f"\n=== {name} (entries {results[name]['entries']}) ===")
        print(f"{'hor':>4} {'split':>4} {'n':>4} {'med%':>7} {'rnd%':>7} "
              f"{'P':>7} {'verdict':>12}")
        for h in HORIZONS:
            for split in ("is", "oos"):
                e = results[name]["rows"][f"{h}d_{split}"]
                print(f"{h:>4} {split:>4} {e['signal']['n']:>4} "
                      f"{e['signal']['median_pct'] if e['signal']['median_pct'] is not None else '-':>7} "
                      f"{e['random']['median_pct']:>7} "
                      f"{e['confidence_P'] if e['confidence_P'] is not None else '-':>7} "
                      f"{e.get('verdict', '-'):>12}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels, meds, rnds = [], [], []
        for name in results:
            for h in HORIZONS:
                e = results[name]["rows"][f"{h}d_oos"]
                labels.append(f"{name} {h}d")
                meds.append(e["signal"]["median_pct"] or 0)
                rnds.append(e["random"]["median_pct"])
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(x - 0.2, meds, 0.4, label="signal median")
        ax.bar(x + 0.2, rnds, 0.4, label="random timing")
        ax.set_xticks(x, labels, rotation=45, ha="right")
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Insider clusters vs random timing (OOS)")
        ax.legend()
        fig.savefig(os.path.join(HERE, "report", "img",
                                 "insider-oos-median.png"),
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
CHART_CONFIG = {'kind': 'insider_officer', 'hold': 42, 'tickers': ['NVDA', 'MSFT', 'AAPL', 'AVGO', 'GOOGL', 'META', 'AMZN', 'NFLX', 'JPM', 'BAC', 'GS', 'UNH', 'JNJ', 'LLY', 'CAT', 'HON', 'GE', 'HD', 'WMT', 'PG', 'PEP', 'XOM', 'CVX', 'LIN', 'NEE', 'AMGN', 'CRM', 'ORCL', 'ADBE', 'COST'], 'start': '2015-01-01', 'chart_start': '2016-01-01', 'strategy_label': 'Strategy: officer buy >=$500K, hold 42d', 'bh_label': 'Buy-and-hold: 30-name universe equal-weight', 'title': 'Insider: officer-buy signal vs buy-and-hold vs S&P 500'}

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
        df, _aff = load_form4({v: k for k, v in ciks.items()})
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
