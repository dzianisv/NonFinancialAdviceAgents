# Index dips — VOO / QQQ / Mag-7 dip tiers −10%…−50%

Run Dec 16, 2026. Question (Den): what to do with VOO/QQQ, does
backtesting them on different dips (−10…−50%) make sense, and when
does it make sense to buy Mag-7 / QQQ / VOO?

## Verdict first

- **VOO: no tier proven OOS.** Index dips are too rare in 2022–2026
  (OOS n ≤ 11 per tier) and −10%/−15% FAIL OOS vs random. Waiting in
  cash for a VOO dip loses to buy-and-hold: wait-for−20% CAGR 7.21%
  vs buy-and-hold 13.98% (2010–2026); wait-for−15% 13.67% ≈ hold.
  Evidence: hold/recurring-buy VOO, do not wait for a dip level.
- **QQQ: no tier proven OOS.** −15%/−20%/−25% FAIL OOS (2022 bear kept
  falling after crossing); −30% inconclusive-positive (42d +6.28%,
  126d +14.29%, n=10). Full-sample −10%/−15% PASS is pre-2022
  context, not evidence.
- **Mag-7 pooled: −25% PASS OOS at 21/42d** (42d median +8.74% vs
  random +3.10%, P=0.999, n=103); −40%/−50% PASS OOS at 63–252d.
  −10%/−15% FAIL, −20% FAIL/inconclusive. Deeper single-name dips
  bounce; shallow ones are noise. 135 primary trial cells, entries
  clustered, hindsight universe — filter passed, not certificate.
- **Credit gate helps everywhere it could be measured** (full sample,
  HYG/LQD 21d < 0 = widening): Mag-7 −25% 126d median +24.85%
  widening vs +3.50% narrowing; VOO −15% +22.03% vs −0.15%; QQQ −20%
  +29.17% vs −6.26%. Same direction as dip-regime-gates suite.

## Buy table

Median bounce = OOS median forward return at the tier named.
Frequency = crossings in 2020s (incl. re-crossings inside one bear;
distinct episodes are fewer). Credit gate = full-sample widening vs
narrowing medians at 126d.

| Asset | Buy tier proven OOS | Fires (2020s crossings) | Median bounce 42d / 126d (OOS) | Credit gate helps? |
|---|---|---|---|---|
| VOO | none (−10/−15 FAIL, −20 INC, −25+ n=0 OOS) | −15%: 17, −20%: 8, −25%: 4 | −20%: +5.81% / +6.27% (n=6, INC/FAIL) | yes (−15%: +22.03% vs −0.15%) |
| QQQ | none (−15/−20/−25 FAIL, −30 INC) | −15%: 16, −20%: 15, −25%: 10 | −30%: +6.28% / +14.29% (n=10, INC) | yes (−20%: +29.17% vs −6.26%) |
| Mag-7 pooled | **−25% (21/42d PASS)**; −40/−50% (63–252d PASS) | −25%: 136 across 7 names | −25%: **+8.74%** / +7.47% (n=103/93) | yes (−25%: +24.85% vs +3.50%) |
| AAPL | none per-name (n<20) | −25%: 9 | −25%: +5.53% / +32.56% (n=6, INC) | pooled only |
| MSFT | none per-name | −25%: 19 | −25%: +1.42% / +5.85% (n=15, FAIL) | pooled only |
| GOOGL | none per-name | −25%: 17 | −25%: +6.41% / +11.45% (n=12, INC) | pooled only |
| AMZN | none per-name | −25%: 11 | −25%: +16.10% / −8.30% (n=11, INC/FAIL) | pooled only |
| NVDA | none per-name | −25%: 18 | −25%: +20.93% / +51.03% (n=15, INC) | pooled only |
| META | none per-name | −25%: 17 | −25%: +23.64% / +31.52% (n=14, INC) | pooled only |
| TSLA | none per-name (−15/−20 FAIL) | −25%: 45 | −25%: +8.76% / −4.62% (n=30, INC/FAIL) | pooled only |

Per-name rows are descriptive (315 cells): no single name reaches
n≥20 OOS with P≥0.95 at −25%; the pooled −25% PASS is the evidence,
names inherit it as a group rule, not individually proven.

## Where prices sit today (Dec 16, 2026 close, adjusted)

Credit regime now: **widening** (HYG/LQD 21d −1.57%).

| Asset | Close | vs 252d high | −15% price | −20% price | −25% price |
|---|---|---|---|---|---|
| VOO | 639.83 | −10.66% | 608.77 | 572.96 | 537.15 |
| QQQ | 638.94 | −15.89% | 645.71 | 607.73 | 569.74 |
| AAPL | 326.57 | −8.92% | 304.76 | 286.83 | 268.91 |
| MSFT | 422.29 | −23.87% | 471.52 | 443.78 | 416.05 |
| GOOGL | 266.00 | −33.80% | 341.54 | 321.45 | 301.36 |
| AMZN | 250.29 | −11.88% | 241.42 | 227.22 | 213.01 |
| NVDA | 123.28 | −48.39% | 203.03 | 191.09 | 179.14 |
| META | 677.91 | −12.75% | 660.45 | 621.60 | 582.75 |
| TSLA | 363.56 | −25.79% | 416.40 | 391.90 | 367.41 |

Adjusted-close basis (dividends reinvested); raw prices differ
slightly. QQQ already past −15%; MSFT/TSLA between −20% and −25%+;
GOOGL/NVDA deep past proven tiers. Distance to next tier is in the
table; the proven trigger is the crossing close, not today's level.

## Method

- Tiers −10…−50% step 5: first close at/below −X% of trailing 252d
  closing high, buy crossing close, 5 bps, re-arm above tier.
- VOO 2010-09-09.., QQQ 1999-03-10.., Mag-7 pooled (AAPL MSFT GOOGL
  AMZN NVDA META TSLA, full histories), SPY 1993.. as labeled
  VOO-proxy extension for deep tiers (VOO never fell −35%+; SPY
  −50% entries: 2, both 2008, 252d median +66.89%, n=2 unproven).
- Horizons 21/42/63/126/252d vs same-asset random-day benchmark,
  bootstrap P 10,000 batched by 1,000. IS <2022 / OOS ≥2022 headline,
  IS purge at boundary. PASS P≥0.95 + median>random + n≥20; FAIL
  P≤0.50 or median<random; else INCONCLUSIVE.
- Trial count N=135 primary cells (9 tiers × VOO/QQQ/Mag7 × 5
  horizons) + 315 per-ticker + 45 SPY sensitivity. Correlated cells,
  effective N smaller. Mag-7 −25% PASS is 2 of 135 cells — deflation:
  treat as filter-passed, sized as unproven; it agrees with Suite 1
  (−20/−25% PASS, 30 names) and dip-regime-gates, which is the
  cross-check, not this suite alone.
- Credit split full-sample only (OOS subsets n<20 for indexes;
  HYG from 2007). Recovery: +10% median days VOO −15% 53d (90.5%
  within 252d), QQQ −20% 40d (80.0%), Mag-7 −25% 25d (87.6%).
  Breakeven median 1–2d is threshold-chop artifact, not recovery.
- Strategy level (VOO, $1, cash 0% while waiting): buy-and-hold
  CAGR 13.98% maxDD −34.0%; wait−15% 13.67% / −34.0% (entry
  2011-09-22); wait−20% 7.21% / −24.5% (entry 2020-03-12, decade in
  cash); monthly DCA 5y then hold 7.83%. Waiting cost is the result.
- Beta/alpha vs S&P 500 (VOO), rf=0: wait−20% beta 0.53 full / 1.00
  OOS, alpha −0.01% / −0.01% annualized; wait−15% beta 0.92 / 1.00,
  alpha +0.78% / −0.01%. Annotated on chart.
- Self-audit: independent recomputation exact — VOO −15% FULL 126d
  n=21 median +19.78%; Mag-7 −25% OOS 42d n=103 median +8.74%.

## Caveats / OOS limits

OOS 2022–2026 is a filter, not a certificate: one macro era
(post-COVID, high rates, AI boom), entries cluster in bears
(effective sample << n; VOO −15% OOS n=11 is mostly 2022+2025+2026
re-crossings), overlapping windows make P optimistic, one split =
one draw. Index deep tiers are near-untestable: VOO −35%+ never
happened, QQQ −40%+ only 2000–02, SPY −50% only 2008 (n=2).
Mag-7 is today's winners back to the 1980s — survivorship flatters
medians and alpha; early AAPL/MSFT volatility is not today's Mag-7.
Crossing-close entry inherits Suite 1 convention (signal known at
close). Full-period PASS cells are context, verdicts rest on OOS.

Chart: `img/chart.webp` — wait-for-dip tiers vs VOO/QQQ/HYG/LQD
buy-and-hold, widening red / narrowing green shading, entry markers,
HYG/LQD ratio panel. Script `test.py`, numbers `results.json`,
run record `log`.
