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
  --skip-gdelt      pass 1 only (fundamentals + prices + 8-Ks, no GDELT fetch;
                    cached GDELT is still merged into the bundles)
  --gdelt-only      pass 2 only (GDELT for candidates, newest first)
  --tickers A,B     limit to tickers (testing only; bundles are partial)
  --force           rebuild months already in bundles/ (pass 1)

Resume: months already in bundles/ are skipped in pass 1 unless --force;
GDELT cache hits (data/cache/gdelt_*.json) are skipped in pass 2 and are
merged into pass-1 bundles, so a pass-1 rebuild never wipes fetched press.
Safe to re-run.

PRICE CONVENTION (v2, 2026-12-16 — SPEC README v2 section): bundle
price.close / entry_price is the SPLIT-ADJUSTED, DIVIDEND-UNADJUSTED close
(yfinance Close with auto_adjust=False), and EDGAR per-share data (diluted
EPS, DPS, shares outstanding) is split-adjusted to the same scale. Ratios
(P/E, PEG, yield, payout) are therefore point-in-time correct at every
month-end; the absolute price/EPS level is on the latest split scale, not
the as-traded scale of that month. The scorer uses the identical series
(auto_adjust=False) — entry price and forward returns are one series, so
returns are price returns, dividends excluded, 5 bps cost on top. (v1
mixed raw unadjusted bundle prices with dividend-adjusted scorer prices
and unadjusted EDGAR EPS: phantom split quarters, P/E off by the split
factor — Dec 13, 2026 audit.)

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
    # v2 tag additions (Dec 13, 2026 audit — stale-tag freezes):
    # NEE revenue lives in RegulatedAndUnregulatedOperatingRevenue
    # (Revenues ends 2013-09-30; the IncludingAssessedTax tag is a
    # subset, so Regulated... must outrank it); JNJ revenue is
    # SalesRevenueGoodsNet until the ASC-606 tag takes over; cash
    # switched to the RestrictedCash tag ~2018 (JPM/GE/PG/BAC/CVX);
    # lt debt: LongTermDebt is the TOTAL (incl. current) for
    # MSFT/AAPL, so LongTermDebtNoncurrent outranks it to avoid
    # double-counting DebtCurrent; CVX/XOM report noncurrent debt
    # only as LongTermDebtAndCapitalLeaseObligations.
    "revenue": ["Revenues", "SalesRevenueNet",
                "RevenueFromContractWithCustomerExcludingAssessedTax",
                "SalesRevenueGoodsNet", "SalesRevenueServicesNet",
                "RegulatedAndUnregulatedOperatingRevenue",
                "RevenueFromContractWithCustomerIncludingAssessedTax",
                "RevenuesNetOfInterestExpense"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "eps_diluted": ["EarningsPerShareDiluted"],
    "gross_profit": ["GrossProfit"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue",
             "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "lt_debt": ["LongTermDebtNoncurrent", "LongTermDebt",
                "LongTermDebtAndCapitalLeaseObligations"],
    "cur_debt": ["DebtCurrent", "LongTermDebtCurrent"],
    "inventory": ["InventoryNet"],
    # shares: cover-page count is annual-only for some names (NVDA);
    # diluted weighted-average shares are quarterly. Balance dedupe
    # prefers a standalone-quarter duration over a YTD average.
    "shares": ["CommonStockSharesOutstanding",
               "WeightedAverageNumberOfDilutedSharesOutstanding"],
    "dps": ["CommonStockDividendsPerShareDeclared"],
    "ocf": ["NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "equity": ["StockholdersEquity"],
}
FLOW_TAGS = {"revenue", "net_income", "eps_diluted", "gross_profit",
             "dps", "ocf", "capex"}
BALANCE_TAGS = {"cash", "lt_debt", "cur_debt", "inventory", "shares",
                "equity"}
# Per-share / share-count concepts: EDGAR values are as-reported, NOT
# split-adjusted. v2 divides each point by the product of split ratios
# with split date AFTER the point's filed date (a point filed after a
# split is already on the post-split scale for that split; later splits
# still apply), putting EPS/DPS/shares on the same latest-split scale
# as the split-adjusted price. Without this, Q4 = annual - (Q1+Q2+Q3)
# mixes scales across a split and fabricates phantom quarters
# (GOOGL Q4 2022 EPS -22.33, NVDA Q4 FY25 -4.49 — Dec 13, 2026 audit).
PER_SHARE_TAGS = {"eps_diluted", "dps", "shares"}
# XOM total inventory is not tagged InventoryNet after 2012-06-30; it
# is EnergyRelatedInventory + InventoryPartsAndComponentsNetOfReserves
# (2025-09-30: 23.174 + 4.064 = 27.238B, exactly yfinance Inventory).
INVENTORY_COMPONENTS = ["EnergyRelatedInventory",
                        "InventoryPartsAndComponentsNetOfReserves"]
# 8-K items that are risk-relevant on their face (SPEC v2 item-code
# table). The builder only flags them; whether one blocks a BUY is the
# agent's judgment from the item code + description + press.
RISK_8K_ITEMS = {"1.02", "1.03", "2.03", "2.04", "2.05", "2.06",
                 "3.01", "4.02", "5.02"}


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

    Returns dict ticker -> {"close": {date: price}, "div": [(date, amt)],
    "splits": [[date, ratio], ...]}.
    Context: WTI (CL=F) and SOX (^SOX) daily closes, TSM quarterly revenue.

    v2 price convention (see module docstring): closes are yfinance
    Close with auto_adjust=False = split-adjusted, dividend-UNadjusted.
    Dividends and splits as yfinance reports them (dividends are already
    split-adjusted). EDGAR per-share data is split-adjusted to match in
    quarterly_series. The scorer must use this identical series.
    Cache is prices_v2.json: v1 prices.json held raw unadjusted closes
    and must never be read by v2 code.
    """
    cached = load_cache("prices_v2.json")
    if cached is not None:
        return cached
    import yfinance as yf
    import pandas as pd
    data = {}
    syms = TICKERS + ["CL=F", "^SOX"]
    print("yfinance: downloading daily prices 2011-12-01..2026-11-30 ...",
          flush=True)
    df = yf.download(syms, start="2011-12-01", end="2026-12-01",
                     auto_adjust=False, progress=False)["Close"]
    for s in syms:
        key = "WTI" if s == "CL=F" else ("SOX" if s == "^SOX" else s)
        ser = df[s].dropna()
        data[key] = {"close": {str(d.date()): float(v)
                               for d, v in ser.items()}}
    for t in TICKERS:
        tk = yf.Ticker(t)
        div = tk.dividends
        splits = tk.splits
        factors = []
        if splits is not None and len(splits):
            for sd, ratio in splits.items():
                factors.append([str(sd.date()), float(ratio)])
        factors.sort()
        data[t]["div"] = [[str(d.date()), float(v)]
                          for d, v in div.items()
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
    save_cache("prices_v2.json", data)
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


def _duration_days(p):
    """Period length in days from start/end, or None (balance points)."""
    import datetime
    if not p.get("start") or not p.get("end"):
        return None
    try:
        return (datetime.date.fromisoformat(p["end"])
                - datetime.date.fromisoformat(p["start"])).days
    except ValueError:
        return None


def _fiscal_year_end(facts, tags):
    """Most common fiscal year-end MONTH among true annual points.

    Only the month is used: the year-end DAY varies (NVDA's is the
    last Sunday in January), so a (month, day) comparison mis-groups
    the Q4 point into the next fiscal year.
    v2: count only fp=FY points that are actually annual — 10-K form
    and, when a start date exists, duration >= 300 days. 10-K
    comparative QUARTERLY points also carry fp=FY (JNJ Q3 comparative
    end 2016-10-02 labeled FY); counting them pollutes the month vote
    and, worse, the annual resolver below."""
    from collections import Counter
    c = Counter()
    fallback = Counter()
    for edgar_tag in tags:
        entry = facts.get("facts", {}).get("us-gaap", {}).get(edgar_tag)
        if not entry:
            continue
        for plist in (entry.get("units") or {}).values():
            for p in plist:
                if p.get("fp") == "FY" and p.get("end"):
                    fallback[int(p["end"][5:7])] += 1
                    dur = _duration_days(p)
                    if (str(p.get("form") or "").startswith("10-K")
                            and (dur is None or dur >= 300)):
                        c[int(p["end"][5:7])] += 1
    c = c or fallback
    if not c:
        return 12
    return c.most_common(1)[0][0]


def _derived_fy(end, fy_month):
    """Fiscal year of a period end, from the year-end month.

    The companyfacts `fy` field is unreliable (CAT's NetIncomeLoss
    carries fy 2009-2011 for points ending as late as 2025); the
    period end date is the ground truth. A point ending in the
    year-end month is the Q4 of the fiscal year ending that month.
    v2 spill rule: a period ending in the first week of the month
    AFTER the year-end month belongs to the fiscal year that just
    ended (JNJ FY2016 ends 2017-01-01, COST FY ends early Sep,
    AVGO/HD ends early Nov/Feb). Without it the true annual point
    groups into the NEXT fiscal year and the resolver fabricates Q4
    from a comparative quarter (JNJ Q4 2016 EPS -2.97 phantom)."""
    y, m, d = int(end[:4]), int(end[5:7]), int(end[8:10])
    if m == fy_month % 12 + 1 and d <= 7:
        return y - 1 if fy_month == 12 else y
    if m > fy_month:
        return y + 1
    return y


def quarterly_series(facts, tag, splits=None):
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
    still yields its Q1-Q3 standalone values; only Q4 is lost.
    v2: (1) per-share/share tags are split-adjusted by filed date
    (see PER_SHARE_TAGS); (2) the annual point must be a true annual
    (duration >= 300d when start is known, else end in the year-end
    month / spill week) — an fp=FY comparative quarter is never the
    annual, so no phantom Q4 is fabricated from it."""
    tags = TAG[tag] if isinstance(tag, str) else tag
    tag_name = tag if isinstance(tag, str) else None
    fy_month = _fiscal_year_end(facts, tags)

    def split_factor(filed):
        f = 1.0
        for sd, ratio in (splits or []):
            if sd > filed:
                f *= ratio
        return f

    # Merge candidate tags; dedupe by (derived fy, fp, end) keeping
    # only the highest-priority tag's points for each key.
    raw = []  # (tag_idx, end, filed, val, fp, duration_days)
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
            val = float(p["val"])
            if tag_name in PER_SHARE_TAGS:
                val /= split_factor(p["filed"])
            raw.append((idx, p["end"], p["filed"], val,
                        p.get("fp"), _duration_days(p)))
    if not raw:
        return []
    # Dedupe by (derived fy, fp, end): keep the points from the
    # earliest filing for that key (the original 10-Q/10-K, not a
    # comparative filed years later); break ties by tag priority.
    # A single (tag, filed) can still hold two values (standalone vs
    # YTD) -- both are kept for the identity resolution below.
    best = {}
    for idx, end, filed, val, fp, dur in raw:
        k = (_derived_fy(end, fy_month), fp, end)
        cur = best.get(k)
        if cur is None or (filed, idx) < cur:
            best[k] = (filed, idx)
    pts = []
    for idx, end, filed, val, fp, dur in raw:
        k = (_derived_fy(end, fy_month), fp, end)
        if (filed, idx) == best[k]:
            pts.append((end, filed, val,
                        _derived_fy(end, fy_month), fp, dur))
    if not pts:
        return []
    if tag_name in BALANCE_TAGS or tag_name is None:
        # tag_name None = a raw EDGAR tag list (inventory components):
        # balance-sheet point-in-time semantics.
        by_end = {}
        for (end, filed, val, fy, fp, dur) in pts:
            # Earliest filed wins; at equal filed, a point-in-time /
            # standalone-quarter point (duration None or ~90d) beats a
            # YTD weighted average with the same end (shares tag).
            rank = 0 if (dur is None or 60 <= dur <= 120) else 1
            cur = by_end.get(end)
            if cur is None or (filed, rank) < (cur[1], cur[3]):
                by_end[end] = (end, filed, val, rank)
        return sorted((e, f, v) for e, f, v, _ in by_end.values())
    # flow tags: group by (fy, fp, end) -> earliest filed + distinct
    # (value, duration) pairs; duration separates annual (~365d) from
    # YTD (~180/270d) from standalone quarter (~90d).
    groups = {}
    for (end, filed, val, fy, fp, dur) in pts:
        k = (fy, fp, end)
        if k not in groups or filed < groups[k][0]:
            groups[k] = (filed, {(val, dur)})
        elif filed == groups[k][0]:
            groups[k][1].add((val, dur))
    by_fy = {}
    for (fy, fp, end), (filed, vals) in groups.items():
        by_fy.setdefault(fy, {})[(fp, end)] = (filed, vals)
    out = []
    for fy in sorted(by_fy, key=lambda f: (f is None, str(f))):
        d = by_fy[fy]

        def qpoint(q):
            # Duration guard: the annual point reappears in later
            # 10-Qs labeled fp=Q1/Q2/Q3 with the year-end date (COST:
            # end 2019-09-01, duration 363d, fp=Q1). Latest-end
            # selection would take it as the quarter and fabricate
            # zero quarters. A Q1/Q2/Q3 YTD point spans at most
            # ~120/210/300 days.
            max_dur = {"Q1": 135, "Q2": 225, "Q3": 315}[q]
            cands = [(end, filed, vals)
                     for (fp, end), (filed, vals) in d.items()
                     if fp == q and any(dur is None or dur <= max_dur
                                        for _, dur in vals)]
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
            plain = {v for v, _ in vals}
            # A reported standalone quarter (~90d) beats YTD-minus-
            # prior: EPS is not exactly additive across quarters
            # (share-count changes), so YTD - prior fabricates a
            # quarter nobody reported (JNJ Q2 2016: reported 1.43,
            # YTD-derived 1.48). Duration identifies which is which.
            standalone_cands = [v for v, dur in vals
                                if dur is not None and 60 <= dur <= 120]
            want = {"Q1": (60, 120), "Q2": (150, 210),
                    "Q3": (240, 300)}[q]
            ytd_cands = [v for v, dur in vals
                         if dur is not None and want[0] <= dur <= want[1]]
            if q in ("Q2", "Q3") and len(standalone_cands) == 1 \
                    and ytd_cands:
                standalone = standalone_cands[0]
            elif len(plain) == 1:
                standalone = next(iter(plain)) - prior
            else:
                # Two or more distinct values at one filed date
                # (standalone vs YTD, plus restatements). Pick the
                # ordered pair (standalone, ytd) that best satisfies
                # ytd - prior == standalone.
                best = None
                for s in plain:
                    for y in plain:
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
        # v2 annual resolver: a candidate is a TRUE annual only if a
        # value in its group has duration >= 300d, or (no duration
        # known) its end falls in the year-end month / spill week.
        # fp=FY comparative quarters (JNJ end 2016-10-02, val = Q3)
        # fail both tests and are never the annual — v1 took the
        # latest-end fp=FY point and fabricated Q4 = 1.53 - 4.50.
        def is_annual(cand):
            end, _, vals = cand
            if any(dur is not None and dur >= 300 for _, dur in vals):
                return True
            if any(dur is not None for _, dur in vals):
                return False
            m, d = int(end[5:7]), int(end[8:10])
            return m == fy_month or (m == fy_month % 12 + 1 and d <= 7)

        ann_cands = [c for c in fy_cands if is_annual(c)]
        if not ann_cands:
            # No true annual filed: Q1-Q3 stand, Q4 is lost. Never
            # fabricate it from a comparative quarter.
            continue
        # Latest end; among equal ends the earliest filing (the original
        # 10-K, not a comparative filed years later).
        ann_end = max(c[0] for c in ann_cands)
        ann_end, ann_filed, ann_vals = min(
            (c for c in ann_cands if c[0] == ann_end), key=lambda c: c[1])
        plain = {v for v, _ in ann_vals}
        long_vals = {v for v, dur in ann_vals
                     if dur is not None and dur >= 300}
        # The FY group can hold TWO values at the same filed date: the
        # annual total and the Q4 standalone (the 10-K reports both).
        # Resolve by the identity annual = Q1+Q2+Q3+Q4, with the annual
        # constrained to a long-duration value when one is known.
        ann_pool = long_vals or plain
        if len(plain) == 1:
            annual = next(iter(plain))
            q4 = annual - prior
        else:
            best = None
            for cand_q4 in plain:
                for cand_ann in ann_pool:
                    if cand_q4 == cand_ann:
                        continue
                    err = abs((prior + cand_q4) - cand_ann)
                    if best is None or err < best[0]:
                        best = (err, cand_q4, cand_ann)
            if best is None:
                annual = next(iter(ann_pool))
                q4 = annual - prior
            else:
                _, q4, annual = best
        out.append((ann_end, ann_filed, q4))
    out.sort(key=lambda x: x[0])
    return out


def ttm_at(qseries, cutoff):
    """Sum of the last 4 quarterly values with filed <= cutoff.

    Returns (value, last_end) or (None, None) if fewer than 4 quarters.
    v2: dedupe by quarter end (earliest filed wins) and require the 4
    ends to span 200-400 days — a missing quarter must yield None,
    never a TTM summed over 5 quarters of calendar time."""
    import datetime
    by_end = {}
    for end, filed, val in qseries:
        if filed <= cutoff and (end not in by_end
                                or filed < by_end[end][1]):
            by_end[end] = (end, filed, val)
    avail = [by_end[e] for e in sorted(by_end)]
    if len(avail) < 4:
        return None, None
    last4 = avail[-4:]
    span = (datetime.date.fromisoformat(last4[-1][0])
            - datetime.date.fromisoformat(last4[0][0])).days
    if not 200 <= span <= 400:
        return None, None
    return sum(q[2] for q in last4), last4[-1][0]


def latest_at(qseries, cutoff):
    """Latest value with filed <= cutoff. Returns (value, end) or (None, None)."""
    avail = [q for q in qseries if q[1] <= cutoff]
    if not avail:
        return None, None
    return avail[-1][2], avail[-1][0]


# ------------------------------------------------------- yfinance fallback
YF_MAP = {
    # Row names as this yfinance version returns them (verified in the
    # cached statements Dec 16, 2026: revenue is "Operating Revenue",
    # there is no Diluted EPS row — v1's "Total Revenue"/"Diluted EPS"
    # rows never existed in the cache; and the attr names were
    # 'financials'/'balance_sheet'/'cashflow' while the cache keys
    # are 'quarterly_*' — the fallback could never engage at all).
    "revenue": ("quarterly_financials", "Operating Revenue"),
    "net_income": ("quarterly_financials", "Net Income"),
    "eps_diluted": ("quarterly_financials", "Diluted EPS"),
    "gross_profit": ("quarterly_financials", "Gross Profit"),
    "cash": ("quarterly_balance_sheet", "Cash And Cash Equivalents"),
    "lt_debt": ("quarterly_balance_sheet", "Long Term Debt"),
    "cur_debt": ("quarterly_balance_sheet", "Current Debt"),
    "inventory": ("quarterly_balance_sheet", "Inventory"),
    "shares": ("quarterly_balance_sheet", "Ordinary Shares Number"),
    "ocf": ("quarterly_cashflow", "Operating Cash Flow"),
    "capex": ("quarterly_cashflow", "Capital Expenditure"),
    "equity": ("quarterly_balance_sheet", "Stockholders Equity"),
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
    """TTM (flow) or latest (balance) value from yfinance at cutoff.

    yfinance quarterly statements carry only the last ~5-7 quarters,
    so this fallback can only fill recent months — it is NOT a history
    source (that is why the v1 NEE fallback never engaged for
    2017-2025; the v2 fix is the correct EDGAR tag, above). Period
    ends must be >= 45 days before the cutoff: yfinance gives no
    report date, and a quarter ending at the month-end is not yet
    reported then. Diluted EPS / share counts from yfinance are on
    the latest split scale, matching the v2 price convention."""
    if tag == "dps":
        return None, None  # dividends come from the price loader
    import datetime
    lag_cutoff = (datetime.date.fromisoformat(cutoff)
                  - datetime.timedelta(days=45)).isoformat()
    q = load_yf_quarterly(t)
    attr, row = YF_MAP.get(tag, (None, None))
    if attr is None:
        return None, None
    series = q.get(attr, {}).get(row, {})
    pts = sorted((d, v) for d, v in series.items()
                 if v is not None and d <= lag_cutoff)
    if not pts:
        return None, None
    if tag in BALANCE_TAGS:
        return pts[-1][1], pts[-1][0]
    if len(pts) < 4:
        return None, None
    return sum(v for _, v in pts[-4:]), pts[-1][0]


def monthly_fundamentals(t, splits=None):
    """Point-in-time monthly series for one ticker.

    Returns {month_end: {tag: (value, end, source)}} where source is
    'edgar', 'edgar:<component tags>' or 'yfinance'. A tag falls back
    only when the EDGAR series is missing or stale (last quarter end
    >9 months before the month-end).
    v2 stale rule: a stale EDGAR value with no fresh fallback is
    DROPPED (null + listed in row['_stale']), never presented as
    current — v1 showed XOM inventory frozen at its 2012 value and
    NEE revenue frozen at 2013 for a decade, labeled 'edgar'."""
    facts = load_companyfacts(t)
    qs = {tag: quarterly_series(facts, tag, splits) for tag in TAG}
    inv_comp = [quarterly_series(facts, [c]) for c in INVENTORY_COMPONENTS]
    months = series_months()
    out = {}
    for m in months:
        row = {}
        stale = []
        for tag in TAG:
            val, end = (ttm_at(qs[tag], m) if tag in FLOW_TAGS
                        else latest_at(qs[tag], m))
            src = "edgar"
            is_stale = bool(end and end < add_months(m, -9))
            if val is None or is_stale:
                v2 = e2 = None
                s2 = None
                if tag == "inventory":
                    parts = [latest_at(s, m) for s in inv_comp]
                    if all(v is not None and e >= add_months(m, -9)
                           for v, e in parts):
                        v2 = sum(v for v, _ in parts)
                        e2 = max(e for _, e in parts)
                        s2 = "edgar:" + "+".join(INVENTORY_COMPONENTS)
                if v2 is None:
                    v2, e2 = yf_ttm_at(t, tag, m)
                    s2 = "yfinance"
                if v2 is not None and not (e2 and e2 < add_months(m, -9)):
                    val, end, src = v2, e2, s2
                elif is_stale:
                    stale.append(tag)
                    val, end = None, end
            if tag == "capex" and val is not None:
                val = abs(val)  # yfinance reports capex as negative
            if val is not None:
                row[tag] = (val, end, src)
        if stale:
            row["_stale"] = stale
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
    """Fractional change a vs b; None unless the base is positive.

    A non-positive base makes the percentage a sign artifact, not a
    growth rate (CVX Feb 2022: TTM EPS +8.14 vs -2.96 prior year was
    reported as '-375% YoY' and read as a cyclical trough — the exact
    record-earnings trap; Dec 13, 2026 audit, leg 4 pattern A)."""
    if a is None or b is None or b <= 0:
        return None
    return a / b - 1


def growth_pct(a, b):
    """EPS growth a vs b: a percentage only when both are positive.

    Sign flips and negative bases return None; the bundle carries the
    levels (ttm_eps, ttm_eps_1y_ago, eps_level_change, eps_sign_flip)
    so the agent judges the level, never a fabricated percentage."""
    if a is None or b is None or a <= 0 or b <= 0:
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
    eps_yoy = growth_pct(ttm_eps, ttm_eps_1y)
    eps_sign_flip = bool(ttm_eps is not None and ttm_eps_1y is not None
                         and (ttm_eps <= 0) != (ttm_eps_1y <= 0))
    eps_level_change = (ttm_eps - ttm_eps_1y
                        if ttm_eps is not None and ttm_eps_1y is not None
                        else None)
    # Level-based trough (book: trough = depressed/absent earnings,
    # never a percentage across a negative base): EPS absent, or down
    # >=20% from a positive prior year. CVX Feb 2022 (EPS +8.14,
    # prior -2.96) is NOT a trough; XOM Jan 2022 (EPS -1.39) is.
    eps_down_20 = bool(eps_yoy is not None and eps_yoy <= -0.20)
    trough_level = bool(ttm_eps is not None
                        and (ttm_eps <= 0 or eps_down_20))
    # sustainable growth: median of the last 3 annual TTM-EPS growth
    # rates, newest first; a sign-flip/missing year is null in the
    # list and excluded from the median (never a fabricated rate).
    growths = []
    for back in (0, 12, 24):
        mm = add_months(m, -back)
        a = ttm("eps_diluted", mm)
        b = ttm("eps_diluted", add_months(mm, -12))
        growths.append(growth_pct(a, b))
    valid_growths = [x for x in growths if x is not None]
    growth_sust = median(valid_growths) if valid_growths else None
    growth_spike = any(x > 0.5 for x in valid_growths)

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
    # FCF/NI only against positive earnings; against a loss the ratio
    # is a sign artifact (same guard class as growth_pct).
    fcf_to_ni = fcf / ni if fcf is not None and ni and ni > 0 else None
    gp = g("gross_profit")
    gm = gp / rev if gp is not None and rev else None
    shares = g("shares")
    shares_3y = ttm("shares", add_months(m, -36))
    shares_cagr = ((shares / shares_3y) ** (1 / 3) - 1
                   if shares and shares_3y else None)

    peg = pe / (growth_sust * 100) if pe and growth_sust and growth_sust > 0 else None
    # Dividend-adjusted PEG on Lynch's scale: P/E / (growth% + yield%).
    # Defined whenever growth+yield > 0, including a slow grower whose
    # growth is ~0 and whose return IS the yield (v1 required growth
    # > 0 and nulled exactly those). lynch_ratio is its reciprocal,
    # (growth+yield)/P/E — the form Lynch states the bargain test in
    # ("twice as much growth as P/E" = ratio >= 2 = PEGY <= 0.5).
    gy = ((growth_sust * 100) + (div_yield * 100)
          if growth_sust is not None and div_yield is not None else None)
    peg_div = pe / gy if pe and gy and gy > 0 else None
    lynch_ratio = gy / pe if pe and gy and gy > 0 else None
    net_cash_ps = (net_cash / shares
                   if net_cash is not None and shares else None)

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
            trend_up = bool(growths and growths[0] is not None
                            and growths[0] > growth_sust)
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

    # 8-Ks, trailing 12 months, with risk-relevant item codes flagged
    # (SPEC v2: the item code itself is evidence — 1.03 bankruptcy,
    # 4.02 non-reliance/restatement, 2.06 impairment, 3.01 delisting,
    # 2.04 obligation triggered, 2.05 exit/disposal, 1.02 material
    # agreement terminated, 2.03 new material debt, 5.02 officer/
    # director departure — even when description is just "FORM 8-K").
    news_8k = []
    for k in eightk[t]:
        if add_months(m, -12) < k["file_date"] <= m:
            e = dict(k)
            e["risk_relevant_items"] = [i for i in k.get("items", [])
                                        if i in RISK_8K_ITEMS]
            news_8k.append(e)

    gaps = []
    if t in ("AVGO", "LIN") and m < "2018-01-01":
        gaps.append("8-Ks start 2018 under current CIK (predecessor entity)")
    if t in BANKS:
        gaps.append("debt/inventory n/a for banks (funding, not corporate leverage)")
    gaps.append("insider buying/selling and institutional ownership not in bundle")
    fallbacks = [tag for tag in TAG if src(tag) == "yfinance"]
    if fallbacks:
        gaps.append("yfinance fallback fields: " + ",".join(fallbacks))
    stale_fields = row.get("_stale", [])
    if stale_fields:
        gaps.append("stale EDGAR fields dropped to null (last quarter "
                    "end >9mo before month-end, no fresh fallback): "
                    + ",".join(stale_fields))
    field_ends = {tag: row[tag][1] for tag in TAG
                  if tag in row and row[tag][1]}
    asof_candidates = [field_ends[tag] for tag in
                       ("eps_diluted", "net_income", "revenue")
                       if tag in field_ends]
    fundamentals_asof = max(asof_candidates) if asof_candidates else None

    return {
        "category": category,
        "category_rule": cat_rule,
        "price": {
            "close": close,
            "entry_price": close,
            "series": "split_adjusted_close_dividend_unadjusted",
            "pct_from_52w_high": pct(close, hi52),
            "ret_1y_pct": ret_1y,
            "ret_3y_pct": ret_3y,
            "vs_200d_ma_pct": pct(close, ma200),
            "stage_30w": stage_30w(daily, m),
        },
        "fundamentals": {
            "ttm_eps": ttm_eps,
            "ttm_eps_1y_ago": ttm_eps_1y,
            "ttm_eps_yoy_pct": eps_yoy,
            "eps_level_change": eps_level_change,
            "eps_sign_flip": eps_sign_flip,
            "trough_level": trough_level,
            "growth_sustainable_pct": growth_sust,
            "growth_3y": growths,
            "growth_n_valid": len(valid_growths),
            "growth_spike": growth_spike,
            "pe_ttm": pe,
            "pe_5y_median": pe_med,
            "pe_5y_p40": pe_p40,
            "peg": peg,
            "peg_div_adj": peg_div,
            "lynch_ratio_growth_yield_over_pe": lynch_ratio,
            "net_cash_per_share": net_cash_ps,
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
            "eps_down_20pct": eps_down_20,
            "ni_negative": bool(ni is not None and ni <= 0),
            "tsm_rev_yoy_pct": tsm_yoy,
            "hyperscaler_capex": hs_capex,
        },
        "news_8k": news_8k,
        "news_gdelt": {"status": "not_fetched",
                       "status_reason": "pass 2 not run yet",
                       "articles": []},
        "coverage": {
            "fundamentals_asof": fundamentals_asof,
            "last_report_date": fundamentals_asof,
            "field_ends": field_ends,
            "stale_fields_dropped": stale_fields,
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
    if entry["category"] == "cyclical" and f.get("trough_level"):
        return True
    return False


def gdelt_from_cache(t, month_end):
    """Cached GDELT status/articles for (ticker, month), no fetching.

    Pass 1 merges this so rebuilding fundamentals never wipes press
    that pass 2 already fetched. Returns None when nothing is cached."""
    cached = load_cache(f"gdelt_{t}_{month_end[:7]}.json")
    if not isinstance(cached, dict) or "status" not in cached:
        return None
    status = cached["status"]
    return {
        "status": status,
        "status_reason": ("fetched, trailing 90d to month-end"
                          if status == "fetched"
                          else "GDELT rate-limited/failed (cached)"),
        "articles": cached.get("articles") or [],
    }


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
            "gdelt_rate_limited": sum(
                1 for s in gd.values() if s == "rate_limited"),
            "gdelt_failed": sum(1 for s in gd.values() if s == "failed"),
            "gdelt_not_fetched": sum(
                1 for s in gd.values() if s == "not_fetched"),
            "gdelt_candidates": sum(
                1 for e in b["names"].values() if gdelt_candidate(e)),
            "missing_ttm_eps": sum(
                1 for e in b["names"].values()
                if e["fundamentals"]["ttm_eps"] is None),
            "missing_revenue_ttm": sum(
                1 for e in b["names"].values()
                if e["fundamentals"]["revenue_ttm"] is None),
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
    ap.add_argument("--force", action="store_true",
                    help="rebuild pass-1 months even if bundle exists")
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
        ctx["fund"][t] = monthly_fundamentals(
            t, splits=prices[t].get("splits"))
    for t in tickers:
        ctx["eightk"][t] = load_all_8k(t)

    if not args.gdelt_only:
        import datetime
        for m in months:
            p = bundle_path(m)
            if os.path.exists(p) and not args.tickers and not args.force:
                print(f"{m[:7]}: exists, skip", flush=True)
                continue
            names = {}
            for t in tickers:
                e = build_name(t, m, ctx)
                if e is not None:
                    cached_gd = gdelt_from_cache(t, m)
                    if cached_gd is not None:
                        e["news_gdelt"] = cached_gd
                    elif gdelt_candidate(e):
                        e["news_gdelt"] = {
                            "status": "not_fetched",
                            "status_reason": "candidate; not in GDELT "
                                             "cache at build",
                            "articles": []}
                    else:
                        e["news_gdelt"] = {
                            "status": "not_fetched",
                            "status_reason": "fails the SPEC 7 pre-screen",
                            "articles": []}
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
                "spec_version": "v2-book-faithful-2026-12-16",
                "price_convention": "split-adjusted, dividend-unadjusted "
                                    "close (yfinance auto_adjust=False); "
                                    "EDGAR per-share data split-adjusted "
                                    "to the same scale; scorer uses the "
                                    "identical series",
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
