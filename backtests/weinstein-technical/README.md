# Suite 3 — weinstein-technical: stage-2 entry

**Verdict: stage-2 entry FAILS at 21d out-of-sample, INCONCLUSIVE at 42d and 63d.
The exit rule (first weekly close below the 30-week MA) loses vs holding to 63d.**

Run Dec 12, 2026. Script: `stage2_backtest.py`. Results:
`stage2-backtest-2026-12-12.json`. Chart: `report/img/stage2-oos-median.png`.

## Rule (from `analyst-weinstein/scripts/stage_check.py`, never re-derived)

Weekly bars are Friday closes (W-FRI resample); MA30 = 30-week rolling mean
of weekly closes; slope = MA30[w] / MA30[w-10] − 1; rising if slope > 0.5%.
Stage 2 = price above a rising MA30.

- **Entry:** first weekly close above a rising MA30 after the prior week's
  close was below its MA30. Buy at that Friday close.
- **Exit:** first weekly close below the MA30 after entry.

Gap filled: `value_factor_backtest` (price proxies for valuation),
`quality_factor_backtest` (momentum + low-vol portfolio), `momentum_backtest`
(dual momentum on ETFs) — none tests a per-ticker price-vs-30-week-MA
stage-2 entry/exit rule with weekly bars, point-in-time, vs random timing,
under the plan's bootstrap verdict.

## Verdict table — headline: ALL weekly crossings (literal rule as traded)

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 154 | +0.64% | +1.14% | 0.25 | 54.5% / 56.1% | **FAIL** |
| 42d | 152 | +2.91% | +2.36% | 0.73 | 59.9% / 58.8% | **INCONCLUSIVE** |
| 63d | 148 | +4.90% | +3.64% | 0.88 | 64.2% / 60.7% | **INCONCLUSIVE** |

In-sample is no better (P 0.13 / 0.35 / 0.26; 21d median 1.32% vs random
1.98%) — there is no OOS-decay story; the rule has no edge at 21d in either
split, and the modest 42/63d median edge is OOS-only (weaker in-sample), so
it is not a stable property of the rule. Win-rate gaps are small and
non-significant at every horizon (two-proportion z p 0.38–0.78 OOS); the
verdicts ride on P and the median.

Sensitivity — episode entries (≥ 21 trading days apart, removes overlapping
forward windows): 21d FAIL (n=135, +1.03% vs +1.14%, P=0.45), 42d
INCONCLUSIVE (n=133, +3.31% vs +2.36%, P=0.82), 63d INCONCLUSIVE (n=130,
+4.90% vs +3.64%, P=0.88). Agrees with the headline at every horizon.

## Per-ticker (42d OOS)

| Ticker | Entries | n | Signal med | Random med | P | Exit med |
|---|---:|---:|---:|---:|---:|---:|
| NVDA | 6 | 4 | −2.83% | +6.10% | 0.16 | +6.41% |
| MSFT | 9 | 5 | −1.81% | +1.75% | 0.23 | −3.42% |
| AAPL | 12 | 8 | −3.26% | +3.23% | 0.07 | −1.87% |
| AVGO | 11 | 5 | +0.10% | +5.87% | 0.26 | −3.41% |
| GOOGL | 18 | 11 | −3.37% | +3.07% | 0.09 | −2.79% |
| META | 12 | 2 | +13.71% | +3.07% | 0.76 | −2.49% |
| AMZN | 16 | 2 | +1.83% | +3.80% | 0.45 | −1.83% |
| NFLX | 5 | 2 | +27.12% | +3.27% | 0.98 | −1.11% |
| JPM | 15 | 9 | +1.94% | +4.30% | 0.27 | −1.55% |
| BAC | 11 | 3 | +4.30% | +3.06% | 0.56 | −3.26% |
| GS | 8 | 3 | +4.96% | +3.82% | 0.56 | −1.19% |
| UNH | 10 | 3 | +5.19% | −0.21% | 0.78 | +0.50% |
| JNJ | 11 | 5 | −2.08% | +1.66% | 0.15 | −2.58% |
| LLY | 11 | 3 | +17.28% | +5.87% | 0.85 | −1.72% |
| CAT | 15 | 10 | +7.18% | +5.25% | 0.63 | −3.57% |
| HON | 17 | 8 | +1.45% | −0.23% | 0.69 | −2.30% |
| GE | 12 | 5 | +11.69% | +8.00% | 0.75 | −1.65% |
| HD | 17 | 7 | +3.56% | +0.83% | 0.71 | −2.73% |
| WMT | 16 | 4 | +8.11% | +4.61% | 0.78 | −1.20% |
| PG | 12 | 7 | +2.31% | −0.08% | 0.80 | −0.78% |
| PEP | 18 | 10 | +4.73% | −0.20% | 0.97 | −0.74% |
| XOM | 9 | 6 | −0.80% | +3.04% | 0.15 | −0.94% |
| CVX | 12 | 5 | +8.59% | +2.28% | 0.91 | −1.79% |
| LIN | 16 | 3 | −4.00% | +2.45% | 0.09 | −0.92% |
| NEE | 6 | 3 | −8.86% | +0.34% | 0.08 | −3.29% |
| AMGN | 15 | 7 | +10.78% | +3.00% | 0.93 | −2.22% |
| CRM | 10 | 1 | +27.24% | −0.93% | — | −4.97% |
| ORCL | 12 | 4 | −1.50% | +2.75% | 0.32 | −1.16% |
| ADBE | 6 | 3 | −17.84% | −3.05% | 0.03 | −0.88% |
| COST | 6 | 4 | −2.29% | +2.22% | 0.12 | −1.28% |

No ticker passes at 42d OOS with n ≥ 20 (largest OOS n is GOOGL, 11). PEP
(P=0.97, n=10) and NFLX (P=0.98, n=2) clear P ≥ 0.95 on tiny samples only.
The big growth names are the worst: NVDA, AAPL, GOOGL, AVGO, ADBE all have
negative OOS 42d medians vs positive random medians.

## Exit leg (descriptive, no verdict)

Exit on the first weekly close below the MA30, entry → exit:

| Split | n exited | Median realized return | Median 63d hold, same entries |
|---|---:|---:|---:|
| IS | 192 | −1.94% | +4.57% |
| OOS | 146 | −2.18% | +4.56% |

The exit rule loses ~6.7pp of median return vs simply holding the same
entries to 63d, in both splits. The median realized return is negative for
**all 30 tickers** (range −0.74% to −4.97%). Most exits fire fast: median
hold 2–5 weeks for most names (NVDA 24w and NFLX 20w are the long-trend
exceptions); 50–80% of exits fire within 63 trading days. Mechanism: a
stage-2 entry is often a marginal cross just above the MA, so a small
pullback the next week triggers the exit and locks in a small loss. The
literal first-close-below exit is a whipsaw machine, not protection. (The
book's exit is more nuanced than a single close below the MA; what is tested
here is the literal rule as written in the plan.)

## Method

- Universe: the 30 high-volume names from the plan, 2016-01-01 to
  2026-12-11 closes (yfinance, split/dividend adjusted). 354 headline
  entries, 305 episode entries. Horizons 21/42/63 trading days, 5 bps cost
  on signal and random returns. IS < 2022-01-01, OOS ≥ 2022-01-01.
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
  of the same 5 bps cost.
