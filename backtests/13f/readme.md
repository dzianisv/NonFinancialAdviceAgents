# 13f — Suite 6: does copying 13F filings beat random timing?

**Verdict: no decision-grade signal. Copying concentrated managers is
INCONCLUSIVE at 42–126 days out of sample and FAILS at 21 days;
copying Bridgewater/Renaissance/Millennium fails outright at short
horizons; ownership rising into a dip does not predict recovery better
than the dip itself; exits and trims look mildly negative for about a
month, then reverse.** Two of 40 cells pass mechanically, which is
what chance alone predicts, so neither counts as a PASS after
multiple-testing deflation. 13F stays context in a report, never a
trigger.

![chart](img/chart.webp)

## What was tested

The design was frozen in `test.py`'s docstring on 2026-12-17 before
any results were seen. Three hypotheses, all entered at the next close
after the **filing date** — the up-to-45-day lag (median 45 days here,
range 38–48) is the point of the test, so period-end dates were never
used as signals.

1. **Copying.** New positions and share adds of 25% or more, from ten
   concentrated discretionary managers picked before results
   (Berkshire, Pershing Square, Appaloosa, Third Point, Baupost, Lone
   Pine, Tiger Global, Coatue, Viking, Altimeter — famous concentrated
   books with continuous 2016–2026 history), and separately from the
   quant panel PLAN.md originally named (Bridgewater, Renaissance,
   Millennium).
2. **Ownership into a dip.** Aggregate panel shares up at least 10%
   quarter over quarter while the stock sits 15% or more below its
   252-day high, signaled on the last panel filing date for the
   quarter, because the aggregate isn't knowable before then. The
   symmetric down leg sits beside it: a dip effect alone would flatter
   the up leg.
3. **Exits.** Full exits and trims of 25% or more, scored in the
   negative direction.

The stock universe is PLAN's 30 names. Shares are split-adjusted
between period ends, so NVIDIA's 10:1 doesn't register as a 900% add.
Puts, calls and amendments are excluded — the first 13F-HR per period
is what was public. Events are deduplicated to one per ticker-quarter,
since five managers adding the same name in the same week is one copy
decision, not five. Trial count N = 10 signal definitions (8 primary
plus 10%/50% add-threshold neighbors) × 4 horizons = 40 cells, all
reported, no winner selected.

## Out of sample (signal >= 2022-01-01) — the headline

P is the bootstrap fraction (10,000 stratified resamples) where random
timing's median falls below the signal's. PASS needs P>=0.95 (or
P<=0.05 for negative signals), median beating random in the claimed
direction, and n>=20. Costs are 5 bps; doubling them moves every
median by exactly 5 bps and changes no verdict.

| Signal | Horizon | n | Median | Random median | Mean | Win vs random win | P | Verdict |
|---|---|---:|---:|---:|---:|---|---:|---|
| Discretionary new position | 21d | 86 | +0.18% | +1.38% | +1.36% | 50.0% / 56.2% | 0.1466 | FAIL |
| Discretionary new position | 42d | 85 | +4.61% | +2.66% | +4.51% | 65.9% / 58.0% | 0.8589 | INCONCLUSIVE |
| Discretionary new position | 63d | 85 | +4.89% | +4.00% | +7.49% | 69.4% / 59.9% | 0.6162 | INCONCLUSIVE |
| Discretionary new position | 126d | 81 | +14.22% | +11.38% | +14.97% | 71.6% / 67.9% | 0.831 | INCONCLUSIVE |
| Discretionary add >=25% | 21d | 94 | +0.94% | +1.54% | +2.95% | 55.3% / 56.8% | 0.3306 | FAIL |
| Discretionary add >=25% | 42d | 94 | +4.71% | +2.84% | +6.11% | 69.1% / 58.8% | 0.8914 | INCONCLUSIVE |
| Discretionary add >=25% | 63d | 94 | +7.30% | +4.10% | +9.19% | 69.1% / 60.3% | 0.9429 | INCONCLUSIVE |
| Discretionary add >=25% | 126d | 90 | +14.10% | +11.04% | +18.47% | 73.3% / 67.2% | 0.8594 | INCONCLUSIVE |
| Copy: new or add >=25% (chart) | 21d | 149 | +0.18% | +1.43% | +1.85% | 50.3% / 56.3% | 0.0844 | FAIL |
| Copy: new or add >=25% (chart) | 42d | 148 | +4.58% | +2.81% | +4.87% | 66.2% / 58.7% | 0.9287 | INCONCLUSIVE |
| Copy: new or add >=25% (chart) | 63d | 148 | +5.93% | +4.13% | +8.24% | 68.9% / 60.3% | 0.8732 | INCONCLUSIVE |
| Copy: new or add >=25% (chart) | 126d | 142 | +14.19% | +11.12% | +16.82% | 73.9% / 67.3% | 0.927 | INCONCLUSIVE |
| Quant copy (Bridgewater/RenTec/Millennium) | 21d | 421 | -0.62% | +1.27% | +0.24% | 47.0% / 56.7% | 0.0 | FAIL |
| Quant copy (Bridgewater/RenTec/Millennium) | 42d | 408 | +1.53% | +2.57% | +1.82% | 55.9% / 59.5% | 0.0901 | FAIL |
| Quant copy (Bridgewater/RenTec/Millennium) | 63d | 408 | +4.29% | +4.02% | +5.38% | 63.0% / 61.6% | 0.7419 | INCONCLUSIVE |
| Quant copy (Bridgewater/RenTec/Millennium) | 126d | 388 | +9.79% | +9.01% | +11.35% | 69.8% / 68.6% | 0.8356 | INCONCLUSIVE |
| Panel ownership +>=10%, stock in dip | 21d | 59 | -0.65% | +0.92% | -0.11% | 47.5% / 53.9% | 0.1422 | FAIL |
| Panel ownership +>=10%, stock in dip | 42d | 59 | +0.76% | +1.41% | +1.34% | 52.5% / 54.7% | 0.3313 | FAIL |
| Panel ownership +>=10%, stock in dip | 63d | 59 | +6.10% | +2.28% | +5.29% | 59.3% / 55.8% | 0.9237 | INCONCLUSIVE |
| Panel ownership +>=10%, stock in dip | 126d | 54 | +11.79% | +6.71% | +11.80% | 66.7% / 61.7% | 0.9026 | INCONCLUSIVE |
| Panel ownership -<=10%, stock in dip (negative) | 21d | 55 | -1.84% | +0.94% | -2.45% | 38.2% / 53.7% | 0.0278 | PASS |
| Panel ownership -<=10%, stock in dip (negative) | 42d | 55 | +0.38% | +1.90% | -0.89% | 52.7% / 55.7% | 0.2396 | INCONCLUSIVE |
| Panel ownership -<=10%, stock in dip (negative) | 63d | 55 | +5.41% | +2.82% | +3.09% | 60.0% / 56.5% | 0.7904 | FAIL |
| Panel ownership -<=10%, stock in dip (negative) | 126d | 52 | +6.00% | +7.77% | +8.41% | 55.8% / 61.7% | 0.3327 | INCONCLUSIVE |
| Discretionary full exit (negative) | 21d | 92 | -0.30% | +1.22% | +0.32% | 47.8% / 55.4% | 0.0792 | INCONCLUSIVE |
| Discretionary full exit (negative) | 42d | 92 | +1.39% | +2.31% | +2.09% | 54.3% / 57.3% | 0.2698 | INCONCLUSIVE |
| Discretionary full exit (negative) | 63d | 92 | +3.96% | +3.58% | +3.34% | 62.0% / 59.1% | 0.5436 | FAIL |
| Discretionary full exit (negative) | 126d | 83 | +6.54% | +10.12% | +8.57% | 61.4% / 65.6% | 0.144 | INCONCLUSIVE |
| Discretionary trim >=25% (negative) | 21d | 101 | -0.71% | +1.57% | -0.55% | 48.5% / 56.8% | 0.025 | PASS |
| Discretionary trim >=25% (negative) | 42d | 100 | +2.13% | +2.94% | +1.82% | 56.0% / 59.1% | 0.3072 | INCONCLUSIVE |
| Discretionary trim >=25% (negative) | 63d | 100 | +4.87% | +4.44% | +5.42% | 65.0% / 60.9% | 0.6084 | FAIL |
| Discretionary trim >=25% (negative) | 126d | 95 | +14.04% | +11.42% | +13.16% | 71.6% / 67.7% | 0.8283 | FAIL |
| Neighbor: add >=10% | 21d | 129 | +0.57% | +1.49% | +1.58% | 53.5% / 56.4% | 0.1904 | FAIL |
| Neighbor: add >=10% | 42d | 129 | +4.17% | +2.80% | +4.46% | 63.6% / 58.7% | 0.8572 | INCONCLUSIVE |
| Neighbor: add >=10% | 63d | 129 | +6.38% | +4.05% | +7.89% | 66.7% / 60.1% | 0.9107 | INCONCLUSIVE |
| Neighbor: add >=10% | 126d | 124 | +12.05% | +10.97% | +14.95% | 70.2% / 66.8% | 0.7051 | INCONCLUSIVE |
| Neighbor: add >=50% | 21d | 65 | +0.29% | +1.56% | +1.83% | 52.3% / 56.7% | 0.1978 | FAIL |
| Neighbor: add >=50% | 42d | 65 | +3.51% | +2.81% | +5.03% | 66.2% / 58.5% | 0.6492 | INCONCLUSIVE |
| Neighbor: add >=50% | 63d | 65 | +7.64% | +4.23% | +8.12% | 67.7% / 60.3% | 0.9031 | INCONCLUSIVE |
| Neighbor: add >=50% | 126d | 61 | +14.04% | +11.86% | +18.77% | 73.8% / 67.6% | 0.7385 | INCONCLUSIVE |

## Reading it

**Copying discretionary managers points the right way from 42 days on
but never clears the bar, and the in-sample years point the other
way.** OOS copy medians beat random by roughly 2–3 points at 42/63/126
days (P=0.93/0.87/0.93, n=148/148/142), while 2016–2021 copy medians
sat *below* random at 63 and 126 days (P=0.19/0.12). A signal that
flips sign between eras is not a rule. The threshold neighbors behave
the same way, so this isn't a knife-edge parameter choice — the whole
family is weak. The first month after a filing is consistently poor
(P=0.08 at 21 days), consistent with the filing pop being already in
the price.

**The quant panel is worse, as expected.** Renaissance holds ~3,150
positions and Millennium ~6,100; a 25% "add" there is model and pod
rebalancing. OOS 21-day median -0.62% vs +1.27% random, P=0.0000,
n=421. PLAN.md's original panel is answered: don't copy it.

**Ownership rising into a dip adds nothing beyond the dip.** The up
leg is INCONCLUSIVE at 63/126 days (P=0.92/0.90), but the down leg
also recovers (+5.41% at 63 days, above its random median), and in
sample both legs crushed random (P>=0.94 everywhere) because dips in
this hindsight universe usually recovered. The ownership direction
barely separates them.

**Exits and trims are mildly negative for a month, then done.** Trim
>=25% at 21 days: -0.71% vs +1.57% random, P=0.025, n=101, and the
in-sample 21-day cell leans the same way (P=0.09). Full exits are
similar but weaker. By 63 days both sit above random. If anything
here is real, it's short-horizon disclosure pressure, not information
about the business — and with 40 cells tested, two mechanical PASSes
at the 5% level is exactly the chance expectation. Watch-only.

## The chart, and why it doesn't rescue the signal

| Line | CAGR full | CAGR OOS | Final (growth of 1.0) |
|---|---:|---:|---:|
| Copy new/+25% adds, hold 63d, equal-weight open positions | +27.74% | +24.91% | 14.59 |
| Buy-and-hold, 30-name universe equal-weight | +20.69% | +15.44% | 7.84 |
| S&P 500 (VOO) | +13.73% | +9.35% | 4.09 |

Beta vs VOO: full 1.114, OOS 1.216. Alpha (annualized, rf=0): full
+11.16%/yr, OOS +12.73%/yr. The strategy was invested 99% of days
(349 entries, 156 OOS).

That gap is mostly **which stocks, not when**. Copy events pile into
GOOGL (35), META (34), AMZN (32), MSFT (28) and CRM (26), while the
equal-weight benchmark carries defensives the managers rarely touch.
The same-ticker random-day test above removes that tilt, and the edge
shrinks to inconclusive. The universe is also today's leaders and the
managers are ones still famous in 2026, so both choices flatter the
curve. Treating this chart as proof would repeat the Public SMH
mistake.

OOS by year, copy 63d median: 2022 -2.43% (n=23), 2023 +12.50%
(n=36), 2024 +8.89% (n=38), 2025 +3.51% (n=29), 2026 +4.02% (n=22).
The good OOS years are the AI bull years, which is another way of
saying the tilt did the work.

## In sample (context, not evidence)

| Signal | Horizon | n | Median | Random median | Mean | Win vs random win | P | Verdict |
|---|---|---:|---:|---:|---:|---|---:|---|
| Discretionary new position | 21d | 103 | +2.80% | +2.85% | +1.56% | 67.0% / 67.6% | 0.5916 | — |
| Discretionary new position | 42d | 101 | +6.01% | +5.37% | +5.38% | 79.2% / 72.5% | 0.8137 | — |
| Discretionary new position | 63d | 101 | +7.40% | +7.66% | +7.30% | 73.3% / 75.6% | 0.4586 | — |
| Discretionary new position | 126d | 100 | +13.85% | +14.47% | +14.27% | 86.0% / 83.3% | 0.3833 | — |
| Discretionary add >=25% | 21d | 130 | +1.94% | +2.89% | +1.48% | 67.7% / 67.6% | 0.124 | — |
| Discretionary add >=25% | 42d | 128 | +5.22% | +5.40% | +5.60% | 76.6% / 73.1% | 0.5113 | — |
| Discretionary add >=25% | 63d | 128 | +6.90% | +7.87% | +8.08% | 73.4% / 75.9% | 0.238 | — |
| Discretionary add >=25% | 126d | 125 | +13.08% | +15.12% | +15.84% | 88.0% / 84.7% | 0.1088 | — |
| Copy: new or add >=25% (chart) | 21d | 193 | +1.94% | +2.73% | +1.07% | 64.8% / 66.6% | 0.1079 | — |
| Copy: new or add >=25% (chart) | 42d | 189 | +5.59% | +5.26% | +5.09% | 76.2% / 72.2% | 0.7322 | — |
| Copy: new or add >=25% (chart) | 63d | 189 | +6.66% | +7.61% | +7.42% | 73.0% / 74.9% | 0.1925 | — |
| Copy: new or add >=25% (chart) | 126d | 185 | +12.99% | +14.61% | +15.02% | 86.5% / 83.4% | 0.1235 | — |
| Quant copy (Bridgewater/RenTec/Millennium) | 21d | 476 | +1.17% | +2.04% | +1.11% | 59.0% / 63.8% | 0.0088 | — |
| Quant copy (Bridgewater/RenTec/Millennium) | 42d | 451 | +4.52% | +4.03% | +4.51% | 69.6% / 68.2% | 0.891 | — |
| Quant copy (Bridgewater/RenTec/Millennium) | 63d | 451 | +5.76% | +5.72% | +6.49% | 71.6% / 71.0% | 0.6038 | — |
| Quant copy (Bridgewater/RenTec/Millennium) | 126d | 429 | +11.32% | +10.52% | +13.07% | 78.8% / 76.9% | 0.844 | — |
| Panel ownership +>=10%, stock in dip | 21d | 34 | +4.75% | +1.54% | +2.40% | 64.7% / 59.4% | 0.9908 | — |
| Panel ownership +>=10%, stock in dip | 42d | 33 | +8.79% | +2.93% | +7.51% | 72.7% / 61.7% | 0.9957 | — |
| Panel ownership +>=10%, stock in dip | 63d | 33 | +12.89% | +4.13% | +8.85% | 63.6% / 62.9% | 0.9994 | — |
| Panel ownership +>=10%, stock in dip | 126d | 33 | +15.85% | +7.04% | +19.85% | 78.8% / 64.3% | 0.983 | — |
| Panel ownership -<=10%, stock in dip (negative) | 21d | 38 | +4.69% | +2.12% | +4.96% | 68.4% / 62.6% | 0.9803 | — |
| Panel ownership -<=10%, stock in dip (negative) | 42d | 38 | +7.17% | +3.85% | +7.64% | 84.2% / 64.9% | 0.959 | — |
| Panel ownership -<=10%, stock in dip (negative) | 63d | 38 | +9.33% | +5.40% | +8.78% | 73.7% / 66.2% | 0.9416 | — |
| Panel ownership -<=10%, stock in dip (negative) | 126d | 38 | +20.50% | +9.89% | +21.06% | 78.9% / 69.4% | 0.9974 | — |
| Discretionary full exit (negative) | 21d | 90 | +2.41% | +2.81% | +2.09% | 67.8% / 66.8% | 0.394 | — |
| Discretionary full exit (negative) | 42d | 88 | +5.69% | +5.30% | +5.46% | 75.0% / 71.9% | 0.7046 | — |
| Discretionary full exit (negative) | 63d | 88 | +6.58% | +7.51% | +7.37% | 69.3% / 75.0% | 0.2951 | — |
| Discretionary full exit (negative) | 126d | 83 | +14.22% | +14.14% | +16.38% | 83.1% / 82.3% | 0.5322 | — |
| Discretionary trim >=25% (negative) | 21d | 150 | +1.87% | +2.83% | +1.30% | 63.3% / 67.0% | 0.0864 | — |
| Discretionary trim >=25% (negative) | 42d | 145 | +5.03% | +5.35% | +5.49% | 79.3% / 72.5% | 0.4283 | — |
| Discretionary trim >=25% (negative) | 63d | 145 | +8.16% | +7.78% | +7.56% | 70.3% / 75.6% | 0.6749 | — |
| Discretionary trim >=25% (negative) | 126d | 138 | +13.75% | +14.68% | +15.11% | 84.1% / 84.1% | 0.3036 | — |
| Neighbor: add >=10% | 21d | 156 | +1.84% | +2.85% | +1.29% | 66.7% / 67.2% | 0.0728 | — |
| Neighbor: add >=10% | 42d | 152 | +4.85% | +5.39% | +5.47% | 75.7% / 73.1% | 0.3334 | — |
| Neighbor: add >=10% | 63d | 152 | +6.64% | +7.89% | +7.67% | 71.1% / 76.0% | 0.1528 | — |
| Neighbor: add >=10% | 126d | 148 | +14.62% | +15.24% | +15.87% | 86.5% / 84.6% | 0.366 | — |
| Neighbor: add >=50% | 21d | 87 | +1.94% | +2.95% | +1.40% | 67.8% / 67.9% | 0.1796 | — |
| Neighbor: add >=50% | 42d | 87 | +4.86% | +5.37% | +5.49% | 74.7% / 72.9% | 0.41 | — |
| Neighbor: add >=50% | 63d | 87 | +7.51% | +7.77% | +8.56% | 73.6% / 75.7% | 0.4817 | — |
| Neighbor: add >=50% | 126d | 85 | +14.30% | +14.97% | +15.61% | 88.2% / 84.7% | 0.3875 | — |

## Caveats

- **Panel, not market.** Market-wide institutional ownership means
  the SEC's bulk 13F data sets, roughly 40 quarterly archives of every
  filer. That was out of reasonable scope, so hypothesis 2 tests 13
  managers. Berkshire dominates share counts in names it holds big,
  which makes the aggregate partly a Berkshire-flow test there.
- **Hindsight twice over.** The 30 stocks are today's liquid leaders
  and the managers are survivors still famous in 2026. Both inflate
  returns versus what a 2016 picker could have held.
- **13F is a quarter-end snapshot of longs only.** No shorts, no
  intra-quarter trades, confidential-treatment omissions invisible.
  A manager may have sold weeks before you copy the buy.
- **One macro era out of sample.** 2022–2026 holds a bear market, an
  AI bull and a 2026 drawdown, but no 2008-type crisis. Entries
  cluster on filing deadlines (four weeks a year), so effective
  independent sample is far below n, and overlapping 21–126d windows
  make bootstrap P an upper bound on confidence. One split is one
  draw; the IS/OOS sign flip on the copy leg shows exactly why.
- Pershing Square's last 13F-HR in EDGAR is 2026Q1 and Appaloosa LP's
  first is 2016Q1; both are used as filed. Issuer matching is by
  normalized name against a fixed alias table (Alphabet classes
  summed into GOOGL); Berkshire's 2016Q1 Apple entry (9,811,747
  shares, filed 2016-05-16) came through correctly as a spot check.
- Audit: `test.py --audit` recomputes every OOS 63-day n and median
  from `results.json` events plus the price CSV with plain
  csv/statistics code, no pandas scoring. All 10 signals matched.

## Files

`test.py` (fetch, score, chart, audit), `results.json` (all cells plus
63d event lists), `log`, `img/chart.webp`. Data: SEC EDGAR submissions
API and 13F-HR information-table XML, periods 2015Q3–2026Q3, cached
under `data/` locally; yfinance adjusted closes through 2026-12-16.
