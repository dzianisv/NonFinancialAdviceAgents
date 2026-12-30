"""Staged single-name entry — exact variant test (H-106, declared 2026-12-19
BEFORE running; no parameter was tuned on any part of this data).

Question (Den, 2026-12-19 stocks chat): what rule prevents putting a large
single-name position on in one shot, and does staging the entry help?
Muse proposed two UNTESTED parts: (a) a shock cap (size so a -50% fall costs
<=2% of net worth, i.e. max ~4% of assets in one name) and (b) staged entry.
Part (a) is arithmetic / a sizing choice, NOT a return claim — it is not
tested here and no result below proves or disproves it. This suite tests
part (b) exactly as proposed, nothing else.

EXACT VARIANT UNDER TEST (parameters from the proposal, frozen pre-run):
  Intended position = 1.0 normalized unit in one name.
  Tranche 1: 1/3 at day 0 close.
  Tranche 2: 1/3 at first close <= -15% vs day-0 close within the next
             30 trading days, else at the day-30 close.
  Tranche 3: 1/3 at first close <= -30% vs day-0 close within the next
             60 trading days, else at the day-60 close.
  Tranches 2 and 3 may fill the same day (a -30% close crosses -15% too).
  Idle cash earns BIL (1-3m T-bill ETF) total return until deployed.

TWO QUESTIONS, REPORTED SEPARATELY, NEVER BLENDED:
  Q1 RETURN: does staging beat lump / random-day entry on terminal value?
     A staging rule can FAIL Q1 and still be bought deliberately as
     insurance — that is Q2, a different claim with a different price.
  Q2 INSURANCE: does staging cut P(underwater at 12m), worst-decile
     terminal, and sleeve max drawdown vs lump, and at what median cost?

NEIGHBORS (checked in hypotheses.md first; none of them proves this variant):
  H-027 lump-vs-split: VOO only, time splits — index, not single name,
        no price triggers.
  H-031 drop-deployment: staging INTO an existing -20% dip episode
        (Mag-7), not staging a fresh entry from an arbitrary start.
  H-046 portfolio-rules: 10% position ceiling FAIL return+risk-adj,
        tail insurance only — sizing, not entry staging.
  H-086 split/ladder underwater: FAIL — splits dilute depth, keep most
        of the underwater probability (index/lump context).
  H-008 dip tranches vs lump at -20%: FAIL median, better worst decile.
  H-105 panic playbook: thirds at -20/-30/-40 FROM TRAILING HIGH after a
        dip trigger — different anchor (high, not entry price) and
        different start condition (already -20%), descriptive census.

DESIGN (frozen pre-run):
  Universe: Pool30, the dip-regime-gates 30-name pool (today's large caps;
        HINDSIGHT universe — survivorship flatters every arm's level,
        though arms share the same names/starts so paired diffs are
        less flattered than levels). Plus VOO (S&P 500) and BIL.
  Data: yfinance adjusted close (dividends reinvested), 2010-01-01..latest,
        cached to prices.csv.gz beside this file on first run; reruns use
        the cache (delete it to refresh). Calendar = VOO trading days.
  Entries: first trading day of every month, per name, $1 intended.
        Decision is unconditional (no signal from the entry bar), fill at
        that day's close — same convention as the dip suites.
        Entry kept only if the name has a price at day 0 and the full
        horizon window exists in the data.
  Arms (same name, same start, paired):
        (1) lump      1.0 at day 0.
        (2) staged    exact variant above, idle cash in BIL.
        (3) split3    time-only control: 1/3 at day 0 / 21 / 42, idle BIL.
        (4) voo       1.0 in VOO at day 0 (S&P 500 benchmark).
        (5) random    same-name lump on a random day (benchmark pool:
                      every trading day in the era with full horizon;
                      used via stratified-by-ticker bootstrap).
  Costs: 5 bps per stock leg, netted from the amount deployed. BIL legs
        costless (stated simplification; idle-cash yield is small either
        way). 2x-cost (10 bps) sensitivity reported for lump/staged.
  Horizons: 252d (headline) and 756d. Terminal = sleeve value at day H
        per 1.0 intended (stock + any residual cash; by day 60 staged is
        fully deployed, so terminal is all stock).
  Split: IS starts < 2022-01-01, OOS starts >= 2022-01-01, OOS headline.
        Purge: IS entries whose horizon window crosses 2022-01-01 are
        dropped from IS stats (purge = horizon). Nothing was fit on IS,
        so no embargo applies. OOS sub-period table by start year.
  Metrics per arm/era/horizon: n, median/mean terminal, p10 terminal,
        P(terminal < 1) [at 252d: P underwater at 12m], median sleeve
        max drawdown over the path. Paired: share staged>lump, paired
        bootstrap P(median(staged-lump) > 0), same staged vs split3.
        Entries overlap (monthly starts, 252/756d windows, same months
        across 30 names) — effective independent n is far below entry
        count and bootstrap P is an upper bound on confidence.
  Verdict (house rules, Q1 return claim, staged vs random-day benchmark,
        headline 252d OOS): PASS if bootstrap P >= 0.95 AND OOS median
        staged > random median AND n >= 20; FAIL if P <= 0.50 OR median
        staged < random median; else INCONCLUSIVE. Q2 insurance is
        reported descriptively (underwater/p10/maxDD deltas + median
        cost); it does not upgrade a Q1 FAIL.
  Beta/alpha vs VOO: single descriptive cohort, equal-weight Pool30,
        start first trading day of 2016-01, $1 total, daily sleeve
        returns, rf = 0. Full period and OOS (>=2022) — context only,
        one draw, not the verdict. Chart: cohort equity (staged vs lump
        buy-and-hold vs VOO, IS/OOS boundary, CAGR + beta/alpha in
        legend/annotation) and median sleeve path across OOS starts.
  Trials: N=1 strategy variant, parameters from the proposal, no search.
        Arms 1/3/4/5 are controls/benchmarks, not screened variants.
        2 horizons x 2 eras reported in full, headline pre-declared 252d
        OOS. Selection bias: universe is hindsight Pool30 (above); the
        variant itself was not picked as best-of-N.
"""
import json
import os

import numpy as np
import pandas as pd

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
HORIZONS = [252, 756]
N_BOOT = 10000
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "prices.csv.gz")


def load_prices():
    if os.path.exists(CACHE):
        px = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        print(f"prices from cache {CACHE}: {px.shape}, "
              f"{px.index.min().date()}..{px.index.max().date()}")
        return px
    import yfinance as yf
    print("downloading prices (yfinance, adjusted close)...")
    data = yf.download(TICKERS + ["VOO", "BIL"], start="2010-01-01",
                       interval="1d", auto_adjust=True, progress=False,
                       group_by="ticker")
    cols = {}
    for t in TICKERS + ["VOO", "BIL"]:
        c = data[(t, "Close")].dropna()
        c.index = pd.to_datetime(c.index).tz_localize(None)
        cols[t] = c
    px = pd.DataFrame(cols).sort_index()
    px = px[px["VOO"].notna()]  # calendar = VOO trading days
    px.to_csv(CACHE, compression="gzip")
    print(f"cached {CACHE}: {px.shape}, "
          f"{px.index.min().date()}..{px.index.max().date()}")
    return px


def sleeve_path(price, bil, i0, horizon, fills, cost=COST):
    """fills: list of (offset, fraction_of_intended). Idle cash in BIL from
    day 0 until its fill day. Returns daily sleeve value, offsets 0..horizon."""
    p = price[i0:i0 + horizon + 1]
    b = bil[i0:i0 + horizon + 1] / bil[i0]
    shares = np.zeros(horizon + 1)
    cash_frac = np.ones(horizon + 1)  # fraction of intended still in BIL
    for off, frac in fills:
        amt = frac * b[off] * (1 - cost)
        shares[off:] += amt / p[off]
        cash_frac[off:] -= frac
    return shares * p + cash_frac * b


def staged_fills(price, i0):
    p0 = price[i0]
    fills = [(0, 1 / 3)]
    for drop, deadline in [(0.15, 30), (0.30, 60)]:
        seg = price[i0 + 1:i0 + deadline + 1]
        hit = np.nonzero(seg <= (1 - drop) * p0)[0]
        off = int(hit[0]) + 1 if len(hit) else deadline
        fills.append((off, 1 / 3))
    return fills


def arm_stats(term, maxdd):
    term = np.asarray(term, dtype=float)
    return {
        "n": int(len(term)),
        "median": round(float(np.median(term)), 4),
        "mean": round(float(np.mean(term)), 4),
        "p10": round(float(np.quantile(term, 0.10)), 4),
        "p_underwater": round(float(np.mean(term < 1.0)), 4),
        "median_maxdd": round(float(np.median(maxdd)), 4),
        "p10_maxdd": round(float(np.quantile(maxdd, 0.10)), 4),
    }


def paired_bootstrap_p(diff, seed=42):
    """P(median of resampled paired differences > 0)."""
    diff = np.asarray(diff, dtype=float)
    rng = np.random.default_rng(seed)
    above, done = 0, 0
    while done < N_BOOT:
        b = min(1000, N_BOOT - done)
        idx = rng.integers(0, len(diff), size=(b, len(diff)))
        above += int((np.median(diff[idx], axis=1) > 0).sum())
        done += b
    return round(above / N_BOOT, 4)


def random_benchmark_p(staged_by_ticker, pools_by_ticker, seed=7):
    """Stratified bootstrap: P(random-day median < staged median), same
    per-ticker counts as the staged entries (dip-regime-gates convention)."""
    sig = np.concatenate([np.asarray(v) for v in staged_by_ticker.values()
                          if len(v)])
    sig_med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in staged_by_ticker.items() if len(v)]
    rng = np.random.default_rng(seed)
    below, done = 0, 0
    while done < N_BOOT:
        b = min(1000, N_BOOT - done)
        mats = [rng.choice(pools_by_ticker[t], size=(b, n), replace=True)
                for t, n in counts]
        meds = np.median(np.concatenate(mats, axis=1), axis=1)
        below += int((meds < sig_med).sum())
        done += b
    return round(below / N_BOOT, 4)


def verdict(p, med, bench_med, n):
    if p is not None and p >= 0.95 and med > bench_med and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < bench_med:
        return "FAIL"
    return "INCONCLUSIVE"


def main():
    px = load_prices()
    dates = px.index
    bil = px["BIL"].to_numpy(dtype=float)
    voo = px["VOO"].to_numpy(dtype=float)
    price = {t: px[t].to_numpy(dtype=float) for t in TICKERS}
    ndays = len(dates)

    # monthly starts: first trading day of each month
    starts = []
    seen = set()
    for i, d in enumerate(dates):
        key = (d.year, d.month)
        if key not in seen:
            seen.add(key)
            starts.append(i)

    results = {"design": {
        "variant": "1/3 day0, 1/3 first close<=-15% in 30td else day30, "
                   "1/3 first close<=-30% in 60td else day60, idle in BIL",
        "universe": "Pool30 (dip-regime-gates), hindsight",
        "data": f"yfinance adj close {dates.min().date()}..{dates.max().date()}",
        "cost_bps_per_leg": 5, "horizons_td": HORIZONS,
        "split": "IS start<2022-01-01 (purged), OOS start>=2022-01-01",
        "trials_N": 1,
    }, "horizons": {}}
    entries_out = {}
    median_paths = {}  # (horizon, era, arm) -> median path array (for chart)

    for horizon in HORIZONS:
        entries = []  # dicts
        paths = {}    # (era, arm) -> list of path arrays
        for i0 in starts:
            if i0 + horizon >= ndays:
                continue
            d0 = dates[i0]
            era = "OOS" if d0 >= SPLIT else "IS"
            if era == "IS" and dates[i0 + horizon] >= SPLIT:
                continue  # purge: IS window crossing into OOS
            voo_path = sleeve_path(voo, bil, i0, horizon, [(0, 1.0)])
            for t in TICKERS:
                p = price[t]
                if not np.isfinite(p[i0]):
                    continue
                window = p[i0:i0 + horizon + 1]
                if not np.all(np.isfinite(window)):
                    continue
                fills_staged = staged_fills(p, i0)
                arm_paths = {
                    "lump": sleeve_path(p, bil, i0, horizon, [(0, 1.0)]),
                    "staged": sleeve_path(p, bil, i0, horizon, fills_staged),
                    "split3": sleeve_path(p, bil, i0, horizon,
                                          [(0, 1 / 3), (21, 1 / 3), (42, 1 / 3)]),
                    "voo": voo_path,
                }
                e = {"ticker": t, "start": str(d0.date()), "era": era,
                     "fill2_offset": fills_staged[1][0],
                     "fill3_offset": fills_staged[2][0]}
                for arm, path in arm_paths.items():
                    e[arm] = round(float(path[-1]), 6)
                    e[arm + "_maxdd"] = round(
                        float(np.min(path / np.maximum.accumulate(path) - 1)), 6)
                    paths.setdefault((era, arm), []).append(path)
                # 2x cost sensitivity, terminal only
                e["lump_2x"] = round(float(sleeve_path(
                    p, bil, i0, horizon, [(0, 1.0)], cost=2 * COST)[-1]), 6)
                e["staged_2x"] = round(float(sleeve_path(
                    p, bil, i0, horizon, fills_staged, cost=2 * COST)[-1]), 6)
                entries.append(e)
        entries_out[str(horizon)] = entries
        for (era, arm), lst in paths.items():
            median_paths[(horizon, era, arm)] = np.median(
                np.array(lst), axis=0)

        # random-day pools per ticker per era (lump terminal, every day)
        pools = {"IS": {}, "OOS": {}}
        for t in TICKERS:
            p = price[t]
            term_all = (1 - COST) * p[horizon:] / p[:-horizon]
            start_dates = dates[:-horizon]
            for era in ["IS", "OOS"]:
                if era == "OOS":
                    m = start_dates >= SPLIT
                else:
                    m = (start_dates < SPLIT) & (dates[horizon:] < SPLIT)
                v = term_all[m]
                pools[era][t] = v[np.isfinite(v)]

        hres = {}
        for era in ["IS", "OOS"]:
            es = [e for e in entries if e["era"] == era]
            era_res = {"n_entries": len(es),
                       "n_starts": len({e["start"] for e in es}),
                       "arms": {}}
            for arm in ["lump", "staged", "split3", "voo"]:
                era_res["arms"][arm] = arm_stats(
                    [e[arm] for e in es], [e[arm + "_maxdd"] for e in es])
            # random benchmark summary (pooled pool, descriptive)
            pool_all = np.concatenate(list(pools[era].values()))
            era_res["arms"]["random_pool"] = {
                "n_pool_days": int(len(pool_all)),
                "median": round(float(np.median(pool_all)), 4),
                "mean": round(float(np.mean(pool_all)), 4),
                "p10": round(float(np.quantile(pool_all, 0.10)), 4),
                "p_underwater": round(float(np.mean(pool_all < 1.0)), 4),
            }
            staged_by_ticker = {t: [e["staged"] for e in es
                                    if e["ticker"] == t] for t in TICKERS}
            p_rand = random_benchmark_p(staged_by_ticker, pools[era])
            diff_lump = np.array([e["staged"] - e["lump"] for e in es])
            diff_split3 = np.array([e["staged"] - e["split3"] for e in es])
            era_res["paired"] = {
                "staged_vs_lump": {
                    "share_staged_wins": round(float(np.mean(diff_lump > 0)), 4),
                    "median_diff": round(float(np.median(diff_lump)), 4),
                    "mean_diff": round(float(np.mean(diff_lump)), 4),
                    "bootstrap_p_median_diff_gt0": paired_bootstrap_p(diff_lump),
                },
                "staged_vs_split3": {
                    "share_staged_wins": round(float(np.mean(diff_split3 > 0)), 4),
                    "median_diff": round(float(np.median(diff_split3)), 4),
                    "mean_diff": round(float(np.mean(diff_split3)), 4),
                    "bootstrap_p_median_diff_gt0": paired_bootstrap_p(diff_split3),
                },
                "staged_vs_random_bootstrap_p": p_rand,
            }
            era_res["cost_2x_median"] = {
                "lump": round(float(np.median([e["lump_2x"] for e in es])), 4),
                "staged": round(float(np.median([e["staged_2x"] for e in es])), 4),
            }
            era_res["fill_offsets"] = {
                "tranche2_triggered_share": round(float(np.mean(
                    [e["fill2_offset"] < 30 for e in es])), 4),
                "tranche3_triggered_share": round(float(np.mean(
                    [e["fill3_offset"] < 60 for e in es])), 4),
                "tranche2_median_offset": float(np.median(
                    [e["fill2_offset"] for e in es])),
                "tranche3_median_offset": float(np.median(
                    [e["fill3_offset"] for e in es])),
            }
            hres[era] = era_res

        # OOS sub-period by start year
        sub = {}
        for yr in sorted({int(e["start"][:4]) for e in entries
                          if e["era"] == "OOS"}):
            es = [e for e in entries if e["era"] == "OOS"
                  and int(e["start"][:4]) == yr]
            sub[str(yr)] = {
                "n": len(es),
                "median_lump": round(float(np.median([e["lump"] for e in es])), 4),
                "median_staged": round(float(np.median([e["staged"] for e in es])), 4),
                "median_voo": round(float(np.median([e["voo"] for e in es])), 4),
                "p_uw_lump": round(float(np.mean([e["lump"] < 1 for e in es])), 4),
                "p_uw_staged": round(float(np.mean([e["staged"] < 1 for e in es])), 4),
            }
        hres["oos_by_start_year"] = sub
        oos = hres["OOS"]
        hres["verdict_q1_return_vs_random"] = verdict(
            oos["paired"]["staged_vs_random_bootstrap_p"],
            oos["arms"]["staged"]["median"],
            oos["arms"]["random_pool"]["median"],
            oos["n_entries"])
        results["horizons"][str(horizon)] = hres

    # --- descriptive 2016 cohort for beta/alpha + chart ---
    i0 = next(i for i in starts if dates[i] >= pd.Timestamp("2016-01-01"))
    horizon_c = ndays - 1 - i0
    cohort = {}
    for arm in ["lump", "staged", "split3"]:
        path = np.zeros(horizon_c + 1)
        for t in TICKERS:
            p = price[t]
            if arm == "lump":
                fills = [(0, 1.0)]
            elif arm == "split3":
                fills = [(0, 1 / 3), (21, 1 / 3), (42, 1 / 3)]
            else:
                fills = staged_fills(p, i0)
            path += sleeve_path(p, bil, i0, horizon_c, fills) / len(TICKERS)
        cohort[arm] = path
    cohort["voo"] = sleeve_path(voo, bil, i0, horizon_c, [(0, 1.0)])
    cohort_dates = dates[i0:]

    def beta_alpha(y_path, x_path, mask):
        y = np.diff(np.log(y_path))[mask[1:]]
        x = np.diff(np.log(x_path))[mask[1:]]
        beta = float(np.cov(y, x)[0, 1] / np.var(x, ddof=1))
        alpha = float((y.mean() - beta * x.mean()) * 252 * 100)
        return {"beta": round(beta, 3), "alpha_pct_yr": round(alpha, 2)}

    ba = {}
    full_mask = np.ones(len(cohort_dates), dtype=bool)
    oos_mask = np.asarray(cohort_dates >= SPLIT)
    for arm in ["staged", "lump"]:
        ba[arm] = {"full": beta_alpha(cohort[arm], cohort["voo"], full_mask),
                   "oos": beta_alpha(cohort[arm], cohort["voo"], oos_mask)}
    years = horizon_c / 252
    cagr = {arm: round(float((cohort[arm][-1]) ** (1 / years) - 1) * 100, 2)
            for arm in cohort}
    results["cohort_2016"] = {
        "start": str(cohort_dates[0].date()), "end": str(cohort_dates[-1].date()),
        "note": "equal-weight Pool30, $1 total, descriptive one draw, rf=0",
        "terminal": {a: round(float(cohort[a][-1]), 4) for a in cohort},
        "cagr_pct": cagr, "beta_alpha_vs_voo": ba,
    }
    results["entries"] = entries_out

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=1)

    # --- chart ---
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(10, 8))
    ax = axes[0]
    for arm, lab in [("staged", "staged entry (Pool30 EW)"),
                     ("lump", "lump buy-and-hold (Pool30 EW)"),
                     ("voo", "VOO (S&P 500)")]:
        ax.plot(cohort_dates, cohort[arm],
                label=f"{lab}  CAGR {cagr[arm]:+.1f}%/yr")
    ax.axvline(SPLIT, color="grey", ls="--", lw=1)
    ax.text(SPLIT, ax.get_ylim()[1] * 0.9, " OOS 2022+", fontsize=8,
            color="grey")
    ax.set_yscale("log")
    ax.grid(alpha=.3)
    ax.legend(fontsize=8)
    ax.set_ylabel("$1 cohort value (log)")
    ax.set_title(
        "Staged single-name entry H-106 — 2016 cohort (descriptive, one draw)\n"
        f"staged beta vs VOO {ba['staged']['full']['beta']:.2f} full / "
        f"{ba['staged']['oos']['beta']:.2f} OOS, alpha "
        f"{ba['staged']['full']['alpha_pct_yr']:+.1f}%/yr full / "
        f"{ba['staged']['oos']['alpha_pct_yr']:+.1f}%/yr OOS (rf=0); "
        f"lump beta {ba['lump']['full']['beta']:.2f}/"
        f"{ba['lump']['oos']['beta']:.2f}, alpha "
        f"{ba['lump']['full']['alpha_pct_yr']:+.1f}/"
        f"{ba['lump']['oos']['alpha_pct_yr']:+.1f}%/yr", fontsize=9)
    ax = axes[1]
    for arm, lab in [("staged", "staged"), ("lump", "lump"),
                     ("split3", "split3 time-only"), ("voo", "VOO")]:
        path = median_paths[(756, "OOS", arm)]
        ax.plot(np.arange(len(path)), path, label=lab)
    ax.axhline(1.0, color="grey", lw=0.8)
    ax.grid(alpha=.3)
    ax.legend(fontsize=8)
    ax.set_xlabel("trading days since start")
    ax.set_ylabel("median sleeve value per $1")
    n_oos = results["horizons"]["756"]["OOS"]["n_entries"]
    ax.set_title(f"Median sleeve path across OOS monthly starts, 756d "
                 f"(n={n_oos} name-starts, overlapping)", fontsize=9)
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=130)
    print("chart saved img/chart.webp")

    # --- printed summary ---
    for horizon in HORIZONS:
        h = results["horizons"][str(horizon)]
        for era in ["IS", "OOS"]:
            r = h[era]
            print(f"\n== {horizon}d {era} n={r['n_entries']} "
                  f"({r['n_starts']} monthly starts x Pool30) ==")
            for arm in ["lump", "staged", "split3", "voo"]:
                a = r["arms"][arm]
                print(f"  {arm:7s} median {a['median']:.4f} mean {a['mean']:.4f} "
                      f"p10 {a['p10']:.4f} P(uw) {a['p_underwater']:.3f} "
                      f"medMaxDD {a['median_maxdd']:.3f}")
            rp = r["arms"]["random_pool"]
            print(f"  random  median {rp['median']:.4f} mean {rp['mean']:.4f} "
                  f"p10 {rp['p10']:.4f} P(uw) {rp['p_underwater']:.3f} "
                  f"(pool {rp['n_pool_days']} days)")
            pr = r["paired"]
            print(f"  staged-lump: win share {pr['staged_vs_lump']['share_staged_wins']:.3f} "
                  f"median diff {pr['staged_vs_lump']['median_diff']:+.4f} "
                  f"mean diff {pr['staged_vs_lump']['mean_diff']:+.4f} "
                  f"P(med diff>0) {pr['staged_vs_lump']['bootstrap_p_median_diff_gt0']:.4f}")
            print(f"  staged-split3: win share {pr['staged_vs_split3']['share_staged_wins']:.3f} "
                  f"median diff {pr['staged_vs_split3']['median_diff']:+.4f} "
                  f"P(med diff>0) {pr['staged_vs_split3']['bootstrap_p_median_diff_gt0']:.4f}")
            print(f"  staged vs random bootstrap P {pr['staged_vs_random_bootstrap_p']:.4f}")
            print(f"  fills: T2 triggered {r['fill_offsets']['tranche2_triggered_share']:.3f} "
                  f"T3 triggered {r['fill_offsets']['tranche3_triggered_share']:.3f}")
            print(f"  2x cost median lump {r['cost_2x_median']['lump']:.4f} "
                  f"staged {r['cost_2x_median']['staged']:.4f}")
        print(f"  OOS by start year: {json.dumps(h['oos_by_start_year'])}")
        print(f"  VERDICT Q1 return vs random ({horizon}d): "
              f"{h['verdict_q1_return_vs_random']}")
    print(f"\ncohort 2016: {json.dumps(results['cohort_2016'])}")


if __name__ == "__main__":
    main()
