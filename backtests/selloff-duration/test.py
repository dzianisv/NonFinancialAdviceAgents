#!/usr/bin/env python3
"""Selloff duration: how long does the panic last, how long to recover?

Part 1: date the Oct-Dec 2026 episode from closes (who peaked first, depth,
peak->trough days, Dec 17-18 bounce).
Part 2: named historical episodes of the same shape on SPY/QQQ (+ leader).
Part 3: mechanical census of every SPY drawdown episode reaching -10%
since 1993: peak->trough, trough->recovery (close back at prior peak),
bucketed by depth; recession-overlap split as the "fundamentals broke" proxy.

Analysis only. No entry/exit rule is tested; this measures durations.
"""
import json
import numpy as np
import pandas as pd
import yfinance as yf

TICKERS = ["NVDA", "MSFT", "TSM", "META", "GOOG", "AMZN", "MU", "SMH", "QQQ", "SPY"]

def closes(ticker, start="1993-01-01"):
    df = yf.download(ticker, start=start, auto_adjust=False, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df["Close"].dropna()

def ep_stats(s, peak_date, end=None):
    """Given close series and a peak date, find trough after peak and the
    first close back at/above the peak close (recovery)."""
    s = s.loc[:end] if end else s
    peak_px = s.loc[peak_date]
    after = s.loc[peak_date:]
    # recovery = first close back at/above the peak; trough = min before it
    rec_hits = after[after >= peak_px].iloc[1:]
    rec_date = rec_hits.index[0] if len(rec_hits) else None
    seg = after.loc[:rec_date] if rec_date is not None else after
    trough_date = seg.idxmin()
    trough_px = seg.min()
    return {
        "peak_date": str(peak_date.date()), "peak_px": round(float(peak_px), 2),
        "trough_date": str(trough_date.date()), "trough_px": round(float(trough_px), 2),
        "depth_pct": round(100 * (trough_px / peak_px - 1), 1),
        "peak_to_trough_cal_days": int((trough_date - peak_date).days),
        "peak_to_trough_td": int(len(s.loc[peak_date:trough_date]) - 1),
        "recovery_date": str(rec_date.date()) if rec_date is not None else None,
        "trough_to_recovery_cal_days": int((rec_date - trough_date).days) if rec_date is not None else None,
        "peak_to_recovery_cal_days": int((rec_date - peak_date).days) if rec_date is not None else None,
    }

# ---------------- Part 1: current episode ----------------
cur = {}
for t in TICKERS:
    s = closes(t, "2026-09-01")
    win = s.loc["2026-09-01":"2026-12-18"]
    peak_date = win.idxmax()
    st = ep_stats(win, peak_date)
    trough_date = pd.Timestamp(st["trough_date"])
    px_dec18 = float(win.iloc[-1])
    st["last_date"] = str(win.index[-1].date())
    st["px_last"] = round(px_dec18, 2)
    st["dd_last_pct"] = round(100 * (px_dec18 / st["peak_px"] - 1), 1)
    st["bounce_off_trough_pct"] = round(100 * (px_dec18 / st["trough_px"] - 1), 1)
    st["days_peak_to_dec18"] = int((win.index[-1] - peak_date).days)
    cur[t] = st

# ---------------- Part 2: named episodes ----------------
# (name, peak search window, asset dict)
NAMED = [
    ("2018 Q4 selloff", "2018-09-01", "2018-10-15"),
    ("2020 COVID crash", "2020-02-01", "2020-03-01"),
    ("2022 bear market", "2021-12-15", "2022-01-15"),
    ("2023 regional-bank dip", "2023-01-15", "2023-02-15"),
    ("Apr 2025 tariff crash", "2025-02-01", "2025-03-01"),
    ("Jul-Aug 2024 yen-carry dip", "2024-07-01", "2024-07-25"),
]
spy = closes("SPY")
qqq = closes("QQQ")
nvda = closes("NVDA", "2015-01-01")
meta = closes("META", "2015-01-01")
named = []
for name, w0, w1 in NAMED:
    row = {"episode": name}
    for label, s in [("SPY", spy), ("QQQ", qqq), ("NVDA", nvda), ("META", meta)]:
        win = s.loc[w0:w1]
        if len(win) == 0:
            continue
        st = ep_stats(s, win.idxmax(), end="2026-12-18")
        if st["depth_pct"] <= -5:
            row[label] = st
    named.append(row)

# ---------------- Part 3: mechanical census, SPY since 1993 ----------------
def census(s, threshold=-0.10):
    dd = s / s.cummax() - 1
    eps = []
    in_ep = False
    for i in range(len(s)):
        if not in_ep and dd.iloc[i] <= threshold:
            # peak = last cummax date before/at i
            peak_date = s.loc[: s.index[i]].idxmax() if False else s.iloc[: i + 1].idxmax()
            in_ep = True
            start_i = i
        elif in_ep:
            seg = s.loc[peak_date:]
            trough_date = seg.loc[: s.index[i]].idxmin() if False else None
            if s.iloc[i] >= s.loc[peak_date]:
                seg2 = s.loc[peak_date: s.index[i]]
                td = seg2.idxmin()
                eps.append(ep_stats(s, peak_date, end=s.index[i]))
                in_ep = False
    # an episode still open at series end is dropped (2026 handled in Part 1)
    return eps

eps = census(spy)
for e in eps:
    d = e["depth_pct"]
    e["bucket"] = "-10..-20" if d > -20 else ("-20..-30" if d > -30 else "<-30")
RECESSIONS = [("2001-03-01", "2001-11-30"), ("2007-12-01", "2009-06-30"), ("2020-02-01", "2020-04-30")]
def in_recession(e):
    p, t = pd.Timestamp(e["peak_date"]), pd.Timestamp(e["trough_date"])
    return any(p <= pd.Timestamp(b) and t >= pd.Timestamp(a) for a, b in RECESSIONS)
for e in eps:
    e["recession_overlap"] = in_recession(e)

def dist(rows, key):
    v = pd.Series([r[key] for r in rows if r[key] is not None], dtype=float)
    if len(v) == 0:
        return None
    return {"n": int(len(v)), "median": float(v.median()),
            "p25": float(v.quantile(.25)), "p75": float(v.quantile(.75)),
            "min": float(v.min()), "max": float(v.max())}

summary = {}
for label, rows in [("all", eps),
                    ("-10..-20", [e for e in eps if e["bucket"] == "-10..-20"]),
                    ("-20..-30", [e for e in eps if e["bucket"] == "-20..-30"]),
                    ("<-30", [e for e in eps if e["bucket"] == "<-30"]),
                    ("recession_overlap", [e for e in eps if e["recession_overlap"]]),
                    ("no_recession", [e for e in eps if not e["recession_overlap"]])]:
    summary[label] = {
        "n_episodes": len(rows),
        "depth_pct": dist(rows, "depth_pct"),
        "peak_to_trough_days": dist(rows, "peak_to_trough_cal_days"),
        "trough_to_recovery_days": dist(rows, "trough_to_recovery_cal_days"),
        "peak_to_recovery_days": dist(rows, "peak_to_recovery_cal_days"),
    }

out = {"current_episode": cur, "named_episodes": named,
       "census_episodes": eps, "distributions": summary}
with open("results.json", "w") as f:
    json.dump(out, f, indent=1, default=str)

print("=== PART 1: current episode (closes, Sep-Dec 2026) ===")
for t, st in sorted(cur.items(), key=lambda kv: kv[1]["peak_date"]):
    print(f"{t:5s} peak {st['peak_date']} {st['peak_px']:>9}  trough {st['trough_date']} "
          f"{st['depth_pct']:>6}%  ({st['peak_to_trough_cal_days']}d)  last {st['last_date']} {st['px_last']} "
          f"({st['dd_last_pct']}%, +{st['bounce_off_trough_pct']}% off trough)")
print("\n=== PART 2: named episodes ===")
for row in named:
    for label in ["SPY", "QQQ", "NVDA", "META"]:
        if label in row:
            st = row[label]
            print(f"{row['episode']:28s} {label:4s} {st['peak_date']} -> {st['trough_date']} "
                  f"{st['depth_pct']:>6}% ({st['peak_to_trough_cal_days']}d down), "
                  f"recovered {st['recovery_date']} (+{st['trough_to_recovery_cal_days']}d, total {st['peak_to_recovery_cal_days']}d)")
print("\n=== PART 3: SPY census since 1993, episodes reaching -10% ===")
for label, s in summary.items():
    print(f"{label:20s} n={s['n_episodes']:3d}  depth med {s['depth_pct']['median'] if s['depth_pct'] else '-'}"
          f"  peak->trough med {s['peak_to_trough_days']['median'] if s['peak_to_trough_days'] else '-'}d"
          f" (p25 {s['peak_to_trough_days']['p25'] if s['peak_to_trough_days'] else '-'}, p75 {s['peak_to_trough_days']['p75'] if s['peak_to_trough_days'] else '-'})"
          f"  trough->recovery med {s['trough_to_recovery_days']['median'] if s['trough_to_recovery_days'] else '-'}d"
          f" (p25 {s['trough_to_recovery_days']['p25'] if s['trough_to_recovery_days'] else '-'}, p75 {s['trough_to_recovery_days']['p75'] if s['trough_to_recovery_days'] else '-'})"
          f"  total med {s['peak_to_recovery_days']['median'] if s['peak_to_recovery_days'] else '-'}d")

# paths for chart: normalized drawdown paths of census episodes + current
paths = {}
for e in eps:
    seg = spy.loc[e["peak_date"]: e["recovery_date"]]
    paths[f"{e['peak_date']}"] = (seg / seg.iloc[0] - 1).values
cur_spy = spy.loc["2026-09-01":"2026-12-18"]
pk = cur_spy.idxmax()
cur_path = (cur_spy.loc[pk:] / cur_spy.loc[pk] - 1).values
np.savez("paths.npz", current=cur_path,
         **{f"ep{i}": v for i, v in enumerate(paths.values())},
         keys=np.array(list(paths.keys())))
print("\nCurrent SPY path days:", len(cur_path), " peak:", str(pk.date()))


# ---------------- Part 4 (playbook): what happens AFTER a -20% cross ----------------
# Per name/index: fresh first close <= tier below trailing 252d closing high
# (previous close above tier+5pp). Episode runs until price recovers to that
# high or 252 trading days pass. Non-overlapping.
POOL = ["NVDA", "MSFT", "META", "GOOG", "AMZN", "AAPL", "TSM", "AVGO"]
INDEX = ["SPY", "QQQ"]
hyg = closes("HYG", "2007-01-01"); lqd = closes("LQD", "2007-01-01")
ratio = (hyg / lqd).dropna()

def find_episodes(s, tier):
    hi = s.rolling(252, min_periods=60).max()
    dd = s / hi - 1
    eps_out, i = [], 0
    idx = s.index
    while i < len(s):
        if dd.iloc[i] <= tier:
            peak_px = hi.iloc[i]
            fwd = s.iloc[i:i + 253]
            rec = fwd[fwd >= peak_px]
            seg = s.iloc[i: i + 253] if len(rec) == 0 else s.iloc[i: list(s.index).index(rec.index[0]) + 1]
            trough_j = int(np.argmin(seg.values))
            eps_out.append({
                "i": i, "date": str(idx[i].date()), "px": float(s.iloc[i]),
                "peak_px": float(peak_px),
                "trough_px": float(seg.iloc[trough_j]),
                "trough_days_after": trough_j,
                "further_decline_pct": round(100 * (float(seg.iloc[trough_j]) / float(s.iloc[i]) - 1), 1),
                "seg": seg, "recovered": len(rec) > 0,
            })
            i = i + len(seg)  # non-overlapping: resume after recovery/window
        else:
            i += 1
    return eps_out

def widening_at(date):
    r = ratio.loc[:date]
    if len(r) < 22:
        return None
    return bool(r.iloc[-1] / r.iloc[-22] - 1 < 0)  # HYG/LQD falling = credit widening (house def)

def rule_outcomes(s, ep):
    """Returns per-rule: avg entry px, entry premium over trough %, underwater
    trading days of blended position (cap: days to seg end), ret 252td after cross."""
    i = ep["i"]; seg = ep["seg"]
    px = s.values; n = len(s)
    def ret12(entry_i):
        j = min(entry_i + 252, n - 1)
        return None
    def eval_entries(entries):
        # entries: list of (offset_in_seg, weight, price)
        tot_w = sum(w for _, w, _ in entries)
        avg = sum(w * p for _, w, p in entries) / tot_w
        # underwater days: blended value (weights at entry prices, cash earns 0) vs cost
        uw = 0
        for k in range(len(seg)):
            val, cost = 0.0, 0.0
            for off, w, p in entries:
                if k >= off:
                    val += w * seg.iloc[k] / p; cost += w
                else:
                    val += w; cost += w
            if val < cost - 1e-9:
                uw += 1
            elif k > 0 and val >= cost:
                pass
        j = min(i + 252, n - 1)
        blended_ret = None
        if j > i:
            val = 0.0
            for off, w, p in entries:
                ei = i + off
                val += w * (px[min(ei + (j - ei), j)] / p) if ei <= j else w
            blended_ret = round(100 * (val / tot_w - 1), 1)
        return {"avg_entry": round(avg, 2),
                "entry_vs_trough_pct": round(100 * (avg / ep["trough_px"] - 1), 1),
                "underwater_td": uw, "ret_252td_from_cross_pct": blended_ret}
    cross_px = ep["px"]; peak = ep["peak_px"]
    out = {}
    out["a_allin_20"] = eval_entries([(0, 1.0, cross_px)])
    # (b) staged tiers -20/-30/-40 of peak
    ent = [(0, 1 / 3, cross_px)]
    for tier in (-0.30, -0.40):
        lvl = peak * (1 + tier)
        hits = seg[seg <= lvl]
        if len(hits):
            ent.append((list(seg.index).index(hits.index[0]), 1 / 3, float(hits.iloc[0])))
    out["b_staged_tiers"] = eval_entries(ent)
    # (c) half now, half +63td
    if len(seg) > 63:
        out["c_half_time"] = eval_entries([(0, 0.5, cross_px), (63, 0.5, float(seg.iloc[63]))])
    else:
        out["c_half_time"] = eval_entries([(0, 1.0, cross_px)])
    # (d) wait for 150d MA reclaim after cross
    ma = s.rolling(150).mean()
    rec_i = None
    for k in range(i, min(i + 253, n)):
        if px[k] > ma.iloc[k]:
            rec_i = k; break
    if rec_i is not None:
        off = rec_i - i
        if off < len(seg):
            out["d_ma_reclaim"] = eval_entries([(off, 1.0, float(seg.iloc[off]))])
    # (e) regime: widening -> all-in; narrowing -> staged
    w = widening_at(ep["date"])
    out["e_regime"] = out["a_allin_20"] if w else out["b_staged_tiers"]
    out["e_widening"] = w
    return out

playbook = {}
for group, tickers in [("megacap_names", POOL), ("index", INDEX)]:
    for tier, tlabel in [(-0.20, "-20"), (-0.25, "-25"), (-0.30, "-30")]:
        rows, rule_rows = [], []
        for t in tickers:
            s = closes(t, "2005-01-01")
            for ep in find_episodes(s, tier):
                if pd.Timestamp(ep["date"]) < pd.Timestamp("2006-01-01"):
                    continue
                rows.append({"ticker": t, **{k: ep[k] for k in
                             ["date", "further_decline_pct", "trough_days_after"]}})
                if tier == -0.20:
                    ro = rule_outcomes(s, ep)
                    rule_rows.append({"ticker": t, "date": ep["date"], **ro})
        def q(vals, qs=(50, 75, 90)):
            v = pd.Series(vals, dtype=float)
            return {f"p{q}": round(float(v.quantile(q / 100)), 1) for q in qs} if len(v) else {}
        playbook[f"{group}_{tlabel}"] = {
            "n_episodes": len(rows),
            # decline magnitude as positive %: p90 = bad tail (deepest falls)
            "further_decline_pct": q([-r["further_decline_pct"] for r in rows]),
            "days_cross_to_trough": q([r["trough_days_after"] for r in rows]),
            "episodes": rows,
        }
        if rule_rows:
            agg = {}
            for rule in ["a_allin_20", "b_staged_tiers", "c_half_time", "d_ma_reclaim", "e_regime"]:
                rr = [r[rule] for r in rule_rows if rule in r and r[rule]]
                if rr:
                    agg[rule] = {
                        "n": len(rr),
                        "med_entry_vs_trough_pct": float(np.median([x["entry_vs_trough_pct"] for x in rr])),
                        "med_underwater_td": float(np.median([x["underwater_td"] for x in rr])),
                        "med_ret_252td_pct": float(np.median([x["ret_252td_from_cross_pct"] for x in rr if x["ret_252td_from_cross_pct"] is not None])),
                    }
            playbook[f"{group}_rules_at_-20"] = agg
            playbook[f"{group}_rule_rows"] = rule_rows

out["playbook"] = playbook
with open("results.json", "w") as f:
    json.dump(out, f, indent=1, default=str)

print("\n=== PART 4: after the cross — further decline to trough ===")
for k, v in playbook.items():
    if "episodes" in v:
        print(f"{k:22s} n={v['n_episodes']:3d}  further decline (magnitude) p50 {v['further_decline_pct'].get('p50')}%"
              f" p75 {v['further_decline_pct'].get('p75')}% p90 {v['further_decline_pct'].get('p90')}%"
              f"  days->trough p50 {v['days_cross_to_trough'].get('p50')} p75 {v['days_cross_to_trough'].get('p75')} p90 {v['days_cross_to_trough'].get('p90')}")
print("\n=== PART 4: cold rules at first -20% cross ===")
for g in ["megacap_names", "index"]:
    agg = playbook.get(f"{g}_rules_at_-20", {})
    for rule, a in agg.items():
        print(f"{g:14s} {rule:16s} n={a['n']:3d}  med entry vs trough +{a['med_entry_vs_trough_pct']}%"
              f"  med underwater {a['med_underwater_td']} td  med 252td ret {a['med_ret_252td_pct']}%")

# NVDA 2026 worked case
nv = closes("NVDA", "2026-09-01")
hi252 = 239.24
print("\n=== NVDA 2026 case (peak close $239.24, Oct 6) ===")
for tier in (-0.20, -0.25, -0.268, -0.30, -0.35, -0.40, -0.50):
    lvl = hi252 * (1 + tier)
    hits = nv[nv <= lvl]
    if len(hits):
        print(f"tier {tier:+.1%}: level ${lvl:.2f}  first close <= level: {hits.index[0].date()} at ${float(hits.iloc[0]):.2f}")
tr = nv.min(); print(f"trough: {nv.idxmin().date()} ${float(tr):.2f} ({100*(tr/hi252-1):.1f}%)")
print(f"Den avg $175 = {100*(175/hi252-1):.1f}% vs peak; trough was {100*(float(tr)/175-1):.1f}% below $175")
