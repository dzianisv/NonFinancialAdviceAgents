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

## Drawdown tiers (first close L% below trailing 252d high)

| Level | Horizon | OOS n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|---|
| −15% | 21d | 569 | +1.24% | +1.14% | 0.53 | INCONCLUSIVE |
| −15% | 42d | 560 | +3.50% | +2.36% | 0.96 | PASS |
| −15% | 63d | 552 | +6.55% | +3.64% | 1.00 | PASS |
| −20% | 21d | 378 | +2.22% | +1.14% | 0.94 | INCONCLUSIVE |
| −20% | 42d | 365 | +6.66% | +2.36% | 1.00 | PASS |
| −20% | 63d | 353 | +8.51% | +3.64% | 1.00 | PASS |
| −25% | 21d | 239 | +3.18% | +1.14% | 1.00 | PASS |
| −25% | 42d | 235 | +4.42% | +2.36% | 0.97 | PASS |
| −25% | 63d | 230 | +7.78% | +3.64% | 1.00 | PASS |

## Notes

- The edge is in the median, not the win rate: win rates barely beat
  random (two-proportion z mostly non-significant); dip-buying wins
  bigger when it wins. 21d is weak everywhere; the edge shows at 42/63d.
- IS→OOS decay is visible (e.g. −20% 63d IS median +16.08% vs OOS
  +8.51%) — OOS still passes.
- This REVERSES the Dec 12 12-ticker finding (−15% FAILED OOS): the
  12-name universe was growth-heavy; the 30-name universe adds
  defensives, and the benchmark here is OOS-only random timing. The
  12-ticker result stands for that universe.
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
