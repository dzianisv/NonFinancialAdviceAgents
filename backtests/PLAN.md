# Backtest plan — every advice in the stocks chat, tested one by one

Goal: no advice without a backtest. One suite per advice family, in this order. Each suite: script + JSON + one verdict line per signal. Home: `~/workspace/backtest/backtests/<suite>/`.

## Suites (in order)

1. **options-flow** — straddle-low proxy entry; drawdown tiers −15/−20/−25% vs trailing 252d high; unusual options flow (likely UNTESTABLE — paid data).
2. **peter-lynch-fundamentals** — trailing-PEG proxy < 1.0 buy, > 2.0 exit. PEG proxy = (price / TTM EPS) / (TTM EPS YoY growth %). Trailing, not forward — forward PEG history is not free data.
3. **weinstein-technical** — stage-2 entry (weekly close above a rising 30-week MA after being below); exit on first weekly close below the 30-week MA. Rule from `analyst-weinstein/scripts/stage_check.py`, never re-derived.
4. **ptr** — Pelosi / Trump / other members' trades (House PTR filings, Trump OGE). Signal date = filing date. Buy the traded name.
5. **insider** — open-market Form 4 buy clusters. Signal = buy in the week after the cluster.
6. **13f** — Bridgewater / Renaissance / Millennium (+ top-5) adds in QQQ names. Signal date = filing date. Note: 13F is stale by design (45-day lag, quarter-end snapshot).

## Universe

30 high-volume names across sectors, 10y+ history, no cherry-picking by outcome: NVDA, MSFT, AAPL, AVGO, GOOGL, META, AMZN, NFLX, JPM, BAC, GS, UNH, JNJ, LLY, CAT, HON, GE, HD, WMT, PG, PEP, XOM, CVX, LIN, NEE, AMGN, CRM, ORCL, ADBE, COST. Names dropped only for missing history, reason recorded.

## Shared method

- Benchmark: buying the same stock on a random day, same horizon. Every signal is judged against random timing, not against zero.
- Horizons: 21 / 42 / 63 trading days. Cost: 5 bps per round trip.
- Split: in-sample < 2022-01-01, out-of-sample ≥ 2022-01-01. OOS is the headline. No tuning on OOS.
- **Confidence (probability the signal helped):** bootstrap — 10,000 resamples of N random entry dates (same ticker, same horizon); P = fraction where random timing's median forward return is below the signal's. Also report win-rate vs unconditional with a two-proportion test.
- **Up / down:** % of signal entries with positive forward return, % negative, median move — signal vs random timing, per horizon.
- Verdict per signal: **PASS** if P ≥ 0.95 and OOS median > unconditional median and OOS n ≥ 20. **FAIL** if P ≤ 0.50 or OOS median < unconditional median. Else **INCONCLUSIVE**. Small n (< 20 OOS) can never PASS. Untestable with free data = **UNTESTABLE** + reason + what would make it testable.
- Free data only (yfinance OHLCV/financials, SEC EDGAR). Historical options chains are paid — the straddle is tested as a realized-vol proxy and labeled as such.

## Before building a suite — read the existing scripts first

- options-flow: `hidden_files/straddle-proxy-backtest.py` + `dip-duration-backtest.py` (Dec 11–12, 2026, goal folder) are the seed; the suite rerun adds the confidence bootstrap, it does not rebuild them.
- ptr: `backtests/congressional_backtest.py` already tests Pelosi 20% / McCaul 28% (2020–2026) — extend it (confidence metric, Trump OGE, current filings), do not rebuild from scratch.
- peter-lynch-fundamentals / weinstein-technical: `backtests/value_factor_backtest.py`, `quality_factor_backtest.py`, `momentum_backtest.py` are factor seeds — read them first; a new script must name the gap no existing script fills.
- Hindsight caveat: the 30-name universe is today's liquid leaders, not a point-in-time universe — backtested returns are inflated vs what a 2016 picker would have held. State it on the results page.
- Repo rule: commit + push at each suite boundary (no uncommitted/unpushed changes). Follow the backtest conventions in `~/workspace/backtest/AGENTS.md` (self-contained scripts, signals on prior close only, net of costs).

## Status

- options-flow: SEEDED — straddle proxy + drawdown tested Dec 12, 2026 on 12 tickers + COIN (pooled straddle proxy INCONCLUSIVE, fixed −15% FAIL; NVDA −15% the exception, it PASSES; COIN −15% loses badly). Confidence bootstrap NOT yet computed — the suite rerun adds it.
- peter-lynch-fundamentals: DONE Dec 12, 2026 — trailing-PEG proxy < 1.0 FAIL at all horizons OOS (episode entries + daily-crossing sensitivity); IS fails too, so no OOS-decay story. Exit leg (> 2.0) rarely fires inside 63d.
- weinstein-technical: DONE Dec 12, 2026 — stage-2 entry FAIL at 21d OOS, INCONCLUSIVE at 42/63d (headline all-crossings + episode sensitivity agree); IS no better. Exit leg (first weekly close below MA30) loses ~6.7pp median vs holding the same entries to 63d, negative for all 30 tickers.
- ptr, insider, 13f: QUEUED, in order.
- Living results page: updated per suite as it lands.
