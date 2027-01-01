---
name: alert-smart-money-trades
description: Daily alerts of two distinct types — (1) disclosed-trade alerts when Trump, Pelosi or Berkshire Hathaway disclose a NEW trade in a stock the user holds or watches, and (2) signal-convergence alerts when the SAME ticker is surfaced by 2+ signal pools (dip-scanner, journalism/narrative, 13F buys, 13D activist filings, congressional buys, Form 4). Silent when nothing qualifies. Use when asked to "warn me when Trump / Pelosi / Berkshire trade my stocks", "did any smart money trade this ticker", "anything converging", "what's showing up across signals", "run the convergence check", or on the daily schedule. Not a buy signal and not a fundamental verdict.
license: MIT
compatibility: opencode
metadata:
  audience: multi-signal-investors
  domain: smart-money
  role: trade-and-convergence-alerts
---

> **Local configuration:** If `~/.config/alert-smart-money-trades/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `ALERT_SMART_MONEY_TRADES_CONFIG` selects another config file; `ALERT_SMART_MONEY_TRADES_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Alert Smart-Money Trades

Run commands from this skill's directory (`.agents/skills/alert-smart-money-trades` in the repository, or the installed skill directory).

| Alert type | Trigger | Command | Schedule | Alert output |
|---|---|---|---|---|
| Disclosed trades (`SMART-MONEY TRADE ALERT`) | A new disclosed buy or sell by Trump, Pelosi or Berkshire Hathaway in a configured holding or watchlist ticker | `python3 scripts/smart_money_alert.py` | Daily, e.g. about 8 AM ET | One grouped message per run |
| Signal convergence (`CONVERGENCE`) | The same ticker appears in 2+ signal pools, whether or not the user holds it | `python3 scripts/convergence.py --min-sources 2 --json` | Weekdays 08:30 UTC, after the other scans | `=== SIGNAL CONVERGENCE ===` block or JSON; DM per qualifying ticker |

Run only the alert type requested. The daily disclosed-trade run does not automatically send convergence alerts.

## Shared rules

1. **Report only what is actually in the sources.** Never invent a trade or a convergence. A failed source prints `n/d` with the reason; report that reason.
2. **Recommend-only.** Neither alert is a buy or sell call. Never place orders. Educational, not advice.
3. Never put a token in this skill or print one.
4. Send nothing when nothing qualifies.

Both checks use Python 3 standard library. No venv needed.

## Disclosed trades

Notify the user on Telegram AND in chat once per run, with all new matches grouped in one message: who, buy or sell, ticker, amount range and midpoint, trade date, filing date, link to the filing, plus one plain line of context.

Disclosure amounts are ranges; the midpoint is a rough size.

### How it runs

- A daily scheduler (an agent routine or cron) runs `python3 scripts/smart_money_alert.py`. The skill itself installs no scheduler.
- Filings can land on any day, so a daily check catches a new one within a day. Trump (OGE 278-T) and Pelosi (House PTR) disclose days to weeks after the trade; Berkshire files Form 4 within two business days, 13D/G within days to weeks, and the 13F about 45 days after quarter end.
- The script is the only alerter. No agent judgment in between: relay the block it prints.
- Requires `pdftotext` (poppler-utils). Exit 0 = ran (some sources may be n/d); exit 2 = every source failed.

### Chat output rule

- If the output contains `=== SMART-MONEY TRADE ALERT` ... `=== END SMART-MONEY TRADE ALERT ===`, paste that block into the chat verbatim (it is already plain English). If a line says `TELEGRAM PENDING` or `NOTIFY FAILED`, say so in one line.
- If the output says `smart-money: quiet`, send nothing to the chat beyond this skill's normal one-line log. Telegram stays silent.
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

### Dedupe and seeding

- State file `~/.cache/alert-smart-money-trades/state.json` holds a stable key per trade: `source|filing id|ticker|trade date|action|kind|owner|amount range`. Each key alerts once.
- A source that has no seed record seeds silently on its first successful run: it records every matching trade in the window and prints a one-line summary of the most recent ones. A source that failed on the first run seeds on its next good run.
- A new key whose filing is older than 60 days (`--max-age-days`) never alerts (re-filed or amended copies).
- To re-test one alert: delete one key from `alerted` in the state file and rerun.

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

## Signal convergence

Cross-reference the day's signal pools and fire an immediate alert when the same ticker is surfaced by 2+ sources. Convergence indicates elevated, **not proven**, conviction and is time-sensitive. Sources may be **correlated** (a stock can dip because of the headlines), so treat `n_sources` as crowdedness, not independent triangulation.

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

- **`CONVERGENCE` — n_sources = 2 → IMMEDIATE DM.** Don't wait for the weekly brief.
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

### Verification

- [ ] Read every available pool (named the ones it found).
- [ ] Only reported tickers genuinely present in >= min-sources pools.
- [ ] n>=2 → immediate DM; n>=3 → routed to quorum.
- [ ] Notes preserved per source so the user sees WHY each signal fired.

### Schedule

Run **daily 08:30 UTC (Mon–Fri)** — after dip (07:45), crypto (07:50), regime (08:00), journalism (08:15) have populated the pools.
