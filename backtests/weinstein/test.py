"""Powered Weinstein stage-timing backtest (Dec 16, 2026).

Den asked: "Chart timing (Weinstein): unproven — create backtest and prove?"
Suite 3 (backtests/weinstein-technical/, 30 names, 2016-2026) was
underpowered: price-only Stage 2 entry INCONCLUSIVE at all horizons OOS;
full-rule n=13 OOS, INCONCLUSIVE. This suite expands power: ~100 liquid
US names, history from 2010, and a 126d horizon (Weinstein's method is
months-scale; 21/42/63d kept for comparability with Suites 1-5).

Book: Stan Weinstein, Secrets for Profiting in Bull and Bear Markets.
Stage analysis on weekly bars, 30-week moving average.

Signals (weekly bars = W-FRI, close = last daily close of the week,
MA30 = 30-week mean of weekly closes, slope = MA30[w]/MA30[w-10]-1):
  a  stage2_base : weekly close crosses above MA30 (prior week below)
                   after >= 4 consecutive weeks below the MA (Stage 1
                   base), MA flattening or rising (slope > -0.5%).
  a2 stage2_dip  : same cross + MA condition, but only 1-3 weeks below
                   before the cross (dip-vs-base split).
  b  full_rule   : stage2_base + volume expansion (breakout-week volume
                   > mean volume of prior 12 weeks) + relative strength
                   vs SPY rising (26-week change of price/SPY ratio > 0)
                   + market in Stage 2 (SPY weekly close above its MA30
                   with slope > +0.5%).
  c  stage4_exit : first weekly close below a falling MA30 (slope <
                   -0.5%) after prior week at/above the MA. Tested as
                   sell/avoid: forward returns after the signal vs
                   random timing. Negative edge (signal median below
                   random, P_buy near 0) = the exit works.

Entry: next trading day's close after the signal week (the weekly bar is
complete only after Friday's close; no look-ahead — MA, volume and RS use
completed weeks only). Horizons 21/42/63/126 trading days. Cost 5 bps
both legs. IS entry < 2022-01-01, OOS >= 2022-01-01, OOS headline.
Benchmark: same stock, random day, same horizon, same split.
Bootstrap P: 10,000 resamples batched by 1,000, stratified by ticker;
P = fraction where random median < signal median.
Verdict (buy signals): PASS P>=0.95 + OOS median > random + OOS n>=20;
FAIL P<=0.50 or median < random; else INCONCLUSIVE.
Verdict (stage4_exit, inverted): PASS (exit works) P<=0.05 + OOS median
< random + n>=20; FAIL P>=0.50 or median > random; else INCONCLUSIVE.

Universe selection rule: 100 of today's largest, most liquid US-listed
names across sectors with long trading history (listed below). This is
NOT point-in-time index membership — free data has no historical
constituent lists with delisted names, so survivorship/hindsight bias is
present and returns are inflated vs a 2010 picker. Stated, not hidden.
A few names listed after 2010 (META 2012, PANW/NOW 2012, CRWD 2019);
they contribute from listing + warmup.
"""
import json
import math
import os

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = [
    # tech / comms (29)
    "AAPL", "MSFT", "NVDA", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
    "CRM", "ORCL", "ADBE", "AMD", "INTC", "CSCO", "IBM", "QCOM", "TXN",
    "AMAT", "MU", "ADI", "LRCX", "KLAC", "SNPS", "CDNS", "INTU", "NOW",
    "PANW", "CRWD", "DIS",
    # finance (15)
    "JPM", "BAC", "GS", "MS", "WFC", "C", "AXP", "SCHW", "BLK", "SPGI",
    "CME", "ICE", "PGR", "TRV", "CB",
    # health (14)
    "UNH", "JNJ", "LLY", "ABBV", "MRK", "PFE", "AMGN", "GILD", "ISRG",
    "TMO", "DHR", "ABT", "BMY", "CVS",
    # consumer (15)
    "HD", "WMT", "PG", "PEP", "COST", "MCD", "NKE", "SBUX", "LOW",
    "TGT", "TJX", "BKNG", "MAR", "GM", "F",
    # industrial / energy / materials / utilities (20)
    "CAT", "HON", "GE", "RTX", "UNP", "UPS", "DE", "MMM", "BA", "LMT",
    "XOM", "CVX", "COP", "SLB", "EOG", "LIN", "NEE", "DUK", "SO", "WM",
    # telecom / payments (7)
    "CMCSA", "T", "VZ", "MA", "V", "PYPL", "ACN",
]
assert len(TICKERS) == 100 and len(set(TICKERS)) == 100
INDEX = "SPY"
HORIZONS = [21, 42, 63, 126]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
START = "2009-01-01"          # warmup for MA30 + slope
SIGNAL_START = pd.Timestamp("2010-01-01")
END = "2026-12-17"
N_BOOT = 10000
BOOT_BATCH = 1000
FLAT_BAND = 0.005
SIGNALS = ["stage2_base", "stage2_dip", "full_rule", "stage4_exit"]
HERE = os.path.dirname(os.path.abspath(__file__))


def weekly_frame(close, volume=None):
    """W-FRI weekly bars; drop a trailing partial week (bin label after
    the last daily bar). MA30 + 10-week slope; rows need both."""
    w = close.resample("W-FRI").last().dropna().to_frame("Close")
    if volume is not None:
        w["Volume"] = volume.resample("W-FRI").sum()
        w = w.dropna()
    if len(w) and w.index[-1] > close.index[-1]:
        w = w.iloc[:-1]
    w["MA30"] = w["Close"].rolling(30).mean()
    w["slope"] = w["MA30"] / w["MA30"].shift(10) - 1
    return w.dropna()


def bootstrap_p(sig_by_t, all_by_t, seed=42):
    """Stratified pooled bootstrap, batched by 1,000.
    P = fraction of resamples where random median < signal median."""
    counts = [(t, len(v)) for t, v in sig_by_t.items() if len(v) > 0]
    sig = np.concatenate([np.asarray(sig_by_t[t], dtype=float)
                          for t, _ in counts]) if counts else np.array([])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    below = done = 0
    while done < N_BOOT:
        b = min(BOOT_BATCH, N_BOOT - done)
        mats = [rng.choice(np.asarray(all_by_t[t], dtype=float),
                           size=(b, n), replace=True) for t, n in counts]
        below += int((np.median(np.concatenate(mats, axis=1), axis=1)
                      < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def verdict_buy(p, med, rnd, n):
    if med is None or rnd is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rnd and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rnd:
        return "FAIL"
    return "INCONCLUSIVE"


def verdict_exit(p, med, rnd, n):
    """Inverted: exit works when forward returns after it are reliably
    BELOW random timing."""
    if med is None or rnd is None:
        return "INCONCLUSIVE"
    if p is not None and p <= 0.05 and med < rnd and n >= 20:
        return "PASS"
    if (p is not None and p >= 0.50) or med > rnd:
        return "FAIL"
    return "INCONCLUSIVE"


def stats(rets):
    r = pd.Series(rets, dtype=float)
    if len(r) == 0:
        return {"n": 0, "median_pct": None, "mean_pct": None,
                "win_rate_pct": None}
    return {"n": int(len(r)),
            "median_pct": round(float(r.median()) * 100, 2),
            "mean_pct": round(float(r.mean()) * 100, 2),
            "win_rate_pct": round(float((r > 0).mean()) * 100, 1)}


def main():
    data = yf.download(TICKERS + [INDEX], start=START, end=END,
                       auto_adjust=True, progress=False, group_by="ticker")
    spy_close = data[(INDEX, "Close")].dropna()
    spy_close.index = pd.to_datetime(spy_close.index).tz_localize(None)
    spy_w = weekly_frame(spy_close)
    spy_stage2 = (spy_w["Close"] > spy_w["MA30"]) & (spy_w["slope"] > FLAT_BAND)

    # sig[signal][horizon][split] = list; *_by_t stratified copies
    sig = {s: {h: {"is": [], "oos": []} for h in HORIZONS} for s in SIGNALS}
    sig_by_t = {s: {h: {"is": {}, "oos": {}} for h in HORIZONS}
                for s in SIGNALS}
    allr = {h: {"is": [], "oos": []} for h in HORIZONS}
    all_by_t = {h: {"is": {}, "oos": {}} for h in HORIZONS}
    entry_counts = {s: {"is": 0, "oos": 0} for s in SIGNALS}
    missing = []

    for t in TICKERS:
        try:
            close = data[(t, "Close")].dropna()
            volume = data[(t, "Volume")].dropna()
        except KeyError:
            missing.append(t)
            continue
        if len(close) < 500:
            missing.append(t)
            continue
        close.index = pd.to_datetime(close.index).tz_localize(None)
        volume.index = pd.to_datetime(volume.index).tz_localize(None)
        volume = volume.reindex(close.index).fillna(0)
        w = weekly_frame(close, volume)
        ratio = (close / spy_close).dropna()
        rs_w = ratio.resample("W-FRI").last().dropna()
        rs26 = rs_w / rs_w.shift(26) - 1

        close_v = close.to_numpy(dtype=float)
        dates = close.index
        per_sig = {s: {h: {"is": [], "oos": []} for h in HORIZONS}
                   for s in SIGNALS}

        wc = w["Close"].to_numpy(dtype=float)
        wma = w["MA30"].to_numpy(dtype=float)
        wslope = w["slope"].to_numpy(dtype=float)
        wvol = w["Volume"].to_numpy(dtype=float)
        wdates = w.index

        for k in range(1, len(w)):
            fri = wdates[k]
            if fri < SIGNAL_START:
                continue
            fired = []
            cross_up = wc[k] > wma[k] and wc[k - 1] < wma[k - 1]
            if cross_up and wslope[k] > -FLAT_BAND:
                streak = 0
                j = k - 1
                while j >= 0 and wc[j] < wma[j]:
                    streak += 1
                    j -= 1
                if streak >= 4:
                    fired.append("stage2_base")
                    # full rule confirmations (completed weeks only)
                    vol_ok = (k >= 12 and
                              wvol[k] > float(np.mean(wvol[k - 12:k])))
                    try:
                        rs_ok = float(rs26.loc[fri]) > 0
                    except (KeyError, TypeError, ValueError):
                        rs_ok = False
                    try:
                        mkt_ok = bool(spy_stage2.loc[fri])
                    except KeyError:
                        mkt_ok = False
                    if vol_ok and rs_ok and mkt_ok:
                        fired.append("full_rule")
                elif streak >= 1:
                    fired.append("stage2_dip")
            if wc[k] < wma[k] and wc[k - 1] >= wma[k - 1] \
                    and wslope[k] < -FLAT_BAND:
                fired.append("stage4_exit")
            if not fired:
                continue
            # entry: first daily close strictly after the Friday label
            ex = int(dates.searchsorted(fri, side="right"))
            if ex >= len(close):
                continue
            b = "is" if dates[ex] < SPLIT else "oos"
            for s in fired:
                entry_counts[s][b] += 1
                for h in HORIZONS:
                    j = ex + h
                    if j < len(close):
                        r = float(close_v[j] / close_v[ex] - 1) - COST
                        per_sig[s][h][b].append(r)

        # random-timing benchmark: any daily close from SIGNAL_START
        start_pos = int(dates.searchsorted(SIGNAL_START))
        per_all = {h: {"is": [], "oos": []} for h in HORIZONS}
        for h in HORIZONS:
            for i in range(start_pos, len(close) - h):
                b = "is" if dates[i] < SPLIT else "oos"
                per_all[h][b].append(
                    float(close_v[i + h] / close_v[i] - 1) - COST)
        for s in SIGNALS:
            for h in HORIZONS:
                for b in ("is", "oos"):
                    sig[s][h][b].extend(per_sig[s][h][b])
                    sig_by_t[s][h][b][t] = per_sig[s][h][b]
        for h in HORIZONS:
            for b in ("is", "oos"):
                allr[h][b].extend(per_all[h][b])
                all_by_t[h][b][t] = per_all[h][b]
        print(f"{t}: base={entry_counts['stage2_base']} "
              f"full={entry_counts['full_rule']} "
              f"exit={entry_counts['stage4_exit']}", flush=True)

    out_signals = {}
    for s in SIGNALS:
        out_signals[s] = {}
        for h in HORIZONS:
            for b in ("is", "oos"):
                st, at = stats(sig[s][h][b]), stats(allr[h][b])
                p = bootstrap_p(sig_by_t[s][h][b], all_by_t[h][b])
                entry = {"signal": st, "random": at, "confidence_P": p}
                if b == "oos":
                    vf = verdict_exit if s == "stage4_exit" else verdict_buy
                    entry["verdict"] = vf(p, st["median_pct"],
                                          at["median_pct"], st["n"])
                out_signals[s][f"{h}d_{b}"] = entry
                print(s, h, b, st, "rnd_med", at["median_pct"], "P", p,
                      entry.get("verdict", ""), flush=True)

    out = {
        "suite": "weinstein",
        "question": "Does Weinstein stage timing have edge? Powered rerun "
                    "of Suite 3 (30 names, underpowered).",
        "book": "Stan Weinstein, Secrets for Profiting in Bull and Bear "
                "Markets — stage analysis, 30-week MA.",
        "universe": TICKERS,
        "universe_rule": "100 of today's largest/most liquid US names "
                         "across sectors, long history. NOT point-in-time "
                         "membership (unavailable free): survivorship/"
                         "hindsight bias present, returns inflated.",
        "missing_tickers": missing,
        "method": "Weekly W-FRI bars, MA30, slope=MA30/MA30-10w-1. "
                  "stage2_base: cross above MA30 after >=4w below, slope "
                  ">-0.5%. stage2_dip: same, 1-3w below. full_rule: base "
                  "+ breakout-week volume > prior-12w mean + 26w RS vs "
                  "SPY >0 + SPY above rising MA30. stage4_exit: first "
                  "weekly close below falling MA30 (slope <-0.5%) after "
                  "prior week at/above. Entry next trading day close "
                  "after signal week. Horizons 21/42/63/126d (126d: "
                  "Weinstein is months-scale). 5bps cost both legs. "
                  "IS <2022, OOS >=2022 headline. Random same-stock "
                  "same-horizon benchmark, stratified bootstrap P, "
                  "10,000 resamples batched by 1,000.",
        "verdict_rule": "Buy signals PASS P>=0.95 + median>random + n>=20 "
                        "OOS; FAIL P<=0.50 or median<random; else "
                        "INCONCLUSIVE. stage4_exit inverted: PASS "
                        "P<=0.05 + median<random + n>=20; FAIL P>=0.50 "
                        "or median>random; else INCONCLUSIVE.",
        "entry_counts": entry_counts,
        "signals": out_signals,
        "caveats": [
            "Hindsight/survivorship universe: today's leaders, no "
            "delisted names, not point-in-time membership.",
            "Entries overlap in time (many names cross in the same "
            "market turn); pooled n overstates independent bets.",
            "Random benchmark includes all market regimes in the split; "
            "signal entries cluster after bases/bear markets.",
            "Volume/RS/market confirmations are one faithful reading of "
            "the book; the book also uses resistance, sector stage and "
            "stop placement, not tested here.",
            "Adjusted prices (splits/dividends), yfinance.",
        ],
    }
    path = os.path.join(HERE, "weinstein-backtest-2026-12-16.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)
    print("entry_counts", json.dumps(entry_counts))
    print("missing", missing)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = [f"{h}d" for h in HORIZONS]
        x = np.arange(len(labels))
        fig, ax = plt.subplots(figsize=(9, 4.5))
        width = 0.16
        for i, s in enumerate(SIGNALS):
            meds = [out_signals[s][f"{h}d_oos"]["signal"]["median_pct"]
                    for h in HORIZONS]
            ax.bar(x + (i - 2) * width, meds, width, label=s)
        rnd = [out_signals["stage2_base"][f"{h}d_oos"]["random"]
               ["median_pct"] for h in HORIZONS]
        ax.bar(x + 2 * width, rnd, width, label="random timing")
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(x, labels)
        ax.set_ylabel("OOS median forward return %")
        ax.set_title("Weinstein signals vs random timing (OOS >=2022, "
                     "100 names)")
        ax.legend(fontsize=8)
        imgdir = os.path.join(HERE, "report", "img")
        os.makedirs(imgdir, exist_ok=True)
        fig.savefig(os.path.join(imgdir, "weinstein-oos-median.png"),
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
CHART_CONFIG = {'kind': 'weinstein_base', 'hold': 63, 'tickers': ['AAPL', 'MSFT', 'NVDA', 'AVGO', 'GOOGL', 'META', 'AMZN', 'NFLX', 'CRM', 'ORCL', 'ADBE', 'AMD', 'INTC', 'CSCO', 'IBM', 'QCOM', 'TXN', 'AMAT', 'MU', 'ADI', 'LRCX', 'KLAC', 'SNPS', 'CDNS', 'INTU', 'NOW', 'PANW', 'CRWD', 'DIS', 'JPM', 'BAC', 'GS', 'MS', 'WFC', 'C', 'AXP', 'SCHW', 'BLK', 'SPGI', 'CME', 'ICE', 'PGR', 'TRV', 'CB', 'UNH', 'JNJ', 'LLY', 'ABBV', 'MRK', 'PFE', 'AMGN', 'GILD', 'ISRG', 'TMO', 'DHR', 'ABT', 'BMY', 'CVS', 'HD', 'WMT', 'PG', 'PEP', 'COST', 'MCD', 'NKE', 'SBUX', 'LOW', 'TGT', 'TJX', 'BKNG', 'MAR', 'GM', 'F', 'CAT', 'HON', 'GE', 'RTX', 'UNP', 'UPS', 'DE', 'MMM', 'BA', 'LMT', 'XOM', 'CVX', 'COP', 'SLB', 'EOG', 'LIN', 'NEE', 'DUK', 'SO', 'WM', 'CMCSA', 'T', 'VZ', 'MA', 'V', 'PYPL', 'ACN'], 'start': '2009-01-01', 'chart_start': '2010-01-01', 'strategy_label': 'Strategy: Stage 2 base breakout, hold 63d', 'bh_label': 'Buy-and-hold: 100-name universe equal-weight', 'title': 'Weinstein: Stage 2 base entry vs buy-and-hold vs S&P 500'}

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
