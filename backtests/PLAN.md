# Backtest plan — every advice in the stocks chat, tested one by one

Goal: no advice without a backtest. One suite per advice family, in this order. Each suite: script + JSON + one verdict line per signal. Home: `~/workspace/backtest/backtests/<suite>/`.

## Suites (in order)

1. **options-flow** — straddle-low proxy entry; drawdown tiers −15/−20/−25% vs trailing 252d high; unusual options flow (likely UNTESTABLE — paid data).
2. **peter-lynch-fundamentals** — trailing-PEG proxy < 1.0 buy, > 2.0 exit. PEG proxy = (price / TTM EPS) / (TTM EPS YoY growth %). Trailing, not forward — forward PEG history is not free data.
3. **weinstein-technical** — stage-2 entry (weekly close above a rising 30-week MA after being below); exit on first weekly close below the 30-week MA. Rule from `analyst-weinstein/scripts/stage_check.py`, never re-derived.
4. **ptr** — Pelosi / Trump / other members' trades (House PTR filings, Trump OGE). Signal date = filing date. Buy the traded name.
5. **insider** — open-market Form 4 buy clusters. Signal = buy in the week after the cluster.
6. **13f** — Bridgewater / Renaissance / Millennium (+ top-5) adds in QQQ names. Signal date = filing date. Note: 13F is stale by design (45-day lag, quarter-end snapshot).
7. **lynch-agent-walkforward** — the full Peter Lynch analysis (classify → category checklist → story test, news as the story/risk check), run in isolation once per month over Dec 2016–Nov 2026 (120 monthly runs). Each run is a separate agent receiving only its own frozen bundle + the Lynch skill. News is REQUIRED (Den, voice call Dec 12): EDGAR 8-Ks (tier 1, complete) + GDELT press (tier 2, supplementary, best-effort). SPEC in `lynch-agent-walkforward/README.md`; bundles built by `build_bundles.py`. Not a single PEG rule (suite 2 already showed PEG < 1.0 FAILS alone).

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

- options-flow: DONE Dec 12, 2026 — straddle proxy PASS at 42d only (P=0.96), INCONCLUSIVE at 21/63d; drawdown −20%/−25% PASS at all horizons (P=1.00, −25% 21d P=0.97); −15% PASS at 63d only, INCONCLUSIVE at 21/42d. Unusual options flow UNTESTABLE (paid data).
- peter-lynch-fundamentals: DONE Dec 12, 2026 — trailing-PEG proxy < 1.0 FAIL at all horizons OOS (episode entries + daily-crossing sensitivity); IS fails too, so no OOS-decay story. Exit leg (> 2.0) rarely fires inside 63d.
- weinstein-technical: FIXED + RE-RUN Dec 12, 2026 — look-ahead fixed (entry/exit at the next trading day's close). Price-only INCONCLUSIVE at all horizons OOS (21d P=0.53, median edge 0.01pp — the old FAIL flipped on a knife edge; 42d P=0.68, 63d P=0.79). Full-rule (cross + volume + RS + market) INCONCLUSIVE at all horizons: 42d P=1.00, 63d P=0.99, but n=13 OOS, too small to PASS. Basing split: entries after >= 4 weeks below the MA beat random at every horizon (63d +11.27% vs +3.64%); 1–3-week dip crosses lag. Exit leg still loses vs holding to 63d (−1.53% vs +3.96% OOS).
- ptr: DONE Dec 12, 2026 — pooled all-members buys OOS: 21d PASS (n=6,036, +1.17% vs +0.43% random, P=0.9996), 42d INCONCLUSIVE (n=6,035, +1.59% vs +0.95%, P=0.6298), 63d FAIL (n=6,035, +2.28% vs +1.46%, P=0.4291). Named-member pool: 21d PASS (n=130, P=0.9588), 42d FAIL (P=0.0668), 63d INCONCLUSIVE. Pelosi OOS 42d/63d FAIL (−8.21%/−7.31% vs random). Filing-day-close sensitivity reproduces run 1 (21d PASS, 42d/63d INCONCLUSIVE) — the 21d PASS is robust to the entry day; 42/63d are not. Trump OGE descriptive only (n=7, all OOS 2026, medians −6.9%/−12.6%/−7.2%). McCaul/Khanna/Hageman/Wied have no ST buys in the House PTR cache. 472/2,638 tickers (17.9%) lack Yahoo price data.
- insider, 13f: QUEUED, in order.
- lynch-agent-walkforward: DONE Dec 12, 2026 — 120/120 monthly agents, 3,600 verdicts, 96 BUYs (41 IS / 55 OOS), frozen bundles `98799ab`. Scored vs random timing (yfinance closes, last bar Dec 11, 2026): OOS 21d INCONCLUSIVE (n=54, +3.14% vs +1.14% random, P=0.933), 42d FAIL (n=53, +2.56% vs +2.36%, P=0.497), 63d INCONCLUSIVE (n=52, +4.48% vs +3.64%, P=0.643). Negative control: DON'T BUYs FAIL all OOS horizons (medians below random, P=0.19–0.28) — the filter discriminates, but the BUY edge is not significant. Regimes: 2022 bear 21d P=0.965 (n=27) but 42/63d collapse (P=0.42/0.14); 2023–24 bull strong at 42/63d (P=0.92/0.96, n=17); 2025 drawdown negative at all horizons (63d −12.7% vs +3.64%, P=0.05). Stress: 10 bps cost keeps medians above random all horizons; 1-day fill delay flips 42/63d below random. 91/96 BUYs carry press_gap=true (GDELT tier-2 not fetched; news leg 8-K-only per SPEC §6). Censored: Nov 2026 BUY has no complete forward window at any horizon (dropped 1/2/3 at 21/42/63d). Scorer `score_walkforward.py` + `runs/2026-12-12/results.json` (medians independently recomputed from the cached closes — all 6 cells match).
- Living results page: updated per suite as it lands.
