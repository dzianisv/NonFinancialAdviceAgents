# Staged single-name entry (H-106)

**Verdict: FAIL as a return rule. Small, real insurance effect, priced below.
The shock-cap sizing rule it was proposed alongside is arithmetic, not
tested here.**

Run 2026-12-19. Design declared in `test.py` header before running; audit
(`audit.py`, second code path) PASS — headline cells recomputed from the
per-entry dump in `results.json`, 24 sample terminals recomputed from raw
cached prices, all match.

## The question

What rule prevents putting a large single-name position on in one shot?
Two parts were proposed untested: (a) a shock cap — size so a -50% fall in
the name costs ≤2% of net worth (max ~4% of assets in one name); (b) staged
entry. Part (a) is arithmetic / a sizing choice: no backtest proves or
disproves "a -50% fall in a 4% position costs 2%". Whether 2% is the right
pain budget is the owner's choice. This suite tests (b) exactly:

> 1/3 now, 1/3 at first close ≤-15% from entry within 30 trading days
> (else day 30), 1/3 at first close ≤-30% within 60 trading days (else
> day 60). Idle cash in BIL.

Two questions, reported separately, never blended:

- **Q1 return:** does staging beat lump / random-day entry on terminal value?
- **Q2 insurance:** does it cut P(underwater at 12m), worst-decile terminal,
  and sleeve max drawdown vs lump — and at what median/mean cost?

Neighbors checked first (none proves this variant): H-027 lump-vs-split
(VOO only, time splits), H-031 drop-deployment (staging into an existing
-20% dip, Mag-7), H-046 10% ceiling (FAIL return+risk-adj, insurance only),
H-086 split underwater (FAIL), H-008 dip tranches (FAIL median, better
worst decile), H-105 panic playbook (thirds at -20/-30/-40 from trailing
high after a dip trigger — different anchor, different start condition).

## Method

- Universe: Pool30 (dip-regime-gates 30 names) + VOO + BIL. **Hindsight
  universe** — today's large caps; survivorship flatters every arm's level
  (2016 cohort CAGR +26%/yr vs VOO +14.4% is the flattery, not skill).
  Arms share names/starts, so paired differences are far less flattered
  than levels.
- Data: yfinance adjusted close, 2010-09-09 (VOO inception) to 2026-12-18,
  cached in `prices.csv.gz`. Calendar = VOO trading days.
- Entries: first trading day of every month per name, 1.0 normalized unit
  intended, fill at that close (unconditional decision, no signal from the
  entry bar). Entry kept only with full horizon window in data.
- Arms, paired on same name/start: lump; staged (exact variant); split3
  time-only control (1/3 at day 0/21/42, idle BIL); VOO lump; random-day
  same-name lump (benchmark pool = every trading day in era, stratified
  bootstrap).
- Costs 5 bps per stock leg; BIL legs costless (stated simplification).
  2x-cost sensitivity: medians move ≤0.001 — verdict unchanged.
- Horizons 252d (headline) and 756d. IS starts <2022-01-01 with purge
  (IS entries whose window crosses 2022 dropped), OOS starts ≥2022-01-01,
  OOS headline. Nothing fit on IS.
- Verdict (house rules, Q1 vs random benchmark): PASS needs bootstrap
  P ≥0.95 + OOS median > random median + n ≥20; FAIL if P ≤0.50 or median
  < random median.
- Trials N=1 variant, parameters from the proposal, no search; controls
  are not screened variants. No best-of-N selection to deflate; the
  selection bias that exists is the hindsight universe, stated above.
- Entries overlap (monthly starts, 252/756d windows, same months across
  30 names): effective independent n ≪ entry count, bootstrap P is an
  upper bound on confidence.

## Results — 252d headline

Terminal sleeve value per 1.0 intended. P(uw) = P(terminal < 1) = P
underwater at 12m.

| era | arm | n | median | mean | p10 | P(uw) | median maxDD |
|---|---|---|---|---|---|---|---|
| OOS | lump | 1440 | 1.1684 | 1.2566 | 0.8876 | 0.241 | -0.205 |
| OOS | **staged** | 1440 | **1.1672** | 1.2324 | **0.9033** | **0.227** | **-0.190** |
| OOS | split3 | 1440 | 1.1674 | 1.2389 | 0.8953 | 0.226 | -0.194 |
| OOS | VOO | 1440 | 1.1846 | 1.1741 | 1.0005 | 0.083 | -0.100 |
| OOS | random pool | 29820 days | 1.1701 | 1.2600 | 0.8885 | 0.239 | — |
| IS | lump | 3699 | 1.1831 | 1.2328 | 0.9291 | 0.167 | -0.164 |
| IS | staged | 3699 | 1.1644 | 1.2044 | 0.9395 | 0.170 | -0.152 |
| IS | split3 | 3699 | 1.1698 | 1.2111 | 0.9338 | 0.173 | -0.156 |
| IS | VOO | 3699 | 1.1508 | 1.1524 | 1.0156 | 0.057 | -0.101 |
| IS | random pool | 77483 days | 1.1859 | 1.2331 | 0.9289 | 0.169 | — |

Paired, OOS 252d: staged beats lump in 44.2% of entries; median paired
diff -0.0097, mean diff -0.0243, bootstrap P(median diff > 0) = 0.0000.
Staged vs split3: win share 45.8%, median diff -0.0033, P = 0.0006 — the
price triggers add nothing over plain monthly thirds; they rarely fire
(tranche 2 triggered in 8.6% of OOS entries, tranche 3 in 1.9%; the rest
filled on the day-30/60 deadlines). Staged vs random bootstrap P = 0.3700,
median 1.1672 < random 1.1701 → **Q1 FAIL** (both house-rule prongs).

OOS by start year (252d, n=360/yr): staged median beat lump only for 2022
starts (1.0958 vs 1.0858, P(uw) 0.294 vs 0.322); 2023/2024/2025 starts it
lost median by 1.1–3.3pp. The insurance pays in falling tapes, costs in
rising ones — exactly the H-027/H-086 shape, now measured for single names.

## Results — 756d

| era | arm | n | median | mean | p10 | P(uw) | median maxDD |
|---|---|---|---|---|---|---|---|
| OOS | lump | 720 | 1.6827 | 2.1890 | 0.9522 | 0.126 | -0.303 |
| OOS | **staged** | 720 | **1.6735** | 2.1552 | **0.9546** | **0.124** | **-0.298** |
| OOS | split3 | 720 | 1.6871 | 2.1658 | 0.9516 | 0.126 | -0.298 |
| OOS | VOO | 720 | 1.7513 | 1.6711 | 1.3937 | 0.000 | -0.187 |
| OOS | random pool | 14700 days | 1.7053 | 2.2098 | 0.9551 | 0.119 | — |
| IS | lump | 3009 | 1.6581 | 1.8689 | 1.0945 | 0.060 | -0.253 |
| IS | staged | 3009 | 1.6420 | 1.8260 | 1.0901 | 0.063 | -0.248 |
| IS | VOO | 3009 | 1.4698 | 1.4846 | 1.3344 | 0.000 | -0.130 |

Paired OOS 756d: win share 48.5%, median diff -0.0030, mean diff -0.0337,
P(median diff > 0) = 0.2134; vs random P = 0.1157, median below random →
**Q1 FAIL** at 756d too. By 3 years the entry mechanics are noise next to
which name and which start year; the mean cost (-3.4pp) is the forgone
upside of the two-thirds that sat in BIL during run-ups.

## Q2 insurance, priced (OOS 252d, staged vs lump)

- P(underwater at 12m): 22.7% vs 24.1% (**-1.4pp**). IS: 17.0% vs 16.7%
  (no improvement — in a mostly rising era staging kept entries nearer
  the waterline). Consistent with H-086: splits dilute depth, keep most
  of the probability.
- Worst decile terminal: 0.903 vs 0.888 (**+1.6pp** of intended).
- Median sleeve max drawdown: -19.0% vs -20.5% (**1.5pp shallower**).
- Price: median paired diff -1.0pp, mean -2.4pp of intended at 252d;
  win share 44%.

That is the whole product: ~1.5pp shallower typical drawdown and a
1.4pp lower underwater chance in the OOS era, bought for ~1pp median /
2.4pp mean terminal. Whether that trade is worth it is a drawdown-
preference choice, labelled as such — it is not a return edge and must
never be sold as one. Plain monthly thirds (split3) bought nearly the
same insurance slightly cheaper; the -15%/-30% triggers are decoration
at these depths/deadlines (they fire in <9% / <2% of entries).

Note what staging does NOT do: after day 60 the position is fully on.
It does nothing about a -50% fall in month 4. That risk is governed by
position size (the shock cap, part (a) — arithmetic/choice) and by the
sell gate, not by entry mechanics. Entry staging only softens the first
60 days, which is why its measured effect is ~1.5pp of drawdown, not
half the position's risk.

## Beta/alpha vs S&P 500 (VOO)

Descriptive single cohort: equal-weight Pool30, $1 total, start
2016-01-04, daily log returns, rf=0. One draw, context only — the
alpha is hindsight-universe flattery, not a claim.

| arm | beta full | alpha full | beta OOS | alpha OOS | CAGR full |
|---|---|---|---|---|---|
| staged | 1.219 | +7.05%/yr | 1.447 | +5.73%/yr | +26.4%/yr |
| lump | 1.225 | +6.73%/yr | 1.438 | +5.76%/yr | +26.1%/yr |
| VOO | 1.000 | 0 | 1.000 | 0 | +14.4%/yr |

Staged and lump beta/alpha are indistinguishable, as they must be: the
arms differ only in the first 60 days of an 11-year cohort. Chart:
`img/chart.webp` (cohort equity staged vs lump buy-and-hold vs VOO with
IS/OOS boundary and beta/alpha annotated; median OOS sleeve path below).

## Caveats

- Hindsight universe (today's Pool30); levels flattered, paired diffs
  much less so. A name that died would have punished lump more than
  staged — survivorship, if anything, understates the insurance leg.
- OOS is one macro era (2022 bear, 2023–24 AI bull, 2025 drawdown, 2026
  crash): no 2008-type crisis, no long calm bull. One split = one draw;
  sub-period table shows the sign flips by start year.
- Overlapping entries: n=1440 OOS name-starts is 48 monthly cohorts, not
  1440 independent bets. Bootstrap P optimistic.
- Entries are unconditional monthly starts. This does not test staging
  after a dip trigger (H-031/H-105 territory) or staging a name already
  chosen by a quality screen — the entry-timing effect measured here is
  the unconditional one.
- BIL legs costless; taxes ignored; fills at close on trigger day
  (a resting limit at -15% would fill intraday at a better price in
  gap-through cases and worse in others — untested variant).
- The shock cap (part (a)) remains untested by design: it is sizing
  arithmetic plus a pain-budget choice. H-046 says ceilings cost return
  and buy tail insurance; the same labelling applies here.

## Files

`test.py` (runnable; uses cached `prices.csv.gz`, delete to refresh),
`results.json` (summary + per-entry dump), `audit.py` (independent
recomputation, PASS), `log`, `img/chart.webp`.
