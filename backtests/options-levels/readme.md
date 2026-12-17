# Options levels on real chains — straddle low, put wall, NEUTRAL verdict

**Verdict, Dec 17, 2026: the test WAS possible, and the options part adds
nothing.** The options-flow suite called the real straddle untestable on free
data. That was wrong — a free point-in-time chain archive with open interest
exists for SPY/QQQ/IWM back to 2008. On it, buying the straddle low or the
put wall beats buying on a random day, but a dumb fixed −4% dip line does
just as well, so the edge is dip-buying, not anything the chain knows. The
NEUTRAL/BULLISH/BEARISH verdict does not predict direction at all: BULLISH
was the worst bucket in both periods.

## Feasibility recheck — what free sources actually hold (checked Dec 17, 2026)

| Source | Point-in-time chains? | Open interest? | Depth | Cost |
|---|---|---|---|---|
| **Dubach archive, GitHub preservation mirror** (`anahatsingh-ui/options-dataset-hist`) | **Yes, EOD daily** | **Yes** | SPY/IWM 2008–2025, QQQ 2011–2025, 53M rows | Free, MIT |
| DoltHub `post-no-preference/options` | Yes, sampled (~2–4 expiries/day), ~1,500 names, 2019→ | **No** (schema read live: bid/ask/IV/greeks only) | 2019–present, weekly early | Free, no key; public SQL is slow and 504s |
| OptionsDX | Yes, EOD, 10 symbols incl. AAPL/NVDA/TSLA from 2016 | No OI column in US files | 2010–2023 | EOD files $0 via checkout |
| yfinance | No — current chain only, no expired contracts | Current only | — | Free |
| Alpaca Basic | Historical option bars/trades, indicative quotes; chain snapshot is current | No OI history | Feb 2024→ | Free with account; OPRA $99/mo |
| Massive (Polygon) Basic | EOD aggregates per contract | Current only | 2 years, 5 calls/min | Free; history+quotes paid |
| ThetaData free | EOD options | OI endpoint is paid (Value+) | Jun 2023→ | Free via Terminal app; $40/mo up |
| Tradier | Current chains; history not available for expired options, and data is for Tradier trading only, explicitly not backtesting | Current | — | Account only |
| Finnhub | No options endpoints at all | — | — | — |
| CBOE free | No chains. VIX family CSVs (VIX 1990→, VIX9D 2011→, VIX3M 2009→), put/call ratios (archive CSVs frozen Oct 2019; daily statistics page from Oct 2019 forward), volume downloads | Aggregate daily stats only, no strike history | — | Free |
| SEC EDGAR / OCC | EDGAR has no options chains; OCC publishes daily OI with no history retention | Current only | — | Free |
| ORATS / CBOE DataShop | Yes, full universe | Yes | 2007 / 2012→ | ORATS $199/mo or $599 archive, no trial; DataShop per-order (SPY year ~$145–240, all symbols 2012→ ~$8,500) |

The catch that stays: the free archive with open interest covers three index
ETFs. Single-stock put walls (NVDA, MSFT, …) still have no free OI history —
DoltHub and OptionsDX could test single-stock *straddles* (bid/ask only), and
that's the obvious follow-up, but nobody should claim the stock-level wall is
proven from this suite.

Provenance caveat: the archive is a community mirror. The original host
(static.philippdubach.com) is dead, verified Dec 17; the mirror recovered it
from a surviving fork in July 2026. There's no accuracy warranty against
OPRA. The script audits what it can: ATM put-call parity error median
+0.009% of spot (p10 −0.35%, p90 +0.37%), straddle median 4.2% of spot,
2,661 weekly snapshots with no missing-quote weirdness. The quotes hang
together the way real quotes should.

## Method (declared before the run; full spec in test.py docstring)

Weekly snapshot (first chain date of each week), expiry nearest 30 days
(DTE 18–50). Straddle low = ATM strike − ATM straddle mid. Put wall = put
strike with max open interest in that expiry, all strikes, as the skill
writes it; `putwall15` restricts to [0.85·spot, spot]. Placebo = fixed
spot×0.96. A level triggers on the first close at or below it within 21
trading days; entry is the **next** close, with a 21-day cooldown per ticker
per rule. The verdict leg buys the close after each snapshot, grouped by
BULLISH/NEUTRAL/BEARISH exactly as stocks-report defines it (local-slope
chance above spot, 45/55% cutoffs, walls within 2% = near).

Horizons 21/42/63d, 5 bps, IS <2022 / OOS ≥2022 (IS purged at the boundary),
benchmark is the same ticker on a random day in the same period, 10,000
bootstrap resamples. PASS needs P≥0.95, median above random, n≥20. Trials
N=30 (10 signals × 3 horizons), nothing tuned. Levels use raw closes,
returns use adjusted closes so dividends count.

## Results — level entries, OOS headline (2022–2025)

| Rule | Horizon | n | Median | Random | P | Verdict |
|---|---|---:|---:|---:|---:|---|
| Straddle low | 21d | 55 | +3.63% | +1.20% | 0.998 | PASS |
| Straddle low | 42d | 55 | +4.23% | +2.48% | 0.935 | INCONCLUSIVE |
| Straddle low | 63d | 55 | +5.65% | +3.91% | 0.922 | INCONCLUSIVE |
| Put wall | 21d | 57 | +2.14% | +1.17% | 0.860 | INCONCLUSIVE |
| Put wall | 42d | 57 | +5.19% | +2.46% | 0.989 | PASS |
| Put wall | 63d | 57 | +5.95% | +3.81% | 0.951 | PASS |
| Put wall (≤15% below) | 42d | 63 | +3.11% | +2.41% | 0.745 | INCONCLUSIVE |
| **Placebo −4%** | 21d | 58 | **+3.37%** | +1.17% | **0.996** | **PASS** |
| **Placebo −4%** | 42d | 58 | **+4.86%** | +2.43% | **0.981** | **PASS** |
| **Placebo −4%** | 63d | 58 | **+5.68%** | +3.84% | **0.934** | **INCONCLUSIVE** |

In-sample everything passes, including the placebo at P=1.000 with bigger
medians than either options level (42d: placebo +6.04%, straddle +5.07%,
put wall +4.03%). The options levels don't beat the fixed line in either
period in any consistent way. Median distances explain why: the straddle low
sits −4.2% below spot, the put wall −5.0%, the placebo −4.0% — they're
nearly the same dip, and the chain's week-to-week adjustment of that distance
carries no measurable information. Trigger rates are also alike (straddle
27%, put wall 26%, placebo 29% of snapshots within 21 days).

As a return strategy it loses to just holding. Buy the straddle trigger and
hold 63 days, cash at 0% between triggers (in market 87% of days): CAGR
+11.5% full period vs +11.5% for equal-weight buy-and-hold, but OOS +6.1%
vs +8.2% buy-and-hold and +9.3% SPY, with a deeper max drawdown (−53% vs
−51%). Beta vs SPY 1.00 full / 0.93 OOS; alpha (rf=0) +1.2%/yr full,
**−1.9%/yr OOS**. The dip edge per entry is real, the same one the −20%
suites found; it just isn't an options signal, and waiting for it in cash
costs more than it pays on index ETFs.

## Results — the NEUTRAL verdict predicts nothing

| Verdict | Share | OOS 42d median (n) | IS 42d median | OOS 63d |
|---|---:|---:|---:|---:|
| BULLISH | 7% | +2.12% (41) FAIL | +2.50% FAIL | +3.84% FAIL |
| NEUTRAL | 71% | +2.79% (494) | +2.97% | +4.13% |
| BEARISH | 22% | +2.88% (87) | +2.87% | +3.66% |

A directional verdict has to order BULLISH > NEUTRAL > BEARISH. It doesn't,
in either period, at any horizon — BULLISH is last or tied-last everywhere,
and BEARISH weeks still made money at roughly the random rate. The mechanics
explain it: the local-slope chance above spot has a median of 56.4% and
almost never drops below 45% (17 snapshots in 18 years, none out-of-sample),
because −dC/dK at spot mostly reflects rates, dividends and skew, not a view
on direction. So "NEUTRAL ≈ 49–54%" is close to arithmetic, the same trap
the skill already flags for the ≈79% chance above the straddle low. NEUTRAL's
one mechanical PASS (OOS 21d, P=0.978) doesn't survive the trial count: it's
1 of 30 cells, its IS twin is a FAIL (P=0.348), and weekly overlapping
entries make P optimistic.

## What this means for the report

- Print the straddle low and put wall as reference levels if they're useful
  for sizing a limit order, but don't present them as smarter than a plain
  percentage dip. They aren't, on 18 years of real chains.
- The options verdict word should not carry a color that implies prediction.
  NEUTRAL is the honest default because the estimator is near-constant, not
  because the chain examined the stock and found no edge. BULLISH in
  particular has negative evidence behind it.
- Single-stock walls remain unproven (no free OI history). Single-stock
  straddles are now testable via DoltHub (2019→) or OptionsDX AAPL/NVDA/TSLA
  (2016–2023) if Den wants that leg.

## Limits

OOS is 2022–2025 — one macro era, and entries cluster in selloffs, so the
effective sample is far below n=55–63 and bootstrap P is an upper bound.
Year by year the level edge is at least consistent in sign (straddle 42d:
2022 +0.1%, 2023 +6.4%, 2024 +6.0%, 2025 +4.2%; placebo looks the same).
Weekly verdict entries overlap heavily at 42/63d. Index ETFs aren't single
stocks: walls on SPY aggregate millions of contracts, while a single-stock
wall can be one fund's hedge — if anything, this is the friendliest possible
universe for the hypothesis. OI is published the next morning; triggers
start the day after the snapshot, so no look-ahead. 2× costs shift every
median by −0.05pp and change no verdict.

## Files

`test.py` (downloads chains to a cache if missing; `--audit` recomputes every
median from saved entries — passed), `results.json`, `snapshots.json`,
`img/chart.webp`, `log`.
