# Rebalancing with contributions only (no selling)

Run 2026-12-17. Amounts normalized (1 unit of contributions per year, monthly); no personal dollars anywhere.

## Verdict

Contribution flow alone holds an equity-heavy portfolio on target for a decade-plus, at every starting size tested, and it actually tracks the target *tighter* than annual sell-rebalancing, because it corrects monthly instead of once a year. What it doesn't do is make money. Directing income to the underweight sleeves **lost wealth against fixed-split contributions in nearly every cell** — typically 2–4% of terminal wealth over 10 years for 70/20/10, 5–7% for 60/40 — for the plain reason that the underweight sleeves were underweight because US stocks beat them. That shortfall isn't inefficiency in the method; it's the price of actually holding the target allocation instead of quietly drifting to 85–90% US equities. Annual sell-rebalancing paid essentially the same price (within ~0.5% of terminal wealth over 10y) and did it with turnover and, in a taxable account, realized gains this test ignores.

So the honest split is: **PASS as drift control for 70/20/10 and stock-only 80/20; PARTIAL for 60/40, where flow can't refill equities after a crash or hold bonds up in a long bull; FAIL as a return rule at every size.** If you want the allocation, flow is the cheapest way to keep it. If you don't care about the allocation, fixed-split or never-rebalancing won historically, and you should admit you're choosing more US equity, not discovering free return.

By starting size (10y cohorts, median; ETF = VOO/VXUS/BND 2011–, LONG = SPY/EFA/AGG 2003–):

| start | 70/20/10 FLOW vs FIXED / drift | 60/40 | 80/20 stock-only | verdict |
|---|---|---|---|---|
| 0x annual income | ETF −2.39% / 0.20pp, LONG −2.04% / 0.22pp | −4.55% / 0.54pp, −3.32% / 0.46pp | −1.25% / 0.08pp, −1.10% / 0.06pp | Flow is effectively perfect rebalancing; sells add nothing |
| 2x | −3.21% / 0.27pp, −2.70% / 0.32pp | −5.76% / 0.85pp, −4.31% / 0.82pp | −1.79% / 0.12pp, −1.39% / 0.10pp | Same; income still dwarfs monthly drift |
| 7x | −4.09% / 0.43pp, −3.57% / 0.47pp | −6.64% / 1.75pp, −5.09% / 1.72pp | −2.41% / 0.20pp, −1.80% / 0.21pp | Equity-heavy still on target over 10y; 60/40 starts to slip, badly in crashes |

The decay is real, it just arrives later than I expected when I wrote the hypothesis. Annual income falls from ~100% of the portfolio in year 1 (start 0x) to 2.5% by year 15; from 12.8% to 1.4% starting at 7x (ETF 70/20/10). Monthly drift in a 70/20/10 is usually a few tenths of a point, so even 1–3% of the portfolio arriving per year keeps up in normal markets. It stops keeping up in two places, both visible in the chart: a crash (2008–09 pushed FLOW drift to 5.9–8.6pp at 70/20/10 and 13.8–18.6pp at 60/40 — income can't buy back a halved equity sleeve) and the late long bull, where the LONG 7x path ended 75/18/8 against a 70/20/10 target, and LONG 60/40 ended 76/24. A 60/40 holder who means it eventually needs to sell something, or accept a 70/30-ish portfolio.

## The Bernstein claim, tested both ways

William J. Bernstein, "The Rebalancing Bonus: Theory and Practice" (*Efficient Frontier*, 1996; the argument carried into *The Four Pillars of Investing*, McGraw-Hill, 2002). I read the 1996 paper directly — https://marottaonmoney.com/wp-content/uploads/2025/07/The-Rebalancing-Bonus.pdf — and couldn't verify a Four Pillars page number from a primary copy, so I'm not claiming one. His abstract: "The actual return of a rebalanced portfolio usually exceeds the expected return calculated from the weighted sum of the component expected returns." His example: 1926–94 stocks 10.19%/yr, long corporate bonds 5.51%, a 50/50 rebalanced annually returned 8.34% against a 7.85% weighted average, a +0.49pp/yr bonus.

The benchmark matters more than the number. The bonus is measured against the weighted average of component compound returns, a synthetic number nobody holds — not against the same portfolio left alone. Against Bernstein's own bar, the bonus showed up here too, in 100% of rolling 10y lump-sum windows, but much smaller than his example: median +0.08 to +0.16pp/yr for 70/20/10 and 60/40 (annual rebalance), +0.02–0.03pp/yr for 80/20 stock-only. Modern sleeves are less volatile and more correlated than 1926–94 stocks vs long bonds, and a 10% bond sleeve can't generate much. Against the bar an investor actually faces — leave it alone — annual rebalancing *lost* a median 0.25–1.05pp/yr over rolling 10y windows, beating never-rebalancing in only 0% of ETF windows and 12–36% of LONG windows. Both statements are true; only the second one is about your wealth.

Does flow capture the bonus? As much as selling does, roughly. On full contribution paths, FLOW's IRR gap against NEVER tracked ANNUAL's within about 0.1pp/yr for 70/20/10 and 80/20 (e.g. ETF 70/20/10 start 7x: FLOW −0.90, ANNUAL −0.86pp/yr). For 60/40, FLOW actually lost *less* than annual selling (−1.42 vs −1.74pp/yr at 7x), precisely because it failed to fully rebalance into bonds. There's no extra return hiding in the sells.

One exception worth naming, not selling: stock-only 80/20 in the 2022–2026 OOS cohorts, where FLOW beat FIXED by +0.07 to +0.16% over 3y in ~90% of 24 overlapping cohorts, because international finally kept pace. That's what rebalancing looks like when the laggard stops lagging — small, and one regime.

## Method

Design was fixed in the `test.py` docstring before the run; nothing was tuned afterward.

- Contributions 1/12 unit on the first trading day of each month. 5 bps on every buy and sell. **Taxes ignored, which flatters the sell-rebalance rules** — annual selling turned over 5–33 units of sells over the full paths (against 1 unit/yr of income), all of it potentially taxable, none of it charged here.
- Allocations declared upfront: 70/20/10 US/international/bond, 60/40 US/bond, 80/20 US/international. Starting portfolio at target: 0, 2x, 7x annual contributions.
- Rules: FLOW water-fills the contribution into dollar deficits (largest first, levelled); MOST puts 100% into the single most-underweight sleeve; FIXED splits at target weights; NEVER splits at current weights, so flow never corrects anything; ANNUAL is FIXED plus a sell-rebalance every 12 months; MONTHLY sell-rebalances monthly as the drift-control ceiling.
- Cohorts are rolling monthly starts, 5y/10y plus 3y cohorts starting ≥2022 (OOS), plus full path and a fresh Jan-2022 path. IS <2022 / OOS ≥2022 was declared first; parameters are round numbers, nothing was fit on IS, so no purge was needed for fitting, and cohorts crossing the boundary aren't called OOS.
- Drawdown is on unitized NAV (contributions buy units), daily on full paths, monthly closes in cohorts — labelled, since raw portfolio value hides losses behind inflows. IRR is money-weighted. Drift is sum|w−target|/2 in percentage points.
- Benchmarks: FIXED is the wealth bar; US buy-and-hold is on the chart (VOO ×7.05 over the ETF window); random-sleeve contributions (500 sims, each month's money to a sleeve drawn at target probabilities) landed almost exactly on FIXED, e.g. ETF start 7x random median 82.42 vs FIXED 82.44 vs FLOW 75.69. Random-day entry doesn't apply when every rule invests the same day.
- Trials: 6 rules × 3 allocations × 3 starting sizes × 2 datasets × (5y/10y/3y-OOS cohorts + full + OOS path) = 540 cells, plus the Bernstein lump leg. Every cell is in `results.json` and the tables below; no winner was selected from the grid, so there's no selected winner to deflate. Bootstrap P values are in the JSON and mostly 0.000 for FLOW vs FIXED — the wealth shortfall isn't noise.
- MOST (100% to one sleeve) matched FLOW's return almost exactly once the portfolio had any size, but it's silly early: starting from zero it holds one sleeve at a time, with drift up to 30–40pp in the first months. Water-filling costs nothing and doesn't do that.
- 2x costs (10 bps) changed nothing material; FLOW vs FIXED moved by ≤0.1pp, since all rules buy the same total.

Beta/alpha of FLOW 70/20/10 vs the US index (daily, rf=0, also annotated on the chart): LONG start 7x beta 0.883, alpha −0.2%/yr full; beta 0.887, alpha −0.2%/yr OOS. ETF start 7x beta 0.877, alpha −0.9%/yr full; 0.873 / −0.3%/yr OOS. A 90%-equity portfolio with international in it has beta ~0.88 and no alpha; that's the whole story.

![chart](img/chart.webp)

## Results

### ETF 10y cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 71 | -2.39 / 0.20 | -2.39 | +1.93 / 7.5 | -2.15 / 1.00 | 4.4 | -22.1% | 0% |
| 70/20/10 start2x | 71 | -3.21 / 0.27 | -3.20 | +1.46 / 7.5 | -2.89 / 1.07 | 5.4 | -22.1% | 0% |
| 70/20/10 start7x | 71 | -4.09 / 0.43 | -4.11 | +0.91 / 7.5 | -3.66 / 1.10 | 6.3 | -22.1% | 0% |
| 60/40 start0x | 71 | -4.55 / 0.54 | -4.57 | +3.86 / 10.9 | -4.07 / 1.50 | 6.3 | -18.8% | 0% |
| 60/40 start2x | 71 | -5.76 / 0.85 | -5.72 | +2.93 / 10.9 | -5.56 / 1.61 | 7.7 | -18.9% | 0% |
| 60/40 start7x | 71 | -6.64 / 1.75 | -6.63 | +1.83 / 10.9 | -6.84 / 1.64 | 9.1 | -19.2% | 0% |
| 80/20stk start0x | 71 | -1.25 / 0.08 | -1.26 | +1.12 / 5.1 | -1.17 / 0.66 | 2.8 | -24.7% | 0% |
| 80/20stk start2x | 71 | -1.79 / 0.12 | -1.78 | +0.86 / 5.1 | -1.64 / 0.69 | 3.6 | -24.7% | 0% |
| 80/20stk start7x | 71 | -2.41 / 0.20 | -2.38 | +0.53 / 5.1 | -2.17 / 0.71 | 4.2 | -24.7% | 0% |

### ETF 5y cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 131 | -0.41 / 0.06 | -0.41 | +0.51 / 4.3 | -0.35 / 0.92 | 2.4 | -22.1% | 1% |
| 70/20/10 start2x | 131 | -0.73 / 0.17 | -0.77 | +0.33 / 4.3 | -0.61 / 1.01 | 3.2 | -22.1% | 1% |
| 70/20/10 start7x | 131 | -1.06 / 0.32 | -1.06 | +0.18 / 4.3 | -0.83 / 1.06 | 3.8 | -22.1% | 0% |
| 60/40 start0x | 131 | -0.73 / 0.08 | -0.76 | +1.08 / 5.9 | -0.67 / 1.36 | 3.4 | -14.0% | 5% |
| 60/40 start2x | 131 | -1.45 / 0.19 | -1.42 | +0.72 / 5.9 | -1.21 / 1.54 | 4.4 | -14.0% | 4% |
| 60/40 start7x | 131 | -2.00 / 0.60 | -1.95 | +0.39 / 5.9 | -1.62 / 1.59 | 5.1 | -14.1% | 2% |
| 80/20stk start0x | 131 | -0.21 / 0.01 | -0.19 | +0.28 / 2.9 | -0.19 / 0.59 | 1.5 | -23.0% | 11% |
| 80/20stk start2x | 131 | -0.39 / 0.03 | -0.41 | +0.18 / 2.9 | -0.34 / 0.67 | 2.1 | -23.0% | 10% |
| 80/20stk start7x | 131 | -0.57 / 0.12 | -0.57 | +0.10 / 2.9 | -0.47 / 0.69 | 2.5 | -23.0% | 7% |

### ETF 3yOOS cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 24 | -0.16 / 0.01 | -0.17 | +0.16 / 2.4 | -0.14 / 0.89 | 1.6 | -7.0% | 0% |
| 70/20/10 start2x | 24 | -0.27 / 0.12 | -0.30 | +0.09 / 2.4 | -0.24 / 1.06 | 2.0 | -7.0% | 8% |
| 70/20/10 start7x | 24 | -0.35 / 0.40 | -0.33 | +0.04 / 2.4 | -0.30 / 1.12 | 2.2 | -7.0% | 8% |
| 60/40 start0x | 24 | -0.62 / 0.00 | -0.57 | +0.66 / 4.9 | -0.48 / 1.30 | 2.7 | -5.5% | 0% |
| 60/40 start2x | 24 | -1.07 / 0.07 | -1.06 | +0.37 / 4.9 | -0.86 / 1.55 | 3.9 | -5.5% | 0% |
| 60/40 start7x | 24 | -1.48 / 0.39 | -1.48 | +0.17 / 4.9 | -1.12 / 1.63 | 4.5 | -5.5% | 0% |
| 80/20stk start0x | 24 | +0.07 / 0.02 | +0.02 | -0.05 / 1.3 | +0.00 / 0.59 | 0.9 | -7.4% | 88% |
| 80/20stk start2x | 24 | +0.12 / 0.12 | +0.11 | -0.03 / 1.3 | +0.01 / 0.70 | 1.1 | -7.4% | 88% |
| 80/20stk start7x | 24 | +0.14 / 0.33 | +0.14 | -0.01 / 1.3 | +0.02 / 0.73 | 1.2 | -7.4% | 88% |

### LONG 10y cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 159 | -2.04 / 0.22 | -2.00 | +1.61 / 7.1 | -1.79 / 1.02 | 4.3 | -22.2% | 6% |
| 70/20/10 start2x | 159 | -2.70 / 0.32 | -2.70 | +1.18 / 7.1 | -2.41 / 1.08 | 5.3 | -22.2% | 8% |
| 70/20/10 start7x | 159 | -3.57 / 0.47 | -3.55 | +0.74 / 7.1 | -3.18 / 1.11 | 6.0 | -22.3% | 12% |
| 60/40 start0x | 159 | -3.32 / 0.46 | -3.28 | +2.55 / 9.3 | -3.04 / 1.56 | 6.1 | -18.8% | 12% |
| 60/40 start2x | 159 | -4.31 / 0.82 | -4.28 | +1.95 / 9.3 | -3.92 / 1.67 | 7.1 | -19.0% | 22% |
| 60/40 start7x | 159 | -5.09 / 1.72 | -5.08 | +1.23 / 9.3 | -4.96 / 1.70 | 8.0 | -19.2% | 29% |
| 80/20stk start0x | 159 | -1.10 / 0.06 | -1.11 | +0.77 / 4.5 | -1.00 / 0.64 | 2.8 | -24.5% | 1% |
| 80/20stk start2x | 159 | -1.39 / 0.10 | -1.41 | +0.60 / 4.5 | -1.30 / 0.68 | 3.3 | -24.5% | 3% |
| 80/20stk start7x | 159 | -1.80 / 0.21 | -1.78 | +0.37 / 4.5 | -1.65 / 0.70 | 3.8 | -24.5% | 7% |

### LONG 5y cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 219 | -0.33 / 0.10 | -0.33 | +0.40 / 3.9 | -0.30 / 0.96 | 2.1 | -22.2% | 22% |
| 70/20/10 start2x | 219 | -0.61 / 0.20 | -0.61 | +0.27 / 3.9 | -0.51 / 1.07 | 2.9 | -22.2% | 25% |
| 70/20/10 start7x | 219 | -0.87 / 0.40 | -0.89 | +0.15 / 3.9 | -0.69 / 1.11 | 3.3 | -22.2% | 24% |
| 60/40 start0x | 219 | -0.64 / 0.10 | -0.62 | +0.61 / 5.6 | -0.57 / 1.52 | 3.3 | -18.6% | 25% |
| 60/40 start2x | 219 | -1.05 / 0.31 | -1.07 | +0.41 / 5.6 | -0.95 / 1.69 | 4.2 | -18.6% | 29% |
| 60/40 start7x | 219 | -1.34 / 1.05 | -1.30 | +0.22 / 5.6 | -1.20 / 1.75 | 4.9 | -18.7% | 29% |
| 80/20stk start0x | 219 | -0.17 / 0.01 | -0.15 | +0.19 / 2.5 | -0.15 / 0.60 | 1.4 | -24.5% | 27% |
| 80/20stk start2x | 219 | -0.28 / 0.05 | -0.27 | +0.13 / 2.5 | -0.23 / 0.68 | 1.9 | -24.5% | 23% |
| 80/20stk start7x | 219 | -0.41 / 0.14 | -0.39 | +0.07 / 2.5 | -0.33 / 0.71 | 2.2 | -24.5% | 20% |

### LONG 3yOOS cohorts (median terminal vs FIXED, median mean-drift pp)

| alloc/start | n | FLOW % / drift | MOST % | NEVER % / drift | ANNUAL % / drift | FIXED drift | FLOW DD(m) | FLOW beat FIXED |
|---|---|---|---|---|---|---|---|---|
| 70/20/10 start0x | 24 | -0.09 / 0.02 | -0.10 | +0.17 / 2.4 | -0.13 / 0.91 | 1.5 | -6.9% | 8% |
| 70/20/10 start2x | 24 | -0.20 / 0.16 | -0.22 | +0.09 / 2.4 | -0.23 / 1.10 | 1.9 | -6.9% | 8% |
| 70/20/10 start7x | 24 | -0.34 / 0.42 | -0.34 | +0.04 / 2.4 | -0.28 / 1.15 | 2.2 | -6.9% | 8% |
| 60/40 start0x | 24 | -0.61 / 0.00 | -0.57 | +0.65 / 4.9 | -0.48 / 1.29 | 2.7 | -5.5% | 0% |
| 60/40 start2x | 24 | -1.06 / 0.07 | -1.05 | +0.36 / 4.9 | -0.85 / 1.54 | 3.9 | -5.5% | 0% |
| 60/40 start7x | 24 | -1.47 / 0.39 | -1.47 | +0.17 / 4.9 | -1.11 / 1.63 | 4.5 | -5.5% | 0% |
| 80/20stk start0x | 24 | +0.12 / 0.03 | +0.08 | -0.03 / 1.1 | +0.01 / 0.60 | 0.9 | -7.3% | 92% |
| 80/20stk start2x | 24 | +0.16 / 0.15 | +0.14 | -0.02 / 1.1 | +0.02 / 0.74 | 0.9 | -7.3% | 92% |
| 80/20stk start7x | 24 | +0.15 / 0.37 | +0.17 | -0.01 / 1.1 | +0.02 / 0.77 | 1.0 | -7.3% | 92% |

### Full path

| dataset/alloc/start | FLOW vs FIXED | ANNUAL vs FIXED | NEVER | FLOW IRR | FIXED IRR | FLOW DDd | FIXED DDd | FLOW drift mean/max | FLOW end w | FIXED end w | annual sells |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ETF|70/20/10|start0x | -5.6% | -5.1% | +3.5% | 11.06% | 11.69% | -31% | -32% | 0.36/2.8pp | 69/20/10 | 82/14/4 | 5.2 |
| ETF|70/20/10|start2x | -6.8% | -6.2% | +2.8% | 10.92% | 11.61% | -31% | -32% | 0.43/2.9pp | 69/20/11 | 84/13/4 | 6.8 |
| ETF|70/20/10|start7x | -8.2% | -7.8% | +1.9% | 10.78% | 11.52% | -31% | -32% | 0.74/3.4pp | 71/20/10 | 85/11/3 | 10.9 |
| ETF|60/40|start0x | -10.8% | -11.4% | +6.1% | 8.92% | 10.19% | -22% | -25% | 1.43/6.1pp | 63/37 | 81/19 | 6.0 |
| ETF|60/40|start2x | -11.5% | -13.1% | +4.9% | 9.03% | 10.25% | -22% | -25% | 2.28/9.0pp | 66/34 | 82/18 | 8.0 |
| ETF|60/40|start7x | -12.3% | -15.4% | +3.3% | 9.16% | 10.30% | -22% | -26% | 3.62/12.9pp | 70/30 | 84/16 | 12.8 |
| ETF|80/20stk|start0x | -2.6% | -2.1% | +2.1% | 12.21% | 12.49% | -34% | -34% | 0.19/1.8pp | 80/20 | 87/13 | 4.0 |
| ETF|80/20stk|start2x | -3.4% | -2.9% | +1.7% | 12.03% | 12.37% | -34% | -34% | 0.23/1.9pp | 80/20 | 88/12 | 5.2 |
| ETF|80/20stk|start7x | -4.5% | -3.9% | +1.1% | 11.85% | 12.25% | -34% | -34% | 0.30/1.7pp | 80/20 | 90/10 | 8.4 |
| LONG|70/20/10|start0x | -7.7% | -7.4% | -0.1% | 9.96% | 10.52% | -51% | -51% | 0.77/5.9pp | 71/19/10 | 85/11/3 | 11.3 |
| LONG|70/20/10|start2x | -7.4% | -7.4% | -0.1% | 9.81% | 10.31% | -51% | -52% | 1.13/7.4pp | 73/19/9 | 86/11/3 | 13.9 |
| LONG|70/20/10|start7x | -6.8% | -7.4% | -0.0% | 9.63% | 10.05% | -51% | -52% | 1.86/8.6pp | 75/18/8 | 86/11/3 | 20.4 |
| LONG|60/40|start0x | -11.6% | -14.4% | +4.1% | 8.63% | 9.50% | -34% | -33% | 2.97/13.8pp | 71/29 | 85/15 | 18.8 |
| LONG|60/40|start2x | -11.4% | -15.0% | +3.4% | 8.54% | 9.34% | -33% | -34% | 3.56/15.1pp | 73/27 | 85/15 | 22.9 |
| LONG|60/40|start7x | -9.4% | -15.9% | +2.5% | 8.54% | 9.13% | -32% | -35% | 5.37/18.6pp | 76/24 | 86/14 | 32.9 |
| LONG|80/20stk|start0x | -4.2% | -4.0% | -1.1% | 10.81% | 11.11% | -56% | -56% | 0.23/1.8pp | 80/20 | 90/10 | 6.3 |
| LONG|80/20stk|start2x | -4.1% | -3.8% | -0.9% | 10.59% | 10.86% | -56% | -56% | 0.27/1.9pp | 80/20 | 90/10 | 7.9 |
| LONG|80/20stk|start7x | -3.7% | -3.6% | -0.7% | 10.34% | 10.56% | -56% | -56% | 0.55/2.9pp | 80/20 | 90/10 | 11.7 |

## Caveats

- **One macro era, mostly.** The ETF window (2011–2026) is US-equity dominance with no bond bull and no 2008; the LONG proxy adds the GFC and a better bond decade, and the verdicts didn't change, but neither window contains a 1970s or a decade where international leads. Rebalancing's wealth cost is regime-dependent by construction: it costs most exactly when one sleeve runs away, which is the scenario both windows mostly show.
- Overlapping cohorts share almost all their data, so n=159 is nowhere near 159 independent tests and bootstrap P is an upper bound on confidence. The OOS leg is 24 overlapping 3y cohorts from a single 2022–2026 draw.
- Taxes ignored (favors selling), contributions assumed constant in real terms and never interrupted, no employer-plan restrictions, no dividends directed separately — adjusted closes reinvest distributions inside each sleeve, so a real investor sweeping dividends to the underweight sleeve would do slightly better than FLOW here.
- Hindsight universe in the mild sense: VOO/VXUS/BND and SPY/EFA/AGG are today's default sleeves, though they're broad indices rather than picked winners. EFA excludes emerging markets and Canada, so LONG international isn't VXUS.
- Starting at exactly target is generous to FLOW. Someone starting 15pp off target at 7x income would take years to converge, and a crash can put a 60/40 that far off in months.

## Audit

A second code path (plain lists, greedy slice-by-slice deficit filling instead of the waterfill routine) recomputed the ETF 70/20/10 start-7x full path: FLOW 75.685060 vs 75.685059 main, ANNUAL identical to six decimals. Readme numbers come from `results.json`, generated in the same run as `log`.

Practical reading: if you've chosen an allocation, send each contribution to whatever's underweight and skip the sells until either a crash knocks a bond-heavy portfolio far off target or income drops below roughly 2% of the portfolio per year. Just don't expect it to pay you. In these windows it charged about 0.4–0.7pp/yr of IRR against fixed-split for 70/20/10, and what you bought was knowing what you own.
