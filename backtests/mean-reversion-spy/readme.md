# H-112 — "Mean Reversion" z-score rule (Instagram reel) on SPY

**Verdict: FAIL.** The reel's ±2σ rule, at its IS-selected window,
returned +12.47% out-of-sample (2022–2026) against +66.59% for simply
holding SPY. The timing is not noise — it beats a random
same-exposure long/short control at P = 0.992 — but on a strongly
drifting asset, fading every +2σ up-move with a short and sitting out
half the time costs far more than the snap-backs earn. Both windows
lose to buy-and-hold OOS and in IS, so this is not a parameter-picking
artifact. House rule: losing to buy-and-hold = FAIL as a return
strategy, whatever the random-control P.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-22 —
https://www.instagram.com/reel/DhRmgncR_rD/ ("6 Popular Algorithmic
Trading Strategies", panel 2 of 6; panel 1, Momentum, is H-111).

> z_t = (P_t − μ_t)/σ_t over a rolling window. LONG at −2σ, SHORT at
> +2σ, exit at the mean.

The reel names **no asset and no window**, and its own footer says
*"Illustrative signals · Not backtested results."* Everything below is
our operationalization, declared before the run — not the reel's.

## Method (pre-declared)

- **Asset: SPY** (house test asset). The reel is from a forex EA
  account but names no instrument — we picked SPY, the reel picked
  nothing. Asset-choice caveat: SPY has a strong upward drift, which is
  exactly what a symmetric long/short mean-reversion rule fights;
  results are for SPY only.
- **Rule:** μ, σ = rolling mean/std of closes over trailing w days.
  Flat and z < −2 → long; flat and z > +2 → short; long exits when
  z ≥ 0; short exits when z ≤ 0. No direct flips. Flat = cash at 0%
  (no T-bill series modelled — stated).
- **Execution:** signal from completed daily close t; position change
  executes at the next day's close (t+1), so the position earning day
  d's return is sig[d−2]. No look-ahead, no same-bar fill.
- **Costs:** 5 bps per unit position change; 2× sensitivity reported.
- **Windows:** w ∈ {20, 60} — **trial count N = 2**. Parameter selected
  on IS only (highest IS CAGR). Both rows shown.
- **Split:** IS = 2005-01-03…2021-12-31, OOS = 2022-01-01…2026-12-24
  (Yahoo adjusted closes, 5,530 rows). Headline = OOS. Full-period
  numbers are context, never evidence.
- **Benchmarks:** (a) buy-and-hold SPY; (b) random control — the
  strategy's own held-position vector (∈ {−1, 0, +1}) permuted within
  the OOS window (exact same long/short/flat fractions), 5,000
  permutations, same cost rule; P = fraction of random controls with
  OOS total return below the strategy's.
- **Episodes:** contiguous non-zero held stretches; per-episode return
  = SPY return over the held days in the position's direction, net of
  2 switch legs.
- **Alpha/beta:** daily Jensen regression vs SPY, rf schedule 3%
  (2005–2020) / 4% (2020–2026) per repo convention.
- **Verdict rule (house, mechanical):** FAIL if P ≤ 0.50 or the
  strategy's OOS total return is below buy-and-hold's; PASS needs
  P ≥ 0.95, OOS n ≥ 20 episodes, and beating both benchmarks.

## Results — OOS (2022-01-01…2026-12-24), headline

| | Total ret | CAGR | MaxDD | Vol | Exposure | Switches | Episodes n | Ep. median | P vs random | Alpha %/yr | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **w=20 (selected on IS)** | **+12.47%** | **2.39%** | **−14.91%** | 13.79% | 50.8% | 87 | 43 | +0.46% | 0.9920 | −3.05 | 0.301 |
| w=60 | +3.55% | 0.70% | −20.14% | 14.18% | 50.0% | 33 | 17 | +0.75% | 0.9872 | −5.09 | 0.356 |
| Buy-and-hold SPY | +66.59% | 10.81% | −24.50% | 17.61% | 100% | 0 | — | — | — | 0 | 1.000 |
| Random control (w=20 mix) | −43.12% median | — | — | — | 50.8% | — | — | — | — | — | — |

Median of the 2 trials (OOS CAGR): 1.55% — the IS winner is the better
trial OOS too, and it still trails buy-and-hold by 8.4 pp/yr. Selected
w=20 at 2× costs: OOS total +7.68% — costs shave a third of the small
gain but are not the cause of the shortfall; the short side and the
cash time are. Sharpe (rf schedule): strategy −0.05 vs buy-and-hold
0.44 OOS; alpha is negative at both windows (−3.05 and −5.09 %/yr) —
the rule destroys value relative to its own (low) beta. The one thing
it does deliver is a shallower drawdown (−14.91% vs −24.50%), bought
at ~54 points of total return.

Note the random control's deeply negative median (−43%): randomly
timed long/short exposure on SPY bleeds because random shorts fight
the drift. The strategy beating it at P = 0.992 says the z-score
timing has real information about *when* to be short — it just doesn't
have enough to pay for being short at all on this asset.

## Results — IS and full period (context only)

| w | IS CAGR | IS total | IS alpha/beta | Full CAGR | Full total | Full alpha/beta |
|---|---:|---:|---|---:|---:|---|
| 20 (selected) | 1.43% | +27.34% | −4.05 / 0.397 | 1.65% | +43.21% | −3.83 / 0.378 |
| 60 | −0.17% | −2.85% | −5.73 / 0.425 | 0.03% | +0.61% | −5.59 / 0.412 |
| Buy-and-hold | 10.56% | +450.54% | — | 10.61% | +817.14% | — |

Even in-sample the selected window earned 1.43%/yr against 10.56% for
holding, with a −36.28% max drawdown — worse than its OOS drawdown.
IS "selection" picked the less bad of two losers.

## OOS by year (selected w=20)

| Year | Strategy | Buy-and-hold |
|---|---:|---:|
| 2022 | +3.90% | −18.18% |
| 2023 | +8.23% | +26.18% |
| 2024 | −5.06% | +24.89% |
| 2025 | +4.63% | +17.72% |
| 2026 (to Dec 24) | +0.69% | +9.76% |

The rule wins exactly the year it is designed for — the 2022 bear
(+3.90% vs −18.18%) — and gives it back several times over in every
bull year, including a negative 2024 while SPY rose +24.89% (shorts
into a rising market). One good year out of five is the whole story.

## Caveats

- **One macro era.** OOS 2022–2026 is one draw: a bear, an AI bull, a
  drawdown, a crash — no 2008-type crisis, no long calm bull. The IS
  window (2005–2021, incl. 2008) tells the same story anyway.
- **Episodes cluster.** The 43 OOS episodes of w=20 concentrate around
  selloffs and snap-backs; they are not 43 independent tests. Treat P
  as an upper bound on confidence.
- **Asset choice is ours.** SPY is a single, survivorship-free asset,
  but the reel's home turf is forex, where pairs/ranges behave
  differently; a forex test would need its own row and its own run.
- **Cash at 0%** understates the strategy slightly (T-bills would add
  ~1 pp/yr at ~50% cash in 2022–2026). Nowhere near the 54-point gap.
- **The ±2σ thresholds and exit-at-mean are the reel's**; only the
  window and the asset are ours. A different threshold is a different
  hypothesis and would need its own ledger row.

## Audit

`audit.py` recomputes every headline OOS cell from `prices.csv` with
an independent loop-based code path: total return, switches, exposure,
episode n and median for both windows, plus buy-and-hold OOS — **all
11 checks matched results.json exactly (AUDIT PASS)**.

Files: `test.py` (runnable, fetches SPY if `prices.csv` is absent),
`prices.csv`, `results.json`, `log`, `img/chart.webp`.
