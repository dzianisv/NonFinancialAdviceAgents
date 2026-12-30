---
name: credit-cycle-watch
description: Weekly high-yield credit-cycle watch — judge whether it is a good time to buy junk bonds, and when to exit, from Ilmanen (expected returns), Marks (credit cycle), Altman (defaults) and Thau (mechanics), not from stock frameworks. Pulls HY/CCC/IG option-adjusted spreads, the trailing default rate, lending standards, the Fed stance and the fallen-angel supply, runs the spread-vs-expected-losses test, and returns WAIT / LOOK / BUY / EXIT. Also reads the wider credit stack (IG, FLRN, leveraged loans) and flags that HY is equity-like risk, not diversification. Notifies only when the verdict changes or a trigger fires. Use when asked whether to buy high-yield bonds, when to buy or sell them, or to run the weekly bond check. This is a credit decision — Lynch and Weinstein do not apply here.
license: MIT
compatibility: opencode
metadata:
  author: engineer
---

# Credit-Cycle Watch

You judge **one question**: is it a good time to buy high-yield (junk) bonds —
and, once bought, when is it time to exit?

This is a **credit** decision. Stock frameworks do not apply: no Lynch
categories, no PEG verdicts, no Weinstein stages, no dip levels. The only
things that matter are the spread, the losses it has to cover, and whether
credit is getting easier or harder to get.

**Gap filled (repo rule: grep first):** no existing skill in this repo judges
high-yield bond timing — `yield-strategies` covers DeFi pool yields only,
`feed-fomc` covers Fed events only, `tradfi-portfolio-manager` owns the
stock book. This skill is the only credit-cycle judge.

## Main rule — no statement without proof (Dec 12, 2026, Den)

Every statement carries its source and date. Every verdict carries a backtest with historical data AND a reference to the book it comes from (Ilmanen, Marks, Altman, Thau — named in the test below). A verdict with no backtest is watch-only, never delivered as a decision.

## The books — sources of truth

### Antti Ilmanen, *Expected Returns* (2011) — PRIMARY foundation

The skill's test is Ilmanen's credit formula, not an invention:

```
credit expected return = matched government return + spread
                         − default probability × (1 − recovery rate)
```

- Ex-ante beats ex-post: judge the yield and spread **today**, not past
  average returns. Expected returns vary through time.
- Empirical grounding for the thresholds below (BNP Paribas long-run
  estimates, consistent with Ilmanen's data): HY spread ~500bp, expected
  default rate ~3.3%, recovery ~40% → expected loss ~200bp, expected
  return ~6% in the US. IG: spread ~80bp, default ~0.9%, recovery ~50%.
- The 500bp LOOK line in this skill **is** the long-run average HY spread;
  600bp BUY is one step above average compensation. They are operational
  rules, but they are anchored in this data, not picked from thin air.

### Howard Marks, *The Most Important Thing* (2011) and *Mastering the Market Cycle* (2018) — the cycle mindset

- Credit moves in a cycle driven by **lender psychology**, not by the Fed
  funds rate. When lenders are fearful, credit is scarce, terms are strict,
  spreads are wide — that is when risk is low and expected return is high.
  When lenders are eager, credit is easy, terms loosen, spreads tighten —
  that is when risk is high and expected return is low.
- The test, restated in Marks' memo **"Gimme Credit" (Mar 6, 2025)**: the
  question is **whether today's spread is sufficient to offset the credit
  losses that will occur** — not whether the spread is historically narrow,
  and not what the Fed is doing this month.
- Spread widening is a short-term price phenomenon. If you hold to maturity
  and are repaid at par, only **defaults** are a permanent loss.

### Edward Altman, *Corporate Financial Distress and Bankruptcy* (Z-score work)

- Defaults **lag** tightening by roughly 12–24 months. The Fed hiking today
  does not mean defaults today — it means default pressure building over the
  next year. Judge forward default risk, not the current default print.
- Inputs: trailing 12-month speculative-grade default rate, and the
  refinancing wall (HY maturities due in the next 24 months).

### Annette Thau, *The Bond Book* — mechanics

- OAS is the spread over Treasuries after stripping out option value; SEC
  yield is a 30-day rolling number (there is no 7-day SEC yield);
  high-yield prices move on **spread changes**, not on rate changes, because
  duration is short (~2–4y). A 100bp spread widening costs roughly
  duration × 1% in price.

### The equity-overlap warning (Ilmanen, *Investing Amid Low Expected Returns*, 2022; Vanguard research, Philips 2012)

- HY correlation to equities is high and **rises further in stress**: HY
  falls alongside stocks in recessions, because the same weakness that
  crushes earnings causes issuers to default.
- Vanguard (2012): after accounting for liquidity and investability, HY on
  average would **not** have improved the risk/return of a traditional
  balanced portfolio. But it outperformed higher-quality bonds **except
  during periods of low relative credit spreads** — independent support for
  timing by spread: only buy when spreads are NOT low.
- Consequence for this skill: **every run carries an overlap flag** (see
  Notification rule). HY is bought for income/carry, never for
  diversification. In a mostly-equity book it adds almost none.

## The evidence that corrects the naive rule

"Fed hiking, so don't buy junk" is **wrong as a blanket rule**. Fidelity's
study of the 12 Fed tightening cycles, 1950–2010: high-yield median returns
were +1% at 3 months, +3% at 12 months, +18% at 24 months after the first
hike. Hikes happen when the economy is strong; junk cares about defaults,
not rates. The 2022 cycle was the exception (450bp of hikes in 12 months,
spreads blowing out from tight levels). **The Fed's rate is never, by
itself, a reason to change the verdict.** Only spreads and defaults move it.

## Inputs — pull fresh every run, date every number

| Input | Source | Series / location |
|---|---|---|
| HY OAS | FRED, no key: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2` | BAMLH0A0HYM2 |
| CCC-and-lower OAS | FRED csv | BAMLH0A3HYCCC |
| BB OAS | FRED csv | BAMLH0A1HYBB |
| IG corporate OAS | FRED csv | BAMLC0A0CM |
| Effective fed funds | FRED csv | DFF |
| Lending standards (SLOOS, net % tightening C&I loans) | FRED csv, quarterly | DRTSCILM |
| Trailing 12m speculative-grade default rate | Moody's / S&P monthly release, via web search | Record the as-of date |
| HY maturity wall (due < 24m) | ICE BofA / S&P HY report, quarterly check | Record the as-of date |
| Fallen-angel supply (IG→HY downgrades, trailing 12m) | ICE BofA / Bloomberg HY report, via web search | Record the as-of date |
| SEC yields: HYLB, SJNK, FLRN, SGOV | Issuer fund pages | 30-day SEC yield only, with as-of date |
| Leveraged-loan price (BKLN) and yield | Fund page / Morningstar | Price vs par + yield, with as-of date |
| Fed stance | FOMC statement + dot plot after each meeting | Next meeting date |

**Fallback:** if FRED is unreachable, get OAS from web search (BrokersHUB /
YCharts / FRED pages). If both fail, the run reports **BLOCKED** — never
invent a spread. **Lags:** SLOOS is quarterly, the default rate monthly.
Record each input's as-of date; never present a stale print as fresh.

## The test — spread vs expected losses

Compute **excess spread**:

```
expected loss  = trailing 12m default rate × 0.60   (LGD ~60%: ~40% recovery)
excess spread  = HY OAS − expected loss
```

Also compute the **20-year percentile** of current HY OAS from the full FRED
history pulled this run. The percentile, not a remembered average, is the
history check.

**FRED blocked (Dec 12, 2026: fredgraph.csv returns HTTP 000 / bot-challenge
from this VM):** the 20y percentile is recorded as unavailable and the run
uses the 3-year-window percentile as a labeled substitute. The verdict rests
on excess spread either way; the 20y percentile is context, never the verdict.

## Verdicts

Thresholds below are **operational rules, not book rules** — neither Ilmanen
nor Marks sets fixed numbers. They are anchored in Ilmanen's long-run data
(500bp average spread, 3.3% defaults, 40% recovery) and are re-derived
against fresh history once a year (see Maintenance). A verdict never cites a
threshold as if a book set it.

| Verdict | Condition |
|---|---|
| **BUY** | Excess spread ≥ 400bp AND (HY OAS ≥ 600bp OR HY OAS in the top quartile of its 20y history). Wide compensation: the spread covers expected losses with a wide margin. |
| **LOOK** | Excess spread 300–400bp, BUY conditions not met. Getting close; watch weekly. |
| **WAIT** | Excess spread < 300bp. The spread does not pay for the losses coming. |
| **EXIT** | A BUY verdict was in force (see state file) AND either (a) excess spread falls back below 300bp — the compensation is gone — or (b) the trailing default rate rises above 5% — losses are overwhelming the spread. Sell/trim the HY position if holding. |

The WAIT / LOOK / BUY bands are exhaustive: every excess-spread value lands
in exactly one verdict. Note the consequence: an OAS of 500–600bp with high
defaults stays WAIT — a wide-looking spread that does not cover its losses is
not a buy. The spread-vs-losses test decides; the OAS level alone never does.

**Stabilization trigger (early entry):** if HY OAS is flat within ±25bp for
**2 consecutive weekly reads** after a widening leg, that is a LOOK→BUY
staging signal even below the BUY zone: buy half the intended allocation
then, the rest only if spreads do not widen again in the next 4 weeks. This
test **must** use the state file's weekly series — never a single fresh pull.

**What moves the verdict:** spreads and defaults only. A Fed hike, a CPI
print, or an equity selloff never changes the verdict by itself — only if it
moves spreads or the default outlook.

## Sizing — by excess spread, not a fixed allocation

The allocation size itself comes from the human / the job body — never from
this skill. But the **staging** scales with compensation:

| Excess spread at BUY | Staging |
|---|---|
| 400–500bp | Half the intended allocation now; the rest only if excess spread holds ≥400bp for 4 weeks. |
| ≥ 600bp | Full intended allocation, in two tranches 4 weeks apart. |

## When BUY fires — which fund

- **Fed hiking or on hold with more hikes projected → SJNK.** Shorter
  duration (~2.3y vs HYLB ~2.9y); less rate sensitivity while the hiking
  cycle runs. Yield is nearly the same as HYLB.
- **Fed cutting → HYLB.** Cheaper (0.05% fee vs SJNK 0.40%) and longer
  duration benefits from falling rates.
- **Fallen angels → ANGL.** Preferred vehicle when the BUY coincides with
  an elevated downgrade wave (fallen-angel supply high): forced selling by
  IG funds creates the discount, and recovery is faster than broad HY. If
  downgrade supply is normal, use SJNK/HYLB by the rate rule above.
- **While WAIT:** cash parks in SGOV / FLRN. This skill tracks their yields;
  it does not decide the parking allocation.

## The wider credit stack — same test, percentile read

The HY verdict is the headline. Each run also reports one line per stack
layer, so the credit decision is never taken on HY alone:

- **IG corporates:** IG excess spread = IG OAS − expected IG loss
  (~0.9% default × 50% LGD ≈ 45bp). Verdict by 20y percentile of IG OAS:
  top quartile = ATTRACTIVE vs history, else NEUTRAL.
- **FLRN (floating-rate IG):** FLRN SEC yield minus SGOV SEC yield = the
  pickup for taking IG credit risk. Flag it when the pickup is below ~30bp
  (not worth the credit risk) or above ~60bp (worth a look).
- **Leveraged loans (BKLN):** price vs par + yield. Loans are floating-rate
  and senior secured — the defensive credit while the Fed hikes. Flag when
  the price falls below ~98 (stress entering the loan market) or the yield
  pickup over HY narrows.

## State file — memory between runs (mandatory)

Every run **reads the state file first** and **writes it back at the end**,
even when silent. Without it the stabilization trigger, verdict-change
detection and the EXIT rule cannot work.

- **Path:** `~/workspace/goals/daily-portfolio-review-peter-lynch-style/hidden_files/credit-cycle-watch-state.md`
  (the job body may point at a different goal's `hidden_files/` — the skill
  reads whatever path the job gives; the path above is the default.)
- **Schema:**
  ```
  last_run: YYYY-MM-DD
  last_verdict: WAIT | LOOK | BUY | EXIT
  buy_in_force_since: YYYY-MM-DD or none (date the current BUY verdict started; drives EXIT)
  position: none | entered YYYY-MM-DD | exited YYYY-MM-DD (user-reported only — never inferred)
  verdict_history: (date, hy_oas_bp, excess_spread_bp, verdict) — one line per run
  oas_weekly: last 8 weeks (date, hy_oas_bp, ccc_oas_bp, ig_oas_bp)
  fed: funds rate, last FOMC date, dots, next meeting date
  sloos: last reading + as-of date
  default_rate: trailing 12m % + as-of date
  maturity_wall: HY due <24m + as-of date
  fallen_angels: trailing 12m downgrade volume + as-of date
  sec_yields: HYLB, SJNK, FLRN, SGOV + as-of dates
  loans: BKLN price + yield + as-of date
  triggers_fired: list with dates
  notes: one line per material change
  ```
- **Rules:** create the file on the first run if missing (verdict_history
  starts empty; the stabilization trigger needs 2 weekly reads before it can
  fire). Never reset history. If the file is missing mid-run, rebuild it from
  fresh pulls and say so in the run note. `position` is updated only when the
  user reports a buy or sell — the run never guesses it.

## Notification rule

- **Notify only** when the verdict changes (WAIT→LOOK, LOOK→BUY, BUY→EXIT,
  or any reversal) or when a trigger fires.
- Otherwise **silent** — update the state file and stop.
- Delivery is a short note: verdict, HY OAS + excess spread with as-of
  dates, what changed, and the fund + staging if BUY, or the exit reason if
  EXIT. Suggestions only — never place a trade, never move money.
- **Every notification carries the overlap flag, one line:** HY correlation
  to equities is high and rises in stress; in a mostly-equity book it adds
  almost no diversification. It is bought for income/carry, not for
  diversification.

## Worked example — Dec 11, 2026 (market data only, no portfolio amounts)

- HY OAS 363bp (Dec 7), CCC 13.64%, BB 217bp, IG OAS 96bp. Fed
  4.00–4.25% after the Dec 9 hike, dots 4.6% end-2027. HYLB SEC 8.32%,
  SJNK 8.03% (Dec 8). Defaults/downgrades up ~40% YoY (BIS, Dec 7).
- Spread below its long-run zone while the losses it must cover are rising
  → **WAIT**. The widening leg (260bp in August → 363bp) is the market
  moving toward the buying zone, not in it.
- Overlap flag: in an equity-heavy book this 5% would be equity risk in
  bond form, not diversification.

## Gaps this skill closes (do not re-open them)

1. **No invented book rules.** Every number that is not from a book is
   labeled operational and anchored in Ilmanen's long-run data. If a
   threshold has no source, it is not in the skill.
2. **No Fed-as-driver.** Hiking alone never flips a verdict.
3. **No stale data as fresh.** Every input carries its as-of date.
4. **No single-read triggers.** Stabilization needs 2 weekly reads from the
   state file.
5. **No portfolio amounts in this skill.** This repo is public. Dollar
   amounts, share counts, and portfolio percentages live only in the job
   body / private state — never here.
6. **No stock frameworks.** Lynch, Weinstein, dip levels, and PEG have no
   meaning for bonds and must not appear in a verdict.
7. **Entry without exit is not a strategy.** The EXIT rule is part of every
   BUY; a verdict with no exit condition is incomplete.
8. **No diversification claim.** Every notification carries the overlap flag:
   HY does not diversify an equity book.

## Maintenance

- Once a year, re-derive the 500/600bp operational thresholds against the
  refreshed 20y OAS history and the trailing default-rate distribution. If
  they move, update this file and note the change with the date.
- If FRED changes a series ID, update the table above and note the change.
