#!/usr/bin/env python3
"""Chart: current SPY drawdown path vs historical census episodes (aligned at peak)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

z = np.load("paths.npz", allow_pickle=True)
keys = [k for k in z.files if k.startswith("ep")]
fig, ax = plt.subplots(figsize=(11, 6))
paths = []
for k in keys:
    v = z[k][:400]
    paths.append(v)
    ax.plot(np.arange(len(v)), 100 * v, color="gray", lw=0.7, alpha=0.45)
L = max(len(p) for p in paths)
mat = np.full((len(paths), L), np.nan)
for i, p in enumerate(paths):
    mat[i, :len(p)] = p
med = np.nanmedian(mat, axis=0)
ax.plot(np.arange(L), 100 * med, color="black", lw=2, label="Historical median (SPY episodes reaching -10%, 1993-2026, n=12)")
cur = z["current"]
ax.plot(np.arange(len(cur)), 100 * cur, color="red", lw=2.2, label="Current episode: SPY from Oct 6 2026 peak (through Dec 17)")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("Trading days from peak")
ax.set_ylabel("Drawdown %")
ax.set_title("Selloff duration: current episode vs history")
ax.legend(loc="lower left", fontsize=8)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig("img/chart.webp", format="webp")
print("saved img/chart.webp")
