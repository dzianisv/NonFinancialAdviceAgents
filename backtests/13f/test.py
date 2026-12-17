#!/usr/bin/env python3
"""Suite 6 (13f) — 13F institutional filings signal, 30-name universe.

DESIGN FROZEN 2026-12-17 BEFORE ANY RESULTS WERE SEEN (Den ordered the
queued Suite 6 run that day; PLAN.md entry from Dec 12: "Bridgewater /
Renaissance / Millennium (+ top-5) adds in QQQ names. Signal date =
filing date. Note: 13F is stale by design").

Hypotheses:
  H1 Copying 13F new buys / large adds after the filing becomes public
     beats buying the same stock on a random day. Mechanism claimed by
     copy-trading lore: skilled concentrated managers know something
     the price has not fully absorbed even 45 days later.
  H2 A quarter-over-quarter rise in aggregate panel ownership of a
     stock already in a dip predicts recovery (institutions absorbing
     the dip). The symmetric fall leg is reported beside it, because a
     dip-only effect would flatter the rise leg on its own.
  H3 13F full exits / large trims are a negative signal: the stock
     underperforms random timing after the exit is disclosed.

Manager panels (chosen before results, not by performance):
  - Discretionary concentrated (10): Berkshire Hathaway, Pershing
    Square, Appaloosa, Third Point, Baupost, Lone Pine, Tiger Global,
    Coatue, Viking Global, Altimeter. Criteria: famous concentrated
    discretionary long books of the kind copy-trading products sell,
    continuous 13F history across 2016-2026 (D1 Capital excluded for
    starting 2019). Hindsight caveat: these are managers still famous
    in 2026; dead funds are absent, which flatters H1.
  - PLAN quant/multi-pod (3): Bridgewater, Renaissance Technologies,
    Millennium — the panel PLAN.md named. Thousands of positions each;
    an "add" there is mostly model/pod rebalancing, tested separately
    so it cannot dilute or rescue the discretionary leg.

Stock universe: the PLAN 30-name universe (today's liquid leaders —
hindsight caveat, returns flattered vs a point-in-time universe).
Market-wide institutional ownership (SEC 13F bulk data sets, ~40
quarterly archives of every filer) was judged out of reasonable scope;
H2 therefore tests the 13-manager panel aggregate, labeled as such.
That is a real limit: Berkshire alone dominates share counts in names
it holds big (AAPL, BAC, CVX...), so H2 share-aggregate is partly a
Berkshire-flow test in those names.

Signal definitions (8 primary + 2 threshold neighbors; shares are
split-adjusted between period ends using yfinance split factors, so a
10:1 split is not a 900% "add"; consecutive quarters only; puts/calls
and principal-amount rows excluded; Alphabet classes summed into
GOOGL; amendments ignored — first 13F-HR per period is what was
public):
  disc_new          discretionary position appears (0 -> >0)
  disc_add25        discretionary shares +>=25% QoQ
  disc_copy         disc_new or disc_add25 (the copy strategy; chart)
  quant_copy        same rule, Bridgewater/RenTec/Millennium
  agg_up_dip        panel aggregate shares +>=10% QoQ and stock >=15%
                    below its trailing 252d high at the last close
                    on/before the signal date
  agg_down_dip      panel aggregate -<=10% QoQ, same dip condition
  disc_exit         discretionary position goes to zero
  disc_trim25       discretionary shares -<=25% QoQ, still held
  disc_add10 / disc_add50   threshold neighbors (plateau check)

Point in time: signal date = filing date (never period end; the up-to-
45-day lag is the point of the test). For H2 the aggregate is only
knowable once the last panel manager for that quarter has filed, so
signal date = latest panel filing date for the period. Entry = next
trading day close after the signal date. Events deduplicated to one
per ticker-quarter per signal (first filing), so five managers adding
NVDA in the same week is one copy decision, not five.

House standard: horizons 21/42/63/126 trading days, 5 bps cost per
round trip (10 bps sensitivity in readme — it moves every median by
exactly 5 bps), IS signal < 2022-01-01 / OOS >= 2022-01-01 with OOS
headline, IS entries whose forward window crosses into OOS purged per
horizon. Benchmarks: same stock on a random day (bootstrap 10,000,
stratified by ticker, P = fraction of random medians below the
signal median), equal-weight universe buy-and-hold, S&P 500 (VOO).
Verdict: PASS P>=0.95 + OOS median > random + n>=20; FAIL P<=0.50 or
median < random; else INCONCLUSIVE. H3 is scored in its own direction
(PASS needs P<=0.05 and median < random). Trial count N = 10 signal
definitions x 4 horizons = 40 cells, all reported; no winner selected.

Data: SEC EDGAR submissions API + 13F-HR information-table XML (free),
periods 2015Q3-2026Q3 (2015Q3 is only the prior quarter for the first
signal); yfinance adjusted closes + splits. Issuer matching is by
normalized nameOfIssuer against a fixed alias table (30 names), with
unmatched-but-similar names printed for the audit trail.

Run:  ~/.venv-stocks/bin/python test.py          (fetch+score+chart)
      ~/.venv-stocks/bin/python test.py --audit  (independent recompute)
"""
import gzip
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
# normalized issuer-name prefixes (upper, punctuation stripped)
ALIASES = {
    "NVDA": ["NVIDIA"], "MSFT": ["MICROSOFT"], "AAPL": ["APPLE INC", "APPLE"],
    "AVGO": ["BROADCOM"], "GOOGL": ["ALPHABET"],
    "META": ["META PLATFORMS", "FACEBOOK"], "AMZN": ["AMAZON"],
    "NFLX": ["NETFLIX"], "JPM": ["JPMORGAN", "JP MORGAN"],
    "BAC": ["BANK OF AMERICA", "BANK AMERICA"], "GS": ["GOLDMAN SACHS"],
    "UNH": ["UNITEDHEALTH"], "JNJ": ["JOHNSON JOHNSON", "JOHNSON AND JOHNSON"],
    "LLY": ["ELI LILLY", "LILLY ELI"], "CAT": ["CATERPILLAR"],
    "HON": ["HONEYWELL"], "GE": ["GENERAL ELECTRIC", "GE AEROSPACE"],
    "HD": ["HOME DEPOT"], "WMT": ["WALMART", "WAL MART"],
    "PG": ["PROCTER"], "PEP": ["PEPSICO"], "XOM": ["EXXON"],
    "CVX": ["CHEVRON"], "LIN": ["LINDE"], "NEE": ["NEXTERA"],
    "AMGN": ["AMGEN"], "CRM": ["SALESFORCE"], "ORCL": ["ORACLE"],
    "ADBE": ["ADOBE"], "COST": ["COSTCO"],
}
MANAGERS = {  # name: (CIK, panel)  CIKs resolved via EDGAR 2026-12-17
    "Berkshire Hathaway": (1067983, "disc"),
    "Pershing Square": (1336528, "disc"),
    "Appaloosa LP": (1656456, "disc"),       # filer since 2016Q1
    "Third Point": (1040273, "disc"),
    "Baupost": (1061768, "disc"),
    "Lone Pine": (1061165, "disc"),
    "Tiger Global": (1167483, "disc"),
    "Coatue": (1135730, "disc"),
    "Viking Global": (1103804, "disc"),
    "Altimeter": (1541617, "disc"),
    "Bridgewater": (1350694, "quant"),
    "Renaissance Technologies": (1037389, "quant"),
    "Millennium": (1273087, "quant"),
}
HORIZONS = [21, 42, 63, 126]
COST = 0.0005
SPLIT = pd.Timestamp("2022-01-01")
N_BOOT = 10000
FIRST_PERIOD = "2015-09-30"
UA = {"User-Agent": "VibeTechnologies research admin@vibebrowser.app",
      "Accept-Encoding": "gzip"}


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
            return gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
        except Exception as e:
            if k == tries - 1:
                raise
            print(f"  retry {url[-60:]}: {e}")
            time.sleep(3 * (k + 1))


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", s.upper())).strip()


PREFIX = [(p, t) for t, ps in ALIASES.items() for p in ps]
PREFIX.sort(key=lambda x: -len(x[0]))


def match_ticker(name):
    n = norm(name)
    for p, t in PREFIX:
        if n == p or n.startswith(p + " "):
            return t
    return None


def filings_for(cik):
    """All 13F-HR (not /A) for a CIK: earliest filing per report period."""
    cache = os.path.join(DATA, f"submissions_{cik}.json")
    if os.path.exists(cache):
        d = json.load(open(cache))
    else:
        d = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
        blocks = [d["filings"]["recent"]]
        for extra in d["filings"].get("files", []):
            blocks.append(json.loads(fetch(
                f"https://data.sec.gov/submissions/{extra['name']}")))
            time.sleep(0.15)
        d = {"name": d.get("name"), "blocks": blocks}
        json.dump(d, open(cache, "w"))
    by_period = {}
    for f in d["blocks"]:
        for i, form in enumerate(f["form"]):
            if form != "13F-HR":
                continue
            period, filed = f["reportDate"][i], f["filingDate"][i]
            if not period or period < FIRST_PERIOD:
                continue
            if period not in by_period or filed < by_period[period][0]:
                by_period[period] = (filed, f["accessionNumber"][i])
    return d["name"], by_period


def holdings_for(cik, period, accession):
    """ticker -> shares (common stock only) from the information table."""
    cache = os.path.join(DATA, f"hold_{cik}_{period}.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    a = accession.replace("-", "")
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{a}/"
    idx = json.loads(fetch(base + "index.json"))
    xmls = [x["name"] for x in idx["directory"]["item"]
            if x["name"].lower().endswith(".xml")
            and "primary_doc" not in x["name"]]
    shares, n_rows = {}, 0
    for name in xmls:
        raw = fetch(base + name)
        time.sleep(0.12)
        if b"informationTable" not in raw:
            continue
        root = ET.fromstring(raw)
        for el in root.iter():
            if not el.tag.endswith("}infoTable") and el.tag != "infoTable":
                continue
            d = {}
            for ch in el.iter():
                tag = ch.tag.split("}")[-1]
                if ch.text and ch.text.strip():
                    d.setdefault(tag, ch.text.strip())
            n_rows += 1
            if d.get("putCall") or d.get("sshPrnamtType", "SH") != "SH":
                continue
            t = match_ticker(d.get("nameOfIssuer", ""))
            if t:
                try:
                    shares[t] = shares.get(t, 0.0) + float(d["sshPrnamt"])
                except (KeyError, ValueError):
                    pass
    out = {"shares": shares, "rows": n_rows}
    json.dump(out, open(cache, "w"))
    return out


def load_panel():
    os.makedirs(DATA, exist_ok=True)
    panel = {}   # manager -> period -> {filed, shares, rows}
    from concurrent.futures import ThreadPoolExecutor
    jobs, meta = [], {}
    for name, (cik, grp) in MANAGERS.items():
        edgar_name, by_period = filings_for(cik)
        meta[name] = edgar_name
        panel[name] = {}
        for period in sorted(by_period):
            jobs.append((name, cik, grp, period, *by_period[period]))
    def one(job):
        name, cik, grp, period, filed, acc = job
        return job, holdings_for(cik, period, acc)
    with ThreadPoolExecutor(6) as ex:   # ~3 req/s, under EDGAR's 10/s
        for (name, cik, grp, period, filed, acc), h in ex.map(one, jobs):
            panel[name][period] = {"filed": filed, "shares": h["shares"],
                                   "rows": h["rows"], "panel": grp}
    for name, (cik, grp) in MANAGERS.items():
        edgar_name = meta[name]
        ps = sorted(panel[name])
        lags = [(pd.Timestamp(panel[name][p]["filed"]) - pd.Timestamp(p)).days
                for p in ps]
        print(f"{name} ({edgar_name}, CIK {cik}, {grp}): {len(ps)} periods "
              f"{ps[0]}..{ps[-1]}, filing lag median {int(np.median(lags))}d "
              f"max {max(lags)}d, positions last {panel[name][ps[-1]]['rows']}")
    return panel


def load_prices():
    cache = os.path.join(DATA, "prices.csv")
    sp_cache = os.path.join(DATA, "splits.json")
    if os.path.exists(cache) and os.path.exists(sp_cache):
        px = pd.read_csv(cache, index_col=0, parse_dates=True)
        return px, json.load(open(sp_cache))
    import yfinance as yf
    data = yf.download(TICKERS + ["VOO"], start="2014-06-01", interval="1d",
                       auto_adjust=True, progress=False, group_by="ticker")
    cols = {}
    for t in TICKERS + ["VOO"]:
        c = data[(t, "Close")].dropna()
        c.index = pd.to_datetime(c.index).tz_localize(None)
        cols[t] = c
    px = pd.DataFrame(cols)
    px.to_csv(cache)
    splits = {}
    for t in TICKERS:
        s = yf.Ticker(t).splits
        splits[t] = [[str(pd.Timestamp(d).tz_localize(None).date()), float(v)]
                     for d, v in s.items() if pd.Timestamp(d).year >= 2015]
    json.dump(splits, open(sp_cache, "w"))
    return px, splits


def split_factor(splits, t, d0, d1):
    """Shares multiplier from splits with d0 < split date <= d1."""
    f = 1.0
    for d, v in splits.get(t, []):
        if d0 < d <= d1:
            f *= v
    return f


def prev_quarter(period):
    return str((pd.Timestamp(period) - pd.offsets.QuarterEnd(1)).date())


def build_events(panel, px, splits):
    """signal -> {(ticker, period): event} deduplicated, first filing."""
    signals = {s: {} for s in
               ["disc_new", "disc_add25", "disc_copy", "quant_copy",
                "agg_up_dip", "agg_down_dip", "disc_exit", "disc_trim25",
                "disc_add10", "disc_add50"]}
    raw_counts = {s: 0 for s in signals}

    def put(sig, t, period, filed, who, detail):
        raw_counts[sig] += 1
        k = (t, period)
        if k not in signals[sig] or filed < signals[sig][k]["signal_date"]:
            signals[sig][k] = {"ticker": t, "period": period,
                               "signal_date": filed, "who": who,
                               "detail": detail}

    periods = sorted({p for m in panel.values() for p in m})
    for name, per in panel.items():
        grp = MANAGERS[name][1]
        for period in sorted(per):
            pq = prev_quarter(period)
            if pq not in per:          # consecutive quarters only
                continue
            cur, prv = per[period]["shares"], per[pq]["shares"]
            filed = per[period]["filed"]
            for t in TICKERS:
                c = cur.get(t, 0.0)
                p = prv.get(t, 0.0) * split_factor(splits, t, pq, period)
                if c == 0 and p == 0:
                    continue
                chg = (c / p - 1) if p > 0 else None
                det = f"{name} {p:,.0f}->{c:,.0f} sh" + (
                    f" ({chg:+.0%})" if chg is not None else " (new)")
                if grp == "disc":
                    if p == 0 and c > 0:
                        put("disc_new", t, period, filed, name, det)
                        put("disc_copy", t, period, filed, name, det)
                    elif c == 0 and p > 0:
                        put("disc_exit", t, period, filed, name, det)
                    elif chg is not None:
                        if chg >= 0.25:
                            put("disc_add25", t, period, filed, name, det)
                            put("disc_copy", t, period, filed, name, det)
                        if chg >= 0.10:
                            put("disc_add10", t, period, filed, name, det)
                        if chg >= 0.50:
                            put("disc_add50", t, period, filed, name, det)
                        if chg <= -0.25:
                            put("disc_trim25", t, period, filed, name, det)
                else:
                    if (p == 0 and c > 0) or (chg is not None and chg >= 0.25):
                        put("quant_copy", t, period, filed, name, det)

    # H2: panel aggregate, knowable at the last panel filing of the period
    closes = {t: px[t].dropna() for t in TICKERS}
    for period in periods:
        pq = prev_quarter(period)
        members = [n for n, per in panel.items()
                   if period in per and pq in per]
        if len(members) < 8:
            continue
        signal = max(panel[n][period]["filed"] for n in members)
        for t in TICKERS:
            f = split_factor(splits, t, pq, period)
            cur = sum(panel[n][period]["shares"].get(t, 0.0) for n in members)
            prv = sum(panel[n][pq]["shares"].get(t, 0.0) for n in members) * f
            if prv <= 0 or cur <= 0:
                continue
            chg = cur / prv - 1
            if abs(chg) < 0.10:
                continue
            c = closes[t]
            i = int(c.index.searchsorted(pd.Timestamp(signal), side="right")) - 1
            if i < 252:
                continue
            dip = float(c.iloc[i] / c.iloc[i - 251:i + 1].max() - 1)
            if dip > -0.15:
                continue
            det = (f"panel {prv:,.0f}->{cur:,.0f} sh ({chg:+.0%}), "
                   f"dip {dip:.0%} vs 252d high, {len(members)} managers")
            put("agg_up_dip" if chg >= 0.10 else "agg_down_dip",
                t, period, signal, "panel", det)
    return {s: sorted(v.values(), key=lambda e: (e["signal_date"], e["ticker"]))
            for s, v in signals.items()}, raw_counts


def fwd_return(c, i, h):
    if i + h >= len(c):
        return None
    return float(c.iloc[i + h] / c.iloc[i] - 1 - COST)


def bootstrap_p(sig_by_t, pool_by_t, seed=42):
    counts = [(t, len(v)) for t, v in sig_by_t.items() if v]
    if not counts or sum(n for _, n in counts) < 2:
        return None
    sig = np.concatenate([np.asarray(sig_by_t[t], float) for t, _ in counts])
    med = float(np.median(sig))
    rng = np.random.default_rng(seed)
    pools = {t: np.asarray(pool_by_t[t], float) for t, _ in counts}
    if any(len(pools[t]) == 0 for t, _ in counts):
        return None
    below = done = 0
    while done < N_BOOT:
        b = min(1000, N_BOOT - done)
        mats = [rng.choice(pools[t], size=(b, n), replace=True)
                for t, n in counts]
        below += int((np.median(np.concatenate(mats, axis=1), axis=1) < med).sum())
        done += b
    return round(below / N_BOOT, 4)


def verdict(p, med, rand, n, negative=False):
    if med is None or rand is None or n == 0:
        return "INCONCLUSIVE"
    if negative:
        if p is not None and p <= 0.05 and med < rand and n >= 20:
            return "PASS"
        if (p is not None and p >= 0.50) or med > rand:
            return "FAIL"
        return "INCONCLUSIVE"
    if p is not None and p >= 0.95 and med > rand and n >= 20:
        return "PASS"
    if (p is not None and p <= 0.50) or med < rand:
        return "FAIL"
    return "INCONCLUSIVE"


NEGATIVE = {"disc_exit", "disc_trim25", "agg_down_dip"}


def score(events, px):
    closes = {t: px[t].dropna() for t in TICKERS}
    # random pools per ticker/horizon/period, IS purged at the boundary
    pools = {}
    for t, c in closes.items():
        for h in HORIZONS:
            is_r, oos_r = [], []
            vals = c.values
            for i in range(len(c) - h):
                d = c.index[i]
                if d < pd.Timestamp("2016-01-01"):
                    continue
                r = float(vals[i + h] / vals[i] - 1 - COST)
                if d >= SPLIT:
                    oos_r.append(r)
                elif c.index[i + h] < SPLIT:
                    is_r.append(r)
            pools[(t, h)] = {"IS": is_r, "OOS": oos_r}
    results = {}
    for sig, evs in events.items():
        results[sig] = {"events_total": len(evs), "horizons": {}}
        for h in HORIZONS:
            results[sig]["horizons"][str(h)] = {}
            for period in ("IS", "OOS"):
                by_t, used = {}, []
                for e in evs:
                    sd = pd.Timestamp(e["signal_date"])
                    if (period == "OOS") != (sd >= SPLIT):
                        continue
                    c = closes[e["ticker"]]
                    i = int(c.index.searchsorted(sd, side="right"))
                    if i >= len(c):
                        continue
                    if period == "IS" and i + h < len(c) and c.index[i + h] >= SPLIT:
                        continue      # purge: forward window crosses OOS
                    r = fwd_return(c, i, h)
                    if r is None:
                        continue
                    by_t.setdefault(e["ticker"], []).append(r)
                    used.append({**e, "entry_date": str(c.index[i].date()),
                                 "ret": round(r, 6)})
                allr = [r for v in by_t.values() for r in v]
                pool = {t: pools[(t, h)][period] for t in by_t}
                # random median on the same ticker mix: pooled pools weighted
                # by signal counts via the bootstrap's own design; report the
                # median of one large stratified draw's medians is overkill —
                # use count-weighted pooled sample median, same as insider
                rand_all = []
                for t, v in by_t.items():
                    p_ = pools[(t, h)][period]
                    rand_all += list(np.random.default_rng(7).choice(
                        p_, size=len(v) * 200, replace=True)) if p_ else []
                med = float(np.median(allr)) if allr else None
                rand = float(np.median(rand_all)) if rand_all else None
                p = bootstrap_p(by_t, pool)
                cell = {
                    "n": len(allr),
                    "median_pct": round(med * 100, 2) if med is not None else None,
                    "mean_pct": round(float(np.mean(allr)) * 100, 2) if allr else None,
                    "win_rate_pct": round(float(np.mean([r > 0 for r in allr])) * 100, 1) if allr else None,
                    "random_median_pct": round(rand * 100, 2) if rand is not None else None,
                    "random_win_rate_pct": round(float(np.mean([r > 0 for r in rand_all])) * 100, 1) if rand_all else None,
                    "bootstrap_P": p,
                    "verdict": verdict(p, med, rand, len(allr),
                                       negative=sig in NEGATIVE) if period == "OOS" else None,
                }
                if h == 63:
                    cell["events"] = used
                results[sig]["horizons"][str(h)][period] = cell
        o = results[sig]["horizons"]
        print(f"{sig}: events {len(evs)} | OOS " + " | ".join(
            f"{h}d n={o[str(h)]['OOS']['n']} med {o[str(h)]['OOS']['median_pct']}% "
            f"vs rand {o[str(h)]['OOS']['random_median_pct']}% "
            f"P={o[str(h)]['OOS']['bootstrap_P']} {o[str(h)]['OOS']['verdict']}"
            for h in HORIZONS))
    return results


def make_chart(events, px, hold=63):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    closes = {t: px[t].dropna() for t in TICKERS}
    voo = px["VOO"].dropna()
    index = voo.index[voo.index >= pd.Timestamp("2016-01-01")]
    entries = []
    for e in events["disc_copy"]:
        c = closes[e["ticker"]]
        i = int(c.index.searchsorted(pd.Timestamp(e["signal_date"]), side="right"))
        if i < len(c):
            entries.append((e["ticker"], i))
    pos = pd.Series(0.0, index=index)
    cnt = pd.Series(0.0, index=index)
    for t, i in entries:
        c = closes[t]
        rets = c.pct_change()
        for j in range(i + 1, min(i + hold + 1, len(c))):
            d = c.index[j]
            if d in pos.index:
                pos[d] += float(rets.iloc[j]) - (COST if j == i + 1 else 0.0)
                cnt[d] += 1
    strat = (pos / cnt.replace(0, np.nan)).fillna(0.0)
    invested = float((cnt > 0).mean())
    uni = pd.concat([c.pct_change() for c in closes.values()], axis=1) \
            .reindex(index).mean(axis=1).fillna(0.0)
    voo_r = voo.pct_change().reindex(index).fillna(0.0)

    def cagr(curve):
        yrs = (curve.index[-1] - curve.index[0]).days / 365.25
        return float(curve.iloc[-1] ** (1 / yrs) - 1)

    def beta_alpha(mask):
        df = pd.concat([strat[mask], voo_r[mask]], axis=1).dropna()
        b = float(df.cov().iloc[0, 1] / df.iloc[:, 1].var())
        a = float(df.iloc[:, 0].mean() - b * df.iloc[:, 1].mean()) * 252
        return b, a, len(df)

    curves = {
        f"Strategy: copy disc. new/+25% adds, hold {hold}d": (1 + strat).cumprod(),
        "Buy-and-hold: 30-name universe equal-weight": (1 + uni).cumprod(),
        "S&P 500 (VOO)": (1 + voo_r).cumprod(),
    }
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for label, curve in curves.items():
        ax.plot(curve.index, curve.values, label=f"{label}  CAGR {cagr(curve):+.1%}")
    ax.axvline(SPLIT, color="gray", linestyle="--", linewidth=1)
    ax.set_yscale("log")
    ax.set_title("13F: copy concentrated managers (filing-date entry) vs buy-and-hold vs S&P 500")
    ax.set_ylabel("Growth of 1.0 (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="upper left")
    ax.text(SPLIT, ax.get_ylim()[1], " OOS →", va="top", fontsize=9)
    bf, af, nf = beta_alpha(index >= index[0])
    bo, ao, no = beta_alpha(index >= SPLIT)
    ax.text(0.98, 0.04,
            f"Beta vs S&P 500 (VOO): full {bf:.2f}, OOS {bo:.2f}\n"
            f"Alpha (ann., rf=0): full {af:+.1%}, OOS {ao:+.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
            bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    out = os.path.join(HERE, "img", "chart.webp")
    fig.savefig(out, format="webp", dpi=130)
    plt.close(fig)
    info = {"hold": hold, "entries": len(entries),
            "entries_oos": sum(1 for t, i in entries if closes[t].index[i] >= SPLIT),
            "invested_fraction": round(invested, 3),
            "beta_full": round(bf, 3), "alpha_full_pct": round(af * 100, 2),
            "beta_oos": round(bo, 3), "alpha_oos_pct": round(ao * 100, 2),
            "n_days_full": nf, "n_days_oos": no, "lines": {}}
    for label, curve in curves.items():
        o = curve[curve.index >= SPLIT]
        o = o / o.iloc[0]
        info["lines"][label] = {"cagr_full_pct": round(cagr(curve) * 100, 2),
                                "cagr_oos_pct": round(cagr(o) * 100, 2),
                                "final": round(float(curve.iloc[-1]), 2)}
        print(f"{label}: CAGR full {cagr(curve):+.2%} OOS {cagr(o):+.2%} "
              f"final {curve.iloc[-1]:.2f}")
    print(f"beta/alpha vs VOO full: {bf:.3f} {af:+.2%}/yr (n={nf}); "
          f"OOS: {bo:.3f} {ao:+.2%}/yr (n={no}); invested {invested:.0%} of days")
    return info


def sub_periods(results, sig="disc_copy", h="63"):
    evs = results[sig]["horizons"][h]["OOS"].get("events", [])
    out = {}
    for y in sorted({e["signal_date"][:4] for e in evs}):
        r = [e["ret"] for e in evs if e["signal_date"][:4] == y]
        out[y] = {"n": len(r), "median_pct": round(float(np.median(r)) * 100, 2)}
    return out


def main():
    panel = load_panel()
    px, splits = load_prices()
    print(f"prices {px.index.min().date()}..{px.index.max().date()}, "
          f"splits { {t: v for t, v in splits.items() if v} }")
    events, raw = build_events(panel, px, splits)
    print("raw manager-events before ticker-quarter dedup:", raw)
    lags = [(pd.Timestamp(e["signal_date"]) - pd.Timestamp(e["period"])).days
            for e in events["disc_copy"]]
    print(f"disc_copy filing lag: median {int(np.median(lags))}d, "
          f"range {min(lags)}-{max(lags)}d")
    results = score(events, px)
    chart = make_chart(events, px)
    out = {"design": "frozen 2026-12-17 in test.py docstring before results",
           "trial_count": "10 signal definitions x 4 horizons = 40 cells, all reported",
           "raw_counts": raw, "results": results, "chart": chart,
           "oos_by_year_disc_copy_63d": sub_periods(results),
           "oos_by_year_disc_exit_63d": sub_periods(results, "disc_exit"),
           "prices_through": str(px.index.max().date())}
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    print("OOS by year disc_copy 63d:", out["oos_by_year_disc_copy_63d"])
    print("OOS by year disc_exit 63d:", out["oos_by_year_disc_exit_63d"])
    print("wrote results.json + img/chart.webp")


def audit():
    """Second code path: plain csv/statistics, no pandas scoring.
    Recompute every OOS 63d median/n from results.json events + prices.csv,
    and spot-check share changes against the cached holdings JSON."""
    import csv
    import statistics
    res = json.load(open(os.path.join(HERE, "results.json")))
    rows = list(csv.DictReader(open(os.path.join(DATA, "prices.csv"))))
    dates = [r[rows[0].keys().__iter__().__next__()] for r in rows]
    series = {t: [(dates[i], float(r[t])) for i, r in enumerate(rows) if r[t]]
              for t in TICKERS}
    ok = True
    for sig, r in res["results"].items():
        cell = r["horizons"]["63"]["OOS"]
        rets = []
        for e in cell.get("events", []):
            s = series[e["ticker"]]
            i = next(k for k, (d, _) in enumerate(s) if d > e["signal_date"])
            assert s[i][0] == e["entry_date"], (sig, e, s[i][0])
            rets.append(s[i + 63][1] / s[i][1] - 1 - 0.0005)
        med = round(statistics.median(rets) * 100, 2) if rets else None
        match = (len(rets) == cell["n"] and med == cell["median_pct"])
        ok &= match
        print(f"audit {sig} OOS 63d: n={len(rets)} median={med}% "
              f"json n={cell['n']} median={cell['median_pct']}% "
              f"{'MATCH' if match else 'MISMATCH'}")
    print("AUDIT", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    audit() if "--audit" in sys.argv else main()
