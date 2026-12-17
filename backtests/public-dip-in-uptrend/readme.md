# Public dip-in-uptrend backtest

Run 2026-12-15. Question: which Public.com Marketplace agent template and asset
make sense for a $1,348.71 test account?

## Strategy

Public template "Buy the dip in an uptrend", Den's variant: runs hourly, buys
a set amount of one symbol whenever price pulls back and touches/crosses below
its 20-day EMA, only while price stays above the 200-day EMA. Max 1 purchase
per week.

Backtest approximation: daily bars, signal at close, execute next open,
0.10% roundtrip cost, Yahoo Finance adjusted daily prices, Dec 2016–Dec 2026.
Trade version exits at +8% / -10% / 30 trading days. One position at a time,
full capital per trade (scale linearly to a $337 tranche).

## Asset sweep (dip-in-uptrend)

| Asset | Trades | Win | CAGR | Max DD | Buy-hold CAGR |
|---|---|---|---|---|---|
| SMH | 49 | 71% | +14.4% | -18.7% | +27.7% |
| NVDA | 56 | 68% | +21.7% | -27.8% | — |
| TSM | 48 | 62% | +9.3% | -21.7% | +28.7% |
| QQQ | 42 | 74% | +8.3% | -20.0% | +17.9% |
| SPY | 43 | 81% | +7.6% | -14.6% | — |
| VOO | 43 | 79% | +6.3% | -14.5% | +13.3% |
| GOOG | 45 | 60% | +7.9% | -35.6% | +20.4% |

Verdict: SMH fits best. NVDA backtests higher but Den already holds 1,027
shares (concentration) and picking the max backtest is overfitting; SMH is the
diversified version of the same theme. GOOG is worst fit (-35.6% DD, already
883 shares held).

Accumulation version on TSM ($100/signal, 103 signals): +281% on money
invested vs weekly DCA +342% vs lump sum +916%. Cash sits idle ~65% of the
time, so every variant loses to buy-and-hold in a bull decade. This is an
agent test, not a return strategy.

State on 2026-12-15: SMH, QQQ, VOO, GOOG, TSM all below their 200-day EMA.
The uptrend filter blocks all buys until the trend recovers. That is the
filter working, not a bug.

## ETF sweep (46 ETFs, dip-in-uptrend, top by CAGR/DD)

| ETF | Trades | Win | CAGR | Max DD | CAGR/DD |
|---|---|---|---|---|---|
| MDY | 44 | 66% | +9.3% | -11.4% | 0.82 |
| SMH | 49 | 71% | +14.4% | -18.7% | 0.77 |
| RSP | 45 | 69% | +8.5% | -11.7% | 0.73 |
| IWM | 41 | 68% | +7.3% | -12.4% | 0.59 |
| VGT | 42 | 64% | +10.1% | -17.9% | 0.56 |
| SPY | 43 | 81% | +7.6% | -14.6% | 0.52 |
| PPA | 44 | 70% | +9.7% | -19.0% | 0.51 |
| QQQ | 42 | 74% | +8.3% | -20.0% | 0.42 |

No ETF beats SMH on CAGR. MDY/RSP are better risk-adjusted (half the
drawdown, two-thirds the return).

## Semiconductor ETFs (dip-in-uptrend)

| ETF | Trades | Win | CAGR | Max DD | Buy-hold CAGR |
|---|---|---|---|---|---|
| SMH | 49 | 71% | +14.4% | -18.7% | +27.7% |
| FTXL | 53 | 66% | +14.4% | -30.6% | +22.4% |
| SOXX | 53 | 64% | +9.4% | -31.1% | +25.1% |
| XSD | 53 | 66% | +8.5% | -21.4% | +21.8% |
| PSI | 51 | 59% | +6.3% | -36.2% | +21.7% |
| SOXQ (from 2021) | 27 | 63% | +5.5% | -29.1% | +22.3% |
| SOXL (3x) | 70 | 59% | +3.4% | -60.9% | +16.2% |
| USD (2x) | 68 | 57% | +2.5% | -47.1% | +36.0% |

SMH is the best semiconductor ETF for this strategy: same CAGR as FTXL with
far less drawdown. Leveraged versions (USD, SOXL) destroy the strategy —
volatility triggers the -10% stop constantly.

## Mag7 single names (dip-in-uptrend)

| Stock | Trades | Win | CAGR | Max DD | Above 200EMA 2026-12-15 |
|---|---|---|---|---|---|
| NVDA | 56 | 68% | +21.7% | -27.8% | no |
| MSFT | 41 | 68% | +8.3% | -27.0% | no |
| GOOG | 45 | 60% | +7.9% | -35.6% | no |
| AMZN | 49 | 55% | +4.9% | -28.3% | yes |
| META | 42 | 62% | +4.2% | -40.0% | yes |
| AAPL | 43 | 53% | +3.7% | -33.5% | yes |
| TSLA | 50 | 56% | -0.9% | -67.3% | no |

Only NVDA beats SMH; the rest are worse, TSLA negative. Single-name risk
without single-name return.

## Template comparison (same exit framework)

| Template | SMH CAGR | SMH DD | QQQ CAGR | QQQ DD |
|---|---|---|---|---|
| Dip-in-uptrend | +14.4% | -18.7% | +8.3% | -20.0% |
| Grid -5%/+5% | +13.7% | -32.3% | +4.3% | -27.6% |
| Basic dip -3% day | +10.3% | -40.8% | +1.6% | -27.1% |
| RSI<30 buy | +6.7% | -15.3% | +7.8% | -20.0% |
| Bollinger lower band | +2.1% | -28.4% | +1.5% | -25.1% |
| Cross below 200SMA | -0.9% | -29.8% | -3.1% | -31.1% |
| Buy close / sell open | +0.1% | — | -12.1% | — |

Dip-in-uptrend is the best template tested on both assets. The prior live
agent rule (TSM -3% day and VOO -2% day, buy $100) backtested +53.6% total,
4.8% CAGR, -38.4% DD on TSM, negative since 2021 — worse.

## Caveats

- Daily bars approximate an hourly agent; intraday touches are missed.
- Universe is today's winners (hindsight); CAGR is inflated.
- Exit rules (+8/-10/30d) are ours, not the template's; holding 30 days with
  no TP/SL did better on TSM (+219% total). Entry timing carries the edge.
- No tax modeled. Short-term gains on every trade.

Run: `python3 backtest.py`

## Layout audit (Dec 16, 2026)

- Verdict: FAIL vs buy-and-hold (superseded by public-smh suite).
- `test.py` is the standard entrypoint; it runs: `backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- No `img/chart.webp`: no equity series or chart was stored by the original run, and the verdict is FAIL/superseded, so no chart was regenerated. Rerun `test.py` to produce fresh output before any reuse.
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
