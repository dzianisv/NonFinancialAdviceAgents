#!/usr/bin/env python3
"""3-month T-bill benchmark.

Primary: US Treasury daily yield-curve CSV (no key, works from headless boxes).
Fallback: FRED DGS3MO CSV / API. Returns a decimal fraction (0.0442 = 4.42%)
plus as-of date and source. Never invents a rate — returns None on total failure.

Usage:
  python3 crypto/tbill_rate.py
"""
from __future__ import annotations

import csv
import io
import os
import sys
from datetime import date
from typing import Optional

import requests

TREASURY_CSV = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
    "&field_tdr_date_value={year}&page&_format=csv"
)
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO"
FRED_API = "https://api.stlouisfed.org/fred/series/observations"
UA = {"User-Agent": "NonFinancialAdviceAgents/tbill-rate"}


def _parse_treasury_csv(text: str) -> Optional[tuple[float, str]]:
    rows = list(csv.DictReader(io.StringIO(text)))
    for row in rows:
        raw = (row.get("3 Mo") or row.get("3 Mo ") or "").strip()
        asof = (row.get("Date") or "").strip()
        if raw and raw not in (".", "N/A"):
            return float(raw) / 100.0, asof
    return None


def fetch_treasury(year: Optional[int] = None, timeout: int = 20) -> Optional[tuple[float, str, str]]:
    year = year or date.today().year
    url = TREASURY_CSV.format(year=year)
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    parsed = _parse_treasury_csv(r.text)
    if parsed:
        rate, asof = parsed
        return rate, asof, url
    # Early January: prior-year file may be the latest print.
    if year == date.today().year:
        return fetch_treasury(year - 1, timeout=timeout)
    return None


def fetch_fred(timeout: int = 12) -> Optional[tuple[float, str, str]]:
    api_key = os.environ.get("FRED_API_KEY")
    if api_key:
        r = requests.get(
            FRED_API,
            params={
                "series_id": "DGS3MO",
                "api_key": api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": 10,
            },
            headers=UA,
            timeout=timeout,
        )
        r.raise_for_status()
        for obs in r.json().get("observations", []):
            if obs.get("value") not in (None, ".", ""):
                return float(obs["value"]) / 100.0, obs.get("date", ""), FRED_API
    r = requests.get(FRED_CSV, headers=UA, timeout=timeout)
    r.raise_for_status()
    rows = list(csv.DictReader(io.StringIO(r.text)))
    for row in reversed(rows):
        val = row.get("DGS3MO", ".")
        if val and val != ".":
            asof = row.get("DATE") or row.get("observation_date") or ""
            return float(val) / 100.0, asof, FRED_CSV
    return None


def get_tbill_rate() -> Optional[dict]:
    """Return {rate, asof, source} or None."""
    try:
        hit = fetch_treasury()
        if hit:
            rate, asof, source = hit
            return {"rate": rate, "asof": asof, "source": source}
    except Exception as e:
        print(f"  [warn] Treasury.gov T-bill fetch failed: {e}", file=sys.stderr)
    try:
        hit = fetch_fred()
        if hit:
            rate, asof, source = hit
            return {"rate": rate, "asof": asof, "source": source}
    except Exception as e:
        print(f"  [warn] FRED DGS3MO fallback failed: {e}", file=sys.stderr)
    return None


if __name__ == "__main__":
    rec = get_tbill_rate()
    if not rec:
        print("[UNAVAILABLE] T-bill rate")
        sys.exit(1)
    print(f"{rec['rate']:.4%}  asof={rec['asof']}  source={rec['source']}")
