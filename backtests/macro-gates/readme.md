# Macro gates — DXY, credit levels, Weinstein gaps, breadth/trend

Run Dec 17, 2026 (Den: "include dxy indicator, credit cycle,
weinstein, options, dca into voo, lump sump into voo in different
times, dip buying on credit widening, etc." — options/valuation are
other suites).

**Verdict, plain: nothing new survives. Credit widening (HYG/LQD 21d
down, Dec 16) is still the only dip modifier with evidence. Of 24 new
gate splits mined here, the median gate changed the OOS 126d median by
+0.26pp — i.e. the typical indicator is
noise — and every pretty-looking winner is one macro episode wearing
an indicator's clothes (yield-curve inversion = Oct 2022–2025, fed
hiking = 2022–23 only, DXY spike+widening = 20 of 22 entries in
2022–23). A winner from mining 24 gates is not a discovery; this
suite found none that clears the bar declared before the run.**

## Trial honesty

N = 24 new splits in family A (primary 126d; 63d secondary) + the
same gates on monthly VOO (family B) + Faber/slices (family C).
Reference rows (credit widening, VIX>30) excluded from N. Expected
false positives at p<0.05 in family A alone: ~1.2;
Bonferroni bar p<0.0021. Predeclared survival bar (in
test.py docstring, before results): OOS ON > base, IS direction
agrees, p survives Bonferroni, OOS n>=20, not one sub-period.
Entry-bootstrap p ignores clustering (322 OOS entries in
49 months), so p is optimistic — another reason
the bar has five legs, not one.

## A. Gates on first -20% dip entries (126d, sorted by OOS ON)

Base ungated: OOS n=322 median +14.95%
(random-day +8.20%, P=1.0);
IS n=516 +16.29%. 30 names, 5bps, history
2010+ (extended vs dip-regime-gates' 12y; their credit-widening
result replicates exactly: 141/+23.24%). ON side fixed a priori
(stress-bounce for stress markers, book direction for trend markers).

| Gate ON | OOS n/med% | OFF | p(ON>OFF) | IS n/med% | IS OFF | 63d OOS |
|---|---|---|---|---|---|---|
| curve_inverted | 136/+25.80 | +6.00 | 0.0 | 24/+16.16 | +16.29 | +14.74 |
| ig_oas_widening21 | 75/+25.04 | +12.73 | 0.0362 | 0/— | — | +13.79 |
| hy_oas_widening21 | 79/+24.62 | +13.66 | 0.0745 | 0/— | — | +14.06 |
| hy_oas_ge4 | 19/+23.99 | +20.10 | 0.364 | 0/— | — | +13.84 |
| _ref_credit_widening | 141/+23.24 | +8.41 | 0.0 | 368/+17.22 | +15.08 | +13.81 |
| dxy_spike_and_widening | 22/+20.18 | +14.55 | 0.022 | 149/+20.60 | +14.81 | +14.39 |
| dxy_up_and_widening | 48/+18.91 | +14.17 | 0.024 | 257/+18.54 | +14.81 | +12.01 |
| fed_hiking | 121/+17.27 | +11.15 | 0.0027 | 63/+12.17 | +17.09 | +9.46 |
| dxy_below200d | 108/+16.60 | +12.22 | 0.0257 | 122/+12.60 | +18.35 | +12.01 |
| spy_below200d | 171/+16.05 | +13.53 | 0.0935 | 262/+20.60 | +12.60 | +8.03 |
| baa_widening21 | 176/+15.51 | +12.97 | 0.1505 | 324/+16.82 | +15.15 | +9.14 |
| _ref_vix_gt30 | 64/+15.38 | +14.82 | 0.3312 | 160/+25.92 | +13.39 | +11.30 |
| breadth_washed_lt40 | 100/+15.21 | +14.82 | 0.3362 | 162/+26.14 | +13.06 | +9.13 |
| weinstein_4to1 | 61/+14.92 | +14.98 | 0.5242 | 59/+15.14 | +16.61 | +2.54 |
| breadth_strong_ge70 | 45/+14.92 | +14.98 | 0.536 | 155/+12.72 | +18.74 | +10.01 |
| weinstein_slope_up | 201/+14.53 | +15.32 | 0.7192 | 362/+14.82 | +20.16 | +8.73 |
| curve_uninverting | 67/+13.79 | +15.01 | 0.6637 | 94/+39.94 | +13.70 | +11.61 |
| dxy_spike | 75/+13.69 | +15.23 | 0.7192 | 179/+20.01 | +14.35 | +13.69 |
| dxy_up21 | 149/+12.63 | +16.64 | 0.954 | 324/+16.82 | +15.24 | +7.89 |
| unrate_rising | 51/+10.58 | +15.96 | 0.9968 | 34/+23.61 | +15.92 | +11.40 |
| fed_cutting | 47/+9.95 | +15.35 | 0.972 | 98/+36.84 | +13.70 | +8.03 |
| dxy_up63 | 166/+8.86 | +20.93 | 1.0 | 371/+17.99 | +12.89 | +4.88 |
| sahm_triggered | 2/-29.38 | +14.99 | None | 79/+15.88 | +16.38 | -13.05 |
| hy_oas_ge5 | 0/— | +20.14 | None | 0/— | — | — |
| hy_oas_ge6 | 0/— | +20.14 | None | 0/— | — | — |
| baa_spread_ge2.5 | 0/— | +14.95 | None | 347/+18.16 | +13.18 | — |

Reading the top rows:

- **Curve inverted (+25.80%, p=0.0) fails the bar.** IS direction
  does not agree (24 entries, +16.16 vs OFF +16.29 — the brief 2019
  inversion), and OOS "inverted" is a single episode
  (2022-10-27..2025-08-06, 84/136 entries also credit-widening).
  It selects "bear-market bottom into AI bull," not a repeatable
  state. One inversion OOS + one brief IS = n_episodes ~1.5.
- **Real HY/IG OAS widening (+24.62/+25.04%) corroborates credit
  direction, nothing more.** ICE OAS on FRED is capped at
  2023-12-18+ (licensing; verified Dec 17), so there is no IS at
  all and ON/OFF is a 2024–26 slice. HY OAS >=4% fired in exactly 1
  month (19 entries); >=5%/>=6% never fired in available data.
  Level thresholds 4/5/6 are UNTESTABLE with free data. The
  long-history real spread, Moody's Baa-10y, is weaker than the
  HYG/LQD proxy (widening +15.51 vs base +14.95, p=0.15; >=2.5pp
  has zero OOS entries — spreads never got wide this era).
- **DXY: no gate.** Rising dollar hurts OOS (up63 +8.86 vs OFF
  +20.93) after helping IS (+17.99 vs +12.89) — a sign flip, the
  classic mined-noise signature. Spike (IS 80th pct, +1.34%/21d)
  alone: +13.69, below base. Spike+widening +20.18 is *worse* than
  widening alone (+23.24) and keeps 22/322 entries, 20 in 2022–23.
  Adding DXY to credit widening subtracts.
- **Weinstein gaps: nothing.** Stage 4->1 transition +14.92 ≈ base
  (IS also flat); 30-week MA slope up +14.53, IS opposite. Market
  stage at dip entry was already tested Dec 16 (no consistent gate)
  and stage timing failed the powered weinstein suite. Three
  independent misses: Weinstein is description, not a dip gate.
- **Breadth/trend: IS-strong, OOS-dead.** Washed-out breadth (<40%
  of 100 names above 200d) IS +26.14 vs +13.06, OOS +15.21 ≈ base.
  SPY below 200d same pattern (+20.60 IS, +16.05 OOS, p=0.09).
  Stress markers worked when stress resolved into a long bull;
  credit *direction* is the one that kept working.
- **Labor: untestable OOS.** Sahm >=0.5 (publication-lagged 45d)
  has 2 OOS entries; unemployment rising is OOS-negative
  (+10.58), IS-positive. Fed cutting: IS +36.84 (2020), OOS +9.95.
  Every labor/policy row is one episode per split.

Sub-period check (126d ON medians; base 2022–23 +12.57, 2024–25
+24.92, 2026 +11.15): credit widening +22.24/+30.31/+7.79 (beats
base in the two powered periods, 2026 n=10 below); curve inverted
+20.66/+28.35/0 entries; fed hiking exists only in 2022–23.

## B. Monthly VOO purchases (DCA tilt), 252d

Base monthly buy: OOS n=48
+18.47%, IS n=136
+14.54%. No gate justifies tilting the
monthly buy: the two p<0.01 OOS rows (DXY below 200d +24.62, curve
inverted +21.99) are flat-to-negative IS and are the same 2022–25
episode; credit widening itself does nothing for unconditional
monthly VOO (+18.51 vs +18.19 — it gates *dips*, not calendar buys;
lump-vs-split's credit-accelerated split E already FAILed for the
same reason). 756d table in results.json: same conclusion.

| Gate ON | OOS n/med% | OFF | p | IS n/med% | IS OFF |
|---|---|---|---|---|---|
| curve_inverted | 31/+21.99 | +13.42 | 0.0005 | 7/+16.37 | +14.50 |
| ig_oas_widening21 | 7/+17.14 | +18.92 | 0.758 | 0/— | — |
| hy_oas_widening21 | 10/+17.70 | +18.69 | 0.5955 | 0/— | — |
| hy_oas_ge4 | 0/— | +18.47 | None | 0/— | — |
| _ref_credit_widening | 16/+18.51 | +18.19 | 0.406 | 60/+13.67 | +16.36 |
| dxy_spike_and_widening | 3/+18.15 | +18.69 | None | 23/+10.50 | +14.65 |
| dxy_up_and_widening | 3/+18.15 | +18.69 | None | 36/+13.84 | +14.87 |
| fed_hiking | 17/+22.22 | +17.14 | 0.1165 | 10/+13.54 | +15.08 |
| dxy_below200d | 19/+24.62 | +15.27 | 0.0 | 51/+13.90 | +14.64 |
| spy_below200d | 11/+15.27 | +19.78 | 0.9493 | 16/+18.91 | +13.84 |
| baa_widening21 | 23/+17.14 | +20.11 | 0.9237 | 60/+14.04 | +15.27 |
| _ref_vix_gt30 | 3/+0.05 | +18.76 | None | 10/+24.35 | +14.05 |
| breadth_washed_lt40 | 8/+12.57 | +19.94 | 0.9988 | 8/+26.25 | +14.05 |
| weinstein_4to1 | 8/+22.23 | +17.92 | 0.0688 | 13/+14.50 | +14.57 |
| breadth_strong_ge70 | 22/+18.92 | +18.20 | 0.4308 | 96/+13.51 | +17.64 |
| weinstein_slope_up | 36/+19.46 | +14.58 | 0.0673 | 119/+13.90 | +19.29 |
| curve_uninverting | 7/+16.40 | +18.69 | 0.6793 | 10/+27.99 | +14.39 |
| dxy_spike | 11/+19.78 | +18.26 | 0.2767 | 34/+13.30 | +14.61 |
| dxy_up21 | 22/+16.94 | +18.96 | 0.8127 | 69/+13.81 | +15.45 |
| unrate_rising | 10/+18.92 | +18.20 | 0.4293 | 9/+36.32 | +14.27 |
| fed_cutting | 8/+17.45 | +18.47 | 0.7428 | 9/+23.64 | +14.21 |
| dxy_up63 | 30/+15.70 | +24.62 | 1.0 | 74/+14.58 | +14.39 |
| sahm_triggered | 2/+19.63 | +18.20 | None | 12/+30.43 | +14.05 |
| hy_oas_ge5 | 0/— | +18.47 | None | 0/— | — |
| hy_oas_ge6 | 0/— | +18.47 | None | 0/— | — |
| baa_spread_ge2.5 | 0/— | +18.47 | None | 71/+17.03 | +12.95 |

## C. Faber trend + lump-sum slices lump-vs-split lacked

Faber 10-month MA (The Ivy Portfolio, SPY vs cash 0%, monthly,
1993-10+, 47 switches): full CAGR 9.02%
vs SPY 10.41%, maxDD -23.2% vs
-50.8%. OOS it was a disaster as return strategy:
2.11% vs SPY 9.32% (whipsawed out
of the 2022–23 recovery), and it did not even cut OOS drawdown much
(-18.9% vs -20.2%). Trend
following's proven product is 2008-type insurance; this era had no
2008, so the premium showed up as pure drag.

SPY monthly starts 1994+ (lump-vs-split had VOO 2010+ drawdown/
credit/episode slices — lump wins median, split = insurance — cited,
not rerun; these are the missing slices, longer history):

| Slice | 12m n/med% | p10 | 36m n/med% | 36m win |
|---|---|---|---|---|
| all_months | 383/+14.56 | -11.86 | 359/+40.42 | 83.6% |
| ath_within1pct | 139/+14.52 | -0.64 | 128/+37.14 | 85.9% |
| dd_le_20 | 26/+19.17 | -12.35 | 26/+47.62 | 100.0% |
| dd_10_20 | 42/-2.37 | -26.85 | 42/+14.65 | 83.3% |
| recession_months_descriptive | 28/-16.46 | -37.24 | 28/+5.57 | 82.1% |

- **ATH starts are not bad starts** (12m +14.52 ≈ all months +14.56).
  Waiting because "it's at highs" has no support.
- **The bad slice is -10..-20%** (12m -2.37%): mid-fall months are
  often on the way to -30%. <=-20% months recovered every time at
  36m (26/26 positive) — but 26 clustered months = ~4 episodes.
- **Recession months are descriptive only** (NBER dates known
  6–12 months later; -16.46% at 12m is hindsight, not a gate).
  Nobody gets to buy "recession" in real time; Sahm above is the
  tradable version and it had no OOS power.

## NOT PURSUED, with reasons

ISM PMI (proprietary; FRED NAPM discontinued 2016, no free
point-in-time history), AAII sentiment (history paywalled), FINRA
margin debt (monthly, publication lag undocumented point-in-time,
nonstationary levels), HY OAS level thresholds (3y cap, above).
UUP not used: DTWEXBGS (2006+) is the cleaner dollar; UUP (2007+)
adds futures roll drag.

## Chart, beta/alpha

![Equity curves](img/chart.webp)

Dip portfolios: equal-weight open -20% positions held 126d, 5bps per
entry, cash 0% when flat. Gated CAGR 21.63%
full / 35.63% OOS vs ungated
21.52% / 27.01%,
30-name buy-hold EW 20.26% /
15.61%, VOO 13.4% /
9.52%. Beta vs VOO (rf=0): gated
1.089 full /
1.064 OOS; alpha
7.27%/yr /
22.01%/yr
(hindsight universe inflates alpha — universe tilt, not only skill).

## Method notes + OOS limits

Publication lags: FRED daily series lagged 1 observation; UNRATE
known 45 days after month start; Weinstein completed weeks only;
DXY spike threshold IS-only. IS entries purged where the forward
window crosses 2022. Breadth is a 100-name hindsight proxy, not
S&P % above 200d. OOS = one macro era (2022 bear, AI bull, no
2008-type crisis), entries cluster (effective n << entry n),
overlapping windows make p optimistic, one split = one draw —
exactly why one-episode gates above are rejected despite p=0.0.
Audit: independent recomputation matched exactly (base 322/+14.95,
widening 141/+23.24, curve inverted 136/+25.80). Evidence only, no
advice. Run: `python3 test.py` (needs yfinance/pandas/matplotlib).
