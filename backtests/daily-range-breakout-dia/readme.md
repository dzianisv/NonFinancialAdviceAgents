# H-119 — "Daily Range Breakout" rule (Instagram reel) on DIA — hourly approximation

**Verdict: INCONCLUSIVE — capped by data, declared before the run.**
The rule needs intraday bars; free data (yfinance) holds only ~730
days of DIA hourly bars (2024-01-30..2026-12-24), entirely inside the
house OOS era, so **no in-sample period exists and the IS/OOS split
cannot be run**. Hourly bars also cannot see his 09:00–09:30 opening
range or the intrabar order of stop fills. No PASS/FAIL is forced on
that basis. The numbers on the approximated window are bad — strategy
**−37.46%** vs buy-and-hold DIA **+37.44%** over the same days, win
rate 39.9% vs his claimed 61% — but they grade *our hourly
approximation*, not his tick strategy, and the readme says so
wherever they appear.

## The claim

Source: Instagram reel by @italian_founder (Giacomo Ghinelli), posted
2026-12-16 — https://www.instagram.com/reel/DhArJgdox8I/

> Daily Range Breakout, US30 ("Daily 30"). 09:00–09:30: record the
> high and low of the first half-hour. Buy stop at the high, sell
> stop at the low, the first fill cancels the other. Exit at 21:00.
> Claimed: win rate 61%, profit factor 1.52, profitable 9 of 11
> years. His backtest: tick data, 2016–2026, real broker costs.

## Data limits (the reason for the grade cap)

1. **Window:** 726 session days, 2024-01-30..2026-12-24 — all ≥ 2022.
   There is no IS; a single-regime ~2.9-year window is one draw.
2. **Opening range:** his is 09:00–09:30 (on a US30 CFD that trades
   pre-market). DIA trades from 09:30, and hourly bars are the
   finest free granularity, so our range is the **first hourly bar,
   09:30–10:30 ET** — a different, wider range. A wider range means
   fewer, later breakouts; this changes the strategy, not just its
   measurement.
3. **Intrabar order:** when one hourly bar crosses both triggers
   (18 days), the fill side is assumed to be the trigger closer to
   the bar's open (declared). Tick data would resolve these; hourly
   bars cannot.
4. **Exit:** his 21:00 is CFD broker-server time; ours is the close
   of the last session bar (16:00 ET).
5. **Claim reproduction: NOT REPRODUCIBLE.** No free intraday data
   exists for 2016–2023; his claimed window cannot be rebuilt at
   all. This is a data verdict, not a finding about his numbers.

## Method (pre-declared)

- **Asset:** DIA 1h bars (adjusted), session bars 09:30..15:30 ET;
  days with ≥ 3 session bars kept (half days exit at their last bar).
- **Rule:** opening range = first session bar's high/low. From the
  second bar: buy stop at the range high, sell stop at the range
  low; first fill cancels the other (≤ 1 trade/day). Stop fill at
  the trigger, or the bar's open on a gap through it. Exit at the
  session close.
- **Costs:** 5 bps per leg; short borrow ignored (stated). Trials
  N = 1 — no parameters exist to select.
- **Benchmarks:** buy-and-hold DIA over the identical window;
  random control = each day, enter long/short (coin flip) at the
  open of a uniformly random bar from the second bar on, exit at
  the close, same costs — 5,000 full-window draws. The control's
  average holding time is shorter than the strategy's (noted).
- **Alpha/beta:** daily strategy returns vs SPY, Jensen, rf 4%.

## Results (approximated window only — context, not a grade)

| | Total | CAGR | maxDD | n trades | Win rate | PF |
|---|---:|---:|---:|---:|---:|---:|
| Strategy (hourly approx) | −37.46% | −14.95% | −42.51% | 694 | 39.9% | 0.70 |
| Buy-and-hold DIA, same window | +37.44% | — | −15.95% | — | — | — |

Trades fire on 95.6% of days; median trade −0.08%. Random control:
median total −51.61% (p10 −58.58, p90 −43.49), P(random < strategy)
= 0.9838 — the breakout timing beats random intraday entries, but
both bleed: random intraday long/short entries pay two cost legs a
day into a market whose gains are mostly overnight, and the control
being deeply negative makes P weak evidence. Alpha vs SPY −19.87%/yr
at beta 0.005. His claimed WR 61% / PF 1.52 are nowhere in this
window (39.9% / 0.70) — on a different range definition and bar
granularity, which is exactly why the grade is capped instead of
failed.

## What would make this testable

Tick or 1-minute bars for DIA (or a US30 CFD feed) covering
2016–2026, with the 09:00–09:30 ET range built from the instrument
he actually trades. With that, the standard house run applies:
IS < 2022 selection (none needed — N = 1), OOS ≥ 2022 headline,
claim reproduction on his exact window.

## Caveats

- Everything in the Results table is conditional on the hourly
  approximation in "Data limits" — do not cite −37.46% as the
  strategy's return; it is the approximation's return.
- Audit: `audit.py` recomputes all headline cells from prices.csv
  by an independent implementation — AUDIT PASS (6/6 cells). The
  audit validates the arithmetic of the approximation, not the
  approximation itself.

![chart](img/chart.webp)
