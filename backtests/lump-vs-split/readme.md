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

---

# Extension 2026-12-17 — exact front-load G, episodes, contributor

**Choice: same suite extended, not a new suite** — same 184 monthly starts,
same code path, so G is comparable cell-for-cell. Hypothesis recorded in
test.py docstring before the run. G = 50% day 1, then 16.67% at months
1, 2, 3 (the schedule proposed in chat Dec 16, which had NOT been tested
when proposed — neighboring split3/6 were not proof of it). Idle cash
BIL, 5bps/buy. Trials now N=7 strategies x 4 horizons = 28 primary
cells, plus exploratory regime/episode/contributor splits. IS starts
<2022, OOS starts >=2022, declared in the original run; nothing was fit
on IS, so no purge/embargo applies, but starts overlap heavily and OOS
36m n=24 is one macro era. OOS = filter, not certificate: clustered
entries, overlapping windows, one split = one draw. Benchmarks: lump =
VOO buy-and-hold = S&P 500; random-start distribution = all monthly
starts. G beta vs VOO 0.99 full / 1.00 OOS, alpha +0.16%/yr / 0.00
(2016 cohort, rf=0; after month 3 G simply is VOO).

## G vs neighbors, median $1 at 36m

| Subset | n (36m) | A lump | D split3 | G front | C split6 | B split12 | G beats lump / split6 | Yr1 maxDD A/G/C |
|---|---|---|---|---|---|---|---|---|
| Full | 184 (148) | 1.450 | 1.448 | **1.450** | 1.428 | 1.400 | 27% / 69% | -10.1/-9.9/-9.5% |
| OOS >=2022 | 48 (24) | 1.735 | 1.750 | **1.755** | 1.704 | 1.639 | 54% / 62% | -10.0/-9.9/-8.8% |
| Widening | 76 (66) | 1.446 | 1.439 | 1.442 | 1.421 | 1.397 | 29% / 82% | -12.0/-10.1/-9.9% |
| Narrowing | 106 | 1.447 | 1.448 | 1.450 | 1.428 | 1.392 | 28% / 67% | -9.8/-9.6/-8.4% |
| Today case -8..-15% + widening | 11 (10) | 1.670 | 1.640 | 1.638 | 1.592 | 1.558 | 40% / 90% | -12.0/-9.9/-9.4% |

12m/60m medians and worst deciles in log/results.json (today case G
p10 36m 1.527, best of the five; lump 1.498, split6 1.522).

**Read:** G beats split6 almost always in widening (82-90% of starts,
+2.1pp median widening, +4.6pp today case) at essentially split6's
drawdown (-10.1 vs -9.9%). Versus lump it gives up ~0-3pp median
(today case 1.638 vs 1.670) and buys ~2pp less first-year drawdown.
G and split3 are statistically the same strategy (within 0.3pp in
every subset); neither is "optimal," the plateau is lump-to-split3.
Each today-case start is listed in log: G beat lump only when the fall
deepened after entry (2020-03 +6.9pp, 2022-06 +2.4, 2022-12 +2.7,
2023-02 +1.0) and lagged 2.6-10.3pp when recovery was immediate.

## Episodes (sleeve $1, start = first match to -8..-15% + widening)

Labels are honest: only 2020 is an NBER recession (Feb-Apr 2020). 2022
was a bear market with no NBER recession; 2025 was a correction (VOO
-18.7% closing trough); 2026 so far is a -11.6% drawdown, censored.

| Episode start | A +12/+36 | G +12/+36 | C +12/+36 | Yr1 maxDD A/G/C | Underwater A/G/C |
|---|---|---|---|---|---|
| 2020-03-02 (-8.7%) | 1.274/1.351 | 1.339/1.420 | 1.321/1.400 | -28.6/-14.3/-9.4% | 3.9/2.4/1.6 mo |
| 2022-06-01 (-14.0%) | 1.047/1.514 | 1.064/1.539 | 1.094/1.582 | -16.7/-15.6/-10.5% | 9.9/9.9/9.4 mo |
| 2025-04-01 (-8.2%) | 1.181/1.262* | 1.157/1.235* | 1.117/1.193* | -12.0/-8.9/-8.8% | 1.2/1.1/0.9 mo |
| 2026-11-19 (-8.1%, daily) | 0.972* | 0.987* | 0.998* | -6.8/-3.4/-1.1% | still under |

*latest (2026-12-16), censored — no 36m outcome exists.

**2020 vs 2022 is the whole lesson.** 2020's crash came AFTER the -8.7%
start and bounced fast: front-load halved the drawdown (-14.3 vs
-28.6%) AND beat lump by 6.9pp at 36m, because tranches bought the
trough; it also beat split6 (+2.0pp) because split6 was still buying
into the recovery. 2022 fell slowly for months: split6 won (1.582),
front-load was too fast (1.539, drawdown -15.6% vs lump -16.7% — almost
no protection). 2025 recovered immediately, so lump won and every split
was pure drag. Front-load protects against a fast crash after entry,
not against a slow grind, and costs a few pp when there is no second leg.

## Ongoing contributor (normalized: annual contribution = 1 unit)

Initial cash 0.40 unit (all cash) or 0.12 (VOO sleeve only), plus
1.0/yr contributed monthly into VOO as it arrives. This assumes ALL
contributions go to VOO — an upper bound; if only part does, initial
timing matters proportionally more. Drawdown = worst value vs money-in
in year 1 (plain maxDD is distorted by inflows).

Pooled widening starts (n=66 at 36m), initial 0.40: lump 4.346,
front-load 4.338, split6 4.332, initial held in BIL 4.198. The
front-load-vs-lump timing difference is a median -0.17% of the total
portfolio, i.e. 0.7% of one year's contributions. Today case (n=10):
-0.27% of portfolio (1.3% of a year's contributions); split6 -0.62%.
With initial 0.12 the differences scale to roughly a third of that.

Per episode (initial 0.40, 36m or latest, difference vs lump as % of
portfolio): 2020 G +0.72%, C +0.51%, wait-in-BIL -3.44%; 2022 G +0.21%,
C +0.59%, wait -3.27%; 2025 G -0.46%, C -1.18%, wait -3.35%; 2026 so
far G +1.32% (weeks only, censored). Contributions-only average cost,
first 12 monthly buys vs episode start price: 2020 +5.8% (fast bounce —
contributions bought higher), 2022 -2.2% (slow bear — they did buy the
dip), 2025 +14.1%.

**Verdict:** when 2.5x the initial cash arrives within a year,
initial-cash timing among lump/front-load/split6 is a rounding error
(under ~1% of portfolio at 36m in every episode). The one decision
that consistently costs real money is NOT deploying the initial cash
(-3.3 to -5.1% of portfolio). Front-load's value is drawdown shape in
a fast crash, not expected return. Sizing and schedule remain Den's
choice; evidence says pick on sleep, not on median.

Audit: G 2020-03-02 36m independent price-ratio arithmetic 1.4199 =
path 1.4199; G widening med36 recomputed 1.4420 = starts df 1.4420.
Chart: img/chart.webp — four episode sleeve paths with widening
shading, contributor 2022, pooled widening medians with beta/alpha.
