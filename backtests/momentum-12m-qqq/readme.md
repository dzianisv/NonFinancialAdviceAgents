# H-120 — "12-month momentum" rule (Instagram reel) on QQQ

**Verdict: FAIL** (house mechanical rule) — the closest of the four
reel strategies, and the one where the reel's claimed stats genuinely
reproduce. Out-of-sample the rule returned **+69.84% vs +76.40% for
buy-and-hold QQQ** — it loses to holding, which the house rule scores
as FAIL as a return strategy — while taking roughly **half the
drawdown (−13.65% vs −26.11%)** at 80% time-in-market, and beating
the random control's median. The shortfall is the explicit price of
that drawdown cut: ~0.9 pp/yr of CAGR in this era. P vs random is
only 0.6752 and OOS episodes n = 1 (a single held stretch dominates
the window), so even a drawdown-adjusted claim would be
INCONCLUSIVE-grade evidence, not a PASS.

## The claim

Source: Instagram reel by @italian_founder (Giacomo Ghinelli), posted
2026-12-16 — https://www.instagram.com/reel/DhArJgdox8I/

> 12-month momentum, Nasdaq 100. First of the month: hold it only if
> last month closed above the close 12 months earlier. No stop, no
> target.
> Claimed: win rate 61%, profit factor 1.64, profitable 8 of 11
> years. His backtest: tick data, 2016–2026, real broker costs.

Rules complete — **trial count N = 1**, zero parameters selected.

## Claim check — his stats vs our reproduction (held months Jan 2016..Sep 2026)

| Stat | Claimed | Reproduced (QQQ monthly) |
|---|---:|---:|
| Win rate | 61% | **65.8%** of holding months (114 months) |
| Profit factor | 1.64 | **2.27** |
| Profitable years | 8 of 11 | **8 of 11** (exact) |

Definitions are ours (declared): win rate / PF over completed holding
months; profitable years = calendar years with positive strategy
return. His per-trade definitions are not printed, so exact equality
is not expected — but the profitable-year count matches exactly and
WR/PF reproduce in the same zone (ours higher: monthly marking on an
ETF vs his tick/CFD accounting, and our 5 bps switch cost is charged
on ~17 switches in 22 years — near-zero either way). Of the four
strategies in this reel, this is the claim that survives contact
with independent data.

## Method (pre-declared)

- **Asset: QQQ**, month-end adjusted closes, data 2004-01-02..
  2026-12-24 (first held month Feb 2005).
- **Rule:** hold during month m iff the prior month-end close is
  above the close 12 month-ends earlier. Signal from completed
  months only; position effective for the whole next month; switch
  cost 5 bps charged in the first month the new position is held.
- **Costs:** 5 bps per switch (house floor). The rule switches 17
  times in 22 years; 2× costs move the OOS total from +69.84% to
  +69.67% — costs are immaterial here, stated plainly.
- **Cash earns 0%** while out (stated; conservative against the
  strategy by the T-bill yield on 20% of OOS months).
- **Split:** IS = held months < 2022, OOS ≥ 2022 (headline). Nothing
  selected on IS.
- **Benchmarks:** buy-and-hold QQQ; random control = the OOS
  held-month vector permuted (same time-in-market), switch costs
  recomputed per draw, 5,000 draws; SPY for alpha/beta and chart.
- **Alpha/beta:** monthly position mapped onto daily bars vs SPY,
  Jensen; rf 5% pre-2005 / 3% 2005–2020 / 4% after.

## Results

| Period | Strategy total | CAGR | maxDD | Exposure | B&H QQQ total | B&H CAGR | B&H maxDD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full 2005–2026 | +1,460.04% | 13.41% | −21.91% | 87.5% | +2,045.03% | 15.07% | −49.74% |
| IS 2005–2021 | +818.55% | 14.08% | −21.91% | 89.7% | +1,115.98% | 15.99% | −49.74% |
| **OOS 2022–2026** | **+69.84%** | **11.38%** | **−13.65%** | **80.0%** | **+76.40%** | **12.24%** | **−26.11%** |

OOS detail: 48 of 60 months held; holding-month win rate 60.4%, PF
1.76, median holding month +1.34%. Episodes n = **1** — after exiting
in the 2022 bear, the rule re-entered once and has been long since;
the OOS "test" is largely one episode, which caps the evidence
however the totals look. Random control OOS: median +56.17% (p10
+22.65, p90 +98.91), **P = 0.6752**. Alpha/beta vs SPY: full
+4.24%/yr at beta 0.709; OOS +1.75%/yr at beta 0.883.

OOS by year (strategy vs B&H): 2022 **−21.21 vs −32.58** (out for
much of the bear after eating Q1 — the 12-month lookback is slow by
design), 2023 +27.58 vs +54.86 (re-entry lag costs half the rebound
year), 2024–2026 identical to B&H (signal never turned off).

## Verdict mechanics

FAIL = P ≤ 0.50 OR OOS total < buy-and-hold OOS total. P = 0.6752
passes the first leg; +69.84% < +76.40% fails the second →
**FAIL as a return strategy**. For the record: the drawdown leg is
real (−13.65% vs −26.11% maxDD, and −21.91% vs −49.74% over the full
window) — this is the one panel of the reel that behaves like the
classic time-series-momentum insurance it resembles. But insurance
that costs return is graded as insurance, not as a return PASS, and
with n = 1 OOS episode it could not have passed the house bar
(P ≥ 0.95, n ≥ 20) in any case.

## Caveats

- OOS is one macro era and, for this rule, effectively one episode —
  entries cluster and the effective sample is tiny; P is an upper
  bound on confidence. One split = one draw.
- Cash at 0% understates the strategy by the T-bill yield on out
  months (~20% of OOS months at ~4% ≈ +0.8 pp/yr if modelled) —
  enough to narrow, not erase, the OOS gap to buy-and-hold.
- Monthly closes vs his tick feed: the signal is monthly, so bar
  granularity barely matters here — this is the most faithful of the
  four reproductions.
- Audit: `audit.py` recomputes all headline cells by an independent
  month-loop path — AUDIT PASS (5/5 cells).

![chart](img/chart.webp)
