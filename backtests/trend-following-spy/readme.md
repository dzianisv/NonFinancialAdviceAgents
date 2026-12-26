# H-113 — "Trend Following" EMA-crossover rule (Instagram reel) on SPY

**Verdict: FAIL.** The reel's rule as drawn — long/short on the sign of
EMA_fast − EMA_slow — at its IS-selected pair (10/50) *lost* 13.72%
out-of-sample (2022–2026) while buy-and-hold SPY gained +66.59%. All
three EMA pairs lose to buy-and-hold OOS in the long/short variant,
and all three lose in the long/flat variant too. The short side is the
main destroyer: it converts the 2022 bear it is meant to profit from
into the strategy's worst relative years (20/100 was −30.77% in 2022
vs −18.18% for holding — whipsawed long/short through the chop). House
rule: losing to buy-and-hold = FAIL as a return strategy.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-22 —
https://www.instagram.com/reel/DhRmgncR_rD/ ("6 Popular Algorithmic
Trading Strategies", panel 3 of 6; panel 1, Momentum, is H-111).

> s_t = sign(EMA_fast − EMA_slow). Ride the trend: long above, short
> below.

The reel names **no asset and no EMA pair**, and its own footer says
*"Illustrative signals · Not backtested results."* Everything below is
our operationalization, declared before the run — not the reel's.

## Method (pre-declared)

- **Asset: SPY** (house test asset). The reel is from a forex EA
  account but names no instrument — we picked SPY, the reel picked
  nothing. Asset-choice caveat: results are for SPY only.
- **Primary variant = long/short as drawn:** +1 while EMA_fast >
  EMA_slow, −1 while below; always in the market once the slow EMA
  exists. **Secondary variant = long/flat** (+1 / cash 0%), reported
  for every pair in the same suite; it plays no part in selection.
- **Execution:** signal from completed daily close t; position change
  executes at the next day's close (t+1), so the position earning day
  d's return is sig[d−2]. No look-ahead, no same-bar fill.
- **Costs:** 5 bps per unit position change (a long↔short flip costs
  2 units = 10 bps); 2× sensitivity reported.
- **EMA pairs:** (10,50), (20,100), (50,200) — **trial count N = 3**
  parameter sets. Selected on IS only, by the primary variant's IS
  CAGR. All rows shown, both variants.
- **Split:** IS = 2005-01-03…2021-12-31, OOS = 2022-01-01…2026-12-24
  (Yahoo adjusted closes, 5,530 rows). Headline = OOS. Full-period
  numbers are context, never evidence.
- **Benchmarks:** (a) buy-and-hold SPY; (b) random control — the
  variant's own held-position vector permuted within the OOS window
  (exact same time-in-market / long-short mix), 5,000 permutations,
  same cost rule; P = fraction of random controls with OOS total
  return below the strategy's.
- **Episodes:** contiguous stretches at one held sign; per-episode
  return = SPY return over the held days in the position's direction,
  net of 2 switch legs.
- **Alpha/beta:** daily Jensen regression vs SPY, rf schedule 3%
  (2005–2020) / 4% (2020–2026) per repo convention.
- **Verdict rule (house, mechanical, on the primary variant):** FAIL
  if P ≤ 0.50 or the strategy's OOS total return is below
  buy-and-hold's; PASS needs P ≥ 0.95, OOS n ≥ 20 episodes, and
  beating both benchmarks.

## Results — OOS (2022-01-01…2026-12-24), headline

Primary variant (long/short, as drawn):

| Pair | Total ret | CAGR | MaxDD | Switches (units) | Episodes n | Ep. median | P vs random | Alpha %/yr | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **10/50 (selected on IS)** | **−13.72%** | **−2.92%** | **−33.58%** | 54 | 27 | −2.59% | 0.7160 | −3.44 | −0.252 |
| 20/100 | −26.38% | −5.97% | −36.05% | 34 | 17 | −4.35% | 0.4358 | −7.55 | −0.136 |
| 50/200 | +18.02% | +3.39% | −26.04% | 12 | 6 | −2.42% | 0.7808 | −2.18 | +0.392 |
| Buy-and-hold SPY | +66.59% | +10.81% | −24.50% | 0 | — | — | — | 0 | 1.000 |
| Random control (10/50 L/S mix) | −28.67% median | — | — | — | — | — | — | — | — |

Secondary variant (long/flat, same pairs):

| Pair | Total ret | CAGR | MaxDD | Exposure | Episodes n | P vs random | Alpha %/yr | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10/50 | +25.81% | +4.73% | −21.87% | 71.0% | 13 | 0.7618 | −1.72 | 0.374 |
| 20/100 | +15.71% | +2.98% | −25.73% | 75.1% | 8 | 0.4768 | −3.77 | 0.432 |
| 50/200 | +43.54% | +7.54% | −18.76% | 82.7% | 3 | 0.7918 | −1.09 | 0.696 |

Median of the 3 primary trials (OOS CAGR): −2.92% — the IS winner is
the median trial OOS; the family is uniformly bad, not mis-picked.
Dropping the short side (long/flat) improves every pair by 30–40
points of total return and still loses to holding by 23–51 points:
the crossover's exit timing gives back too much of each trend, and
what remains is a lower-beta, negative-alpha shadow of buy-and-hold
(best long/flat alpha is still −1.09 %/yr). Selected pair at 2×
costs: −16.02% (L/S) — costs are a footnote; whipsaw is the story.
Median episode return is negative for every long/short pair (−2.42%
to −4.35%): most crossover "trends" on SPY are false starts, and the
few real ones don't pay for the rest at these speeds.

## Results — IS and full period (context only)

Primary (long/short) IS CAGR: 10/50 **3.42%** (selected), 20/100 1.75%,
50/200 2.82% — against buy-and-hold's 10.56%. Even in-sample, with
2008 and 2020 in the window, no pair came within 7 pp/yr of holding.
Long/flat IS CAGRs were higher (8.28 / 7.26 / 7.56%) and still below
holding. Full-period primary totals: 10/50 +52.88%, 20/100 −1.18%,
50/200 +89.17% vs buy-and-hold +817.14% (results.json `periods.full`).

## OOS by year (selected 10/50, long/short)

| Year | Strategy | Buy-and-hold |
|---|---:|---:|
| 2022 | −21.73% | −18.18% |
| 2023 | −6.47% | +26.18% |
| 2024 | +2.21% | +24.89% |
| 2025 | +12.91% | +17.72% |
| 2026 (to Dec 24) | +2.13% | +9.76% |

The strategy loses to holding in **every** OOS year — including 2022,
the bear market that is the entire sales pitch for long/short trend
following. It was short or flipping through most of the decline and
still finished the year behind a passive holder, then stayed behind
through the recovery it was late to re-enter.

## Caveats

- **One macro era.** OOS 2022–2026 is one draw: a bear, an AI bull, a
  drawdown, a crash — no 2008-type crisis. The IS window (2005–2021,
  incl. 2008 and the 2020 crash) tells the same story anyway: trend
  following's classic home is futures/forex diversification, not a
  single equity index traded alone.
- **Episodes cluster / small n at slow pairs.** 50/200 has only 6 OOS
  episodes (3 long/flat); its better numbers are a handful of long
  holds, not a sample. Treat all P values as upper bounds.
- **Asset choice is ours.** SPY only; the reel's home turf is forex.
  A diversified-futures trend test would be a different hypothesis
  with its own row — nothing here speaks for or against it.
- **Cash at 0%** in the long/flat variant understates it slightly
  (~1 pp/yr at 2022–2026 T-bill rates on ~25% cash). Irrelevant
  against a 23–51 point gap.
- **EMA spans and the sign rule are the reel's shape**; only the spans
  and the asset are ours. Other spans are other hypotheses.

## Audit

`audit.py` recomputes every headline OOS cell from `prices.csv` with
an independent loop-based EMA implementation: total return, switches,
exposure, episode n and median for all three pairs × both variants,
plus buy-and-hold OOS — **all 31 checks matched results.json exactly
(AUDIT PASS)**.

Files: `test.py` (runnable, fetches SPY if `prices.csv` is absent),
`prices.csv`, `results.json`, `log`, `img/chart.webp`.
