#!/usr/bin/env python3
"""Improvement variants for the Public SMH dip-in-uptrend rule (Den 2026-12-16).

Base rule (backtests/public-smh/, OOS FAIL vs random, loses to buy-hold):
  signal close crosses below EMA20 while above EMA200, max 1/ISO week,
  entry next open, exit +8%/-10%/30 sessions, one position, idle cash SGOV.

Variants declared in advance (no fishing; ~10 variants, multiple-testing
caveat: an improvement is real only if OOS PASS + IS same direction):
  A5/A8/A10  deeper entry: first close -5/-8/-10% below trailing 252d
             adjclose high while above EMA200, base exits.
  B1         no profit cap: base entry, exit -10%/30 sessions only.
  B2         base entry, exit only on close below EMA200 (next open).
  C63/C126   base entry/exits, 63/126-session cap instead of 30.
  D          credit gate: base entry only when HYG/LQD ratio 21d change < 0
             (credit widening proxy, as backtests/dip-regime-gates/).
  E          core+add: 50% SMH buy-hold + 50% base rule (no rebalance).
  F30/F126   proven-rule transplant: first -20% close from 252d high on SMH,
             no trend filter; exits +8/-10/30 (F30) or pure hold 126 (F126).
Pooled Mag-7+SMH signal test for A/F variants (power; small-n per ticker).

House standard: signal forward returns 21/42/63d vs same-ticker random day,
bootstrap P 10,000 (batches 1,000), IS <2022 / OOS >=2022 headline,
5bps/leg. PASS P>=0.95+median>random+OOS n>=20; FAIL P<=0.50 or
median<random; else INCONCLUSIVE. Strategy CAGR/maxDD vs SMH + VOO B&H.
Data: Yahoo adjusted daily from 2015-01-01 (warmup), signals from 2016.
"""
import json, urllib.request, datetime, statistics, os
import numpy as np

COST = 0.0005
OOS = datetime.date(2022, 1, 1)
EVAL = datetime.date(2016, 1, 1)
HERE = os.path.dirname(os.path.abspath(__file__))
MAG7 = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"]

def fetch(sym):
    p1 = int(datetime.datetime(2015, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
    p2 = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
           f"?period1={p1}&period2={p2}&interval=1d&events=div,splits")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req))["chart"]["result"][0]
    ts, q = d["timestamp"], d["indicators"]["quote"][0]
    adj = d["indicators"]["adjclose"][0]["adjclose"]
    rows = []
    for i, t in enumerate(ts):
        if adj[i] is None or q["open"][i] is None or q["close"][i] in (None, 0):
            continue
        rows.append({"date": datetime.datetime.fromtimestamp(
                        t, datetime.timezone.utc).date(),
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

def base_entries(rows):
    adj = [r["adj"] for r in rows]
    e20, e200 = ema(adj, 20), ema(adj, 200)
    out, seen = [], set()
    for i in range(200, len(rows) - 1):
        if rows[i]["date"] < EVAL:
            continue
        if e20[i] and e200[i] and adj[i] <= e20[i] and adj[i - 1] > e20[i - 1] \
                and adj[i] > e200[i]:
            wk = rows[i]["date"].isocalendar()[:2]
            if wk in seen:
                continue
            seen.add(wk)
            out.append(i + 1)
    return out

def dip_entries(rows, level, trend_filter):
    """First close at/below -level vs trailing 252d adjclose high.
    Entry next open. trend_filter: require adj > EMA200 at signal."""
    adj = np.array([r["adj"] for r in rows])
    e200 = ema(list(adj), 200)
    hi = np.array([adj[max(0, i - 251):i + 1].max() for i in range(len(adj))])
    dd = adj / hi - 1
    out = []
    for i in range(252, len(rows) - 1):
        if rows[i]["date"] < EVAL:
            continue
        if dd[i] <= -level and dd[i - 1] > -level:
            if trend_filter and not (e200[i] and adj[i] > e200[i]):
                continue
            out.append(i + 1)
    return out

def verdict(p, med, rnd, n, oos=True):
    if p <= 0.50 or med < rnd:
        return "FAIL"
    if p >= 0.95 and med > rnd and (n >= 20 or not oos):
        return "PASS"
    return "INCONCLUSIVE"

def signal_cells(pairs, label):
    """pairs: list of (rows, entries). Pooled across tickers; random pool =
    all ticker-days in period (stratified only by construction)."""
    res = {}
    for period, lo, hi in [("IS", EVAL, OOS), ("OOS", OOS, datetime.date(2100, 1, 1))]:
        res[period] = {}
        for h in (21, 42, 63):
            sig, pool = [], []
            for rows, entries in pairs:
                adj = [r["adj"] for r in rows]
                sig += [adj[e + h] / rows[e]["aopen"] - 1 - COST for e in entries
                        if lo <= rows[e]["date"] < hi and e + h < len(rows)]
                pool += [adj[e + h] / rows[e]["aopen"] - 1 - COST
                         for e in range(252, len(rows) - h)
                         if lo <= rows[e]["date"] < hi]
            if not sig or not pool:
                res[period][h] = {"n": len(sig)}
                print(f"{label} {period} {h}d n={len(sig)} (no test)")
                continue
            med, rnd = statistics.median(sig), statistics.median(pool)
            rng = np.random.default_rng(42)
            pool_np = np.array(pool)
            below = 0
            for _ in range(10):  # batches of 1,000
                idx = rng.integers(0, len(pool_np), size=(1000, len(sig)))
                below += int((np.median(pool_np[idx], axis=1) < med).sum())
            p = below / 10000
            v = verdict(p, med, rnd, len(sig), oos=(period == "OOS"))
            res[period][h] = {"n": len(sig), "median": med, "random": rnd,
                              "P": p, "verdict": v}
            print(f"{label} {period} {h}d n={len(sig)} med={med:+.2%} "
                  f"random={rnd:+.2%} P={p:.3f} {v}")
    return res

def run_strategy(rows, entries, cash, tp=0.08, sl=-0.10, maxdays=30,
                 exit_below_ema200=False):
    adj = [r["adj"] for r in rows]
    e200 = ema(adj, 200)
    trades, busy = [], -1
    for e in entries:
        if e <= busy or e >= len(rows) - 1:
            continue
        entry = rows[e]["aopen"] * (1 + COST)
        cap = len(rows) - 1 if maxdays is None else min(e + maxdays, len(rows) - 1)
        exit_i, reason = cap, "time"
        for j in range(e, cap):
            r = adj[j] / entry - 1
            if tp is not None and r >= tp:
                exit_i, reason = j + 1, "tp"; break
            if sl is not None and r <= sl:
                exit_i, reason = j + 1, "sl"; break
            if exit_below_ema200 and e200[j] and adj[j] < e200[j]:
                exit_i, reason = j + 1, "trend"; break
        ret = rows[exit_i]["aopen"] * (1 - COST) / entry - 1
        trades.append({"entry_i": e, "exit_i": exit_i, "entry": rows[e]["date"],
                       "exit": rows[exit_i]["date"], "ret": ret, "reason": reason})
        busy = exit_i
    start = next(i for i, r in enumerate(rows) if r["date"] >= EVAL)
    eq, curve, in_mkt = 1.0, [], 0
    by_entry = {t["entry_i"]: t for t in trades}
    cur, prev_adj, prev_cash = None, None, None
    for i in range(start, len(rows)):
        d = rows[i]["date"]; c = cash.get(d)
        if cur is not None and i > cur["entry_i"]:
            eq *= adj[i] / prev_adj if i < cur["exit_i"] else rows[i]["aopen"] / prev_adj
            if i == cur["exit_i"]:
                eq *= (1 - COST)
                cur = None
        elif cur is None and prev_cash and c:
            eq *= c / prev_cash
        if i in by_entry:
            cur = by_entry[i]
            eq *= adj[i] / (rows[i]["aopen"] * (1 + COST))
            in_mkt += 1
        elif cur is not None:
            in_mkt += 1
        curve.append((d, eq)); prev_adj, prev_cash = adj[i], c
    return trades, curve, in_mkt / max(len(curve), 1)

def seg(curve, lo, hi):
    s = [(d, v) for d, v in curve if lo <= d < hi]
    if len(s) < 2:
        return None
    years = (s[-1][0] - s[0][0]).days / 365.25
    total = s[-1][1] / s[0][1] - 1
    peak, mdd = s[0][1], 0.0
    for _, v in s:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    return {"cagr": (1 + total) ** (1 / years) - 1, "total": total, "maxdd": mdd}

def bh(rows):
    start = next(i for i, r in enumerate(rows) if r["date"] >= EVAL)
    base = rows[start]["adj"]
    return [(r["date"], r["adj"] / base) for r in rows[start:]]

def main():
    out = {"signal": {}, "strategy": {}}
    smh, voo, sgov = fetch("SMH"), fetch("VOO"), fetch("SGOV")
    hyg, lqd = fetch("HYG"), fetch("LQD")
    cash = {r["date"]: r["adj"] for r in sgov}
    # credit proxy: HYG/LQD adjclose ratio, 21d change by date
    lqd_by = {r["date"]: r["adj"] for r in lqd}
    ratio = [(r["date"], r["adj"] / lqd_by[r["date"]]) for r in hyg if r["date"] in lqd_by]
    credit_widening = {}
    for i in range(21, len(ratio)):
        credit_widening[ratio[i][0]] = ratio[i][1] / ratio[i - 21][1] - 1 < 0
    print(f"SMH {smh[0]['date']}..{smh[-1]['date']} n={len(smh)}")

    base = base_entries(smh)
    entry_sets = {
        "base": base,
        "A5": dip_entries(smh, 0.05, True),
        "A8": dip_entries(smh, 0.08, True),
        "A10": dip_entries(smh, 0.10, True),
        "D_credit": [e for e in base
                     if credit_widening.get(smh[e - 1]["date"], False)],
        "F20": dip_entries(smh, 0.20, False),
    }
    for name, ent in entry_sets.items():
        print(f"\n== Signal {name} ({len(ent)} entries) ==")
        out["signal"][name] = signal_cells([(smh, ent)], name)

    # pooled Mag-7+SMH for A/F
    tickers = {"SMH": smh}
    for sym in MAG7:
        tickers[sym] = fetch(sym)
    for name, level, tf in [("pool_A5", 0.05, True), ("pool_A8", 0.08, True),
                            ("pool_A10", 0.10, True), ("pool_F20", 0.20, False)]:
        pairs = [(rows, dip_entries(rows, level, tf)) for rows in tickers.values()]
        print(f"\n== Signal {name} ({sum(len(e) for _, e in pairs)} entries) ==")
        out["signal"][name] = signal_cells(pairs, name)

    variants = {
        "base": (base, {}),
        "A5": (entry_sets["A5"], {}),
        "A8": (entry_sets["A8"], {}),
        "A10": (entry_sets["A10"], {}),
        "B1_nocap": (base, {"tp": None}),
        "B2_trendexit": (base, {"tp": None, "sl": None, "maxdays": None,
                                "exit_below_ema200": True}),
        "C63": (base, {"maxdays": 63}),
        "C126": (base, {"maxdays": 126}),
        "D_credit": (entry_sets["D_credit"], {}),
        "F30": (entry_sets["F20"], {}),
        "F126": (entry_sets["F20"], {"tp": None, "sl": None, "maxdays": 126}),
    }
    curves = {}
    print("\n== Strategy SMH variants ==")
    for name, (ent, kw) in variants.items():
        trades, curve, tim = run_strategy(smh, ent, cash, **kw)
        curves[name] = curve
        rec = {"trades": len(trades),
               "win": sum(t["ret"] > 0 for t in trades) / len(trades) if trades else None,
               "time_in_market": tim,
               "exits": {r: sum(t["reason"] == r for t in trades)
                         for r in ("tp", "sl", "time", "trend")}}
        for period, lo, hi in [("full", EVAL, datetime.date(2100, 1, 1)),
                               ("IS", EVAL, OOS), ("OOS", OOS, datetime.date(2100, 1, 1))]:
            rec[period] = seg(curve, lo, hi)
        out["strategy"][name] = rec
        print(f"{name}: trades={rec['trades']} win={rec['win']:.0%} tim={tim:.0%} "
              f"CAGR full={rec['full']['cagr']:+.1%} IS={rec['IS']['cagr']:+.1%} "
              f"OOS={rec['OOS']['cagr']:+.1%} OOS_DD={rec['OOS']['maxdd']:.1%}")
    # E core+add: 50% B&H + 50% base, no rebalance
    bhc = bh(smh)
    base_by = dict(curves["base"])
    e_curve = [(d, 0.5 * v + 0.5 * base_by[d]) for d, v in bhc if d in base_by]
    curves["E_core_add"] = e_curve
    rec = {"trades": out["strategy"]["base"]["trades"]}
    for period, lo, hi in [("full", EVAL, datetime.date(2100, 1, 1)),
                           ("IS", EVAL, OOS), ("OOS", OOS, datetime.date(2100, 1, 1))]:
        rec[period] = seg(e_curve, lo, hi)
    out["strategy"]["E_core_add"] = rec
    print(f"E_core_add: CAGR full={rec['full']['cagr']:+.1%} IS={rec['IS']['cagr']:+.1%} "
          f"OOS={rec['OOS']['cagr']:+.1%} OOS_DD={rec['OOS']['maxdd']:.1%}")
    for name, cv in [("smh_bh", bhc), ("voo_bh", bh(voo))]:
        out["strategy"][name] = {p: seg(cv, lo, hi) for p, lo, hi in
                                 [("full", EVAL, datetime.date(2100, 1, 1)),
                                  ("IS", EVAL, OOS), ("OOS", OOS, datetime.date(2100, 1, 1))]}
        s = out["strategy"][name]
        print(f"{name}: CAGR full={s['full']['cagr']:+.1%} IS={s['IS']['cagr']:+.1%} "
              f"OOS={s['OOS']['cagr']:+.1%} OOS_DD={s['OOS']['maxdd']:.1%}")
        curves[name] = cv

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(10, 5))
        for name in ["base", "A10", "B1_nocap", "C126", "D_credit",
                     "E_core_add", "F126", "smh_bh", "voo_bh"]:
            cv = curves[name]
            ax.plot([d for d, _ in cv], [v for _, v in cv], label=name, lw=1)
        ax.axvline(OOS, color="gray", ls="--", lw=1)
        ax.set_yscale("log"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
        ax.set_title("SMH rule variants vs buy-and-hold (log, 2016-2026)")
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "public-smh-improve-chart.png"), dpi=120)
        print("chart saved")
    except Exception as ex:
        print("chart failed", ex)

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    print("results.json saved")

if __name__ == "__main__" and "--chart" not in __import__("sys").argv:
    main()

# --- Chart/log/beta-alpha (backtest skill layout, Den Dec 16 2026) ---
def make_chart():
    """img/chart.webp: base rule vs SMH buy-and-hold vs S&P 500 (VOO)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    smh, voo, sgov = fetch("SMH"), fetch("VOO"), fetch("SGOV")
    cash = {r["date"]: r["adj"] for r in sgov}
    trades, curve, tim = run_strategy(smh, base_entries(smh), cash)
    curves = {"Strategy: SMH dip-in-uptrend base rule": curve,
              "Buy-and-hold: SMH": bh(smh),
              "S&P 500 (VOO)": bh(voo)}
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for label, c in curves.items():
        s = seg(c, EVAL, datetime.date(2100, 1, 1))
        ax.plot([d for d, _ in c], [v for _, v in c],
                label=f"{label}  CAGR {s['cagr']:+.1%}")
    ax.axvline(OOS, color="gray", linestyle="--", linewidth=1)
    ax.text(OOS, ax.get_ylim()[1], " OOS \u2192", va="top", fontsize=9)
    ax.set_yscale("log")
    ax.set_title("Public SMH improve: base rule vs SMH buy-and-hold vs S&P 500")
    ax.set_ylabel("Growth of $1 (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="upper left")
    _sret = {curve[i][0]: curve[i][1] / curve[i-1][1] - 1
             for i in range(1, len(curve))}
    _vrows = [r for r in voo if r["date"] >= EVAL]
    _vret = {_vrows[i]["date"]: _vrows[i]["adj"] / _vrows[i-1]["adj"] - 1
             for i in range(1, len(_vrows))}
    def _ba(lo):
        pairs = [(_sret[d], _vret[d]) for d in _sret if d in _vret and d >= lo]
        ms = sum(a for a, _ in pairs) / len(pairs)
        mv = sum(b for _, b in pairs) / len(pairs)
        beta = (sum((a-ms)*(b-mv) for a, b in pairs)
                / sum((b-mv)**2 for _, b in pairs))
        return beta, (ms - beta * mv) * 252
    _bf, _af = _ba(EVAL); _bo, _ao = _ba(OOS)
    ax.text(0.98, 0.04,
            f"Beta vs S&P 500 (VOO): full {_bf:.2f}, OOS {_bo:.2f}\n"
            f"Alpha (ann., rf=0): full {_af:+.1%}, OOS {_ao:+.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
            bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    out = os.path.join(HERE, "img", "chart.webp")
    fig.savefig(out, format="webp", dpi=130)
    plt.close(fig)
    print(f"chart: {out}")
    print(f"trades={len(trades)} time_in_market={tim:.1%}")
    # beta/alpha: daily strategy returns vs VOO, rf=0
    sret = {curve[i][0]: curve[i][1] / curve[i-1][1] - 1
            for i in range(1, len(curve))}
    vrows = [r for r in voo if r["date"] >= EVAL]
    vret = {vrows[i]["date"]: vrows[i]["adj"] / vrows[i-1]["adj"] - 1
            for i in range(1, len(vrows))}
    for name, lo in (("full", EVAL), ("OOS", OOS)):
        pairs = [(sret[d], vret[d]) for d in sret if d in vret and d >= lo]
        ms = sum(a for a, _ in pairs) / len(pairs)
        mv = sum(b for _, b in pairs) / len(pairs)
        cov = sum((a-ms)*(b-mv) for a, b in pairs)
        var = sum((b-mv)**2 for _, b in pairs)
        beta = cov / var
        alpha = (ms - beta * mv) * 252
        print(f"beta/alpha vs VOO ({name}, daily, rf=0, n={len(pairs)}): "
              f"beta {beta:.3f} alpha {alpha:+.2%}/yr")
    for label, c in curves.items():
        full = seg(c, EVAL, datetime.date(2100, 1, 1))
        oos = seg(c, OOS, datetime.date(2100, 1, 1))
        print(f"{label}: CAGR full {full['cagr']:+.2%} OOS {oos['cagr']:+.2%}")

if __name__ == "__main__" and "--chart" in __import__("sys").argv:
    make_chart()
