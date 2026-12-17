# Suite 7 — Lynch-agent walk-forward, book-faithful rerun (v2, 2026-12-16)

**Verdict: no proven OOS edge on the house median test.** OOS BUY medians
sit on top of same-stock random timing (P 0.53–0.55, not ≥0.95); 21d/42d
INCONCLUSIVE, 63d FAIL by the mechanical rule (median below random).
The monthly BUY-basket equity curve beats buy-and-hold and SPY, but that
is a mean/compounding result on a hindsight universe with a concentrated
basket — it does not convert the median test into a PASS. Evidence only;
no buy/sell advice.

![chart](img/chart.webp)

## Method

- 120 isolated monthly agents (Dec 2016–Nov 2026), one frozen bundle per
  month-end, 30 names, SPEC v2 in `README.md` (book-faithful; v1's invented
  conjunctive gate superseded). Verdicts in `runs/2026-12-16/verdicts/`,
  bundles in `runs/2026-12-16/bundles/`.
- Verification before scoring: 120 verdict files, 30 entries each, 3,600
  total, entry prices match bundle `entry_price` exactly (0 mismatches).
  No verdict was changed.
- BUY 567/3,600 = 15.75% (v1: 96/3,600 = 2.7%);
  IS BUY 315, OOS BUY 252. press_gap on
  470/567 BUYs (82.9%)
  and 85.4% of all name-months.
- Entry at month-end close, split-adjusted dividend-unadjusted
  (yfinance `auto_adjust=False`, identical bundle/scorer series).
  Forward returns 21/42/63 trading days, 5 bps cost on signal and random.
  IS entry <2022-01-01, OOS ≥2022-01-01 (headline).
- Benchmark 1: same stock, random entry day, same horizon/bucket;
  bootstrap P = fraction of 10,000 stratified resamples (batches of 1,000)
  whose random median is below the signal median.
  PASS: P≥0.95 + OOS median>random + n≥20. FAIL: P≤0.50 or median<random.
  Else INCONCLUSIVE.
- Benchmarks 2/3 (equity): 30-name equal-weight buy-and-hold and SPY,
  same month-end points, price return. Strategy equity rule: rebalance at
  each month-end close to an equal-weight basket of that month's BUY names
  (1–11 names, mean 4.72), hold to next
  month-end, 5 bps per rebalance; 119 monthly periods,
  Dec 2016–Nov 2026 month-ends. Last bar 2026-12-16;
  incomplete forward windows dropped (BUY dropped 21d/42d/63d =
  7/
  14/
  23).
- Run: `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 test.py runs/2026-12-16`
  → `runs/2026-12-16/results.json` + `img/chart.webp`. All numbers below
  are copied from that JSON.

## BUY — OOS (headline)

| horizon | n | median % | random median % | mean % | random mean % | win % | random win % | P | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 21d | 245 | 0.96 | 0.96 | 1.43 | 1.28 | 53.5 | 55.2 | 0.5291 | INCONCLUSIVE |
| 42d | 238 | 2.10 | 2.04 | 3.44 | 2.81 | 56.3 | 57.6 | 0.5344 | INCONCLUSIVE |
| 63d | 229 | 2.92 | 3.15 | 4.55 | 4.35 | 58.1 | 59.2 | 0.5496 | FAIL |

v1 OOS for comparison (invented gate, 96 BUYs): 21d n=54 +3.14% vs +1.14%
P=0.933 INCONCLUSIVE; 42d n=53 +2.56% vs +2.36% P=0.497 FAIL; 63d n=52
+4.48% vs +3.64% P=0.643 INCONCLUSIVE. v2 has ~4.5× the OOS n and a
median indistinguishable from random — the v1 near-miss did not survive
the book-faithful rule at scale.

## BUY — IS

| horizon | n | median % | random median % | mean % | random mean % | win % | random win % | P | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 21d | 315 | 2.62 | 1.81 | 2.65 | 1.79 | 67.0 | 62.2 | 0.9621 | — |
| 42d | 315 | 5.01 | 3.51 | 4.67 | 3.58 | 69.8 | 65.8 | 0.9843 | — |
| 63d | 315 | 6.66 | 4.93 | 6.79 | 5.32 | 74.9 | 68.0 | 0.9757 | — |

IS medians beat random clearly (P 0.96–0.98) and OOS does not. Read with
the hindsight-universe caveat: IS is also where the agents' picks overlap
most with names already known (in 2026) to have won.

## Negative control — DON'T BUY

OOS:

| horizon | n | median % | random median % | mean % | random mean % | win % | random win % | P | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 21d | 1495 | 0.77 | 0.96 | 1.37 | 1.28 | 54.1 | 55.2 | 0.1590 | FAIL |
| 42d | 1472 | 2.02 | 2.04 | 3.01 | 2.81 | 56.7 | 57.6 | 0.4691 | FAIL |
| 63d | 1451 | 2.95 | 3.15 | 4.52 | 4.35 | 60.1 | 59.2 | 0.2652 | FAIL |

IS:

| horizon | n | median % | random median % | mean % | random mean % | win % | random win % | P | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 21d | 1515 | 1.70 | 1.81 | 1.64 | 1.79 | 59.8 | 62.2 | 0.3155 | — |
| 42d | 1515 | 3.21 | 3.51 | 3.15 | 3.58 | 63.9 | 65.8 | 0.1939 | — |
| 63d | 1515 | 4.39 | 4.93 | 4.60 | 5.32 | 66.1 | 68.0 | 0.0607 | — |

DON'T BUY medians run at/below random in
both splits — the filter discriminates directionally (BUY median ≥
DON'T BUY median OOS at 21d/42d, roughly tied 63d), but BUY itself does
not clear random OOS. Discrimination without a BUY-side edge.

## Equity curves + beta/alpha vs S&P 500

| curve | end per $1 | CAGR % | max DD (month-end) % | ann. vol % |
|---|---|---|---|---|
| Strategy (monthly BUY basket) | 8.735 | 24.43 | -33.3 | 20.4 |
| Universe buy-and-hold EW30 | 6.810 | 21.34 | -30.2 | — |
| S&P 500 (SPY) | 3.279 | 12.72 | -24.8 | 15.6 |
| Diagnostic: universe monthly-rebalanced EW30 | 5.371 | 18.47 | -23.8 | 15.5 |
| Diagnostic: DON'T BUY basket, monthly | 5.167 | 18.01 | -22.2 | 15.4 |

OOS only (from Dec 2021 month-end, per $1): strategy
2.726, universe buy-and-hold
2.181, SPY 1.543,
monthly EW30 1.943, DON'T BUY basket
1.959.

Beta/alpha of strategy monthly returns vs SPY: full sample
(119 months) beta
1.006, alpha
0.899%/mo
(11.34% annualized), corr
0.766, residual vol
13.1%/yr. OOS
(58 months) beta
1.039, alpha
0.962%/mo
(12.17% annualized), corr
0.701, residual vol
16.5%/yr.

Note the DON'T BUY basket also ends at 5.167× vs SPY 3.279× — most of the SPY alpha is universe selection (hindsight 30 names), not BUY selection; BUY-vs-DON'T-BUY basket gap is 8.735× vs 5.167×.

Why equity and median tests disagree: the basket compounds mean returns
of 1–11 concentrated names and re-buys repeat BUYs (GOOGL/JPM/BAC heavy
OOS); a few large winners move the curve while the median BUY is a coin
flip vs random. Both statements are in the JSON; the house verdict rule
is the median test, and it does not pass OOS.

## Regimes (BUY, vs same-bucket random)

| regime | horizon | n | median % | random median % | P |
|---|---|---|---|---|---|
| 2022_bear | 21d | 64 | -0.70 | 0.96 | 0.0829 |
| 2022_bear | 42d | 64 | -0.84 | 2.04 | 0.0318 |
| 2022_bear | 63d | 64 | -5.07 | 3.15 | 0.0001 |
| 2023_24_bull | 21d | 79 | 2.45 | 0.96 | 0.9133 |
| 2023_24_bull | 42d | 79 | 4.40 | 2.04 | 0.9227 |
| 2023_24_bull | 63d | 79 | 6.61 | 3.15 | 0.9733 |
| 2025_26 | 21d | 102 | 0.93 | 0.96 | 0.5500 |
| 2025_26 | 42d | 95 | 0.14 | 2.04 | 0.1908 |
| 2025_26 | 63d | 86 | 4.38 | 3.15 | 0.8265 |
| 2020_covid_crash | 21d | 24 | 5.43 | 1.81 | 0.9884 |
| 2020_covid_crash | 42d | 24 | 9.60 | 3.51 | 0.9960 |
| 2020_covid_crash | 63d | 24 | 14.16 | 4.93 | 0.9992 |

2022 bear is where the rule fails outright (P≤0.08 all horizons);
2023–24 is its best OOS regime; 2025–26 mixed. One-regime strength is
labeled as such, not averaged away.

## Stress (OOS BUY)

| stress | horizon | n | median % | random median % | verdict |
|---|---|---|---|---|---|
| cost_10bps | 21d | 245 | 0.91 | 0.96 | FAIL |
| cost_10bps | 42d | 238 | 2.05 | 2.04 | INCONCLUSIVE |
| cost_10bps | 63d | 229 | 2.87 | 3.15 | FAIL |
| fill_delay_1d | 21d | 245 | 0.88 | 0.96 | FAIL |
| fill_delay_1d | 42d | 238 | 1.92 | 2.04 | FAIL |
| fill_delay_1d | 63d | 229 | 2.48 | 3.15 | FAIL |

No OOS edge to stress: 10 bps and +1d fill delay only push medians
further at/below random.

## Per-ticker OOS 42d (BUY)

| ticker | OOS BUY signals | n scored | median % | mean % | random median % | P |
|---|---|---|---|---|---|---|
| NVDA | 0 | 0 | — | — | 6.02 | — |
| MSFT | 17 | 17 | 0.14 | 1.71 | 1.56 | 0.3093 |
| AAPL | 2 | 2 | 11.62 | 11.62 | 3.14 | 0.8878 |
| AVGO | 0 | 0 | — | — | 5.51 | — |
| GOOGL | 40 | 38 | 8.64 | 6.22 | 3.03 | 0.9725 |
| META | 29 | 27 | 0.11 | 5.21 | 3.01 | 0.1609 |
| AMZN | 8 | 6 | 16.82 | 11.01 | 3.76 | 0.9921 |
| NFLX | 12 | 10 | -7.55 | -3.79 | 3.15 | 0.0459 |
| JPM | 32 | 32 | 6.42 | 5.05 | 3.77 | 0.9556 |
| BAC | 22 | 20 | 8.15 | 4.62 | 2.70 | 0.9945 |
| GS | 5 | 5 | -6.75 | 1.00 | 3.39 | 0.0668 |
| UNH | 13 | 13 | 2.22 | 0.76 | -0.50 | 0.7647 |
| JNJ | 4 | 4 | 3.10 | 5.97 | 1.06 | 0.6356 |
| LLY | 6 | 6 | 18.16 | 11.60 | 5.80 | 0.9535 |
| CAT | 0 | 0 | — | — | 4.73 | — |
| HON | 0 | 0 | — | — | -0.62 | — |
| GE | 0 | 0 | — | — | 7.89 | — |
| HD | 14 | 14 | 2.75 | 5.46 | 0.50 | 0.7566 |
| WMT | 0 | 0 | — | — | 4.35 | — |
| PG | 0 | 0 | — | — | -0.43 | — |
| PEP | 8 | 6 | 0.43 | 2.01 | -0.81 | 0.6495 |
| XOM | 8 | 8 | -0.76 | 2.08 | 2.49 | 0.1614 |
| CVX | 0 | 0 | — | — | 1.56 | — |
| LIN | 0 | 0 | — | — | 2.16 | — |
| NEE | 5 | 5 | -1.56 | 3.15 | -0.07 | 0.3934 |
| AMGN | 2 | 2 | 11.86 | 11.86 | 2.52 | 0.8886 |
| CRM | 6 | 6 | -11.36 | -10.07 | -1.02 | 0.0408 |
| ORCL | 0 | 0 | — | — | 2.36 | — |
| ADBE | 19 | 17 | -7.23 | -5.02 | -3.08 | 0.1240 |
| COST | 0 | 0 | — | — | 2.11 | — |

Small-n rows are noise; the load-bearing rows are GOOGL/JPM/BAC
(positive) vs ADBE/NFLX/META-median (negative). 10 names never got an
OOS BUY.

## Independent audit

Separate code path, fresh per-ticker `Ticker.history(auto_adjust=False)`
pull, signal entry = verdict entry price, 2,000-resample bootstrap,
seed 7: every IS/OOS n and signal/random median above reproduced exactly
(2 dp); P within bootstrap noise of the JSON (e.g. OOS BUY P audit
0.548/0.562/0.540 vs JSON 0.5291/0.5344/0.5496). Strategy end value
recomputed from stored monthly returns: 8.735;
SPY end from fresh pull: 3.279. Audit output in `log`.

## Caveats

- **Hindsight universe:** 30 names are today's liquid leaders, not a
  point-in-time 2016 universe. Absolute returns/CAGR/alpha are inflated
  by survivorship; only signal-vs-random on the same names is a clean
  relative test, and even that inherits winner-heavy composition.
- **News leg is mostly 8-K:** GDELT press fetched for only 525/3,600
  name-months (rate-limited 609, not fetched 2,464 by pre-screen design);
  82.9% of BUYs carry press_gap=true. This
  tests Lynch-with-filings, not Lynch-with-full-press.
- **Agent judgment, not Lynch:** monthly LLM agents applying SPEC v2
  operationalizations (Muse's thresholds where the book is qualitative);
  a different agent/prompt is a different strategy.
- **Entry-only test:** no sell discipline, position sizing, or
  story-break exits — half of Lynch's method is untested. The equity
  rule (monthly full rebalance) is a scoring convention, not Lynch's
  holding behavior.
- Dividends excluded everywhere (price return); high-yield names and SPY
  are understated vs total return, signal and benchmarks alike.
- Overlapping forward windows and repeat BUYs on the same name mean
  effective independent n is smaller than the scored n; P is optimistic.
- Selection: this is v2 of the spec after a v1 audit — one rerun, not a
  search over specs, but the IS/OOS split was known when v2 was written
  (no OOS tuning; rules came from the book + data-quality audit).

## Conclusion

Plain: **no edge proven OOS.** Book-faithful Lynch-agent BUYs beat random
timing in-sample, match it out-of-sample at 21d/42d, and trail it at 63d;
the DON'T BUY leg confirms weak discrimination, and the equity curve's
outperformance is concentrated-mean compounding on a hindsight universe,
not median edge. Watch-only as a decision input.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
