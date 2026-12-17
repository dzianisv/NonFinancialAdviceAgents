"""Options levels on REAL chains — straddle low, put wall, NEUTRAL verdict.

Dec 17, 2026. Recheck of the options-flow suite's "real straddle UNTESTABLE
(paid data)" claim. The recheck found a free point-in-time EOD chain archive
the first pass missed: the Philipp Dubach dataset (original host dead in
2026; preservation mirror anahatsingh-ui/options-dataset-hist on GitHub,
MIT), SPY/IWM 2008-2025 and QQQ 2011-2025, one row per contract per trading
day with bid/ask, volume, OPEN INTEREST, IV and Greeks. So the put wall and
the real straddle are testable after all — on three index ETFs, not on the
30-name stock universe, and on a community mirror with no accuracy warranty
(parity/sanity audits are printed by this script).

Hypotheses, as the report actually uses them (whale-options-flow +
stocks-report skills, Dec 16 2026):
  H1 Straddle-low entry: "Enter $Y (the straddle low — the level to buy the
     dip to)". ATM strike minus ATM straddle mid, ~30d expiry.
  H2 Put-wall entry: same slot, the put strike with the most open interest
     in that expiry ("support where positioning clusters").
  H3 Options NEUTRAL/BULLISH/BEARISH verdict predicts direction: chance
     above spot at expiry (local-slope estimator, -dC/dK) 45-55% = NEUTRAL,
     >55% with put-wall support at/near spot = BULLISH, <45% or call wall
     capping spot = BEARISH.

Design, declared before the run (Dec 17, 2026, before any forward return
was computed):
- Universe SPY/QQQ/IWM (what the free archive holds; index ETFs, no splits
  in window, survivorship is not an issue but this is NOT the 30-name stock
  universe — single-stock walls/straddles stay unproven either way).
- Snapshot = first chain date of each calendar week (Mon-Sun). Expiry =
  listed expiry with DTE in [18, 50] nearest 30 days. Spot = raw close on
  the snapshot date (levels live in raw prices; returns use adjusted close
  so dividends count).
- ATM strike = strike nearest spot among strikes with two-sided call AND
  put quotes, tie to the strike above (skill rule). Straddle mid = call mid
  + put mid. Straddle low = ATM strike - straddle mid.
- Put wall = put strike with max open interest in the expiry, all strikes
  (skill as written), tie nearest spot. Sensitivity leg "putwall15": max
  OI put strike in [0.85*spot, spot]. Call wall = max OI call strike.
- Level entries (H1/H2/putwall15 + placebo): a level counts only if below
  spot. Trigger = first raw close <= level within the next 21 trading days
  after the snapshot. Entry = NEXT trading day's close (no same-bar fill).
  21-trading-day cooldown per ticker per rule, so one fall cannot fire the
  same rule five weeks running. Placebo = fixed spot*0.96 level, identical
  machinery: if options levels do not beat a dumb -4% line, the chain adds
  nothing over "buy a dip".
- Verdict entries (H3): buy the close of the first trading day after the
  snapshot, grouped by verdict. Chance = -slope of least-squares fit of
  two-sided call mids on strike, strikes within +-$10 of spot, widened to
  +-$20 if fewer than 3 (skill rule); chance outside [0,1] = unusable,
  snapshot dropped from H3. Near = put wall in [0.98*spot, spot] /
  call wall in [spot, 1.02*spot]. BEARISH (chance<0.45 or call wall near)
  wins ties, then BULLISH (chance>0.55 and put wall near), else NEUTRAL.
  Chance-only buckets (<0.45 / 0.45-0.55 / >0.55) reported as diagnosis.
- Horizons 21/42/63 trading days, 5 bps cost per entry, net in signal and
  benchmark alike. IS entries < 2022-01-01, OOS >= 2022-01-01, OOS headline.
  IS entries whose forward window crosses into OOS are purged per horizon.
- Benchmark: same ticker, random trading day in the same period, same
  horizon, stratified by ticker, bootstrap P from 10,000 resamples
  (P = fraction where random median < signal median). Verdict: PASS if
  P>=0.95 AND OOS median > random median AND OOS n>=20; FAIL if P<=0.50 OR
  median < random; else INCONCLUSIVE. H3 also needs ordering: a directional
  verdict that does not order BULLISH > NEUTRAL > BEARISH forward returns
  is not predictive whatever any single bucket's P says.
- Trials N=30: 10 signals (straddle, putwall, putwall15, placebo-4%,
  3 verdict buckets, 3 chance-only buckets) x 3 horizons. No parameter was
  tuned; 30d expiry / 21d window / 45-55% / 2% near all come from the skills
  or were fixed above before the run. A lone P>=0.95 among 30 is not a PASS
  without IS agreement and sub-period consistency.

Data audits printed: put-call parity error at ATM (C-P-(S-K)), straddle as
% of spot, level distances, trigger rates, snapshot counts per ticker.
Independent audit: --audit recomputes headline OOS medians from the saved
entries JSON with plain statistics.median (second code path).

Chains cache in $OPTIONS_CACHE (default ~/workspace/tmp/options-levels-cache),
downloaded from the mirror if missing. Underlying from yfinance.
"""
import json
import os
import sys
import urllib.request
from collections import defaultdict

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("OPTIONS_CACHE",
                       os.path.expanduser("~/workspace/tmp/options-levels-cache"))
MIRROR = "https://raw.githubusercontent.com/anahatsingh-ui/options-dataset-hist/main"
YEARS = {"SPY": range(2008, 2026), "IWM": range(2008, 2026), "QQQ": range(2011, 2026)}
HORIZONS = [21, 42, 63]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000
RNG = np.random.default_rng(20261217)
COLS = ["expiration", "strike", "type", "bid", "ask", "open_interest", "date"]


def ensure_files():
    for t, years in YEARS.items():
        os.makedirs(os.path.join(CACHE, t.lower()), exist_ok=True)
        for y in years:
            f = os.path.join(CACHE, t.lower(), f"options_{y}.parquet")
            if not (os.path.exists(f) and os.path.getsize(f) > 10000):
                print("download", t, y, flush=True)
                urllib.request.urlretrieve(
                    f"{MIRROR}/{t.lower()}/options_{y}.parquet", f)


def prices():
    import yfinance as yf
    raw, adj = {}, {}
    for t in list(YEARS) + ["VOO"]:
        d = yf.download(t, start="2007-06-01", auto_adjust=False,
                        progress=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
        d.index = pd.to_datetime(d.index).tz_localize(None)
        d = d.dropna(subset=["Close", "Adj Close"])
        raw[t], adj[t] = d["Close"], d["Adj Close"]  # shared index
    return raw, adj


def snapshot_levels(t, spot_series):
    """Weekly snapshots -> list of level dicts, from real chains."""
    out, audits = [], []
    for y in YEARS[t]:
        f = os.path.join(CACHE, t.lower(), f"options_{y}.parquet")
        dates = pd.read_parquet(f, columns=["date"])["date"].unique()
        dates = pd.to_datetime(sorted(dates))
        # first chain date of each Mon-Sun week
        weeks = {}
        for d in dates:
            weeks.setdefault(d - pd.Timedelta(days=d.weekday()), d)
        snaps = sorted(weeks.values())
        df = pd.read_parquet(f, columns=COLS)
        df["date"] = pd.to_datetime(df["date"])
        df = df[df["date"].isin(snaps)]
        df["expiration"] = pd.to_datetime(df["expiration"])
        for d, chain in df.groupby("date"):
            if d not in spot_series.index:
                continue
            spot = float(spot_series.loc[d])
            dtes = {e: (e - d).days for e in chain["expiration"].unique()
                    if 18 <= (e - d).days <= 50}
            if not dtes:
                continue
            expiry = min(dtes, key=lambda e: abs(dtes[e] - 30))
            c = chain[chain["expiration"] == expiry]
            calls = c[c["type"] == "call"].set_index("strike")
            puts = c[c["type"] == "put"].set_index("strike")
            two = lambda x: x[(x["bid"] > 0) & (x["ask"] > x["bid"])]
            both = sorted(set(two(calls).index) & set(two(puts).index))
            if not both or puts["open_interest"].max() <= 0:
                continue
            atm = min(both, key=lambda k: (abs(k - spot), -k))
            cmid = float((calls.loc[atm, "bid"] + calls.loc[atm, "ask"]) / 2)
            pmid = float((puts.loc[atm, "bid"] + puts.loc[atm, "ask"]) / 2)
            wall = lambda x: float(min(x[x["open_interest"] ==
                                         x["open_interest"].max()].index,
                                       key=lambda k: abs(k - spot)))
            p15 = puts[(puts.index >= 0.85 * spot) & (puts.index <= spot)]
            # chance above spot: local slope of call mids (skill estimator)
            chance = None
            tc = two(calls)
            for w in (10, 20):
                sel = tc[np.abs(tc.index - spot) <= w]
                if len(sel) >= 3:
                    mids = (sel["bid"] + sel["ask"]) / 2
                    slope = np.polyfit(sel.index.astype(float), mids, 1)[0]
                    chance = float(-slope)
                    break
            if chance is not None and not (0 <= chance <= 1):
                chance = None
            out.append(dict(
                ticker=t, date=str(d.date()), spot=spot,
                expiry=str(pd.Timestamp(expiry).date()), dte=int(dtes[expiry]),
                atm=float(atm), straddle=cmid + pmid,
                straddle_low=float(atm - cmid - pmid),
                put_wall=wall(puts), call_wall=wall(calls),
                put_wall15=wall(p15) if len(p15) and p15["open_interest"].max() > 0 else None,
                chance=chance))
            audits.append(dict(parity=(cmid - pmid - (spot - atm)) / spot,
                               straddle_pct=(cmid + pmid) / spot))
        print(t, y, "snapshots so far", len(out), flush=True)
    return out, audits


def verdict(s):
    if s["chance"] is None:
        return None
    put_near = 0.98 * s["spot"] <= s["put_wall"] <= s["spot"]
    call_near = s["spot"] <= s["call_wall"] <= 1.02 * s["spot"]
    if s["chance"] < 0.45 or call_near:
        return "BEARISH"
    if s["chance"] > 0.55 and put_near:
        return "BULLISH"
    return "NEUTRAL"


def build_entries(snaps, raw):
    """signal -> list of (ticker, entry_index_in_raw, meta)"""
    entries = defaultdict(list)
    trigger = defaultdict(lambda: [0, 0])  # rule -> [valid, triggered]
    level_of = {"straddle": lambda s: s["straddle_low"],
                "putwall": lambda s: s["put_wall"],
                "putwall15": lambda s: s["put_wall15"],
                "placebo4": lambda s: s["spot"] * 0.96}
    last = {}
    for s in sorted(snaps, key=lambda x: (x["ticker"], x["date"])):
        t, r = s["ticker"], raw[s["ticker"]]
        i = r.index.get_loc(pd.Timestamp(s["date"]))
        for rule, fn in level_of.items():
            lv = fn(s)
            if lv is None or lv >= s["spot"]:
                continue
            trigger[rule][0] += 1
            window = r.iloc[i + 1: i + 22]
            hit = np.where(window.values <= lv)[0]
            if len(hit) == 0:
                continue
            trigger[rule][1] += 1
            e = i + 1 + int(hit[0]) + 1  # entry = close AFTER trigger close
            if e >= len(r) or e - last.get((rule, t), -10**9) < 21:
                continue
            last[(rule, t)] = e
            entries[rule].append((t, e, s["date"]))
        v = verdict(s)
        if v and i + 1 < len(r):
            entries[f"verdict_{v}"].append((t, i + 1, s["date"]))
            ch = s["chance"]
            b = "lo" if ch < 0.45 else "mid" if ch <= 0.55 else "hi"
            entries[f"chance_{b}"].append((t, i + 1, s["date"]))
    return entries, trigger


def fwd(adj_t, i, h):
    if i + h >= len(adj_t):
        return None
    return float(adj_t.iloc[i + h] / adj_t.iloc[i] - 1 - COST)


def score(entries, raw, adj, first_snap):
    results = {}
    for sig, ents in entries.items():
        results[sig] = {}
        for h in HORIZONS:
            for period in ("IS", "OOS"):
                rows = []  # (ticker, entry_date, ret)
                for t, i, _ in ents:
                    d = raw[t].index[i]
                    if (d < SPLIT) != (period == "IS"):
                        continue
                    if period == "IS" and i + h < len(raw[t]) and \
                            raw[t].index[i + h] >= SPLIT:
                        continue  # purge: forward window crosses into OOS
                    r = fwd(adj[t], i, h)
                    if r is not None:
                        rows.append((t, str(d.date()), r))
                if not rows:
                    continue
                # random benchmark pools: same ticker/period/horizon
                pools = {}
                for t in {r[0] for r in rows}:
                    idx = [j for j, d in enumerate(raw[t].index)
                           if d >= first_snap[t] and (d < SPLIT) == (period == "IS")
                           and j + h < len(raw[t])
                           and not (period == "IS" and raw[t].index[j + h] >= SPLIT)]
                    pools[t] = np.array([fwd(adj[t], j, h) for j in idx])
                rets = np.array([r[2] for r in rows])
                med = float(np.median(rets))
                boot = np.concatenate(
                    [RNG.choice(pools[t], size=(N_BOOT, sum(1 for r in rows if r[0] == t)))
                     for t in pools], axis=1)
                p = float((np.median(boot, axis=1) < med).mean())
                rand_med = float(np.median(np.median(boot, axis=1)))
                v = ("PASS" if p >= 0.95 and med > rand_med and len(rows) >= 20
                     else "FAIL" if p <= 0.50 or med < rand_med else "INCONCLUSIVE")
                results[sig][f"{period}_{h}d"] = dict(
                    n=len(rows), median=med, mean=float(rets.mean()),
                    win=float((rets > 0).mean()), p10=float(np.percentile(rets, 10)),
                    random_median=rand_med, P=p, verdict=v,
                    entries=rows)
                print(f"{sig:16s} {period} {h:2d}d n={len(rows):4d} med {med:+.2%} "
                      f"rand {rand_med:+.2%} win {(rets>0).mean():.0%} "
                      f"p10 {np.percentile(rets,10):+.2%} P={p:.3f} {v}")
    return results


def beta_alpha(s, b):
    df = pd.concat([s, b], axis=1).dropna()
    beta = float(df.cov().iloc[0, 1] / df.iloc[:, 1].var())
    return beta, float((df.iloc[:, 0].mean() - beta * df.iloc[:, 1].mean()) * 252)


def chart(entries, raw, adj):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    index = adj["SPY"].index[adj["SPY"].index >= "2008-01-01"]
    def curve(ents, hold=63):
        pos = pd.Series(0.0, index=index); cnt = pd.Series(0.0, index=index)
        for t, i, _ in ents:
            rets = adj[t].pct_change()
            for j in range(i + 1, min(i + hold + 1, len(adj[t]))):
                d = adj[t].index[j]
                if d in pos.index:
                    pos[d] += float(rets.iloc[j]) - (COST if j == i + 1 else 0)
                    cnt[d] += 1
        return (pos / cnt.replace(0, np.nan)).fillna(0.0)
    strat = curve(entries["straddle"])
    bh = pd.concat([adj[t].pct_change() for t in YEARS], axis=1).reindex(index).mean(axis=1).fillna(0)
    spy = adj["SPY"].pct_change().reindex(index).fillna(0)
    cagr = lambda c: float(c.iloc[-1] ** (365.25 / (c.index[-1] - c.index[0]).days) - 1)
    fig, ax = plt.subplots(figsize=(12, 6.5))
    stats = {}
    for label, r in [("Strategy: buy real straddle-low trigger, hold 63d", strat),
                     ("Buy-and-hold: SPY/QQQ/IWM equal-weight", bh),
                     ("S&P 500 (SPY)", spy)]:
        c = (1 + r).cumprod()
        oos = c[c.index >= SPLIT]; oos = oos / oos.iloc[0]
        stats[label] = dict(cagr_full=cagr(c), cagr_oos=cagr(oos),
                            final=float(c.iloc[-1]),
                            maxdd=float((c / c.cummax() - 1).min()))
        ax.plot(c.index, c.values, label=f"{label}  CAGR {cagr(c):+.1%}")
    ax.axvline(SPLIT, color="gray", ls="--", lw=1)
    ax.text(SPLIT, ax.get_ylim()[1], " OOS →", va="top")
    ax.set_yscale("log"); ax.grid(True, which="both", alpha=.3)
    ax.set_title("Real straddle-low entries (SPY/QQQ/IWM chains) vs buy-and-hold vs S&P 500")
    ax.set_ylabel("Growth of $1 (log scale)"); ax.legend(loc="upper left")
    bf, af = beta_alpha(strat, spy)
    bo, ao = beta_alpha(strat[index >= SPLIT], spy[index >= SPLIT])
    ax.text(.98, .04, f"Beta vs S&P 500 (SPY): full {bf:.2f}, OOS {bo:.2f}\n"
                      f"Alpha (ann., rf=0): full {af:+.1%}, OOS {ao:+.1%}\n"
                      f"Cash earns 0% between triggers",
            transform=ax.transAxes, ha="right", va="bottom",
            bbox=dict(fc="white", ec="gray", alpha=.85, pad=4))
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "img", "chart.webp"), format="webp", dpi=130)
    stats["beta_alpha"] = dict(full=[bf, af], oos=[bo, ao],
                               in_market=float((strat != 0).mean()))
    print(json.dumps(stats, indent=1))
    return stats


def main():
    ensure_files()
    raw, adj = prices()
    snaps, audits = [], []
    for t in YEARS:
        s, a = snapshot_levels(t, raw[t]); snaps += s; audits += a
    au = pd.DataFrame(audits); sn = pd.DataFrame(snaps)
    print("\n=== DATA AUDIT ===")
    print("snapshots", len(sn), sn.groupby("ticker").size().to_dict(),
          sn["date"].min(), sn["date"].max())
    print(f"ATM put-call parity error / spot: median {au.parity.median():+.3%} "
          f"p10 {au.parity.quantile(.1):+.3%} p90 {au.parity.quantile(.9):+.3%}")
    print(f"straddle % of spot: median {au.straddle_pct.median():.2%} "
          f"p10 {au.straddle_pct.quantile(.1):.2%} p90 {au.straddle_pct.quantile(.9):.2%}")
    for col in ("straddle_low", "put_wall", "put_wall15", "call_wall"):
        d = sn[col] / sn["spot"] - 1
        print(f"{col} distance: median {d.median():+.1%} p10 {d.quantile(.1):+.1%} "
              f"p90 {d.quantile(.9):+.1%}  below spot {(d<0).mean():.0%}")
    print(f"chance above spot: median {sn.chance.median():.1%} "
          f"p10 {sn.chance.quantile(.1):.1%} p90 {sn.chance.quantile(.9):.1%} "
          f"usable {sn.chance.notna().mean():.0%}")
    print("verdict counts", pd.Series([verdict(s) for s in snaps]).value_counts(dropna=False).to_dict())
    print("DTE median", sn.dte.median(), "range", sn.dte.min(), sn.dte.max())

    entries, trigger = build_entries(snaps, raw)
    print("\ntrigger rates (valid levels, triggered in 21d):", dict(trigger))
    print("entries after cooldown:", {k: len(v) for k, v in entries.items()})
    first_snap = {t: pd.Timestamp(sn[sn.ticker == t]["date"].min()) for t in YEARS}
    print("\n=== RESULTS (5bps, random same ticker/period, 10k bootstrap) ===")
    results = score(entries, raw, adj, first_snap)
    print("\n=== OOS by year, 42d median (n) ===")
    yearly = {}
    for sig in ("straddle", "putwall", "placebo4", "verdict_NEUTRAL",
                "verdict_BULLISH", "verdict_BEARISH"):
        r = results.get(sig, {}).get("OOS_42d")
        if not r: continue
        by = defaultdict(list)
        for t, d, ret in r["entries"]: by[d[:4]].append(ret)
        yearly[sig] = {y: [len(v), float(np.median(v))] for y, v in sorted(by.items())}
        print(sig, {y: f"{m:+.1%} (n={n})" for y, (n, m) in yearly[sig].items()})
    # 2x cost sensitivity is trivial arithmetic: medians shift by -5bps
    print("\n2x cost: every median -0.05pp (low turnover, one entry per episode)")
    stats = chart(entries, raw, adj)
    json.dump(dict(results=results, yearly=yearly, chart=stats,
                   trigger={k: list(v) for k, v in trigger.items()},
                   snapshots=len(sn)),
              open(os.path.join(HERE, "results.json"), "w"), indent=1)
    json.dump(snaps, open(os.path.join(HERE, "snapshots.json"), "w"))
    print("saved results.json snapshots.json img/chart.webp")


if __name__ == "__main__":
    if "--audit" in sys.argv:
        import statistics
        r = json.load(open(os.path.join(HERE, "results.json")))["results"]
        for sig, cells in r.items():
            for k, c in cells.items():
                m = statistics.median(e[2] for e in c["entries"])
                assert abs(m - c["median"]) < 1e-12 and len(c["entries"]) == c["n"], (sig, k)
        print("audit OK: every median/n recomputed from entries with statistics.median")
    else:
        main()
