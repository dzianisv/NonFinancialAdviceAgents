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


if __name__ == "__main__":
    main()
