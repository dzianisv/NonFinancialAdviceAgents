# Lump-sum vs split deployment into VOO

Run 2026-12-16. Question (Den): invest free cash in VOO in one day or
split over a year? Den remembered split giving better results in an
earlier backtest — **refuted for median outcome; split wins only on
drawdown/regret.** Prior results cited: index-dips monthly DCA 5y CAGR
7.83% vs buy-and-hold 13.98%; dip-regime-gates tranches median ~2.5x
below lump at -20% episode, worst decile -6.49% vs -19.82% (126d).
Same pattern here.

Method: every monthly start Sep 2010–Dec 2025 (n=184), $1 deployed:
A lump day 1; B 12 monthly; C 6 monthly; D 3 monthly; E 12 monthly,
double tranche if VOO ≤-10% from 252d high AND credit widening
(HYG/LQD 21d<0), skip/defer if narrowing, forced month 12;
F wait first -15% crossing within 12m else month 12. Idle cash earns
BIL total return (0% sensitivity: B med36 1.396 vs 1.400 — immaterial).
Costs 5bps/buy. IS start <2022, OOS start ≥2022. Trials N=6 strategies
× 4 horizons = 24 primary cells (+ exploratory regime splits).
Benchmarks: lump = VOO buy-and-hold = S&P 500; random-start
distribution = all monthly starts. Starts overlap heavily: effective
independent n far below 184 (OOS 48 starts ≈ 1 macro era). OOS is a
filter, not a certificate.

## Median terminal value of $1 (full / OOS starts)

| Strat | 12m | 24m | 36m | 60m | beats lump 36m | p10 36m | med maxDD yr1 |
|---|---|---|---|---|---|---|---|
| A lump | 1.157/1.181 | 1.315/1.436 | 1.450/1.735 | 1.895/n/a | — | 1.316 | -10.1% |
| B split12 | 1.093/1.132 | 1.254/1.357 | 1.400/1.639 | 1.783/n/a | 17% | 1.240 | -6.4% |
| C split6 | 1.128/1.166 | 1.300/1.395 | 1.428/1.704 | 1.829/n/a | 22% | 1.283 | -9.5% |
| D split3 | 1.148/1.174 | 1.300/1.411 | 1.448/1.750 | 1.857/n/a | 27% | 1.301 | -9.9% |
| E credit-accel | 1.060/1.084 | 1.225/1.311 | 1.379/1.549 | 1.732/n/a | 18% | 1.180 | -4.2% |
| F wait-15% | 1.012/1.053 | 1.200/1.356 | 1.385/1.540 | 1.735/n/a | 31% | 1.132 | -0.2% |

## Regime splits (median 36m, A vs B vs E)
- Start dd 0..-10% (n=157): A 1.410, B 1.370, E 1.335.
- Start dd -10..-20% (n=12): A 1.718, B 1.638, E 1.610; F 1.660, beats lump 58%.
- Start dd below -20% (n=2): A 1.828, B 1.514 — lump dominates deep.
- Start widening (n=76): A 1.446, B 1.397. Narrowing (n=106): A 1.447, B 1.392.
  Credit state at start does not rescue split; E (skip narrowing) is worst median.
- **Today case (dd -8..-15% + widening, n=11): A med12/36 1.181/1.670,
  B 1.124/1.558, D 1.168/1.640, E 1.099/1.513. Lump won 91% of starts
  vs split12. Small n, clustered — direction only.**

Beta/alpha vs S&P 500 (VOO), rf=0, 2016 cohort daily: Split12 beta
0.97 full / 1.00 OOS, alpha -0.05% / -0.01% per yr; Credit-accel E
beta 0.96 / 1.00, alpha -0.27% / -0.01%. Annotated on chart.
Alpha ≈ 0: split is diluted lump, no skill.

## Verdict
- Median outcome: **lump wins** every horizon, IS and OOS. Split12
  beats lump in only 17% of starts; cost ≈ -5.0pp at 36m median.
- Split buys lower first-year drawdown (-6.4% vs -10.1% median maxDD)
  and lower regret if crash follows deployment. That insurance is the
  only proven benefit. Split3 (D) is cheapest insurance: median ≈ lump
  full-sample, OOS med36 slightly above lump (1.750 vs 1.735, overlap
  noise), maxDD similar to lump.
- E credit-accelerated split: FAIL as return strategy (worst median,
  best drawdown -4.2%). Skipping narrowing months = staying in cash
  through recoveries.
- F wait-for-dip: FAIL median, near-zero yr1 drawdown only because
  mostly cash.
- For Den's case today (VOO ~-10.7%, credit widening): historical
  subset favors lump or fast split (3m), not 12m split. Sizing/regret
  tolerance is Den's decision; evidence prices 12m split insurance at
  ~5pp median over 3y.

Audit: median36 A/B recomputed from starts.csv exact (1.450/1.400,
beat 17%); lump Jan-2022 36m independent price ratio 1.292 vs csv
1.297 (exact start/end trading-day convention). Caveats: overlapping
starts, one macro era OOS, VOO only (no SPY extension needed, 2010+
covers 2008? No — 2008 excluded, stated), BIL cash proxy, taxes ignored.
