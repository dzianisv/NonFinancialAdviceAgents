# Suite 4 — ptr (Pelosi / Trump / members)

**Question:** does buying a stock on the day a member of Congress files the
trade beat buying the same stock on a random day?

**Signal:** a member's filed BUY of a common stock (House PTR, asset type
ST). One signal per (member, ticker, filingDate). Signal date = filing
date — the date the trade becomes public — never the trade date. Entry =
close of the first trading day AFTER the filing date (the filing-day close
risks look-ahead: the posting time is unknown). Sensitivity = entry at the
filing-day close.

**Bottom line (OOS, entry = next trading day's close):** buying on the
filing date beats random timing only at 21 days — PASS at 21d, INCONCLUSIVE
at 42d, FAIL at 63d. The named-member pool passes at 21d and fails at 42d.
Pelosi's filed buys FAIL at 42d and 63d OOS. The seed's buy-and-hold copy
portfolio (Pelosi 20.0% CAGR vs VOO) does not survive this test — it is a
different construction (concentrated growth holdings through a bull market)
and a different benchmark; the filing date itself carries no timing edge
past ~1 month.

## Verdict table — pooled all-members buys (headline)

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 6,036 | +1.17% | +0.43% | 0.9996 | 55.7 / 52.2 | PASS |
| 42d | 6,035 | +1.59% | +0.95% | 0.6298 | 55.8 / 53.5 | INCONCLUSIVE |
| 63d | 6,035 | +2.28% | +1.46% | 0.4291 | 56.7 / 54.3 | FAIL |

## Verdict table — pooled task-named members' buys

(Pelosi, McCaul, Green, Khanna, Salazar, McGuire, Hageman, Taylor, Wied,
Meuser — named by the task, not selected by outcome. Only 6 of the 10 have
ST buys in the cache — see caveats.)

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 130 | +2.81% | +1.12% | 0.9588 | 63.1 / 55.5 | PASS |
| 42d | 130 | +0.59% | +2.24% | 0.0668 | 51.5 / 58.0 | FAIL |
| 63d | 130 | +4.88% | +3.47% | 0.7865 | 56.9 / 59.9 | INCONCLUSIVE |

## Sensitivity — entry at the filing-day close

Same signals, entry one day earlier (the filing day's own close). The
numbers reproduce the first final run exactly (see run notes): 21d PASS
(n=6,033, +1.18% vs +0.43%, P=0.9994), 42d INCONCLUSIVE (n=6,032, +1.76%
vs +0.95%, P=0.8981), 63d INCONCLUSIVE (n=6,032, +2.48% vs +1.46%,
P=0.7689). The 21d PASS is robust to the entry day; the 42d/63d results
are not — moving entry one day earlier lifts 42d P from 0.63 to 0.90 and
63d from FAIL (P=0.43) to INCONCLUSIVE (P=0.77).

## Per-member (42d OOS)

| Member | OOS n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| Nancy Pelosi | 23 | −8.21% | +2.58% | 0.0012 | FAIL |
| Mark E. Green | 19 | +8.16% | +2.14% | 0.9748 | INCONCLUSIVE |
| David J. Taylor | 74 | +0.27% | +2.57% | 0.0788 | FAIL |
| Maria Elvira Salazar | 8 | +7.50% | +1.63% | 0.9157 | INCONCLUSIVE |
| John J. McGuire III | 6 | −1.23% | +2.35% | 0.2819 | FAIL |
| Daniel Meuser | 0 | — | +1.77% | — | INCONCLUSIVE |

McCaul, Khanna, Hageman, Wied: no ST buys in the cache (see caveats) —
no per-member table. Pelosi also FAILS at 63d OOS (n=23, −7.31% vs
+3.57%, P=0.0054) and is INCONCLUSIVE at 21d (+4.82% vs +1.31%,
P=0.9241). Green is INCONCLUSIVE at 63d (n=19, +10.69% vs +3.60%,
P=0.9782) but n < 20, so it can never PASS.

## Sells (descriptive, no verdict)

Median forward return after a filed sale vs random timing. Stocks go UP
after members sell them, too — the filing-date signal is not a sell
signal in reverse; a filed sale carries no negative timing edge.

| Horizon | OOS n | Signal med | Random med | P |
|---|---:|---:|---:|---:|
| 21d | 7,099 | +0.85% | +0.41% | 0.9172 |
| 42d | 7,098 | +1.61% | +0.93% | 0.9116 |
| 63d | 7,098 | +2.51% | +1.41% | 0.9777 |

## Trump OGE (descriptive, no verdict — n < 20, can never PASS)

7 buy signals, all OOS 2026: GOOGL, COIN, MSFT, AMZN (Q1 2026 filing,
released May 14, 2026); NVDA, META, MSFT (Aug 2026 filing, made public
Oct 8, 2026). White House: the accounts are run by third-party managers
following indexes. All 7 signals sit inside the 2026 AI drawdown, so the
negative medians are confounded with the market regime — n=7 cannot
separate Trump from 2026.

| Horizon | OOS n | Signal med | Random med | P |
|---|---:|---:|---:|---:|
| 21d | 7 | −6.92% | +1.43% | 0.0529 |
| 42d | 7 | −12.60% | +2.84% | 0.0193 |
| 63d | 4 | −7.21% | +4.44% | 0.1369 |

## Method

- Data: House PTR filings 2020–2026, Clerk of the House
  `public_disc/ptr-pdfs`, parsed by `crnicholson/capitol-api`; cache frozen
  at `data/ptr-trades-2020-2026.json`. Trump OGE 278-T trades are NOT in
  the House cache; hard-coded in `ptr_backtest.py` from the Nov 16–17, 2026
  daily reports (fourweekmba, vlsi.kr, Reuters Oct 8, 2026; stocks-report
  skill Nov 16 update).
- Horizons 21/42/63 trading days, 5 bps cost on signal and random returns.
  IS < 2022-01-01, OOS >= 2022-01-01. OOS is headline.
- Confidence: bootstrap, 10,000 resamples of N random entry dates (same
  ticker, same horizon), batched in groups of 1,000; P = fraction where
  random timing's median forward return is below the signal's median.
  Pooled P is stratified by ticker.
- Verdict (OOS): PASS if P >= 0.95 AND OOS median > random median AND OOS
  n >= 20. FAIL if P <= 0.50 OR OOS median < random median. Else
  INCONCLUSIVE.
- Exclusions: non-stock assets (asset type != ST), non-buy/sell categories,
  tickers with no Yahoo price data, signals whose 63d window runs past
  the data end. Counts are in `ptr-backtest-2026-12-12.json` under `data`.
- Prices: Yahoo Finance chart API (query2 v8), called directly via
  curl_cffi — the same endpoint and adjclose series yfinance reads for
  `auto_adjust=True`. yfinance's batch downloader stalls on delisted
  tickers from this VM (first 200-ticker batch unfinished after 12+ min,
  Dec 12, 2026), so the script calls the endpoint directly (threaded,
  15 workers, one retry). Spot-checked identical to yfinance closes
  (NVDA Dec 11, 2026: $127.53 both). Closes cached at
  `data/closes-cache.pkl` (2,166 tickers + 472 known-missing) — delete it
  to force a refresh.
- Data coverage: 30,483 unique PTR trades 2020–2026 (15,075 buys, 15,219
  sells, 189 exchanges) from 216 members; 26,688 ST; 12,771 ST buys with
  a ticker; 10,179 buy signals after dedupe (one per member/ticker/
  filingDate). 472 of 2,638 tickers (17.9%) have no Yahoo price data —
  mostly genuinely delisted/acquired names (AAWW, ABMD, ADS) plus a
  Yahoo chart-API outage subset on Dec 12, 2026 (SQ, BK, FI, EQR, AVB
  returned "symbol may be delisted" / empty results that day); 800 of
  10,179 buy signals (7.9%) dropped for no price data.

## Run notes (Dec 12, 2026)

- First final run used the filing-day close for BOTH the headline and the
  sensitivity: the Yahoo chart index carries intraday timestamps (14:30
  UTC), so a midnight filing date `searchsorted(..., side="right")`
  returned the filing day itself, not the next day. Fixed `entry_pos` to
  normalize both sides to calendar dates; the rerun is the authoritative
  result and its sensitivity reproduces the first run exactly.
- Test run crashed once on an empty bootstrap bucket (a member with no IS
  signals) — `bootstrap_p_pooled` now returns None for an empty signal
  side; zero/NaN closes (delisted names) are dropped from signal and
  benchmark returns, not imputed.
- Fetch incident: the 2020/2023 capitol-api caches were corrupted by a
  disk-quota + OOM event mid-write (invalid JSON). Both were salvaged by
  streaming-parse (2020: 11,452 trades; 2023: 4,737, seed-only) and the
  missing filings re-fetched after pruning `processed.json` to the
  docIds present in the salvaged cache (2020: 435 lost filings;
  2023: all 460 filings). Final caches: 2020: 14,783; 2021: 14,716;
  2022: 12,915; 2023: 13,557; 2024: 12,088; seed 2025–26: 9,394.
  The launcher's OOM kill also took out the 2021 server mid-fetch; it
  was restarted and completed. Workspace quota was cleared by deleting
  two stale Dec 9 PR-review checkouts (6.9G, no process using them).

## What this extends

`backtests/congressional_backtest.py` (seed) simulates a buy-and-hold copy
portfolio — Pelosi 20.0% CAGR, McCaul 28.3% CAGR, 2020–2026, vs VOO lump
sum / DCA, with a 30-day disclosure lag and 15% position caps. That is a
different construction (portfolio, not per-trade) and a different benchmark
(VOO, not random timing). This suite replaces the benchmark with random
timing, uses the actual filing date as the signal date, and adds Trump OGE
and the wider member set. The seed's numbers stand as the prior result;
they are not reproduced here.

## Caveats

- PTR filing lags (up to 45 days) mean the signal is stale by design: the
  trade happened weeks before the filing date.
- Universe is the members' traded names, not the plan's 30-name universe.
- Entry at the next trading day's close assumes the filing is actionable
  the day after it is filed; the filing-day-close sensitivity shows the
  difference.
- Senate PTRs (e.g. Rand Paul) are NOT covered: Senate EFD is a separate
  system, not fetched in this suite.
- Sep 2026 Trump OGE filing (4 buys, 1 sale) excluded: tickers not
  verified in the sources used.
- Sells leg and Trump leg are descriptive only (no verdict).
- Coverage gap: 4 of the 10 task-named members have NO ST buys in the
  House PTR cache — McCaul, Khanna, Hageman, Wied (zero rows under any
  name variant; verified Dec 12, 2026). Possible causes: their PDFs
  fail to parse, or the filing post-dates the last seed refresh (Khanna
  filed Dec 11, 2026). The named-pooled result covers the 6 members
  present (384 buys); the gap is a data hole, not a zero.
- 472 tickers (17.9%) have no Yahoo price data (see Method); the dropped
  signals are mostly delisted names, but the Yahoo outage subset means
  some live names are missing too — the miss is not random by ticker.

## Files

- `ptr_backtest.py` — the script (self-contained: download → run → chart)
- `ptr-backtest-2026-12-12.json` — full results (rerun with the
  entry-date fix; authoritative)
- `data/ptr-trades-2020-2026.json.gz` — frozen House PTR trade cache
  (30,483 trades; 66MB uncompressed, 1.8MB gzipped — the Blobs API
  rejects the raw file as too large, so the repo stores the identical
  content gzipped; `load_trades` reads `.gz` transparently)
- `data/closes-cache.pkl` — Yahoo closes cache (2,166 tickers + 472
  known-missing; delete to force a refresh)
- `merge_ptr_cache.py` — merges the per-year capitol-api caches
- `salvage_cache.py` — streaming-parse salvage for truncated caches
- `report/img/ptr-oos-median.png` — OOS median chart

## Layout audit (Dec 16, 2026)

- Verdict: PASS 21d only, FAIL 63d; Pelosi FAIL.
- `test.py` is the standard entrypoint; it runs: `ptr_backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- `img/chart.webp` converted Dec 16 2026 from `report/img/ptr-oos-median.png` (OOS median chart from the original run; no equity-curve/beta-alpha chart was stored for this legacy suite).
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
