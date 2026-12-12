"""GDELT DOC API coverage probe for suite 7 (lynch-agent-walkforward).

Validates, live, that the free GDELT news archive covers all 30 plan names
across the 2016-2026 decade. One query per (name, anchor month).

Findings that shaped these parameters (Dec 12, 2026):
- The API rate-limits hard: 429s even at a 6s delay. Delay is 10s here,
  with up to 2 retries on 429 (30s wait each).
- Large responses (maxrecords=250) die with IncompleteRead. maxrecords=50.
- The server-side enddatetime DOES bound the publication date (a Jan 2017
  query returns Jan 2017 publications). seendate is the INGESTION date and
  lags publication by ~1 day (all 50 Jan 2017 articles for NVDA/MSFT were
  seen Feb 1, 2017). Do NOT filter on seendate <= month-end - that deletes
  the whole month. n_after_end here is therefore an ingestion-lag
  diagnostic (expected to be ~all), not a leak count.
- Only keys with status==200 are skipped on resume; failures are retried.
Output is written incrementally (a kill loses nothing already fetched).
"""
import calendar
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "gdelt-coverage-probe-2026-12-12.json")

NAMES = {
    "NVDA": "NVIDIA", "MSFT": "Microsoft", "AAPL": "Apple",
    "AVGO": "Broadcom", "GOOGL": "Alphabet", "META": "Meta",
    "AMZN": "Amazon", "NFLX": "Netflix", "JPM": "JPMorgan",
    "BAC": "Bank of America", "GS": "Goldman Sachs",
    "UNH": "UnitedHealth", "JNJ": "Johnson & Johnson",
    "LLY": "Eli Lilly", "CAT": "Caterpillar", "HON": "Honeywell",
    "GE": "General Electric", "HD": "Home Depot", "WMT": "Walmart",
    "PG": "Procter & Gamble", "PEP": "PepsiCo", "XOM": "Exxon",
    "CVX": "Chevron", "LIN": "Linde", "NEE": "NextEra",
    "AMGN": "Amgen", "CRM": "Salesforce", "ORCL": "Oracle",
    "ADBE": "Adobe", "COST": "Costco",
}
MONTHS = [(2017, 1), (2026, 11)]
DELAY = 12.0
MAXREC = 50


def month_bounds(y, m):
    last = calendar.monthrange(y, m)[1]
    return f"{y:04d}{m:02d}01000000", f"{y:04d}{m:02d}{last:02d}235959"


def query_once(name, y, m, maxrec):
    start, end = month_bounds(y, m)
    q = urllib.parse.quote(f'"{name}"')
    url = ("https://api.gdeltproject.org/api/v2/doc/doc"
           f"?query={q}&mode=artlist&format=json&maxrecords={maxrec}"
           f"&startdatetime={start}&enddatetime={end}&sort=datedesc")
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-backtest/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        return {"status": e.code,
                "error": e.read().decode("utf-8", "replace")[:200]}
    except Exception as e:
        return {"status": 0, "error": repr(e)[:200]}
    try:
        d = json.loads(body)
    except Exception:
        return {"status": status, "error": "bad json: " + body[:200]}
    arts = d.get("articles", [])
    seens = [a.get("seendate", "") for a in arts]
    return {
        "status": status,
        "n_articles": len(arts),
        "capped_at_50": len(arts) >= maxrec,
        "seendate_min": min(seens) if seens else None,
        "seendate_max": max(seens) if seens else None,
        "n_after_enddatetime": sum(1 for s in seens if s and s > end),
        "n_within_month": sum(1 for s in seens if s and s <= end),
        "sample_titles": [a.get("title", "")[:120] for a in arts[:3]],
        "sample_domains": [a.get("domain", "") for a in arts[:3]],
    }


def query(name, y, m):
    """Up to 2 attempts: retry 429s once (30s wait) and transport errors."""
    for attempt in range(2):
        r = query_once(name, y, m, MAXREC)
        if r.get("status") == 200:
            return r
        if r.get("status") == 429:
            print(f"    429, waiting 30s (attempt {attempt+1}/2)", flush=True)
            time.sleep(30)
            continue
        # transport error (e.g. IncompleteRead): retry once with fewer records
        if attempt == 1:
            r2 = query_once(name, y, m, 25)
            if r2.get("status") == 200:
                r2["maxrecords_reduced_to_25"] = True
                return r2
        time.sleep(5)
    return r


def main():
    results = {}
    if os.path.exists(OUT):
        results = json.load(open(OUT))
    total = len(NAMES) * len(MONTHS)
    i = 0
    for t, name in NAMES.items():
        for (y, m) in MONTHS:
            key = f"{t}|{y:04d}-{m:02d}"
            i += 1
            prev = results.get(key, {})
            if prev.get("status") == 200:
                print(f"[{i}/{total}] {key} cached OK, skip", flush=True)
                continue
            r = query(name, y, m)
            results[key] = r
            with open(OUT, "w") as f:
                json.dump(results, f, indent=2)
            print(f"[{i}/{total}] {key}: status={r.get('status')} "
                  f"n={r.get('n_articles')} within_month="
                  f"{r.get('n_within_month')} after_end="
                  f"{r.get('n_after_enddatetime')}", flush=True)
            if "error" in r:
                print("   err:", r["error"][:150], flush=True)
            time.sleep(DELAY)
    print("probe complete:", len(results), "queries;", OUT)


if __name__ == "__main__":
    main()
