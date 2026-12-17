# Tranche rules — stop-add at −35%/−40%, and the second-tranche trigger

Run Dec 17, 2026. Two rules from live 50/50 buy plans written Dec 16 that no
suite had tested directly: (1) don't add tranche 2 if the dip passes −35%
(or −40%) from the 252d high; (2) tranche 2 fires on price (−25% level) OR
date (~4 weeks), whichever comes first. Everything below is $1 per episode,
generic rules only — no position sizes.

## Verdict

**1. The stop-add as written is a dead letter, and the unconditional version
FAILS. Credit regime decides everything.**

- Bolted onto the price-or-date trigger, the stop almost never binds, because
  tranche 2 fires at −25% long before −35% is reachable. It fired in **1 of 96**
  OOS 30-name episodes (META 2022-01-21, which gapped through both levels on the
  same day) and the −40% version never fired at all. A plan that says "add at
  −25% or in 4 weeks, but not if it's past −35%" contains a clause that does
  nothing except in a gap-through.
- Where a stop can actually bind — on a date-triggered add, with the dip past
  −35% inside 20 days — the OOS record looks good and the full record reverses
  it. OOS it fired 5 times in the 30-name pool and saved money in 4 (median
  +$0.123 per $1 at 252d vs always-adding). Over the full period it fired 22
  times, saved money in only 23% of them, and the median cost was **−$0.231**
  per $1. The OOS sample is 2022 and 2025 slides; the full sample adds the
  crashes, and in crashes the stopped names are the ones that recover hardest.
- The split that explains both halves is credit at the crossing. $1 added at a
  −35% crossing while credit was **widening** (30-name pool, n=25) was worth
  $1.838 a year later and beat BIL in 100% of episodes. The same $1 added while
  credit was **narrowing** (n=10) was worth $0.808 and beat BIL once in ten.
  −40% reads the same way ($1.822, 100% vs $0.865, 17%). That's the
  dip-regime-gates result again, at greater depth: fear marks capitulation,
  calm credit marks a name sliding on its own problems.
- So a stop-add earns its keep only in narrowing credit, and even there the
  evidence is 5 stopped episodes and 10 deep crossings — INCONCLUSIVE by house
  rules (n < 20), a promising conditional rather than a proven rule. In widening
  credit the stop is the wrong sign: the ladder-into-deep reserve, not the stop,
  is what the history rewards (stopped widening episodes: stop $1.233, always-add
  $1.465, deep ladder $1.605 at 252d, n=17). Anyone running a widening-regime plan
  with a −35% stop-add clause is insuring against the scenario that historically
  paid best.

**2. Price-or-date is a sound compromise, not a return edge. INCONCLUSIVE as an
improvement; the date cap is the part that matters.**

- Price-only is the rule the date cap protects against. In the 30-name pool it
  never deployed the second half in 36% of OOS episodes (43% in widening credit,
  where bounces come fast), and its widening median trails price-or-date badly
  ($1.244 vs $1.302 at 252d). In narrowing credit the ranking flips — price-only
  has the best median there ($1.118 pool, tied best Mag-7) because waiting for a
  cheaper level usually gets one.
- Price-or-date vs date-only is a wash on median (identical $1.184 pool, $1.131
  vs $1.130 Mag-7) with a small mean edge to price-or-date in both universes.
  The price leg mostly changes *when* you finish, not what you make: Mag-7
  episodes finish in a median 12 days instead of 20.
- The 50/25/25 hybrid still posts the best Mag-7 OOS median ($1.152) and a
  better pool median than 50/50 ($1.195 vs $1.184), at a slightly lower mean.
  Lump sum beats every split in the 30-name pool OOS ($1.229 median) and loses
  to all of them in Mag-7 ($1.110) — the splits buy worst-decile protection
  (pool p10 $0.698 lump → $0.742 deep ladder, $0.762 date+stop) rather than
  median return, which matches drop-deployment.

## Method

Definitions come from drop-deployment, dip-regime-gates and deep-dip unchanged.
An event is the first close at or below −20% against the trailing 252d closing
high, per episode, re-arming only after a recovery above −10%. Every later level
is measured against that same reference high, the way a live plan would measure
it. Credit is the HYG/LQD adjusted-close ratio, 21d change below zero counting
as widening — a proxy for spread direction, labeled as one.

Two universes, because Mag-7 alone doesn't produce enough deep episodes to judge
a stop: Mag-7 (31 OOS events, 24 with a full 252d) and the 30-name pool from
deep-dip (96 OOS, 84 with 252d). Idle cash earns BIL, each buy costs 5 bps,
horizons run 126/252d from the event. IS is events before 2022 with the purge
(252d windows crossing the split dropped); OOS is the headline. Trials N=52
primary cells (13 strategies × 2 universes × 2 horizons), plus credit splits and
the conditional deep cohort as exploratory work. Benchmarks: lump (buy-and-hold
from the event), same-asset random-day lump (252d median $1.170 pool OOS, $1.254
Mag-7 OOS — random days include bull-market days, so this benchmarks entry
timing, not deployment), and VOO over the same windows.

Strategies, all starting from 50% at the event unless noted: **LUMP** 100% at
event; **LIVE** 50% at first close ≤−25% or +20td, whichever first; **PRICE**
50% only at ≤−25%, otherwise BIL to the horizon; **DATE** 50% at +20td always;
**HYBRID** drop-deployment D (25% at −25% or +21d, 25% at −30% or +63d);
**DEEP** ladder-into-deep (25% at −25% or +20d, 25% reserved for −35% within
126d, else forced at +126d); **LIVE_S35/S40** and **DATE_S35/S40** withhold
tranche 2 for good if the dip has passed the stop level at or before the day the
add would fire, stop checked before the buy; neighbors LIVE10, LIVE40 (date cap
10/40td) and LIVE_P27 (price level −27.5%).

Verdicts here are relative within event, since the house PASS rule against
random-day entry belongs to the entry rule that earlier dip suites already
judged. Paired bootstrap P uses the mean difference, not the median: nested
rules are identical in most episodes, so a median difference of zero is true by
construction and tells you nothing.

## Results

### 30-name pool OOS (96 events, 84 at 252d), $1 deployed

| Rule | med126 | p10 126 | med252 | p10 252 | mean252 | maxDD126 | full by | never |
|---|---|---|---|---|---|---|---|---|
| LUMP | 1.147 | 0.837 | **1.229** | 0.698 | 1.241 | −19.5% | 0d | — |
| LIVE price-or-date | 1.113 | 0.842 | 1.184 | 0.714 | 1.225 | −19.1% | 20d (38% price) | 0% |
| PRICE only | 1.090 | 0.857 | 1.173 | 0.722 | 1.198 | **−12.3%** | 15d | **36%** |
| DATE only | 1.096 | 0.842 | 1.184 | 0.715 | 1.222 | −18.9% | 20d | 0% |
| HYBRID 50/25/25 | 1.109 | 0.860 | 1.195 | 0.719 | 1.218 | −17.2% | 63d | 0% |
| DEEP ladder | 1.097 | **0.894** | 1.185 | 0.742 | 1.208 | −14.9% | 126d (23% hit) | 0% |
| LIVE_S35 | 1.113 | 0.842 | 1.184 | 0.740 | 1.228 | −19.1% | 20d | 1% |
| DATE_S35 | 1.096 | 0.854 | 1.184 | **0.762** | 1.228 | −18.6% | 20d | 5% |
| DATE_S40 | 1.096 | 0.842 | 1.184 | 0.755 | 1.225 | −18.6% | 20d | 4% |

By credit regime, median $1 at 252d (126d in `results.json`):

| Subset | n252 | LUMP | LIVE | PRICE | DATE | HYBRID | DEEP | DATE_S35 |
|---|---|---|---|---|---|---|---|---|
| pool widening | 43 | **1.332** | 1.302 | 1.244 | 1.293 | 1.326 | 1.278 | 1.293 |
| pool widening p10 | | 0.977 | 0.965 | 1.005 | 0.958 | 0.942 | 0.935 | 0.958 |
| pool narrowing | 41 | 1.093 | 1.086 | **1.118** | 1.086 | 1.086 | 1.111 | 1.086 |
| pool narrowing p10 | | 0.675 | 0.700 | 0.700 | 0.703 | 0.715 | 0.724 | **0.744** |
| Mag-7 widening | 10 | 1.233 | 1.270 | **1.282** | 1.243 | 1.260 | 1.217 | 1.243 |
| Mag-7 narrowing | 14 | 0.847 | 0.877 | 0.877 | 0.882 | 0.887 | **0.915** | 0.891 |
| Mag-7 narrowing p10 | | 0.502 | 0.557 | 0.557 | 0.598 | 0.562 | 0.562 | **0.668** |

Mag-7 OOS pooled (24 at 252d): HYBRID 1.152, PRICE 1.149, LIVE 1.131, DATE 1.130,
DEEP 1.121, LUMP 1.110; worst decile runs the other way, DATE_S35 0.715 against
LUMP 0.600. Neighbors don't move the story: a 10-day cap is worse in Mag-7
(1.082, it buys before the level arrives), a 40-day cap matches price-only's
Mag-7 median (1.149) while still finishing, and a −27.5% level sits between.
The 20-day cap isn't a peak — it's the middle of a plateau that tilts toward
patience in Mag-7 and toward speed in the pool.

### How often a stop can even fire

| Universe OOS | −25% by 20d | −35% by 20d | −35% by 63d | −35% by 252d | −40% by 20d | median day to −35% |
|---|---|---|---|---|---|---|
| Mag-7 (31) | 64.5% | 9.7% | 32.3% | 48.4% | 6.5% | 35d |
| 30-name (96) | 38.5% | 5.2% | 12.5% | 29.2% | 4.2% | 71d |

Half of Mag-7 −20% episodes eventually see −35%, but only a tenth get there
inside the 4-week tranche window. A stop-add on tranche 2 is therefore not a
guard against deep episodes in general — the deep part usually happens after
you're fully deployed. What it guards, when it guards anything, is the fast
collapse.

### The stopped episodes, and what happened next

Same events, $1, median at 252d:

| Subset | n | stop-add | always-add | deep ladder | lump | stop saved | median diff |
|---|---|---|---|---|---|---|---|
| pool −35% OOS | 5 | 0.792 | 0.669 | 0.637 | 0.569 | 80% | +0.123 |
| pool −35% full | 22 | 1.172 | 1.400 | **1.458** | 1.344 | 23% | **−0.231** |
| pool −35% widening | 17 | 1.233 | 1.465 | **1.605** | — | 12% | −0.275 |
| pool −35% narrowing | 5 | **0.872** | 0.853 | 0.776 | — | 60% | +0.019 |
| pool −40% full | 12 | 1.080 | 1.359 | 1.285 | 1.159 | 25% | −0.270 |

The OOS five are META, AMZN and NFLX in 2022, UNH and ORCL in 2025 — names that
kept falling for a year. The full-period list adds March 2020, where stopping
meant sitting in BIL through a doubling. Neither half is a fluke of one name;
they're different regimes, and the regime was observable at the time.

### Conditional: $1 at the deep crossing itself

Crossings within 63d of the −20% event, 30-name pool. "Ladder" splits that $1,
half at the crossing and half at 10pp deeper within 126d (else +63d).

| Cohort | n252 | add med126 | add med252 | p10 252 | ladder 252 | BIL | add beat BIL | fell 20%+ more |
|---|---|---|---|---|---|---|---|---|
| −35% OOS | 11 | 0.897 | 0.951 | 0.782 | 0.971 | 1.040 | 46% | 64% |
| −35% full | 35 | 1.173 | 1.697 | 0.796 | 1.504 | 1.015 | 74% | 40% |
| −35% widening at crossing | 25 | 1.371 | **1.838** | 1.149 | 1.652 | 1.000 | **100%** | — |
| −35% narrowing at crossing | 10 | 0.807 | **0.808** | 0.544 | 0.868 | 1.021 | **10%** | — |
| −40% widening | 12 | 1.239 | 1.822 | 1.362 | 1.771 | 1.000 | 100% | — |
| −40% narrowing | 6 | 0.895 | 0.865 | 0.694 | 0.943 | 1.026 | 17% | — |

Even where adding wins, it doesn't win smoothly: the median −35% crossing in
OOS fell another 29.7% before it was done, and only 46% were back at the event
price within a year. Laddering the reserved money raises the worst decile in
every cohort and gives up median in the widening ones — the usual trade, and the
right one for a drawdown-averse buyer in narrowing credit.

### Time to full deployment (OOS, median; mean in brackets)

| Rule | Mag-7 | 30-name | never full |
|---|---|---|---|
| LIVE price-or-date | 12d [12.0] | 20d [15.5] | 0% / 0% |
| PRICE only | 10d [16.7] | 15d [31.7] | 16% / 36% |
| DATE only | 20d | 20d | 0% |
| HYBRID 50/25/25 | 47d [39.3] | 63d [52.7] | 0% |
| DEEP ladder | 126d [91.4] | 126d [109.2] | 0% (forced) |

Price triggered the live rule in 65% of Mag-7 episodes but only 38% of pool
episodes. For a volatile name the date cap is mostly a backstop; for a typical
large-cap it's the rule.

### Beta/alpha vs VOO (event 252d returns, rf=0)

| Rule | pool beta full/OOS | pool alpha full/OOS | Mag-7 beta full/OOS | Mag-7 alpha full/OOS |
|---|---|---|---|---|
| LUMP | 0.998 / 1.211 | +0.099 / +0.043 | 2.435 / 2.277 | −0.035 / −0.135 |
| LIVE | 0.975 / 1.086 | +0.097 / +0.048 | 2.314 / 2.154 | −0.012 / −0.107 |
| HYBRID | 0.934 / 1.014 | +0.094 / +0.052 | 2.201 / 2.132 | −0.006 / −0.105 |
| DEEP | 0.864 / 0.908 | +0.094 / +0.059 | 2.064 / 1.957 | +0.002 / −0.096 |
| DATE_S35 | 0.708 / 1.005 | +0.114 / +0.063 | 1.911 / 1.876 | −0.003 / −0.068 |

Every split cuts beta; none of them manufactures alpha. Deployment choice is
risk shaping, which is what drop-deployment found too.

Sub-periods don't carry a single winner. In the pool, lump leads 2023/2024/2025
and the splits lead 2022 (price-only $1.151 vs lump $1.132); in Mag-7 the splits
lead 2022/2023/2025 and lump nearly catches up in the 2024 bounce. 2026 events
have no 252d outcome yet. Sensitivities hold the ranking: 10 bps costs and
next-close execution both leave pool OOS medians within $0.01 of the table.

Audit: a closed-form recomputation from raw prices matched the daily-loop
simulator on all four headline cells checked (pool LIVE 1.1838, pool DATE_S35
1.1838, Mag-7 HYBRID 1.1516, Mag-7 PRICE 1.1493).

## What this means for a live 50/50 plan

Keep the date cap — it's the clause that guarantees you actually own the position
you decided to own, and price-only's 36–43% never-deploy rate in a bounce is the
expensive failure mode. Treat the stop-add as a regime clause rather than a price
clause: in widening credit it has the wrong sign and a deep reserve fits the
history better, while in narrowing credit a stop (or at least a ladder instead
of a lump add) is the defensible choice, on thin evidence. And if the plan's real
intent is "don't throw the second half into a name that's collapsing," the
trigger has to be rewritten to say so, because −25%-or-date with a −35% stop
buys the collapse at −25% on the way down.

## Caveats / OOS limits

OOS is a filter, not a certificate: one macro era (post-COVID, high rates, AI
boom, no 2008-type crisis), events clustered in 2022 and 2025 so the effective
independent sample sits far below 84, overlapping 252d windows that make every
bootstrap P optimistic, one split equal to one draw, and N=52 cells tried. The
credit split of the deep cohort is the sharpest result here and also the most
clustered: the 25 widening −35% crossings are four crashes (2016, 2018, March
2020, 2025), with 2020 supplying 14 of them, so "100% beat BIL" is closer to
four-for-four than twenty-five-for-twenty-five. The narrowing side is 10 episodes
across 2017–2025. Both universes are hindsight-selected — today's large caps and
today's winners — which flatters every "add more" rule, since the names that
never came back aren't in the pool. Same-close execution follows prior suites'
convention, with next-close tested as a sensitivity. Taxes ignored.
