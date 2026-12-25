# H-109 — MOAT vs SPY: does the wide-moat ETF protect in crises?

**Question (Den, 2026-12-25):** MOAT didn't outperform the S&P 500, but it feels
like it protects better when bubbles pop. Would switching S&P 500 exposure to
MOAT be the better decision — judged on his objective: less time and % under
water, smaller drawdowns, not maximum median wealth.

**Identity, stated plainly:** Den dictated "MOD, ETF from Morningstar".
MOD is Modine Manufacturing, a single stock — not an ETF. The Morningstar
wide-moat ETF is **MOAT — VanEck Morningstar Wide Moat ETF** (inception
2012-04-24/25, tracks the Morningstar Wide Moat Focus Index, ~50–70 US
wide-moat names bought at attractive valuations, expense ratio ~0.49%).
MOAT is what is tested here.

## Method (pre-declared before the run)

- Data: Yahoo adjclose (yfinance, auto_adjust), MOAT + SPY, 2012-04-25 →
  2026-12-24 (3,689 rows), saved as `prices.csv`.
- Split: IS = inception → 2021-12-31; **OOS = 2022-01-01 → latest. Headline = OOS.**
- Crisis windows: every SPY peak→trough episode with drawdown ≥ 10%,
  detected mechanically from the data (not hand-picked). Window return is
  peak-date → trough-date for both assets; own max DD is each asset's worst
  drawdown inside the window; recovery = trading days from trough until the
  asset's close is back at its own peak-date level.
- Underwater: monthly lump entries (first trading day of each month, entries
  with a full 252 trading days ahead): P(price at +12m below entry) and median
  worst drawdown inside the 12 months.
- Costs: both assets are buy-and-hold, so no trading costs; a one-way switch
  SPY→MOAT costs ~5bp once — negligible against the annual figures below.
  Note MOAT's expense ratio (~0.49%) vs SPY/VOO (~0.03–0.09%) is already
  inside the price series — it is part of the CAGR gap.
- Benchmarks: SPY is the benchmark asset itself; buy-and-hold MOAT vs
  buy-and-hold SPY is the comparison. No random-day control — there is no
  timing rule here, only an asset choice.

## Results

### Crisis windows (peak → trough of SPY)

| Window | Era | SPY ret | MOAT ret | MOAT own maxDD | SPY own maxDD | Recovery td MOAT | Recovery td SPY |
|---|---|---:|---:|---:|---:|---:|---:|
| 2015-07-20 → 2016-02-11 | IS | −13.0% | −13.8% | −13.8% | −13.0% | 34 | 45 |
| 2018-01-26 → 2018-02-08 | IS | −10.1% | −9.8% | −9.8% | −10.1% | 133 | 123 |
| 2018-09-20 → 2018-12-24 (2018 Q4) | IS | −19.4% | −16.1% | −16.1% | −19.4% | 36 | 75 |
| 2020-02-19 → 2020-03-23 (COVID) | IS | −33.7% | −33.2% | −33.2% | −33.7% | 53 | 97 |
| 2022-01-03 → 2022-10-12 (2022 bear) | OOS | −24.5% | −22.4% | −22.8% | −24.5% | **77** | **294** |
| 2025-02-19 → 2025-04-08 (2025 drawdown) | OOS | −18.8% | −17.4% | −17.6% | −18.8% | 43 | 54 |
| 2026-10-06 → 2026-12-15 (current) | OOS | −11.6% | +1.1% | −7.2% | −11.6% | already above peak-date level at SPY trough | not recovered |

MOAT fell less in 6 of 7 windows (exception: 2015–16, by 0.8pp) and recovered
faster in 6 of 7. The current episode is the most lopsided: MOAT's own worst
drawdown was −7.2% vs SPY's −11.6%, and on SPY's trough date MOAT was already
above where it stood on SPY's peak date. But in the worst crash on record
(COVID) the protection was ~0.5pp — when everything gaps down together,
moats do not cushion the fall itself; the benefit shows up in the recovery.

### Period stats

| Period | MOAT CAGR | SPY CAGR | MOAT maxDD | SPY maxDD | MOAT vol | SPY vol | MOAT beta | MOAT downside capture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Full 2012–2026 | 13.77% | 14.03% | −33.3% | −33.7% | 17.5% | 16.7% | 0.95 | 1.10 |
| IS 2012–2021 | 16.10% | 15.73% | −33.3% | −33.7% | 16.9% | 16.3% | 0.97 | 1.14 |
| **OOS 2022–2026** | **9.28%** | **10.68%** | −23.6% | −24.5% | 18.6% | 17.6% | 0.92 | 1.08 |

Den's impression "didn't outperform" is right for the full period (−0.26pp/yr)
and clearly right OOS (**−1.40pp/yr**). In-sample MOAT was actually slightly
ahead (+0.37pp/yr) — the protection era flipped: what MOAT used to give for
free, it now charges for.

The counter-evidence is real: **downside capture is above 1.0 in every
period** (on an average SPY down month, MOAT falls ~8–14% *more* than SPY)
and MOAT's volatility is *higher* than SPY's in every period. The protection
is not month-to-month cushioning — it is concentrated in the big
peak-to-trough windows and, above all, in recovery speed.

### Underwater (Den's metric) — monthly lump entries

| Entries | P(underwater at 12m) MOAT | P(underwater at 12m) SPY | Median worst 12m DD MOAT | Median worst 12m DD SPY |
|---|---:|---:|---:|---:|
| Full (n=165) | 12.1% | 10.9% | −5.0% | −4.6% |
| IS (n=117) | 14.5% | 12.0% | −3.8% | −3.6% |
| **OOS (n=48)** | **6.2%** | **8.3%** | −8.4% | −6.4% |

OOS the underwater probability is lower for MOAT (3 of 48 entries vs 4 of 48 —
a one-entry difference, i.e. inside noise), the full-period and IS figures
are *worse* for MOAT, and the median worst 12-month drawdown is worse for
MOAT in every period. This leg does not carry the protection claim.

## Verdict

**TESTED INCONCLUSIVE — crisis-window protection real but small and
era-flipped; not a proven switch.**

- Pre-declared criteria were mechanically met OOS (MOAT shallower in 3/3 OOS
  crisis windows; OOS P(underwater 12m) lower) — but the underwater gap is
  one entry out of 48, and the same stats run the other way in-sample. That
  is not proof, it is a tendency.
- What is solid: in the three OOS crises MOAT lost 1.4–4.4pp less peak→trough
  (window return), its own drawdown in the current episode is −7.2% vs
  −11.6%, and it recovered dramatically faster in 2022 (77 vs 294 trading
  days back to the old peak) and faster in 6 of 7 windows overall.
- What it costs: **1.40pp of CAGR per year OOS** (0.26pp/yr over the full
  period). On the objective "avoid a year underwater", the 2022-style
  recovery speed is the one benefit that matches the objective — SPY lump
  entries in Jan 2022 spent ~14 months getting back to even; MOAT entries
  spent ~4.
- What it does not buy: protection in a true crash gap (COVID: −33.2% vs
  −33.7%), lower day-to-day/month-to-month downside (capture 1.08–1.14,
  vol above SPY), or a better chance of being above water 12 months after
  an average entry (full-period: worse).

**Direct answer:** switching the whole S&P 500 position to MOAT is not
proven worth it. You would pay ~1.4%/yr in the current era for shallower
drawdowns in slow bear markets and much faster recoveries — real, but worth
~2pp of depth in a 2022, ~0.5pp in a COVID. If the thing you fear is another
2022 (a long grind where SPY stays under water for over a year), MOAT's
recovery profile is the best evidence in its favour; if the thing you fear
is a sudden bubble pop, this test says MOAT falls with everything else.

## Caveats

- One fund, one benchmark, 14.7 years, 7 crisis windows (3 OOS). Crisis
  counts are episodes, not independent samples — treat gaps as tendencies.
- MOAT's index methodology and expense ratio are inside the price series;
  the fund changed index providers' construction details over its life
  (fund history, not modelled).
- Adjclose includes dividends for both; no tax modelling (a switch in a
  taxable account has its own cost not counted here).
- Neighbour in the ledger: H-076 (legacy factor-ETF basket incl. MOAT)
  failed as an *alpha* claim — consistent with the CAGR side of this test;
  this suite is the first test of the exact crisis/underwater question.

Audit: headline cells (full-period CAGRs 13.77/14.03; 2022 window −22.40/
−24.50, own maxDD −22.80/−24.50, recovery 77/294 td) recomputed from
prices.csv with an independent pandas script — exact match with results.json.
