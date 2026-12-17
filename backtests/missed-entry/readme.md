# Missed entry — "don't chase, re-price on the next dip alert" fails

**Verdict: FAIL. The live advice was wrong.** If a fresh dip tranche wasn't
placed on day 1 and the price rallied +5% within five sessions, buying it
now at the rallied price beat waiting for a retest, waiting for the next dip
alert, half/half, and Weinstein confirmation on mean 252-day value — out of
sample, in widening credit, with unfilled episodes counted. The next-alert
version, which is what Muse actually said on Dec 17, 2026, was the worst
of the serious options in most cells.

![Chart](img/chart.webp)

## Headline numbers, mean $1 at 252d from decision day

Pool30 pooled −20/−25%, OOS widening, +5% rally (n=29, VOO 1.211):
buy now **1.490**, Weinstein 1.386, retest 63d then forced 1.385,
half/half 1.373, next dip alert 1.282, wait for retest 126d 1.256.
The retest came in only 45% of episodes; when it didn't, buying now would
have made 1.575 while cash sat in T-bills. All-history widening −20%
(n=60) says the same thing more quietly: now 1.385, next alert 1.180,
retest 1.299. At +10% rallies buying now still led OOS (1.584, n=8), and
in the flat case — two days late, price within ±2% — now made 1.349
OOS widening (n=32) against 1.172 for waiting. Being late is not a
reason to be later.

Two honest qualifications. First, waiting wins the *median* episode
slightly more than half the time, because a retest that fills is a cheaper
entry by construction; it loses the mean because the episodes it misses
are the big recoveries. Second, a short forced retest (63 days, then buy
regardless) is a reasonable regret compromise: it cost about 10pp of mean
value OOS widening and cut P(underwater 12m) from 7% to 3%. An open-ended
wait is not a compromise, it's the mistake.

The honest universe agrees: G2010 widening +5% (n=38), now 1.262,
retest 1.212, next alert 1.113. Only the hindsight MagW universe flipped
the ranking, where forced retests edged now by ~5pp — today's winners
retested and recovered, which is what hindsight means.

## Method and caveats

Setup is the first close at or below −20%/−25% versus the trailing 252-day
closing high, per episode. Decision day is the first session within five
where the close is at least +3/+5/+10% above setup, so nothing uses future
information; episodes that never rally that much aren't in the cell,
because the investor never faces the question. $1, idle cash in BIL,
5bps/buy, close-based fills, 252-day horizon from the decision day.
Next alert means a fresh −20% close after a recovery above −15%.
Credit is HYG/LQD 21-day change at setup, a labelled proxy.

Trials: 9 strategies × 2 tiers × 4 decision cells × 3 universes, credit
splits pre-declared because the live case is widening. OOS is 2022–2026,
one macro era, and rally episodes cluster in recoveries, so effective
sample is below entry count. NOW beta versus VOO 0.74 full / 1.36 OOS,
alpha +0.171/+0.125 per 252d (rf=0). Audit: one filled retest event
recomputed by direct arithmetic, exact.

## Rule that replaced the advice

A fired tranche that wasn't placed gets placed now, at the current price,
whatever the last few sessions did. Never advise "don't chase" or
"re-price on the next dip alert" for a proven dip trigger. If regret
matters more than mean value, the tested compromise is a 63-day limit at
the setup price with a forced buy at expiry, labelled insurance.
