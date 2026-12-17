# Knife-stack test — do knife-test filters add or subtract?

Run Dec 16, 2026. Question: the dip alert fires on the backtested
−20%/−25% drawdown tiers (Suite 1 PASS) with knife-test facts attached.
Do the knife-test filters themselves help, hurt, or neither?

## Method

- Base: Suite 1 definition exactly — first daily close at/below −20% /
  −25% of the trailing 252-trading-day closing high (crossing), buy at
  the crossing close. 30-name universe, horizons 21/42/63 trading days,
  5 bps cost, IS < 2022-01-01 / OOS ≥ 2022-01-01 (OOS headline),
  benchmark = same stock random day same horizon, bootstrap P 10,000
  resamples batched by 1,000, stratified by ticker.
- Variants: (a) base; (b) base + trailing PEG < 1 at entry (Suite 2
  method, point-in-time reported EPS); (c) base + TTM EPS YoY ≥ 0 at
  entry (point-in-time; TTM ≤ 0, prior-year TTM ≤ 0, or missing =
  not holding); (d) base +
  no House PTR member sell filing in prior 45 days (Suite 4 cache,
  entries ≥ 2020-02-16 only — cache starts 2020-01-02; OOS entries are
  all ≥ 2022 so OOS comparison vs base is same-window); (e) all filters.
- Verdict: PASS P ≥ 0.95 + OOS median > random + n ≥ 20; FAIL P ≤ 0.50
  or median < random; else INCONCLUSIVE.
- Script: `test.py`. Results:
  `knife-stack-backtest-2026-12-16.json`. Chart:
  `report/img/knife-stack-oos-42d-median.png`.

## Results (OOS)

### −20% tier

| Variant | Hor | n | Median % | Random % | P | Verdict |
|---|---|---|---|---|---|---|
| a base | 21d | 363 | 2.95 | 1.12 | 0.9974 | PASS |
| a base | 42d | 351 | 6.66 | 2.35 | 1.0000 | PASS |
| a base | 63d | 342 | 8.03 | 3.61 | 0.9999 | PASS |
| b cheap PEG<1 | 21d | 141 | 0.60 | 1.12 | 0.0969 | FAIL |
| b cheap PEG<1 | 42d | 131 | 5.35 | 2.35 | 0.8340 | INCONCLUSIVE |
| b cheap PEG<1 | 63d | 128 | 6.80 | 3.61 | 0.6590 | INCONCLUSIVE |
| c earnings ≥0 | 21d | 305 | 2.21 | 1.12 | 0.9099 | INCONCLUSIVE |
| c earnings ≥0 | 42d | 293 | 5.88 | 2.35 | 0.9995 | PASS |
| c earnings ≥0 | 63d | 284 | 7.00 | 3.61 | 0.9874 | PASS |
| d no congress exit | 21d | 166 | 3.19 | 1.12 | 0.9859 | PASS |
| d no congress exit | 42d | 154 | 8.33 | 2.35 | 0.9999 | PASS |
| d no congress exit | 63d | 145 | 7.75 | 3.61 | 0.9862 | PASS |
| e all filters | 21d | 60 | −1.38 | 1.12 | 0.0108 | FAIL |
| e all filters | 42d | 50 | 0.92 | 2.35 | 0.0760 | FAIL |
| e all filters | 63d | 47 | 5.04 | 3.61 | 0.3025 | FAIL |

### −25% tier

| Variant | Hor | n | Median % | Random % | P | Verdict |
|---|---|---|---|---|---|---|
| a base | 21d | 244 | 2.34 | 1.12 | 0.9650 | PASS |
| a base | 42d | 240 | 5.06 | 2.35 | 0.9975 | PASS |
| a base | 63d | 234 | 7.30 | 3.61 | 0.9983 | PASS |
| b cheap PEG<1 | 21d | 94 | 3.06 | 1.12 | 0.9005 | INCONCLUSIVE |
| b cheap PEG<1 | 42d | 90 | 4.74 | 2.35 | 0.7723 | INCONCLUSIVE |
| b cheap PEG<1 | 63d | 88 | 2.22 | 3.61 | 0.0940 | FAIL |
| c earnings ≥0 | 21d | 205 | 1.33 | 1.12 | 0.6563 | INCONCLUSIVE |
| c earnings ≥0 | 42d | 201 | 2.65 | 2.35 | 0.7184 | INCONCLUSIVE |
| c earnings ≥0 | 63d | 196 | 4.50 | 3.61 | 0.8303 | INCONCLUSIVE |
| d no congress exit | 21d | 104 | 3.20 | 1.12 | 0.9490 | INCONCLUSIVE |
| d no congress exit | 42d | 100 | 5.74 | 2.35 | 0.9561 | PASS |
| d no congress exit | 63d | 94 | 6.80 | 3.61 | 0.8481 | INCONCLUSIVE |
| e all filters | 21d | 47 | −1.79 | 1.12 | 0.0237 | FAIL |
| e all filters | 42d | 43 | 2.04 | 2.35 | 0.2754 | FAIL |
| e all filters | 63d | 41 | −2.05 | 3.61 | 0.0169 | FAIL |

## Reading

- **Base reproduces Suite 1: PASS at both tiers, all horizons.**
- **Cheap PEG<1 filter hurts.** Median below base in 5 of 6 cells;
  FAIL at −20%/21d and −25%/63d. Consistent with Suite 2 (PEG<1 FAIL
  alone). Selecting "cheap" dip entries selects worse dip entries.
- **Earnings-holding filter hurts mildly / unproven as help.** Median
  below base in all 6 cells; verdicts weaken (−25% PASS → INCONCLUSIVE
  at all horizons). No cell where it beats base.
- **No-congress-exit filter: mixed, unproven.** Median above base at
  21/42d both tiers, below base at 63d both tiers; n roughly halves.
  PASS retained at −20%. Not evidence of help; not evidence of harm.
- **Full stack (all filters) subtracts decisively: FAIL in all 6
  cells**, medians far below base, negative at 21d both tiers. The
  old "confident BUY" stack would have filtered out the edge.
- IS medians are higher across the board (e.g. base −20%/42d IS
  +10.70% vs OOS +6.66%) — edge decays but OOS still PASSes for base.

## Caveats

- Hindsight universe: today's 30 liquid leaders; returns inflated vs
  a 2016 picker.
- Pooled, not per-ticker. Entries cluster in market-wide selloffs and
  re-crossings around a level are counted as separate entries (Suite 1
  convention), so effective independence < n.
- Congress filter: House PTR only, filing-date known-date, cache from
  2020-01-02; d/e entries restricted to ≥ 2020-02-16.
- PEG/earnings from yfinance reported (non-GAAP) EPS, Suite 2
  convention. No ticker dropped; EPS fetched for all 30.
- Evidence only — no buy/sell advice.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: buy -20% dip (base, no filters), hold 42d. Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
30-name universe equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: buy -20% dip, hold 42d (base, no filters) | +23.68% | +26.12% |
| Buy-and-hold: 30-name universe equal-weight | +20.69% | +15.44% |
| S&P 500 (VOO) | +13.73% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 1.076 | +9.19% | 2755 |
| OOS | 1.060 | +15.37% | 1244 |

Run: `python3 test.py` (results) / `python3 test.py --chart`
(img/chart.webp + beta/alpha). Run input/output in `log`.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
