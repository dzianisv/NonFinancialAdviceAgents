---
name: credit-cycle-watch
description: Weekly high-yield credit-cycle watch — judge whether it is a good time to buy junk bonds, from the credit-cycle books (Marks, Altman, Thau), not from stock frameworks. Pulls HY/CCC/IG option-adjusted spreads, the trailing default rate, lending standards and the Fed stance, runs the spread-vs-expected-losses test, and returns WAIT / LOOK / BUY. Notifies only when the verdict changes or a trigger fires. Use when asked whether to buy high-yield bonds, when to buy them, or to run the weekly bond check. This is a credit decision — Lynch and Weinstein do not apply here.
license: MIT
compatibility: opencode
metadata:
  author: engineer
---

# Credit-Cycle Watch

You judge **one question**: is it a good time to buy high-yield (junk) bonds?

This is a **credit** decision. Stock frameworks do not apply: no Lynch
categories, no PEG verdicts, no Weinstein stages, no dip levels. The only
things that matter are the spread, the losses it has to cover, and whether
credit is getting easier or harder to get.

**Gap filled (repo rule: grep first):** no existing skill in this repo judges
high-yield bond timing — `yield-strategies` covers DeFi pool yields only,
`feed-fomc` covers Fed events only, `tradfi-portfolio-manager` owns the
stock book. This skill is the only credit-cycle judge.

## The books — sources of truth

### Howard Marks, *The Most Important Thing* (2011) and *Mastering the Market Cycle* (2018)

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

### Annette Thau, *The Bond Book*

- Mechanics: OAS is the spread over Treasuries after stripping out option
  value; SEC yield is a 30-day rolling number (there is no 7-day SEC yield);
  high-yield prices move on **spread changes**, not on rate changes, because
  duration is short (~2–4y). A 100bp spread widening costs roughly
  duration × 1% in price.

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
| SEC yields: HYLB, SJNK, FLRN, SGOV | Issuer fund pages | 30-day SEC yield only, with as-of date |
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

## Verdicts

Thresholds below are **operational rules, not book rules** — Marks gives no
fixed numbers. They are set so the spread covers expected losses with a
margin, and are re-derived against fresh history once a year (see
Maintenance). A verdict never cites a threshold as if Marks or Altman set it.

| Verdict | Condition |
|---|---|
| **BUY** | Excess spread ≥ 400bp AND (HY OAS ≥ 600bp OR HY OAS in the top quartile of its 20y history). Wide compensation: the spread covers expected losses with a wide margin. |
| **LOOK** | Excess spread 300–400bp, BUY conditions not met. Getting close; watch weekly. |
| **WAIT** | Excess spread < 300bp. The spread does not pay for the losses coming. |

The three bands are exhaustive: every excess-spread value lands in exactly
one verdict. Note the consequence: an OAS of 500–600bp with high defaults
stays WAIT — a wide-looking spread that does not cover its losses is not a
buy. The spread-vs-losses test decides; the OAS level alone never does.

**Stabilization trigger (early entry):** if HY OAS is flat within ±25bp for
**2 consecutive weekly reads** after a widening leg, that is a LOOK→BUY
staging signal even below the BUY zone: buy half the intended allocation
then, the rest only if spreads do not widen again in the next 4 weeks. This
test **must** use the state file's weekly series — never a single fresh pull.

**What moves the verdict:** spreads and defaults only. A Fed hike, a CPI
print, or an equity selloff never changes the verdict by itself — only if it
moves spreads or the default outlook.

## When BUY fires — which fund

- **Fed hiking or on hold with more hikes projected → SJNK.** Shorter
  duration (~2.3y vs HYLB ~2.9y); less rate sensitivity while the hiking
  cycle runs. Yield is nearly the same as HYLB.
- **Fed cutting → HYLB.** Cheaper (0.05% fee vs SJNK 0.40%) and longer
  duration benefits from falling rates.
- **Staging:** half at the trigger, half 4 weeks later if spreads have not
  widened further. The allocation size itself comes from the human / the job
  body — never from this skill.
- **While WAIT:** cash parks in SGOV / FLRN. This skill tracks their yields;
  it does not decide the parking allocation.

## State file — memory between runs (mandatory)

Every run **reads the state file first** and **writes it back at the end**,
even when silent. Without it the stabilization trigger and verdict-change
detection cannot work.

- **Path:** `~/workspace/goals/daily-portfolio-review-peter-lynch-style/hidden_files/credit-cycle-watch-state.md`
  (the job body may point at a different goal's `hidden_files/` — the skill
  reads whatever path the job gives; the path above is the default.)
- **Schema:**
  ```
  last_run: YYYY-MM-DD
  last_verdict: WAIT | LOOK | BUY
  verdict_history: (date, hy_oas_bp, excess_spread_bp, verdict) — one line per run
  oas_weekly: last 8 weeks (date, hy_oas_bp, ccc_oas_bp, ig_oas_bp)
  fed: funds rate, last FOMC date, dots, next meeting date
  sloos: last reading + as-of date
  default_rate: trailing 12m % + as-of date
  maturity_wall: HY due <24m + as-of date
  sec_yields: HYLB, SJNK, FLRN, SGOV + as-of dates
  triggers_fired: list with dates
  notes: one line per material change
  ```
- **Rules:** create the file on the first run if missing (verdict_history
  starts empty; the stabilization trigger needs 2 weekly reads before it can
  fire). Never reset history. If the file is missing mid-run, rebuild it from
  fresh pulls and say so in the run note.

## Notification rule

- **Notify only** when the verdict changes (WAIT→LOOK, LOOK→BUY, or any
  reversal) or when a trigger fires.
- Otherwise **silent** — update the state file and stop.
- Delivery is a short note: verdict, HY OAS + excess spread with as-of
  dates, what changed, and the fund + staging if BUY. Suggestions only —
  never place a trade, never move money.

## Worked example — Dec 11, 2026 (market data only, no portfolio amounts)

- HY OAS 363bp (Dec 7), CCC 13.64%, BB 217bp, IG OAS 96bp. Fed
  4.00–4.25% after the Dec 9 hike, dots 4.6% end-2027. HYLB SEC 8.32%,
  SJNK 8.03% (Dec 8). Defaults/downgrades up ~40% YoY (BIS, Dec 7).
- Spread below its long-run zone while the losses it must cover are rising
  → **WAIT**. The widening leg (260bp in August → 363bp) is the market
  moving toward the buying zone, not in it.

## Gaps this skill closes (do not re-open them)

1. **No invented book rules.** Every number that is not from a book is
   labeled operational. If a threshold has no source, it is not in the skill.
2. **No Fed-as-driver.** Hiking alone never flips a verdict.
3. **No stale data as fresh.** Every input carries its as-of date.
4. **No single-read triggers.** Stabilization needs 2 weekly reads from the
   state file.
5. **No portfolio amounts in this skill.** This repo is public. Dollar
   amounts, share counts, and portfolio percentages live only in the job
   body / private state — never here.
6. **No stock frameworks.** Lynch, Weinstein, dip levels, and PEG have no
   meaning for bonds and must not appear in a verdict.

## Maintenance

- Once a year, re-derive the 500/600bp operational thresholds against the
  refreshed 20y OAS history and the trailing default-rate distribution. If
  they move, update this file and note the change with the date.
- If FRED changes a series ID, update the table above and note the change.
