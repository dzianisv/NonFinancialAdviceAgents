# Ackman tracker — forward-scored log of Bill Ackman's public calls

Started 2026-12-18 (Den's request). Ledger row: **H-104, UNTESTED**.

## Why this exists

Ackman's "cheap" posts have coincided with market lows often enough
that financial media keeps a winners list (Mar 2020, Oct 2022,
Apr 2025, Mar 2026). That list is media-selected — it omits the
Nov 29, 2026 "pretty cheap / positioned for a bull run" post, after
which SPY fell another 5.5% to the Dec 15 low, and his 2026
Fannie/Freddie adds (~18M shares, both names ~−67% YTD when he
disclosed them). He also reposts the winners himself. A tracker that
only remembers the hits will manufacture an edge that may not exist.

The fix is mechanical: **log every dated public statement with a
name or a market direction, the same day, at that day's prices, and
score all of them forward. No cherry-picking, no deleting rows.**

## What gets logged

- Any @BillAckman X post, interview, podcast or letter statement
  that (a) names a ticker with a direction (cheap / buying / adding /
  avoiding), or (b) makes a market-direction claim (stocks cheap,
  bottom, bull run, crash risk).
- Logged in `calls.csv` the same day it is found: date, source link,
  exact statement (short quote or close paraphrase), tickers,
  direction, SPY close that day, and the named tickers' closes that
  day (entry prices).
- Pure politics, philanthropy and no-direction commentary: not logged.

## Scoring (pre-declared, no tuning after the fact)

- Market calls: SPY total return from the call-date close at
  **21 / 63 / 252 trading days**.
- Named-ticker calls: ticker return minus SPY return over the same
  windows (excess vs SPY).
- A market call counts as a "bottom call hit" only if SPY's lowest
  close within the next 21 sessions is no more than 3% below the
  entry close — the definition is fixed now, before any Dec 16
  outcome is known beyond 2 sessions.
- Scores are filled in when each window completes, by whoever runs
  the daily stocks job or a weekly scoring pass. Missed windows get
  filled late, never skipped.

## Retrospective rows (context only, never scored)

`calls.csv` rows R1–R6 are the historical record as of Dec 18, 2026:
the four media-cited winners (sources: Motley Fool Dec 17, 2026;
TradingView table reproduced by marketmoneymakers.com and
xshorts.news, Dec 18, 2026), the Nov 29, 2026 loser, and the
Fannie/Freddie adds (Dec 17, 2026 research file). They exist so the
forward record is read next to the full history, not instead of it.
They are **not** evidence of an edge: the winners were selected
because they worked.

## Weight rule (until the forward score earns more)

- **Lead only. Never a buy basis, never sizing, never a sell.**
  Same status as a Trader Joe post under `financial-advisor`:
  a named name goes to the research queue; a market call goes in
  the report as dated context next to our tested gates.
- Revisit only when the forward log has **n ≥ 20 scored calls with
  completed 63-day windows** and the median 63-day score beats its
  benchmark with the house bootstrap standard (P ≥ 0.95). At his
  observed rate (roughly 3–6 loggable statements a year), that is
  years away — which is the honest answer about how much weight one
  person's posts can carry.
- 13F copying stays what our earlier test found: inconclusive at
  best. The tracker does not change that.

## Sources (all free — no paid service)

- **Comments (real-time):** his X profile (@BillAckman) checked by
  the daily stocks job — `social.search` / page fetch on the
  profile, plus news search for interview and podcast statements.
  No X API (paid). If X blocks the fetch on a given day, the run
  notes the gap in the log instead of skipping silently.
- **Positions (lagged):** SEC EDGAR 13F-HR for Pershing Square
  (free, authoritative, 45-day lag), cross-checked free on
  WhaleWisdom / Dataroma / CapEdge. Trackers add nothing over EDGAR
  for a single fund; they are a reading convenience only. Quiver's
  useful tiers are paid — not used.

## Entry #1 (2026-12-16)

"All the stocks I know are really cheap. Stupid cheap." — X,
Dec 16, 2026. Named no tickers; his largest disclosed holdings are
UBER, AMZN, MSFT, META (Q3 13F, filed Nov 16, 2026).

Verification against prices (yfinance closes, pulled Dec 18, 2026):

| | Dec 15 | Dec 16 (call) | Dec 17 | Dec 18 | Dec 16→18 |
|---|---:|---:|---:|---:|---:|
| SPY | 688.57 | 696.15 | 719.14 | 727.39 | +4.49% |
| QQQ | 626.53 | 638.94 | 667.39 | 677.90 | +6.10% |
| MSFT | 422.28 | 422.29 | 439.20 | 452.15 | +7.07% |
| META | 657.72 | 677.91 | 703.80 | 712.46 | +5.09% |
| AMZN | 250.87 | 250.29 | 259.43 | 264.38 | +5.63% |
| UBER | 57.61 | 58.30 | 58.93 | 59.83 | +2.62% |

Read honestly: Dec 15 was SPY's lowest close of the selloff
(S&P 500 ~6,893 intraday, −11.8% from the October peak per
xshorts.news, Dec 18). He posted the next day, with SPY already
+1.1% off that close — one session from the low, not on it, and the
same "cheap" claim he had made on Nov 29 at prices 5.5% higher.
Two sessions of rally (+4.49% SPY) is a good start and proves
nothing; the 21/63/252-day scores decide, on the schedule above.
