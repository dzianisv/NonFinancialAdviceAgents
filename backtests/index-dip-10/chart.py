"""Chart for index-dip-10 (H-126): ^GSPC drawdown with -10% episode signals,
and 63d median forward return by tier vs random-day benchmark."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import test as T

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "results.json")))
g = T.load("GSPC", "Close", "1950-01-03")
dd, _ = T.drawdown(g)
fig, (a, b) = plt.subplots(2, 1, figsize=(12, 9), gridspec_kw={"height_ratios": [2, 1.3]})
a.plot(dd.index, dd.values * 100, color="black", lw=0.6)
for lvl, col in [(-10, "gold"), (-15, "orange"), (-20, "orangered"), (-25, "red")]:
    a.axhline(lvl, color=col, ls="--", lw=0.8)
esc = {e["date"]: e for e in d["series"]["^GSPC"]["tiers"]["-10%"]["escalation"]["episodes"]}
for dt, e in esc.items():
    ts = pd.Timestamp(dt)
    col = "red" if e["reached_20"] else ("orange" if e["reached_15"] else "green")
    a.scatter([ts], [dd.loc[ts] * 100], color=col, s=28, zorder=3)
a.axvline(T.SPLIT, color="blue", ls=":", lw=1)
a.text(T.SPLIT, -55, " OOS start 2022", color="blue", fontsize=8)
a.set_title("^GSPC drawdown from trailing 252d closing high, 1950-2026. -10% episode signals: green = stopped above -15%, orange = reached -15%, red = became -20%+ bear")
a.set_ylabel("% from 52w closing high")
tiers = ["-10%", "-15%", "-20%", "-25%"]
x = np.arange(len(tiers))
w = 0.2
for k, (s, per, lab, col) in enumerate([
        ("^GSPC", "FULL", "S&P full 1950-", "steelblue"),
        ("^GSPC", "OOS_independent", "S&P OOS 2022-", "lightsteelblue"),
        ("^NDX", "FULL", "NDX full 1985-", "darkorange"),
        ("^NDX", "OOS_independent", "NDX OOS 2022-", "moccasin")]):
    vals = [d["series"][s]["tiers"][t]["episode"][per]["63d"]["median_pct"] or 0 for t in tiers]
    ns = [d["series"][s]["tiers"][t]["episode"][per]["63d"]["n"] for t in tiers]
    bars = b.bar(x + (k - 1.5) * w, vals, w, label=lab, color=col)
    for bar, n in zip(bars, ns):
        b.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2, f"n={n}", ha="center", fontsize=7)
for k, (s, per, col) in enumerate([("^GSPC", "FULL", "steelblue"), ("^GSPC", "OOS", "lightsteelblue"),
                                   ("^NDX", "FULL", "darkorange"), ("^NDX", "OOS", "moccasin")]):
    r = d["series"][s]["tiers"]["-10%"]["episode"][per]["63d"]["random_median_pct"]
    b.hlines(r, -0.5, 3.5, color=col, ls=":", lw=1.2)
b.set_xticks(x)
b.set_xticklabels(tiers)
b.set_ylabel("63d median fwd return, % (net 5 bps)")
ov = d["series"]["^GSPC"]["tiers"]["-10%"]["overlay_63d"]
b.set_title(f"Dotted lines = random-day 63d median. S&P -10% overlay (hold 63d after signal, else cash): beta {ov['beta_full']} full / {ov['beta_oos']} OOS, alpha {ov['alpha_full_pct']}% / {ov['alpha_oos_pct']}% ann.; CAGR {ov['cagr_pct']}% vs buy-and-hold {ov['buy_hold']['cagr_pct']}%", fontsize=8)
b.legend(fontsize=8, ncol=4)
plt.tight_layout()
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
plt.savefig(os.path.join(HERE, "img", "chart.webp"), dpi=110)
print("chart ok")
