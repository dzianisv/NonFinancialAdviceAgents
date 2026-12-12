#!/usr/bin/env python3
"""Salvage truncated capitol-api trades.json caches.

The node servers' writeFileSync was interrupted (disk quota / OOM), leaving
trades.json as invalid JSON. This streams the file with a raw JSON decoder,
keeps every complete trade object up to the break, and rewrites a valid
cache file. The server's processed.json (resume file) is the source of
truth for which filings were already processed; the salvaged trade count
is printed for comparison.
"""
import json
import sys
from json import JSONDecoder

def salvage(path):
    raw = open(path, "rb").read().decode("utf-8", errors="replace")
    dec = JSONDecoder()
    # find the trades array start
    i = raw.find('"trades"')
    i = raw.find("[", i)
    idx = i + 1
    trades = []
    n = len(raw)
    while idx < n:
        # skip whitespace / commas
        while idx < n and raw[idx] in " \n\r\t,":
            idx += 1
        if idx >= n or raw[idx] == "]":
            break
        try:
            obj, end = dec.raw_decode(raw, idx)
        except Exception:
            break
        trades.append(obj)
        idx = end
    return trades

for year in sys.argv[1:]:
    path = f"/home/hatch/workspace/tmp/capitol-api-{year}/cache/trades.json"
    trades = salvage(path)
    # read processed.json for the expected count
    try:
        proc = json.load(open(f"/home/hatch/workspace/tmp/capitol-api-{year}/cache/processed.json"))
        processed = proc if isinstance(proc, list) else proc.get("processed", proc)
        n_proc = len(processed) if isinstance(processed, (list, dict)) else "?"
    except Exception as e:
        n_proc = f"unreadable ({e})"
    print(f"{year}: salvaged {len(trades)} trades; processed.json: {n_proc}")
    if trades:
        out = {"trades": trades, "lastUpdated": "2026-12-12",
               "source": "salvaged from truncated cache (Dec 12, 2026); "
                         "re-fetch of remaining filings to follow"}
        with open(path, "w") as f:
            json.dump(out, f)
        print(f"{year}: rewrote valid cache ({len(trades)} trades)")
