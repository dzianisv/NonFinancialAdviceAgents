# Suite 5 (insider) — open-market Form 4 buy clusters

Run Dec 16, 2026. Hypothesis (PLAN.md): insider buy clusters predict
returns above random timing.

## Method

- Cluster: 3+ distinct reporting owners with open-market buys
  (transaction code P, acquired) whose filings arrive within a rolling
  30-calendar-day window, no officer sale (code S) filed in the same
  window. Signal date = filing date completing the cluster
  (point-in-time). Entry = next trading day close. 30-day suppression
  per ticker after a cluster fires.
- Variant: single-officer code-P buy filing totaling ≥ $500K, entry
  next trading day close, 21-day suppression.
- 10b5-1: filings flagged AFF10B5ONE=1 excluded where the flag exists
  (13 of 43 quarters; earlier planned buys remain — gap).
- Data: SEC Insider Transactions Data Sets (quarterly bulk TSV, free),
  Form 4, 2016Q1–2026Q1 available (2026Q2/Q3 not yet published, 404;
  filings through 2026-03-31), 90,044 transactions for the 30-name
  universe by issuer CIK. Prices yfinance 11y auto-adjusted.
- Horizons 21/42/63 trading days, 5 bps cost, IS < 2022-01-01 /
  OOS ≥ 2022-01-01 (OOS headline), benchmark = same stock random day
  same horizon, bootstrap P 10,000 batched by 1,000, stratified.
- Verdict: PASS P ≥ 0.95 + OOS median > random + n ≥ 20; FAIL
  P ≤ 0.50 or median < random; else INCONCLUSIVE; n < 20 never PASS.
- Script: `test.py`. Results: `insider-cluster-backtest-2026-12-16.json`.
  Chart: `report/img/insider-oos-median.png`. Raw quarterly zips cached
  locally in `data/` (not committed; script re-downloads).

## Results (OOS headline; IS shown for context)

### Cluster 3+ (entries IS 8, OOS 4)

| Hor | Split | n | Median % | Random % | P | Verdict |
|---|---|---|---|---|---|---|
| 21d | IS | 8 | 1.83 | 1.94 | 0.6992 | — |
| 21d | OOS | 4 | −2.29 | 1.12 | 0.2153 | FAIL |
| 42d | IS | 8 | 7.00 | 3.78 | 0.9115 | — |
| 42d | OOS | 4 | −3.20 | 2.35 | 0.2202 | FAIL |
| 63d | IS | 8 | −2.59 | 5.42 | 0.2379 | — |
| 63d | OOS | 4 | −5.49 | 3.61 | 0.1174 | FAIL |

Clusters found in only 6 of 30 names (GE 6, NEE 2, AVGO/UNH/LLY/LIN 1
each) over 10 years. Mega-cap insider open-market buying is rare; the
signal barely exists in this universe.

### Single-officer buy ≥ $500K (entries IS 16, OOS 11)

| Hor | Split | n | Median % | Random % | P | Verdict |
|---|---|---|---|---|---|---|
| 21d | IS | 16 | 2.99 | 1.94 | 0.8848 | — |
| 21d | OOS | 11 | 2.53 | 1.12 | 0.7493 | INCONCLUSIVE |
| 42d | IS | 16 | 4.24 | 3.78 | 0.8475 | — |
| 42d | OOS | 11 | 4.98 | 2.35 | 0.7996 | INCONCLUSIVE |
| 63d | IS | 16 | 4.60 | 5.42 | 0.8138 | — |
| 63d | OOS | 11 | −3.05 | 3.61 | 0.1205 | FAIL |

## Reading

- **Cluster signal: FAIL at all horizons OOS, and n=4 is far below
  any usable evidence.** In this 30-name mega-cap universe the signal
  is too rare to test properly and what exists lost to random timing.
  No PASS is possible at this n; treat as unproven-negative, not as a
  proven anti-signal.
- **Officer ≥$500K buys: INCONCLUSIVE at 21/42d** (medians above
  random, P 0.75–0.80, n=11), FAIL at 63d. Directionally positive
  short-horizon, nowhere near PASS evidence.
- Consequence for STRONG BUY: the insider leg remains unproven in this
  universe. It is a label, not evidence.

## Caveats

- Hindsight universe: today's 30 liquid leaders. Insider-cluster
  literature mostly finds effects in smaller caps; this universe is
  where clusters almost never happen.
- Filing-date signal, not trade date (Form 4 due within 2 business
  days).
- 10b5-1 exclusion only where AFF10B5ONE exists (13/43 quarters,
  recent years); earlier planned buys contaminate the sample.
- SEC dataset ends 2026-03-31 (2026Q2/Q3 unpublished at run time).
- Pooled across tickers; GE dominates both signals.
- Universe mapped by current issuer CIK; predecessor entities
  (AVGO/LIN pre-2018) are not covered, so early-period insider
  activity for those names is missing.
- Evidence only — no buy/sell advice.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: officer open-market buy >=$500K, hold 42d. Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
30-name universe equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: officer buy >=$500K, hold 42d | +3.21% | +5.71% |
| Buy-and-hold: 30-name universe equal-weight | +20.69% | +15.44% |
| S&P 500 (VOO) | +13.73% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 0.607 | -3.53% | 2755 |
| OOS | 0.460 | +2.18% | 1244 |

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
