# Parabolic trim ladder — the exact +50%/+100%/trailing variant re-confirms the H-050 ban

Ledger H-107. Run 2026-12-19. Normalized $1, pooled episodes only, no personal amounts. Educational analysis, not financial advice.

**Verdict: TESTED FAIL as a return rule — the parabolic shape does not differ from the neighbours that already failed.** The rule proposed live (sell 25% at +50% from cost, another 25% at +100%, then after a ≥2x run sell 1/3 of the remainder on a weekly close −20% below the trailing high, proceeds to VOO) lost to simply holding in every cell: OOS parabolic episodes (n=169) median terminal $3.72 vs hold $5.25 per $1, paired median −1.64, mean −2.65, beat hold in 29.6% of episodes, bootstrap P(median diff > 0) = 0.000 (also 0.000 under entry-month cluster bootstrap). IS parabolic (n=247): 2.66 vs 3.08, P = 0.000. Unconditional all-entries OOS (n=192): 3.45 vs 4.66, P = 0.000. This is the same mechanism as sell-rules (H-045/H-050, trim ladders from a −30% close) and H-092: rungs only fill in names that keep winning, so the ladder systematically sells the episodes that carry the return. Conditioning on a parabolic run makes it worse, not better — by construction every parabolic episode reached +100%, so both rungs always fired (fire rate 100%/100%, trailing leg 97.6% OOS) and the only question left was how much upside was surrendered.

What the ladder does buy is tail shape, at a measured, large price: OOS parabolic p10 2.25 vs hold 1.36. Median peak-capture was *lower* with the ladder (0.386 of peak gain kept vs 0.567 holding; median peak 9.90x cost OOS) and median give-back from peak was larger (5.59 vs 2.83 per $1) — because selling half by +100% caps participation in everything after, and the median parabolic episode kept running far past 2x. So "the ladder captures the top" is backwards in this sample: holding captured more of the peak, because the peak was usually much later and higher than the rungs.

![Chart](img/chart.webp)

## Method

Design declared in `test.py` header before running; no parameter tuned. Universe: 8 liquid names chosen **because** they had parabolic runs (COIN, MSTR, HOOD, MARA, TSLA, PLTR, NVDA, SMCI) — selection bias stated plainly: this flatters ladders (rungs only fire in winners) and flatters hold even more; survivorship: all 8 alive at download. Episodes: **all** monthly entry starts per name (first trading-day close of each month), $1 at entry close, horizon 756 trading days, complete windows only (288 recent monthly starts excluded for lacking a full 756d — no censored mixing). 883 episodes total. Subsets: ALL entries (unconditional) and PARABOLIC (reached ≥2x cost on a close within horizon — conditioned on the future run; this is the live question's shape and the conditioning is hindsight, labelled everywhere). Arms: HOLD; LADDER (exact rule above; rungs fill at rung price on first close ≥ rung; trailing high = max close from entry, checked on last trading day of each ISO week once armed at ≥2x, sells 1/3 of remainder once); LADDER_CASH (proceeds in cash); TRAIL (trailing leg only, no rungs); VOO (S&P 500 benchmark). Costs 5bps/leg (sale + VOO buy = 10bps), 10bps sensitivity included; taxes ignored, which favours the ladder. IS = entry <2022 with window purged at the boundary; OOS = entry ≥2022 (entries Jan 2022–Dec 2023, the last with complete 756d windows), headline. Benchmarks: buy-and-hold, VOO, same-asset random-day entry (all daily starts, HOLD median). Paired bootstrap 4,000 resamples + entry-month cluster bootstrap. Trials: 1 exact rule, 5 arms × 2 subsets, all reported, no winner selected.

## Results, terminal per $1 at 756d

Parabolic subset (≥2x reached; peak median in last column):

| period | n | HOLD med/mean/p10 | LADDER med/mean/p10 | TRAIL med/mean | LADDER_CASH med | VOO med | peak med |
|---|--:|---|---|---|---|--:|--:|
| OOS ≥2022 | 169 | **5.254 / 6.882 / 1.364** | 3.717 / 4.229 / 2.247 | 4.791 / 5.841 | 3.161 | 1.752 | 9.895 |
| IS <2022 (purged) | 247 | **3.082 / 4.861 / 1.259** | 2.663 / 3.349 / 1.805 | 3.079 / 4.547 | 2.414 | 1.470 | 4.133 |
| Full (context) | 578 | **3.944 / 5.791 / 1.379** | 3.171 / 3.699 / 1.894 | 3.925 / 5.112 | 2.747 | 1.493 | 6.901 |

All entries (unconditional):

| period | n | HOLD med/mean/p10 | LADDER med/mean/p10 | TRAIL med/mean | VOO med | random-day HOLD med |
|---|--:|---|---|---|---|--:|
| OOS ≥2022 | 192 | **4.660 / 6.180 / 1.077** | 3.453 / 3.856 / 1.567 | 4.166 / 5.264 | 1.751 | 4.747 |
| IS <2022 (purged) | 485 | 1.517 / **2.933** / 0.340 | **1.680** / 2.192 / 0.619 | 1.586 / 2.773 | 1.457 | 1.512 |
| Full (context) | 883 | 2.059 / **4.111** / 0.633 | **2.220** / 2.764 / 0.722 | 2.252 / 3.667 | 1.455 | 2.138 |

Paired vs HOLD: LADDER paired median/mean −1.644/−2.652 OOS parabolic, −0.534/−1.512 IS parabolic, −1.232/−2.324 OOS all; beats hold 23–34% of episodes; P_med = P_mean = 0.000 in every cell, cluster bootstrap identical. TRAIL-only also lost everywhere (OOS parabolic paired −0.564/−1.041, beats 34.3%, P = 0.000) but surrendered roughly a third as much as the full ladder — the rungs, not the trailing leg, are the expensive part. Cash proceeds cost another ~0.56 median OOS parabolic vs VOO proceeds. 10bps/leg barely moves anything (OOS parabolic LADDER median 3.713 vs 3.717). OOS by entry year, parabolic medians HOLD/LADDER: 2022 (n=78) 7.700/4.324; 2023 (n=91) 3.946/3.379 — ladder lost in both sub-periods, worse in the bigger-run year, as the mechanism predicts.

Peak capture / give-back (parabolic, median): OOS capture HOLD 0.567, LADDER 0.386, TRAIL 0.514; give-back from peak HOLD 2.832, LADDER 5.592, TRAIL 3.414 per $1. Full-period capture 0.644 / 0.426 / 0.568. Fire rates parabolic: rung1 100%, rung2 100% (by construction of the subset), trailing 97.6% OOS / 75.7% IS / 88.1% full.

Beta/alpha vs VOO (episode terminal excess OLS, rf=0, alpha per 756d; parabolic): OOS HOLD beta 2.629 alpha +4.052, LADDER beta 1.700 alpha +2.046, TRAIL beta 2.111 alpha +3.371. Full: HOLD 5.914/+1.650, LADDER 2.808/+1.207, TRAIL 4.380/+1.786. The ladder is mostly a beta cut: it converts a high-beta winner into part-VOO early. Anyone wanting that exposure change can size the position down now (a sizing choice, H-050's stated alternative) without pretending the rungs time anything.

## Verdict against house rules

FAIL: OOS P = 0.000 (≤0.50) and OOS median below the buy-and-hold benchmark in both subsets, n=169/192 ≥ 20, consistent IS and both OOS years, survives 2× costs (i.e. still loses), no tuning to deflate (1 exact rule). The H-045/H-050 ban on sell/trim ladders into strength **stands and now covers the parabolic-run variant explicitly**; this suite is not a neighbour inference anymore, it is the exact rule. The trailing-stop-only leg is also FAIL as tested (1/3 once, −20% weekly after 2x) — cheaper than the ladder, still negative.

What remains unproven: other rung spacings/sizes, repeated trailing sales, re-entry after a trailing sale, intraday fills, tax-aware lots, and any single-name claim (per-name n is far too small; OOS parabolic by ticker: COIN 20, MSTR 24, HOOD 24, MARA 18, TSLA 11, PLTR 24, NVDA 24, SMCI 24 overlapping monthly cohorts). A risk-reduction motive (position too big to hold through a −70% round trip) is a sizing choice with the price measured above (~1.64 median per $1 OOS parabolic), not a return edge; the test prices the insurance, it doesn't forbid buying it knowingly.

## Caveats

Hindsight universe: 8 names picked because they ran; a point-in-time universe would include parabolic candidates that died, which would help the ladder's tail numbers and hurt hold — direction stated, size unknown. Parabolic subset conditions on ≥2x having happened. Monthly entries overlap almost completely (756d windows from adjacent months share ~97% of days): effective independent sample is a handful of run episodes per name, not 169; bootstrap P is an upper bound on confidence and the month-cluster version agrees only because the sign is unanimous. OOS is one macro era (2022 entries at bear lows into the AI/crypto bull; median peak 9.9x is that era talking, not an expectation). IS names are only the 5 with pre-2019 history (COIN/HOOD/PLTR absent). Close-based rung triggering misses intraday touches; selling at the rung price removes gap-up flattery. Audit: headline OOS medians (HOLD/LADDER/TRAIL, both subsets) recomputed by an independent brute-force path in `test.py`, exact match to results.json.
