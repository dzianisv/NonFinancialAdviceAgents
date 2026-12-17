# Drop deployment — lump vs price ladder vs time DCA vs hybrid, credit-conditioned

Run Dec 16, 2026. Question (Den): when a stock/index drops, how to deploy —
lump sum, price ladder, time DCA, or hybrid — and does credit widening change it?

## Verdict

- **Credit narrowing (calm): price ladder B wins clearly.** Mag-7 −20% OOS
  narrowing: B median $0.944 at 252d vs lump $0.847, paired-bootstrap
  P(B>lump)≈1.00, median regret 0.000, maxDD −27.3% vs −33.6%. Same at −25%
  (0.936 vs 0.874). Calm-credit dips keep falling; buying deeper levels pays.
- **Credit widening (fear): lump/hybrid best median, ladder = cheap insurance.**
  Mag-7 −20% OOS widening: hybrid D 1.260, ladder B 1.247, lump A 1.233;
  maxDD B −9.9% vs A −20.7%. Full-period widening lump/hybrid lead more
  (A 1.439, D 1.481, B 1.271) — ladder cost is real when bounce is fast.
  At −25% widening lump wins outright OOS (1.380 vs B 1.311).
- **Hybrid D is the best compromise for a drawdown-averse buyer** (Den's stated
  preference): near-best median in widening, much better than lump in narrowing
  OOS (0.887 vs 0.847 at −20%), deployed by ~36–63d.
- **Pure time DCA C and wait-for-momentum F are dominated.** C never best;
  F worst median almost everywhere (OOS −20%: 1.073) and regret highest.
  Waiting for price >50d MA buys the bounce late.
- **E credit-conditional (lump widening / DCA narrowing) improves on lump but
  loses to B/D**, because its narrowing leg is DCA, not ladder.
- VOO/QQQ: too few episodes (VOO −20% n=3, QQQ n=5 since 2016) — INCONCLUSIVE,
  direction same: ladder cuts maxDD roughly in half, costs median in widening,
  gains in narrowing.

**Recommendation (Muse advice, sized by Den):** widening dip → hybrid
50% now / 25% at −5pp deeper or +21d / 25% at −10pp deeper or +63d
(current MSFT/TSM plan shape). Narrowing dip → price ladder 25% ×4 at
−20/−25/−30/−35%, forced deploy at +126d. Never wait for momentum turn.

## Method

- Universes: Mag-7 pooled (AAPL MSFT GOOGL AMZN NVDA META TSLA), VOO, QQQ.
  Events 2016–2026: first close ≤ −20% (variant −25%) vs trailing 252d closing
  high, per episode — re-arm only after recovery above tier+10pp. This episode
  definition gives far fewer, less-clustered events than every-crossing counts
  in dip-regime-gates (Mag-7 −20%: 63 events, 31 OOS, 24 with full 252d).
- Credit: HYG/LQD adjusted-close ratio, 21d change <0 = widening (proxy for
  HY spread direction, labeled proxy; FRED HY OAS history capped ~3y).
- Deploy $1/event: A lump at event close; B ladder 25% at tier/−5/−10/−15pp
  vs event reference high, unfilled forced at +126d; C DCA 25% at 0/21/42/63d;
  D hybrid 50% event, 25% at −5pp or +21d, 25% at −10pp or +63d;
  E lump if widening else C; F lump at first close >50d MA, cap +126d.
  Idle cash earns BIL total return. Costs 5bps/buy; 10bps sensitivity below.
- Horizons 126/252d from event. IS event <2022 with purge (252d window
  crossing 2022 dropped), OOS ≥2022 headline. Trials N=72 primary cells
  (6 strategies × 3 universes × 2 tiers × 2 horizons) + credit splits
  exploratory; winner judged with median-of-trials context, not alone.
- Benchmarks: lump A (buy-and-hold from event), VOO same windows (chart +
  beta/alpha), random-day lump same asset (Mag-7 med252 1.295, VOO 1.169,
  QQQ 1.252 — random days include bull-market days, so this benchmarks entry
  timing, not deployment; deployment ranking is relative within event).
- Audit: independent recomputation matched — Mag-7 −20% OOS narrowing
  B med252 0.9441 (n=14); −25% OOS widening A med252 1.3796 (n=11);
  single-event manual AAPL 2022-05-12 lump 1.21360 both paths.

## Results (median $1 at 252d; maxDD = median worst drawdown first 126d)

### Mag-7 −20% OOS (24 events with 252d)

| Strat | med126 | med252 | p10 252 | maxDD126 | regret252 | full deploy | P>lump |
|---|---|---|---|---|---|---|---|
| A lump | 1.086 | 1.110 | 0.600 | −22.8% | 0.073 | 0d | — |
| B ladder | 1.076 | **1.161** | 0.682 | **−14.2%** | **0.025** | 126d | 0.993 |
| C DCA | 1.024 | 1.112 | 0.679 | −22.1% | 0.077 | 63d | 0.589 |
| D hybrid | 1.108 | 1.152 | 0.638 | −22.8% | 0.062 | 36d | 0.992 |
| E credit-cond | 1.090 | 1.117 | 0.679 | −22.6% | 0.045 | 63d | 0.432 |
| F wait MA | 1.007 | 1.073 | 0.617 | −22.8% | 0.111 | 32d | 0.083 |

### Mag-7 −20% by credit (OOS)

| Subset | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| widening med252 (n=11) | 1.233 | 1.247 | 1.214 | **1.260** | 1.233 | 1.197 |
| widening maxDD126 | −20.7% | −9.9% | −9.4% | −18.1% | −20.7% | −8.9% |
| narrowing med252 (n=14) | 0.847 | **0.944** | 0.905 | 0.887 | 0.905 | 0.897 |
| narrowing maxDD126 | −33.6% | −27.3% | −27.5% | −29.2% | −27.5% | −33.0% |

Full-period context (labeled, not evidence): widening A 1.439 / D 1.481 /
B 1.271; narrowing B 1.216 / C 1.236 / A 1.139. IS purged −20%: A 1.502,
D 1.550, B 1.377 — ladder cost in IS, gain in OOS; regime split is the
consistent part (narrowing ladder wins IS+OOS direction, widening lump/hybrid).

### Mag-7 −25% OOS

| Subset | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| all med252 | 1.131 | **1.238** | 1.088 | 1.160 | 1.198 | 1.117 |
| widening med252 (n=11) | **1.380** | 1.311 | 1.310 | 1.314 | **1.380** | 1.264 |
| narrowing med252 | 0.874 | **0.936** | 0.888 | 0.882 | 0.888 | 0.845 |
| all maxDD126 | −29.2% | −17.2% | −26.1% | −26.8% | −26.2% | −26.1% |

### VOO / QQQ (INCONCLUSIVE, n≤5 episodes)

VOO −20% OOS n=2: A 1.172, D 1.168, B 1.133; maxDD B −3.0% vs A −12.1%.
QQQ −20% OOS n=3: B 1.126, F 1.081, D 1.073, A 1.017; maxDD B −10.0% vs
A −21.6%. QQQ widening single episode: lump 1.440 vs ladder 1.126 (fast
bounce, ladder forced late). Direction matches Mag-7; no verdict.

### Beta/alpha vs VOO (event 252d returns, rf=0)

| Strat | beta full | alpha full | beta OOS | alpha OOS |
|---|---|---|---|---|
| A lump | 2.44 | −0.035 | 2.28 | −0.135 |
| B ladder | 1.84 | +0.027 | 1.85 | −0.063 |
| C DCA | 1.74 | +0.024 | 1.85 | −0.085 |
| D hybrid | 2.23 | −0.007 | 2.13 | −0.105 |
| E credit-cond | 2.13 | +0.013 | 2.03 | −0.078 |
| F wait MA | 2.03 | −0.023 | 1.85 | −0.123 |

Ladder/DCA cut beta ~25% vs lump; OOS alpha negative for all (2022-heavy
events vs VOO same windows) — deployment choice is risk shaping, not alpha.

### OOS sub-period, Mag-7 −20% med252 by event year

| Year | n | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| 2022 | 10 | 0.695 | 0.783 | 0.812 | 0.738 | 0.812 | 0.798 |
| 2023 | 1 | 0.825 | 0.917 | 0.832 | 0.867 | 0.832 | 0.780 |
| 2024 | 4 | 1.570 | 1.524 | 1.453 | 1.549 | 1.531 | 1.442 |
| 2025 | 9 | 1.141 | 1.271 | 1.254 | 1.178 | 1.252 | 1.092 |
| 2026 | 7 | — | — | — | — | — | — |

Ladder/hybrid beat lump in 2022/2023/2025, lose slightly in 2024 fast bounce.
2026 events lack 252d outcome yet. 2× costs (10bps): widening OOS med252
unchanged ranking (D 1.259 > B 1.247 > A 1.232).

## Caveats / OOS limits

OOS is a filter, not a certificate: one macro era (post-COVID/high rates/AI
boom, no 2008-type crisis); events cluster (2022, 2025 = most OOS episodes,
effective independent n ≪ 24); overlapping 252d windows make bootstrap P
optimistic; one split = one draw; N=72 cells tried. Mag-7 is a hindsight
universe (today's winners) — levels flattered, deployment ranking less so.
Credit proxy is HYG/LQD direction, not spread level. Entry at event close
assumes same-close execution on signal bar (prior suites' convention);
next-close would shave all strategies similarly. Taxes ignored.
