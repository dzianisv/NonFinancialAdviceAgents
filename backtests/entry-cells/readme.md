# Entry cells — the non-dip limit, and the exact 50/50 tranches

Run Dec 17, 2026. Two live cells no suite had tested at their exact parameters.
(A) A Stage-2 name only 9.7% below its high, with an analyst entry 14.5% below
the current price — a level that would be about a −23% drawdown if it ever
traded. Starter-limits (H-050) tested limits below a fresh trigger and
missed-entry (H-091) tested waiting after one fired; neither priced a limit
when no trigger has fired yet, which is where "wait for the proven −20%
trigger" becomes a real alternative. (B) The two exact 50/50 cells in the live
buy plans, where tranche-rules (4ab811f) had tested only the generic
20-trading-day form. Everything is $1 per cohort, generic rules only, no
position sizes. This is a new suite rather than an extension of tranche-rules,
because part A has a different cohort definition (month-end decisions, not dip
episodes) and bolting it on would have muddied both.

## Verdict

**A. The analyst level is nothing beyond the −20% trigger. It's a strictly
worse version of it. FAIL (H-093).**

A fixed limit and a rolling trigger look like the same idea on a chart, and
they aren't. The trigger re-bases when the stock rises first, so a −20% close
off a new high can sit well above the old limit, and it also re-bases when the
old high rolls out of the 252-day window. The limit never moves. In the
30-name pool OOS (n=295 month-end cohorts), the −14.5% limit filled in 35% of
cohorts within a year and never filled in 193 of them, while the rolling −20%
trigger fired in 67%. The limit's fills are almost a subset of the trigger's:
101 of its 102 fills also fired the trigger, the trigger came first or on the
same day in 95% of those, and it came a median of only 3 trading days earlier
at an entry about 2% higher (0.865 vs 0.846 of the decision price). Meanwhile
97 cohorts fired the trigger and never came near the limit, and 26% of trigger
entries were above the decision price altogether — the stock rose, then fell
20% off the new high, and the rule bought a real dip that a fixed price written
months earlier couldn't see.

Priced out, waiting for the trigger beat waiting for the limit by +5.4pp of
mean 252-day value in the pool OOS (paired P≈1.00), +14.1pp in the
higher-volatility MagW universe, and +4.9pp in the honest G2010 universe. Even
a fixed price at the shallower −20% level beat the analyst-depth limit
(+2.2pp), and the rolling trigger beat that fixed price in turn (+3.2pp). The
ordering is monotone and it holds in every universe, in sample and out: the
deeper and more rigid the price you write down, the worse the waiting rule.

Waiting itself didn't beat buying now on pooled OOS mean, and the reason is
one year. The trigger beat buy-now in 2022, 2024 and 2025 and won 58% of
individual cohorts, then gave back 32pp in 2023 (buy-now 1.485, trigger
1.161, n=81), when names 10% below their highs simply went up. So the honest
label for the trigger here is insurance with much better terms than the limit,
not a return edge over owning the name. And buy-now's own headline needs the
hindsight warning: it made 1.268 mean in the pool but 1.180 in G2010, where
VOO (1.188) actually edged it. "Buy the shallow name now" isn't a proven
single-name edge either; it's the default you compare waiting against.

**B. Both exact 50/50 cells sit on the plateau. Neither is an edge, and the
date-only cell gives up a price leg that history pays for. INCONCLUSIVE,
H-037 updated.**

On fresh −20% episodes with credit widening, which is what both live plans
require at the start (pool OOS n=43 at 252d), every serious deployment rule
landed between 1.333 and 1.366 mean. The MSFT-shaped cell — 50% now, 50% at
the −25% level or 28 calendar days — made 1.349 mean / 1.302 median, against
lump 1.366/1.332, the 50/25/25 hybrid 1.335/1.326, and the generic 20-day
price-or-date 1.350/1.302. That last pair is the point of running the exact
cell: 28 calendar days is a median of 19 trading days, so the live cell and
the tranche-rules generic are the same rule in 63% of episodes and differ by
0.1pp of mean. The holiday-shortened live instance (18 trading days) changes
nothing.

The TSM-shaped cell — 50% now, 50% at 23 calendar days, date only — made
1.333/1.291, and adding the −25% price leg to it would have been worth +1.6pp
of mean in the pool OOS (paired P=0.989), +1.6pp full-period widening
(n=113), and +2.6pp in Mag-7 widening (n=10), at the same median intra-path
drawdown. On price history alone, date-only is weakly dominated. The catch is
that price history isn't the whole cell: the 23-day date was chosen to sit
after a monthly revenue print, and a price leg that fires first buys before
that information exists. That revenue check is **untestable** here — no defined
threshold for "OK", no free point-in-time consensus to judge a print against,
and one name — so this suite prices the date leg and says plainly that it can't
price the reason for the date. If the print is the point, the +1.6pp is the
measured cost of waiting for it. If it isn't, the price-or-date shape is free.

Ratio neighbours say the same thing from the other side. In widening credit,
more now was better in the pool OOS, monotonically: 25/75 < 50/50 < 75/25 <
lump on mean, median and worst decile alike, with 50/50 winning only on
intra-path drawdown (−16.3% median worst 126d vs lump's −18.0%) — and that's
a small win, because the second tranche arrives too fast to dodge much. The
hybrid is the rule that actually buys drawdown protection (−13.1%) at a
similar mean cost. But the ranking flips in Mag-7 widening and in sample,
where the MSFT cell beat lump, so "lump dominates" isn't a stable claim
either. 50/50 is a defensible middle of a flat plateau, sized by drawdown
preference. It was never going to be proven optimal, and now we know it isn't
a mistake.

Two legs no backtest can settle, stated so nobody cites this suite for them:
position size as a share of a portfolio is the owner's choice, not a market
hypothesis, and the revenue-print check above is judgment, not evidence.

## Method

$1 per cohort, idle cash in BIL, 5 bps per buy, 252d headline with 126d beside
it, fills on the first close through the level and bought at that close
(starter-limits convention; intraday touches don't count, which understates
fill rates a little). Credit is the HYG/LQD 21-day change, a labelled proxy.
IS is before 2022 with the 252-day purge, OOS is the headline, and bootstrap P
uses the paired mean difference, because unfilled cohorts cluster at BIL and a
median alone hides them. No parameter was chosen by looking at OOS — every
number comes from a live plan, a prior suite, or a round neighbour. Trials:
A 11 strategies × 3 universes × 2 bands = 66 cells, B 18 × 2 × 3 credit slices
= 108 cells; horizons and sub-periods are reported, not selected on.

Part A cohorts are month-end decision points from 2011 where the name is Stage
2 (above the 150-day mean, mean rising — Weinstein's 30-week line) and 5–15%
below its trailing 252-day closing high, with a tight 7.5–12.5% band around
the live −9.7% reported beside it. Month-ends rather than every day, so n
counts decisions instead of overlapping days. Universes are Pool30, MagW
(Mag-7 plus watchlist, hindsight and higher volatility, closest to the live
name), and G2010 honest. Strategies: buy now, VOO now, the exact −14.5% limit
resting a year, a −15% neighbour, 126-day expiry with and without a forced
buy, half now and half at the limit, the limit with cash parked in VOO instead
of BIL, the rolling −20% trigger, a fixed price at 80% of the decision-day
high, and the trigger followed by the hybrid instead of a lump.

Part B reuses tranche-rules episodes unchanged: fresh −20% closes from 2016,
re-arming above −10%, every later level against the episode's reference high.
Calendar triggers fire on the first trading day on or after the target date.
Comparators are lump, the hybrid, generic price-or-date and date-only at 20
trading days, price-only, and neighbours in date cap (14/42 calendar days,
14/35/49), price level (−22.5%/−27.5%) and ratio (75/25, 25/75). The stop-add
clause isn't re-run (H-038: dead letter on a −25%-or-date trigger, 1 of 96),
and requiring widening again before tranche 2 is H-039, still untested and not
part of these cells. Note also that the suite starts tranche 1 at the cross,
while a live plan written days later starts late; missed-entry priced that lag
separately and its answer was to place the tranche now.

## Results

### A. Pool30 OOS, n=295, mean $1 at 252d (unfilled counted)

| Rule | mean252 | med252 | p10 | P(underwater) | mean126 | fired |
|---|---|---|---|---|---|---|
| Buy now | **1.268** | 1.165 | 0.922 | 23% | 1.135 | — |
| Limit, cash in VOO | 1.228 | 1.203 | 1.014 | 8% | 1.104 | 35% |
| Half now, half limit | 1.206 | 1.145 | 0.993 | 11% | 1.103 | 35% |
| **Rolling −20% trigger** | 1.198 | 1.094 | 1.021 | 8% | 1.080 | **67%** |
| Limit, forced at 126d | 1.191 | 1.121 | 0.909 | 23% | 1.070 | 28%+forced |
| VOO now | 1.187 | 1.185 | 1.087 | 6% | 1.078 | — |
| Trigger, then hybrid | 1.181 | 1.087 | 1.021 | 8% | 1.073 | 67% |
| Fixed price at −20% | 1.166 | 1.053 | 1.032 | 6% | 1.078 | 43% |
| **Fixed limit −14.5%** | 1.145 | 1.051 | 1.036 | 5% | 1.070 | **35%** |
| Limit −15% / 126d expiry | 1.140 / 1.122 | 1.051 / 1.050 | 1.036 | 5% | 1.070 | 35% / 28% |

The limit's pretty worst decile and 5% underwater rate are mostly an artefact
of not owning anything: two thirds of its cohorts sat in T-bills earning about
5% OOS, and in sample, when T-bills paid nothing, the same rule shows 47%
underwater. Cash looks safe exactly when cash pays.

The adverse selection is the same as starter-limits found, now without a dip
to start from. When the limit filled, buying now would have made 1.112 mean;
when it didn't, buying now made 1.350. The limit only buys the names that kept
falling. The trigger has the same disease in milder form (1.224 when it fired,
1.357 when it never did), which is why waiting can't win on mean in a bull
year no matter how you write the rule.

Tight band (7.5–12.5% below the high, n=132, median drawdown −9.4%, limit at a
median −22.6% of the reference high — the live shape almost exactly): buy-now
1.295, trigger 1.211, fixed −20% 1.202, limit 1.168. The limit filled 39%
(81 of 132 never), the trigger fired 70%, and every single limit fill was also
a trigger fire. MagW OOS (n=138) fills more often, as volatility promises —
48% limit, 88% trigger — and the gap widens anyway: buy-now 1.520, trigger
1.386, limit 1.245. G2010 OOS (n=253): VOO 1.188, buy-now 1.180, trigger 1.139,
limit 1.089. In sample the pool says it louder (n=622: buy-now 1.264, trigger
1.113, limit 1.072, limit fill rate 24%), so this isn't an OOS quirk.

Parking in VOO instead of T-bills recovered most of the limit's drag in the
pool (+8.3pp over the cash limit, and +4.0pp over VOO alone), and I'd warn
against reading much into that second number: switching from VOO into a fallen
name pays when the universe is today's winners and doesn't in G2010 (−1.0pp
versus VOO alone). What's robust is only the boring half — if you're going to
wait, waiting in the index beats waiting in cash. Parking in VOO until the
*trigger*, rather than the limit, is the cell this suite didn't run, and it's
the obvious next one.

By year, pool OOS mean 252d:

| Year | n | buy now | trigger | limit | limit filled | trigger fired |
|---|---|---|---|---|---|---|
| 2022 | 49 | 1.052 | **1.104** | 1.081 | 45% | 65% |
| 2023 | 81 | **1.485** | 1.161 | 1.091 | 12% | 40% |
| 2024 | 103 | 1.281 | **1.307** | 1.236 | 40% | 83% |
| 2025 | 62 | 1.132 | **1.142** | 1.114 | 47% | 79% |

The limit never won a year. Random-day entry into the same pool made 1.261 mean
OOS, so a shallow Stage-2 name wasn't a special setup to begin with.

### B. Fresh −20%, credit widening, Pool30 OOS n=43 (44 episodes, 1 without 252d)

| Rule | mean252 | med252 | p10 | underwater | med126 | maxDD126 | full by |
|---|---|---|---|---|---|---|---|
| Lump | **1.366** | **1.332** | 0.977 | 12% | 1.246 | −18.0% | 0d |
| MSFT 75/25 neighbour | 1.357 | 1.322 | 0.987 | 12% | 1.243 | −16.6% | 19d |
| Generic −25% or 20td | 1.350 | 1.302 | 0.965 | 16% | 1.244 | −16.3% | 20d |
| **MSFT exact: −25% or 28 cal days** | 1.349 | 1.302 | 0.965 | 16% | 1.242 | −16.3% | 19d (19/44 price) |
| Hybrid 50/25/25 | 1.335 | 1.326 | 0.941 | 16% | 1.225 | **−13.1%** | 63d |
| **TSM exact: 23 cal days, date only** | 1.333 | 1.291 | 0.961 | 14% | 1.244 | −16.3% | 16d |
| Price only (−25%) | 1.294 | 1.244 | **1.005** | 12% | 1.168 | −11.2% | never in 19/44 |
| VOO same windows | 1.216 | 1.191 | — | — | — | — | — |

Neighbours don't move it, which is what a plateau looks like: date caps of 14
and 42 calendar days made 1.350 and 1.343, price levels of −22.5% and −27.5%
made 1.361 and 1.343 (shallower is faster, and faster was better in widening
credit), and the TSM date at 14/35/49 days made 1.338/1.347/1.331. Nothing
here is a peak you'd have to defend, and nothing is an improvement you'd
rewrite a plan for, except the price leg.

Mag-7 widening OOS has only 10 episodes with a full year, so it's descriptive:
MSFT exact 1.346 mean / 1.258 median, hybrid 1.330/1.260, lump 1.334/1.233, TSM
exact 1.320/1.216. Full-period widening in the pool (n=113) puts lump and the
MSFT cell within 0.2pp of each other (1.407 vs 1.405) and the TSM cell 1.7pp
behind lump, and in sample the MSFT cell led lump outright. Narrowing credit
(pool OOS n=41) compresses everything to 1.094–1.111, with price-only posting
the best median, exactly as drop-deployment said: calm-credit dips keep
falling, so patience stops costing anything. By year the widening episodes are
10/3/8/22 across 2022–2025, so half the OOS sample is one 2025 selloff and its
recovery; treat the effective sample as a handful of episodes, not 43.

Beta and alpha versus VOO on 252-day cohort returns (rf=0) are in
`results.json` and annotated on the chart. Part A's waiting rules show
near-zero or negative beta (limit −0.136, trigger −0.027 OOS), which doesn't
mean they're hedges — exposure switches on only after a fall, so a regression
of terminal value on the index isn't measuring portfolio beta. Part B is the
usual story: lump beta 1.035, MSFT cell 0.681, TSM cell 0.827, hybrid 0.657,
all with large positive alpha because a widening-credit dip cohort isn't a
random year.

Audit: closed-form recomputation from raw prices matched the daily-loop
simulator on the part A limit event checked (NVDA 2024-09-30, 1.877626 both
paths) and on the whole part B headline cell (MSFT exact, pool widening OOS,
median 1.302 and mean 1.349 both paths).

## What this means live

Don't write the fixed price down. If the name isn't in a dip and you want it,
the choices history supports are owning some of it now, or setting the rolling
−20% alert and accepting that it never fires about a third of the time and
costs real money in a bull year. A limit 14.5% below the market does the second
thing badly: it misses every dip that starts from a higher high, which turned
out to be most of the dips. If cash is going to wait, it should wait in the
index rather than in T-bills, though the switch-into-the-dip leg hasn't earned
a claim in the honest universe.

For the tranches, keep the MSFT shape and stop worrying about its exact
parameters — 28 calendar days, 20 trading days and 42 calendar days are the
same decision. Decide the TSM cell on what the date is for. If the revenue
print genuinely gates the second half, date-only is the right shape and it
costs about 1.6pp of mean against price-or-date; if the print is a sanity
check you'd wave through anyway, add the −25% leg and take the money. Either
way, don't expect 50/50 to protect the path much. If drawdown is the thing
you're buying, the hybrid is the rule that sells it.

## Caveats / OOS limits

OOS is a filter, not a certificate: one macro era, clustered cohorts (part A's
295 pool cohorts come from 45 month-ends, up to 16 names in one month; part B's
44 widening episodes come from 29 dates and half of them from 2025),
overlapping 252-day windows that make every bootstrap P optimistic, one split
equal to one draw, and 174 cells tried across both parts. Pool30 and MagW are
hindsight universes, which flatters buy-now most of all — G2010 is the check,
and it agrees on the limit while shrinking buy-now to roughly VOO. Close-based
fills understate limit fill rates slightly, though a real limit also fills at
the limit price rather than at a close through it, so the two errors partly
offset. Taxes, spreads beyond 5 bps, and the possibility of revising a limit
as the stock rises are all outside the model; that last one is worth naming,
because a limit you keep re-basing by hand is just the trigger with extra
steps.
