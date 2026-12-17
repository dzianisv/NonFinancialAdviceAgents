# Public.com SMH agent rule — house-standard backtest

Run 2026-12-16. Question: does the live Public SMH agent rule (activated
2026-12-15) pass the house standard (Den 2026-12-12/16)? Dec 15 claim was
14.4% CAGR / 71% win, best of 46 ETFs, no benchmark, no OOS — presented as
"works" without proof (failures page entry 34). This run settles it.

## Rule (exact, from `backtests/public-dip-in-uptrend/backtest.py`)

Signal at close t: adjusted close crosses below EMA20 while above EMA200.
Max 1 signal per ISO week. Entry next session open. Exit +8% / −10%
(first close beyond, exit next open) / 30 sessions. One position.
Idle cash in SGOV (live version); SGOV data starts 2020-06, cash 0% before.
Daily bars approximate the hourly agent. Costs 5bps per leg.
Data: Yahoo adjusted daily, signals 2016-01-01–2026-12-16.
IS <2022-01-01, OOS ≥2022-01-01 (headline).

## Signal test (SMH entry forward returns vs random day)

| Period | Horizon | n | Median | Random | P | Verdict |
|---|---|---:|---:|---:|---:|---|
| IS | 21d | 75 | +4.97% | +3.33% | 0.983 | PASS |
| IS | 42d | 75 | +6.19% | +5.86% | 0.619 | INCONCLUSIVE |
| IS | 63d | 75 | +8.44% | +8.41% | 0.503 | INCONCLUSIVE |
| **OOS** | **21d** | **59** | **+1.00%** | **+1.91%** | **0.238** | **FAIL** |
| **OOS** | **42d** | **58** | **+1.29%** | **+4.79%** | **0.061** | **FAIL** |
| **OOS** | **63d** | **57** | **+3.52%** | **+8.68%** | **0.066** | **FAIL** |

Entry timing has no edge OOS; buying SMH on a random day beat the signal
at every horizon since 2022.

## Strategy test (full rule with exits, cash in SGOV)

58 trades, 76% win, 45% time in market. Exits: 26 TP / 11 SL / 21 time.

| | Full 2016–26 CAGR | IS CAGR | OOS CAGR | OOS maxDD |
|---|---:|---:|---:|---:|
| Strategy | +18.6% | +28.3% | +7.4% | −24.2% |
| SMH buy-and-hold | +30.2% | +35.9% | +23.2% | −45.1% |
| VOO buy-and-hold | +13.9% | +17.7% | +9.4% | −24.5% |

Loses to SMH buy-and-hold in every period, by ~16pp/year OOS. OOS it also
loses to VOO buy-and-hold with the same drawdown. Win rate is high because
exits cap gains at +8% while the underlying ran; cash idle 55% of the time.

![Equity curves: strategy vs S&P 500 (VOO) vs SMH buy-and-hold](img/chart.webp)

Chart (`img/chart.webp`, Den 2026-12-16 rule — strategy vs S&P 500 vs
buy-and-hold of the asset, same period, normalized to 1.0 at 2016-01-01,
log scale, IS/OOS boundary 2022-01-01 marked): strategy CAGR full +18.6% /
OOS +7.4%; SMH buy-and-hold full +30.2% / OOS +23.2%; S&P 500 buy-and-hold
(VOO) full +13.9% / OOS +9.4%.

## Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 0.49 | +12.0% | 2,754 |
| IS | 0.50 | +17.8% | 1,510 |
| OOS | 0.48 | +4.8% | 1,244 |

Positive alpha vs VOO is the semiconductor tilt (SMH exposure at ~0.5 beta
because cash sits idle 55% of the time), not rule skill: the same exposure
held outright (SMH buy-and-hold) made +30.2%/+23.2% CAGR full/OOS, and the
signal itself FAILs vs random OOS. Alpha vs the wrong benchmark does not
rescue the rule.

## Selection-bias check

Dec 15 46-ETF list was not saved; reran the 18 recoverable names
(README tables + broad set). SMH still ranks 1/18 by strategy CAGR
(+18.6% vs median ETF +11.0%) — but that is because SMH itself rose most
(B&H +30.2%). **Every one of the 18 ETFs: strategy CAGR below its own
buy-and-hold CAGR** except MDY (+11.4% vs +10.2%). The rule subtracts
return on essentially every asset; picking SMH picked the strongest asset,
not a working rule.

## TSM continuity

Dec 15 reported 45 trades / 62% win / 8.2% CAGR (SMA200, no weekly cap,
10y window from Dec 2016, signals from ~Sep 2017). This run (signals from
2016, SGOV cash): SMA200 no-cap 56 trades / 64% / +11.5% CAGR vs B&H
+31.4%; EMA200+weekly 58 / 66% / +13.1% vs +31.4%. Difference is window
and cash yield, not rule change. Conclusion unchanged: far below B&H.

## Verdict

- Beats random? **No — FAIL all OOS horizons.**
- Beats buy-and-hold? **No — not SMH, not VOO (OOS).**
- Keep or kill? Evidence says kill as a return strategy. It is a
  small-money live agent test; as an investment rule it is disproven.
  Den decides stopping.

## Caveats

- Daily bars vs hourly live agent; intraday touches missed.
- Hindsight asset choice (SMH picked after seeing Dec 15 results).
- SGOV cash 0% before 2020-06 understates IS strategy return slightly.
- No tax; short-term gains on every trade.
- Audit: OOS 42d cell (n=58, +1.29%) and trade count/product
  (58 trades, +479.3% ex-cash vs +548.0% curve incl. SGOV) recomputed
  independently via yfinance/pandas, exact.

Run: `python3 test.py` → `results.json`, `img/chart.webp`, `log`
(run input + full printed output; `chart.png` / `public-smh-chart.png`
are identical PNG copies kept for old links).

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
