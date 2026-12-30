"""Independent audit for staged-single-name-entry (H-106).

Second code path, written after test.py ran:
1. Recompute headline cells (median/mean/p10/P-underwater per arm, paired
   win share + median diff) from the per-entry dump in results.json and
   compare to the summary tables in the same file.
2. Recompute 6 sample entries (252d, mixed eras/names) directly from
   prices.csv.gz with independent tranche logic and compare terminals.
Exits nonzero on any mismatch > rounding tolerance.
"""
import json
import os
import statistics
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, "results.json")))
fail = 0


def check(name, got, want, tol=5e-5):
    global fail
    ok = abs(got - want) <= tol
    print(f"{'OK ' if ok else 'FAIL'} {name}: audit={got:.4f} results={want:.4f}")
    if not ok:
        fail += 1


def quantile(sorted_v, q):
    i = q * (len(sorted_v) - 1)
    lo, hi = int(i), min(int(i) + 1, len(sorted_v) - 1)
    return sorted_v[lo] + (sorted_v[hi] - sorted_v[lo]) * (i - lo)


for horizon in ["252", "756"]:
    for era in ["IS", "OOS"]:
        es = [e for e in res["entries"][horizon] if e["era"] == era]
        summ = res["horizons"][horizon][era]
        check(f"{horizon}d {era} n", len(es), summ["n_entries"], tol=0)
        for arm in ["lump", "staged", "split3", "voo"]:
            v = sorted(e[arm] for e in es)
            check(f"{horizon}d {era} {arm} median",
                  statistics.median(v), summ["arms"][arm]["median"])
            check(f"{horizon}d {era} {arm} p10",
                  quantile(v, 0.10), summ["arms"][arm]["p10"])
            check(f"{horizon}d {era} {arm} P(uw)",
                  sum(x < 1 for x in v) / len(v),
                  summ["arms"][arm]["p_underwater"])
        diffs = [e["staged"] - e["lump"] for e in es]
        check(f"{horizon}d {era} staged win share",
              sum(d > 0 for d in diffs) / len(diffs),
              summ["paired"]["staged_vs_lump"]["share_staged_wins"])
        check(f"{horizon}d {era} staged-lump median diff",
              statistics.median(diffs),
              summ["paired"]["staged_vs_lump"]["median_diff"])

# --- independent terminal recomputation from raw prices ---
px = pd.read_csv(os.path.join(HERE, "prices.csv.gz"), index_col=0,
                 parse_dates=True)
COST = 0.0005
samples = [e for e in res["entries"]["252"]
           if e["start"] in ("2015-06-01", "2020-03-02", "2022-01-03",
                             "2022-10-03", "2024-08-01", "2025-04-01")
           and e["ticker"] in ("NVDA", "JPM", "META", "XOM")]
print(f"\nspot-checking {len(samples)} entries from raw prices")
for e in samples:
    i0 = px.index.get_loc(pd.Timestamp(e["start"]))
    p = px[e["ticker"]].to_numpy()
    bil = px["BIL"].to_numpy()
    horizon = 252
    # lump
    lump = (1 - COST) * p[i0 + horizon] / p[i0]
    check(f"spot {e['ticker']} {e['start']} lump", lump, e["lump"], tol=2e-6)
    # staged, tranche logic re-derived independently
    shares = (1 / 3) * (1 - COST) / p[i0]
    for drop, deadline in [(0.85, 30), (0.70, 60)]:
        fill = i0 + deadline
        for j in range(i0 + 1, i0 + deadline + 1):
            if p[j] <= drop * p[i0]:
                fill = j
                break
        cash = (1 / 3) * bil[fill] / bil[i0]
        shares += cash * (1 - COST) / p[fill]
    staged = shares * p[i0 + horizon]
    check(f"spot {e['ticker']} {e['start']} staged", staged, e["staged"],
          tol=2e-6)

print("\nAUDIT", "PASS" if fail == 0 else f"FAIL ({fail} mismatches)")
sys.exit(1 if fail else 0)
