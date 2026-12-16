"""Index dips — does buying VOO/QQQ dips work, at which depth? (Dec 16, 2026)

Hypothesis (recorded before run, Den Dec 16): the proven single-stock
rule (buy first close -20%/-25% below trailing 252d closing high,
Suite 1 PASS pooled) may transfer to indexes VOO/QQQ; shallower tiers
(-10/-15%) fire more often, deeper (-30..-50%) may pay more per entry.
Question: which tier, if any, is proven for VOO/QQQ, and how often
does it fire (waiting cost)?

Method (backtest skill, Dec 16, 2026):
- Tiers -10,-15,-20,-25,-30,-35,-40,-45,-50%: first close at/below
  -X% of trailing 252-trading-day closing high (crossing: prior close
  above tier, today at/below), buy at crossing close (Suite 1
  convention), 5 bps cost. Re-arms after price recovers above tier.
- Assets: VOO (2010-09 inception) and QQQ (1999-03) primary. SPY
  (1993-) run as labeled VOO-proxy extension for deep tiers only
  (VOO has no -30% episode in its life; SPY adds 2000-02/2008).
- Horizons 21/42/63/126/252d. Benchmark: same-asset random-day entry,
  same horizon, same period. Bootstrap P: 10,000 resamples batched by
  1,000; P = fraction of random-entry medians below signal median.
- IS < 2022-01-01 / OOS >= 2022-01-01, OOS headline. Purge: IS entries
  whose forward window crosses into OOS dropped from IS stats.
- Verdict: PASS P>=0.95 + OOS median > random + OOS n>=20; FAIL
  P<=0.50 or OOS median < random; else INCONCLUSIVE. n<20 never PASS.
- Trial count N = 9 tiers x 3 primary series (VOO, QQQ, Mag-7 pooled)
  x 5 horizons = 135 primary cells (+315 per-ticker Mag-7 descriptive
  cells, +45 SPY-extension sensitivity cells). Tiers/horizons
  correlated, effective N smaller; any single PASS among 135 is not
  proof (deflation note in readme).
- Mag-7 pooled: AAPL MSFT GOOGL AMZN NVDA META TSLA entries pooled,
  random pool = all ticker-days pooled; per-ticker tables beside.
  Hindsight universe: today's Mag-7, survivors, returns flattered.
- Credit split: HYG/LQD adjusted-close ratio 21d change < 0 =
  widening (proxy, as dip-regime-gates). Applied where n>=20.
- Recovery: trading days from entry to first close >= entry (breakeven)
  and >= entry*1.10; median, % within 252d, censored count.
- Strategy level: $1 lump waiting in cash (0%) for first -15% / -20%
  VOO crossing then buy-and-hold, vs VOO buy-and-hold, vs monthly DCA
  of same $1 over first 5 years then hold. CAGR + max drawdown.
- Data: yfinance adjusted close (dividends reinvested), pulled at run.
"""
import json
import os

import numpy as np
import pandas as pd
import yfinance as yf

TIERS = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]
HORIZONS = [21, 42, 63, 126, 252]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
WINDOW = 252
N_BOOT = 10000
HERE = os.path.dirname(os.path.abspath(__file__))


def load(ticker):
    df = yf.download(ticker, period="max", auto_adjust=True,
                     progress=False)
    s = df["Close"]
    if isinstance(s, pd.DataFrame):
        s = s.iloc[:, 0]
    return s.dropna()


def crossings(close, tier):
    """Indices i where drawdown from trailing 252d closing high first
    reaches -tier (prior day above, today at/below)."""
    high = close.rolling(WINDOW, min_periods=WINDOW).max()
    dd = close / high - 1.0
    below = dd <= -tier
    cross = below & ~below.shift(1, fill_value=False)
    return list(np.where(cross.fillna(False).values)[0]), dd


def fwd(close, idx, h):
    v = close.values
    return [v[i + h] / v[i] - 1.0 - COST for i in idx
            if i + h < len(v)]


def random_pool(close, h, period):
    v = close.values
    dates = close.index
    out = []
    for i in range(WINDOW, len(v) - h):
        if period == "OOS" and dates[i] < SPLIT:
            continue
        if period == "IS" and dates[i + h] >= SPLIT:
            continue
        out.append(v[i + h] / v[i] - 1.0 - COST)
    return np.array(out)


def bootstrap_p(sig, pool, seed=42):
    if len(sig) < 2 or len(pool) < 10:
        return None
    rng = np.random.default_rng(seed)
    sig_med = np.median(sig)
    below = 0
    for _ in range(N_BOOT // 1000):
        draws = rng.choice(pool, size=(1000, len(sig)), replace=True)
        below += int((np.median(draws, axis=1) < sig_med).sum())
    return round(below / N_BOOT, 4)


def verdict(n, med, rand_med, p):
    if n == 0 or med is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rand_med and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rand_med:
        return "FAIL"
    return "INCONCLUSIVE"


def cell(close, idx, h, period, pools):
    dates = close.index
    if period == "OOS":
        sel = [i for i in idx if dates[i] >= SPLIT]
    elif period == "IS":
        sel = [i for i in idx if dates[i] < SPLIT
               and i + h < len(close) and dates[i + h] < SPLIT]
    else:  # FULL
        sel = list(idx)
    rets = fwd(close, sel, h)
    pool = pools[(h, period)]
    rand_med = float(np.median(pool)) if len(pool) else None
    med = float(np.median(rets)) if rets else None
    p = bootstrap_p(rets, pool)
    return {"n": len(rets),
            "median_pct": None if med is None else round(med * 100, 2),
            "random_median_pct": None if rand_med is None
            else round(rand_med * 100, 2),
            "win_rate_pct": None if not rets else
            round(float((np.array(rets) > 0).mean()) * 100, 1),
            "P": p,
            "verdict": verdict(len(rets), med, rand_med, p)}


def recovery(close, idx):
    v = close.values
    out = {}
    for label, mult in [("breakeven", 1.0), ("plus10", 1.10)]:
        days, censored = [], 0
        for i in idx:
            hit = np.where(v[i + 1:] >= v[i] * mult)[0]
            if len(hit):
                days.append(int(hit[0]) + 1)
            else:
                censored += 1
        out[label] = {
            "n": len(idx), "censored": censored,
            "median_days": None if not days else int(np.median(days)),
            "pct_within_252d": None if not idx else
            round(100 * sum(d <= 252 for d in days) / len(idx), 1)}
    return out


def strategy_wait(close, tier):
    """$1 in cash (0%) until first -tier crossing, then buy-and-hold.
    Returns daily equity series aligned to close index."""
    idx, _ = crossings(close, tier)
    eq = pd.Series(1.0, index=close.index)
    if not idx:
        return eq, None
    i = idx[0]
    eq.iloc[i:] = close.values[i:] / close.values[i] * (1 - COST)
    return eq, close.index[i]


def strategy_dca(close, years=5):
    """$1 spread as equal monthly buys over first `years`, then hold."""
    monthly = close.resample("M").last().dropna()
    buys = monthly.iloc[:years * 12]
    shares = float((1.0 / len(buys) / buys).sum())
    eq = close * shares
    # before fully invested, uninvested cash counts at par (approx:
    # scale so day-1 equity = 1)
    invested_frac = pd.Series(0.0, index=close.index)
    for k, d in enumerate(buys.index):
        invested_frac.loc[d:] = (k + 1) / len(buys)
    cash = 1.0 - invested_frac
    return eq + cash, buys.index[-1]


def cagr_dd(eq):
    eq = eq.dropna()
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1
    dd = (eq / eq.cummax() - 1).min()
    return round(float(cagr) * 100, 2), round(float(dd) * 100, 1)


def beta_alpha(strat_eq, bench_close, start=None):
    r_s = strat_eq.pct_change().dropna()
    r_b = bench_close.pct_change().dropna()
    df = pd.concat([r_s, r_b], axis=1, join="inner").dropna()
    if start is not None:
        df = df[df.index >= start]
    if len(df) < 60:
        return None, None
    beta = float(np.cov(df.iloc[:, 0], df.iloc[:, 1])[0, 1]
                 / np.var(df.iloc[:, 1]))
    alpha = float((df.iloc[:, 0].mean()
                   - beta * df.iloc[:, 1].mean()) * 252)
    return round(beta, 2), round(alpha * 100, 2)


MAG7 = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"]


def main():
    data = {t: load(t) for t in ["VOO", "QQQ", "SPY", "HYG", "LQD"]
            + MAG7}
    for t, s in data.items():
        print(f"{t}: {s.index[0].date()}..{s.index[-1].date()} "
              f"n={len(s)} last={s.iloc[-1]:.2f}")
    ratio = (data["HYG"] / data["LQD"]).dropna()
    ratio_chg21 = ratio.pct_change(21)
    print(f"HYG/LQD 21d change last: {ratio_chg21.iloc[-1]*100:.2f}% "
          f"on {ratio_chg21.index[-1].date()}")

    results = {"assets": {}, "credit_split": {}, "recovery": {},
               "counts_by_decade": {}, "episodes": {}, "strategy": {},
               "current_levels": {}}

    # Current levels vs trailing 252d closing high (last close)
    print("\n=== current levels ===")
    for asset in ["VOO", "QQQ"] + MAG7:
        close = data[asset]
        high = close.rolling(WINDOW, min_periods=WINDOW).max().iloc[-1]
        last = close.iloc[-1]
        lvl = {"date": str(close.index[-1].date()),
               "close": round(float(last), 2),
               "high_252d": round(float(high), 2),
               "dd_pct": round(float(last / high - 1) * 100, 2),
               "price_at_-15pct": round(float(high * 0.85), 2),
               "price_at_-20pct": round(float(high * 0.80), 2),
               "price_at_-25pct": round(float(high * 0.75), 2)}
        results["current_levels"][asset] = lvl
        print(asset, lvl)

    for asset in ["VOO", "QQQ", "SPY"] + MAG7:
        close = data[asset]
        pools = {(h, p): random_pool(close, h, p)
                 for h in HORIZONS for p in ["IS", "OOS", "FULL"]}
        results["assets"][asset] = {}
        results["counts_by_decade"][asset] = {}
        results["episodes"][asset] = {}
        results["recovery"][asset] = {}
        print(f"\n=== {asset} ===")
        for tier in TIERS:
            idx, _ = crossings(close, tier)
            dates = [close.index[i] for i in idx]
            decades = {}
            for d in dates:
                k = f"{d.year // 10 * 10}s"
                decades[k] = decades.get(k, 0) + 1
            results["counts_by_decade"][asset][f"-{int(tier*100)}%"] = \
                decades
            results["episodes"][asset][f"-{int(tier*100)}%"] = \
                [str(d.date()) for d in dates]
            results["recovery"][asset][f"-{int(tier*100)}%"] = \
                recovery(close, idx)
            tier_res = {}
            for period in ["OOS", "IS", "FULL"]:
                tier_res[period] = {f"{h}d": cell(close, idx, h, period,
                                                  pools)
                                    for h in HORIZONS}
            results["assets"][asset][f"-{int(tier*100)}%"] = tier_res
            oos = tier_res["OOS"]
            print(f"-{int(tier*100)}% entries={len(idx)} "
                  f"decades={decades}")
            for h in HORIZONS:
                c = oos[f"{h}d"]
                f = tier_res["FULL"][f"{h}d"]
                print(f"  {h:3d}d OOS n={c['n']} med={c['median_pct']} "
                      f"rand={c['random_median_pct']} P={c['P']} "
                      f"{c['verdict']} | FULL n={f['n']} "
                      f"med={f['median_pct']} rand={f['random_median_pct']}"
                      f" P={f['P']} {f['verdict']}")

    # Mag-7 pooled: entries pooled across 7 names; random pool = all
    # ticker-days pooled. Entries cluster in crashes (caveat).
    print("\n=== MAG7 pooled ===")
    results["assets"]["MAG7"] = {}
    results["counts_by_decade"]["MAG7"] = {}
    results["recovery"]["MAG7"] = {}
    pooled_pools = {}
    for h in HORIZONS:
        for p in ["IS", "OOS", "FULL"]:
            pooled_pools[(h, p)] = np.concatenate(
                [random_pool(data[t], h, p) for t in MAG7])
    for tier in TIERS:
        per_ticker_idx = {t: crossings(data[t], tier)[0] for t in MAG7}
        decades = {}
        for t in MAG7:
            for i in per_ticker_idx[t]:
                k = f"{data[t].index[i].year // 10 * 10}s"
                decades[k] = decades.get(k, 0) + 1
        results["counts_by_decade"]["MAG7"][f"-{int(tier*100)}%"] = \
            decades
        # recovery pooled
        rec = {"breakeven": [], "plus10": []}
        cens = {"breakeven": 0, "plus10": 0}
        total = 0
        for t in MAG7:
            v = data[t].values
            for i in per_ticker_idx[t]:
                total += 1
                for label, mult in [("breakeven", 1.0),
                                    ("plus10", 1.10)]:
                    hit = np.where(v[i + 1:] >= v[i] * mult)[0]
                    if len(hit):
                        rec[label].append(int(hit[0]) + 1)
                    else:
                        cens[label] += 1
        results["recovery"]["MAG7"][f"-{int(tier*100)}%"] = {
            label: {"n": total, "censored": cens[label],
                    "median_days": None if not rec[label] else
                    int(np.median(rec[label])),
                    "pct_within_252d": round(
                        100 * sum(d <= 252 for d in rec[label]) / total,
                        1) if total else None}
            for label in rec}
        tier_res = {}
        for period in ["OOS", "IS", "FULL"]:
            tier_res[period] = {}
            for h in HORIZONS:
                rets = []
                for t in MAG7:
                    close = data[t]
                    if period == "OOS":
                        sel = [i for i in per_ticker_idx[t]
                               if close.index[i] >= SPLIT]
                    elif period == "IS":
                        sel = [i for i in per_ticker_idx[t]
                               if close.index[i] < SPLIT
                               and i + h < len(close)
                               and close.index[i + h] < SPLIT]
                    else:
                        sel = per_ticker_idx[t]
                    rets += fwd(close, sel, h)
                pool = pooled_pools[(h, period)]
                rand_med = float(np.median(pool))
                med = float(np.median(rets)) if rets else None
                p = bootstrap_p(rets, pool)
                tier_res[period][f"{h}d"] = {
                    "n": len(rets),
                    "median_pct": None if med is None
                    else round(med * 100, 2),
                    "random_median_pct": round(rand_med * 100, 2),
                    "win_rate_pct": None if not rets else round(
                        float((np.array(rets) > 0).mean()) * 100, 1),
                    "P": p, "verdict": verdict(len(rets), med,
                                               rand_med, p)}
        results["assets"]["MAG7"][f"-{int(tier*100)}%"] = tier_res
        print(f"-{int(tier*100)}% entries={total} decades={decades}")
        for h in HORIZONS:
            c = tier_res["OOS"][f"{h}d"]
            f = tier_res["FULL"][f"{h}d"]
            print(f"  {h:3d}d OOS n={c['n']} med={c['median_pct']} "
                  f"rand={c['random_median_pct']} P={c['P']} "
                  f"{c['verdict']} | FULL n={f['n']} "
                  f"med={f['median_pct']} rand={f['random_median_pct']} "
                  f"P={f['P']} {f['verdict']}")

    # Credit-widening split where n>=20 (full sample; OOS n too small,
    # reported as such)
    print("\n=== credit split (HYG/LQD 21d<0 = widening) ===")
    for asset in ["VOO", "QQQ", "MAG7"]:
        tickers = MAG7 if asset == "MAG7" else [asset]
        results["credit_split"][asset] = {}
        for tier in TIERS:
            tagged = []  # (ticker, idx, widening)
            for t in tickers:
                close = data[t]
                idx, _ = crossings(close, tier)
                for i in idx:
                    chg = ratio_chg21.asof(close.index[i])
                    if pd.notna(chg):
                        tagged.append((t, i, chg < 0))
            if len(tagged) < 20:
                continue
            entry = {}
            for label, sel in [("widening",
                                [(t, i) for t, i, w in tagged if w]),
                               ("narrowing",
                                [(t, i) for t, i, w in tagged
                                 if not w])]:
                entry[label] = {}
                for h in [63, 126, 252]:
                    rets = []
                    for t in tickers:
                        rets += fwd(data[t],
                                    [i for tt, i in sel if tt == t], h)
                    entry[label][f"{h}d"] = {
                        "n": len(rets),
                        "median_pct": None if not rets else
                        round(float(np.median(rets)) * 100, 2)}
            results["credit_split"][asset][f"-{int(tier*100)}%"] = entry
            print(asset, f"-{int(tier*100)}%", entry)

    # Strategy level: waiting cost on VOO
    print("\n=== strategy: waiting for dip vs buy-and-hold (VOO) ===")
    voo = data["VOO"]
    bh = voo / voo.iloc[0]
    series = {"VOO buy-and-hold": bh,
              "QQQ buy-and-hold": data["QQQ"] / data["QQQ"].iloc[0]}
    for tier in [0.15, 0.20]:
        eq, when = strategy_wait(voo, tier)
        series[f"wait -{int(tier*100)}% then hold (VOO)"] = eq
        c, d = cagr_dd(eq)
        b_full = beta_alpha(eq, voo)
        b_oos = beta_alpha(eq, voo, start=SPLIT)
        results["strategy"][f"wait_-{int(tier*100)}"] = {
            "first_entry": None if when is None else str(when.date()),
            "cagr_pct": c, "max_dd_pct": d,
            "beta_full": b_full[0], "alpha_full_pct": b_full[1],
            "beta_oos": b_oos[0], "alpha_oos_pct": b_oos[1]}
        print(f"wait -{int(tier*100)}%: entry {when} CAGR {c}% "
              f"maxDD {d}% beta/alpha full {b_full} OOS {b_oos}")
    dca, _ = strategy_dca(voo)
    series["VOO monthly DCA 5y then hold"] = dca / dca.iloc[0]
    for name, s in [("VOO buy-and-hold", bh),
                    ("QQQ buy-and-hold", series["QQQ buy-and-hold"]),
                    ("VOO DCA 5y", series["VOO monthly DCA 5y then hold"])]:
        c, d = cagr_dd(s)
        results["strategy"][name] = {"cagr_pct": c, "max_dd_pct": d,
                                     "window": f"{s.index[0].date()}.."
                                               f"{s.index[-1].date()}"}
        print(f"{name}: CAGR {c}% maxDD {d}% "
              f"({s.index[0].date()}..{s.index[-1].date()})")

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    make_chart(series, results, data)
    print("\nwrote results.json + img/chart.webp")


def shade_regimes(ax, ratio_chg21):
    """Red background = credit widening (HYG/LQD 21d change < 0),
    green = narrowing. Same style as dip-regime-gates regime chart."""
    sign = (ratio_chg21 < 0)
    dates = ratio_chg21.index
    start = dates[0]
    cur = bool(sign.iloc[0])
    for d, v in zip(dates[1:], sign.iloc[1:]):
        if bool(v) != cur:
            ax.axvspan(start, d, color="red" if cur else "green",
                       alpha=0.07, linewidth=0)
            start, cur = d, bool(v)
    ax.axvspan(start, dates[-1], color="red" if cur else "green",
               alpha=0.07, linewidth=0)


def make_chart(series, results, data):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    voo = data["VOO"]
    ratio = (data["HYG"] / data["LQD"]).dropna()
    ratio_chg21 = ratio.pct_change(21).dropna()
    fig, (ax, ax2) = plt.subplots(
        2, 1, figsize=(12, 7.5), sharex=True,
        gridspec_kw={"height_ratios": [3, 1], "hspace": 0.08})
    shade_regimes(ax, ratio_chg21)
    shade_regimes(ax2, ratio_chg21)
    styles = {"VOO buy-and-hold": ("black", 2.2),
              "QQQ buy-and-hold": ("purple", 1.6),
              "wait -15% then hold (VOO)": ("tab:blue", 1.8),
              "wait -20% then hold (VOO)": ("tab:red", 1.8),
              "VOO monthly DCA 5y then hold": ("tab:green", 1.4)}
    for name, s in series.items():
        s = s.dropna()
        cagr, _ = cagr_dd(s)
        color, lw = styles.get(name, (None, 1.5))
        ax.plot(s.index, s.values, label=f"{name} (CAGR {cagr}%)",
                color=color, linewidth=lw)
    for t, color in [("HYG", "orange"), ("LQD", "brown")]:
        s = data[t].reindex(voo.index).dropna()
        s = s / s.iloc[0]
        cagr, _ = cagr_dd(s)
        ax.plot(s.index, s.values, label=f"{t} buy-and-hold "
                f"(CAGR {cagr}%)", color=color, linewidth=1.0,
                alpha=0.8)
    # dip entry markers per tier on the wait-strategy lines
    for tier, name, marker in [(0.15, "wait -15% then hold (VOO)", "^"),
                               (0.20, "wait -20% then hold (VOO)", "v")]:
        idx, _ = crossings(voo, tier)
        eq = series[name]
        xs = [voo.index[i] for i in idx]
        ys = [eq.iloc[i] for i in idx]
        ax.scatter(xs, ys, marker=marker, s=55, zorder=5,
                   color=styles[name][0], edgecolors="white",
                   label=f"VOO -{int(tier*100)}% entries (n={len(idx)})")
    ax.axvline(SPLIT, color="gray", linestyle="--", linewidth=1)
    ax.text(SPLIT, ax.get_ylim()[1], " OOS 2022+", color="gray",
            va="top", fontsize=9)
    w20 = results["strategy"]["wait_-20"]
    ax.annotate(
        f"wait -20% vs S&P 500 (VOO), rf=0: beta {w20['beta_full']} "
        f"full / {w20['beta_oos']} OOS, alpha {w20['alpha_full_pct']}% "
        f"full / {w20['alpha_oos_pct']}% OOS (annualized)",
        xy=(0.01, 0.02), xycoords="axes fraction", fontsize=9,
        bbox=dict(boxstyle="round", fc="white", alpha=0.85))
    ax.set_yscale("log")
    ax.set_ylabel("growth of $1 (log)")
    ax.set_title("Index dips: wait-for-dip vs buy-and-hold vs S&P 500 "
                 "— credit regimes shaded")
    handles, labels = ax.get_legend_handles_labels()
    handles += [Patch(facecolor="red", alpha=0.15,
                      label="credit widening"),
                Patch(facecolor="green", alpha=0.15,
                      label="credit narrowing")]
    ax.legend(handles=handles, loc="upper left", fontsize=8.5)
    ax.grid(True, which="both", alpha=0.25)
    # bottom panel: HYG/LQD ratio + 21d change
    ax2.plot(ratio.index, ratio.values, color="darkslategray",
             linewidth=1.2, label="HYG/LQD ratio")
    ax2.set_ylabel("HYG/LQD")
    ax2b = ax2.twinx()
    ax2b.plot(ratio_chg21.index, ratio_chg21.values * 100,
              color="tab:orange", linewidth=0.9,
              label="21d change %")
    ax2b.axhline(0, color="black", linewidth=0.8)
    ax2b.set_ylabel("21d change %")
    ax2.axvline(SPLIT, color="gray", linestyle="--", linewidth=1)
    ax2.grid(True, alpha=0.25)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.5)
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=150)
    fig.savefig(os.path.join(HERE, "img", "chart.png"), dpi=150)


if __name__ == "__main__":
    main()
