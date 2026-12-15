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

## Template comparison (same exit framework)

SMH: dip-in-uptrend +14.4% CAGR / -18.7% DD; grid -5%/+5% +13.7% / -32.3%;
basic dip -3% day +10.3% / -40.8%; RSI<30 +6.7% / -15.3%; Bollinger lower
+2.1%; cross below 200SMA -0.9%; buy-close/sell-open +0.1%.

QQQ: dip-in-uptrend +8.3% / -20.0%; RSI<30 +7.8% / -20.0%; grid +4.3%;
basic dip +1.6%; Bollinger +1.5%; cross below 200SMA -3.1%;
buy-close/sell-open -12.1% CAGR.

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
