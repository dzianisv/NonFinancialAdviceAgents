#!/usr/bin/env python3
"""Merge the per-year capitol-api caches + the shipped 2025-2026 cache into
one frozen PTR trades file, deduped by trade id.

Inputs: ~/workspace/tmp/capitol-api-YYYY/cache/trades.json (YYYY 2020-2024)
        ~/workspace/tmp/capitol-api/cache/trades.json (2025-2026 seed)
Output: ~/workspace/backtest/backtests/ptr/data/ptr-trades-2020-2026.json

Usage: python3 merge_ptr_cache.py
"""
import json
import os

WS = os.path.expanduser("~/workspace")
OUT = os.path.join(WS, "backtest/backtests/ptr/data/ptr-trades-2020-2026.json")

SOURCES = [
    ("2020", os.path.join(WS, "tmp/capitol-api-2020/cache/trades.json")),
    ("2021", os.path.join(WS, "tmp/capitol-api-2021/cache/trades.json")),
    ("2022", os.path.join(WS, "tmp/capitol-api-2022/cache/trades.json")),
    ("2023", os.path.join(WS, "tmp/capitol-api-2023/cache/trades.json")),
    ("2024", os.path.join(WS, "tmp/capitol-api-2024/cache/trades.json")),
    ("2025-26", os.path.join(WS, "tmp/capitol-api/cache/trades.json")),
]

seen = {}
per_source = {}
for label, path in SOURCES:
    with open(path) as f:
        d = json.load(f)
    trades = d.get("trades", [])
    new = 0
    for t in trades:
        tid = t.get("id")
        key = tid if tid is not None else json.dumps(t, sort_keys=True)
        if key not in seen:
            seen[key] = t
            new += 1
    per_source[label] = (len(trades), new)
    print(f"{label}: {len(trades)} trades, {new} new")

all_trades = list(seen.values())
# sort by filing date then id for determinism
all_trades.sort(key=lambda t: (t.get("filingDate") or "", str(t.get("id"))))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump({"trades": all_trades, "lastUpdated": "2026-12-12",
               "source": "House Clerk PTR via crnicholson/capitol-api, "
                         "2020-2026, deduped by trade id"},
              f)

print(f"merged: {len(all_trades)} unique trades -> {OUT}")
# quick counts
from collections import Counter
c = Counter((t.get("transaction") or {}).get("category") for t in all_trades)
print("categories:", dict(c))
years = Counter(((t.get("transaction") or {}).get("filingDate") or "")[:4] for t in all_trades)
print("filing years:", dict(sorted(years.items())))
