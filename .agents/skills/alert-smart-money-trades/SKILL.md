---
name: alert-smart-money-trades
description: The single smart-money alert skill — ONE daily run, one shared state file, notify-only, silent when nothing qualifies. Covers (1) disclosed-trade alerts when Trump, Pelosi or Berkshire Hathaway disclose a NEW trade in a held or watched stock; (2) signal-convergence alerts when the SAME ticker is surfaced by 2+ signal pools (dip-scanner, journalism/narrative, 13F buys, 13D activist filings, congressional buys, Form 4); (3) flow movements as they appear — 13F top-5 funds + largest movers across all filers, ARK daily trades, insider Form 4 in QQQ stocks, weekly fund-flow prints; and (4) the quarterly who-sold chart, rendered as a date-triggered branch when a new 13F quarter lands. Merged Jan 1, 2027 from alert-smart-money-trades + smart-money-weekly (user's consolidation order) — there is no separate weekly digest anymore. Use when asked to "warn me when Trump / Pelosi / Berkshire trade my stocks", "did any smart money trade this ticker", "anything converging", "what moved among smart money", "run the smart-money check", or on the daily schedule. Not a buy signal and not a fundamental verdict.
license: MIT
compatibility: opencode
metadata:
  audience: multi-signal-investors
  domain: smart-money
  role: trade-convergence-and-flow-alerts
---

> **Local configuration:** If `~/.config/alert-smart-money-trades/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `ALERT_SMART_MONEY_TRADES_CONFIG` selects another config file; `ALERT_SMART_MONEY_TRADES_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Alert Smart-Money Trades

Run commands from this skill's directory (`.agents/skills/alert-smart-money-trades` in the repository, or the installed skill directory).

**One daily run does everything below, in this order.** There are no modes and no weekly run: slow data (13F filings, ARK disclosures, fund-flow prints) is picked up the day it appears, and anything already reported is never re-alerted — the shared state file (below) is the single memory for all four parts.

| Part | Trigger | How | Output |
|---|---|---|---|
| 1. Disclosed trades (`SMART-MONEY TRADE ALERT`) | A new disclosed buy or sell by Trump, Pelosi or Berkshire Hathaway in a configured holding or watchlist ticker | `python3 scripts/smart_money_alert.py` | One grouped message per run |
| 2. Signal convergence (`CONVERGENCE`) | The same ticker appears in 2+ signal pools, whether or not the user holds it | `python3 scripts/convergence.py --min-sources 2 --json` | `=== SIGNAL CONVERGENCE ===` block or JSON; DM per qualifying ticker |
| 3. Flow movements | New 13F filing / mover, ARK trade day, Form 4 event, or fresh fund-flow print since the last run | Agent legs per "Flow legs" below, diffed against the shared state file | One line per movement, grouped into the run's note |
| 4. Who-sold chart | A new 13F quarter's largest-movers list landed in this run | Chart branch per "Quarterly chart" below | Chart attached to the run's note |

## Shared rules

1. **Report only what is actually in the sources.** Never invent a trade, a movement or a convergence. A failed source prints `n/d` with the reason; report that reason. Every statement carries its source and date; a movement with no traceable filing is not reported.
2. **Recommend-only.** No alert here is a buy or sell call. Never place orders. Educational, not advice. This skill issues no verdict, level, allocation, pick or plan; any conclusion drawn from a movement carries the backtest and book reference behind it, or it is not stated.
3. Never put a token in this skill or print one.
4. **Send nothing when nothing qualifies.** Silent run = update the state file and stop.
5. Tag movements in the daily report table as [TABLE] — never [HELD] — except the held flag in "Flow legs", which marks movements touching a held ticker `[HELD]` and lists them first. (The user does not hold every table name.)
6. **Price and trade date on every reported movement (user, Jan 2, 2027).** Every line in the note shows the trade date (not only the filing date) and the price, using the per-source price rule in `smart-money-signals`: Form 4 — the exact filed price per share; ARK — the share count plus the close used for the dollar figure, labeled an estimate; PTR / OGE — the amount range as filed plus the market close on the trade date, labeled as the close, never a range midpoint presented as an exact price; 13F — the quarter-end close with the position date. When a source discloses no price, the line says so explicitly instead of omitting it.

Both scripts use Python 3 standard library. No venv needed.

## Part 1 — Disclosed trades

Notify the user on Telegram AND in chat once per run, with all new matches grouped in one message: who, buy or sell, ticker, amount range and midpoint, trade date, filing date, link to the filing, plus one plain line of context.

Disclosure amounts are ranges; the midpoint is a rough size.

### How it runs

- The daily run executes `python3 scripts/smart_money_alert.py`. The skill itself installs no scheduler.
- Filings can land on any day, so a daily check catches a new one within a day. Trump (OGE 278-T) and Pelosi (House PTR) disclose days to weeks after the trade; Berkshire files Form 4 within two business days, 13D/G within days to weeks, and the 13F about 45 days after quarter end.
- The script is the only alerter for this part. No agent judgment in between: relay the block it prints.
- Requires `pdftotext` (poppler-utils). Exit 0 = ran (some sources may be n/d); exit 2 = every source failed.

### Chat output rule

- If the output contains `=== SMART-MONEY TRADE ALERT` ... `=== END SMART-MONEY TRADE ALERT ===`, paste that block into the chat verbatim (it is already plain English). If a line says `TELEGRAM PENDING` or `NOTIFY FAILED`, say so in one line.
- If the output says `smart-money: quiet`, this part sends nothing.
- `SEED RUN` lines mean the first run for that source: existing trades were recorded silently. Relay the most-recent-trades summary once.

### Sources (all free, no login)

| Who | Source | What counts |
|---|---|---|
| Trump | GetSignal `president-trades.json` (OGE 278-T) plus the CREW table | Buy or sell rows that map to a ticker. Name-matched tickers are flagged in the data. |
| Pelosi | House Clerk `YYYYFD.zip` index, then each PTR PDF parsed with `pdftotext -layout`. Fallback: publicfilings.org | Stock, option and fund rows with a ticker. Gifts or donations count as sells and say so. Exchanges and spinoffs are skipped. |
| Berkshire | SEC EDGAR submissions JSON, CIK 0001067983, proper User-Agent | 13F-HR (latest quarter vs the previous one, change of 1% or more), Form 4 where Berkshire is a reporting owner (open-market P and S only), SC 13D/13G filed by Berkshire on another company (direction from the previous filing when known). Form 4s and 13D/Gs about Berkshire's own stock are ignored. |

`scripts/smart_money_sources.py` is vendored unchanged from stocks-report. Refresh it from stocks-report's trade parser when that parser changes.

### Holdings config

Copy `config/holdings.example.json` to `~/.config/alert-smart-money-trades/holdings.json` and fill in `held`, `watchlist`, `aliases`. That file wins over `config/holdings.json` in the skill directory, which is git-ignored. Tickers only, no sizes. It is private: keep it out of public repos. Refresh it when positions change. GOOG and GOOGL are treated as the same holding. ETFs are listed, and an ETF only alerts if a filer actually trades it.

### Dedupe and seeding (script state)

- State file `~/.cache/alert-smart-money-trades/state.json` holds a stable key per trade: `source|filing id|ticker|trade date|action|kind|owner|amount range`. Each key alerts once.
- A source that has no seed record seeds silently on its first successful run: it records every matching trade in the window and prints a one-line summary of the most recent ones. A source that failed on the first run seeds on its next good run.
- A new key whose filing is older than 60 days (`--max-age-days`) never alerts (re-filed or amended copies).
- To re-test one alert: delete one key from `alerted` in the state file and rerun.
- Every trade the script alerts (or seeds from the last 14 days) is also recorded in the shared state file's `movements_reported`, so the flow legs never re-report it.

### Telegram

The script sends one message per run through a notifier command, the same pattern as crypto-portfolio-sentry: `notify_cmd + [chat_id, text]`. Config file `~/.config/alert-smart-money-trades/notify.json`:

```json
{"notify_cmd": ["python3", "<skill>/scripts/telegram_send.py"], "chat_id": "<user chat id or @handle>"}
```

or env `SMART_MONEY_NOTIFY_CMD` and `SMART_MONEY_CHAT_ID`. With either missing the script prints `TELEGRAM PENDING: <what is missing>` and sends nothing. Messages over 3,800 characters are cut with a pointer to the chat.

- `scripts/telegram_send.py <chat_id> <text>` reads the bot token from env `TELEGRAM_BOT_TOKEN`, a user secret.
- To find the chat id after the user has messaged their bot, read `result[].message.chat.id` from `https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getUpdates`.
- `python3 scripts/smart_money_alert.py --test-notify` sends one test message.

### Output to convergence pools

For each new trade (and each seeded trade filed in the last 14 days) the script appends one JSON line, with `ticker`, `date` (filing date), `note` and trade fields, to:

- `~/.config/alert-smart-money-trades/market-data/smart-money/trades.jsonl` — every trade, buys and sells (not read by convergence).
- Buys only, in the ledgers `scripts/convergence.py` reads (same env overrides): `congress/recommended.jsonl` (Trump, Pelosi), `13f/recommended.jsonl` (Berkshire 13F), `13d/recommended.jsonl` (Berkshire 13D/G), `form4/recommended.jsonl` (Berkshire Form 4). Sells stay out because convergence counts buys.

### Verification

- First run prints SEED RUN and sends nothing; second run prints `smart-money: quiet`.
- Removing one key from the state file makes the next run send exactly one alert (grouped), and the run after that is quiet.
- A failing source shows `n/d` with a reason and the other sources still run.

## Part 2 — Signal convergence

Cross-reference the day's signal pools and fire an immediate alert when the same ticker is surfaced by 2+ sources. Convergence indicates elevated, **not proven**, conviction and is time-sensitive. Sources may be **correlated** (a stock can dip because of the headlines), so treat `n_sources` as crowdedness, not independent triangulation.

Run this part after the day's other scans have populated the pools (dip ~07:45 UTC, journalism ~08:15 UTC; the standing schedule is daily 08:30 UTC on weekdays).

`scripts/convergence.py` reads whichever pools exist:

| Source | Pool file | Env override | Window | Written by |
|---|---|---|---|---|
| `dip` | `<repo>/.cache/dip-scanner/dip_candidates.jsonl` | `DIP_POOL` | ≤5d | dip-scanner (07:45 UTC, `--emit-pool`) |
| `journalism` | `~/.config/alert-smart-money-trades/market-data/pools/narrative.jsonl`, fallback `<repo>/pools/narrative.jsonl` | `NARRATIVE_POOL` | ≤5d | mention_velocity (08:10 UTC) |
| `13f` | `~/.config/alert-smart-money-trades/market-data/13f/recommended.jsonl`, fallback `<repo>/.cache/analyst-smartmoney-13f/recommended.jsonl` | `THIRTEENF_LEDGER` | ≤14d | analyst-smartmoney-13f; disclosed-trade alerts above |
| `congress` | `~/.config/alert-smart-money-trades/market-data/congress/recommended.jsonl`, fallback `<repo>/.cache/analyst-smartmoney-ptr/recommended.jsonl` | `CONGRESS_LEDGER` | ≤14d | analyst-smartmoney-ptr; disclosed-trade alerts above |
| `13d` | `~/.config/alert-smart-money-trades/market-data/13d/recommended.jsonl`, fallback `<repo>/.cache/analyst-smartmoney-13d/recommended.jsonl` | `THIRTEEND_LEDGER` | ≤14d | analyst-smartmoney-13d; disclosed-trade alerts above |
| `form4` | `~/.config/alert-smart-money-trades/market-data/form4/recommended.jsonl`, fallback `<repo>/.cache/analyst-smartmoney-form4/recommended.jsonl` | `FORM4_LEDGER` | ≤14d | analyst-smartmoney-form4; disclosed-trade alerts above |

Each pool resolves to the first existing path: env override, default, then repo fallback.

**A. Local backend (Python present):**

```bash
python3 scripts/convergence.py --min-sources 2 --json
```

Omit `--json` for a readable `=== SIGNAL CONVERGENCE ===` block. The script only prints results; the agent sends the DM.

**B. No Python available:** read the pool files yourself — they are small JSONL.

1. Read each line's `ticker` (or `symbol`), normalize it to uppercase, and tag it with that pool's source name.
2. Keep only rows within that pool's window, using the first present date among `date`, `recorded`, `ts`, `recommended_on`, `transaction_date`. Drop rows with a missing or unparseable date.
3. Build a `ticker → {sources}` map and emit any ticker whose source-set size ≥ min-sources. Each pool counts once per ticker.

Each output row: `ticker`, `sources` (which pools), `n_sources`, `notes`.

### Convergence alert types

- **`CONVERGENCE` — n_sources = 2 → IMMEDIATE DM.** Don't wait for a weekly brief (there is none anymore).
- **`CONVERGENCE` + quorum routing — n_sources >= 3 → IMMEDIATE DM**, and route straight to `multi-lens-quorum` for a full buy/hold/pass review.

DM format:

```
🎯 CONVERGENCE — [TICKER] surfaced by [n] sources today (may be correlated, not independent)
  Sources: [dip + journalism + 13f]
  Notes:
    - dip: -31% from 52w high, RISK_ON
    - journalism: 3 FT/WSJ mentions this week (AI supply chain)
    - 13f: new Baupost initiation, $5M+
  → Run /multi-lens-quorum on [TICKER]? Reply YES.
```

Why combine signals: a dip alone could be a value trap, a journalism mention alone could be hype, and a 13F buy alone is about 45 days stale. Several different signal classes on the same ticker in the same window make it worth a closer look.

Record every convergence alert in the shared state file's `movements_reported` so it is never re-sent.

### Verification

- [ ] Read every available pool (named the ones it found).
- [ ] Only reported tickers genuinely present in >= min-sources pools.
- [ ] n>=2 → immediate DM; n>=3 → routed to quorum.
- [ ] Notes preserved per source so the user sees WHY each signal fired.

## Part 3 — Flow legs (folded in from the retired smart-money-weekly)

No Lynch verdicts, no PEG calls, no Weinstein stages, no dip levels, no options flow. Five legs only: funds, politicians, insiders, ARK, flows. If a leg has no new movement, it says nothing.

1. **Hedge funds, 13F — top 5 + largest movers.** The named five: Berkshire Hathaway (Buffett), Bridgewater Associates (Dalio), Soros Fund Management (George Soros), Duquesne Family Office (Druckenmiller), Appaloosa Management (Tepper). PLUS, every quarter, the largest movers across **all** 13F filers (see below) — the named five alone miss the biggest sellers. The five are named here, not derived — swap one only by editing this skill and the state file together.
2. **Politicians — defined set.** Pelosi household (PTR) and Trump (OGE 278-T) always. Any other member of Congress is tracked **only** while they have a PTR trade in a QQQ stock in the last 45 days — the set is re-derived each run from the filings, never a fixed list. (Trades by Trump / Pelosi / Berkshire in held or watched tickers are Part 1's job — the script alerts them; this leg covers the rest and must not re-report a Part 1 alert: check `movements_reported` first.)
3. **Insiders, Form 4, QQQ stocks only.** Open-market buys and sells by officers and directors of the QQQ top 10–15 holdings by weight (re-pull the weights each run — they change; the universe definition is the one in `stocks-report`).
4. **ARK Invest, daily disclosures.** ARK publishes every trade daily. Track its net flow per QQQ ticker since the last run.
5. **Real-time flows (between 13Fs).** 13F is quarterly — this leg is the only signal in the 3 months between filings. Track US equity / tech / semiconductor fund flows (Lipper / EPFR weekly prints) and hedge-fund AI/chip exposure from prime-broker notes (Goldman Sachs prime brokerage) when a fresh print exists; a daily check picks the print up the day it publishes.

### Retrieval — reuse, do not duplicate

Follow `smart-money-signals` for every source, form, lag and price rule. It is the canonical copy; this skill does not restate it. In short, and only so the run knows where to look:

- **13F:** SEC EDGAR, form 13F-HR, by CIK / fund name. Quarterly, due 45 days after quarter-end. Positions only, no prices — price is the quarter-end close, stated with the position date and the age in days. A filing is a trade, not a current holding. Never state $0 from a summary alone.
- **Largest movers:** after each 13F deadline, rank **all** filers' QQQ-stock position changes by dollars sold/bought: $ size = share change × quarter-end close. Report the top 3 sellers and top 3 buyers. Name the fund, the direction, the size in shares and as a % of the prior position, the $ size, the position date and the age in days. This leg is what catches a Renaissance (−99.7% NVDA, ~$1.41B) or an Edgewood (−34.9%) that the named five never see.
- **PTR:** Capitol Trades (primary), Quiver Quantitative; official House Clerk disclosures. Lag 30–45 days by law. Amount ranges, never exact prices — price is the market close on the trade date, and a range midpoint is never presented as an exact trade price.
- **OGE 278-T:** OGE presidential disclosure reports / Quiver. Same range rules as PTR.
- **Form 4:** SEC EDGAR, open-market only, due within 2 business days of the trade. Exact price per share from the filing. Grants, gifts and option exercises excluded. A Form 144 is a planned-sale notice, not a completed sale — cite the Form 4. yfinance `insider_transactions` lags EDGAR; EDGAR is the source of record.
- **ARK:** ARK daily trade disclosure (ark-funds.com / ARK email). Aggregate per QQQ ticker since the last run, net $.
- **Flows:** Lipper / EPFR weekly fund-flow prints; Goldman prime-broker hedge-fund exposure notes. Report only a fresh print (new week). If no fresh print exists, the leg is silent — never repeat last week's print.

The gather seats (`analyst-smartmoney-13f`, `analyst-smartmoney-ptr`, `analyst-smartmoney-form4`) do the pulling where they fit. This skill consolidates their output; it does not re-pull what they already pulled in the same run.

### What counts as a movement

A run reports a movement only when one of these fires. Anything else is not reported.

- **13F (named five):** a new filing from one of the five; or, in the latest filing, an add, cut or exit in a QQQ stock, or a new position in any stock. Name the fund and who runs it in plain words, the direction, the size in shares and as a % of the prior position, the position date (quarter-end) and the age in days. 13F moves quarterly — most days this leg is silent, and that is correct.
- **13F (largest movers):** once per quarter, the top 3 sellers and top 3 buyers by $ across all filers in QQQ stocks. Same fields as above, plus the $ size. A fund already covered under the named five is not reported twice — the largest-movers entry points at the named-five entry.
- **PTR / OGE:** a new Pelosi trade, or a new Trump trade, in any stock not already alerted in Part 1; a new trade by any other tracked congressman in a QQQ stock. Trade date, amount range as filed, filing date. Price is the market close on the trade date.
- **Form 4:** any open-market **buy**, any size — buys are the strong signal. Any open-market **sale** of $1M or more since the last run, or 3+ insiders selling the same name since the last run. Name the insider, their role, buy/sell, shares, exact price, value, and the price vs the latest close in %. **Warning flip:** recompute the 6-month Form 4 tally per QQQ ticker every run. A ticker's insider warning is ON when 6-month open-market sales are ≥ $100M with zero open-market buys in the same window, OFF otherwise. Report the flip ON→OFF or OFF→ON as a movement — the window alone misses a warning turning on or off as the tally rolls.
- **ARK:** net flow ≥ $5M in either direction in a QQQ ticker since the last run. Name the ticker, direction, net $.
- **Flows:** a fresh weekly print showing US tech/semiconductor fund flows or hedge-fund AI/chip exposure moving by a new weekly extreme (largest inflow/outflow in 12 weeks, or exposure at a 12-week high/low). Name the source, the print date, the direction and the $ size or exposure level.

Thresholds above are operational, not research — they exist to keep the alerts short. Re-derive them if the output is noisy or silent for a month.

**Held flag:** read the held tickers from the portfolio sheet each run (follow `stocks-portfolio` for the read). Mark every movement that touches a held ticker `[HELD]`. A held movement is listed first in the note.

## Part 4 — Quarterly who-sold chart (date-triggered branch, not a mode)

When a 13F quarter lands (new largest-movers list recorded in this run), or when asked, the run renders the who-sold chart and attaches it to the note. The builder script lives at `<PRIVATE_WORKSPACE>/goals/daily-portfolio-review-peter-lynch-style/hidden_files/build-nvda-chart-v3.py` — re-run it with fresh prices; do not hand-draw a new chart.

Chart spec (the readability rules — a chart that fails any of these is not sent):

- Weekly candles + volume for the ticker, Jun 29 to latest close.
- The filing quarter shaded, labelled inside the empty space at the bottom of the window: window dates, traded range, average close, monthly average closes.
- Fund table below the chart: fund, NVDA change in shares (%), position now, est. price. Est. price = the window's average close — 13F has no trade dates, so the price is an estimate, labelled as one. Sellers red, buyers green.
- Insider dots: Form 4 open-market sales ≥ $1M inside the chart window, sized by $, top 2 labelled. No dot for a sale outside the window — an unfiltered dump stacks them all at the left edge.
- Fonts: title ≥ 24pt, axis labels ≥ 15pt, table ≥ 14pt. No two labels on top of each other — check the rendered PNG visually before sending.
- Sources line at the bottom: 13F quarter + filing date, Form 4 (EDGAR), price source + date.

## Shared state file — the memory between runs

The state file is mandatory. Path: `<PRIVATE_WORKSPACE>/goals/daily-portfolio-review-peter-lynch-style/hidden_files/smart-money-state.md` (a job may point elsewhere). Read it first, write it back every run even when silent. Never reset its history. Never report anything already recorded in it.

History: this file began as the retired smart-money-weekly skill's state (`smart-money-weekly-state.md`, renamed in the Jan 1, 2027 merge) — its full movement history carries over, so nothing the weekly digest already reported is re-alerted. The Part 1 script keeps its own dedupe keys in `~/.cache/alert-smart-money-trades/state.json`; on a machine where that file does not exist yet, the script seeds silently on its first run and the seeded trades are recorded into `movements_reported` below.

Schema (all entries with as-of dates):

- `last_run` / `last_verdict` (MOVEMENT / SILENT)
- `funds` — per fund: last 13F quarter, filing date, and the QQQ-stock positions as last reported
- `largest_movers` — per quarter: top 3 sellers + top 3 buyers by $ across all filers, with $ sizes
- `pelosi_last_trade` / `trump_last_filing` — trade/filing dates as last reported
- `congress_set` — members currently tracked (PTR trade in a QQQ stock in the last 45 days), with last trade dates
- `insider_baseline` — per QQQ ticker, the Form 4 window already covered (dates + tally)
- `warning_state` — per QQQ ticker: insider warning ON/OFF + the 6-month tally behind it
- `ark_last_covered` — per QQQ ticker, the last ARK window already covered + net $
- `flow_baseline` — last flow print reported (source, print date, direction, $)
- `held_set` — tickers held in the portfolio sheet, as of the last run
- `movements_reported` — every alert and movement ever reported by any part of this skill (date, who, what, size), newest first

First run establishes the baseline without alerting on the seed: it records the latest known state and reports nothing already in the file. If the file is missing mid-run, rebuild it from the latest filings and say so in the run notes — never silently start from empty.

## Notification

Notify only when at least one part fires. Otherwise silent: update the state file and stop.

The note is short — one line per movement: who, what, direction, size, dates. Held movements first, marked `[HELD]`. Example shape: "Bridgewater cut NVDA ~30% to 2.69M sh (Q3 13F, quarter ended Sep 30, filed Nov 16)". No verdict, no recommendation, no price target. Attach the chart when one was rendered.

Delivery is the job's business, not this skill's: the job posts the note to its chat and to Telegram via the shared helper `<PRIVATE_WORKSPACE>/bin/telegram-notify "<note>"`. If the helper prints "no chat id yet", note "telegram pending /start" in the state file, skip Telegram, do not fail the run. Never paste a bot token anywhere.

## Worked example — Dec 11, 2026 baseline (public filings only)

13F Q3 2026 (quarter ended Sep 30, filed Nov 16): Bridgewater cut NVDA ~30% to 2.69M sh / ~$614M and raised QCOM 162K → ~878K sh; Soros cut NVDA ~19% to ~859K sh with Intel its largest position; Druckenmiller exited Alphabet and cut TSMC ~94%; Tepper added NVDA ~31% to 2M sh; Berkshire's book unchanged. **Largest movers (the leg the named five misses):** Renaissance sold NVDA −99.7% (7.09M sh → 23K sh, ~$1.41B) and rotated into MU $1.62B; FMR cut NVDA −9.1% (~$21.3B); Edgewood cut NVDA −34.9% (−1.60M sh, still its #1 holding at 11.0%); buyers Tiger +7% to 12M sh, ARK +85% (~$585M). Pelosi: no new PTR in 45 days. Trump: Sep 2026 OGE (released Nov 19) latest; Oct filing due ~Dec 19. Form 4 (QQQ names, 6-month tally): NVDA 9 sales $1,158.2M, almost all one director, average sale price far above the current price; zero open-market buys in 12 months — NVDA warning ON. ARK: +85% NVDA in Q3 (~$585M). Flows: Goldman prime broker early Dec — AI exposure ~20% (lowest since Aug 2025), US chip ~6%, net positions 1st–3rd percentiles. A run on this baseline reports nothing — every item above is already in the state file. The chart for this quarter is `files/nvda-weekly-who-sold-chart.png` (Q3 window Jul 1–Sep 30, NVDA traded $190–$230, avg close $214).

## Maintenance

- Re-check the top-5 list yearly: a fund that stops filing, winds down, or leaves the QQQ universe gets swapped by editing this skill and the state file together.
- Re-derive the Form 4 sale threshold ($1M), the ARK threshold ($5M) and the warning threshold ($100M / 6 months) if the alerts are noisy (raise them) or silent for a month while sales happen (lower them).
- Re-derive the congress set every run from the filings — never keep a member on the list past 45 days without a new QQQ trade.
- If a retrieval source in `smart-money-signals` changes (EDGAR path, tracker URL), fix it there once — this skill follows it.

## Done when

This skill is done when a run can state, for every alert or movement it reports, the filing and the filing date behind it, and when a silent run can show the state file was written back with nothing new. Check: pick any reported item and trace it to its filing; any item with no traceable filing means the run is not done. Before finishing, verify the note contains nothing already in the state file, every movement touching a held ticker is marked `[HELD]`, and any attached chart passes the readability rules above.
