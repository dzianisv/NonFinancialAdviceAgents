# H-115 — "Breakout" Donchian rule (Instagram reel) on SPY

**Verdict: FAIL.** The reel's breakout entry with our Donchian exit,
at its IS-selected window (n=100), returned +30.06% out-of-sample
(2022–2026) against +66.59% for simply holding SPY. All three windows
lose to buy-and-hold OOS. This is the least-bad family of the reel's
six panels so far — every window makes money, drawdowns are much
shallower (−9.78% to −22.63% vs −24.50%), and the fastest window even
posts positive OOS alpha — but it is a return strategy judged on
return, and it surrenders 24–55 points of total return for that
cushion. House rule: losing to buy-and-hold = FAIL as a return
strategy. The selected window also has only 6 OOS episodes, below the
20-episode floor, so no PASS was possible for it regardless.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-22 —
https://www.instagram.com/reel/DhRmgncR_rD/ ("6 Popular Algorithmic
Trading Strategies", panel 5 of 6; panel 1, Momentum, is H-111).

> Enter when price breaks the prior range high (close above the max
> close of the prior n days). The panel draws an "Exit" level below
> the entry.

The reel names **no asset, no n, and no exit rule**, and its own
footer says *"Illustrative signals · Not backtested results."*
Everything below is our operationalization, declared before the run —
not the reel's.

## Method (pre-declared)

- **Asset: SPY** (house test asset). The reel is from a forex EA
  account but names no instrument — we picked SPY, the reel picked
  nothing. Asset-choice caveat: results are for SPY only.
- **Entry:** flat and close_t > max(close of prior n days) → long.
- **Exit (our choice, Donchian-style):** long and close_t < min(close
  of prior m days) → flat, with m = n//2 (20→10, 55→27, 100→50). The
  reel shows only an "Exit" level; the exit rule is declared as ours.
- **Windows:** n ∈ {20, 55, 100} — **trial count N = 3**. Parameter
  selected on IS only (highest IS CAGR). All three rows shown; the
  exit window is tied to n by the declared m = n//2 rule, not tuned
  separately.
- **Execution:** signal from completed daily close t; position change
  executes at the next day's close (t+1), so the position earning day
  d's return is sig[d−2]. Entry/exit comparisons use closes strictly
  before t. No look-ahead, no same-bar fill.
- **Costs:** 5 bps per switch leg; 2× sensitivity reported. Cash (0%)
  while flat.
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
  strategy's OOS total return is below buy-and-hold's; PASS needs
  P ≥ 0.95, OOS n ≥ 20 episodes, and beating both benchmarks.

## Results — OOS (2022-01-01…2026-12-24), headline

| | Total ret | CAGR | MaxDD | Vol | Exposure | Switches | Episodes n | Ep. median | P vs random | Alpha %/yr | Beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| n=20 | +42.48% | 7.38% | −9.78% | 9.29% | 51.9% | 53 | 26 | −0.59% | 0.9760 | +1.39 | 0.278 |
| n=55 | +11.38% | 2.19% | −22.63% | 9.21% | 56.7% | 25 | 12 | +0.58% | 0.7358 | −3.54 | 0.273 |
| **n=100 (selected on IS)** | **+30.06%** | **5.43%** | **−15.31%** | 9.54% | 60.5% | 13 | 6 | +5.84% | 0.9058 | −0.54 | 0.293 |
| Buy-and-hold SPY | +66.59% | 10.81% | −24.50% | 17.61% | 100% | 0 | — | — | — | 0 | 1.000 |
| Random control (n=100 exposure) | +0.98% median | — | — | — | 60.5% | — | — | — | — | — | — |

Median of the 3 trials (OOS CAGR): 5.43% — the IS winner is again the
median trial; no winner's-curse gap. Selected n=100 at 2× costs:
+29.21% (13 switches — costs are irrelevant at this turnover).

Two honest credits. First, the drawdown profile is real: n=20's OOS
maxDD is −9.78% vs −24.50% for holding, at about half the volatility
— as *insurance* this family behaves the way its fans claim. Second,
n=20 (not selected: IS CAGR 4.73% vs n=100's 5.82%) clears the
statistical bar on its own row — P = 0.976, n = 26 episodes, alpha
+1.39%/yr — and *still* loses to buy-and-hold by 24 points, because
insurance that pays in calm decades is a cost, not a return. The
verdict is on the IS-selected configuration per the house rule, and
even cherry-picking the best OOS row after the fact would not change
it: no row beats holding.

## Results — IS and full period (context only)

| n | IS CAGR | IS total | IS alpha/beta | Full CAGR | Full total | Full alpha/beta |
|---|---:|---:|---|---:|---:|---|
| 20 | 4.73% | +119.16% | −0.08 / 0.228 | 5.32% | +212.27% | +0.26 / 0.238 |
| 55 | 4.38% | +107.03% | −0.53 / 0.246 | 3.88% | +130.60% | −1.21 / 0.251 |
| 100 (selected) | 5.82% | +161.41% | +0.78 / 0.254 | 5.73% | +239.98% | +0.48 / 0.262 |
| Buy-and-hold | 10.56% | +450.54% | — | 10.61% | +817.14% | — |

In-sample the family
already trailed holding by ~5–6 pp/yr at every window, with much
shallower drawdowns (IS maxDD −14.20% to −24.73% vs −55.19%) — the
same insurance-at-a-price shape in both eras.

## OOS by year (selected n=100)

| Year | Strategy | Buy-and-hold |
|---|---:|---:|
| 2022 | −7.83% | −18.18% |
| 2023 | +8.38% | +26.18% |
| 2024 | +14.29% | +24.89% |
| 2025 | +5.89% | +17.72% |
| 2026 (to Dec 24) | +7.58% | +9.76% |

2022 is the one year the design earns its keep (−7.83% vs −18.18%),
and it is not close to paying for the four bull years of partial
exposure (55–100% of each year's gain captured, never all of it).

## Caveats

- **One macro era.** OOS 2022–2026 is one draw: a bear, an AI bull, a
  drawdown, a crash — no 2008-type crisis, no long calm bull. The IS
  window (2005–2021, incl. 2008) shows the same trade-off anyway.
- **Episodes cluster and the selected window's n is tiny.** n=100 has
  6 OOS episodes; its +5.84% median episode is five wins out of six
  long holds — a description of this path, not a sample. Treat P as
  an upper bound on confidence.
- **The exit rule is ours.** A tighter or trailing exit changes the
  numbers; it would be a new hypothesis with its own row, not a
  rescue of this one. The entry rule (the reel's actual claim) is
  what all three rows share, and all three lose to holding.
- **Asset choice is ours.** SPY only; the reel's home turf is forex.
- **Cash at 0%** understates the strategy by ~1–1.5 pp/yr at
  2022–2026 T-bill rates on ~40–48% cash. Nowhere near the gap.

## Audit

`audit.py` recomputes every headline OOS cell from `prices.csv` with
an independent loop-based code path (explicit window scans for the
prior-n max / prior-m min): total return, switches, exposure, episode
n and median for all three windows, plus buy-and-hold OOS — **all 16
checks matched results.json exactly (AUDIT PASS)**.

Files: `test.py` (runnable, fetches SPY if `prices.csv` is absent),
`prices.csv`, `results.json`, `log`, `img/chart.webp`.
