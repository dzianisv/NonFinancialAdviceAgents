# options-flow suite — results (Dec 12, 2026)

Universe: 30 high-volume large caps, 2016–2026. Benchmark: buying the
same stock on a random day, same horizon, net of the same 5 bps cost.
IS < 2022-01-01, OOS ≥ 2022-01-01 (OOS is headline). Confidence P =
bootstrap, 10,000 resamples of N random entry dates; P = fraction where
random timing's median forward return is below the signal's.
Verdict: PASS if P ≥ 0.95 AND OOS median > random median AND OOS n ≥ 20.
FAIL if P ≤ 0.50 OR OOS median < random median. Else INCONCLUSIVE.

## Straddle-low proxy (realized-vol proxy, NOT actual options prices)

| Horizon | OOS n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 546 | +1.27% | +1.14% | 0.72 | INCONCLUSIVE |
| 42d | 538 | +3.10% | +2.36% | 0.96 | PASS |
| 63d | 529 | +3.99% | +3.64% | 0.86 | INCONCLUSIVE |

## Drawdown tiers (first close L% below trailing 252d high of the CLOSE)

| Level | Horizon | OOS n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|---|
| −15% | 21d | 544 | +1.19% | +1.14% | 0.51 | INCONCLUSIVE |
| −15% | 42d | 530 | +3.27% | +2.36% | 0.93 | INCONCLUSIVE |
| −15% | 63d | 520 | +6.64% | +3.64% | 1.00 | PASS |
| −20% | 21d | 362 | +3.02% | +1.14% | 1.00 | PASS |
| −20% | 42d | 349 | +6.69% | +2.36% | 1.00 | PASS |
| −20% | 63d | 341 | +8.03% | +3.64% | 1.00 | PASS |
| −25% | 21d | 243 | +2.40% | +1.14% | 0.97 | PASS |
| −25% | 42d | 240 | +5.06% | +2.36% | 1.00 | PASS |
| −25% | 63d | 233 | +7.26% | +3.64% | 1.00 | PASS |

Trailing high = trailing 252d high of the CLOSE, matching the seed
`straddle-proxy-backtest.py` −15% leg (verified: NVDA −15% 42d OOS
reproduces the seed exactly, n=23, +11.06/+9.87/73.9%). The dip-duration
seed used the intraday high instead; the two seeds disagree and the suite
follows the straddle seed because it is the version behind the recorded
Dec 12 −15% verdict.

## Notes

- The edge is in the median, not the win rate: win rates barely beat
  random (two-proportion z mostly non-significant); dip-buying wins
  bigger when it wins. 21d is weak everywhere; the edge shows at 42/63d.
- IS→OOS decay is visible (e.g. −20% 63d IS median +15.28% vs OOS
  +8.03%) — OOS still passes.
- −15% vs the Dec 12 12-ticker FAIL: on the 30-name universe under the
  plan's P+median rule, −15% is INCONCLUSIVE at 21/42d (42d P=0.93, just
  under the bar) and PASS at 63d. The Dec 12 FAIL was on 12 growth-heavy
  names under the mean+median+win rule vs all-period random timing; it
  stands for that universe and rule, not for this one.
- Unusual options flow: UNTESTABLE with free data — see
  `unusual-options-flow-untestable.md`.
- Hindsight caveat: the 30-name universe is today's liquid leaders, not
  a point-in-time universe — backtested returns are inflated vs what a
  2016 picker would have held.

## Files

- `straddle_proxy_backtest.py` → `straddle-proxy-backtest-2026-12-12.json`
- `drawdown_tiers_backtest.py` → `drawdown-tiers-backtest-2026-12-12.json`
- `report/img/` — OOS median charts (signal vs random)
- `unusual-options-flow-untestable.md`

## Layout audit (Dec 16, 2026)

- Verdict: dip tiers PASS; straddle proxy INCONCLUSIVE, real straddle UNTESTABLE (paid data).
- `test.py` is the standard entrypoint; it runs: `drawdown_tiers_backtest.py`, `straddle_proxy_backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- `img/chart.webp` converted Dec 16 2026 from `report/img/drawdown-tiers-oos-median.png` (OOS median chart from the original run; no equity-curve/beta-alpha chart was stored for this legacy suite).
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
