# Continuous income into VOO: immediate monthly vs every reserve rule

**Verdict: FAIL for every timing/reserve rule as a return strategy. Investing each
monthly contribution immediately won the full path, won the median 5-year and
10-year cohort against all 12 alternatives, and beat the 80/20 ladder in
135 of 135 five-year cohorts.** A reserve is insurance with a measured price:
80/20 cost about 1.1–1.5% of terminal wealth and bought under 2 points of
drawdown relief in 5-year cohorts, and almost none (0.1 point) once the
portfolio was seasoned. Waiting for a −20% VOO dip without forced deployment
lost 29.5% over the full path — VOO simply doesn't offer that dip often enough.

![chart](img/chart.webp)

## Why this question is different from lump-vs-split

Existing cash can be lumped or split. Future income can't: it doesn't exist
yet. The only choice a contributor has is to invest each paycheck on arrival
or to deliberately idle it in T-bills hoping for a discount. This suite tests
that choice and nothing else. It says nothing about *what* to buy with a
contribution — VOO versus a single name at −20% is a different claim, and the
optional Mag-7 reserve layer was not run (see Caveats).

## Method

- 1/12 unit on the first trading day of each month (1 unit/year, normalized,
  scale-free), Oct 2010 to 2026-12-16, 195 contributions. Idle cash earns BIL
  total return. 5 bps per buy, 10 bps sensitivity unchanged in ranking.
- Drawdown signal from SPY's 252-day closing high, because VOO had no 252-day
  history in 2010; it's the same index. Credit widening is HYG/LQD 21-day
  ratio change below zero, reusing dip-regime-gates. Signals come from the
  prior close and trades execute at today's close, so there's no look-ahead.
- **Trials N=13 strategies** × 3 cohort horizons, all reported below. The
  median trial (of the 12 non-benchmark rules) finished −3.6% versus immediate
  in 5-year cohorts, so the best-looking reserve isn't a selected winner hiding
  a bad field — the whole field lost.
- IS/OOS declared before running: parameters are round, book-style numbers and
  nothing was fit on IS. The OOS judge is a fresh contributor from 2022-01 plus
  complete 3-year cohorts starting ≥2022, because no 5-year cohort starting
  ≥2022 has finished yet. IS 3-year cohorts end before 2022 (purged).
  Overlapping cohorts mean the bootstrap P is an upper bound on confidence;
  effective independent n is far below the cohort count.
- Drawdown is measured on unitized NAV, since contributions hide losses in raw
  portfolio value. Returns are IRR (money-weighted). CAGR of portfolio value
  would be meaningless with inflows, so it isn't reported.
- Benchmarks: A immediate DCA (the bar to beat), VOO buy-and-hold
  (×8.089 Oct 2010–end, 13.8% CAGR — a lump that income can't replicate), and
  random delay, where each contribution waits a uniform 0–252 trading days
  (500 sims, median terminal 50.72 versus A's 53.76). Dip rules mostly failed
  to beat even random waiting.

Strategies: **A** immediate · **B10/15/20** wait in BIL for drawdown ≤−10/−15/−20%,
**f** adds 12-month forced deployment per cash lot · **C80/C50** base+reserve
80/20 and 50/50, reserve ladder ⅓ at −10%, half the remainder at −15%, all at
−20%, tiers re-arm above −5%, reserve lots expire after 12 months ·
**D80/D50** same ladder but a tier fires only when credit is also widening ·
**E** 3-month buffer refilled in calm times, deployed whole at −15% ·
**F** annual lump (drag control).

## Results

### Rolling cohorts versus immediate A

| Strategy | 5y med vs A (n=135) | 5y beat A | 5y NAV DD | 10y med vs A (n=75) | OOS 3y med vs A (n=24) | IS 3y med vs A (n=99) |
|---|---|---|---|---|---|---|
| C80 / D80 80/20 ladder | −1.13% / −1.10% | 0% | −21.3% / −20.8% | −1.24% / −1.20% | −1.56% / −1.57% | −1.33% |
| E 3-month buffer | −2.05% | 0% | −20.8% | −2.03% | −1.97% | −2.25% |
| C50 / D50 50/50 | −2.82% / −2.76% | 0% | −18.2% / −17.0% | −3.10% / −3.00% | −3.90% / −3.92% | −3.32% |
| B15f wait −15%, forced | −4.78% | 9% | −14.4% | −5.18% | −3.61% | −7.34% |
| F annual lump | −5.20% | 0% | −17.1% | −5.34% | −7.10% | −5.62% |
| B20 wait −20%, no force | −9.63% | 18% | −9.6% | −12.92% | −18.54% | −15.44% |
| **A immediate** | — | — | **−23.2%** | — | — | — |

Full tables for all 13 in `log` and `results.json`. Bootstrap P(median diff > 0)
was 0.0 for every rule in 5y/10y cohorts. Credit gating (D versus C) changed
almost nothing — widening and VOO drawdowns are nearly the same event at index
level, unlike single names where the gate mattered in dip-regime-gates.

One cell went the other way and deserves naming: B15 with no forced deployment
beat A by a median +0.53% in OOS 3-year cohorts (P=0.766, beat A in 58%) and by
+2.61% for the fresh 2022 contributor. That isn't a PASS. P is below 0.95 on
24 heavily overlapping cohorts, the same rule lost a median 11.2% in IS
cohorts, and it ended the OOS path holding 1.72 units of uninvested cash —
part of its "win" is simply cash marked against a VOO that had just fallen,
with the deployment still owed.

### Full path, Oct 2010 – Dec 2026 (16.25 units contributed)

| Strategy | Terminal | Per unit | vs A | IRR | NAV max DD | Avg cash | Avg wait |
|---|---|---|---|---|---|---|---|
| A immediate | 53.76 | 3.31 | — | 13.46% | −34.0% | 0% | 0d |
| D80 / C80 | 52.99 / 52.98 | 3.26 | −1.4% | 13.31% | −33.9% | 3.0% | ~290d |
| E buffer | 52.54 | 3.23 | −2.3% | 13.22% | −33.8% | 6.0% | 869d |
| C50 | 51.81 | 3.19 | −3.6% | 13.07% | −33.6% | 7.6% | 284d |
| F annual lump | 51.33 | 3.16 | −4.5% | 12.97% | −33.1% | 11.1% | 169d |
| B15f | 50.54 | 3.11 | −6.0% | 12.81% | −33.3% | 14.6% | 275d |
| B20 no force | 37.91 | 2.33 | −29.5% | 9.72% | −22.4% | 60.9% | 1438d |

The seasoned-portfolio point matters most here. Early on, a reserve is a large
share of a small portfolio and visibly softens drawdowns. Later, 20% of income
is a rounding error against the accumulated portfolio, so the insurance
quietly expires while the cash drag keeps billing: full-path C80 drawdown
−33.9% versus A's −34.0%. Sub-period NAV returns (in `log`) show the same
convergence — by 2025–26 the strategies are indistinguishable year to year.

NAV beta/alpha versus VOO (rf=0, daily): C80 full 0.975/−0.05% a year, OOS
0.997/+0.02%; B15f full 0.895/−0.10%, OOS 0.985/+0.19%; E full 0.959/−0.55%.
Beta below 1 with alpha near zero is the signature of cash drag, not skill.

### Recession and bear episodes

Fresh contributor at each episode start (reserve starts empty, which
understates reserves; seasoned versions starting 36 months earlier are in
`log` and don't change the ranking):

- **2020 COVID** (36 contributions to Jan 2023): A terminal 3.13 on 3 units,
  NAV DD −27.4%. C80 −0.7% versus A, B15f −3.4%, annual lump −7.7%. The bounce
  was too fast for waiting to pay; immediate monthly buys already caught it.
- **2022 bear** (to Jan 2025): A 3.99, IRR +19.4%, average VOO cost 395 against
  a 411 start — monthly buying through the bear did the dip-buying by itself.
  C80 −1.2%, B15f −4.3% despite a lower average cost, because 0.94 unit was
  still sitting in cash at evaluation.
- **2025–26** (24 contributions, censored, not 36 months): E +0.8% and B15f
  +0.7% versus A so far, again with large cash balances uninvested into a
  fallen market. Incomplete window; no verdict rests on it.

## Books

- **Nick Maggiulli, *Just Keep Buying* (2022), ch. 14 "Why You Shouldn't Wait
  to Buy the Dip."** His omniscient dip-buyer — knowing every exact bottom
  between all-time highs, saving $100/month and buying only there — still lost
  to plain monthly DCA in over 70% of rolling 40-year periods starting
  1920–1980, and missing the bottom by two months cut the dip-buyer's win rate
  from 30% to 3%. His mechanism matches this suite's: severe dips are rare, so
  idle cash mostly misses rising markets. Ch. 13 covers the separate lump-sum
  question (Vanguard: lump beat 12-month gradual entry in about 67% of rolling
  periods). Claims verified Dec 17, 2026 against published excerpts and
  independent summaries, not the print edition; chapter numbers are from those
  summaries.
- **Burton G. Malkiel, *A Random Walk Down Wall Street* (1973; 50th-anniversary
  ed. 2023).** Dollar-cost averaging is one of his core practical principles,
  on the ground that nobody can consistently time the market. In a Kiplinger
  interview on the 50th edition he gives the contributor's version: the S&P 500
  ended 2000–2009 where it started, yet an investor who contributed regularly
  and reinvested dividends made more than 5% a year. That's exactly the 2022
  episode above. The specific volatile-versus-rising worked example circulating
  in secondary recaps wasn't verified against the book and isn't relied on here.

Book and backtest agree, which is rare enough to say plainly.

## Candidate rule the evidence supports

Invest each contribution immediately on arrival. No VOO timing reserve, no
dip-wait, no annual batching — those are measured costs with drawdown relief
that shrinks as the portfolio grows. If a reserve is kept anyway for
psychological or single-name reasons, the honest label is insurance, and the
measured VOO price of 80/20 is roughly 1.1–1.5% of terminal wealth.

What this suite does *not* settle: whether the monthly contribution should
tilt toward whatever is at a proven dip trigger that month (a single name at
−20% with credit widening, per dip-regime-gates) instead of always buying VOO.
Timing the *destination* while never delaying the *money* is the natural next
test, and it's untested until run.

## Caveats

- One country, one asset, 2010–2026: no 2008-type crisis, no lost decade in
  the window, and VOO compounded 13.8%. Cash drag scales with market return, so
  a flat decade would shrink these gaps — Maggiulli's 1920–1980 evidence is the
  longer-history check, and it points the same way.
- OOS is one macro era (2022 bear, AI bull, 2025 correction, 2026 drawdown).
  Overlapping cohorts inflate n; effective independent cohorts are a handful.
  A filter, not a certificate.
- Contributions are level. Rising income weights later years more and would
  keep reserves relevant slightly longer; it doesn't change the sign.
- Taxes, employer-match timing, and account constraints aren't modeled. BIL
  yield is real total return, so idle cash wasn't strawmanned at 0%.
- The Mag-7 reserve layer was dropped, not failed: today's Mag-7 is a hindsight
  universe, and single names dip −20% far more often than VOO, so it needs its
  own suite with that caveat loud rather than a footnote here.
- Audit: A full-path and A 2020 5-year cohort recomputed by direct share sums,
  exact match to the simulator. 10 bps costs leave ranking unchanged.
