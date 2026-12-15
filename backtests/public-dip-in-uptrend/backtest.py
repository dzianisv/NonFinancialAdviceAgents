#!/usr/bin/env python3
"""Public Marketplace template 'Buy the dip in an uptrend' + template comparison.

Rule (Den's variant, 2026-12-15): hourly check approximated with daily bars.
Buy when price crosses below its 20-day EMA while staying above the 200-day
EMA. Max 1 purchase per week. Trade version exits +8% / -10% / 30 trading days.
Signal at close t, execute next open. Costs 0.10% roundtrip.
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

def ema(vals, n):
    k, out, e = 2 / (n + 1), [None] * len(vals), None
    for i, v in enumerate(vals):
        e = v if e is None else v * k + e * (1 - k)
        if i >= n - 1:
            out[i] = e
    return out

def sma(vals, n):
    return [sum(vals[i - n + 1:i + 1]) / n if i >= n - 1 else None for i in range(len(vals))]

def rsi(vals, n=14):
    out, gains, losses = [None] * len(vals), [], []
    for i in range(1, len(vals)):
        ch = vals[i] - vals[i - 1]
        gains.append(max(ch, 0)); losses.append(max(-ch, 0))
        if i >= n:
            g, l = sum(gains[-n:]) / n, sum(losses[-n:]) / n
            out[i] = 100 if l == 0 else 100 - 100 / (1 + g / l)
    return out

def trade_stats(rows, sigs, tp=0.08, sl=-0.10, maxdays=30):
    adj, trades, busy = [r["adj"] for r in rows], [], -1
    for i in sigs:
        if i <= busy or i >= len(rows):
            continue
        entry, exit_i = rows[i]["aopen"], min(i + maxdays, len(rows) - 1)
        for j in range(i, min(i + maxdays, len(rows) - 1)):
            r = adj[j] / entry - 1
            if r >= tp or r <= sl:
                exit_i = j + 1
                break
        trades.append(rows[exit_i]["aopen"] / entry - 1 - 0.001)
        busy = exit_i
    if not trades:
        return "n=0"
    eq = peak = 1.0; mdd = 0
    for r in trades:
        eq *= 1 + r; peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
    years = (rows[-1]["date"] - rows[200]["date"]).days / 365.25
    return (f"n={len(trades)} win={sum(r > 0 for r in trades) / len(trades):.0%} "
            f"CAGR={eq ** (1 / years) - 1:+.1%} DD={mdd:.1%} total={eq - 1:+.0%}")

def dip_signals(rows):
    adj = [r["adj"] for r in rows]
    e20, e200, sigs, seen = ema(adj, 20), ema(adj, 200), [], set()
    for i in range(200, len(rows) - 1):
        if e20[i] and e200[i] and adj[i] <= e20[i] and adj[i - 1] > e20[i - 1] and adj[i] > e200[i]:
            wk = rows[i]["date"].isocalendar()[:2]
            if wk in seen:
                continue
            seen.add(wk); sigs.append(i + 1)
    return sigs, e20, e200

if __name__ == "__main__":
    print("== Asset sweep: dip-in-uptrend, exit +8%/-10%/30d ==")
    for sym in ["SMH", "QQQ", "VOO", "GOOG", "TSM", "NVDA", "SPY", "MSFT"]:
        rows = fetch(sym); adj = [r["adj"] for r in rows]
        sigs, e20, e200 = dip_signals(rows)
        years = (rows[-1]["date"] - rows[200]["date"]).days / 365.25
        bh = (adj[-1] / adj[200]) ** (1 / years) - 1
        print(f"{sym}: above200EMA={adj[-1] > e200[-1]} {trade_stats(rows, sigs)} buyhold_CAGR={bh:+.1%}")

    print("\n== Template comparison on SMH and QQQ, same exit framework ==")
    for sym in ["SMH", "QQQ"]:
        rows = fetch(sym); adj = [r["adj"] for r in rows]
        e20, e200, s200, r14 = ema(adj, 20), ema(adj, 200), sma(adj, 200), rsi(adj)
        bb = [(sum(adj[i-19:i+1]) / 20 - 2 * statistics.pstdev(adj[i-19:i+1]),
               sum(adj[i-19:i+1]) / 20 + 2 * statistics.pstdev(adj[i-19:i+1]))
              if i >= 19 else (None, None) for i in range(len(adj))]
        print(f"\n{sym}")
        print(" dip-in-uptrend     ", trade_stats(rows, dip_signals(rows)[0]))
        print(" RSI<30 buy         ", trade_stats(rows, [i + 1 for i in range(200, len(rows) - 1)
              if r14[i] and r14[i - 1] and r14[i] < 30 <= r14[i - 1]]))
        print(" Bollinger lower    ", trade_stats(rows, [i + 1 for i in range(200, len(rows) - 1)
              if bb[i][0] and adj[i] <= bb[i][0] and adj[i - 1] > bb[i - 1][0]]))
        print(" cross below 200SMA ", trade_stats(rows, [i + 1 for i in range(200, len(rows) - 1)
              if s200[i] and adj[i] < s200[i] and adj[i - 1] >= s200[i - 1]], maxdays=60))
        print(" basic dip -3% day  ", trade_stats(rows, [i + 1 for i in range(200, len(rows) - 1)
              if adj[i] / adj[i - 1] - 1 < -0.03]))
        rets = [rows[i]["aopen"] / adj[i - 1] - 1 - 0.001 for i in range(201, len(rows))]
        eq = 1.0
        for r in rets:
            eq *= 1 + r
        years = (rows[-1]["date"] - rows[200]["date"]).days / 365.25
        print(f" buy-close/sell-open n={len(rets)} win={sum(r > 0 for r in rets) / len(rets):.0%} "
              f"CAGR={eq ** (1 / years) - 1:+.1%} total={eq - 1:+.0%}")
        print(" grid -5%/+5%       ", trade_stats(rows, [i + 1 for i in range(200, len(rows) - 1)
              if adj[i] <= max(adj[i - 20:i]) * 0.95 and adj[i - 1] > max(adj[i - 21:i - 1]) * 0.95],
              tp=0.05, sl=-0.20, maxdays=90))
