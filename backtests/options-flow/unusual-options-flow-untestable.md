# Unusual options flow — UNTESTABLE with free data

Signal as used in the stocks chat: unusual call/put volume and premium
(per the daily report's "Options flow" column — call/put walls, max pain,
net premium by expiry) as a buy/sell input.

Verdict: **UNTESTABLE**.

Reason: the signal needs historical options chains (strikes, open interest,
volume, premium by expiry, daily) to know what "unusual" meant on a past
date. No free source provides that:
- yfinance: current chains only, no history.
- CBOE delayed quotes: current only.
- SEC EDGAR: no options data.
- Free bulk options datasets (GitHub mirrors, etc.): partial, single-name
  (usually SPY only), gaps, no provenance — not a basis for a verdict.

What would make it testable: a historical options-chain dataset covering
the 30-name universe, daily, 2016–2026 (e.g., ORATS, Polygon Options,
OptionMetrics, CBOE DataShop). With that, the test is the same harness as
the straddle proxy: entry on an unusual-flow day (volume/OI z-score vs
its own history), forward returns 21/42/63d vs random timing, same
bootstrap confidence and verdict rule.

Until then the options-flow column in the daily report is description
only — it must never drive a BUY/SELL verdict.
