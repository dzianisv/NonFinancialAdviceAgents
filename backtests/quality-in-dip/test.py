"""Quality in a dip — does quality RANKING beat dip alone, on median or
only on the left tail? (Dec 17, 2026)

PRE-REGISTRATION (written before the first run, Dec 17, 2026)
----------------------------------------------------------------
Claim under test: on Dec 16, 2026 MSFT/TSM were ranked first among
-20..-35% names on earnings quality, asserted as risk control.
knife-stack (Dec 16) showed safety FILTERS (PEG<1, TTM EPS>=0, congress)
hurt or did not help the MEDIAN. It never tested (a) ranking within dip
entries, (b) revenue/EPS growth + margin + balance sheet specifically,
(c) the left tail at all. Mechanism claimed: a growing, profitable,
net-cash business in a -20% dip is a price event, while a shrinking,
thin-margin, levered one may be a business event — so quality should
cut the fraction that keep falling to -50%, even if the median (driven
by mean reversion, which is stronger in beaten-down junk) does not rise.

Entry (reused verbatim from dip-regime-gates / knife-stack): first daily
close at or below -20% of the trailing 252-trading-day closing high
(crossing), buy at the crossing close, 5 bps cost. 30-name universe,
same names. Re-crossings count (house convention; clustering caveat is
loud, and a 126-trading-day episode-dedup sensitivity is reported).
Widening subset: HYG/LQD adjusted-close ratio 21d change < 0 at entry
(dip-regime-gates proxy, labeled proxy).

Point-in-time financials: SEC EDGAR companyfacts, filing date <= entry
date, latest value known at entry per period (restatements count only
once filed). Q4 derived as annual minus the three quarters of that
fiscal year when the 10-K reports no quarter. Features at entry:
  rev_g      latest-quarter revenue YoY (same quarter prior year)
  eps_g      latest-quarter diluted EPS vs prior-year quarter
             (growth rate when prior EPS > 0, else sign only)
  margin     TTM net income / TTM revenue
  netcash    (cash + short-term investments - total debt) / TTM revenue
             (banks JPM/BAC/GS: undefined, NaN — deposits are the business)
  pe_ratio   trailing P/E at entry / median of own monthly trailing P/E
             over the prior 5 years (traded price reconstructed from
             split-adjusted close x later splits; P/E NaN within 400d
             after a split, when TTM EPS mixes pre/post-split scales)
Guide-raise leg: UNTESTABLE with free data — no point-in-time guidance
database exists free; EDGAR 8-K guidance text is inconsistent across
names and years, and hand-parsing it after seeing outcomes would be
researcher degrees of freedom. Stated, not faked.

Quality composite (frozen here, calibrated on IS features only): mean of
the IS-empirical-CDF percentiles of rev_g, eps_g (clipped), margin,
netcash — available features only, >=3 of 4 required. P/E is valuation,
not quality, so it is a separate leg, not in the composite. Tercile
cutoffs = IS composite terciles, frozen before OOS is scored.

Outcomes: forward return 63/126/252 trading days net of 5 bps; worst
decile (10th pct); max drawdown after entry within 252d (min close /
entry - 1); knife rate = share whose close reaches -50% of the 252d
high that defined the entry, within 252d (entry is at ~-20%, so a knife
is roughly a further -37.5%). 252d outcomes require a full 252d window;
late entries are censored out of those cells, never partial.

IS < 2022-01-01, OOS >= 2022-01-01, OOS is the headline. IS entries
whose forward window crosses into OOS are purged per horizon.
Benchmarks: same-stock random-day entry (bootstrap P, 10,000 resamples,
stratified by ticker), equal-weight buy-and-hold of the universe, VOO.
Top-vs-bottom differences get a cluster bootstrap (resample 126d
episodes, not entries) because re-crossings are not independent.

Verdicts, mechanical:
- Return: house rule per horizon (PASS P>=0.95 + median>random + n>=20;
  FAIL P<=0.50 or median<random; else INCONCLUSIVE), applied to the top
  tercile vs random. "Quality raises the median" additionally requires
  top median > all-entries median OOS with cluster-bootstrap P>=0.95
  for top>bottom; otherwise that claim is NOT SUPPORTED / INCONCLUSIVE
  by the same P scale.
- Tail (the deliverable): SUPPORTED only if OOS top knife rate < bottom
  with cluster P>=0.95 AND IS direction agrees; NOT SUPPORTED if OOS
  top knife >= bottom; else INCONCLUSIVE. Same scale read on worst
  decile and max drawdown as corroboration.
Trial count is printed and stored; no winner is selected from the legs,
so deflation applies as: any single leg that looks good among N is
context, only the pre-registered composite carries a verdict.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import date

import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
BANKS = {"JPM", "BAC", "GS"}
HORIZONS = [63, 126, 252]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("EDGAR_CACHE", "/tmp/edgar-cache")
UA = {"User-Agent": "Muse backtest d@agentlabs.cc"}
REV_TAGS = ["RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenuesNetOfInterestExpense", "Revenues", "SalesRevenueNet",
            "RevenueFromContractWithCustomerIncludingAssessedTax"]
EPS_TAGS = ["EarningsPerShareDiluted", "EarningsPerShareBasic"]
NI_TAGS = ["NetIncomeLoss", "ProfitLoss"]


# ---------------------------------------------------------------- EDGAR
def fetch_json(url, path):
    if os.path.exists(path):
        return json.load(open(path))
    os.makedirs(CACHE, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    json.dump(d, open(path, "w"))
    time.sleep(0.15)
    return d


def cik_map():
    d = fetch_json("https://www.sec.gov/files/company_tickers.json",
                   os.path.join(CACHE, "tickers.json"))
    return {v["ticker"]: v["cik_str"] for v in d.values()}


def raw_facts(gaap, tags):
    """Facts for candidate tags, tags ordered by observation count desc
    (data availability, decided without outcomes: XOM's contract-revenue
    tag is a sliver of Revenues, JPM's net-of-interest tag is the real
    series). Per period, the fuller tag wins; others fill gaps only."""
    present = [t for t in tags if t in gaap]
    def units(t):
        u = gaap[t]["units"]
        # some filers carry a stray 'pure' unit with 3 rows (WMT EPS)
        return max(u.values(), key=len)
    present.sort(key=lambda t: -len({x["end"] for x in units(t)}))
    out = []
    for prio, t in enumerate(present):
        for x in units(t):
            if x.get("form") in ("10-K", "10-Q", "10-K/A", "10-Q/A",
                                 "20-F", "40-F", "8-K") or True:
                out.append({**x, "_prio": prio})
    return out


def _d(s):
    return date.fromisoformat(s)


def quarters_asof(facts, asof):
    """{period_end: value} quarterly, as known on asof (filed <= asof).
    Q4 = annual - 3 quarters of that fiscal year when not reported."""
    known = [x for x in facts if _d(x["filed"]) <= asof and "start" in x]
    def pick(rows):
        best = {}
        for x in rows:  # fuller tag first, then latest filing
            k = x["end"]
            cur = best.get(k)
            if cur is None or (x["_prio"], ) < (cur["_prio"],) or (
                    x["_prio"] == cur["_prio"] and x["filed"] > cur["filed"]):
                best[k] = x
        return best
    q = pick([x for x in known
              if 60 <= (_d(x["end"]) - _d(x["start"])).days <= 115])
    ann = pick([x for x in known
                if 330 <= (_d(x["end"]) - _d(x["start"])).days <= 390])
    out = {e: float(x["val"]) for e, x in q.items()}
    for e, a in ann.items():
        if e in out:
            continue
        inside = [v for k, v in out.items()
                  if a["start"] < k < e]
        # exactly the 3 other quarters of that fiscal year
        if len(inside) == 3:
            out[e] = float(a["val"]) - sum(inside)
    return dict(sorted(out.items()))


def instant_asof(gaap, tag, asof, end_target=None):
    """Balance-sheet value: latest period end filed <= asof (and, when
    end_target is given, the value for that end if it exists)."""
    if tag not in gaap:
        return None, None
    rows = [x for x in max(gaap[tag]["units"].values(), key=len)
            if _d(x["filed"]) <= asof and "start" not in x]
    if not rows:
        return None, None
    best = {}
    for x in rows:
        if x["end"] not in best or x["filed"] > best[x["end"]]["filed"]:
            best[x["end"]] = x
    if end_target and end_target in best:
        return float(best[end_target]["val"]), end_target
    e = max(best)
    return float(best[e]["val"]), e


def ttm(q, latest=None):
    ends = sorted(q)
    if latest is not None:
        ends = [e for e in ends if e <= latest]
    if len(ends) < 4:
        return None, None
    last4 = ends[-4:]
    span = (_d(last4[-1]) - _d(last4[0])).days
    if not (200 <= span <= 330):
        return None, None
    return sum(q[e] for e in last4), last4[-1]


def yoy(q):
    """Latest quarter vs the quarter ending ~365d earlier."""
    if not q:
        return None, None, None
    e = max(q)
    cands = [k for k in q if 320 <= (_d(e) - _d(k)).days <= 410]
    if not cands:
        return e, q[e], None
    k = min(cands, key=lambda k: abs((_d(e) - _d(k)).days - 365))
    return e, q[e], q[k]


class Financials:
    def __init__(self, ticker, cik):
        d = fetch_json(
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json",
            os.path.join(CACHE, f"{ticker}.json"))
        self.t = ticker
        self.gaap = d["facts"].get("us-gaap", {})
        self.rev = raw_facts(self.gaap, REV_TAGS)
        self.eps = raw_facts(self.gaap, EPS_TAGS)
        self.ni = raw_facts(self.gaap, NI_TAGS)

    def features(self, asof):
        f = {"rev_g": None, "eps_g": None, "eps_pos": None, "margin": None,
             "netcash": None, "ttm_eps": None, "latest_q_end": None}
        qr = quarters_asof(self.rev, asof)
        qe = quarters_asof(self.eps, asof)
        qn = quarters_asof(self.ni, asof)
        e, cur, prior = yoy(qr)
        if e is None or (asof - _d(e)).days > 240:
            return f  # stale or missing revenue = gap, never filled
        f["latest_q_end"] = e
        if prior and prior > 0:
            f["rev_g"] = cur / prior - 1
        ee, ecur, eprior = yoy(qe)
        if ee is not None and (asof - _d(ee)).days <= 240 and eprior is not None:
            f["eps_pos"] = bool(ecur > eprior)
            if eprior > 0:
                f["eps_g"] = float(np.clip(ecur / eprior - 1, -1, 2))
            else:
                f["eps_g"] = 0.5 if ecur > eprior else -0.5
        ttm_rev, _ = ttm(qr)
        ttm_ni, _ = ttm(qn)
        f["ttm_eps"], _ = ttm(qe)
        if ttm_rev and ttm_rev > 0 and ttm_ni is not None:
            f["margin"] = ttm_ni / ttm_rev
        if ttm_rev and ttm_rev > 0 and self.t not in BANKS:
            cash, ce = instant_asof(
                self.gaap, "CashAndCashEquivalentsAtCarryingValue", asof)
            if cash is not None and (asof - _d(ce)).days <= 240:
                st, _ = instant_asof(self.gaap, "ShortTermInvestments",
                                     asof, ce)
                if st is None:
                    st, _ = instant_asof(self.gaap, "MarketableSecuritiesCurrent",
                                         asof, ce)
                ltn, _ = instant_asof(self.gaap, "LongTermDebtNoncurrent",
                                      asof, ce)
                ltc, _ = instant_asof(self.gaap, "LongTermDebtCurrent",
                                      asof, ce)
                if ltn is None and ltc is None:
                    debt, _ = instant_asof(self.gaap, "LongTermDebt", asof, ce)
                    debt = debt or 0.0
                else:
                    debt = (ltn or 0.0) + (ltc or 0.0)
                stb, _ = instant_asof(self.gaap, "ShortTermBorrowings",
                                      asof, ce)
                debt += stb or 0.0
                f["netcash"] = (cash + (st or 0.0) - debt) / ttm_rev
        return f


# ---------------------------------------------------------------- stats
def stats(rets):
    r = pd.Series([x for x in rets if x is not None], dtype=float)
    if len(r) == 0:
        return {"n": 0, "median_pct": None, "mean_pct": None,
                "p10_pct": None, "win_rate_pct": None}
    return {"n": int(len(r)), "median_pct": round(float(r.median()) * 100, 2),
            "mean_pct": round(float(r.mean()) * 100, 2),
            "p10_pct": round(float(r.quantile(0.10)) * 100, 2),
            "win_rate_pct": round(float((r > 0).mean()) * 100, 1)}


def boot_p_random(per_ticker_sig, per_ticker_all, seed=42, n_boot=10000):
    sig = [v for vs in per_ticker_sig.values() for v in vs]
    if len(sig) < 2:
        return None
    rng = np.random.default_rng(seed)
    med = float(np.median(sig))
    counts = [(t, len(v)) for t, v in per_ticker_sig.items() if v]
    pools = {t: np.asarray(per_ticker_all[t], float) for t, _ in counts}
    below = 0
    for _ in range(n_boot // 1000):
        mats = [rng.choice(pools[t], size=(1000, n), replace=True)
                for t, n in counts]
        below += int((np.median(np.concatenate(mats, axis=1), axis=1)
                      < med).sum())
    return round(below / n_boot, 4)


def cluster_p(rows_a, rows_b, key, fn, better="gt", seed=7, n_boot=4000):
    """P(fn(A) better than fn(B)), resampling episodes with replacement
    inside each group. Rows carry 'episode'."""
    def clusters(rows):
        c = {}
        for r in rows:
            if r.get(key) is not None:
                c.setdefault(r["episode"], []).append(r[key])
        return list(c.values())
    ca, cb = clusters(rows_a), clusters(rows_b)
    if len(ca) < 3 or len(cb) < 3:
        return None
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(n_boot):
        a = [v for i in rng.integers(0, len(ca), len(ca)) for v in ca[i]]
        b = [v for i in rng.integers(0, len(cb), len(cb)) for v in cb[i]]
        wins += (fn(a) > fn(b)) if better == "gt" else (fn(a) < fn(b))
    return round(wins / n_boot, 4)


def verdict(p, med, rnd, n):
    if med is None or rnd is None:
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rnd and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rnd:
        return "FAIL"
    return "INCONCLUSIVE"


# ---------------------------------------------------------------- main
def load_prices():
    data = yf.download(TICKERS + ["VOO", "HYG", "LQD"], start="2012-01-01",
                       interval="1d", auto_adjust=False, progress=False,
                       group_by="ticker")
    adj, close = {}, {}
    for t in TICKERS + ["VOO", "HYG", "LQD"]:
        a = data[(t, "Adj Close")].dropna()
        a.index = pd.to_datetime(a.index).tz_localize(None)
        adj[t] = a
        c = data[(t, "Close")].dropna()
        c.index = pd.to_datetime(c.index).tz_localize(None)
        close[t] = c
    return adj, close


def splits_of(t):
    try:
        s = yf.Ticker(t).splits
        if s is None or len(s) == 0:
            return []
        s.index = pd.to_datetime(s.index).tz_localize(None)
        return [(d.date(), float(v)) for d, v in s.items() if v and v != 1]
    except Exception:
        return []


def traded_price(close, splits, dt):
    """Split-adjusted close x splits after dt = price as traded then."""
    p = close.asof(dt)
    if pd.isna(p):
        return None
    f = 1.0
    for sd, ratio in splits:
        if sd > dt.date():
            f *= ratio
    return float(p) * f


def pe_series(fin, close, splits, months):
    """Monthly trailing P/E as known then; NaN near splits / TTM EPS<=0."""
    out = {}
    for dt in months:
        d = dt.date()
        if any(0 <= (d - sd).days <= 400 for sd, _ in splits):
            continue
        qe = quarters_asof(fin.eps, d)
        te, e = ttm(qe)
        if not te or te <= 0 or (d - _d(e)).days > 240:
            continue
        p = traded_price(close, splits, dt)
        if p:
            out[dt] = p / te
    s=pd.Series(out, dtype=float)
    s.index=pd.DatetimeIndex(s.index)
    return s.sort_index()


def build_entries():
    adj, close = load_prices()
    ciks = cik_map()
    ratio = (adj["HYG"] / adj["LQD"]).dropna()
    ratio_chg = ratio / ratio.shift(21) - 1
    entries, pools = [], {h: {"is": {}, "oos": {}} for h in HORIZONS}
    gaps = {}
    for t in TICKERS:
        fin = Financials(t, ciks[t])
        sp = splits_of(t)
        c = adj[t]
        months = c.resample("M").last().index
        months = [c.index[c.index.searchsorted(m, side="right") - 1]
                  for m in months if c.index.searchsorted(m, side="right")]
        pes = pe_series(fin, close[t], sp, sorted(set(months)))
        high = c.rolling(252, min_periods=252).max()
        dd = c / high - 1.0
        for h in HORIZONS:
            for b in ("is", "oos"):
                pools[h][b][t] = [
                    float(c.iloc[i + h] / c.iloc[i] - 1) - COST
                    for i in range(len(c) - h)
                    if (c.index[i] < SPLIT) == (b == "is")
                    and c.index[i] >= pd.Timestamp("2014-01-01")]
        ep_start, ep_id = None, 0
        n_gap = 0
        for i in range(1, len(c)):
            if pd.isna(dd.iloc[i]) or pd.isna(dd.iloc[i - 1]):
                continue
            if not (dd.iloc[i - 1] > -0.20 and dd.iloc[i] <= -0.20):
                continue
            dt = c.index[i]
            if dt < pd.Timestamp("2014-01-01"):
                continue
            if ep_start is None or i - ep_start > 126:
                ep_start, ep_id = i, ep_id + 1
                first_in_ep = True
            else:
                first_in_ep = False
            f = fin.features(dt.date())
            # P/E vs own prior-5y monthly median (>=24 months required)
            pe_ratio = None
            prior = pes[(pes.index < dt) &
                        (pes.index >= dt - pd.DateOffset(years=5))]
            if (f["ttm_eps"] and f["ttm_eps"] > 0 and len(prior) >= 24
                    and not any(0 <= (dt.date() - sd).days <= 400
                                for sd, _ in sp)):
                p = traded_price(close[t], sp, dt)
                if p:
                    pe_ratio = (p / f["ttm_eps"]) / float(prior.median())
            r = {"ticker": t, "date": str(dt.date()), "i": int(i),
                 "split": "is" if dt < SPLIT else "oos",
                 "episode": f"{t}-{ep_id}", "first_in_episode": first_in_ep,
                 "widening": bool(pd.notna(ratio_chg.asof(dt))
                                  and ratio_chg.asof(dt) < 0),
                 "entry_dd": round(float(dd.iloc[i]), 4),
                 "pe_ratio": pe_ratio,
                 **{k: f[k] for k in ("rev_g", "eps_g", "eps_pos", "margin",
                                      "netcash", "latest_q_end")}}
            for h in HORIZONS:
                j = i + h
                # purge: IS window must not cross into OOS
                if j >= len(c) or (dt < SPLIT and c.index[j] >= SPLIT):
                    r[f"ret{h}"] = None
                else:
                    r[f"ret{h}"] = float(c.iloc[j] / c.iloc[i] - 1) - COST
            j = i + 252
            if j < len(c) and not (dt < SPLIT and c.index[j] >= SPLIT):
                window = c.iloc[i:j + 1]
                r["maxdd252"] = float(window.min() / c.iloc[i] - 1)
                r["knife"] = bool((window / high.iloc[i] - 1).min() <= -0.50)
            else:
                r["maxdd252"] = r["knife"] = None
            if f["rev_g"] is None:
                n_gap += 1
            entries.append(r)
        gaps[t] = n_gap
        print(f"{t}: entries so far {len(entries)}  rev gaps {n_gap}")
    return entries, pools, adj, gaps


def add_quality(entries):
    feats = ["rev_g", "eps_g", "margin", "netcash"]
    is_rows = [r for r in entries if r["split"] == "is"]
    dist = {f: sorted(r[f] for r in is_rows if r[f] is not None)
            for f in feats}
    def pct(f, v):
        d = dist[f]
        return float(np.searchsorted(d, v, side="right") / len(d)) if d else None
    for r in entries:
        ps = [pct(f, r[f]) for f in feats if r[f] is not None]
        r["quality"] = round(float(np.mean(ps)), 4) if len(ps) >= 3 else None
    is_q = sorted(r["quality"] for r in is_rows if r["quality"] is not None)
    lo, hi = np.quantile(is_q, [1 / 3, 2 / 3])
    for r in entries:
        r["tercile"] = (None if r["quality"] is None else
                        "bottom" if r["quality"] <= lo else
                        "top" if r["quality"] >= hi else "mid")
    return float(lo), float(hi)


def group_report(rows, pools, label):
    out = {"label": label, "n_entries": len(rows)}
    for h in HORIZONS:
        out[f"ret{h}"] = stats([r[f"ret{h}"] for r in rows])
    kn = [r["knife"] for r in rows if r["knife"] is not None]
    out["knife"] = {"n": len(kn),
                    "rate_pct": round(100 * float(np.mean(kn)), 1) if kn else None}
    md = pd.Series([r["maxdd252"] for r in rows if r["maxdd252"] is not None],
                   dtype=float)
    out["maxdd252"] = ({"n": int(len(md)),
                        "median_pct": round(float(md.median()) * 100, 2),
                        "p10_pct": round(float(md.quantile(0.10)) * 100, 2)}
                       if len(md) else {"n": 0})
    return out


def main():
    entries, pools, adj, gaps = build_entries()
    lo, hi = add_quality(entries)
    print(f"\nentries {len(entries)}  IS tercile cutoffs {lo:.3f}/{hi:.3f}")
    print("rev gaps by ticker:", {k: v for k, v in gaps.items() if v})
    res = {"cutoffs": [lo, hi], "n_entries": len(entries), "gaps": gaps,
           "groups": {}, "legs": {}, "comparisons": {}, "random": {}}

    for b in ("is", "oos"):
        for h in HORIZONS:
            pool = [v for vs in pools[h][b].values() for v in vs]
            res["random"][f"{b}_{h}"] = {
                "median_pct": round(float(np.median(pool)) * 100, 2),
                "p10_pct": round(float(np.quantile(pool, 0.10)) * 100, 2)}

    subsets = {}
    for b in ("is", "oos"):
        rows = [r for r in entries if r["split"] == b]
        subsets[b] = rows
        subsets[f"{b}_widening"] = [r for r in rows if r["widening"]]
        subsets[f"{b}_dedup"] = [r for r in rows if r["first_in_episode"]]

    trials = 0
    for name, rows in subsets.items():
        b = name.split("_")[0]
        scored = [r for r in rows if r["tercile"]]
        groups = {"all": rows, "scored_all": scored,
                  **{t: [r for r in scored if r["tercile"] == t]
                     for t in ("top", "mid", "bottom")}}
        res["groups"][name] = {}
        for g, gr in groups.items():
            rep = group_report(gr, pools, g)
            if g in ("top", "bottom", "all"):
                for h in HORIZONS:
                    trials += 1
                    per = {}
                    for r in gr:
                        if r[f"ret{h}"] is not None:
                            per.setdefault(r["ticker"], []).append(r[f"ret{h}"])
                    p = boot_p_random(per, pools[h][b])
                    rep[f"ret{h}"]["p_vs_random"] = p
                    rep[f"ret{h}"]["verdict"] = verdict(
                        p, rep[f"ret{h}"]["median_pct"],
                        res["random"][f"{b}_{h}"]["median_pct"],
                        rep[f"ret{h}"]["n"])
            res["groups"][name][g] = rep
        top, bot = groups["top"], groups["bottom"]
        med = lambda a: float(np.median(a))
        p10 = lambda a: float(np.quantile(a, 0.10))
        rate = lambda a: float(np.mean(a))
        comp = {}
        for h in HORIZONS:
            trials += 2
            comp[f"p_top_median_gt_bottom_{h}"] = cluster_p(
                top, bot, f"ret{h}", med)
            comp[f"p_top_p10_gt_bottom_{h}"] = cluster_p(
                top, bot, f"ret{h}", p10)
        trials += 2
        comp["p_top_knife_lt_bottom"] = cluster_p(
            [{**r, "knife_f": (1.0 if r["knife"] else 0.0)
              if r["knife"] is not None else None} for r in top],
            [{**r, "knife_f": (1.0 if r["knife"] else 0.0)
              if r["knife"] is not None else None} for r in bot],
            "knife_f", rate, better="lt")
        comp["p_top_maxdd_median_gt_bottom"] = cluster_p(
            top, bot, "maxdd252", med)
        res["comparisons"][name] = comp

    # single legs (context only, no winner selected)
    legs = {
        "rev_g_gt10": lambda r: None if r["rev_g"] is None else r["rev_g"] > 0.10,
        "rev_g_gt20": lambda r: None if r["rev_g"] is None else r["rev_g"] > 0.20,
        "eps_pos": lambda r: r["eps_pos"],
        "margin_ge15": lambda r: None if r["margin"] is None else r["margin"] >= 0.15,
        "net_cash": lambda r: None if r["netcash"] is None else r["netcash"] > 0,
        "pe_below_own_5y_median": lambda r: None if r["pe_ratio"] is None
        else r["pe_ratio"] < 1.0,
    }
    for name, fn in legs.items():
        res["legs"][name] = {}
        for b in ("is", "oos"):
            rows = subsets[b]
            for side, want in (("yes", True), ("no", False)):
                trials += 1
                gr = [r for r in rows if fn(r) is want]
                rep = group_report(gr, pools, side)
                res["legs"][name][f"{b}_{side}"] = {
                    k: rep[k] for k in ("n_entries", "ret126", "ret252",
                                        "knife", "maxdd252")}
    # OOS sub-periods (top vs bottom, 126d + knife)
    res["oos_by_year"] = {}
    for y in range(2022, 2027):
        rows = [r for r in subsets["oos"] if r["date"][:4] == str(y)]
        if not rows:
            continue
        res["oos_by_year"][str(y)] = {
            t: {k: group_report([r for r in rows if r["tercile"] == t],
                                pools, t)[k]
                for k in ("n_entries", "ret126", "knife")}
            for t in ("top", "bottom")}
        trials += 2
    res["trials"] = trials
    res["entries"] = entries
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1)

    # ---- print headline
    print(f"\ntrial count N = {trials} configurations scored "
          "(composite pre-registered; legs are context, no winner picked)")
    print("random medians:", res["random"])
    for name in ("is", "oos", "oos_widening", "oos_dedup", "is_dedup"):
        print(f"\n== {name} ==")
        for g in ("all", "top", "mid", "bottom"):
            r = res["groups"][name][g]
            print(f"{g:7s} n={r['n_entries']:4d} | "
                  + " | ".join(
                      f"{h}d n={r[f'ret{h}']['n']} med {r[f'ret{h}']['median_pct']} "
                      f"p10 {r[f'ret{h}']['p10_pct']} win {r[f'ret{h}']['win_rate_pct']}"
                      + (f" P={r[f'ret{h}'].get('p_vs_random')} "
                         f"{r[f'ret{h}'].get('verdict','')}"
                         if "p_vs_random" in r[f"ret{h}"] else "")
                      for h in HORIZONS)
                  + f" | knife {r['knife']['rate_pct']}% (n={r['knife']['n']})"
                  + f" | maxDD med {r['maxdd252'].get('median_pct')} "
                    f"p10 {r['maxdd252'].get('p10_pct')}")
        print("cluster P top vs bottom:", res["comparisons"][name])
    print("\n== legs (OOS) ==")
    for name, d in res["legs"].items():
        for side in ("yes", "no"):
            r = d[f"oos_{side}"]
            print(f"{name:26s} {side:3s} n={r['n_entries']:4d} "
                  f"126d med {r['ret126']['median_pct']} p10 {r['ret126']['p10_pct']} | "
                  f"252d med {r['ret252']['median_pct']} p10 {r['ret252']['p10_pct']} | "
                  f"knife {r['knife']['rate_pct']}% (n={r['knife']['n']})")
    print("\nOOS by year:", json.dumps(res["oos_by_year"], indent=1))


def make_chart():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = json.load(open(os.path.join(HERE, "results.json")))
    adj, _ = load_prices()
    entries = res["entries"]
    voo = adj["VOO"]
    start = pd.Timestamp("2014-01-01")
    index = voo.index[voo.index >= start]

    def strat_ret(rows, hold=126):
        pos = pd.Series(0.0, index=index)
        cnt = pd.Series(0.0, index=index)
        for r in rows:
            c = adj[r["ticker"]]
            i = r["i"]
            rets = c.pct_change()
            for j in range(i + 1, min(i + hold + 1, len(c))):
                d = c.index[j]
                if d in pos.index:
                    pos[d] += float(rets.iloc[j]) - (COST if j == i + 1 else 0)
                    cnt[d] += 1
        return (pos / cnt.replace(0, np.nan)).fillna(0.0)

    top = strat_ret([r for r in entries if r["tercile"] == "top"])
    bot = strat_ret([r for r in entries if r["tercile"] == "bottom"])
    uni = pd.concat([adj[t].pct_change() for t in TICKERS], axis=1) \
        .reindex(index).mean(axis=1).fillna(0.0)
    vr = voo.pct_change().reindex(index).fillna(0.0)
    def cagr(curve):
        yrs = (curve.index[-1] - curve.index[0]).days / 365.25
        return float(curve.iloc[-1] ** (1 / yrs) - 1)
    def ba(s, mask):
        df = pd.concat([s[mask], vr[mask]], axis=1).dropna()
        beta = float(df.cov().iloc[0, 1] / df.iloc[:, 1].var())
        return beta, float(df.iloc[:, 0].mean() - beta * df.iloc[:, 1].mean()) * 252
    curves = {"Top quality tercile, -20% dip, hold 126d": (1 + top).cumprod(),
              "Bottom quality tercile, -20% dip, hold 126d": (1 + bot).cumprod(),
              "Buy-and-hold: 30-name universe equal-weight": (1 + uni).cumprod(),
              "S&P 500 (VOO)": (1 + vr).cumprod()}
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for lab, cur in curves.items():
        ax.plot(cur.index, cur.values, label=f"{lab}  CAGR {cagr(cur):+.1%}")
    ax.axvline(SPLIT, color="gray", ls="--", lw=1)
    ax.text(SPLIT, ax.get_ylim()[1], " OOS ->", va="top", fontsize=9)
    ax.set_yscale("log")
    ax.set_title("Quality in a dip: top vs bottom quality tercile vs "
                 "buy-and-hold vs S&P 500")
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="upper left", fontsize=9)
    bf, af = ba(top, index >= index[0])
    bo, ao = ba(top, index >= SPLIT)
    ax.text(0.98, 0.04,
            f"Top tercile beta vs S&P 500 (VOO): full {bf:.2f}, OOS {bo:.2f}\n"
            f"Alpha (ann., rf=0): full {af:+.1%}, OOS {ao:+.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
            bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "img", "chart.webp"), format="webp", dpi=130)
    for lab, cur in curves.items():
        o = cur[cur.index >= SPLIT]
        o = o / o.iloc[0]
        print(f"{lab}: CAGR full {cagr(cur):+.2%} OOS {cagr(o):+.2%} "
              f"final ${cur.iloc[-1]:.2f}")
    print(f"beta/alpha top vs VOO (daily, rf=0): full beta {bf:.3f} "
          f"alpha {af:+.2%}/yr | OOS beta {bo:.3f} alpha {ao:+.2%}/yr")
    json.dump({"beta_full": bf, "alpha_full": af, "beta_oos": bo,
               "alpha_oos": ao,
               "cagr": {k: [cagr(v), cagr((lambda o: o / o.iloc[0])(
                   v[v.index >= SPLIT]))] for k, v in curves.items()}},
              open(os.path.join(HERE, "chart.json"), "w"), indent=1)


if __name__ == "__main__":
    make_chart() if "--chart" in sys.argv else main()
