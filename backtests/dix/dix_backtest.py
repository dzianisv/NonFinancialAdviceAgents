#!/usr/bin/env python3
"""DIX/GEX backtest — do the analyse-smartmoney-darkpool bands predict S&P 500 returns?

Question: the skill used fixed DIX bands (>=45% accumulating, <=40% distributing,
40-45% neutral) borrowed from SqueezeMetrics' 2018 'Short Is Long' paper
(>=45% -> mean +5.3% next 60 market days vs +2.8% overall, 2011-2018 sample).
This script tests those bands, and trailing-252-session percentile bands, on the
full public series, split by era, with non-overlapping episodes to avoid counting
one rally dozens of times.

Data: https://squeezemetrics.com/monitor/static/DIX.csv (date, price=SPX, dix, gex),
downloaded at run time, not redistributed. Stdlib only.

Run from repo root:  python3 backtests/dix/dix_backtest.py
Writes backtests/dix/results/dix_summary.txt and prints it.
Educational analysis only — not financial advice.
"""
import csv, io, math, statistics, urllib.request
from pathlib import Path

URL = "https://squeezemetrics.com/monitor/static/DIX.csv"
ERAS = [("2011-2018 (paper sample)", "2011-01-01", "2018-12-31"),
        ("2019-2021", "2019-01-01", "2021-12-31"),
        ("2022+ (level shift)", "2022-01-01", "9999-12-31"),
        ("ALL", "0000-01-01", "9999-12-31")]

def load():
    raw = urllib.request.urlopen(URL, timeout=60).read().decode()
    rows = []
    for r in csv.DictReader(io.StringIO(raw)):
        rows.append((r["date"], float(r["price"]), float(r["dix"]), float(r["gex"])))
    rows.sort()
    return rows

def fwd(rows, i, h):
    return rows[i + h][1] / rows[i][1] - 1 if i + h < len(rows) else None

def stats(vals):
    if not vals:
        return "n=0"
    vals = sorted(vals)
    return (f"n={len(vals):4d} mean={statistics.mean(vals)*100:+6.2f}% "
            f"median={statistics.median(vals)*100:+6.2f}% "
            f"hit={sum(v > 0 for v in vals)/len(vals)*100:4.1f}% "
            f"p10={vals[len(vals)//10]*100:+6.2f}% p90={vals[9*len(vals)//10]*100:+6.2f}%")

def pct_rank(rows, i, window=252):
    """Percentile of today's DIX within the prior `window` sessions (excl. today)."""
    if i < window:
        return None
    prior = [r[2] for r in rows[i - window:i]]
    return sum(v < rows[i][2] for v in prior) / window

def main():
    rows = load()
    out = []
    out.append(f"DIX/GEX backtest  data {rows[0][0]}..{rows[-1][0]}  n={len(rows)} sessions")
    out.append(f"Latest: {rows[-1][0]} SPX={rows[-1][1]:.2f} DIX={rows[-1][2]*100:.2f}% "
               f"GEX=${rows[-1][3]/1e9:+.2f}B  DIX 252d percentile={pct_rank(rows, len(rows)-1)*100:.0f}th")
    med = {}
    for y in sorted({r[0][:4] for r in rows}):
        med[y] = statistics.median([r[2] for r in rows if r[0].startswith(y)]) * 100
    out.append("Median DIX by year: " + "  ".join(f"{y}={v:.1f}" for y, v in med.items()))

    for h in (21, 60):
        out.append(f"\n== Forward {h} sessions, FIXED bands (skill's old rule) ==")
        for name, lo, hi in ERAS:
            sel = [(i, r) for i, r in enumerate(rows) if lo <= r[0] <= hi]
            base = [fwd(rows, i, h) for i, _ in sel]
            base = [v for v in base if v is not None]
            out.append(f"-- {name}  base {stats(base)}")
            for label, test in [("DIX>=45%", lambda d: d >= 0.45),
                                ("40-45%", lambda d: 0.40 < d < 0.45),
                                ("DIX<=40%", lambda d: d <= 0.40)]:
                vals = [fwd(rows, i, h) for i, r in sel if test(r[2])]
                out.append(f"   {label:9s} {stats([v for v in vals if v is not None])}")

    for h in (21, 60):
        out.append(f"\n== Forward {h} sessions, trailing-252d PERCENTILE quintiles ==")
        for name, lo, hi in ERAS:
            out.append(f"-- {name}")
            for q in range(5):
                vals = []
                for i, r in enumerate(rows):
                    if not (lo <= r[0] <= hi):
                        continue
                    p = pct_rank(rows, i)
                    if p is not None and q / 5 <= p < (q + 1) / 5:
                        v = fwd(rows, i, h)
                        if v is not None:
                            vals.append(v)
                out.append(f"   Q{q+1} ({q*20}-{(q+1)*20}th pct) {stats(vals)}")

    out.append("\n== Non-overlapping episodes (enter signal, skip 60 sessions) ==")
    for label, test in [("DIX>=45%", lambda rows, i: rows[i][2] >= 0.45),
                        ("DIX top-quintile pct", lambda rows, i: (pct_rank(rows, i) or 0) >= 0.8),
                        ("DIX bottom-quintile pct", lambda rows, i: pct_rank(rows, i) is not None and pct_rank(rows, i) < 0.2)]:
        for name, lo, hi in ERAS:
            vals, i = [], 0
            while i < len(rows):
                if lo <= rows[i][0] <= hi and test(rows, i):
                    v = fwd(rows, i, 60)
                    if v is not None:
                        vals.append(v)
                    i += 60
                else:
                    i += 1
            out.append(f"   {label:24s} {name:26s} {stats(vals)}")

    out.append("\n== GEX sign -> next 21 sessions (return + realized vol, ann.) ==")
    for name, lo, hi in ERAS:
        for label, test in [("GEX<0", lambda g: g < 0), ("GEX>=0", lambda g: g >= 0)]:
            rets, vols = [], []
            for i, r in enumerate(rows):
                if lo <= r[0] <= hi and test(r[3]) and i + 21 < len(rows):
                    rets.append(fwd(rows, i, 21))
                    daily = [math.log(rows[j + 1][1] / rows[j][1]) for j in range(i, i + 21)]
                    vols.append(statistics.pstdev(daily) * math.sqrt(252))
            if rets:
                out.append(f"   {name:26s} {label:7s} {stats(rets)}  medVol={statistics.median(vols)*100:.1f}%")

    out.append("\nCaveats: overlapping windows inflate n in band/quintile tables (episodes table is the honest count);")
    out.append("SPX price return only (no dividends); DIX level shifted up after 2022 (see yearly medians),")
    out.append("so fixed bands compare different regimes; percentile uses prior 252 sessions only (no look-ahead).")
    text = "\n".join(out) + "\n"
    dest = Path(__file__).parent / "results" / "dix_summary.txt"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(text)
    print(text)

if __name__ == "__main__":
    main()
