# Underwater-first deployment: don't catch the knife

Run 2026-12-17. Den's actual problem: lump sum works on a long
horizon, but "i don't want to invest 500k now and be under the water
1 year... find the way to not catch the failing knife and not be under
the water a lot for a long year+." So the objective here isn't median
wealth. It's probability and duration of being underwater, with the
36-month median shown only as the price of protection. Normalized:
initial cash = 1 unit, contributions = 0.5 unit/yr where included.

**Answer: yes, one rule actually does it, and it isn't a ladder.
Wait in T-bills until the index is back above a rising 30-week moving
average (Weinstein stage confirmation), then deploy all at once.**
In today-like starts that cut P(underwater at 12m) from 29% to 2%
(long history, n=100) and from 19% to 2% (daily SPY + credit
widening, n=47), for a median 36m cost of about 2pp long / 10pp
modern. Everything that starts buying immediately — split12,
ladders, 50/50 — only dilutes the knife. It doesn't avoid it.

## Method

Two windows, never mixed in one ranking. LONG: Shiller monthly S&P
total return + TB3 cash, monthly starts 1950-2023 (888 with full 36m;
monthly-average prices smooth signals, stated). MODERN: SPY daily
1993-2026 + HYG/LQD + VIX + Mag-7, weekly starts for conditional sets.
Today-like = -8..-15% from the 12m/252d high; the modern version also
requires credit widening (HYG/LQD 21d < 0), which has no long-history
series. Signals use the prior completed bar, execution at the current
bar, 5bps costs, idle cash earns T-bills. Benchmarks: lump =
buy-and-hold = S&P 500 itself; all starts = random-start distribution;
T-bill cash = the only true not-underwater benchmark, inflation
caveat attached. Trials: 19 long / 22 modern round-parameter variants,
nothing fit, correlated; the median non-cash variant had P(underwater
12m) = 24% in long today-like starts, which is the field the winner
must be read against. Starts overlap and cluster (modern n=47 is about
eight episodes), so counts overstate independent evidence. Books:
Weinstein, *Secrets for Profiting in Bull and Bear Markets* (1988),
30-week MA stages; Faber, GTAA (2007), 10-month trend; Maggiulli,
*Just Keep Buying*, lump/DCA baseline.

Rules: lump, split3/6/12, front-load 50+16.7x3, 70/30 and 50/50
annually rebalanced, price ladder (20% each at -10/-15/-20/-25/-30%
from the start peak, forced at 12 or 24m), half now + ladder,
confirmation entries (50d, 200d/10m, Weinstein, +10% rebound from
trough, credit stops widening), Weinstein with no forced entry,
trend-switch (Faber in/out), half now + half on Weinstein, valuation
hold (CAPE>25 and above -20%), cash. Modern adds synthetic
Black-Scholes 1y 95% put and 95/110 collar (MODEL, not market: VIX is
30d IV applied to 1y, no skew or spread) and a dip-names sleeve
(equal-weight Mag-7 names at -20%+, else SPY; hindsight universe,
loud). Cash-secured put ladder dropped: no free historical chains.

## Today-like starts, long history (n=100, 1953-2023)

| Rule | P uw 6/12/24m | Months uw med/p90 | MaxDD med/p10 | Worst yr1 p10 | Med 36m | p10 36m |
|---|---|---|---|---|---|---|
| Lump | 35/29/15% | 2 / 28 | -11/-36% | 0.747 | 1.485 | 1.048 |
| Split12 | 25/22/6% | 1 / 16 | -10/-26% | 0.863 | 1.430 | 1.157 |
| 50/50 rebal | 31/24/8% | 0 / 22 | -5/-16% | 0.888 | 1.293 | 1.086 |
| Ladder12 | 21/18/6% | 1 / 15 | -10/-26% | 0.872 | 1.394 | 1.094 |
| Half + ladder | 32/24/11% | 2 / 22 | -11/-30% | 0.814 | 1.434 | 1.161 |
| Confirm 200d/10m | 13/12/8% | 0 / 18 | -10/-24% | 0.919 | 1.481 | 1.129 |
| **Confirm Weinstein** | **5/2/1%** | **0 / 2** | **-8/-14%** | **0.993** | **1.464** | **1.271** |
| Trend-switch | 13/7/0% | 0 / 7 | -8/-11% | 0.975 | 1.362 | 1.230 |
| Half + Weinstein | 32/26/5% | 2 / 18 | -10/-19% | 0.888 | 1.447 | 1.202 |
| Valuation hold | 29/25/15% | 2 / 28 | -10/-36% | 0.758 | 1.446 | 1.048 |
| Cash (T-bill) | 0/0/0% | 0 / 0 | 0% | 1.000 | 1.149 | 1.012 |

Median wait for the Weinstein signal was 5 months, p90 17, and only
3% of starts hit the 24m forced entry — removing the force entirely
changed nothing (1.464 vs 1.464), so the result isn't a lucky forced
date. The mechanism is mundane: at -8..-15% you're either in a
correction that heals in months, where waiting costs a few points, or
at the start of 1973/2000/2008, where waiting is the whole game. A
rising 30-week average is slow enough that bear-market rallies don't
trigger it. Faster confirmations fail exactly there, which daily data
shows clearly below.

## Today-like starts, daily SPY + credit widening (n=47, 2007-2023)

| Rule | P uw 6/12/24m | Months uw med/p90 | MaxDD p10 | Worst yr1 p10 | Med 36m |
|---|---|---|---|---|---|
| Lump | 21/19/19% | 1.2 / 31.7 | -52% | 0.559 | 1.665 |
| Split12 | 17/28/11% | 2.0 / 21.5 | -41% | 0.680 | 1.516 |
| 50/50 | 21/19/17% | 1.0 / 27.6 | -28% | 0.785 | 1.325 |
| Confirm 200d | 23/19/17% | 1.7 / 32.2 | -52% | 0.549 | 1.604 |
| Confirm +10% rebound | 28/23/17% | 0.6 / 32.0 | -52% | 0.542 | 1.530 |
| Confirm credit | 21/19/19% | 1.0 / 31.9 | -52% | 0.564 | 1.602 |
| **Confirm Weinstein** | **6/2/0%** | **0.8 / 2.0** | **-34%** | **0.919** | **1.563** |
| Trend-switch | 15/11/4% | 1.0 / 12.2 | -20% | 0.920 | 1.470 |
| Put95 (model) | 32/26/0% | 4.3 / 16.7 | -47% | 0.523 | 1.541 |
| Collar (model) | 23/19/2% | 2.5 / 11.9 | -47% | 0.559 | 1.536 |
| Dip names | 28/23/6% | 1.1 / 17.1 | -59% | 0.476 | 2.353 |

Daily data kills the monthly-average illusions. Reclaiming the 200d,
a +10% rebound, and credit turning positive all fire on bear rallies
(May 2008 and friends) and end up no better than lump on underwater
time. The put doesn't stop you being underwater either — it pays at
expiry, so you still watch -40% on the screen, and the premium raises
P(underwater) in calm cases. Dip names have the worst underwater
profile of anything tested despite the hindsight-flattered median;
single names are where knives live. Note Weinstein's modern max
drawdown is still -19% median: after entry it holds through later
bears from a higher peak. It protects the entry, not the decade.
Trend-switch is the version that also exits, at a real return cost.

## Episodes (long, first month at -8% or deeper)

- **2008-02 (-11%, CAPE 24):** lump 0.610 at 12m, 33 months underwater.
  Split12 0.724/19m. Weinstein still in T-bills at 12m (1.012), entered
  after the turn, 1.474 at 36m vs lump 1.046.
- **2000/2001-01 (-10%, CAPE 37):** lump underwater all 37 months,
  0.691 at 24m. Weinstein 2 months underwater, 1.351 at 36m. Valuation
  hold deployed at -20% and caught the rest of the bear (28m uw).
- **1973-06:** lump 28m underwater; Weinstein 0m, 1.458 at 36m.
- **2020-04 (the cost):** lump 1.563 at 36m, Weinstein 1.266. In a
  V-shape you give back roughly 30pp for insurance you didn't need.
- **2022-06:** lump 1.616, Weinstein 1.561, 0 vs 3 months underwater.

Today is also expensive, which matters: in today-like starts with
CAPE>25 (n=20), lump was underwater at 12m in 50% of starts with p90
37 months underwater; Weinstein 0% at 12m, median 36m 1.348 vs lump
1.147. Small clustered n, direction only. Conversely, near highs
(n=631) confirmation does nothing — the signal is already on, so it
just lumps. This is a drawdown-conditional rule, not a general timer,
and unconditional trend-switch cost about 9pp of median 36m.

## Contributions don't rescue the sleeve

Adding 0.5 unit/yr straight into equity and measuring value against
money-in barely moved P(underwater 12m): lump 27% vs 29% alone, p90
months underwater 22 vs 28. New money buys the dip, but the initial
pile is still the pile. Reporting only the combined portfolio would
flatter every rule, so the tables above are the sleeve alone.

## Verdict

Protection that works is binary and patient: stay in T-bills until the
trend is actually restored, then go in fully. Half-measures keep most
of the underwater probability (half+Weinstein: 26% at 12m) because
half a knife is still a knife. The honest price is the V-shape case
and a median wait of 5 months, sometimes 17+. If the requirement is
literally never underwater, only T-bills deliver that, and inflation
is the fee. Beta (12m cohort returns vs lump, long today-like): lump
1.01, split12 0.50, 50/50 0.52, Weinstein 0.32, trend-switch 0.38,
cash 0.02 — low beta here is time in cash, not a different asset.

Audit: lump 2008-02 12m recomputed directly from raw Shiller price +
dividends = 0.610, matching the suite. Caveats: Shiller
monthly-average prices (daily modern leg is the check, and it agrees
on Weinstein while rejecting faster signals); clustered overlapping
starts; one-way entry rules don't exit; Mag-7 hindsight; synthetic
options; taxes ignored (trend-switch turnover would hurt in taxable).
