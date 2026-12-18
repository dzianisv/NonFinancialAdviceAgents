# Trader Joe liquidity warning (H-097) — does it add anything over credit widening?

## Pre-declaration (written 2026-12-18, before any return was computed)

**Anti-cherry-pick protection:** the primary test runs H-097 *exactly as
pre-declared in `backtests/hypotheses.md` on 2026-12-17*, before this suite
existed. The variants below (2-of-3, each leg alone) are declared here,
before looking at returns, because a strict 3-way AND may fire too rarely
to judge. No threshold will be tuned after seeing results; if a threshold
looks wrong afterwards, that goes in the ledger as a new hypothesis, not
into this test.

- **Primary (H-097, Dec 17 ledger, verbatim thresholds):** warning ON when
  DXY up >=2% in 21d AND BTC down >=15% in 21d AND regional banks (KRE)
  below SPY by >=5pp over 21d -> skip/delay the -20% dip trigger, and
  small/momentum underperform SPY over the next 21/63d.
- **Declared variants (Dec 18, pre-return):** (1) 2-of-3 legs on;
  (2) each leg alone (dollar, BTC, KRE); (3) leg count 0/1/2/3 as a
  dose-response check. All variants get reported; no picking the winner.
- **Definitions:** 21d = 21 equity trading days on the SPY calendar.
  DXY = DX-Y.NYB, BTC = BTC-USD (as-of the equity date, so weekend BTC
  moves land on the next trading day), KRE and SPY adjusted closes.
  KRE leg: KRE 21d return minus SPY 21d return <= -5pp.
- **Dip episodes:** dip-regime-gates code reused unchanged — same 30-name
  universe, first close at/below -20% of the trailing 252d closing high
  (crossing), entry at the crossing close, 5bps cost, price history from
  2014-12-16 (that suite's 12y window) so the episodes match. Credit
  widening = HYG/LQD ratio 21d change < 0, exactly as H-004.
- **Horizons:** 21/63/126/252 trading days. IS < 2022-01-01, OOS >=
  2022-01-01, OOS headline; IS entries whose forward window crosses into
  OOS are purged per horizon (the Dec 16 suite didn't purge, so IS n here
  is slightly smaller; OOS is unaffected).
- **Skip rule, honestly costed:** $1 per episode. Buy-all vs skip-warning
  (skipped $1 sits in cash at 0%, denominator stays all episodes) vs
  delay (cash until the first trading day the warning turns off, capped
  at 63 trading days or the horizon, whichever is shorter; if it never
  turns off, cash to the horizon; outcome measured at the original
  horizon end). Mean per episode is the headline for these, because cash
  drag lives in the mean, not the median.
- **Credit cross:** warning ON/OFF inside credit-widening and narrowing.
  The widening+warning cell is the live question (Dec 2026 JPM/MSFT
  shape: our tested gate says buy, Joe says watchlist).
- **Index test:** warning episodes = first ON day after >=21 trading days
  OFF (clustered, not days). Forward SPY/QQQ/IWM and IWM-SPY / QQQ-SPY
  relative returns vs all days, IS/OOS. Strict and 2-of-3 both.
- **Benchmarks:** same-ticker random-day entry (bootstrap P, 10,000
  resamples stratified by ticker, as dip-regime-gates), SPY over the same
  dates (paired), buy-and-hold of the universe and VOO on the chart.
- **Verdict rule (declared now):** the warning PASSES as a skip gate only
  if, OOS, warning-ON n>=20, ON median < OFF median at 63d and 126d, the
  skip rule's mean per episode beats buy-all at 63d and 126d, skipping
  also helps inside the credit-widening cell (it must beat H-004, not just
  the base rate), and IS points the same way. It FAILS if skipping hurts
  the OOS mean at 63d/126d or ON entries do as well as OFF. OOS n<20 for
  the strict AND means INCONCLUSIVE by construction for the strict form,
  with 2-of-3 carrying what evidence there is. Trial count: 5 dip splits
  (strict, 2-of-3, 3 legs) + leg-count + 2 credit crosses + index
  (2 variants x 3 assets), 4 horizons each — no thresholds searched, no
  winner selected, so deflation is by disclosure: every cell is printed.
- **BTC limits the history.** BTC-USD on yfinance starts 2014-09, and BTC
  as a liquid risk asset is really a post-2017 thing. IS here is
  2015-2021 (one COVID crash, no 2008), and early-IS BTC legs come from a
  thin market. That caps what any verdict can claim.

<!-- RESULTS BELOW, appended after the run -->

## Verdict (Dec 18, 2026)

**No. Joe's warning doesn't add anything over the credit gate, and using
it to skip dips would have cost money.** The strict H-097 composite is
INCONCLUSIVE by construction out-of-sample — it fired on exactly one
completed OOS dip — and its only in-sample cluster points the opposite
way. The 2-of-3 version, which has enough entries to judge, FAILS the
declared rule: skipping its dips lowered the OOS mean at every horizon,
it lowered it more inside credit widening, and in-sample the warning
marked the *best* dip entries, not the worst. What the warning actually
predicts is a weak market tape over the next month. Dip stocks bought
into that tape still beat SPY by as much as dip stocks bought without it,
which is why skipping them loses.

That matters right now, because Dec 2026 is the live cell. On Dec 17 the
strict warning was on (DXY +2.5% in 21d, BTC -31.0%, KRE 11.6pp below
SPY) and credit was widening (HYG/LQD 21d -1.07%). Joe's read says
watchlist; H-004 says this is the cell that paid. This test gives no
reason to let Joe overrule the credit gate. It also doesn't prove the
Dec 2026 entries will work — the completed strict+warning OOS sample is
one dip, so the honest statement is that the warning carries no tested
information for this decision, not that it's wrong about this month.

## How often it fires

Warning defined on 3,061 trading days from 2014-10-16. Strict: 35 days
(IS 23, OOS 12), 6 clustered episodes (2015-01, 2020-03, 2021-06,
2021-12, 2025-11, 2026-12). 2-of-3: 237 days, 27 episodes. Dip episodes:
636 total, matching dip-regime-gates (OOS 63d base n=343 here vs 342
there — one more trading day of data). Strict was on at 15 IS dip entries,
all of them 2020-03-20 to 2020-04-03, and at 5 OOS entries, of which four
are Dec 2026 and have no forward return yet. So the completed OOS strict
sample is n=1 (2025-11-04). 2-of-3 was on at 66 IS and 53-58 OOS entries
depending on horizon, clustered in 27 entry months, with 33 of the 53 OOS
63d entries in 2022 alone.

## Dip entries, warning on vs off (OOS)

Median / mean / underwater, 5bps in. SPY is the same dates, paired excess
is stock minus SPY per episode. P = bootstrap probability the ON median
beats same-ticker random-day entry.

| Horizon | 2-of-3 ON | 2-of-3 OFF | SPY same dates (ON/OFF med) | Paired excess med (ON/OFF) | P ON > random |
|---|---|---|---|---|---|
| 21d | n=58, +2.40 / +0.06 / 43% | n=307, +3.10 / +2.48 / 39% | -1.01 / +1.79 | +0.57 / +1.11 | 0.79 |
| 63d | n=53, +5.62 / +5.50 / 36% | n=290, +8.85 / +8.25 / 32% | +0.65 / +4.51 | +6.17 / +3.56 | 0.68 |
| 126d | n=50, +8.64 / +9.75 / 36% | n=272, +15.17 / +16.32 / 24% | +2.98 / +10.30 | +5.12 / +5.15 | 0.30 |
| 252d | n=45, +22.48 / +22.25 / 16% | n=246, +25.91 / +31.39 / 16% | +16.30 / +18.99 | +9.90 / +11.22 | 0.57 |

Read the SPY column before the first one. Warning-on dips returned less
in absolute terms because the market returned much less over those same
dates (+0.65% vs +4.51% median at 63d). Against SPY, warning-on dips did
as well or better at 63/126d. The warning identifies bad tape, not bad
dip selection — and a dip rule's job is selection, since the alternative
to buying the dip isn't buying a different month, it's holding cash.

The pooled gap is also mostly composition. By year, 2022 warning-on dips
actually beat 2022 warning-off dips (63d median +5.48%, n=33, vs -0.98%,
n=101; 126d +8.45% vs +3.56%), and 2026 was a wash. The pooled ON number
looks worse because ON entries concentrate in 2022, the worst year.
Within-year, the warning doesn't separate good dips from bad ones in any
consistent direction.

**In-sample points the other way entirely.** IS 2-of-3 ON (n=66, mostly
2016-02, 2018-12, 2020-03/04): 63d median +25.92% vs OFF +12.57%; 126d
+39.94% vs +16.66%; underwater 3-4% vs 16-25%. Strict IS (n=15, all
COVID) was +25.95% at 63d with zero underwater. A gate whose sign flips
between IS and OOS isn't a gate; it's a description of which crashes
bounced fast (COVID, 2018) and which ground on (2022).

## Skip and delay, with the cash counted ($1 per episode, mean)

| Rule | OOS 21d | OOS 63d | OOS 126d | OOS 252d | IS 63d | IS 126d |
|---|---:|---:|---:|---:|---:|---:|
| Buy all dips | +2.10 | +7.83 | +15.30 | +29.98 | +14.32 | +25.71 |
| Skip 2-of-3 | +2.09 | +6.98 | +13.79 | +26.54 | +7.26 | +13.83 |
| Delay until warning off (cap 63d) | +2.13 | +7.85 | +15.33 | +29.99 | +11.62 | +22.58 |
| Widening only, buy all | +3.20 | +13.67 | +25.13 | +39.62 | +16.22 | +28.55 |
| Widening only, skip 2-of-3 | +2.79 | +11.82 | +20.88 | +33.85 | +6.40 | +12.18 |

Skipping loses everywhere because warning-on dips still made money
(OOS mean +5.50% at 63d, +9.75% at 126d) and cash made nothing. Delaying
until the warning turns off was dead neutral OOS (+0.02pp at 63d, +0.03pp
at 126d) and costly IS (-2.7pp, -3.1pp), because in fast bounces the
warning turns off after the recovery. Neither form earns a place in the
dip rule.

## The credit cross — the JPM/MSFT cell

OOS, 2-of-3, median / mean / underwater:

| Cell | 63d | 126d | 252d |
|---|---|---|---|
| Widening + warning ON | n=28, +8.86 / +9.65 / 25% | n=25, +23.97 / +23.97 / 12% | n=24, +28.00 / +31.47 / 4% |
| Widening + warning OFF | n=118, +14.53 / +14.63 / 18% | n=116, +23.22 / +25.38 / 10% | n=107, +38.08 / +41.45 / 8% |
| Narrowing + warning ON | n=25, +0.78 / +0.86 / 48% | n=25, -4.37 / -4.48 / 60% | n=21, +7.90 / +11.71 / 29% |
| Narrowing + warning OFF | n=172, +5.21 / +3.88 / 41% | n=156, +11.00 / +9.58 / 33% | n=139, +15.62 / +23.65 / 22% |

Inside widening, warning-on dips at 126d matched warning-off dips
(+23.97% vs +23.22% median, paired excess vs SPY +20.67 vs +10.99) —
the warning adds nothing where H-004 already says buy. The one ugly cell
is narrowing+warning (126d -4.37%, 60% underwater), and it deserves a
sentence of caution rather than a rule: that cell has *zero* in-sample
entries, because IS warnings always came with widening, so it's one OOS
era, n=25 clustered entries, and credit narrowing already FAILed on its
own in H-004. At most it's a lead that a Joe-style warning might confirm
a narrowing-credit dip is stock-specific trouble. It can't be advised on.

## Each leg alone (OOS median ON vs OFF)

No leg is consistent across horizons, which is what you'd expect if the
composite is noise around tape. Dollar leg: 21d +4.59 vs +1.82 (ON
*better*), 126d +10.75 vs +15.87 — H-015 already failed the dollar as a
gate, and this agrees. BTC leg: 21d -1.05 vs +3.60, then 126d +15.87 vs
+14.92 (ON better), 252d +15.62 vs +29.40. KRE leg: 63d +5.62 vs +8.93,
252d +33.60 vs +21.38 (ON much better). Leg count 0/1/2/3 shows no clean
dose-response either once you note 3 = one OOS dip. Full cells in `log`.

## Index episodes — the one thing Joe gets right, for about a month

2-of-3 episodes (first ON day after >=21 days off) vs all days:

| | OOS episodes | OOS all days | IS episodes | IS all days |
|---|---|---|---|---|
| SPY 21d | n=15, med -0.14, mean -0.92, uw 53% | med +1.40, mean +0.99, uw 36% | n=10, mean -1.64 | mean +1.27 |
| SPY 63d | n=14, med +2.88, mean +2.50 | med +4.23, mean +3.38 | n=10, mean +3.19 | mean +3.70 |
| SPY 126d | n=14, med +9.30, mean +6.86 | med +8.76, mean +7.71 | n=10, mean +6.28 | mean +7.38 |
| IWM-SPY 21d | mean -0.82, uw 73% | mean -0.29 | mean -1.31 | mean -0.18 |
| IWM-SPY 63d | mean -1.29 | mean -1.07 | mean -0.90 | mean -0.35 |
| QQQ 21d | n=15, med -1.38, mean -1.85 | med +1.49, mean +1.20 | n=10, mean -0.59 | mean +1.82 |

The next month after a 2-of-3 warning really was weaker, in both IS and
OOS, and small caps lagged a bit more than usual — that's Joe's actual
claim (Bitcoin weakness leads momentum and small-cap weakness), and at
21d the direction holds. But n=15/10 episodes, the gap is ~2pp of mean
SPY return, and by 126d episodes look like all days. It's a reason to
expect a rough month and wider tranches' worth of volatility, not a
reason to skip a -20% entry whose edge is measured at 63-252d. The
strict index episodes are n=1 completed OOS (2025-11-04: SPY +0.65% at
63d, IWM *beat* SPY by 5.77pp) and n=3 IS, where SPY rose every time.
H-099 (credit-panic tell) and H-102 (real rates) weren't run here; they
test different composites and stay UNTESTED.

## Chart, beta/alpha

![Equity curves](img/chart.webp)

Each dip is a fixed 1/90 sleeve held 126d, the rest cash at 0% (max 87
positions open at once, so never levered). The fixed sleeve is deliberate:
equal-weighting open positions would silently reinvest skipped cash into
the survivors and hide exactly the drag this suite measures. The cost is
that dip lines sit mostly in cash, so their levels aren't comparable to
the fully invested buy-and-hold and VOO lines — only the gaps between dip
lines mean anything. Skip-2-of-3 ends at $2.33 vs buy-all $3.21.

| Line | CAGR full | CAGR OOS | Beta full/OOS | Alpha full/OOS (ann., rf=0) |
|---|---:|---:|---|---|
| Buy all dips | +11.23% | +10.54% | 0.466 / 0.523 | +4.27% / +4.71% |
| Skip strict | +10.58% | +10.52% | 0.451 / 0.522 | +3.86% / +4.70% |
| Skip 2-of-3 | +8.03% | +9.70% | 0.316 / 0.421 | +3.31% / +4.90% |
| Widening only (H-004) | +8.52% | +7.62% | 0.300 / 0.215 | +4.01% / +5.06% |
| Buy-and-hold universe | +20.97% | +16.03% | 0.969 / 0.908 | +6.34% / +6.16% |
| VOO | +14.06% | +10.07% | 1.0 / 1.0 | — |

## Caveats

- **Effective sample is far below n.** OOS 2-of-3 dips are 53 entries in
  about a dozen clusters, 33 of them in 2022; IS warning entries are
  mostly three crashes. Bootstrap P treats entries as independent, so
  it's an upper bound on confidence, and even that bound doesn't support
  the warning.
- **One macro era OOS, thin BTC IS.** 2022-2026 has no 2008-type credit
  crisis, which is arguably the regime Joe's composite is built for.
  BTC-USD starts 2014-09-17 and pre-2017 BTC was a thin market. A warning
  that only pays in a real liquidity crisis can't be confirmed or fully
  refuted on this history — but it also can't be advised on, and the
  burden of proof sits with the gate.
- **Cash earns 0%.** T-bill yield on skipped cash would shrink the skip
  penalty by roughly 1pp at 126d in OOS rates, not reverse it
  (penalty was 1.51pp pooled, 4.25pp inside widening).
- Hindsight 30-name universe, entry at the crossing close (dip-regime-gates
  convention, signal known at that close), 5bps, credit is the HYG/LQD
  price proxy, DX-Y.NYB is the ICE dollar index, KRE/SPY adjusted closes.
  Trial count and the no-winner-selection disclosure are in the
  pre-declaration above; every cell is in `results.json`.
- Audit: a second code path (raw loops, no shared helpers) recomputed
  strict and 2-of-3 ON/OFF at OOS 63/126d and IS 63d — exact match on n,
  median and mean. Output in `log`.
- Evidence only, no buy/sell advice. What it settles is narrow: this
  composite, at these pre-declared thresholds, doesn't improve the dip
  rule and doesn't beat H-004.

Run: `python3 test.py` (yfinance; caches prices in /tmp).
