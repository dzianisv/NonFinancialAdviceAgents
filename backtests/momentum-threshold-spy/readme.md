# H-111 — "Momentum Trading" threshold rule (Instagram reel) on SPY

**Verdict: FAIL.** The reel's rule, given its most favourable IS-selected
lookback, returned +23.50% out-of-sample (2022–2026) against +66.59% for
simply holding SPY — and with a *deeper* maximum drawdown (−25.41% vs
−24.50%) despite being out of the market a third of the time. All three
lookbacks lose to buy-and-hold OOS, so this is not a parameter-picking
artifact. The timing does beat a random same-exposure control (P = 0.80
for the selected k), i.e. the signal is not pure noise — it just doesn't
pay for the time it spends in cash.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-24 —
https://www.instagram.com/reel/DhWrPBEtbAO/

> Momentum Mt = Pt / P(t−k) − 1. A BUY SIGNAL fires when momentum
> crosses above a threshold +θ = +1.5%. Caption: momentum shows when
> buying/selling pressure is building or weakening.

The reel names **no asset and no lookback k**, and its own footer says
*"Illustrative signals · Not backtested results."* Everything below is
our operationalization, declared before the run — not the reel's.

## Method (pre-declared)

- **Asset: SPY** (house test asset). The reel is from a forex EA account
  but names no instrument — we picked SPY, the reel picked nothing.
  Asset-choice caveat: results are for SPY only; nothing here tests the
  rule on forex pairs, where the account presumably sells it.
- **Rule:** long SPY while Mt > +1.5%, flat otherwise. Flat = cash at
  0% (no T-bill/SGOV series modelled — stated, conservative against the
  strategy by roughly the T-bill yield on ~35–50% of days).
- **Execution:** signal from completed daily close t; the position
  change executes at the next day's close (t+1), so the position earning
  day d's return is sig[d−2]. No look-ahead, no same-bar fill.
- **Costs:** 5 bps per switch leg, deducted on each day the held
  position changes; 2× sensitivity (10 bps) reported.
- **Lookbacks:** k ∈ {10, 21, 63} trading days — **trial count N = 3**.
  Parameter selected on IS only (highest IS CAGR). All three rows shown.
- **Split:** IS = 2005-01-03…2021-12-31, OOS = 2022-01-01…2026-12-24
  (Yahoo adjusted closes, 5,530 rows). Headline = OOS. Full-period
  numbers are context, never evidence.
- **Benchmarks:** (a) buy-and-hold SPY; (b) random control — the
  strategy's own held-position vector permuted within the OOS window
  (exact same time-in-market), 5,000 permutations, same cost rule;
  P = fraction of random controls with OOS total return below the
  strategy's.
- **Episodes:** contiguous held stretches; per-episode return = SPY
  return over the held days net of 2 switch legs.
- **Alpha/beta:** daily Jensen regression vs SPY, rf schedule 3%
  (2005–2020) / 4% (2020–2026) per repo convention.
- **Verdict rule (house, mechanical):** FAIL if P ≤ 0.50 or the
  strategy's OOS total return is below buy-and-hold's (losing to
  buy-and-hold = failing as a return strategy, whatever the win rate);
  PASS needs P ≥ 0.95, OOS n ≥ 20 episodes, and beating both benchmarks.

## Results — OOS (2022-01-01…2026-12-24), headline

| | Total ret | CAGR | MaxDD | Vol | Exposure | Switches | Episodes n | Ep. median | P vs random | Alpha %/yr | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **k=63 (selected on IS)** | **+23.50%** | **4.34%** | **−25.41%** | 10.23% | 65.4% | 53 | 26 | +0.24% | 0.8028 | −1.86 | 0.337 |
| k=21 | +35.25% | 6.26% | −11.72% | 9.29% | 48.7% | 122 | 61 | +0.01% | 0.9722 | +0.34 | 0.278 |
| k=10 | +12.86% | 2.46% | −10.88% | 8.36% | 38.3% | 169 | 84 | +0.11% | 0.8762 | −2.97 | 0.225 |
| Buy-and-hold SPY | +66.59% | 10.81% | −24.50% | 17.61% | 100% | 0 | — | — | — | 0 | 1.000 |
| Random control (k=63 exposure) | +5.28% median | — | — | — | 65.4% | — | — | — | — | — | — |

Median of the 3 trials (OOS CAGR): 4.34% — the IS winner *is* the median
trial OOS, so there is no winner's-curse gap to hide behind; the whole
family trails buy-and-hold by 4.5–8.4 pp/yr.

Selected k=63 at 2× costs (10 bps/leg): OOS total +20.26% — costs are
not what kills it; the missed exposure is (53 switches only). Sharpe
(rf schedule): strategy 0.08 vs buy-and-hold 0.44 OOS — it loses
risk-adjusted too, and its OOS maxDD is worse than buy-and-hold's
because the rule stayed long through most of the 2022 grind (2022:
−23.83% vs −18.18%) and then missed chunks of the recoveries.

## Results — IS and full period (context only)

| k | IS CAGR | IS total | IS alpha/beta | Full CAGR | Full total | Full alpha/beta |
|---|---:|---:|---|---:|---:|---|
| 63 (selected) | 5.33% | +141.67% | +0.07 / 0.290 | 5.10% | +198.47% | −0.36 / 0.299 |
| 21 | 3.10% | +67.93% | −1.67 / 0.231 | 3.80% | +127.12% | −1.21 / 0.240 |
| 10 | 0.49% | +8.58% | −4.16 / 0.220 | 0.93% | +22.55% | −3.89 / 0.221 |
| Buy-and-hold | 10.56% | +450.54% | — | 10.61% | +817.14% | — |

Even in-sample, every k trails buy-and-hold by 5+ pp/yr. The rule never
had an era where it beat holding SPY; IS "selection" picked the least
bad of three losers.

## OOS by year (selected k=63)

| Year | Strategy | Buy-and-hold |
|---|---:|---:|
| 2022 | −23.83% | −18.18% |
| 2023 | +17.49% | +26.18% |
| 2024 | +20.76% | +24.89% |
| 2025 | +12.92% | +17.72% |
| 2026 (to Dec 24) | +1.19% | +9.76% |

The shortfall is not one bad year: the strategy trails in **every**
OOS year, including the 2022 bear it is supposedly built to dodge —
with k=63 it was still long for most of the decline (momentum over 63
days stays positive deep into a slow bear). The shorter lookbacks did
dodge 2022 better (k=21: −3.33%, k=10: −7.90%) and k=21 even posts
P = 0.97 against the random control — but k=21 still ends OOS at
+35.25% vs +66.59% for holding. Dodging part of one bear does not repay
missing half of every bull.

## Caveats

- **One macro era.** OOS 2022–2026 is one draw: a bear, an AI bull, a
  drawdown, a crash — no 2008-type crisis, no long calm bull. A FAIL
  here is a fail for this era; the IS window (2005–2021, incl. 2008)
  tells the same story anyway.
- **Episodes cluster.** The 26 OOS episodes of k=63 are not 26
  independent tests; entries concentrate around trend turns. Treat P as
  an upper bound on confidence.
- **Asset choice is ours.** SPY is a single, survivorship-free asset
  (no universe bias), but the reel's home turf is forex; a forex test
  would need its own row and its own run — nothing here speaks for it.
- **Cash at 0%** understates the strategy slightly (T-bills would add
  ~1–1.5 pp/yr at these exposure levels in 2022–2026). Nowhere near
  enough to close a 43-point total-return gap.
- **Threshold and rule shape are the reel's** (+1.5%, cross/hold above);
  only k and the asset are ours. A different θ is a different hypothesis
  and would need its own ledger row.

## Audit

`audit.py` recomputes every headline OOS cell from `prices.csv` with an
independent loop-based code path: total return, switches, exposure,
episode n and median for all three k, plus buy-and-hold OOS — **all 16
checks matched results.json exactly (AUDIT PASS)**.

Files: `test.py` (runnable, fetches SPY if `prices.csv` is absent),
`prices.csv`, `results.json`, `log`, `img/chart.webp`.
