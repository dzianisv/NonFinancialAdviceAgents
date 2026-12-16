"""Dip regime gates — does credit / Weinstein market stage / VIX /
tranche sizing improve the proven -20%/-25% dip rule? (Dec 16, 2026)

Base signal (Suite 1 / knife-stack, unchanged): first daily close at or
below -20% / -25% of the trailing 252-trading-day closing high
(crossing), buy at the crossing close. 30-name universe, 5 bps cost,
IS < 2022-01-01 / OOS >= 2022-01-01 (OOS headline), benchmark = same
stock random day same horizon, bootstrap P 10,000 resamples batched by
1,000, stratified by ticker. Horizons 21/42/63/126 trading days.
Verdict: PASS P>=0.95 + OOS median > random + n>=20; FAIL P<=0.50 or
median < random; else INCONCLUSIVE.

Gates split base entries ON vs OFF; each subset scored vs random and
compared vs base. A gate counts as improvement only if the ON subset
PASSes OOS, beats base median OOS, and IS direction agrees (ON median
> OFF median and > random in IS too). Many splits are tested, so some
will look good by chance (multiple testing) — that rule is the guard.

1. Credit state. FRED ICE BofA HY OAS (BAMLH0A0HYM2) CSV was tried
   Dec 16, 2026: reachable but capped at trailing ~3 years
   (2023-12-18..2026-12-15), no IS history, so thresholds cannot be
   IS-defined from it. Proxy used instead, labeled proxy: HYG/LQD
   adjusted-close ratio (HY underperforming IG = spreads widening).
   Level split: ratio <= IS daily 33rd pct = stressed, >= IS 67th pct
   = calm, middle excluded from that split. Direction split: ratio
   21d change < 0 = widening, >= 0 = narrowing. Thresholds from IS
   daily data only, frozen before OOS.
2. Weinstein market stage: SPY weekly close vs 30-week MA, MA slope
   over 4 weeks. Stage 2 = price > MA and MA rising; Stage 4 = price
   < MA and MA falling; other = Stage 1/3. Completed weeks only:
   entry uses the last week ending strictly before the entry date.
3. VIX: level terciles from IS daily data (low/mid/high), and spike
   split VIX > 30 vs <= 30. VIX close on entry date (known at close,
   same convention as crossing close).
4. Tranche sizing, strategy comparison from each -20% crossing
   episode, outcome at +126d / +252d: (i) lump sum at -20%;
   (ii) lump sum at first -25% crossing within 126d, else cash (0%);
   (iii) equal tranches at -20% / first -30% / first -40% crossing
   within 126d, uninvested cash earns 0. Median and worst-decile
   (10th pct) outcome, IS/OOS by episode date. Episodes overlap;
   this compares sizing rules on identical episodes, not independent
   bets.
"""
import json
import os

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
LEVELS = [0.20, 0.25]
HORIZONS = [21, 42, 63, 126]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
N_BOOT = 10000
HERE = os.path.dirname(os.path.abspath(__file__))


def fwd_stats(rets):
    r = pd.Series(rets, dtype=float)
    if len(r) == 0:
        return {"n": 0, "mean_pct": None, "median_pct": None,
                "p10_pct": None, "win_rate_pct": None}
    return {"n": int(len(r)),
            "mean_pct": round(float(r.mean()) * 100, 2),
            "median_pct": round(float(r.median()) * 100, 2),
            "p10_pct": round(float(r.quantile(0.10)) * 100, 2),
            "win_rate_pct": round(float((r > 0).mean()) * 100, 1)}


def bootstrap_p(per_ticker_signal, per_ticker_all, seed=42):
    sig = np.concatenate([np.asarray(v, dtype=float)
                          for v in per_ticker_signal.values() if len(v)])
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_signal.items() if len(v)]
    pools = {t: np.asarray(per_ticker_all[t], dtype=float) for t, _ in counts}
    below, done = 0, 0
    while done < N_BOOT:
        b = min(1000, N_BOOT - done)
        mats = [rng.choice(pools[t], size=(b, n), replace=True)
                for t, n in counts]
        meds = np.median(np.concatenate(mats, axis=1), axis=1)
        below += int((meds < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def verdict(p, med, rnd, n):
    if med is None or rnd is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rnd and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rnd:
        return "FAIL"
    return "INCONCLUSIVE"


def get_close(data, t):
    c = data[(t, "Close")].dropna()
    c.index = pd.to_datetime(c.index).tz_localize(None)
    return c


def main():
    print("Downloading prices...")
    data = yf.download(TICKERS + ["SPY", "HYG", "LQD", "^VIX"], period="12y",
                       interval="1d", auto_adjust=True, progress=False,
                       group_by="ticker")
    spy, hyg, lqd, vix = (get_close(data, t)
                          for t in ["SPY", "HYG", "LQD", "^VIX"])

    # --- gate series ---
    ratio = (hyg / lqd).dropna()
    ratio_is = ratio[ratio.index < SPLIT]
    cred_lo, cred_hi = ratio_is.quantile([1 / 3, 2 / 3])
    ratio_chg21 = ratio / ratio.shift(21) - 1
    vix_is = vix[vix.index < SPLIT]
    vix_lo, vix_hi = vix_is.quantile([1 / 3, 2 / 3])
    print(f"credit proxy IS terciles: {cred_lo:.4f} / {cred_hi:.4f}; "
          f"VIX IS terciles: {vix_lo:.2f} / {vix_hi:.2f}")

    # Weinstein SPY stage from completed weeks
    wk = spy.resample("W-FRI").last().dropna()
    ma30 = wk.rolling(30).mean()
    slope = ma30 - ma30.shift(4)
    stage = pd.Series("other", index=wk.index)
    stage[(wk > ma30) & (slope > 0)] = "stage2"
    stage[(wk < ma30) & (slope < 0)] = "stage4"
    stage[ma30.isna() | slope.isna()] = "unknown"

    def gate_labels(date):
        """Gate subset labels known at entry close; None = excluded."""
        out = {}
        r = ratio.asof(date)
        if pd.isna(r):
            out["credit_level"] = None
        elif r <= cred_lo:
            out["credit_level"] = "stressed"
        elif r >= cred_hi:
            out["credit_level"] = "calm"
        else:
            out["credit_level"] = None  # middle tercile excluded
        chg = ratio_chg21.asof(date)
        out["credit_direction"] = (None if pd.isna(chg) else
                                   "widening" if chg < 0 else "narrowing")
        # last completed week: week-end strictly before entry date
        pos = stage.index.searchsorted(date, side="left") - 1
        out["weinstein_spy"] = stage.iloc[pos] if pos >= 0 else "unknown"
        v = vix.asof(date)
        if pd.isna(v):
            out["vix_level"] = out["vix_spike"] = None
        else:
            out["vix_level"] = ("low" if v <= vix_lo else
                                "high" if v >= vix_hi else "mid")
            out["vix_spike"] = "spike_gt30" if v > 30 else "no_spike"
        return out

    GATES = ["credit_level", "credit_direction", "weinstein_spy",
             "vix_level", "vix_spike"]
    # pooled[gate][subset][level][h][split] = {ticker: [rets]}
    pooled, pooled_all = {}, {h: {"is": {}, "oos": {}} for h in HORIZONS}
    base = {lv: {h: {"is": {}, "oos": {}} for h in HORIZONS}
            for lv in LEVELS}
    tranche_eps = []  # dicts per -20% episode

    for t in TICKERS:
        close = get_close(data, t)
        roll_high = close.rolling(WINDOW, min_periods=WINDOW).max()
        dd = close / roll_high - 1.0
        for h in HORIZONS:
            for b in ("is", "oos"):
                pooled_all[h][b][t] = [
                    float(close.iloc[i + h] / close.iloc[i] - 1) - COST
                    for i in range(len(close) - h)
                    if (close.index[i] < SPLIT) == (b == "is")]
        for lv in LEVELS:
            for i in range(1, len(close)):
                if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                    continue
                if not (dd.iloc[i - 1] > -lv and dd.iloc[i] <= -lv):
                    continue
                date = close.index[i]
                split = "is" if date < SPLIT else "oos"
                labels = gate_labels(date)
                for h in HORIZONS:
                    j = i + h
                    if j >= len(close):
                        continue
                    r = float(close.iloc[j] / close.iloc[i] - 1) - COST
                    base[lv][h][split].setdefault(t, []).append(r)
                    for g in GATES:
                        lab = labels[g]
                        if lab is None:
                            continue
                        (pooled.setdefault(g, {}).setdefault(lab, {})
                         .setdefault(lv, {}).setdefault(h, {})
                         .setdefault(split, {}).setdefault(t, []).append(r))
                if lv == 0.20:
                    tranche_eps.append((t, i, close, dd))

    def score(sig_by_t, h, split):
        sig = [r for rs in sig_by_t.values() for r in rs]
        allr = [r for rs in pooled_all[h][split].values() for r in rs]
        st, at = fwd_stats(sig), fwd_stats(allr)
        p = bootstrap_p(sig_by_t, pooled_all[h][split]) if sig else None
        row = {"signal": st, "random": at, "confidence_P": p}
        if split == "oos":
            row["verdict"] = verdict(p, st["median_pct"], at["median_pct"],
                                     st["n"])
        return row

    results = {"base": {}, "gates": {}}
    for lv in LEVELS:
        results["base"][f"{int(lv*100)}pct"] = {
            f"{h}d_{s}": score(base[lv][h][s], h, s)
            for h in HORIZONS for s in ("is", "oos")}
    for g in GATES:
        results["gates"][g] = {}
        for lab, by_lv in sorted(pooled.get(g, {}).items()):
            results["gates"][g][lab] = {}
            for lv in LEVELS:
                results["gates"][g][lab][f"{int(lv*100)}pct"] = {
                    f"{h}d_{s}": score(by_lv.get(lv, {}).get(h, {}).get(s, {}),
                                       h, s)
                    for h in HORIZONS for s in ("is", "oos")}

    # --- tranche sizing ---
    def first_cross(dd, i, lv, within=126):
        for j in range(i + 1, min(i + within + 1, len(dd))):
            if pd.notna(dd.iloc[j]) and pd.notna(dd.iloc[j - 1]) and \
                    dd.iloc[j - 1] > -lv and dd.iloc[j] <= -lv:
                return j
        return None

    tranche = {}
    for H in (126, 252):
        rows = {"lump20": {"is": [], "oos": []},
                "lump25": {"is": [], "oos": []},
                "tranches": {"is": [], "oos": []}}
        reached = {"m25": 0, "m30": 0, "m40": 0, "eps": 0}
        for t, i, close, dd in tranche_eps:
            if i + H >= len(close):
                continue
            split = "is" if close.index[i] < SPLIT else "oos"
            end = float(close.iloc[i + H])
            def ret(j):
                return end / float(close.iloc[j]) - 1 - COST
            rows["lump20"][split].append(ret(i))
            j25 = first_cross(dd, i, 0.25)
            rows["lump25"][split].append(ret(j25) if j25 else 0.0)
            j30, j40 = first_cross(dd, i, 0.30), first_cross(dd, i, 0.40)
            rows["tranches"][split].append(
                (ret(i) + (ret(j30) if j30 else 0.0)
                 + (ret(j40) if j40 else 0.0)) / 3)
            if H == 126:
                reached["eps"] += 1
                reached["m25"] += j25 is not None
                reached["m30"] += j30 is not None
                reached["m40"] += j40 is not None
        tranche[f"{H}d"] = {k: {s: fwd_stats(v[s]) for s in ("is", "oos")}
                            for k, v in rows.items()}
        if H == 126:
            tranche["reached_within_126d"] = reached

    out = {
        "suite": "dip-regime-gates",
        "question": "Do credit / Weinstein market stage / VIX gates or "
                    "tranche sizing improve the -20%/-25% dip rule?",
        "spec": "Base = Suite 1 crossing close at/below -20%/-25% of "
                "trailing 252d closing high. Gates split entries; "
                "thresholds IS-defined, frozen. Horizons 21/42/63/126d, "
                "5bps, IS<2022/OOS>=2022.",
        "thresholds": {
            "credit_proxy_hyg_lqd_is_terciles": [round(float(cred_lo), 4),
                                                 round(float(cred_hi), 4)],
            "vix_is_terciles": [round(float(vix_lo), 2),
                                round(float(vix_hi), 2)],
            "fred_note": "BAMLH0A0HYM2 CSV reachable Dec 16 2026 but "
                         "capped at trailing ~3y (2023-12-18.."
                         "2026-12-15); no IS history, HYG/LQD proxy used.",
        },
        "caveats": [
            "Multiple testing: 5 gates x subsets x 2 tiers x 4 "
            "horizons; some cells look good by chance. Gate counts only "
            "if OOS PASS + beats base OOS + IS same direction.",
            "Hindsight universe: today's 30 liquid leaders.",
            "Pooled; entries cluster in selloffs, independence < n.",
            "Credit is a price-ratio proxy, not spreads; HYG/LQD "
            "adjusted closes include distributions.",
            "Tranche episodes overlap and cash earns 0 (no T-bill "
            "yield), which penalizes waiting strategies.",
        ],
        "verdict_rule": "PASS P>=0.95 + OOS median>random + n>=20; "
                        "FAIL P<=0.50 or median<random; else INCONCLUSIVE.",
        "results": results,
        "tranche_sizing": tranche,
    }
    path = os.path.join(HERE, "dip-regime-gates-2026-12-16.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path)

    for lv in LEVELS:
        print(f"\n=== -{int(lv*100)}% tier OOS (42/63/126d) ===")
        b = results["base"][f"{int(lv*100)}pct"]
        for h in (42, 63, 126):
            e = b[f"{h}d_oos"]
            print(f"{'BASE':>28} {h:>3}d n={e['signal']['n']:>4} "
                  f"med={e['signal']['median_pct']:>6} "
                  f"rnd={e['random']['median_pct']:>5} "
                  f"P={e['confidence_P']} {e['verdict']}")
        for g in GATES:
            for lab in results["gates"][g]:
                for h in (42, 63, 126):
                    e = results["gates"][g][lab][f"{int(lv*100)}pct"][f"{h}d_oos"]
                    ei = results["gates"][g][lab][f"{int(lv*100)}pct"][f"{h}d_is"]
                    print(f"{g+'='+lab:>28} {h:>3}d n={e['signal']['n']:>4} "
                          f"med={e['signal']['median_pct']} "
                          f"(IS n={ei['signal']['n']} "
                          f"med={ei['signal']['median_pct']}) "
                          f"P={e['confidence_P']} {e['verdict']}")
    print("\n=== tranche sizing ===")
    print(json.dumps(tranche, indent=1))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels, meds = [], []
        for lv in LEVELS:
            labels.append(f"-{int(lv*100)}% base")
            meds.append(results["base"][f"{int(lv*100)}pct"]
                        ["63d_oos"]["signal"]["median_pct"])
            for g in GATES:
                for lab in results["gates"][g]:
                    e = results["gates"][g][lab][f"{int(lv*100)}pct"]["63d_oos"]
                    if e["signal"]["n"] >= 20:
                        labels.append(f"-{int(lv*100)}% {g}={lab}")
                        meds.append(e["signal"]["median_pct"])
        fig, ax = plt.subplots(figsize=(13, 5))
        ax.bar(range(len(labels)), meds)
        ax.set_xticks(range(len(labels)), labels, rotation=45, ha="right")
        ax.set_ylabel("OOS median 63d forward return %")
        ax.set_title("Dip regime gates vs base (OOS 63d, n>=20)")
        fig.savefig(os.path.join(HERE, "report", "img",
                                 "dip-regime-gates-oos-63d.png"),
                    dpi=120, bbox_inches="tight")
        print("chart saved")
    except Exception as e:
        print(f"chart skipped: {e}")


if __name__ == "__main__" and "--chart" not in __import__("sys").argv \
        and "--regime-chart" not in __import__("sys").argv:
    main()


# --- Chart/log/beta-alpha (backtest skill layout, Den Dec 16 2026) ---
# Run: python3 test.py --chart  -> img/chart.webp + prints beta/alpha/CAGR
# Strategy line: equal-weight portfolio of open signal positions (fully
# invested when >=1 position open, cash 0% otherwise), entry at signal
# close, held HOLD trading days, 5bps cost per entry. Buy-and-hold line:
# equal-weight universe, daily rebalanced. S&P 500 line: VOO.
CHART_CONFIG = {'kind': 'dip_credit', 'level': 0.2, 'hold': 126, 'tickers': ['NVDA', 'MSFT', 'AAPL', 'AVGO', 'GOOGL', 'META', 'AMZN', 'NFLX', 'JPM', 'BAC', 'GS', 'UNH', 'JNJ', 'LLY', 'CAT', 'HON', 'GE', 'HD', 'WMT', 'PG', 'PEP', 'XOM', 'CVX', 'LIN', 'NEE', 'AMGN', 'CRM', 'ORCL', 'ADBE', 'COST'], 'start': '2014-01-01', 'chart_start': '2015-01-01', 'strategy_label': 'Strategy: buy -20% dip + credit widening, hold 126d', 'bh_label': 'Buy-and-hold: 30-name universe equal-weight', 'title': 'Dip regime gates: -20% + credit widening vs buy-and-hold vs S&P 500'}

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

def make_regime_chart():
    """Strategy vs VOO vs HYG vs LQD, widening/narrowing regimes shaded.

    Run: python3 test.py --regime-chart -> img/regime-chart.webp (+png)
    Regime: HYG/LQD ratio 21d change < 0 = credit widening (red),
    >= 0 = narrowing (green). Strategy as in make_chart().
    """
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    import yfinance as _yf
    cfg = CHART_CONFIG
    tickers = cfg["tickers"]
    data = _yf.download(tickers + ["VOO", "HYG", "LQD"],
                        start=cfg["start"], interval="1d",
                        auto_adjust=True, progress=False,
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
    def series(t):
        s = data[(t, "Close")].dropna()
        s.index = pd.to_datetime(s.index).tz_localize(None)
        return s
    voo, hyg, lqd = series("VOO"), series("HYG"), series("LQD")
    ratio = (hyg / lqd).dropna()
    ratio_chg = ratio / ratio.shift(21) - 1
    entries = _chart_entries(closes)
    start = pd.Timestamp("2016-01-01")
    index = voo.index[voo.index >= start]
    strat_ret = _equity_from_entries(closes, entries, cfg["hold"], index)
    def curve_of(s):
        r = s.pct_change().reindex(index).fillna(0.0)
        return (1 + r).cumprod()
    curves = [
        ("Strategy: -20% dip + credit widening, hold 126d",
         (1 + strat_ret).cumprod(), "#1f4e9c", 2.2),
        ("S&P 500 (VOO)", curve_of(voo), "black", 1.6),
        ("HYG (high-yield bonds)", curve_of(hyg), "#e67e22", 1.4),
        ("LQD (investment-grade bonds)", curve_of(lqd), "#8e44ad", 1.4),
    ]
    chg = ratio_chg.reindex(index)
    widening = (chg < 0).fillna(False)
    # contiguous regime spans
    spans = []
    run_start, run_val = index[0], bool(widening.iloc[0])
    for d, v in zip(index[1:], widening.iloc[1:]):
        if bool(v) != run_val:
            spans.append((run_start, d, run_val))
            run_start, run_val = d, bool(v)
    spans.append((run_start, index[-1], run_val))
    split = pd.Timestamp("2022-01-01")
    fig, (ax, ax2) = plt.subplots(
        2, 1, figsize=(13, 8), sharex=True,
        gridspec_kw={"height_ratios": [3, 1], "hspace": 0.06})
    for a in (ax, ax2):
        for s, e, w in spans:
            a.axvspan(s, e, color="#e74c3c" if w else "#2ecc71",
                      alpha=0.13, linewidth=0)
        a.axvline(split, color="gray", linestyle="--", linewidth=1)
        a.grid(True, which="both", alpha=0.3)
    for label, curve, color, lw in curves:
        ax.plot(curve.index, curve.values, color=color, linewidth=lw,
                label=f"{label}  CAGR {_cagr(curve):+.1%}")
    ax.set_yscale("log")
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.set_title("Dip + credit-widening strategy vs S&P 500, HYG, LQD"
                 " — regimes shaded")
    ax.text(split, 0.97, " OOS →", va="top", fontsize=9,
            transform=ax.get_xaxis_transform())
    handles, labels = ax.get_legend_handles_labels()
    handles += [Patch(facecolor="#e74c3c", alpha=0.35,
                      label="Credit widening (HYG/LQD 21d < 0)"),
                Patch(facecolor="#2ecc71", alpha=0.35,
                      label="Credit narrowing (HYG/LQD 21d ≥ 0)")]
    ax.legend(handles=handles, loc="upper left", fontsize=9)
    r = ratio.reindex(index)
    ax2.plot(r.index, r.values, color="#555555", linewidth=1.2,
             label="HYG/LQD ratio (left)")
    ax2.set_ylabel("HYG/LQD ratio", fontsize=9)
    ax2b = ax2.twinx()
    ax2b.plot(chg.index, chg.values * 100, color="#c0392b",
              linewidth=1.0, label="21d change % (right)")
    ax2b.axhline(0, color="black", linewidth=0.8)
    ax2b.set_ylabel("21d change %", fontsize=9)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
    fig.tight_layout()
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "img"), exist_ok=True)
    for ext in ("webp", "png"):
        out = os.path.join(here, "img", f"regime-chart.{ext}")
        fig.savefig(out, format=ext, dpi=130)
        print(f"chart: {out}")
    plt.close(fig)
    last = chg.dropna()
    print(f"regime now: {'widening' if last.iloc[-1] < 0 else 'narrowing'}"
          f" HYG/LQD 21d change {last.iloc[-1]:+.2%}"
          f" on {last.index[-1].date()}"
          f" (ratio {float(ratio.asof(last.index[-1])):.4f})")
    for label, curve, _, _ in curves:
        print(f"{label}: CAGR {_cagr(curve):+.2%}"
              f" final ${curve.iloc[-1]:.2f}")

if __name__ == "__main__" and "--regime-chart" in __import__("sys").argv:
    make_regime_chart()
elif __name__ == "__main__" and "--chart" in __import__("sys").argv:
    make_chart()
