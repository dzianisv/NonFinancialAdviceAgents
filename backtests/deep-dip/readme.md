# Deep-dip tiers + recovery time (2026-12-16)

Question (Den): what about -30%, -50%? Bought NVDA $175 (~-28% from $243.37 high Oct 6 2026), ~$119 Dec 15 (-51%). How long to bounce, per backtest?

Method: Suite 1/knife-stack crossing logic — first close at/below -X% of trailing 252d closing high, buy crossing close, 5bps, 30-name universe, yfinance adjusted, 11y, last bar 2026-12-16. OOS >=2022 headline. Benchmark same-stock random day; bootstrap P 10k stratified. PASS P>=0.95+median>random+n>=20; FAIL P<=0.50 or median<random; else INCONCLUSIVE. Run: `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 test.py`

![chart](deep-dip-chart.png)

## Tiers OOS (median % vs random %, P, verdict)

| tier | entries full/OOS | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -20% | 593/370 | n=363 2.95 vs 1.12 P=0.9974 PASS | n=351 6.66 vs 2.35 P=1.0 PASS | n=342 8.03 vs 3.61 P=0.9999 PASS | n=322 14.95 vs 8.2 P=0.9997 PASS | n=291 24.75 vs 17.05 P=0.9108 INCONCLUSIVE |
| -25% | 388/249 | n=244 2.34 vs 1.12 P=0.965 PASS | n=240 5.06 vs 2.35 P=0.9975 PASS | n=234 7.3 vs 3.61 P=0.9983 PASS | n=218 13.15 vs 8.2 P=0.9962 PASS | n=201 21.6 vs 17.05 P=0.746 INCONCLUSIVE |
| -30% | 255/161 | n=149 0.39 vs 1.12 P=0.2256 FAIL | n=142 5.32 vs 2.35 P=0.9854 PASS | n=140 6.49 vs 3.61 P=0.9476 INCONCLUSIVE | n=131 11.73 vs 8.2 P=0.7768 INCONCLUSIVE | n=121 24.92 vs 17.05 P=0.6474 INCONCLUSIVE |
| -35% | 178/110 | n=101 0.09 vs 1.12 P=0.2661 FAIL | n=98 -2.39 vs 2.35 P=0.0151 FAIL | n=96 -2.88 vs 3.61 P=0.0121 FAIL | n=94 -7.72 vs 8.2 P=0.0 FAIL | n=81 11.66 vs 17.05 P=0.0249 FAIL |
| -40% | 139/93 | n=89 -0.36 vs 1.12 P=0.2331 FAIL | n=88 -2.22 vs 2.35 P=0.0533 FAIL | n=87 -1.64 vs 3.61 P=0.1384 FAIL | n=83 -9.23 vs 8.2 P=0.0007 FAIL | n=57 15.46 vs 17.05 P=0.4541 FAIL |
| -50% | 99/63 | n=59 -0.1 vs 1.12 P=0.2585 FAIL | n=56 0.45 vs 2.35 P=0.3016 FAIL | n=56 5.21 vs 3.61 P=0.811 INCONCLUSIVE | n=52 12.17 vs 8.2 P=0.783 INCONCLUSIVE | n=46 44.15 vs 17.05 P=0.9939 PASS |

Full-sample medians (21/63/252d): -30%: 2.04/11.03/33.93 ; -35%: 4.2/5.9/40.49 ; -40%: 1.75/0.74/48.39 ; -50%: 1.74/6.0/56.08

Reading: -30% weaker than -20/-25 (FAIL 21d, PASS 42d only). -35/-40% FAIL every OOS horizon — deeper is not better in 2022-26; entries cluster in crashes still falling. -50% FAIL short, PASS only 252d (n=46). Full sample looks better — OOS is the headline.

## Recovery time (full sample, trading days from entry)

Breakeven median is 1d at every tier — artifact: entry is the threshold-crossing close, price chops back above it next day in >50% of entries. It does NOT mean positions recover in a day. Meaningful rows: +10%/+25% and adverse excursion.

| tier | +10% median (p25-p75) censored | +25% median (p25-p75) censored | BE recovered <=63/126/252d % eligible | fell another 10%/20% in 252d | median worst 252d |
|---|---|---|---|---|---|
| -20% | 29.0 (13.0-64.5) 30 | 118.0 (58.0-256.25) 73 | 95.6/96.9/98.2 | 48.1%/22.4% | -9.2% |
| -25% | 21.0 (10.0-62.0) 31 | 101.0 (47.0-204.75) 54 | 95.2/96.1/97.6 | 51.7%/30.5% | -10.2% |
| -30% | 25.0 (7.0-61.0) 32 | 81.0 (35.5-186.0) 48 | 95.7/96.0/98.6 | 56.4%/33.3% | -12.2% |
| -35% | 18.0 (6.0-65.5) 22 | 78.0 (33.0-202.0) 41 | 93.3/94.4/96.6 | 66.9%/45.6% | -14.2% |
| -40% | 21.0 (9.0-103.0) 16 | 90.0 (29.0-174.0) 27 | 94.7/97.7/99.0 | 71.9%/63.0% | -23.2% |
| -50% | 26.5 (11.25-75.0) 7 | 108.5 (35.0-230.75) 9 | 96.7/98.9/100.0 | 67.4%/45.3% | -16.2% |

## Conditional path: entry then -50% (Den's path)

- from_25pct: 37/388 entries (9.5%) reached -50% before recovering above -15%; median 60.0d entry->-50%. From -50% point median fwd: 21d 2.13% (n=31) 63d 9.91% (n=31) 126d 10.21% (n=30) 252d 59.57% (n=25). Back to original entry: median 206.0d (p25 188.0, p75 237.0), recovered <=252d 80.0% of eligible, 12 never by data end.
- from_30pct: 36/255 entries (14.1%) reached -50% before recovering above -15%; median 91.0d entry->-50%. From -50% point median fwd: 21d 2.13% (n=34) 63d 12.18% (n=34) 126d 6.83% (n=33) 252d 46.4% (n=24). Back to original entry: median 178.0d (p25 146.0, p75 197.0), recovered <=252d 83.3% of eligible, 11 never by data end.

## Mag-7 per ticker (small n — plainly)

Entries full/OOS, full-sample median 63d/252d, +10% recovery median days. TSLA not in 30-name pool, fetched extra.

| ticker | -20% | -25% | -30% | -40% | -50% | episodes >=30% |
|---|---|---|---|---|---|---|
| AAPL | 24/16 med63 10.9 med252 36.5 +10% 39.0d | 13/6 med63 12.09 med252 56.88 +10% 16.0d | 5/3 med63 28.96 med252 53.56 +10% 12.0d | 0/0 med63 None med252 None +10% Noned | 0/0 med63 None med252 None +10% Noned | 4 |
| MSFT | 16/13 med63 31.01 med252 41.7 +10% 18.0d | 19/15 med63 7.08 med252 40.96 +10% 35.0d | 7/7 med63 1.71 med252 41.5 +10% 27.0d | 0/0 med63 None med252 None +10% Noned | 0/0 med63 None med252 None +10% Noned | 2 |
| GOOGL | 23/16 med63 10.12 med252 59.33 +10% 38.0d | 17/13 med63 15.83 med252 84.29 +10% 29.0d | 9/8 med63 2.37 med252 42.07 +10% 63.0d | 5/5 med63 16.83 med252 56.37 +10% 16.0d | 0/0 med63 None med252 None +10% Noned | 3 |
| AMZN | 25/12 med63 13.79 med252 15.55 +10% 26.0d | 15/11 med63 8.89 med252 15.37 +10% 18.0d | 5/4 med63 8.89 med252 14.06 +10% 65.0d | 10/10 med63 8.28 med252 20.98 +10% 13.0d | 4/4 med63 16.57 med252 79.21 +10% 13.5d | 3 |
| NVDA | 25/17 med63 25.97 med252 61.72 +10% 21.5d | 20/16 med63 33.29 med252 73.9 +10% 8.0d | 13/8 med63 -17.15 med252 12.55 +10% 12.0d | 12/5 med63 10.54 med252 118.25 +10% 51.0d | 14/10 med63 15.51 med252 155.59 +10% 14.0d | 5 |
| META | 27/19 med63 9.46 med252 4.88 +10% 32.0d | 24/15 med63 12.82 med252 15.79 +10% 18.0d | 14/8 med63 41.4 med252 31.27 +10% 7.5d | 5/4 med63 -16.2 med252 -7.03 +10% 290.0d | 8/8 med63 -9.06 med252 31.59 +10% 197.5d | 5 |
| TSLA | 62/30 med63 -2.57 med252 20.82 +10% 19.5d | 58/33 med63 5.18 med252 2.77 +10% 22.0d | 36/22 med63 6.86 med252 8.52 +10% 21.0d | 29/23 med63 23.03 med252 43.59 +10% 32.0d | 15/11 med63 35.39 med252 64.98 +10% 7.0d | 8 |

### Episodes >=30% since 2016 (running peak, adjusted prices)

**AAPL**
- peak 2018-10-03 $54.78 -> trough 2019-01-03 $33.68 (-38.5%, 62d down); trough->prior peak 194d; trough->-28%-entry breakeven 20d
- peak 2020-02-12 $78.86 -> trough 2020-03-23 $54.08 (-31.4%, 27d down); trough->prior peak 52d; trough->-28%-entry breakeven 1d
- peak 2022-01-03 $177.65 -> trough 2023-01-05 $122.73 (-30.9%, 253d down); trough->prior peak 102d; trough->-28%-entry breakeven 3d
- peak 2024-12-26 $256.96 -> trough 2025-04-08 $171.24 (-33.4%, 69d down); trough->prior peak 134d; trough->-28%-entry breakeven 1d
**MSFT**
- peak 2021-11-19 $329.26 -> trough 2022-11-03 $206.94 (-37.1%, 240d down); trough->prior peak 153d; trough->-28%-entry breakeven 6d
- peak 2025-10-28 $536.61 -> trough 2026-06-25 $351.49 (-34.5%, 164d down); trough->prior peak 75d; trough->-28%-entry breakeven 5d
**GOOGL**
- peak 2020-02-19 $75.47 -> trough 2020-03-23 $52.17 (-30.9%, 23d down); trough->prior peak 76d; trough->-28%-entry breakeven 1d
- peak 2021-11-18 $148.31 -> trough 2022-11-03 $82.58 (-44.3%, 241d down); trough->prior peak 306d; trough->-28%-entry breakeven 105d
- peak 2026-05-13 $401.81 -> trough 2026-12-15 $262.57 (-34.7%, 149d down); trough->prior peak Noned; trough->-28%-entry breakeven Noned OPEN
**AMZN**
- peak 2018-09-04 $101.98 -> trough 2018-12-24 $67.2 (-34.1%, 77d down); trough->prior peak 279d; trough->-28%-entry breakeven 1d
- peak 2021-07-08 $186.57 -> trough 2022-12-28 $81.82 (-56.1%, 372d down); trough->prior peak 322d; trough->-28%-entry breakeven 135d
- peak 2025-02-04 $242.06 -> trough 2025-04-21 $167.32 (-30.9%, 52d down); trough->prior peak 135d; trough->-28%-entry breakeven 2d
**NVDA**
- peak 2018-10-01 $7.14 -> trough 2018-12-24 $3.14 (-56.0%, 58d down); trough->prior peak 287d; trough->-28%-entry breakeven 217d
- peak 2020-02-19 $7.8 -> trough 2020-03-16 $4.87 (-37.6%, 18d down); trough->prior peak 39d; trough->-28%-entry breakeven 6d
- peak 2021-11-29 $33.18 -> trough 2022-10-14 $11.17 (-66.3%, 221d down); trough->prior peak 153d; trough->-28%-entry breakeven 98d
- peak 2025-01-06 $148.8 -> trough 2025-04-04 $93.92 (-36.9%, 61d down); trough->prior peak 55d; trough->-28%-entry breakeven 3d
- peak 2026-10-06 $238.86 -> trough 2026-12-15 $119.22 (-50.1%, 49d down); trough->prior peak Noned; trough->-28%-entry breakeven Noned OPEN
**META**
- peak 2018-07-25 $215.27 -> trough 2018-12-24 $122.79 (-43.0%, 105d down); trough->prior peak 262d; trough->-28%-entry breakeven 25d
- peak 2020-01-29 $220.94 -> trough 2020-03-16 $144.51 (-34.6%, 32d down); trough->prior peak 46d; trough->-28%-entry breakeven 6d
- peak 2021-09-07 $378.27 -> trough 2022-11-03 $88.0 (-76.7%, 293d down); trough->prior peak 302d; trough->-28%-entry breakeven 153d
- peak 2025-02-14 $731.91 -> trough 2025-04-21 $481.96 (-34.2%, 44d down); trough->prior peak 48d; trough->-28%-entry breakeven 3d
- peak 2025-08-12 $786.2 -> trough 2026-03-27 $524.42 (-33.3%, 157d down); trough->prior peak Noned; trough->-28%-entry breakeven 2d OPEN
**TSLA**
- peak 2016-04-06 $17.69 -> trough 2016-11-14 $12.1 (-31.6%, 155d down); trough->prior peak 59d; trough->-28%-entry breakeven 6d
- peak 2017-09-18 $25.67 -> trough 2019-06-03 $11.93 (-53.5%, 428d down); trough->prior peak 139d; trough->-28%-entry breakeven 101d
- peak 2020-02-19 $61.16 -> trough 2020-03-18 $24.08 (-60.6%, 20d down); trough->prior peak 56d; trough->-28%-entry breakeven 18d
- peak 2020-08-31 $166.11 -> trough 2020-09-08 $110.07 (-33.7%, 5d down); trough->prior peak 52d; trough->-28%-entry breakeven 1d
- peak 2021-01-26 $294.36 -> trough 2021-03-08 $187.67 (-36.2%, 28d down); trough->prior peak 159d; trough->-28%-entry breakeven 1d
- peak 2021-11-04 $409.97 -> trough 2023-01-03 $108.1 (-73.6%, 291d down); trough->prior peak 488d; trough->-28%-entry breakeven 465d
- peak 2024-12-17 $479.86 -> trough 2025-04-08 $221.86 (-53.8%, 75d down); trough->prior peak 174d; trough->-28%-entry breakeven 25d
- peak 2025-12-16 $489.88 -> trough 2026-07-29 $298.32 (-39.1%, 153d down); trough->prior peak Noned; trough->-28%-entry breakeven 17d OPEN

## Den position arithmetic

Entry $175.1, Dec 15 close $119.22: -31.91% below entry; +46.87% needed to breakeven. Arithmetic only.

## Caveats

- Hindsight universe: today's 30 leaders; deep-dip survivors overrepresented, returns/recovery flattered.
- Pooled, entries cluster in crashes (2022, 2025-26); effective independence << n, esp. -40/-50%.
- Median is a distribution center, not a promise; censored entries had not recovered by data end.
- 252d trailing-high basis: in long bear markets the high rolls off, so -50% vs trailing high != -50% vs all-time peak.
- NVDA episode prices dividend/split-adjusted; current raw high $243.37 (Oct 6 2026) differs slightly.
- Audit: -30% 42d OOS (n=142, median +5.32%) and conditional -25->-50% (37/388=9.5%) recomputed by independent code path, exact match.
- Evidence only. No advice, no price prediction; distributions and history.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: buy -30% dip, hold 126d. Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
30-name universe equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: buy -30% dip, hold 126d | +18.96% | +14.69% |
| Buy-and-hold: 30-name universe equal-weight | +20.69% | +15.44% |
| S&P 500 (VOO) | +13.73% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 1.095 | +5.61% | 2755 |
| OOS | 1.156 | +5.65% | 1244 |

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
