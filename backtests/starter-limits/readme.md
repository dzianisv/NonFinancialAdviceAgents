# Starter limits — waiting for a cheaper price mostly means not owning it

**Verdict: FAIL as a return rule at the depths that matter (-15/-20%).** A limit
15% below a fresh -20% dip filled in only 33% of OOS episodes (Pool30), and a
-20% limit in 20%. Counting unfilled episodes — the honest number — every limit
lost to buying the tranche now in every universe, tier and period. In widening
credit the loss was worst, because that's exactly when dips bounce hardest.

![Chart](img/chart.webp)

## Method

Setups: first close <= -20% / -25% vs trailing 252d closing high, per episode
(re-arm above tier+10pp), the Suite 1 / tranche-rules definitions. $1 tranche,
idle cash in BIL, 5bps/buy, 252d horizon from setup. A limit fills on the first
**close** at or below it, bought at that close — intraday touches don't count,
which understates fill rates slightly. Universes: Pool30 (Suite 1), G2010
2010-vintage giants (honest), MagW = Mag-7+watchlist (hindsight, labelled).
IS <2022 purged, OOS >=2022 headline. Trials: 27 strategies x 2 tiers x 3
universes; credit and Stage-4 splits exploratory. Per-name claims aren't
possible — AVGO itself has 5 OOS -20% episodes and 3 at -25%.

## Results, mean $1 at 252d (medians in results.json; unfilled cluster at BIL)

Pool30 -20% OOS (n=84, VOO 1.164): NOW **1.241**, limit -5%/63d 1.123,
-10%/126d 1.119, -15%/126d 1.101, -15% forced at expiry 1.165, -20%/126d 1.048,
half-now/half-limit 1.171, Weinstein confirmation 1.170. Fill rates 45/44/33/20%.

The seductive number is conditional on fill: filled -15% limits ended at 1.182
median. The honest pair is that when the limit *didn't* fill, buying now would
have made 1.274 median — you kept 1.040 in T-bills and missed a 27% bounce.
Limits select for names that keep falling; that's adverse selection, not a bargain.

**Regime decides the size of the mistake.** Widening OOS (n=43): NOW 1.366 vs
-15% limit 1.140, fill rate 30%, and NOW was underwater at 12m only 12% of the
time. Narrowing OOS (n=41): NOW 1.111, limits 1.06-1.07, forced variants ~1.11 —
roughly a wash, and at the -25% tier narrowing limits edged NOW by 1-4pp
(1.041 vs 1.048-1.078, n=28). That's the one cell family where patience paid,
and it's small-n and exploratory.

**Stage-4 slice** (Pool30 -25%, n=69 full, closest to a live Stage-4 dip name):
NOW 1.293 mean / 1.309 median, -15% limit 1.137 (fill 38%), -20% 1.102 (fill
25%), half/half 1.215, Weinstein 1.147 with the best underwater rate of the
invested rules (13% vs NOW 15%) and worst-decile 0.973 vs NOW 0.787.
Confirmation protects the tail; limits mostly protect you from the recovery.

Shallow limits are the least bad: -5%/63d beat NOW in 55-67% of episodes paired,
yet still lost on mean, because wins are small (5% cheaper) and misses are large.
Forcing the buy at expiry recovers part of the drag and gives up most of the
protection (underwater 30% vs NOW 21% OOS for -15%F).

## What this means for look levels

Look levels 16% and 21% below current price sit in the -15/-20% cells tested
here: roughly a one-in-three and one-in-five fill chance, negative expected
value versus the proven dip-plus-credit trigger, worst in widening credit.
They're regret insurance with a measured price — about 14pp of mean 252d value
OOS for -15%, 19pp for -20% — not an entry edge. If the goal is not catching a
knife, Weinstein confirmation (H-084) or a half tranche now both dominated the
deep limit. Caveat: setups here are fresh triggers; a stale dip that crossed
months ago isn't the same episode, and the Stage-4 slice is only the nearest proxy.

Caveats: close-based fills, clustered episodes (effective n far below nominal),
hindsight in Pool30/MagW (G2010 agrees directionally: NOW 1.164 vs -15% 1.051
OOS), BIL cash proxy, taxes ignored. Audit: NVDA 2018-10-19 -15% limit
recomputed by direct arithmetic, 1.05826 vs stored 1.05824.
