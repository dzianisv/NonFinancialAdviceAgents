# Sell rules — a high sell ladder caps the recovery and doesn't touch the tail; a decided exit should just be sold

Ledger H-045 (trim zones), H-050 (sell ladder, the queued leg), H-092 (exit execution). Run 2026-12-17. Normalized $1, pooled episodes only, no personal amounts. Educational analysis, not financial advice.

**Verdict Q1 (trim into strength): FAIL as a return rule, and the exact tight cluster proposed live (+37/+41/+44%) doesn't even buy tail protection.** From a first -30% close, every ladder lost mean 252d value to holding in Pool30 OOS (hold 1.259, cluster 1.210, ladder-to-high 1.181, sell-now 1.155, n=38), and in the honest G2010 universe the means were a wash (1.195 hold vs 1.177-1.194 ladders, n=37) with the cluster's worst decile and underwater rate *identical* to holding (p10 0.790, 35% underwater). That identity is the whole lesson: a rung 40% above you only fills in episodes that already recovered, so it can only subtract upside. The episodes that hurt never come near it.

**Verdict Q2 (exit execution): FAIL — limits and waiting have no execution edge.** In Pool30 a +10%/63d limit looked +2.3pp better than selling now OOS, but holding outright was +11.9pp better; the "edge" was leftover exposure to hindsight winners, not timing. In honest G2010, where holding roughly matched VOO, every limit lost mean value (-0.4 to -1.8pp, n=67 OOS) while winning the median — many small +5% wins, a few large unfilled losses. Once an exit is decided on thesis grounds, delaying it re-underwrites the position you just rejected.

![Chart](img/chart.webp)

## Method

Definitions reused from starter-limits/missed-entry/portfolio-rules. Universes Pool30 (Suite 1, hindsight leaders — returns flattered) and G2010 (2010-vintage giants, honest). $1 in the name at setup; sale proceeds to VOO the same close (BIL-proceeds sensitivity included); 5bps per leg. A rung/limit fills on the first close at or above it and sells *at the rung price*, the way a real limit fills. Unfilled rungs stay in the stock; no episode is dropped. IS <2022 purged by horizon, OOS >=2022 headline. Paired bootstrap, 4,000 resamples, P on median and mean paired difference. Trials: Q1 10 strategies x 2 tiers x 2 universes x 2 horizons, Q2 10 x 3 stage cells x 2 universes; credit and Stage-4 slices exploratory; all reported in results.json, no winner selected.

Q1 setups: first close at or below -30% (secondary -40%) vs trailing 252d closing high, per episode, 252d primary and 504d subset. Strategies: hold, sell now to VOO, thirds at the frozen high x 0.75/0.85/0.95, thirds at +20/+40/+60%, thirds at +37/+41/+44% (the live proposal shape), sell all / half at +40%, Weinstein hold (hold, exit only on a Stage-4 relapse after reclaiming Stage 2), Weinstein exit-and-reclaim (to VOO now, rebuy in full on the first Stage-2 close), and ladder-to-high with BIL proceeds. Q2 setups: decision points every 21td with drawdown in [-25%,-15%], deduped 126td per ticker; the primary cell excludes Stage 4 (median drawdown -19.5% Pool30 OOS, the live shape). Limits are forced to a market sale at expiry, because the exit was decided; one drifting variant is included.

## Q1 results, 252d OOS

| rule | Pool30 mean (n=38) | G2010 mean (n=37) | G2010 p10 | G2010 underwater | G2010 med maxDD | rungs filled (Pool/G) |
|---|--:|--:|--:|--:|--:|--:|
| Hold all | **1.259** | 1.195 | 0.790 | 35% | -23.2% | — |
| Sell now to VOO | 1.155 | 1.186 | 1.013 | 8% | -10.0% | — |
| Ladder -25/-15/-5% from high | 1.181 | 1.177 | 0.851 | 27% | -17.0% | 67/64% |
| Ladder +20/+40/+60% | 1.208 | 1.184 | 0.790 | 35% | -20.5% | 49/42% |
| Cluster +37/+41/+44% | 1.210 | 1.194 | 0.790 | 35% | -20.9% | 46/41% |
| Sell half at +40% | 1.234 | 1.194 | 0.790 | 35% | -21.5% | 45/41% reach it |
| Weinstein hold | 1.254 | 1.193 | 0.752 | 32% | -22.4% | relapse exit rare |
| Weinstein exit+reclaim | 1.215 | **1.226** | 0.915 | 24% | -18.1% | 79/81% re-enter |
| Ladder, BIL proceeds | 1.123 | 1.112 | 0.874 | 32% | -14.4% | — |

VOO same windows 1.156/1.188 mean; unconditional random-day name return 1.258 Pool30 / 1.182 G2010 OOS, so a -30% name was roughly an average name with a fatter tail, not a bargain by itself. Paired against holding, the cluster beat hold in only 18% of Pool30 OOS episodes (22% G2010) — in about half it never filled at all and tied hold exactly, which is why paired medians read 0.0 and terminal medians can look flattering (cluster median 1.276 vs hold 1.195 Pool30: capping recoveries compresses the middle upward while the mean and tail tell the truth). Judge sell rules on mean plus tail, never terminal median alone.

The -40% tier, closer to the live -47% shape, was worse for ladders, not better: Pool30 OOS (n=17) hold 1.307 vs cluster 1.182 (-12.6pp paired, beat hold in 6% of episodes), G2010 (n=14) hold 1.291 vs cluster 1.184, p10 again identical to hold. Stage-4 slice (Pool30 -30% OOS, n=23): hold 1.353, cluster 1.252, sell-now 1.162. At 504d the Pool30 gap widened (hold 1.971 vs cluster 1.624, n=24) while G2010 stayed a wash on mean (1.484 vs 1.476, n=26) with ladder-to-high improving p10 to 1.132 from 0.795; those 504d OOS sets are mostly clustered 2022 setups, so they're one recovery, not 24 independent tests. Year split: ladders lost to hold in both 2022 and 2023+ Pool30 starts. Proceeds matter more than rungs: parking ladder proceeds in BIL instead of VOO cost another 6-7pp.

**Mapping to a -47% holding, carefully.** At -30%, ladder-to-high's first rung (-25% from high) sits only ~9% above setup, and that early rung is where its modest tail improvement comes from. At -47%, that same -25%-from-high rung is ~42% above current price — i.e. the proposed +37-44% cluster *is* roughly the first rung, except it sells 100% there instead of a third. The test says that shape (sell all at +40%: Pool30 OOS 1.210, -40% tier 1.186) caps the mean, leaves the tail untouched, and in ~55% of episodes never triggers within a year, so the position decision quietly becomes "hold and hope" with a ticket attached. If the goal is genuinely reducing a locked position's risk, the only rules that moved the tail were selling some or all *now* (sell-now p10 1.013, underwater 8% G2010) and Weinstein exit-and-reclaim. Selling half at +40% halves the upside cost and still protects nothing on the downside. Size reduction now is a sizing choice with a measured price (Pool30 mean cost of full exit 10.4pp OOS, G2010 0.9pp); a distant ladder is regret insurance that doesn't insure.

Weinstein exit-and-reclaim is the one INCONCLUSIVE-not-dead rule: best G2010 OOS mean (1.226, +3.1pp paired, P_mean 0.77) with a much better tail, positive in G2010 IS too (+2.5pp), but negative in Pool30 both periods (-4.3pp OOS, -5.8pp IS) because hindsight winners recover in V-shapes the 150d MA catches late. Weinstein hold (exit on relapse) did nothing anywhere — relapses after a reclaim were rare and selling them slightly hurt. H-048's earlier result stands and generalizes: the hold leg carries the return, breakeven/rung exits add nothing.

## Q2 results, 252d OOS, not Stage 4, drawdown -15..-25%

| execution | Pool30 mean (n=69) | G2010 mean (n=67) | fill % (Pool/G) | G2010 paired vs now | G2010 p10 |
|---|--:|--:|--:|--:|--:|
| Sell now | 1.158 | **1.181** | — | — | 1.039 |
| Limit +5%, 21d forced | 1.159 | 1.171 | 52/48% | -1.0pp | 0.998 |
| Limit +5%, 63d forced | 1.164 | 1.169 | 80/75% | -1.2pp | 0.945 |
| Limit +10%, 63d forced | 1.181 | 1.177 | 62/54% | -0.4pp | 0.934 |
| Half now, half +10% limit | 1.169 | 1.179 | 62/54% | -0.2pp | 0.951 |
| Wait 21d / 63d | 1.172 / 1.211 | 1.181 / 1.193 | — | 0.0 / +1.2pp | 0.998 / 0.934 |
| Hold (context) | 1.276 | 1.201 | — | +2.0pp | 0.807 |

The pattern is adverse selection, the mirror of starter-limits. A +5%/63d limit filled 75-80% of the time and those fills ended at 1.22 mean; the unfilled quarter forced out at 0.94-1.01 mean, when selling now would have given 1.06-1.15. Limits fill exactly when the name was fine and strand you when it wasn't. Waiting 63d was the least bad delay in both universes, which is precisely the tell: plain extra exposure beat every clever limit, because there's no timing skill in the limit, only equity beta in the delay. In 2022 starts alone (Pool30 n=25) every limit and wait21 lost to selling now; the Pool30 delay "edge" is entirely 2023+ recovery. 63d-horizon numbers agree (results.json).

One caveat cuts in favor of selling now, and it's important: these episodes are mechanical (drawdown band only). A real decided exit carries private thesis information — the owner decided *this* story is broken. The sample can't price that, but conditioning on a genuine negative thesis can only make delay worse than the unconditional numbers here. Whether the thesis is broken stays judgment (H-045's story-break leg is still untested); execution, given the decision, is now tested: market now, or half-now/half-limit if regret needs a small, measured fee (~0.2pp G2010).

## Caveats

OOS is one macro era (2022 bear, AI bull, no 2008); -30/-40% episodes cluster in selloffs, so effective sample is well below n and bootstrap P is an upper bound; overlapping windows inflate n further; one split is one draw. Pool30 is hindsight-selected and its hold numbers should not be quoted as expected returns — G2010 is the honest anchor, and even it survives only names alive to download. Close-based rung triggering misses intraday touches (fill rates understated slightly) while selling at the rung price removes gap-up flattery. Taxes ignored; a real trim in a taxable account has a cost this test doesn't charge, which also favors hold. Beta/alpha vs VOO (rf=0, event windows): hold 1.15 full / 1.57 OOS, alpha +0.122/+0.014 per 252d; ladder-to-high 1.08/1.07. Audit: one cluster and one limit episode recomputed by direct arithmetic, exact match (results.json). Per-name tests remain impossible (H-014); nothing here is a claim about any single ticker.
