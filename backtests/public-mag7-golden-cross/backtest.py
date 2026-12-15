#!/usr/bin/env python3
"""Public Marketplace template 'Mag7 golden cross' backtest.

Template: scans the Magnificent 7 for golden cross signals (50-day SMA crosses
above 200-day SMA) and buys with an automatic stop-loss.
Backtest: signal at close, buy next open, exit on death cross (50<200),
-10% stop, or 252 trading days. Costs 0.10% roundtrip.
Data: Yahoo Finance chart API, daily adjusted prices, 10y.
"""
import json, urllib.request, datetime, statistics

def fetch(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=10y&interval=1d&events=div,splits"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req))["chart"]["result"][0]
    ts, q = d["timestamp"], d["indicators"]["quote"][0]
    adj = d["indicators"]["adjclose"][0]["adjclose"]
    rows = []
    for i, t in enumerate(ts):
        if adj[i] is None or q["open"][i] is None:
            continue
        rows.append({"date": datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date(),
                     "open": q["open"][i], "close": q["close"][i], "adj": adj[i]})
    for r in rows:
        r["aopen"] = r["open"] * r["adj"] / r["close"]
    return rows

def sma(vals, n):
    return [sum(vals[i - n + 1:i + 1]) / n if i >= n - 1 else None for i in range(len(vals))]

MAG7 = ["AAPL", "MSFT", "GOOG", "AMZN", "META", "NVDA", "TSLA"]

if __name__ == "__main__":
    all_trades = []
    for sym in MAG7:
        rows = fetch(sym); adj = [r["adj"] for r in rows]
        s50, s200 = sma(adj, 50), sma(adj, 200)
        sigs = [i + 1 for i in range(200, len(rows) - 1)
                if s50[i] and s200[i] and s50[i] > s200[i] and s50[i - 1] <= s200[i - 1]]
        print(sym, "golden crosses:", len(sigs), [str(rows[i]["date"]) for i in sigs],
              "now", "50>200" if s50[-1] > s200[-1] else "50<200")
        for i in sigs:
            entry, exit_i, reason = rows[i]["aopen"], min(i + 252, len(rows) - 1), "1y"
            for j in range(i, min(i + 252, len(rows) - 1)):
                if adj[j] / entry - 1 <= -0.10:
                    exit_i, reason = j + 1, "sl"; break
                if s50[j] and s200[j] and s50[j] < s200[j]:
                    exit_i, reason = j + 1, "death"; break
            all_trades.append((rows[i]["date"], sym,
                               rows[exit_i]["aopen"] / entry - 1 - 0.001, exit_i - i, reason))
    all_trades.sort()
    print(f"\nGolden cross, exit death-cross/-10%/1y: n={len(all_trades)} "
          f"win={sum(t[2] > 0 for t in all_trades) / len(all_trades):.0%} "
          f"avg={statistics.mean(t[2] for t in all_trades):+.1%} "
          f"median={statistics.median(t[2] for t in all_trades):+.1%} "
          f"avg_days={statistics.mean(t[3] for t in all_trades):.0f}")
    for t in all_trades:
        print(t[0], t[1], f"{t[2]:+.1%}", t[3], "d", t[4])
