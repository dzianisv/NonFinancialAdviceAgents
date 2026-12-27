# H-118 — "Turnaround Tuesday" rule (Instagram reel) on DIA

**Verdict: FAIL.** Tested exactly as the task spec operationalized the
reel's printed fragment — buy every Tuesday at the open, stop at
Monday's daily low, exit at Tuesday's close — the rule loses money in
every period and every variant: primary OOS **−23.11%** vs buy-and-hold
DIA **+51.36%**, P = 0.34 against a matched random-day control (it is
worse than running the same machinery on random days). His claimed
stats do **not** reproduce: win rate **29.5% vs claimed 68%**, PF
**0.50 vs 1.19**, profitable years **0 of 11 vs claimed 9 of 11**.

That gap has a named cause, stated plainly: **the reel does not print
an exit rule, and "Turnaround Tuesday" as a named pattern normally
carries a Monday-direction condition the reel also omits.** The
printed fragment underdetermines the strategy. What is falsified here
is the fragment as operationalized below — on daily bars, with the
spec's exit. His tick-data version, with whatever exit he actually
runs, is a different (untestable-from-the-reel) claim. See Caveats.

## The claim

Source: Instagram reel by @italian_founder (Giacomo Ghinelli), posted
2026-12-16 — https://www.instagram.com/reel/DhArJgdox8I/

> Turnaround Tuesday, US30. Monday: from 09:30, track the high and
> low of the first six hourly bars. Buy Tuesday at 09:30. Stop on the
> other side. No target.
> Claimed: win rate 68%, profit factor 1.19, profitable 9 of 11 years.
> His backtest: tick data, 2016–2026, real broker costs.

Exit and any Monday-direction condition are **not printed**.

## Method (pre-declared)

- **Asset: DIA** daily OHLC (adjusted), 2005-01-03..2026-12-24.
- **Primary (as printed + spec exit):** buy every Tuesday at the
  open; stop = Monday's **daily** low (daily bars stand in for
  Monday's first-six-hours range — declared; the daily low is lower,
  so our stop is *wider* than his, which if anything flatters the
  rule); exit at the stop (at the open if Tuesday gaps below it),
  otherwise at Tuesday's close. No target, as printed.
- **Secondary (trial 2 of 2, disclosed):** the classic variant — buy
  only after a down Monday (Monday close < Friday close).
- **Trials N = 2.** Nothing else was tried or selected.
- **Costs:** 5 bps per leg; 2× sensitivity on the primary (OOS
  −40.66% — costs deepen the loss but are not its cause; at 5 bps the
  primary is already −23.11%).
- **Benchmarks:** buy-and-hold DIA; random control = the same trade
  machinery (buy at open, stop at prior session's low, exit at
  close/stop) on the same number of randomly chosen **non-Tuesday**
  days, 5,000 draws — this isolates the Tuesday choice itself.
- **Alpha/beta:** daily strategy returns (trade booked on its
  Tuesday) vs SPY, Jensen; rf 5% pre-2005 / 3% 2005–2020 / 4% after.
- **Split:** IS < 2022, OOS ≥ 2022 (headline).

## Results — primary variant

| Period | Strategy total | CAGR | maxDD | Trades n | Win rate | PF | B&H DIA total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full 2005–2026 | −70.49% | −5.40% | −70.57% | 1,135 | 31.5% | 0.61 | +660.47% |
| IS 2005–2021 | −61.62% | −5.48% | −62.15% | 876 | 31.5% | 0.61 | +402.44% |
| **OOS 2022–2026** | **−23.11%** | **−5.15%** | **−25.33%** | **259** | **31.7%** | **0.62** | **+51.36%** |

Half of OOS trades (50.6%) are stopped out at Monday's low; the median
trade is −0.10% — the round-trip cost alone. The machinery itself is
the bleed: the random-day control running identical mechanics loses
too (median total −20.35%), because buying the open and exiting the
same close captures only the intraday leg of a market whose gains are
mostly overnight, minus a stop that truncates the left tail of the
day and minus costs. Tuesday is slightly *worse* than a random day
(**P = 0.3432**). Alpha vs SPY: −9.57%/yr OOS at beta 0.048.

Secondary (down-Monday) variant, OOS: −15.29%, n = 111, win rate
27.0%, PF 0.47, P = 0.1202 vs its matched control — the classic
condition makes it worse, not better, under this exit.

Claim check (his window 2016–2026, primary): n = 556 trades, win rate
29.5% (claimed 68), PF 0.50 (claimed 1.19), profitable years 0 of 11
(claimed 9 of 11) — negative in **every** year 2016–2026.

## Verdict mechanics

FAIL = P ≤ 0.50 OR OOS total < buy-and-hold. Both legs fail
(P = 0.3432; −23.11% < +51.36%), n = 259 ≥ 20. **FAIL.**

## Caveats

- **The missing exit is the whole ballgame.** If his actual exit is
  Wednesday's close, a trailing rule, or a close above Monday's high,
  his numbers could be real *for that strategy* — but that strategy
  is not the one printed. A claim whose decisive rule is unprinted
  is not reproducible, and the burden of the gap sits with the claim.
  What this suite proves: the printed fragment + the natural
  same-day exit, on daily bars, is a losing rule in every era, and
  the "Tuesday" in it contributes nothing (P = 0.34 vs random days).
- Daily bars vs his ticks: our stop (Monday's full-day low) is wider
  than his first-six-hours low; a narrower stop would stop out
  *more* often, so the bar gap does not explain the loss direction.
  Entry/exit prices (open/close) are bar-exact.
- If Monday is a holiday, the previous session stands in for Monday
  (declared). ~259 OOS Tuesdays over 5 years is the full count.
- OOS is one macro era; but this rule also loses in IS and in every
  single calendar year of the claim window — era is not the excuse.
- Audit: `audit.py` recomputes all headline cells by an independent
  vectorized path — AUDIT PASS (11/11 cells).

![chart](img/chart.webp)
