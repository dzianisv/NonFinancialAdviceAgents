# Suite 3 — weinstein-technical: stage-2 entry

**Verdict (fixed + re-run Dec 12, 2026): price-only stage-2 entry
INCONCLUSIVE at all horizons out-of-sample. The full-rule variant (cross +
volume + RS + market) is also INCONCLUSIVE — its 42/63d medians are very
high but n=13 OOS, too small to PASS. The exit rule (first weekly close
below the 30-week MA) still loses vs holding to 63d.**

Re-run Dec 12, 2026. Script: `stage2_backtest.py`. Results:
`stage2-backtest-2026-12-12.json`. Chart: `report/img/stage2-oos-median.png`.

## What was fixed (Dec 12, 2026)

The first run bought at the Friday close that completes the cross — but the
cross is only known after that close. Entry and exit are now priced at the
NEXT trading day's close, so the code matches the "signals on prior close
only" claim. The first run's numbers are superseded. What changed:

- The 21d OOS verdict flips FAIL → INCONCLUSIVE (median +0.64% → +1.15%
  vs random +1.14%, P 0.25 → 0.53). That is a knife-edge flip: the median
  edge is 0.01pp and P=0.53, barely above the 0.50 FAIL line. It is not an
  improvement in any meaningful sense.
- 42d and 63d stay INCONCLUSIVE with slightly lower medians (42d +2.91% →
  +2.77%, P 0.73 → 0.68; 63d +4.90% → +4.44%, P 0.88 → 0.79).
- The exit leg is slightly less bad (OOS realized −2.18% → −1.53%).
- New: the full-rule variant and the basing split (below).

## Rule (from `analyst-weinstein/scripts/stage_check.py`, never re-derived)

Weekly bars are Friday closes (W-FRI resample); MA30 = 30-week rolling mean
of weekly closes; slope = MA30[w] / MA30[w-10] − 1; rising if slope > 0.5%.
Stage 2 = price above a rising MA30.

- **Price-only rule (the canonical stage_call):** first weekly close above
  a rising MA30 after the prior week's close was below its MA30. Buy at the
  NEXT trading day's close (the cross is known only after Friday's close).
- **Full-rule variant:** the same cross PLUS the other lenses the canonical
  script computes — volume confirmation (mean volume of up weeks > down
  weeks over the trailing 12 weeks), Mansfield RS vs SPY (rs_26w > 0), and
  the market layer (SPY above its rising MA30 in the entry week). The
  book's stage-2 entry is the price cross; the full rule is the cross with
  all three confirmations.
- **Exit:** first weekly close below the MA30 after entry, sold at the NEXT
  trading day's close after that Friday.

Gap filled: `value_factor_backtest` (price proxies for valuation),
`quality_factor_backtest` (momentum + low-vol portfolio), `momentum_backtest`
(dual momentum on ETFs) — none tests a per-ticker price-vs-30-week-MA
stage-2 entry/exit rule with weekly bars, point-in-time, vs random timing,
under the plan's bootstrap verdict.

## Verdict table — price-only (fixed timing): ALL weekly crossings

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 154 | +1.15% | +1.14% | 0.53 | 53.9% / 56.1% | **INCONCLUSIVE** |
| 42d | 152 | +2.77% | +2.36% | 0.68 | 58.6% / 58.8% | **INCONCLUSIVE** |
| 63d | 148 | +4.44% | +3.64% | 0.79 | 63.5% / 60.7% | **INCONCLUSIVE** |

In-sample is no better (P 0.06 / 0.33 / 0.36; 21d median 1.06% vs random
1.98%) — there is no OOS-decay story; the rule has no edge at 21d in either
split, and the modest 42/63d median edge is not a stable property of the
rule. Win-rate gaps are small and non-significant at every horizon
(two-proportion z p 0.48–0.96 OOS); the verdicts ride on P and the median.

Sensitivity — episode entries (≥ 21 trading days apart, removes overlapping
forward windows): 21d INCONCLUSIVE (n=135, +1.33% vs +1.14%, P=0.60), 42d
INCONCLUSIVE (n=133, +2.53% vs +2.36%, P=0.59), 63d INCONCLUSIVE (n=130,
+4.44% vs +3.64%, P=0.79). Agrees with the headline at every horizon.

## Verdict table — full-rule (cross + volume + RS + market)

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 13 | +3.96% | +1.14% | 0.83 | 76.9% / 56.1% | **INCONCLUSIVE** |
| 42d | 13 | +14.78% | +2.36% | 1.00 | 76.9% / 58.8% | **INCONCLUSIVE** |
| 63d | 13 | +16.60% | +3.64% | 0.99 | 76.9% / 60.7% | **INCONCLUSIVE** |

The 42/63d medians are very high (+14.78% / +16.60% vs +2.36% / +3.64%)
with P 1.00 / 0.99 — but n=13 OOS, below the n ≥ 20 PASS bar, so the
verdict is INCONCLUSIVE, not PASS. Win rates (76.9% at every horizon) are
not significant either (z p 0.13–0.23, n=13). In-sample the full rule is
weaker (n=11; 42d +5.03% vs +3.83%, P=0.51; 63d +8.95% vs +5.43%,
P=0.71) — the OOS edge is stronger than IS, which at this n is noise, not
a stable property.

Filter pass counts (of 354 price-only entries, 159 OOS): volume 124, RS
157, market 269, all three 25 (14 OOS). The confirmations filter out 93%
of crosses; the survivors did very well, but 14 OOS entries cannot prove
anything. Per-ticker full-rule entries are concentrated in CAT (4 of the
13 OOS); most names have 0–1.

## Basing split (descriptive, no verdict)

Entries split by how long the price sat below the MA before the cross —
≥ 4 weeks ("base") vs 1–3 weeks ("dip"). OOS medians vs random:

| Group | 21d n / med | 42d n / med | 63d n / med |
|---|---|---|---|
| Base (≥ 4w below) | 48 / +2.87% | 47 / +4.92% | 46 / +11.27% |
| Dip (1–3w below) | 106 / +0.18% | 105 / +1.86% | 102 / +3.46% |
| Random timing | — / +1.14% | — / +2.36% | — / +3.64% |

Base entries beat random at every horizon (63d +11.27% vs +3.64%); dip
crosses lag random at 21d (+0.18% vs +1.14%) and 42d (+1.86% vs +2.36%)
and about match at 63d. In-sample the split is flatter (base 63d +5.62%
vs dip +4.71%), so the OOS gap is not a stable property yet. The entry
has no basing requirement — a cross after a one-week dip counts the same
as a breakout from a base — and this split says that distinction matters.

## Per-ticker (42d OOS, price-only)

| Ticker | Entries | n | Signal med | Random med | P | Exit med | Full n |
|---|---:|---:|---:|---:|---:|---:|---:|
| NVDA | 6 | 4 | −5.61% | +6.10% | 0.11 | +7.08% | 0 |
| MSFT | 9 | 5 | −1.47% | +1.75% | 0.25 | −4.06% | 0 |
| AAPL | 12 | 8 | −5.55% | +3.23% | 0.02 | −0.10% | 1 |
| AVGO | 11 | 5 | +1.48% | +5.87% | 0.32 | −3.30% | 0 |
| GOOGL | 18 | 11 | +0.04% | +3.07% | 0.29 | −2.28% | 1 |
| META | 12 | 2 | +16.96% | +3.07% | 0.82 | −0.92% | 0 |
| AMZN | 16 | 2 | +1.55% | +3.80% | 0.43 | −2.56% | 0 |
| NFLX | 5 | 2 | +25.45% | +3.27% | 0.97 | −2.49% | 0 |
| JPM | 15 | 9 | +5.20% | +4.30% | 0.59 | −0.37% | 1 |
| BAC | 11 | 3 | +3.88% | +3.06% | 0.54 | −4.89% | 0 |
| GS | 8 | 3 | +3.08% | +3.82% | 0.46 | +0.37% | 0 |
| UNH | 10 | 3 | +1.37% | −0.21% | 0.59 | +1.55% | 0 |
| JNJ | 11 | 5 | −0.90% | +1.66% | 0.24 | −3.17% | 0 |
| LLY | 11 | 3 | +18.88% | +5.87% | 0.89 | −0.53% | 0 |
| CAT | 15 | 10 | +5.33% | +5.25% | 0.51 | −4.49% | 4 |
| HON | 17 | 8 | +0.68% | −0.23% | 0.61 | −1.50% | 0 |
| GE | 12 | 5 | +9.02% | +8.00% | 0.57 | −1.83% | 1 |
| HD | 17 | 7 | +4.08% | +0.83% | 0.75 | −1.38% | 0 |
| WMT | 16 | 4 | +6.67% | +4.61% | 0.68 | −1.72% | 0 |
| PG | 12 | 7 | +3.55% | −0.08% | 0.89 | −0.88% | 0 |
| PEP | 18 | 10 | +4.40% | −0.20% | 0.96 | −0.54% | 1 |
| XOM | 9 | 6 | −1.75% | +3.04% | 0.10 | −2.89% | 0 |
| CVX | 12 | 5 | +11.24% | +2.28% | 0.97 | −1.41% | 0 |
| LIN | 16 | 3 | −3.57% | +2.45% | 0.11 | −0.91% | 1 |
| NEE | 6 | 3 | −6.99% | +0.34% | 0.15 | −2.41% | 0 |
| AMGN | 15 | 7 | +11.95% | +3.00% | 0.94 | −2.08% | 1 |
| CRM | 10 | 1 | +24.99% | −0.93% | — | −4.28% | 0 |
| ORCL | 12 | 4 | −1.85% | +2.75% | 0.31 | −2.82% | 1 |
| ADBE | 6 | 3 | −16.14% | −3.05% | 0.04 | +2.22% | 1 |
| COST | 6 | 4 | −2.44% | +2.22% | 0.11 | −2.55% | 0 |

No ticker passes at 42d OOS with n ≥ 20 (largest OOS n is GOOGL, 11). PEP
(P=0.96, n=10), CVX (P=0.97, n=5) and NFLX (P=0.97, n=2) clear P ≥ 0.95
on tiny samples only. The big growth names are the worst: NVDA, AAPL,
GOOGL, ADBE all have negative or ~flat OOS 42d medians vs positive random
medians.

## Exit leg (descriptive, no verdict)

Exit on the first weekly close below the MA30, entry → exit (both priced
at the next trading day's close):

| Split | n exited | Median realized return | Median 63d hold, same entries |
|---|---:|---:|---:|
| IS | 192 | −1.82% | +4.81% |
| OOS | 143 | −1.53% | +3.96% |

The exit rule loses ~5.5pp of median return vs simply holding the same
entries to 63d, in both splits. Per-ticker exit medians are negative for
26 of 30 names (positive only NVDA +7.08%, UNH +1.55%, GS +0.37%, ADBE
+2.22%). Most exits fire fast: median hold 2–5 weeks for most names
(NVDA 24w and NFLX 20w are the long-trend exceptions); 50–80% of exits
fire within 63 trading days. Mechanism: a stage-2 entry is often a
marginal cross just above the MA, so a small pullback the next week
triggers the exit and locks in a small loss. The literal first-close-below
exit is a whipsaw machine, not protection. (The book's exit is more
nuanced than a single close below the MA; what is tested here is the
literal rule as written in the plan.)

## Method

- Universe: the 30 high-volume names from the plan, 2016-01-01 to
  2026-12-11 closes (yfinance, split/dividend adjusted) + SPY (market
  filter + RS denominator) + weekly volume (full-rule filter). 354 headline
  entries, 305 episode entries, 25 full-rule entries (14 OOS). Horizons
  21/42/63 trading days, 5 bps cost on signal and random returns. IS <
  2022-01-01, OOS ≥ 2022-01-01.
- Confidence: bootstrap, 10,000 resamples of N random entry dates (same
  ticker, same horizon), batched in groups of 1,000; P = fraction where
  random timing's median is below the signal's. Pooled P stratified by
  ticker. Win-rate vs unconditional: two-proportion z-test.
- Verdict rule: PASS if P ≥ 0.95 AND OOS median > random median AND OOS
  n ≥ 20. FAIL if P ≤ 0.50 OR OOS median < random median. Else
  INCONCLUSIVE.
- Verification: the script's weekly construction reproduces the canonical
  `stage_check.py` exactly on the last week (Dec 11, 2026): META
  687.34 / MA 624.33 / slope +1.7% Stage 2; AMZN 252.39 / 253.48 / +2.1%
  late stage 3→4; NVDA 127.53 / 200.16 / −2.9% Stage 4.

## Caveats

- Hindsight: the 30-name universe is today's liquid leaders, not a
  point-in-time universe — backtested returns are inflated vs what a 2016
  picker would have held.
- The 42/63d median edge is OOS-only; in-sample it is absent. Do not treat
  it as a stable rule property.
- The exit leg compares the exit rule against a 63d hold of the same
  entries; it does not test the book's fuller exit (volume, top formation).
- Random timing = buying the same stock on a random day, same horizon, net
  of the same 5 bps cost. Random entries execute at the chosen day's close
  (no signal delay); signal entries pay the one-day delay because the cross
  is known only after Friday's close.
- The full-rule OOS medians (+14.78% / +16.60%) rest on 13 entries; the
  basing split rests on 46–48 base entries OOS. Both are too small for a
  PASS and the OOS edge exceeds the IS edge, which at this n is noise.

## Layout audit (Dec 16, 2026)

- Verdict: superseded by weinstein/ powered rerun.
- `test.py` is the standard entrypoint; it runs: `stage2_backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- `img/chart.webp` converted Dec 16 2026 from `report/img/stage2-oos-median.png` (OOS median chart from the original run; no equity-curve/beta-alpha chart was stored for this legacy suite).
- Beta/alpha vs S&P 500: not computed for this legacy suite; verdict rests on the OOS median-vs-random test above. Do not cite CAGR/alpha for it.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
