#!/usr/bin/env python3
"""House-standard backtest of the Public.com SMH agent rule (live since 2026-12-15).

Rule (exact, from backtests/public-dip-in-uptrend/backtest.py, Dec 15):
  Signal at close t: adjclose crosses below EMA20 (adj[t]<=EMA20[t],
  adj[t-1]>EMA20[t-1]) while adj[t] > EMA200[t]. Max 1 signal per ISO week.
  Entry: next session open (adjusted). Exit: first close >= +8% or <= -10%
  vs entry -> exit next open; else exit open at entry+30 sessions.
  One position at a time. Idle cash in SGOV (live version); SGOV data starts
  2020-05, cash earns 0% before that (labeled).

House standard (Den 2026-12-12/16):
  Signal test: entry forward returns 21/42/63d vs same-ticker random-day
  benchmark, bootstrap P (10,000 resamples in batches of 1,000),
  IS <2022-01-01 / OOS >=2022-01-01 (OOS headline), 5bps cost per leg.
  PASS P>=0.95 + median>random + OOS n>=20; FAIL P<=0.50 or median<random;
  else INCONCLUSIVE.
  Strategy test: full rule CAGR / maxDD / win / time-in-market vs SMH and
  VOO buy-and-hold, IS and OOS separately.
  Selection-bias check: same rule on recoverable Dec 15 ETF set.
  TSM continuity: Dec 15 variants (EMA200+weekly cap; SMA200 no cap).
  Chart (Den 2026-12-16): img/chart.webp — strategy vs S&P 500 (VOO) vs
  SMH buy-and-hold equity curves, same period, normalized to 1.0, log
  scale, IS/OOS boundary marked, CAGR per line in legend.
  Storage layout: test.py, readme.md, log (run input+output), img/chart.webp.

Data: Yahoo Finance chart API daily adjusted prices from 2015-01-01
(EMA200 warmup), signals evaluated from 2016-01-01.
"""
import json, urllib.request, datetime, statistics, random, math, os

COST = 0.0005          # 5bps per leg
TP, SL, MAXDAYS = 0.08, -0.10, 30
OOS_START = datetime.date(2022, 1, 1)
EVAL_START = datetime.date(2016, 1, 1)
HERE = os.path.dirname(os.path.abspath(__file__))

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

def sma(vals, n):
    return [sum(vals[i - n + 1:i + 1]) / n if i >= n - 1 else None
            for i in range(len(vals))]

def signals(rows, trend="ema200", weekly_cap=True):
    """Return list of entry indices (signal close t -> entry open t+1)."""
    adj = [r["adj"] for r in rows]
    e20 = ema(adj, 20)
    tr = ema(adj, 200) if trend == "ema200" else sma(adj, 200)
    out, seen = [], set()
    for i in range(200, len(rows) - 1):
        if rows[i]["date"] < EVAL_START:
            continue
        if e20[i] and tr[i] and adj[i] <= e20[i] and adj[i - 1] > e20[i - 1] \
                and adj[i] > tr[i]:
            if weekly_cap:
                wk = rows[i]["date"].isocalendar()[:2]
                if wk in seen:
                    continue
                seen.add(wk)
            out.append(i + 1)
    return out

def verdict(p, med, rnd, n, oos=True):
    if p <= 0.50 or med < rnd:
        return "FAIL"
    if p >= 0.95 and med > rnd and (n >= 20 or not oos):
        return "PASS"
    return "INCONCLUSIVE"

def signal_test(rows, entries, label):
    adj = [r["adj"] for r in rows]
    res = {}
    for period, lo, hi in [("IS", EVAL_START, OOS_START),
                           ("OOS", OOS_START, datetime.date(2100, 1, 1))]:
        res[period] = {}
        for h in (21, 42, 63):
            sig = [adj[e + h] / rows[e]["aopen"] - 1 - COST
                   for e in entries
                   if lo <= rows[e]["date"] < hi and e + h < len(rows)]
            pool = [adj[e + h] / rows[e]["aopen"] - 1 - COST
                    for e in range(200, len(rows) - h)
                    if lo <= rows[e]["date"] < hi]
            if not sig or not pool:
                res[period][h] = {"n": len(sig)}
                continue
            med, rnd = statistics.median(sig), statistics.median(pool)
            rng = random.Random(42)
            below = 0
            for _ in range(10):                      # batches of 1,000
                for _ in range(1000):
                    sample = [pool[rng.randrange(len(pool))]
                              for _ in range(len(sig))]
                    if statistics.median(sample) < med:
                        below += 1
            p = below / 10000
            res[period][h] = {"n": len(sig), "median": med, "random": rnd,
                              "P": p, "verdict": verdict(p, med, rnd, len(sig),
                                                          oos=(period == "OOS"))}
            print(f"{label} {period} {h}d n={len(sig)} med={med:+.2%} "
                  f"random={rnd:+.2%} P={p:.3f} {res[period][h]['verdict']}")
    return res

def run_strategy(rows, entries, cash_by_date):
    """Sequential one-position trades + daily equity curve.
    cash_by_date: date -> SGOV adjclose (idle cash earns SGOV return)."""
    adj = [r["adj"] for r in rows]
    trades, busy_until = [], -1
    for e in entries:
        if e <= busy_until or e >= len(rows) - 1:
            continue
        entry = rows[e]["aopen"] * (1 + COST)
        exit_i, reason = min(e + MAXDAYS, len(rows) - 1), "time"
        for j in range(e, min(e + MAXDAYS, len(rows) - 1)):
            r = adj[j] / entry - 1
            if r >= TP:
                exit_i, reason = j + 1, "tp"; break
            if r <= SL:
                exit_i, reason = j + 1, "sl"; break
        ret = rows[exit_i]["aopen"] * (1 - COST) / entry - 1
        trades.append({"entry_i": e, "exit_i": exit_i,
                       "entry": rows[e]["date"], "exit": rows[exit_i]["date"],
                       "ret": ret, "reason": reason})
        busy_until = exit_i
    # daily equity: mark position to close, idle cash in SGOV (0% pre-2020-05)
    start_i = next(i for i, r in enumerate(rows) if r["date"] >= EVAL_START)
    eq, curve, in_mkt = 1.0, [], 0
    trade_by_entry = {t["entry_i"]: t for t in trades}
    cur, prev_adj, prev_cash = None, None, None
    for i in range(start_i, len(rows)):
        d = rows[i]["date"]
        cash = cash_by_date.get(d)
        if cur is not None and i > cur["entry_i"]:
            eq *= adj[i] / prev_adj if i < cur["exit_i"] else \
                  rows[i]["aopen"] / prev_adj
            if i == cur["exit_i"]:
                eq *= (1 - COST) / (1 + COST) * (1 + COST)  # exit cost adj.
                cur = None
        elif cur is None and prev_cash and cash:
            eq *= cash / prev_cash
        if i in trade_by_entry:
            cur = trade_by_entry[i]
            # entry-day mark: bought at open*(1+cost), marked at close
            eq *= adj[i] / (rows[i]["aopen"] * (1 + COST))
            in_mkt += 1
        elif cur is not None:
            in_mkt += 1
        curve.append((d, eq))
        prev_adj, prev_cash = adj[i], cash
    return trades, curve, in_mkt, len(curve)

def seg_stats(curve, lo, hi):
    seg = [(d, v) for d, v in curve if lo <= d < hi]
    if len(seg) < 2:
        return None
    years = (seg[-1][0] - seg[0][0]).days / 365.25
    total = seg[-1][1] / seg[0][1] - 1
    peak, mdd = seg[0][1], 0.0
    for _, v in seg:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    return {"cagr": (1 + total) ** (1 / years) - 1, "total": total,
            "maxdd": mdd, "years": years}

def beta_alpha(strat_curve, bench_curve, lo, hi):
    """CAPM beta/alpha of strategy daily returns vs benchmark (S&P 500/VOO),
    rf=0 (labeled). Alpha annualized as intercept*252."""
    bench = dict(bench_curve)
    xs, ys = [], []
    prev_s = prev_b = None
    for d, v in strat_curve:
        b = bench.get(d)
        if b is not None and prev_s is not None and prev_b is not None \
                and lo <= d < hi:
            xs.append(b / prev_b - 1); ys.append(v / prev_s - 1)
        if b is not None:
            prev_s, prev_b = v, b
    n = len(xs)
    mx, my = statistics.mean(xs), statistics.mean(ys)
    var = sum((x - mx) ** 2 for x in xs)
    beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / var
    alpha_d = my - beta * mx
    return {"n_days": n, "beta": beta, "alpha_ann": alpha_d * 252}

def bh_curve(rows):
    start_i = next(i for i, r in enumerate(rows) if r["date"] >= EVAL_START)
    base = rows[start_i]["adj"]
    return [(r["date"], r["adj"] / base) for r in rows[start_i:]]

def main():
    out = {}
    smh, voo, tsm, sgov = fetch("SMH"), fetch("VOO"), fetch("TSM"), fetch("SGOV")
    cash = {r["date"]: r["adj"] for r in sgov}
    print(f"SMH {smh[0]['date']}..{smh[-1]['date']} n={len(smh)} "
          f"SGOV from {sgov[0]['date']}")

    # 1) Signal test SMH
    ent = signals(smh)
    print(f"\n== Signal test SMH ({len(ent)} entries) ==")
    out["signal_smh"] = signal_test(smh, ent, "SMH")

    # 2) Strategy test SMH vs B&H
    trades, curve, in_mkt, ndays = run_strategy(smh, ent, cash)
    out["strategy_smh"] = {"trades": len(trades),
                           "win": sum(t["ret"] > 0 for t in trades) / len(trades),
                           "time_in_market": in_mkt / ndays,
                           "exits": {r: sum(t["reason"] == r for t in trades)
                                     for r in ("tp", "sl", "time")}}
    print(f"\n== Strategy SMH: trades={len(trades)} "
          f"win={out['strategy_smh']['win']:.0%} "
          f"time_in_market={in_mkt/ndays:.0%} exits={out['strategy_smh']['exits']}")
    curves = {"strategy": curve, "smh_bh": bh_curve(smh), "voo_bh": bh_curve(voo)}
    for name, cv in curves.items():
        out["strategy_smh"][name] = {}
        for period, lo, hi in [("full", EVAL_START, datetime.date(2100, 1, 1)),
                               ("IS", EVAL_START, OOS_START),
                               ("OOS", OOS_START, datetime.date(2100, 1, 1))]:
            s = seg_stats(cv, lo, hi)
            out["strategy_smh"][name][period] = s
            print(f"{name} {period}: CAGR={s['cagr']:+.1%} total={s['total']:+.1%} "
                  f"maxDD={s['maxdd']:.1%}")
    # beta/alpha vs S&P 500 (VOO), daily returns, rf=0
    out["beta_alpha_vs_sp500"] = {}
    print("\n== Beta/alpha vs S&P 500 (VOO, daily, rf=0) ==")
    for period, lo, hi in [("full", EVAL_START, datetime.date(2100, 1, 1)),
                           ("IS", EVAL_START, OOS_START),
                           ("OOS", OOS_START, datetime.date(2100, 1, 1))]:
        ba = beta_alpha(curve, curves["voo_bh"], lo, hi)
        out["beta_alpha_vs_sp500"][period] = ba
        print(f"{period}: beta={ba['beta']:.2f} alpha_ann={ba['alpha_ann']:+.1%} "
              f"n_days={ba['n_days']}")
    for period, lo, hi in [("IS", EVAL_START, OOS_START),
                           ("OOS", OOS_START, datetime.date(2100, 1, 1))]:
        sub = [t for t in trades if lo <= t["entry"] < hi]
        if sub:
            print(f"trades {period}: n={len(sub)} "
                  f"win={sum(t['ret']>0 for t in sub)/len(sub):.0%} "
                  f"avg={statistics.mean(t['ret'] for t in sub):+.2%}")
            out["strategy_smh"][f"trades_{period}"] = {
                "n": len(sub), "win": sum(t["ret"] > 0 for t in sub) / len(sub)}

    # 3) Selection-bias check: recoverable Dec 15 ETF set (46-list not saved;
    #    names from README tables) + required broad set
    etfs = ["SPY", "QQQ", "VOO", "SMH", "SOXX", "XLK", "XLF", "XLE", "GLD",
            "TLT", "MDY", "RSP", "IWM", "VGT", "PPA", "FTXL", "XSD", "PSI"]
    print("\n== Selection-bias check (same rule, full period) ==")
    sweep = []
    for sym in etfs:
        try:
            rows = smh if sym == "SMH" else fetch(sym)
        except Exception as ex:
            print(sym, "fetch failed", ex); continue
        e = signals(rows)
        tr, cv, im, nd = run_strategy(rows, e, cash)
        s = seg_stats(cv, EVAL_START, datetime.date(2100, 1, 1))
        bh = seg_stats(bh_curve(rows), EVAL_START, datetime.date(2100, 1, 1))
        sweep.append({"etf": sym, "trades": len(tr),
                      "win": sum(t["ret"] > 0 for t in tr) / len(tr) if tr else None,
                      "cagr": s["cagr"], "maxdd": s["maxdd"], "bh_cagr": bh["cagr"]})
        print(f"{sym}: trades={len(tr)} CAGR={s['cagr']:+.1%} DD={s['maxdd']:.1%} "
              f"B&H_CAGR={bh['cagr']:+.1%}")
    sweep.sort(key=lambda x: -x["cagr"])
    rank = [x["etf"] for x in sweep].index("SMH") + 1
    med_cagr = statistics.median(x["cagr"] for x in sweep)
    out["etf_sweep"] = {"rank_smh": rank, "of": len(sweep),
                        "median_cagr": med_cagr, "rows": sweep}
    print(f"SMH rank {rank}/{len(sweep)} by CAGR; median ETF CAGR={med_cagr:+.1%}")

    # 4) TSM continuity (Dec 15: EMA200+cap 48tr/62%/9.3%; SMA200 nocap 45/62/8.2)
    print("\n== TSM continuity ==")
    out["tsm"] = {}
    for label, trend, cap in [("ema200_weekly", "ema200", True),
                              ("sma200_nocap", "sma200", False)]:
        e = signals(tsm, trend=trend, weekly_cap=cap)
        tr, cv, im, nd = run_strategy(tsm, e, cash)
        s = seg_stats(cv, EVAL_START, datetime.date(2100, 1, 1))
        bh = seg_stats(bh_curve(tsm), EVAL_START, datetime.date(2100, 1, 1))
        out["tsm"][label] = {"trades": len(tr),
                             "win": sum(t["ret"] > 0 for t in tr) / len(tr),
                             "cagr": s["cagr"], "maxdd": s["maxdd"],
                             "bh_cagr": bh["cagr"]}
        print(f"TSM {label}: trades={len(tr)} "
              f"win={out['tsm'][label]['win']:.0%} CAGR={s['cagr']:+.1%} "
              f"DD={s['maxdd']:.1%} B&H={bh['cagr']:+.1%}")

    # Chart (Den 2026-12-16 rule): every backtest plots equity curves on one
    # chart — backtested strategy vs S&P 500 vs buy-and-hold of the asset,
    # same period, normalized to 1.0 at start.
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        labels = {"strategy": "Strategy (Public SMH rule, cash in SGOV)",
                  "smh_bh": "SMH buy-and-hold",
                  "voo_bh": "S&P 500 buy-and-hold (VOO)"}
        fig, ax = plt.subplots(figsize=(10, 5.5))
        for name, cv in curves.items():
            base = cv[0][1]
            st = out["strategy_smh"][name]
            label = (f"{labels[name]} — CAGR full {st['full']['cagr']:+.1%}, "
                     f"OOS {st['OOS']['cagr']:+.1%}")
            ax.plot([d for d, _ in cv], [v / base for _, v in cv],
                    label=label, lw=1.6)
        ax.axvline(OOS_START, color="gray", ls="--", lw=1)
        ax.text(OOS_START, 1.15, " OOS start 2022-01-01",
                va="bottom", ha="left", fontsize=8, color="gray",
                bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
        ax.set_yscale("log")   # SMH B&H grows ~16x; log keeps lines readable
        ax.set_ylabel("Equity (normalized to 1.0 at 2016-01-01, log scale)")
        ax.set_title("Public SMH strategy vs S&P 500 (VOO) vs SMH buy-and-hold")
        ax.legend(loc="upper left", fontsize=9); ax.grid(alpha=0.3, which="both")
        _ba = out["beta_alpha_vs_sp500"]
        ax.text(0.98, 0.04,
                f"Beta vs S&P 500 (VOO): full {_ba['full']['beta']:.2f}, "
                f"OOS {_ba['OOS']['beta']:.2f}\n"
                f"Alpha (ann., rf=0): full {_ba['full']['alpha_ann']:+.1%}, "
                f"OOS {_ba['OOS']['alpha_ann']:+.1%}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=10,
                bbox=dict(fc="white", ec="gray", alpha=0.85, pad=4))
        fig.tight_layout()
        os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
        fig.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=120)
        for fname in ("chart.png", "public-smh-chart.png"):
            fig.savefig(os.path.join(HERE, fname), dpi=120)
        print("chart saved: img/chart.webp (+ chart.png copies)")
    except Exception as ex:
        print("chart failed", ex)

    def default(o):
        return str(o)
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(out, f, indent=1, default=default)
    print("results.json saved")

class _Tee:
    """Write stdout to terminal and to `log` (run input + output, Den spec)."""
    def __init__(self, path):
        self.term = __import__("sys").stdout
        self.file = open(path, "w")
    def write(self, s):
        self.term.write(s); self.file.write(s)
    def flush(self):
        self.term.flush(); self.file.flush()

if __name__ == "__main__":
    import sys
    sys.stdout = _Tee(os.path.join(HERE, "log"))
    print("=== public-smh backtest run ===")
    print(f"command: python3 {' '.join(sys.argv)}")
    print(f"run_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}")
    print(f"parameters: COST={COST} TP={TP} SL={SL} MAXDAYS={MAXDAYS} "
          f"EVAL_START={EVAL_START} OOS_START={OOS_START}")
    print("rule: signal close crosses below EMA20 while above EMA200, "
          "max 1/ISO week; entry next open; exit +8%/-10%/30 sessions; "
          "one position; idle cash SGOV (0% before SGOV data)")
    print("data: Yahoo adjusted daily from 2015-01-01 (warmup), "
          "signals evaluated from 2016-01-01; benchmark S&P 500 = VOO")
    print("=== output ===")
    main()
