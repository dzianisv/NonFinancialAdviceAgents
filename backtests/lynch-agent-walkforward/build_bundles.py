#!/usr/bin/env python3
"""Suite 7 (lynch-agent-walkforward): build 120 frozen month-end bundles.

One JSON per month-end, Dec 2016 - Nov 2026, per name: prices to the
month-end, fundamentals by report date, 8-Ks (trailing 12m) and GDELT press
(trailing 90d, candidate names only, best-effort). The monthly agents get
ONLY their own bundle + the Lynch skill; the bundles are the isolation
mechanism. See README.md (the SPEC) for the rules this implements.

Run with the venv that has yfinance (system python3 has none):
  PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 build_bundles.py [options]

Options:
  --months N        build only the first N month-ends (oldest first)
  --only YYYY-MM    build only one month-end
  --skip-gdelt      pass 1 only (fundamentals + prices + 8-Ks, no GDELT)
  --gdelt-only      pass 2 only (GDELT for candidates, newest first)
  --tickers A,B     limit to tickers (testing only; bundles are partial)

Resume: months already in bundles/ are skipped in pass 1; GDELT cache hits
(data/cache/gdelt_*.json) are skipped in pass 2. Safe to re-run.

Data sources (all free): yfinance (prices, dividends, TSM, WTI, SOX),
EDGAR companyfacts (GAAP fundamentals, point-in-time by `filed` date),
EDGAR FTS (8-Ks, ciks-only - the `q` name phrase undercounts, see README),
GDELT DOC API artlist (tier-2 press; rate-limited, best-effort).

Cache: data/cache/ is LOCAL ONLY (companyfacts ~4MB x 30) and is not
committed — EXCEPT the GDELT news cache (data/cache/gdelt_*.json), which
is tracked in git-lfs (.gitattributes) and IS committed, so a fetched
month is never re-fetched by anyone. The bundles in bundles/ are the
frozen deliverables and ARE committed. Never write or reconstruct news:
the builder fetches and filters real articles only.
"""
import argparse
import calendar
import gzip
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CACHE = os.path.join(DATA, "cache")
BUNDLES = os.path.join(HERE, "bundles")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(BUNDLES, exist_ok=True)

SEC_UA = {"User-Agent": "Muse-backtest/1.0 (dzianisv/NonFinancialAdviceAgents)"}
GDELT_UA = {"User-Agent": "Muse-backtest/1.0"}

TICKERS = ["NVDA", "MSFT", "AAPL", "AVGO", "GOOGL", "META", "AMZN", "NFLX",
           "JPM", "BAC", "GS", "UNH", "JNJ", "LLY", "CAT", "HON", "GE",
           "HD", "WMT", "PG", "PEP", "XOM", "CVX", "LIN", "NEE", "AMGN",
           "CRM", "ORCL", "ADBE", "COST"]
# CIKs verified live 2026-12-12 from sec.gov/files/company_tickers.json,
# EXCEPT XOM: that file maps XOM to 0002115436 ("ExxonMobil Holdings
# Corp", 6 8-Ks in a decade, 59 recent filings) but the operating company
# that files the 10-Ks/8-Ks is 0000034088 ("Exxon Mobil Corporation",
# 15 8-Ks in 2017 alone). Use 34088 for XOM.
CIK = {"NVDA": "0001045810", "MSFT": "0000789019", "AAPL": "0000320193",
       "AVGO": "0001730168", "GOOGL": "0001652044", "META": "0001326801",
       "AMZN": "0001018724", "NFLX": "0001065280", "JPM": "0000019617",
       "BAC": "0000070858", "GS": "0000886982", "UNH": "0000731766",
       "JNJ": "0000200406", "LLY": "0000059478", "CAT": "0000018230",
       "HON": "0000773840", "GE": "0000040545", "HD": "0000354950",
       "WMT": "0000104169", "PG": "0000080424", "PEP": "0000077476",
       "XOM": "0000034088", "CVX": "0000093410", "LIN": "0001707925",
       "NEE": "0000753308", "AMGN": "0000318154", "CRM": "0001108524",
       "ORCL": "0001341439", "ADBE": "0000796343", "COST": "0000909832"}
# GDELT query terms (company names as the press writes them).
GDELT_NAME = {"NVDA": "NVIDIA", "MSFT": "Microsoft", "AAPL": "Apple",
              "AVGO": "Broadcom", "GOOGL": "Alphabet", "META": "Meta",
              "AMZN": "Amazon", "NFLX": "Netflix", "JPM": "JPMorgan",
              "BAC": "Bank of America", "GS": "Goldman Sachs",
              "UNH": "UnitedHealth", "JNJ": "Johnson & Johnson",
              "LLY": "Eli Lilly", "CAT": "Caterpillar", "HON": "Honeywell",
              "GE": "General Electric", "HD": "Home Depot", "WMT": "Walmart",
              "PG": "Procter & Gamble", "PEP": "PepsiCo", "XOM": "Exxon",
              "CVX": "Chevron", "LIN": "Linde", "NEE": "NextEra",
              "AMGN": "Amgen", "CRM": "Salesforce", "ORCL": "Oracle",
              "ADBE": "Adobe", "COST": "Costco"}
CYCLICAL = {"NVDA", "AVGO", "XOM", "CVX", "CAT", "HON", "GE", "LIN"}
BANKS = {"JPM", "BAC", "GS"}

# EDGAR companyfacts tags (us-gaap). Debt = LongTermDebt + DebtCurrent
# (the combined `Debt` tag is missing for several names, incl. NVDA).
TAG = {
    # Each concept maps to candidate EDGAR tags in priority order.
    # Companies switch tags over time (ASC 606 moved revenue from
    # "Revenues"/"SalesRevenueNet" to
    # "RevenueFromContractWithCustomerExcludingAssessedTax" ~2018);
    # a single tag leaves most of the decade uncovered.
    "revenue": ["Revenues", "SalesRevenueNet",
                "RevenueFromContractWithCustomerExcludingAssessedTax",
                "RevenuesNetOfInterestExpense"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "eps_diluted": ["EarningsPerShareDiluted"],
    "gross_profit": ["GrossProfit"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "lt_debt": ["LongTermDebt"],
    "cur_debt": ["DebtCurrent"],
    "inventory": ["InventoryNet"],
    "shares": ["CommonStockSharesOutstanding"],
    "dps": ["CommonStockDividendsPerShareDeclared"],
    "ocf": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "equity": ["StockholdersEquity"],
}
FLOW_TAGS = {"revenue", "net_income", "eps_diluted", "gross_profit",
             "dps", "ocf", "capex"}
BALANCE_TAGS = {"cash", "lt_debt", "cur_debt", "inventory", "shares",
                "equity"}


def series_months():
    """Month-ends for the point-in-time series, Dec 2011 - Nov 2026.

    The bundles cover Dec 2016 - Nov 2026, but the derived fields need
    lookbacks: P/E history 60m, shares CAGR 36m, growth 36m. The series
    starts 60 months before the first bundle month."""
    out = []
    y, m = 2011, 12
    while (y, m) <= (2026, 11):
        out.append(f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def month_ends():
    """120 month-ends, Dec 2016 - Nov 2026, oldest first."""
    out = []
    y, m = 2016, 12
    while (y, m) <= (2026, 11):
        out.append(f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def add_months(datestr, n):
    y, m = int(datestr[:4]), int(datestr[5:7])
    m += n
    while m > 12:
        y, m = y + 1, m - 12
    while m < 1:
        y, m = y - 1, m + 12
    return f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


def sec_get_json(url):
    """GET JSON from SEC (handles gzip). Raises on failure."""
    req = urllib.request.Request(url, headers=SEC_UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8"))


def cache_path(name):
    return os.path.join(CACHE, name)


def load_cache(name):
    p = cache_path(name)
    if os.path.exists(p):
        try:
            return json.load(open(p))
        except (json.JSONDecodeError, OSError):
            # Corrupt / truncated cache (a previous run was killed mid-write).
            # Delete it and treat as a miss so the caller re-fetches.
            try:
                os.remove(p)
            except OSError:
                pass
            return None
    return None


def save_cache(name, obj):
    # Atomic write: a killed run must never leave a truncated cache file.
    # tmp name is PID-suffixed: two concurrent builder runs must not share
    # one tmp path (a shared tmp crashed the Dec 12 re-run with
    # FileNotFoundError when the other run renamed it first).
    p = cache_path(name)
    tmp = p + f".tmp.{os.getpid()}"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, p)


def write_json_atomic(path, obj):
    # Same atomic-write rule for bundles and inventory. PID-suffixed tmp:
    # two concurrent builder runs must not share one tmp path.
    tmp = path + f".tmp.{os.getpid()}"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)


# ---------------------------------------------------------------- prices
def load_prices():
    """Daily closes + dividends for all tickers + context series, cached.

    Returns dict ticker -> {"close": {date: price}, "div": [(date, amt)]}.
    Context: WTI (CL=F) and SOX (^SOX) daily closes, TSM quarterly revenue.
    """
    cached = load_cache("prices.json")
    if cached is not None:
        return cached
    import yfinance as yf
    import pandas as pd
    data = {}
    syms = TICKERS + ["CL=F", "^SOX"]
    print("yfinance: downloading daily prices 2014-12-01..2026-11-30 ...",
          flush=True)
    df = yf.download(syms, start="2014-12-01", end="2026-12-01",
                     auto_adjust=False, progress=False)["Close"]
    for s in syms:
        key = "WTI" if s == "CL=F" else ("SOX" if s == "^SOX" else s)
        ser = df[s].dropna()
        data[key] = {"close": {str(d.date()): float(v)
                               for d, v in ser.items()}}
    for t in TICKERS:
        tk = yf.Ticker(t)
        div = tk.dividends
        # yfinance closes AND dividends are split-adjusted. Un-adjust both
        # to actual traded dollars: EDGAR fundamentals are as-reported
        # (pre-split), so the price must be the actual price the agent
        # would have seen. factor(d) = product of split ratios after d.
        splits = tk.splits
        factors = []
        if splits is not None and len(splits):
            for sd, ratio in splits.items():
                factors.append((str(sd.date()), float(ratio)))
        factors.sort()

        def unadj(d, v):
            f = 1.0
            for sd, ratio in factors:
                if sd > d:
                    f *= ratio
            return v * f

        data[t]["close"] = {d: unadj(d, v)
                            for d, v in data[t]["close"].items()}
        data[t]["div"] = [[d, unadj(d, v)] for d, v in div.items()
                          if str(d.date()) <= "2026-11-30"]
        data[t]["splits"] = factors
    # TSM quarterly revenue (proxy for the NVDA cycle signal; monthly
    # revenue is not available free - TSMC IR page is bot-blocked, 403).
    # yfinance only carries ~6 quarters, so this is None for most months.
    try:
        qf = yf.Ticker("TSM").quarterly_financials
        rev = {}
        row = next((r for r in ("Operating Revenue", "Total Revenue")
                    if r in qf.index), None)
        if row:
            for col in qf.columns:
                v = qf.loc[row, col]
                if v == v:  # skip NaN
                    rev[str(col.date())] = float(v)
        data["TSM_QREV"] = rev
    except Exception as e:
        print("TSM quarterly revenue unavailable:", e, flush=True)
        data["TSM_QREV"] = {}
    save_cache("prices.json", data)
    return data

# ------------------------------------------------------- EDGAR companyfacts
def load_companyfacts(t):
    """companyfacts JSON for a ticker, cached locally (not committed)."""
    name = f"companyfacts_{t}.json"
    cached = load_cache(name)
    if cached is not None:
        return cached
    url = ("https://data.sec.gov/api/xbrl/companyfacts/"
           f"CIK{CIK[t]}.json")
    print(f"EDGAR companyfacts {t} ...", flush=True)
    d = None
    for attempt in range(3):
        try:
            d = sec_get_json(url)
            break
        except Exception as e:
            print(f"  {t} companyfacts attempt {attempt + 1}/3 failed ({e})",
                  flush=True)
            if attempt < 2:
                time.sleep(10 * (attempt + 1))
    if d is None:
        raise RuntimeError(f"companyfacts {t} failed after 3 attempts")
    save_cache(name, d)
    return d


def _fiscal_year_end(facts, tags):
    """Most common fiscal year-end MONTH among fp=FY points; default 12.

    Only the month is used: the year-end DAY varies (NVDA's is the
    last Sunday in January), so a (month, day) comparison mis-groups
    the Q4 point into the next fiscal year."""
    from collections import Counter
    c = Counter()
    for edgar_tag in tags:
        entry = facts.get("facts", {}).get("us-gaap", {}).get(edgar_tag)
        if not entry:
            continue
        for plist in (entry.get("units") or {}).values():
            for p in plist:
                if p.get("fp") == "FY" and p.get("end"):
                    c[int(p["end"][5:7])] += 1
    if not c:
        return 12
    return c.most_common(1)[0][0]


def _derived_fy(end, fy_month):
    """Fiscal year of a period end, from the year-end month.

    The companyfacts `fy` field is unreliable (CAT's NetIncomeLoss
    carries fy 2009-2011 for points ending as late as 2025); the
    period end date is the ground truth. A point ending in the
    year-end month is the Q4 of the fiscal year ending that month."""
    y, m = int(end[:4]), int(end[5:7])
    if m > fy_month:
        return y + 1
    return y


def quarterly_series(facts, tag):
    """Quarterly (quarter_end, filed, value) for a tag, Q1-Q4.

    Flow tags: a 10-Q reports YEAR-TO-DATE figures, and a 10-Q point can
    appear twice (standalone 3-month and YTD) with identical
    (end, filed, form, fy, fp). Resolution per fiscal year, using the
    accounting identity YTD = sum of standalone quarters so far:
      Q1 = YTD(Q1); Q2 = YTD(Q2) - Q1; Q3 = YTD(Q3) - (Q1+Q2);
      Q4 = annual - (Q1+Q2+Q3).
    When two values share a (fy, fp, end), the YTD is the one whose
    difference from the other equals the prior standalone sum.
    The 10-K's comparative quarterly points (filed a year later) are
    ignored: the derived values are available earlier and identical.
    For a fiscal year, the Q1/Q2/Q3/FY point taken is the one with the
    LATEST end date (comparatives from later filings have earlier ends).
    Balance tags: point-in-time, earliest filed per quarter-end.
    Earliest-filed wins throughout: no restatements.
    Fiscal years are DERIVED from the period end date and the
    company's fiscal year-end (see _derived_fy), not read from the
    companyfacts `fy` field, which is stale/wrong for several names.
    Candidate tags are merged in priority order: for one
    (fiscal year, quarter, end) only the highest-priority tag's
    points are kept, so overlapping tags never fight the YTD
    resolution. A fiscal year whose FY (annual) point is missing
    still yields its Q1-Q3 standalone values; only Q4 is lost."""
    tags = TAG[tag]
    fy_month = _fiscal_year_end(facts, tags)
    # Merge candidate tags; dedupe by (derived fy, fp, end) keeping
    # only the highest-priority tag's points for each key.
    raw = []  # (tag_idx, end, filed, val, fp)
    for idx, edgar_tag in enumerate(tags):
        entry = facts.get("facts", {}).get("us-gaap", {}).get(edgar_tag)
        if not entry:
            continue
        units = entry.get("units") or {}
        pref = ["USD", "USD/shares", "shares", "pure"]
        key = next((k for k in pref if k in units), None)
        if key is None:
            key = next(iter(units), None)
        if key is None:
            continue
        for p in units[key]:
            if not p.get("end") or not p.get("filed") or p.get("val") is None:
                continue
            raw.append((idx, p["end"], p["filed"], float(p["val"]),
                        p.get("fp")))
    if not raw:
        return []
    # Dedupe by (derived fy, fp, end): keep the points from the
    # earliest filing for that key (the original 10-Q/10-K, not a
    # comparative filed years later); break ties by tag priority.
    # A single (tag, filed) can still hold two values (standalone vs
    # YTD) -- both are kept for the identity resolution below.
    best = {}
    for idx, end, filed, val, fp in raw:
        k = (_derived_fy(end, fy_month), fp, end)
        cur = best.get(k)
        if cur is None or (filed, idx) < cur:
            best[k] = (filed, idx)
    pts = []
    for idx, end, filed, val, fp in raw:
        k = (_derived_fy(end, fy_month), fp, end)
        if (filed, idx) == best[k]:
            pts.append((end, filed, val,
                        _derived_fy(end, fy_month), fp))
    if not pts:
        return []
    if tag in BALANCE_TAGS:
        by_end = {}
        for (end, filed, val, fy, fp) in pts:
            if end not in by_end or filed < by_end[end][1]:
                by_end[end] = (end, filed, val)
        return sorted(by_end.values(), key=lambda x: x[0])
    # flow tags: group by (fy, fp, end) -> earliest filed + distinct vals
    groups = {}
    for (end, filed, val, fy, fp) in pts:
        k = (fy, fp, end)
        if k not in groups or filed < groups[k][0]:
            groups[k] = (filed, {val})
        elif filed == groups[k][0]:
            groups[k][1].add(val)
    by_fy = {}
    for (fy, fp, end), (filed, vals) in groups.items():
        by_fy.setdefault(fy, {})[(fp, end)] = (filed, vals)
    out = []
    for fy in sorted(by_fy, key=lambda f: (f is None, str(f))):
        d = by_fy[fy]

        def qpoint(q):
            cands = [(end, filed, vals)
                     for (fp, end), (filed, vals) in d.items() if fp == q]
            if not cands:
                return None
            # Latest end; among equal ends the earliest filing (the
            # original, not a comparative filed years later).
            max_end = max(c[0] for c in cands)
            return min((c for c in cands if c[0] == max_end),
                       key=lambda c: c[1])

        prior = 0.0
        resolved = {}
        ok = True
        for q in ("Q1", "Q2", "Q3"):
            qp = qpoint(q)
            if qp is None:
                ok = False
                break
            end, filed, vals = qp
            if len(vals) == 1:
                ytd = next(iter(vals))
                standalone = ytd - prior
            else:
                # Two or more distinct values at one filed date
                # (standalone vs YTD, plus restatements). Pick the
                # ordered pair (standalone, ytd) that best satisfies
                # ytd - prior == standalone.
                best = None
                for s in vals:
                    for y in vals:
                        if s == y:
                            continue
                        err = abs((y - prior) - s)
                        if best is None or err < best[0]:
                            best = (err, s)
                standalone = best[1]
            resolved[q] = (end, filed, standalone)
            prior += standalone
        if not ok:
            continue
        fy_cands = [(end, filed, vals)
                    for (fp, end), (filed, vals) in d.items() if fp == "FY"]
        for q in ("Q1", "Q2", "Q3"):
            out.append(resolved[q])
        if not fy_cands:
            # Annual point missing: Q1-Q3 standalone values are still
            # good; only Q4 is lost for this fiscal year.
            continue
        fy_cands.sort()
        # Latest end; among equal ends the earliest filing (the original
        # 10-K, not a comparative filed years later).
        ann_end = max(c[0] for c in fy_cands)
        ann_end, ann_filed, ann_vals = min(
            (c for c in fy_cands if c[0] == ann_end), key=lambda c: c[1])
        # The FY group can hold TWO values at the same filed date: the
        # annual total and the Q4 standalone (the 10-K reports both).
        # Resolve by the identity annual = Q1+Q2+Q3+Q4.
        if len(ann_vals) == 1:
            annual = next(iter(ann_vals))
            q4 = annual - prior
        else:
            # Two or more distinct values (annual total vs Q4
            # standalone, plus restatements). Pick the ordered pair
            # (q4, annual) that best satisfies prior + q4 == annual.
            best = None
            for cand_q4 in ann_vals:
                for cand_ann in ann_vals:
                    if cand_q4 == cand_ann:
                        continue
                    err = abs((prior + cand_q4) - cand_ann)
                    if best is None or err < best[0]:
                        best = (err, cand_q4, cand_ann)
            _, q4, annual = best
        out.append((ann_end, ann_filed, q4))
    out.sort(key=lambda x: x[0])
    return out


def ttm_at(qseries, cutoff):
    """Sum of the last 4 quarterly values with filed <= cutoff.

    Returns (value, last_end) or (None, None) if fewer than 4 quarters."""
    avail = [q for q in qseries if q[1] <= cutoff]
    if len(avail) < 4:
        return None, None
    last4 = avail[-4:]
    return sum(q[2] for q in last4), last4[-1][0]


def latest_at(qseries, cutoff):
    """Latest value with filed <= cutoff. Returns (value, end) or (None, None)."""
    avail = [q for q in qseries if q[1] <= cutoff]
    if not avail:
        return None, None
    return avail[-1][2], avail[-1][0]


# ------------------------------------------------------- yfinance fallback
YF_MAP = {
    "revenue": ("financials", "Total Revenue"),
    "net_income": ("financials", "Net Income"),
    "eps_diluted": ("financials", "Diluted EPS"),
    "gross_profit": ("financials", "Gross Profit"),
    "cash": ("balance_sheet", "Cash And Cash Equivalents"),
    "lt_debt": ("balance_sheet", "Long Term Debt"),
    "cur_debt": ("balance_sheet", "Current Debt"),
    "inventory": ("balance_sheet", "Inventory"),
    "shares": ("balance_sheet", "Ordinary Shares Number"),
    "ocf": ("cashflow", "Operating Cash Flow"),
    "capex": ("cashflow", "Capital Expenditure"),
    "equity": ("balance_sheet", "Stockholders Equity"),
}


def load_yf_quarterly(t):
    """yfinance quarterly statements as {row: {date: value}}, cached."""
    name = f"yf_quarterly_{t}.json"
    cached = load_cache(name)
    if cached is not None:
        return cached
    import yfinance as yf
    tk = yf.Ticker(t)
    out = {}
    for attr in ("quarterly_financials", "quarterly_cashflow",
                 "quarterly_balance_sheet"):
        try:
            df = getattr(tk, attr)
            for row in df.index:
                out.setdefault(attr, {})[str(row)] = {
                    str(c.date()): (float(v) if v == v else None)
                    for c, v in df.loc[row].items()}
        except Exception as e:
            print(f"yfinance {t} {attr} failed: {e}", flush=True)
    save_cache(name, out)
    return out


def yf_ttm_at(t, tag, cutoff):
    """TTM (flow) or latest (balance) value from yfinance at cutoff."""
    if tag == "dps":
        return None, None  # dividends come from the price loader
    q = load_yf_quarterly(t)
    attr, row = YF_MAP.get(tag, (None, None))
    if attr is None:
        return None, None
    series = q.get(attr, {}).get(row, {})
    pts = sorted((d, v) for d, v in series.items()
                 if v is not None and d <= cutoff)
    if not pts:
        return None, None
    if tag in BALANCE_TAGS:
        return pts[-1][1], pts[-1][0]
    if len(pts) < 4:
        return None, None
    return sum(v for _, v in pts[-4:]), pts[-1][0]


def monthly_fundamentals(t):
    """Point-in-time monthly series for one ticker.

    Returns {month_end: {tag: (value, end, source)}} where source is
    'edgar' or 'yfinance'. A tag falls back to yfinance only when the
    EDGAR series is missing or stale (>9 months since the last filing)."""
    facts = load_companyfacts(t)
    qs = {tag: quarterly_series(facts, tag) for tag in TAG}
    months = series_months()
    out = {}
    for m in months:
        row = {}
        for tag in TAG:
            val, end = (ttm_at(qs[tag], m) if tag in FLOW_TAGS
                        else latest_at(qs[tag], m))
            src = "edgar"
            if val is None:
                val, end = yf_ttm_at(t, tag, m)
                src = "yfinance"
            elif tag in FLOW_TAGS:
                # staleness: no filing in the last 3 quarters
                _, last_end = ttm_at(qs[tag], m)
                if last_end and last_end < add_months(m, -9):
                    v2, e2 = yf_ttm_at(t, tag, m)
                    if v2 is not None:
                        val, end, src = v2, e2, "yfinance"
            elif tag in BALANCE_TAGS:
                _, last_end = latest_at(qs[tag], m)
                if last_end and last_end < add_months(m, -9):
                    v2, e2 = yf_ttm_at(t, tag, m)
                    if v2 is not None:
                        val, end, src = v2, e2, "yfinance"
            if tag == "capex" and val is not None:
                val = abs(val)  # yfinance reports capex as negative
            if val is not None:
                row[tag] = (val, end, src)
        # TTM dividends per share from the actual dividend history
        # (yfinance dividends are by ex-date; point-in-time by payment).
        out[m] = row
    return out

# ------------------------------------------------------------------- 8-Ks
def load_8k(t, year):
    """All 8-Ks for a ticker in a calendar year (FTS, ciks-only).

    The `q` name phrase is deliberately NOT sent: it undercounts
    (NVDA 2017: 0 with q, 10 without; META 2017: 0, 7 without).
    Cached per (ticker, year); not committed."""
    name = f"8k_{t}_{year}.json"
    cached = load_cache(name)
    if cached is not None:
        return cached
    out = []
    total = None
    start = 0
    failed = False
    while True:
        url = ("https://efts.sec.gov/LATEST/search-index"
               f"?dateRange=custom&startdt={year}-01-01&enddt={year}-12-31"
               f"&forms=8-K&ciks={CIK[t]}&size=100&from={start}")
        # FTS returns HTTP 500 intermittently (PG 2019 did this in the
        # coverage counts). Retry, then degrade to a gap — never kill
        # the whole build over one (ticker, year).
        d = None
        for attempt in range(3):
            try:
                d = sec_get_json(url)
                break
            except Exception as e:
                print(f"  {t} {y}: 8-K fetch attempt {attempt + 1}/3 failed ({e})",
                      flush=True)
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
        if d is None:
            failed = True
            print(f"  {t} {y}: 8-K fetch failed after 3 attempts; gap recorded",
                  flush=True)
            break
        hits = d.get("hits", {})
        if total is None:
            total = hits.get("total", {}).get("value", 0)
        for h in hits.get("hits", []):
            s = h.get("_source", {})
            # FTS field names (verified live 2026-12-12 on AMZN 2017):
            # file_date, items (already a list), adsh (accession),
            # file_description, form (8-K or 8-K/A).
            items = s.get("items") or []
            if isinstance(items, str):
                items = [i.strip() for i in items.split(",") if i.strip()]
            out.append({
                "file_date": s.get("file_date") or "",
                "form": s.get("form") or "",
                "items": items,
                "accession": s.get("adsh") or "",
                "description": (s.get("file_description") or "")[:200],
            })
        start += 100
        if len(out) >= (total or 0) or not hits.get("hits"):
            break
        time.sleep(0.3)
    if not failed:
        save_cache(name, out)
    return out


def load_all_8k(t):
    """8-Ks for a ticker, 2016-2026, sorted by file_date.

    2016 is included: the Dec 2016 / early-2017 bundles' trailing-12m
    window reaches back into 2016."""
    allk = []
    for y in range(2016, 2027):
        allk.extend(load_8k(t, y))
        time.sleep(0.25)
    allk.sort(key=lambda x: x["file_date"])
    return allk


# ------------------------------------------------------------------ GDELT
# GDELT cache semantics (Dec 12, 2026 fix — the old code cached failures
# permanently: 71 of 73 cache files were rate_limited/failed and never
# retried, which is why pass 2 fetched 0 of 2,259 candidate months).
# Fetched news is cached forever (a past month's press never changes);
# a 429 is cached 24h (day-scale limit, retrying sooner is pointless);
# any other failure is cached 1h. Old-format entries without a timestamp
# are treated as expired and re-fetched.
GDELT_REQUEST_DELAY_S = 12     # throttle between real requests only
GDELT_RATE_LIMIT_RETRY_S = 86400
GDELT_FAILED_RETRY_S = 3600


def gdelt_fetch(t, month_end):
    """GDELT artlist for a ticker, trailing 90 days to month_end.

    Returns (status, articles). status: fetched | rate_limited | failed.
    The query's enddatetime filters on PUBLICATION date (validated
    2026-12-12); seendate is the ingestion date (~1 day lag) and is
    recorded, not used as a filter. One request per 12s, one 30s retry
    on 429. Cached per (ticker, month) in data/cache/gdelt_*.json
    (git-lfs, see module docstring). The 12s throttle applies only
    after a real HTTP request, never on a cache hit — re-runs over
    cached months are fast instead of sleeping 12s per candidate."""
    import datetime
    name = f"gdelt_{t}_{month_end[:7]}.json"
    cached = load_cache(name)
    if isinstance(cached, dict):
        if cached.get("status") == "fetched":
            return cached["status"], cached.get("articles") or []
        retry_after = cached.get("retry_after_s")
        cached_at = cached.get("cached_at")
        if retry_after is not None and cached_at is not None:
            if time.time() < cached_at + retry_after:
                # Fresh failure: return it without spending a request.
                return cached["status"], cached.get("articles") or []
        # Expired failure (or old format without a timestamp): re-fetch.
    m = datetime.date(int(month_end[:4]), int(month_end[5:7]),
                      int(month_end[8:10]))
    start = m - datetime.timedelta(days=89)
    q = urllib.parse.quote(f'"{GDELT_NAME[t]}"')
    url = ("https://api.gdeltproject.org/api/v2/doc/doc"
           f"?query={q}&mode=artlist&format=json&maxrecords=50"
           f"&startdatetime={start:%Y%m%d}000000"
           f"&enddatetime={m:%Y%m%d}235959&sort=datedesc")
    status, articles = "failed", []
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=GDELT_UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            articles = [{"seendate": a.get("seendate") or "",
                         "title": (a.get("title") or "")[:200],
                         "domain": a.get("domain") or ""}
                        for a in (d.get("articles") or [])]
            status = "fetched"
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 0:
                time.sleep(30)
                continue
            status = "rate_limited" if e.code == 429 else "failed"
            break
        except Exception:
            time.sleep(5)
            status = "failed"
            break
    now = time.time()
    if status == "fetched":
        save_cache(name, {"status": status, "articles": articles,
                          "cached_at": now})
    elif status == "rate_limited":
        save_cache(name, {"status": status, "articles": [],
                          "cached_at": now,
                          "retry_after_s": GDELT_RATE_LIMIT_RETRY_S})
    else:
        save_cache(name, {"status": status, "articles": [],
                          "cached_at": now,
                          "retry_after_s": GDELT_FAILED_RETRY_S})
    time.sleep(GDELT_REQUEST_DELAY_S)
    return status, articles


# ---------------------------------------------------------- bundle assembly
def monthly_closes(prices, t):
    """{month_end: close} for a ticker (last trading day <= month-end).

    Covers the series months (Dec 2011 onward) so the lookbacks work."""
    closes = sorted(prices[t]["close"].items())
    out = {}
    for m in series_months():
        c = None
        for d, v in closes:
            if d <= m:
                c = v
            else:
                break
        out[m] = c
    return out


def stage_30w(daily, month_end):
    """Weinstein stage from weekly (W-FRI) closes, MA30, 10w slope.

    Rising if slope > 0.5% (canonical stage_check.py rule). Context only;
    the Lynch SPEC does not gate BUYs on stage."""
    import datetime
    days = sorted((d, v) for d, v in daily.items() if d <= month_end)
    if len(days) < 40:
        return None
    # weekly closes: last trading day of each ISO week (Fri or earlier)
    weekly = {}
    for d, v in days:
        dt = datetime.date.fromisoformat(d)
        # week ending Friday
        fri = dt + datetime.timedelta(days=(4 - dt.weekday()) % 7)
        weekly[fri.isoformat()] = v
    w = sorted(weekly.items())
    if len(w) < 31:
        return None
    closes = [v for _, v in w]
    ma30 = sum(closes[-30:]) / 30
    ma30_10w = sum(closes[-40:-10]) / 30
    slope = ma30 / ma30_10w - 1 if ma30_10w else 0.0
    price = closes[-1]
    if price > ma30 and slope > 0.005:
        return "stage_2"
    if price > ma30:
        return "stage_3"
    if slope > 0.005:
        return "late_stage_3_to_4"
    return "stage_4"


def pct(a, b):
    if a is None or b is None or b == 0:
        return None
    return a / b - 1


def median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def percentile(xs, p):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    i = min(len(xs) - 1, max(0, int(p * len(xs))))
    return xs[i]


def build_name(t, m, ctx):
    """Per-name bundle entry at month-end m. ctx carries all series."""
    prices, fund, mclose, eightk = (ctx["prices"], ctx["fund"],
                                    ctx["mclose"], ctx["eightk"])
    f = fund[t]  # {month_end: {tag: (val, end, src)}}
    row = f.get(m, {})
    g = lambda tag: row.get(tag, (None, None, None))[0]
    src = lambda tag: row.get(tag, (None, None, None))[2]

    close = mclose[t].get(m)
    daily = prices[t]["close"]
    days = sorted((d, v) for d, v in daily.items() if d <= m)
    if close is None:
        return None
    # price context
    last252 = [v for _, v in days[-252:]]
    hi52 = max(last252) if last252 else None
    ma200 = (sum(v for _, v in days[-200:]) / min(200, len(days))
             if days else None)
    ret_1y = pct(close, mclose[t].get(add_months(m, -12)))
    ret_3y = pct(close, mclose[t].get(add_months(m, -36)))

    # TTM series helpers (point-in-time: each month's value is as known then)
    def ttm(tag, mm):
        return f.get(mm, {}).get(tag, (None, None, None))[0]

    ttm_eps = g("eps_diluted")
    ttm_eps_1y = ttm("eps_diluted", add_months(m, -12))
    eps_yoy = pct(ttm_eps, ttm_eps_1y) if ttm_eps and ttm_eps_1y else None
    # sustainable growth: median of the last 3 annual TTM-EPS growth rates
    growths = []
    for back in (0, 12, 24):
        mm = add_months(m, -back)
        a = ttm("eps_diluted", mm)
        b = ttm("eps_diluted", add_months(mm, -12))
        if a is not None and b not in (None, 0):
            growths.append(a / b - 1)
    growth_sust = median(growths) if growths else None
    growth_spike = any(x > 0.5 for x in growths)

    pe = close / ttm_eps if ttm_eps and ttm_eps > 0 else None
    # P/E history over the trailing 60 month-ends
    pe_hist = []
    for back in range(0, 60):
        mm = add_months(m, -back)
        e = ttm("eps_diluted", mm)
        c = mclose[t].get(mm)
        if e and e > 0 and c:
            pe_hist.append(c / e)
    pe_med = median(pe_hist)
    pe_p40 = percentile(pe_hist, 0.40)

    # dividends: TTM DPS from the actual dividend history (ex-date <= m)
    divs = prices[t].get("div", [])
    ttm_dps = sum(a for d, a in divs if add_months(m, -12) < d <= m)
    dps_1y = sum(a for d, a in divs
                 if add_months(m, -24) < d <= add_months(m, -12))
    div_yield = ttm_dps / close if close else None
    payout = ttm_dps / ttm_eps if ttm_eps and ttm_eps > 0 else None
    # dividend-cut tests on the TTM DPS series
    dps_series = []
    for back in range(0, 60, 12):
        mm = add_months(m, -back)
        dps_series.append(sum(a for d, a in divs
                              if add_months(mm, -12) < d <= mm))
    div_cut_12m = (ttm_dps < dps_1y * 0.99) if dps_1y else False
    div_cut_5y = (ttm_dps < max(dps_series) * 0.98) if dps_series else False

    cash = g("cash")
    lt_debt = g("lt_debt") or 0
    cur_debt = g("cur_debt") or 0
    total_debt = (lt_debt + cur_debt) if (g("lt_debt") is not None or
                                          g("cur_debt") is not None) else None
    net_cash = cash - total_debt if cash is not None and total_debt is not None else None
    equity = g("equity")
    dte = total_debt / equity if total_debt is not None and equity else None
    debt_1y = ttm("lt_debt", add_months(m, -12)) or 0
    debt_1y += ttm("cur_debt", add_months(m, -12)) or 0
    debt_yoy = pct(total_debt, debt_1y) if total_debt is not None and debt_1y else None

    inv = g("inventory")
    inv_1y = ttm("inventory", add_months(m, -12))
    inv_yoy = pct(inv, inv_1y) if inv is not None and inv_1y else None
    rev = g("revenue")
    rev_1y = ttm("revenue", add_months(m, -12))
    rev_yoy = pct(rev, rev_1y) if rev is not None and rev_1y else None
    inv_minus_rev = ((inv_yoy - rev_yoy) * 100
                     if inv_yoy is not None and rev_yoy is not None else None)

    ocf = g("ocf")
    capex = g("capex")
    fcf = ocf - capex if ocf is not None and capex is not None else None
    ni = g("net_income")
    fcf_to_ni = fcf / ni if fcf is not None and ni else None
    gp = g("gross_profit")
    gm = gp / rev if gp is not None and rev else None
    shares = g("shares")
    shares_3y = ttm("shares", add_months(m, -36))
    shares_cagr = ((shares / shares_3y) ** (1 / 3) - 1
                   if shares and shares_3y else None)

    peg = pe / (growth_sust * 100) if pe and growth_sust and growth_sust > 0 else None
    peg_div = (pe / ((growth_sust * 100) + (div_yield * 100))
               if pe and growth_sust and growth_sust > 0 and div_yield is not None else None)

    # TSM quarterly revenue YoY (proxy; latest quarter reported by m)
    tsm = ctx["tsm_qrev"]
    tsm_yoy = None
    qdates = sorted(d for d in tsm if d <= m)
    if len(qdates) >= 5:
        cur, prev = tsm[qdates[-1]], tsm[qdates[-5]]
        if prev:
            tsm_yoy = cur / prev - 1
    # hyperscaler capex TTM (for the NVDA/AVGO cycle read)
    hs_capex = {}
    for h in ("MSFT", "GOOGL", "AMZN", "META"):
        hs_capex[h] = (fund.get(h, {}).get(m, {})
                       .get("capex", (None, None, None))[0])

    # classification (SPEC section 3, deterministic)
    if t in CYCLICAL:
        category, cat_rule = "cyclical", "fixed cyclical set"
    elif (ni is not None and ni <= 0) or (eps_yoy is not None and eps_yoy <= -0.5):
        category, cat_rule = "turnaround", "TTM NI <= 0 or EPS down >= 50%"
    else:
        ncps = net_cash / shares if net_cash is not None and shares else None
        asset_flag = ncps is not None and close and ncps >= 0.5 * close
        if growth_sust is None:
            category, cat_rule = "stalwart", "no growth series; mature default"
        elif growth_sust >= 0.20:
            category, cat_rule = "fast_grower", "sustainable growth >= 20%"
        elif growth_sust >= 0.10:
            trend_up = growths and growths[0] > growth_sust
            category = "fast_grower" if trend_up else "stalwart"
            cat_rule = "growth 10-20%, trend " + ("rising" if trend_up else "flat/falling")
        elif growth_sust >= 0.05:
            category, cat_rule = "stalwart", "growth 5-10%"
        elif div_yield and div_yield >= 0.02:
            category, cat_rule = "slow_grower", "growth < 5%, yield >= 2%"
        else:
            category, cat_rule = "stalwart", "growth < 5%, yield < 2%"
        if asset_flag and growth_sust is not None and growth_sust <= 0:
            category, cat_rule = "asset_play", "net cash/share >= 50% of price, no growth"

    # 8-Ks, trailing 12 months
    news_8k = [k for k in eightk[t] if add_months(m, -12) < k["file_date"] <= m]

    gaps = []
    if t in ("AVGO", "LIN") and m < "2018-01-01":
        gaps.append("8-Ks start 2018 under current CIK (predecessor entity)")
    if t in BANKS:
        gaps.append("debt/inventory n/a for banks (funding, not corporate leverage)")
    gaps.append("insider buying/selling and institutional ownership not in bundle")
    fallbacks = [tag for tag in TAG if src(tag) == "yfinance"]
    if fallbacks:
        gaps.append("yfinance fallback fields: " + ",".join(fallbacks))

    return {
        "category": category,
        "category_rule": cat_rule,
        "price": {
            "close": close,
            "pct_from_52w_high": pct(close, hi52),
            "ret_1y_pct": ret_1y,
            "ret_3y_pct": ret_3y,
            "vs_200d_ma_pct": pct(close, ma200),
            "stage_30w": stage_30w(daily, m),
        },
        "fundamentals": {
            "ttm_eps": ttm_eps,
            "ttm_eps_yoy_pct": eps_yoy,
            "growth_sustainable_pct": growth_sust,
            "growth_3y": growths,
            "growth_spike": growth_spike,
            "pe_ttm": pe,
            "pe_5y_median": pe_med,
            "pe_5y_p40": pe_p40,
            "peg": peg,
            "peg_div_adj": peg_div,
            "div_yield_pct": div_yield,
            "payout_pct": payout,
            "div_cut_last_5y": div_cut_5y,
            "div_cut_last_12m": div_cut_12m,
            "cash": cash,
            "total_debt": total_debt,
            "net_cash": net_cash,
            "debt_to_equity": dte,
            "debt_yoy_pct": debt_yoy,
            "inventory": inv,
            "inventory_yoy_pct": inv_yoy,
            "revenue_ttm": rev,
            "revenue_yoy_pct": rev_yoy,
            "inv_minus_rev_pp": inv_minus_rev,
            "fcf_ttm": fcf,
            "net_income_ttm": ni,
            "fcf_to_ni": fcf_to_ni,
            "shares_cagr_3y_pct": shares_cagr,
            "gross_margin_pct": gm,
            "eps_down_20pct": bool(eps_yoy is not None and eps_yoy <= -0.20),
            "ni_negative": bool(ni is not None and ni <= 0),
            "tsm_rev_yoy_pct": tsm_yoy,
            "hyperscaler_capex": hs_capex,
        },
        "news_8k": news_8k,
        "news_gdelt": {"status": "not_fetched",
                       "status_reason": "pass 2 not run yet",
                       "articles": []},
        "coverage": {
            "fundamentals_asof": row.get("revenue", (None, None, None))[1],
            "last_report_date": row.get("revenue", (None, None, None))[1],
            "gaps": gaps,
            "field_sources": {tag: src(tag) for tag in TAG if src(tag)},
        },
    }


def gdelt_candidate(entry):
    """SPEC section 7 pre-screen: PEG <= 1.5, or P/E <= own 5y median,
    or the cyclical trough condition."""
    f = entry["fundamentals"]
    if f["peg_div_adj"] is not None and f["peg_div_adj"] <= 1.5:
        return True
    if (f["pe_ttm"] is not None and f["pe_5y_median"] is not None
            and f["pe_ttm"] <= f["pe_5y_median"]):
        return True
    if entry["category"] == "cyclical" and f["eps_down_20pct"]:
        return True
    return False


def bundle_path(m):
    return os.path.join(BUNDLES, m[:7] + ".json")


def latest_close(series, date):
    """Value at the latest date <= date (None if none)."""
    best = None
    for d, v in sorted(series.items()):
        if d <= date:
            best = v
        else:
            break
    return best


def write_inventory():
    inv = {}
    for m in month_ends():
        p = bundle_path(m)
        if not os.path.exists(p):
            continue
        b = json.load(open(p))
        gd = {}
        n8k = 0
        for t, e in b["names"].items():
            gd[t] = e["news_gdelt"]["status"]
            n8k += len(e["news_8k"])
        inv[m[:7]] = {
            "file": os.path.basename(p),
            "size_kb": round(os.path.getsize(p) / 1024, 1),
            "n_names": len(b["names"]),
            "n_8k_total": n8k,
            "gdelt_status": gd,
            "gdelt_fetched": sum(1 for s in gd.values() if s == "fetched"),
            "gdelt_candidates": sum(
                1 for e in b["names"].values() if gdelt_candidate(e)),
        }
    write_json_atomic(os.path.join(BUNDLES, "inventory.json"), inv)
    return inv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--skip-gdelt", action="store_true")
    ap.add_argument("--gdelt-only", action="store_true")
    ap.add_argument("--tickers", default="")
    args = ap.parse_args()
    tickers = (args.tickers.split(",") if args.tickers else TICKERS)
    months = month_ends()
    if args.only:
        months = [m for m in months if m.startswith(args.only)]
    if args.months:
        months = months[:args.months]
    if not months:
        print("no months selected")
        return

    prices = load_prices()
    ctx = {"prices": prices, "fund": {}, "mclose": {}, "eightk": {},
           "tsm_qrev": prices.get("TSM_QREV", {})}
    for t in TICKERS:
        ctx["mclose"][t] = monthly_closes(prices, t)
    for t in tickers:
        ctx["fund"][t] = monthly_fundamentals(t)
    for t in tickers:
        ctx["eightk"][t] = load_all_8k(t)

    if not args.gdelt_only:
        import datetime
        for m in months:
            p = bundle_path(m)
            if os.path.exists(p) and not args.tickers:
                print(f"{m[:7]}: exists, skip", flush=True)
                continue
            names = {}
            for t in tickers:
                e = build_name(t, m, ctx)
                if e is not None:
                    names[t] = e
            wti = prices["WTI"]["close"]
            sox = prices["SOX"]["close"]
            wclose = latest_close(wti, m)
            sclose = latest_close(sox, m)
            w3 = latest_close(wti, add_months(m, -3))
            s3 = latest_close(sox, add_months(m, -3))
            bundle = {
                "month_end": m,
                "cutoff": m + "T23:59:59",
                "built_at": datetime.datetime.now(datetime.UTC).isoformat(),
                "builder": "build_bundles.py",
                "sources": ["yfinance prices/dividends",
                            "EDGAR companyfacts",
                            "EDGAR FTS 8-Ks (ciks-only)",
                            "GDELT artlist (tier 2, best-effort)"],
                "context": {
                    "wti_close": wclose,
                    "wti_3m_change_pct": pct(wclose, w3),
                    "sox_close": sclose,
                    "sox_3m_change_pct": pct(sclose, s3),
                },
                "names": names,
            }
            write_json_atomic(p, bundle)
            print(f"{m[:7]}: wrote {len(names)} names, "
                  f"{sum(len(e['news_8k']) for e in names.values())} 8-Ks",
                  flush=True)
        write_inventory()

    if not args.skip_gdelt:
        # pass 2: GDELT for candidates, newest first (OOS months matter most)
        for m in sorted(months, reverse=True):
            p = bundle_path(m)
            if not os.path.exists(p):
                continue
            bundle = json.load(open(p))
            changed = False
            for t in tickers:
                e = bundle["names"].get(t)
                if e is None:
                    continue
                st = e["news_gdelt"]["status"]
                if st == "fetched":
                    continue
                if not gdelt_candidate(e):
                    if st == "not_fetched":
                        e["news_gdelt"] = {
                            "status": "not_fetched",
                            "status_reason": "fails the SPEC 7 pre-screen",
                            "articles": []}
                        changed = True
                    continue
                status, articles = gdelt_fetch(t, m)
                e["news_gdelt"] = {
                    "status": status,
                    "status_reason": ("fetched, trailing 90d to month-end"
                                      if status == "fetched"
                                      else "GDELT rate-limited/failed"),
                    "articles": articles}
                changed = True
                print(f"{m[:7]} {t}: gdelt {status} "
                      f"n={len(articles)}", flush=True)
                # No sleep here: gdelt_fetch throttles (12s) only after a
                # real HTTP request. Sleeping on cache hits made a re-run
                # over cached months take ~12s per candidate for nothing.
            if changed:
                write_json_atomic(p, bundle)
        write_inventory()
    print("done")


if __name__ == "__main__":
    main()
