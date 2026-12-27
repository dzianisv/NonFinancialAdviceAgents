# H-117 — "Internal Bar Strength" (IBS) rule (Instagram reel) on SPY

**Verdict: FAIL** (as a return strategy, house mechanical rule). The rule
is real — it beats a random same-exposure control out-of-sample at
P = 0.98 and reproduces the reel's claimed stats closely (below) — but
it returned **+28.05% OOS (2022–2026) against +66.59% for buy-and-hold
SPY**, and losing to buy-and-hold is failing as a return strategy
whatever the win rate. What it does deliver is drawdown control:
maxDD −11.89% vs −24.50% at 25.2% time-in-market. That is insurance
priced at ~5.7 pp/yr of OOS CAGR, not a return edge over holding.

## The claim

Source: Instagram reel by @italian_founder (Giacomo Ghinelli), posted
2026-12-16 — https://www.instagram.com/reel/DhArJgdox8I/

> Internal Bar Strength, S&P 500. At 15:55 New York: where is price in
> today's range? 0 = the low, 1 = the high. Below 0.20: buy. Sell at a
> later 15:55 check above 0.5. No stop, no target.
> Claimed: win rate 62%, profit factor 1.40, profitable 10 of 11
> years. His backtest: tick data, 4 Jan 2016 – 26 Sep 2026, real
> broker costs (spread, commission, swap) plus slippage.

Unlike most reels, the rules are complete — **trial count N = 1**,
zero parameters selected anywhere in this suite.

## Claim check — his stats vs our reproduction (his window, 2016-01-04..2026-09-26)

| Stat | Claimed | Reproduced (SPY daily bars) |
|---|---:|---:|
| Win rate | 62% | **62.5%** (360 trades) |
| Profit factor | 1.40 | **1.49** |
| Profitable years | 10 of 11 | **9 of 11** (2018 −14.23%, 2026 −0.09%) |

His claim is essentially honest for the rule as printed: win rate and
profit factor reproduce within noise on a different instrument feed
(SPY ETF daily bars vs his S&P 500 tick feed) and house costs instead
of his broker costs. The profitable-year count is one short — 2018 is
the big miss (−14.23% here), and 2026 (Jan–Sep) is fractionally
negative (−0.09%) where his count needs it positive.

## Method (pre-declared)

- **Asset: SPY** daily OHLC (adjusted), 2005-01-03..2026-12-24. He
  trades the index/CFD; SPY is the house test asset.
- **IBS = (close − low)/(high − low)** of the completed bar; the close
  stands in for the 15:55 check (declared). Zero-range bar = 0.5.
- **Execution at the signal day's close** — the reel decides at 15:55,
  five minutes before the close, on a nearly complete bar. This is
  the one deliberate deviation from the house next-close convention;
  the next-close row is reported as a robustness check (OOS +25.27%
  vs +28.05% — the result does not hinge on it).
- **Rule:** flat → buy at close when IBS < 0.20; long → sell at close
  when IBS > 0.50. No stop, no target, as printed.
- **Costs:** 5 bps per leg (house floor). His claim used real broker
  costs incl. spread/swap/slippage — not identical, gap noted.
  Turnover is high (758 round trips in 22 years); the 2×-cost row
  matters and is reported.
- **Split:** IS < 2022, OOS ≥ 2022 (headline). Nothing was selected
  on IS — the split is used only for judging.
- **Benchmarks:** buy-and-hold SPY; random control = the strategy's
  own held vector permuted inside the window (same time-in-market),
  5,000 permutations, same cost model.
- **Alpha/beta:** daily Jensen regression vs SPY (the asset is SPY,
  so this is the timing overlay's alpha at its beta); rf schedule
  5% pre-2005 / 3% 2005–2020 / 4% after.

## Results

| Period | Strategy total | CAGR | maxDD | Exposure | B&H total | B&H CAGR | B&H maxDD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full 2005–2026 | +399.98% | 7.60% | −18.85% | 23.9% | +817.14% | 10.61% | −55.19% |
| IS 2005–2021 | +290.45% | 8.35% | −18.85% | 23.5% | +450.54% | 10.56% | −55.19% |
| **OOS 2022–2026** | **+28.05%** | **5.10%** | **−11.89%** | **25.2%** | **+66.59%** | **10.81%** | **−24.50%** |

OOS trades: n = 170, median +0.29%, win rate 62.4%, PF 1.36.
Random control OOS: median total −9.98% (p10 −27.68, p90 +11.91),
**P(random < strategy) = 0.9818** — the timing genuinely beats random
same-exposure timing. Alpha/beta vs SPY: full +1.58%/yr at beta
0.358; OOS **−1.06%/yr** at beta 0.325 (the overlay's alpha decayed
in the OOS era). 2× costs: OOS total falls to **+8.08%** — the rule
survives doubling but gives back most of the gain; at 339 OOS
switches, costs are a first-order term, not a footnote.

OOS by year (strategy vs B&H): 2022 **+9.16 vs −18.18** (the year the
design earns its keep), 2023 +6.31 vs +26.18, 2024 +11.70 vs +24.89,
2025 +2.28 vs +17.72, 2026 −3.41 vs +9.76. The pattern is the classic
mean-reversion-overlay shape: wins the bear year, surrenders most of
every bull year.

## Verdict mechanics

FAIL = P ≤ 0.50 OR OOS total < buy-and-hold OOS total. Here P = 0.9818
and n = 170 ≥ 20 and the strategy beats the random median — but
+28.05% < +66.59%, so the mechanical verdict is **FAIL as a return
strategy**. As drawdown insurance it is honestly priced above:
roughly half the drawdown for ~5.7 pp/yr of CAGR in this era, and it
degrades sharply at 2× costs. It is not a PASS and must not be cited
as one.

## Caveats

- OOS is one macro era (2022 bear, AI bull, 2025 drawdown, 2026
  crash); entries cluster in selloffs, so effective independent
  sample is below the 170-trade count; bootstrap P is an upper bound
  on confidence. One split = one draw.
- Same-close execution is a deliberate, declared deviation (see
  Method); the next-close sensitivity is close (+25.27% OOS), so the
  verdict does not turn on it.
- Cash earns 0% — conservative against the strategy by roughly the
  T-bill yield on ~75% of days.
- SPY ≠ his S&P 500 CFD: dividend-adjusted ETF bars vs index ticks,
  house 5 bps vs his broker cost stack. The claim-check agreement
  suggests the gap is small for WR/PF; it is not zero.
- Audit: `audit.py` recomputes all headline cells by an independent
  loop-based path — AUDIT PASS (9/9 cells).

![chart](img/chart.webp)
