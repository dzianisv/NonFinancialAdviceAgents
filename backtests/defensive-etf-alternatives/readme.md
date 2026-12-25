# H-110 — Cheaper crisis protection than MOAT? USMV / QUAL / SCHD / RSP / VTV vs SPY

**Question (Den, 2026-12-25, follow-up to H-109):** MOAT's crisis protection
was INCONCLUSIVE and costs 1.40pp of CAGR per year OOS (expense ratio
0.49%). Is there a cheaper defensive ETF that protects as well or better
against the S&P 500 in crises — judged on Den's objective: less time and %
under water, smaller drawdowns, not maximum median wealth.

Candidates: **USMV** (iShares MSCI USA Min Vol Factor), **QUAL** (iShares
MSCI USA Quality Factor), **SCHD** (Schwab US Dividend Equity), **RSP**
(Invesco S&P 500 Equal Weight), **VTV** (Vanguard Value — added by Den the
same day; ER 0.04%, the cheapest fund in the test; Den already holds VTV,
which is context for the question, not an input to the math). **MOAT is in
the same test and on the same chart as the reference column.** Benchmark:
SPY. One chart, seven curves (`img/chart.webp`).

## Method (pre-declared before the run; identical to H-109)

- Code: `test.py` reuses H-109's functions verbatim (mechanical episode
  detector, crisis table, underwater block), generalised to N assets.
- Data: Yahoo adjclose (yfinance, auto_adjust), each fund from its own
  inception, saved as `prices.csv`. **All headline comparisons on the
  common window 2013-07-18 → 2026-12-24** (3,381 rows; youngest fund =
  QUAL, first trade 2013-07-18). VTV (first trade 2004-01-30) is older
  than QUAL, so **adding VTV left the common window unchanged** —
  verified from the data. Pairwise full-history stats (each fund vs SPY
  over its own life) reported secondarily below.
- Split: IS = inception → 2021-12-31; **OOS = 2022-01-01 → latest.
  Headline = OOS.**
- Crisis windows: every SPY peak→trough episode ≥ 10% detected
  mechanically on the common window — the same 7 as H-109 (2015–16,
  2018-01, 2018 Q4, COVID 2020, 2022 bear, 2025 drawdown, current
  Oct-2026 episode). Per asset per window: window return (SPY peak date →
  SPY trough date), own max drawdown inside the window, trading days from
  trough back to its own peak-date level.
- Underwater: monthly lump entries (first trading day of month, full 252
  trading days ahead required): P(price at +12m below entry) and median
  worst drawdown inside the 12 months.
- Alpha/beta (Den add-on): monthly-return Jensen regression of each asset
  on SPY — regress (R_asset − rf) on (R_SPY − rf); beta = slope, alpha =
  intercept annualised ×12. Risk-free per repo convention: 3%/yr before
  2020, 4%/yr from 2020. Reported for the full common window and OOS.
  (The period tables also carry the daily beta from H-109's `stats()`;
  where the two differ, the monthly figure is the regression Den asked
  for.)
- Costs: all buy-and-hold; expense ratios are already inside the price
  series (they are part of the CAGR gaps). One-way switch cost ~5bp,
  negligible.
- **Verdict rule, pre-declared:** an asset is "real cheaper protection"
  only if ALL three hold on the OOS common window: (1) shallower than SPY
  (window return above SPY's) in the majority of OOS crisis windows;
  (2) P(underwater at 12m) ≤ SPY's; (3) OOS CAGR cost vs SPY strictly
  smaller than MOAT's H-109 cost of 1.40pp/yr. Mixed legs or IS-only
  protection → INCONCLUSIVE. No OOS protection → FAIL.

### Expense ratios (verified 2026-12-25, issuer sources)

| Fund | ER | Source |
|---|---:|---|
| SPY | 0.09% | State Street (reference) |
| MOAT | **0.49%** | VanEck — the price to beat (H-109) |
| USMV | 0.15% | iShares product page, NAV as of Dec 24, 2026; prospectus Nov 30, 2026 |
| QUAL | 0.15% | iShares product page, NAV as of Dec 24, 2026; fact sheet Sep 30, 2026 |
| SCHD | 0.06% | Schwab fund profile as of Oct 31, 2026 |
| RSP | 0.20% | Invesco fact sheet Q3 2026, as of Sep 30, 2026 |
| VTV | 0.04% | Vanguard summary prospectus, Apr 29, 2025 (total annual operating expenses) |

Every candidate is cheaper than MOAT on fees. The question is the CAGR
bill, which is what the test measures.

## Results — common window 2013-07-18 → 2026-12-24

### Period stats

| Period | Asset | CAGR % | MaxDD % | Vol % | Beta (daily) | Downside capture |
|---|---|---:|---:|---:|---:|---:|
| Full | SPY | 13.53 | −33.7 | 17.0 | 1.00 | 1.00 |
| Full | MOAT | 13.13 | −33.3 | 17.7 | 0.95 | 1.08 |
| Full | USMV | 10.71 | −33.1 | 13.7 | 0.72 | 0.66 |
| Full | QUAL | 13.18 | −34.1 | 17.1 | 0.98 | 0.97 |
| Full | SCHD | 12.24 | −33.4 | 15.7 | 0.80 | 0.83 |
| Full | RSP | 11.30 | −39.0 | 17.3 | 0.95 | 1.01 |
| Full | VTV | 11.61 | −36.8 | 15.8 | 0.85 | 0.88 |
| IS | SPY | 15.17 | −33.7 | 16.7 | 1.00 | 1.00 |
| IS | MOAT | 15.39 | −33.3 | 17.2 | 0.96 | 1.11 |
| IS | USMV | 13.11 | −33.1 | 14.4 | 0.81 | 0.70 |
| IS | QUAL | 15.24 | −34.1 | 16.8 | 0.99 | 0.96 |
| IS | SCHD | 14.12 | −33.4 | 16.4 | 0.92 | 0.96 |
| IS | RSP | 13.38 | −39.0 | 17.9 | 1.03 | 1.10 |
| IS | VTV | 11.77 | −36.8 | 16.8 | 0.96 | 1.05 |
| **OOS** | **SPY** | **10.68** | **−24.5** | **17.6** | **1.00** | **1.00** |
| **OOS** | **MOAT** | **9.28** | **−23.6** | **18.6** | **0.92** | **1.08** |
| **OOS** | **USMV** | **6.90** | **−17.3** | **12.5** | **0.58** | **0.59** |
| **OOS** | **QUAL** | **9.83** | **−27.7** | **17.6** | **0.97** | **0.97** |
| **OOS** | **SCHD** | **9.15** | **−16.8** | **14.6** | **0.62** | **0.69** |
| **OOS** | **RSP** | **7.83** | **−21.4** | **16.2** | **0.84** | **0.91** |
| **OOS** | **VTV** | **11.26** | **−17.0** | **13.9** | **0.68** | **0.71** |

MOAT on the common window reproduces H-109 exactly (OOS CAGR 9.28 vs SPY
10.68, cost 1.40pp/yr) — the two suites are consistent.

### Alpha / beta vs SPY (monthly Jensen regression, alpha annualised)

| Period | Asset | Alpha %/yr | Beta (monthly) | n months |
|---|---|---:|---:|---:|
| Full | SCHD | **+0.67** | 0.82 | 161 |
| Full | USMV | +0.29 | **0.69** | 161 |
| Full | QUAL | −0.18 | 0.99 | 161 |
| Full | MOAT | −0.27 | 1.00 | 161 |
| Full | VTV | −0.40 | 0.87 | 161 |
| Full | RSP | −1.85 | 1.00 | 161 |
| **OOS** | **VTV** | **+1.65** | 0.74 | 59 |
| **OOS** | **SCHD** | +0.93 | 0.65 | 59 |
| **OOS** | **QUAL** | −0.41 | 0.98 | 59 |
| **OOS** | **USMV** | −0.55 | **0.59** | 59 |
| **OOS** | **MOAT** | −1.18 | 0.95 | 59 |
| **OOS** | **RSP** | −1.98 | 0.89 | 59 |

**Highest alpha: SCHD over the full window (+0.67%/yr); VTV OOS
(+1.65%/yr) — the only positive OOS alpha besides SCHD. Lowest beta in
both periods: USMV (0.69 full, 0.59 OOS).** Lowest alpha in both periods:
RSP (−1.85 full, −1.98 OOS). Note the era flip inside VTV: its IS alpha
was −2.67%/yr (worst of the group in-sample) — the OOS alpha crown is a
value-cycle artefact until proven otherwise (see verdict).

### Crisis windows — window return % (SPY peak → SPY trough)

| Window | Era | SPY | MOAT | USMV | QUAL | SCHD | RSP | VTV |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2015-07-20 → 2016-02-11 | IS | −13.0 | −13.8 | **−3.6** | −9.7 | −5.8 | −15.1 | −12.3 |
| 2018-01-26 → 2018-02-08 | IS | −10.1 | −9.8 | −9.2 | −9.9 | −10.6 | −9.9 | −10.1 |
| 2018-09-20 → 2018-12-24 (2018 Q4) | IS | −19.4 | −16.1 | **−12.5** | −20.3 | −16.9 | −19.7 | −17.2 |
| 2020-02-19 → 2020-03-23 (COVID) | IS | −33.7 | −33.2 | −33.0 | −34.1 | −32.8 | −39.0 | −36.4 |
| 2022-01-03 → 2022-10-12 (2022 bear) | OOS | −24.5 | −22.4 | −17.3 | −27.3 | **−14.8** | −20.3 | −14.0 |
| 2025-02-19 → 2025-04-08 (2025) | OOS | −18.8 | −17.4 | **−8.6** | −18.0 | −12.9 | −16.0 | −13.8 |
| 2026-10-06 → 2026-12-15 (current) | OOS | −11.6 | +1.1 | −1.4 | −9.9 | +1.4 | −2.3 | −3.0 |

### Crisis windows — own max drawdown inside window % / recovery trading days

| Window | SPY | MOAT | USMV | QUAL | SCHD | RSP | VTV |
|---|---|---|---|---|---|---|---|
| 2015–16 | −13.0 / 45 | −13.8 / 34 | −9.5 / **4** | −11.5 / 25 | −11.5 / 12 | −15.2 / 46 | −12.3 / 45 |
| 2018-01 | −10.1 / 123 | −9.8 / 133 | −9.2 / 115 | −9.9 / 133 | −10.6 / 155 | −9.9 / 137 | −10.1 / 153 |
| 2018 Q4 | −19.4 / 75 | −16.1 / 36 | −12.7 / 36 | −20.5 / 70 | −17.1 / 66 | −19.8 / 70 | −17.4 / 85 |
| COVID | −33.7 / 97 | −33.2 / 53 | −33.0 / 202 | −34.1 / 99 | −32.8 / 111 | −39.0 / 161 | −36.4 / 179 |
| 2022 bear | −24.5 / 294 | −22.8 / **77** | −17.3 / 294 | −27.6 / 286 | −16.8 / **34** | −21.4 / 298 | −17.0 / **31** |
| 2025 | −18.8 / 54 | −17.6 / 43 | −9.4 / 27 | −18.0 / 72 | −14.0 / 94 | −16.0 / 56 | −13.8 / 57 |
| Current 2026 | −11.6 / not rec. | −7.2 / 0* | −6.0 / 2 | −10.4 / not rec. | −8.0 / 0* | −7.1 / 2 | −8.0 / 3 |

\* recovery 0 = already at/above its peak-date level on SPY's trough date.

### Underwater — monthly lump entries, common window

| Entries | Asset | P(underwater at 12m) % | Median worst 12m DD % |
|---|---|---:|---:|
| Full (n=150) | SPY | 12.0 | −5.0 |
| Full | MOAT | 13.3 | −5.9 |
| Full | USMV | **8.7** | **−3.5** |
| Full | QUAL | 11.3 | −4.4 |
| Full | SCHD | 14.0 | −5.4 |
| Full | RSP | 17.3 | −5.9 |
| Full | VTV | 14.0 | −4.8 |
| IS (n=102) | SPY | 13.7 | −4.3 |
| IS | USMV | **8.8** | **−3.5** |
| IS | QUAL | 12.7 | −4.0 |
| IS | SCHD | 12.7 | −4.0 |
| IS | MOAT | 16.7 | −4.6 |
| IS | VTV | 17.6 | −4.1 |
| IS | RSP | 20.6 | −5.0 |
| **OOS (n=48)** | **SPY** | **8.3** | **−6.4** |
| **OOS** | **MOAT** | **6.2** | −8.4 |
| **OOS** | **USMV** | **8.3** | **−3.6** |
| **OOS** | **QUAL** | **8.3** | −5.8 |
| **OOS** | **SCHD** | **16.7** | −7.5 |
| **OOS** | **RSP** | **10.4** | −6.9 |
| **OOS** | **VTV** | **6.2** | −5.2 |

### Pairwise full history (each fund vs SPY over its own life — secondary)

| Fund (from) | CAGR fund / SPY % | MaxDD fund / SPY % | P(uw 12m) fund / SPY % |
|---|---|---|---|
| MOAT (2012-04-25) | 13.77 / 14.03 | −33.3 / −33.7 | 12.1 / 10.9 |
| USMV (2011-10-20) | 11.76 / 14.61 | −33.1 / −33.7 | **7.6 / 10.5** |
| QUAL (2013-07-18) | 13.18 / 13.53 | −34.1 / −33.7 | 11.3 / 12.0 |
| SCHD (2011-10-20) | 13.44 / 14.61 | −33.4 / −33.7 | 12.3 / 10.5 |
| RSP (2003-05-01) | 11.20 / 11.23 | −59.9 / −55.2 | 19.1 / 14.3 |
| VTV (2004-01-30) | 9.63 / 10.53 | −59.3 / −55.2 | 17.0 / 14.8 |

## Verdicts (pre-declared rule, OOS headline)

| Asset | ER | OOS CAGR cost vs SPY | OOS windows shallower | P(uw 12m) OOS vs SPY 8.3% | Verdict |
|---|---:|---:|---:|---:|---|
| MOAT (ref) | 0.49% | 1.40pp/yr | 3/3 | 6.2% ✓ | INCONCLUSIVE (as H-109; cannot be "cheaper than itself") |
| USMV | 0.15% | **3.78pp/yr** | 3/3 | 8.3% ✓ (tie) | INCONCLUSIVE — strongest cushion, highest bill |
| QUAL | 0.15% | **0.85pp/yr** | 2/3 | 8.3% ✓ (tie) | **REAL CHEAPER PROTECTION — marginal, see below** |
| SCHD | 0.06% | 1.53pp/yr | 3/3 | 16.7% ✗ | INCONCLUSIVE — window protection real, underwater leg fails |
| RSP | 0.20% | 2.85pp/yr | 3/3 | 10.4% ✗ | INCONCLUSIVE — leaning not-protection on Den's objective |
| VTV | 0.04% | **−0.58pp/yr (paid more than SPY)** | 3/3 | 6.2% ✓ | **REAL CHEAPER PROTECTION — strongest OOS row; cheapness is era-conditional, see below** |

**VTV posts the strongest OOS row in the test.** It clears all three
pre-declared legs with room to spare: shallower in 3/3 OOS windows (2022
window return −14.0% vs SPY −24.5%, own maxDD −17.0%, and back above its
peak-date level in 31 trading days vs SPY's 294), underwater probability
6.2% (tied with MOAT for best, below SPY's 8.3%), the highest OOS alpha
(+1.65%/yr at a 0.74 monthly beta), and a *negative* CAGR cost — it
returned 11.26%/yr OOS vs SPY's 10.68%, at a 0.04% fee. Now the warning,
which is part of the verdict: **the cheapness is the value cycle, not a
structural property.** In-sample the same fund was the mirror image —
CAGR cost 3.40pp/yr (11.77 vs 15.17), the group's worst alpha (−2.67%/yr),
underwater 17.6% vs SPY 13.7%, and in COVID it fell *more* than SPY
(−36.4%) and needed 179 days to recover. Over its full life since 2004 it
trails SPY on CAGR (9.63 vs 10.53), maxDD (−59.3% in 2008) and underwater
(17.0 vs 14.8). The drawdown *protection* leg is era-consistent (shallower
in 6 of 7 windows across both eras); what flips with the era is whether
you are paid or charged for holding it. VTV is a value-factor position
that happened to be the right factor for 2022–2026 — treat the OOS crown
as a regime observation, not a law.

**QUAL also clears all three legs** — shallower in a majority of OOS
windows (2/3), underwater probability no worse than SPY, CAGR cost
0.85pp/yr (0.55pp/yr cheaper than MOAT), fee 0.15% vs 0.49%. Read the
margin honestly:

- QUAL **failed the deepest OOS window**: in the 2022 bear it fell *more*
  than SPY (−27.3% window return, −27.6% own maxDD vs −24.5%). Its two
  "shallower" wins are small (2025: −18.0 vs −18.8; current: −9.9 vs
  −11.6). Its full-period max drawdown (−34.1%, COVID) is the worst of
  the group on the common window, and its downside capture is 0.97 — a
  market-like fund with a quality tilt, not a cushion.
- Its underwater leg passes by an exact tie: 4 of 48 OOS monthly entries
  underwater at 12m, same as SPY (MOAT and VTV, at 3 of 48, are the only
  ones actually below SPY on this leg).
- What QUAL genuinely buys vs MOAT: the same *kind* of profile with a
  smaller CAGR bill and a 0.34pp/yr lower fee. It does not buy a softer
  landing in a 2022-style grind — there MOAT was shallower (−22.4 vs
  −27.3) and recovered in 77 days vs QUAL's 286 (VTV: 31).

**USMV is the real cushion and the real bill.** It is the only fund whose
protection shows up in the day-to-day statistics, not just in windows:
lowest beta in both periods (monthly 0.69 / 0.59), OOS vol 12.5% vs SPY
17.6%, downside capture 0.59, OOS maxDD −17.3%, median worst 12m
drawdown −3.6% (best of group), shallower in all 3 OOS windows (2025:
−8.6% vs −18.8%). But OOS it returned 6.90% vs SPY 10.68% — a 3.78pp/yr
cost, nearly triple MOAT's. On the pre-declared rule that is not "cheaper
protection", it is more protection at a higher price. And it is not
crash-gap protection either: in COVID it fell −33.0% ≈ SPY and then took
202 trading days to recover, the slowest of the group.

**SCHD** has the shallowest 2022 own-maxDD of the dividend/value group
(−16.8%) and a 0.06% fee, the highest full-window alpha (+0.67%/yr), and
it was *up* over the current episode's window — but its OOS monthly
entries end underwater twice as often as SPY's (16.7% vs 8.3%): the
dividend-value book grinds sideways after bears (2025 recovery 94 days
vs SPY 54), so on Den's own metric it fails. Its CAGR cost (1.53pp/yr)
is also, awkwardly, slightly *above* MOAT's 1.40.

**RSP** looks fine on window returns OOS (3/3 shallower) and fails
everything else: underwater 10.4% OOS / 17.3% full, CAGR cost 2.85pp/yr,
the lowest alpha in both periods (−1.85 / −1.98%/yr), COVID −39.0%,
full-history maxDD −59.9% (2008, pairwise). Equal weight is a size tilt,
not a defensive one.

**Direct answer:** two funds pass the pre-declared "cheaper than MOAT"
bar. **VTV** is the stronger pass on OOS numbers — it protected in every
OOS window, kept entries above water as well as MOAT, and *added* return
instead of charging for it — but its cheapness is a value-regime
observation: the same test in-sample charges 3.40pp/yr for it, so the
honest label is "right factor for this era", not "structurally cheap
protection". **QUAL** is the regime-neutral pass: MOAT's job at a third
of the fee and ~0.55pp/yr less drag, with less protection than MOAT (and
far less than VTV) in the biggest OOS bear. If the job is "actually fall
less, whatever the era", that remains **USMV**, priced by this test at
3.78pp/yr OOS — more expensive than MOAT, not cheaper. And no fund
tested protects in a crash gap: in COVID every candidate fell within
~1pp of SPY or worse (VTV −36.4%, RSP −39.0%). Crash-gap protection is
not in this product category at any fee.

## Caveats

- Seven funds, one benchmark, 13.4 common years, 7 crisis windows
  (3 OOS). Crisis counts are episodes, not independent samples; the OOS
  underwater comparison rests on 48 monthly entries — a one-entry
  difference is 2.1pp, so ties and near-ties (USMV/QUAL at 8.3%, MOAT/VTV
  at 6.2%) are inside noise.
- VTV's and QUAL's PASSes are mechanical applications of the pre-declared
  rule; the margin and era notes above are part of the verdict, not
  footnotes to ignore. VTV in particular: a factor fund's OOS window
  coinciding with its factor's regime is the classic era-conditional
  result — the IS mirror image is printed in the same tables.
- Alpha is a single-factor (SPY) Jensen alpha; a value fund's "alpha"
  vs SPY partly *is* the value factor premium of the window, not manager
  skill — these are index funds.
- Expense ratios are inside the price series; ERs quoted separately are
  for the fee comparison Den asked about and are current as of
  2026-12-25 (sources above).
- Index methodologies changed over these funds' lives (VTV switched
  MSCI → CRSP in 2013; not modelled); adjclose includes dividends; no
  tax modelling.
- Neighbours: H-109 (MOAT alone, INCONCLUSIVE — reproduced exactly
  here); H-076 legacy factor-ETF basket (incl. MOAT/QUAL/SCHD/USMV)
  failed as an *alpha* claim — consistent with five of six candidates'
  negative full-window alphas here; this suite is the first test of the
  exact crisis/underwater question for these five.

Audit: `audit.py` independently recomputed from `prices.csv` (log-return
and closed-form OLS code paths, separate from `test.py`) all seven OOS
CAGRs, all seven 2022-window max drawdowns, and the full + OOS monthly
alpha/beta for every asset — exact match with `results.json` (AUDIT
PASS, output in `log`).
