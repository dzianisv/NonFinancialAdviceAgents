# H-114 — "Pairs Trading" spread rule (Instagram reel), KO vs PEP

**Verdict: FAIL.** The reel's spread z-score rule lost money in both
eras: −30.82% in-sample (2005–2021) and −7.68% out-of-sample
(2022–2026), while simply holding the two stocks 50/50 made +405.49%
IS and +39.99% OOS. The median trade loses (−0.61% OOS, −0.91% IS;
win rate ~30%) and the strategy's alpha vs SPY is −5.33%/yr at a beta
of −0.004 — it is market-neutral and *still* bleeds. The KO/PEP
log-spread is not a rubber band; over two decades it trended (PEP
persistently outgrew KO), so "z < −2, buy the spread" mostly meant
"KO got relatively cheaper again — catch it." House rule: losing to
buy-and-hold = FAIL as a return strategy. OOS n = 9 episodes is also
below the 20-episode floor, so no PASS was possible regardless.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-22 —
https://www.instagram.com/reel/DhRmgncR_rD/ ("6 Popular Algorithmic
Trading Strategies", panel 4 of 6; panel 1, Momentum, is H-111).

> s_t = ln P^A − β·ln P^B. Long the spread at z < −2, short at
> z > +2, exit at the mean.

The reel names **no pair, no β window, no z window**, and its own
footer says *"Illustrative signals · Not backtested results."*
Everything below is our operationalization, declared before the run —
not the reel's.

## Method (pre-declared)

- **Pair: KO vs PEP** — the classic liquid pair (two cola giants,
  same industry, a century of co-movement folklore). Our choice; the
  reel picked nothing. **Trial count N = 1**: one pair, one fixed
  spec, nothing selected on IS, so there is no selection step and no
  winner's curse to deflate.
- **β:** OLS slope of ln KO on ln PEP over the trailing 252 trading
  days, refit monthly (re-estimated on each month's first trading day
  from the 252 closes ending the previous day, held fixed all month).
- **Spread / z:** s_t = ln KO_t − β_t·ln PEP_t with the β in force;
  z over the trailing 60 trading days of s.
- **Rule:** flat and z < −2 → long spread; flat and z > +2 → short
  spread; exit when z crosses 0. Dollar-neutral: long spread = +0.50
  of equity in KO / −0.50 in PEP (gross 1.0); short spread mirrors.
  Cash (0%) otherwise.
- **Execution:** signal from completed daily close t; position change
  executes at the next day's close (t+1). No look-ahead, no same-bar
  fill.
- **Costs:** 5 bps per leg per unit weight change (entering or exiting
  costs 5 bps of equity in total); 2× sensitivity reported.
- **Split:** IS = 2005-01-03…2021-12-31, OOS = 2022-01-01…2026-12-24
  (Yahoo adjusted closes, 5,530 rows). Headline = OOS. Full-period
  numbers are context, never evidence.
- **Benchmarks:** (a) buy-and-hold 50/50 KO+PEP (half the capital in
  each at the start of the measured period, weights drift); (b)
  random control — the strategy's own held spread-sign vector
  permuted within the OOS window (exact same exposure mix), weights
  rebuilt from the permuted signs, 5,000 permutations, same cost
  rule; P = fraction of random controls with OOS total return below
  the strategy's. Buy-and-hold SPY is reported as context and is the
  alpha/beta reference.
- **Episodes:** contiguous held stretches; per-episode return = the
  strategy's net daily returns from the first held day through the
  exit day (entry and exit costs both inside).
- **Alpha/beta:** daily Jensen regression vs SPY, rf schedule 3%
  (2005–2020) / 4% (2020–2026) per repo convention.
- **Verdict rule (house, mechanical):** FAIL if P ≤ 0.50 or the
  strategy's OOS total return is below buy-and-hold 50/50's; PASS
  needs P ≥ 0.95, OOS n ≥ 20 episodes, and beating both benchmarks.

## Results — OOS (2022-01-01…2026-12-24), headline

| | Total ret | CAGR | MaxDD | Vol | Exposure | Episodes n | Ep. median | Ep. win rate | P vs random | Alpha %/yr | Beta vs SPY |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Pairs strategy** | **−7.68%** | **−1.59%** | **−22.60%** | 7.15% | 86.6% | 9 | −0.61% | 33.3% | 0.9998 | −5.33 | −0.004 |
| Buy-and-hold 50/50 KO+PEP | +39.99% | +7.00% | −17.32% | 16.37% | 100% | — | — | — | — | — | — |
| Buy-and-hold SPY (context) | +66.59% | +10.81% | −24.50% | 17.61% | 100% | — | — | — | — | 0 | 1.000 |
| Random control (same exposure) | −47.63% median | — | — | — | 86.6% | — | — | — | — | — | — |

At 2× costs the strategy's OOS total is −8.51% (from −7.68%): 18
trade days in five years make costs a rounding error. The loss is
the signal, not the friction. Note the random control's −47.63%
median: randomly timed exposure to this spread is catastrophic,
because the spread spends most of its life far from its trailing
60-day mean on the *same* side — the strategy's P = 0.9998 against
that control only says its entries are less bad than random ones on
a broken instrument. Beating a −47% control while losing money is
not an edge. The 86.6% exposure tells the same story: once in, the
spread takes months to cross zero (9 episodes in 5 years), so the
"trade" is really a semi-permanent relative-value bet that the next
regression window will bless — and the drift kept saying no.

## Results — IS and full period (context only)

| | IS total | IS CAGR | IS alpha/beta | Full total | Full CAGR | Full alpha/beta |
|---|---:|---:|---|---:|---:|---|
| Pairs strategy | −30.82% | −2.15% | −4.87 / −0.023 | −36.13% | −2.02% | −4.97 / −0.019 |
| Buy-and-hold 50/50 | +405.49% | +10.01% | — | +595.22% | +9.23% | — |
| Buy-and-hold SPY | +450.54% | +10.56% | — | +817.14% | +10.61% | — |

IS episodes: n = 32, median −0.91%, win rate 28.1%. The rule never
worked on this pair in either era — there is no IS result to select
or overfit; the spec was fixed in advance and failed as specified.

## OOS by year

| Year | Strategy | B&H 50/50 | SPY |
|---|---:|---:|---:|
| 2022 | −12.72% | +8.70% | −18.18% |
| 2023 | +5.08% | −3.86% | +26.18% |
| 2024 | −2.41% | +0.64% | +24.89% |
| 2025 | −6.11% | +6.88% | +17.72% |
| 2026 (to Dec 24) | +9.87% | +20.46% | +9.76% |

The strategy loses in four of five OOS years, including 2022 — the
year the pair itself rose +8.70% while SPY fell −18.18%. Even when
the pair was the right place to be, the z-score timing subtracted
~21 points from just holding it.

## Caveats

- **One pair, chosen by us.** KO/PEP is the textbook example, which
  is exactly the hindsight trap: it is famous because the two
  companies look alike, not because their spread is stationary. A
  cointegration screen over many pairs would be a different (and
  heavily multiple-tested) hypothesis needing its own row and trial
  count.
- **One macro era / clustered episodes.** OOS has 9 episodes; they
  are long, overlapping-in-spirit relative-value holds, not 9
  independent bets. P is an upper bound — and the verdict doesn't
  need it: the strategy loses money outright.
- **β is a levels regression** (the reel's own construction), refit
  monthly; a returns-based or cointegration-based β is a different
  spec and a different hypothesis.
- **Shorting costs ignored beyond the 5 bps leg charge** (borrow fees
  on PEP/KO are small for these names but non-zero); they would only
  deepen the loss.
- **Cash at 0%** on the ~13–20% of flat days; immaterial here.

## Audit

`audit.py` recomputes every headline OOS cell from `prices.csv` with
an independent loop-based code path (explicit OLS sums for the
monthly β refits, day-by-day spread/z/state machine): strategy total
return, trade days, cost units, exposure, episode n and median, plus
buy-and-hold 50/50 OOS — **all 7 checks matched results.json exactly
(AUDIT PASS)**.

Files: `test.py` (runnable, fetches KO/PEP/SPY if `prices.csv` is
absent), `prices.csv`, `results.json`, `log`, `img/chart.webp`.
