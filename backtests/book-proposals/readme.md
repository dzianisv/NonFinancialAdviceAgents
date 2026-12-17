# Book proposals for continuous income, head-to-head

**No published rule, run with its author's own parameters, beat simply investing every monthly contribution into the S&P 500 immediately — on terminal wealth, for a monthly contributor, after the author published it.** Faber, GTAA, GEM, value averaging, Kitces-Pfau, and Asness value-only all finished 9-56% behind immediate DCA over their post-publication windows. What several of them did deliver, exactly as promised, is drawdown control: Faber's 10-month rule capped the worst drawdown at -25% over 77 years while DCA took -49%, and it produced the best worst-case 10-year cohort in the whole test. The books mostly aren't lying; they're answering a retiree's or a lump-sum holder's question, and a contributor who keeps buying through crashes already owns much of the protection those rules sell.

![chart](img/chart.webp)

## Method in one paragraph

1/12 unit every month (normalized, no dollars), 5 bps on non-cash trades (10 bps changed no ranking), idle cash earns T-bills. Long window: Shiller S&P total return, a 10-year bond proxy priced monthly from Shiller's long rate, FRED TB3MS, Jan 1950-Nov 2026, with every monthly 10/20/30-year cohort. ETF window: SPY/EFA/IEF/DBC/VNQ/AGG/BIL total-return month-ends, 2010-2026, 5/10-year cohorts. The windows are never ranked against each other — the ETF era is one long US bull market, which is precisely why it needs its own table. Parameters are the authors'; nothing was tuned by us, so our selection bias is small, but publication bias isn't, because authors publish what worked on the data they had. The honest out-of-sample test is therefore post-publication performance, reported per rule below. Trials N = 10 long lines + 4 ETF lines. Drawdowns use unitized NAV, since contributions hide losses in raw portfolio value. Taxes are ignored everywhere, which flatters Faber, GEM, and value averaging substantially in a taxable account.

One method catch worth stating plainly: Shiller's price is a monthly average, known only at month-end. Our first run let trend rules trade at that average and Faber "won" by 68% — it was selling at the average of a falling month, a price nobody can get. Price signals on long data are lagged one month in the results below.

## Long history, 1950-2026 (1950-01..2026-11 (922 contributions, 76.83 units))

| rule | terminal/unit | vs DCA | IRR | max DD | turn/yr | avg equity/bond/cash | cohort med vs DCA (beat %) | worst cohort |
|---|---|---|---|---|---|---|---|---|
| Maggiulli/Malkiel 100% DCA | 387.93 | +0.0% | 11.03% | -49.0% | 0.00 | 100/0/0 | +0.0% (0%) | 7.03 |
| 60/40 annual rebal | 127.82 | -67.1% | 9.20% | -24.7% | 0.06 | 61/39/0 | -7.6% (23%) | 9.98 |
| Graham 50/50 (55/45) | 92.79 | -76.1% | 8.66% | -21.4% | 0.06 | 51/49/0 | -9.7% (23%) | 10.43 |
| Kitces-Pfau CAPE 30/45/60 | 68.42 | -82.4% | 8.15% | -18.4% | 0.13 | 40/60/0 | -10.1% (24%) | 10.55 |
| Asness sin a little | 306.67 | -20.9% | 10.65% | -45.3% | 0.19 | 89/0/11 | -0.7% (46%) | 7.38 |
| Asness+mom (our reconstr.) | 636.45 | +64.1% | 11.85% | -40.9% | 0.49 | 106/0/-6 | +2.7% (67%) | 8.67 |
| Edleson value averaging | 56.57 | -85.4% | 7.83% | -28.5% | 0.12 | 53/0/47 | -4.0% (31%) | 7.09 |
| Faber 10m SMA S&P | 234.71 | -39.5% | 10.20% | -25.0% | 1.25 | 72/0/28 | -7.4% (33%) | 12.61 |
| Save 12mo, lump (control) | 367.55 | -5.3% | 10.94% | -49.0% | 0.03 | 98/0/2 | -2.9% (16%) | 7.32 |
| 60/40 income redirect | 167.69 | -56.8% | 9.65% | -33.5% | 0.00 | 69/31/0 | -8.0% (23%) | 10.02 |

Full-path terminal wealth over 77 years exaggerates small return gaps, so cohorts are the real evidence. S&P lump buy-and-hold did x4536 (bonds x47, cash x22) — context only, because future income can't be lumped.

### 10-year cohorts (n=803; worst DCA start 1999-03-01)

| rule | 10y med/unit | med vs DCA | beat | worst | med DD |
|---|---|---|---|---|---|
| Maggiulli/Malkiel 100% DCA | 1.802 | +0.0% | 0% | 7.03 | -26% |
| 60/40 annual rebal | 1.552 | -7.6% | 23% | 9.98 | -17% |
| Graham 50/50 (55/45) | 1.489 | -9.7% | 23% | 10.43 | -13% |
| Kitces-Pfau CAPE 30/45/60 | 1.450 | -10.1% | 24% | 10.55 | -8% |
| Asness sin a little | 1.731 | -0.7% | 46% | 7.38 | -21% |
| Asness+mom (our reconstr.) | 1.792 | +2.7% | 67% | 8.67 | -28% |
| Edleson value averaging | 1.727 | -4.0% | 31% | 7.09 | -20% |
| Faber 10m SMA S&P | 1.624 | -7.4% | 33% | 12.61 | -12% |
| Save 12mo, lump (control) | 1.751 | -2.9% | 16% | 7.32 | -24% |
| 60/40 income redirect | 1.541 | -8.0% | 23% | 10.02 | -17% |

### 30-year cohorts (n=563)

| rule | 30y med/unit | med vs DCA | beat | worst | med DD |
|---|---|---|---|---|---|
| Maggiulli/Malkiel 100% DCA | 6.115 | +0.0% | 0% | 109.21 | -42% |
| 60/40 annual rebal | 5.152 | -18.5% | 5% | 84.40 | -24% |
| Graham 50/50 (55/45) | 5.000 | -22.9% | 4% | 77.08 | -20% |
| Kitces-Pfau CAPE 30/45/60 | 5.079 | -26.3% | 3% | 72.80 | -18% |
| Asness sin a little | 5.662 | -5.1% | 37% | 100.60 | -40% |
| Asness+mom (our reconstr.) | 7.789 | +20.7% | 98% | 108.90 | -33% |
| Edleson value averaging | 5.007 | -21.1% | 7% | 97.65 | -37% |
| Faber 10m SMA S&P | 5.923 | -7.2% | 34% | 123.19 | -25% |
| Save 12mo, lump (control) | 5.957 | -2.4% | 12% | 104.19 | -41% |
| 60/40 income redirect | 4.954 | -21.0% | 1% | 82.56 | -24% |

20-year cohorts and 10-year-by-era splits are in results.json. The era split matters: Faber's median 10-year cohort trailed DCA by 5.3% for 1950-79 starts but by 13.6% for 1980-99 and 12.7% for 2000-16, and Kitces-Pfau went from -9.5% to -27.2% across those eras as CAPE stayed high for decades.

### Post-publication (the honest OOS)

| rule | from | yrs | /unit | DCA /unit | vs DCA | max DD vs DCA | IRR vs DCA |
|---|---|---|---|---|---|---|---|
| Graham 50/50 (55/45) | 1950-01 | 76.8 | 92.79 | 387.93 | -76.1% | -21% vs -49% | 8.7% vs 11.0% |
| Edleson value averaging | 1989-01 | 37.8 | 7.52 | 12.15 | -38.1% | -44% vs -49% | 8.9% vs 10.8% |
| Faber 10m SMA S&P | 2008-01 | 18.8 | 3.01 | 4.39 | -31.3% | -19% vs -45% | 10.6% vs 14.0% |
| Kitces-Pfau CAPE 30/45/60 | 2016-01 | 10.8 | 1.29 | 2.33 | -44.6% | -18% vs -19% | 4.6% vs 14.8% |
| Asness sin a little | 2018-01 | 8.8 | 1.80 | 1.98 | -9.0% | -15% vs -19% | 12.9% vs 15.0% |
| Asness+mom (our reconstr.) | 2018-01 | 8.8 | 1.99 | 1.98 | +0.6% | -22% vs -19% | 15.1% vs 15.0% |

## ETF era, 2010-2026 (2010-01..2026-11 (202 contributions, 16.83 units))

| rule | terminal/unit | vs DCA | IRR | max DD | turn/yr | avg equity/bond/cash | cohort med vs DCA (beat %) | worst cohort |
|---|---|---|---|---|---|---|---|---|
| 100% SPY DCA | 3.70 | +0.0% | 14.04% | -23.9% | 0.00 | SPY100 EFA0 bnd0 DBC0 VNQ0 BIL0 | +0.0% (0%) | 5.59 |
| 60/40 annual rebal | 2.31 | -37.5% | 9.24% | -20.3% | 0.04 | SPY61 EFA0 bnd39 DBC0 VNQ0 BIL0 | -10.9% (1%) | 5.29 |
| Faber GTAA5 | 1.64 | -55.6% | 5.60% | -11.3% | 1.84 | SPY17 EFA14 bnd13 DBC11 VNQ14 BIL31 | -20.5% (1%) | 5.22 |
| Antonacci GEM | 2.12 | -42.7% | 8.33% | -21.3% | 3.96 | SPY71 EFA18 bnd10 DBC0 VNQ0 BIL0 | -13.9% (0%) | 4.85 |

### 5-year cohorts (n=143) / 10-year (n=83, in results.json)

| rule | 5y med/unit | med vs DCA | beat | worst | med DD |
|---|---|---|---|---|---|
| 100% SPY DCA | 1.392 | +0.0% | 0% | 5.59 | -19% |
| 60/40 annual rebal | 1.248 | -10.9% | 1% | 5.29 | -11% |
| Faber GTAA5 | 1.130 | -20.5% | 1% | 5.22 | -6% |
| Antonacci GEM | 1.208 | -13.9% | 0% | 4.85 | -19% |

| rule | from | yrs | /unit | DCA /unit | vs DCA | max DD vs DCA | IRR vs DCA |
|---|---|---|---|---|---|---|---|
| Faber GTAA5 | 2010-01 | 16.8 | 1.64 | 3.70 | -55.6% | -11% vs -24% | 5.6% vs 14.0% |
| Antonacci GEM | 2015-01 | 11.8 | 1.72 | 2.46 | -30.0% | -21% vs -24% | 8.8% vs 14.3% |

GEM beat SPY DCA in 0 of 143 five-year cohorts; GTAA in 1%. This window contains no 2008 and no long bear market, so it's close to the worst possible exam for trend rules — but it's also the only exam an ETF investor actually got, and Antonacci's book claims equity-like returns with bond-like drawdowns, which plainly did not replicate (-30% vs DCA since 2015, drawdown barely better: -21% vs -24%).

## Verdict per book

- **Maggiulli / Malkiel (invest income immediately): replicates.** It's the bar, and no authored rule cleared it on terminal wealth post-publication. Its cost is real too: -49% max drawdown and the worst 10-year cohort of any rule in the test.
- **Graham 50/50: does what he said, for the person he wrote for.** -21% worst drawdown over 77 years, 44 rebalances total, and it gave up 2.4 points of IRR to DCA. Graham promised a defensive investor sleep, not outperformance. His 25-75% range is **UNTESTABLE as authored** — he gave no valuation trigger table, so any "Graham CAPE rule" is someone else's invention.
- **Kitces-Pfau: doesn't transfer to accumulators.** Written for retirees facing sequence risk; applied to a contributor it held 40% equity on average, trailed DCA by 27% in median 2000-16 10-year cohorts, and finished -45% post-publication with a drawdown barely better than DCA's (-18% vs -19%). A contributor's future income is already the bond this rule keeps buying.
- **Asness "sin a little" (value only): the closest authored rule, still behind.** Median 10-year cohort -0.7% vs DCA, won 46% of cohorts, drawdown -45% vs -49%, -9% since 2018. Modest timing, modest result — which is roughly what the paper claims. Our reconstructed value+momentum blend is the only line that beat DCA in cohorts (+2.7% median 10y, +20.7% 30y, 67-98% of cohorts), but it averaged 106% equity, used leverage financed at T-bill+1%, its momentum mapping is our invention rather than a quoted parameter, and post-2018 it's only +0.6% with a deeper drawdown than DCA. Treat it as INCONCLUSIVE and not an author replication: much of the long-window win is simply holding more equity through a 77-year bull market.
- **Edleson value averaging: Hayley's critique holds.** With the side fund honestly capped, median 10-year cohort -4.0% vs DCA, 30-year -21.1%, -38% since 1989. The path was unaffordable at least once in 95% of 10-year cohorts (median 6 of 40 quarterly trades, worst 34) — in crashes it demands money a contributor doesn't have, and in bull markets it parks contributions in T-bills (47% average cash on the full path, because realized returns beat the 0.5%/month assumed path). IRR flatters it less here than in Edleson's framing because terminal wealth counts the side fund.
- **Faber 10-month SMA: drawdown claim replicates, return claim doesn't, for contributors.** Worst drawdown -25% in any cohort of any length, best worst-case 10/20/30-year cohorts in the test, 96 switches in 77 years. It also trailed DCA by 7.4% in the median 10-year cohort and 31% since 2008, before taxes on every switch. If the goal is never seeing -40%, this is the rule that delivered; price it as insurance, roughly 0.8 points of IRR on the full path.
- **Vanguard-style controls:** saving a year and lumping cost 2.4-2.9% per cohort versus monthly — waiting has a measurable price even with T-bill interest. Rebalancing 60/40 by income redirection alone never sold anything and ended up 69/31 on average, because once the portfolio dwarfs contributions, new money can't steer it. Redirection works early and quietly stops working later.
- **Faber GTAA5 / Antonacci GEM:** GTAA delivered its drawdown promise (-11% worst, -6% median 5y) at -56% terminal wealth since 2010, holding 31% BIL on average. GEM delivered neither side of its claim in the ETF era. Both look far better on the pre-2010 data their authors used; that's publication bias doing exactly what it does.

## Beta / alpha vs S&P (rf=0; NAV returns)

Long:

| rule | beta full | alpha/yr full | beta 2022+ | alpha/yr 2022+ |
|---|---|---|---|---|
| Maggiulli/Malkiel 100% DCA | 1.001 | -0.02% | 1.018 | -0.21% |
| 60/40 annual rebal | 0.61 | +2.12% | 0.673 | -1.38% |
| Graham 50/50 (55/45) | 0.518 | +2.55% | 0.595 | -1.71% |
| Kitces-Pfau CAPE 30/45/60 | 0.405 | +3.36% | 0.414 | -2.33% |
| Asness sin a little | 0.918 | +0.60% | 0.819 | +0.83% |
| Asness+mom (our reconstr.) | 1.001 | +0.88% | 1.029 | -0.49% |
| Edleson value averaging | 0.53 | +2.22% | 0.43 | +2.28% |
| Faber 10m SMA S&P | 0.548 | +4.17% | 0.562 | +4.95% |
| Save 12mo, lump (control) | 0.979 | -0.20% | 1.018 | -0.21% |
| 60/40 income redirect | 0.702 | +1.45% | 0.939 | -0.51% |

ETF:

| rule | beta full | alpha/yr full | beta 2022+ | alpha/yr 2022+ |
|---|---|---|---|---|
| 100% SPY DCA | 1.005 | -0.09% | 1.018 | -0.22% |
| 60/40 annual rebal | 0.632 | +0.50% | 0.716 | -1.25% |
| Faber GTAA5 | 0.298 | +0.99% | 0.234 | +1.99% |
| Antonacci GEM | 0.79 | -2.61% | 0.662 | -0.59% |

Alpha here mostly reflects holding bonds and cash during a period when both paid something, not skill; it's reported because the house standard requires it, not because it decides anything.

## Caveats

Taxes ignored (hurts Faber/GEM/VA most in reality; a taxable Faber switch realizes gains 96 times in 77 years). Shiller prices are monthly averages, which smooths drawdowns for every rule and forces the one-month signal lag. The bond proxy is a constant-10y par bond priced from the long rate, not a real fund. Overlapping cohorts aren't independent, so beat-rates are descriptive, not p-values. The ETF window is one US-led bull market with no 2008-type event; the long window contains several, which is why the two tables must not be merged. CAPE lagged one month; GDP/earnings revisions mean historical CAPE isn't exactly what a 1970 investor saw. Asness leverage financing at T-bill+1% is generous versus retail margin. House OOS (2022+) is in results.json — five years can't judge rules whose cycle is a decade, and it doesn't change any verdict above.

Audit: DCA terminal wealth recomputed in closed form from total-return ratios matched the simulator to 1e-14 in both windows; Faber NAV recomputed vectorized matched within 0.17%, exactly the contribution-buy costs the vectorized version omits.
