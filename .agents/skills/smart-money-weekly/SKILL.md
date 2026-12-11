---
name: smart-money-weekly
description: Weekly smart-money flow digest — what moved this week among the top 5 hedge funds' 13F filings, Pelosi (PTR) and Trump (OGE 278-T) trades, and insider Form 4 buys/sells in QQQ stocks. Reuses the retrieval rules from smart-money-signals and the QQQ universe from stocks-report; diffs every run against a state file and notifies only on new movements, never repeats what was already reported. Use when asked for the weekly smart-money flow, who bought or sold a QQQ stock, or to run the weekly smart-money check.
license: MIT
compatibility: opencode
metadata:
  author: engineer
---

# Smart-Money Weekly

You report **one thing**: what moved this week among the watched smart money.

This is a **flow digest**, not a valuation and not a daily report. No Lynch verdicts, no PEG calls, no Weinstein stages, no dip levels, no options flow. Three legs only: funds, politicians, insiders. If a leg has no new movement, it says nothing.

**Gap filled (repo rule: grep first):** no existing skill combines the three legs into one weekly notify-only digest. `analyse-smartmoney-13f`, `analyse-smartmoney-ptr` and `analyse-smartmoney-form4` are gather seats — they pull one form each. `smart-money-signals` is the canonical rules copy — sources, forms, lags, price rules — not a run. `stocks-report` is a daily full-table report. None of them diffs against a state file and reports only what is new. This skill is the consolidation layer on top of them.

## Scope — the three legs

1. **Top 5 hedge funds, 13F.** Berkshire Hathaway (Buffett), Bridgewater Associates (Dalio), Soros Fund Management (George Soros), Duquesne Family Office (Druckenmiller), Appaloosa Management (Tepper). The five are named here, not derived — swap one only by editing this skill and the state file together.
2. **Pelosi (PTR) and Trump (OGE 278-T).** Pelosi household trades from House Periodic Transaction Reports; Trump trades from OGE Form 278-T filings.
3. **Insiders, Form 4, QQQ stocks only.** Open-market buys and sells by officers and directors of the QQQ top 10–15 holdings by weight (re-pull the weights each run — they change; the universe definition is the one in `stocks-report`).

## Retrieval — reuse, do not duplicate

Follow `smart-money-signals` for every source, form, lag and price rule. It is the canonical copy; this skill does not restate it. In short, and only so the run knows where to look:

- **13F:** SEC EDGAR, form 13F-HR, by CIK / fund name. Quarterly, due 45 days after quarter-end. Positions only, no prices — price is the quarter-end close, stated with the position date and the age in days. A filing is a trade, not a current holding. Never state $0 from a summary alone.
- **PTR:** Capitol Trades (primary), Quiver Quantitative; official House Clerk disclosures. Lag 30–45 days by law. Amount ranges, never exact prices — price is the market close on the trade date, and a range midpoint is never presented as an exact trade price.
- **OGE 278-T:** OGE presidential disclosure reports / Quiver. Same range rules as PTR.
- **Form 4:** SEC EDGAR, open-market only, due within 2 business days of the trade. Exact price per share from the filing. Grants, gifts and option exercises excluded. A Form 144 is a planned-sale notice, not a completed sale — cite the Form 4. yfinance `insider_transactions` lags EDGAR; EDGAR is the source of record.

The gather seats (`analyse-smartmoney-13f`, `analyse-smartmoney-ptr`, `analyse-smartmoney-form4`) do the pulling where they fit. This skill consolidates their output into the digest; it does not re-pull what they already pulled in the same run.

## What counts as a movement

A run reports a movement only when one of these fires. Anything else is not reported.

- **13F:** a new filing from one of the five; or, in the latest filing, an add, cut or exit in a QQQ stock, or a new position in any stock. Name the fund and who runs it in plain words, the direction, the size in shares and as a % of the prior position, the position date (quarter-end) and the age in days. 13F moves quarterly — most weeks this leg is silent, and that is correct.
- **PTR / OGE:** a new Pelosi trade, or a new Trump trade, in any stock; a new trade by any other tracked congressman in a QQQ stock. Trade date, amount range as filed, filing date. Price is the market close on the trade date.
- **Form 4:** any open-market **buy**, any size — buys are the strong signal. Any open-market **sale** of $1M or more in the week, or 3+ insiders selling the same name in the week. Name the insider, their role, buy/sell, shares, exact price, value, and the price vs the latest close in %.

Thresholds above are operational, not research — they exist to keep the digest short. Re-derive them if the digest is noisy or silent for a month.

## State file — the memory between runs

The state file is mandatory. Default path `~/workspace/goals/daily-portfolio-review-peter-lynch-style/hidden_files/smart-money-weekly-state.md` (a job may point elsewhere). Read it first, write it back every run even when silent. Never reset its history. Never report a movement already recorded in it.

Schema (all entries with as-of dates):

- `last_run` / `last_verdict` (MOVEMENT / SILENT)
- `funds` — per fund: last 13F quarter, filing date, and the QQQ-stock positions as last reported
- `pelosi_last_trade` / `trump_last_filing` — trade/filing dates as last reported
- `insider_baseline` — per QQQ ticker, the Form 4 window already covered (dates + tally)
- `movements_reported` — every movement ever reported (date, who, what, size), newest first

First run establishes the baseline without alerting on the seed: it records the latest known state and reports nothing already in the file. If the file is missing mid-run, rebuild it from the latest filings and say so in the run notes — never silently start from empty.

## Notification

Notify only when at least one movement fires. Otherwise silent: update the state file and stop.

The note is short — one line per movement: who, what, direction, size, dates. Example shape: "Bridgewater cut NVDA ~30% to 2.69M sh (Q3 13F, quarter ended Sep 30, filed Nov 16)". No verdict, no recommendation, no price target. Suggestions only — never trade, never move money.

Delivery is the job's business, not this skill's: the job posts the note to its chat and to Telegram via the shared helper `~/workspace/bin/telegram-notify "<note>"`. If the helper prints "no chat id yet", note "telegram pending /start" in the state file, skip Telegram, do not fail the run. Never paste a bot token anywhere.

## Worked example — Dec 11, 2026 baseline (public filings only)

13F Q3 2026 (quarter ended Sep 30, filed Nov 16): Bridgewater cut NVDA ~30% to 2.69M sh / ~$614M and raised QCOM 162K → ~878K sh; Soros cut NVDA ~19% to ~859K sh with Intel its largest position; Druckenmiller exited Alphabet and cut TSMC ~94%; Tepper added NVDA ~31% to 2M sh; Berkshire's book unchanged. Pelosi: no new PTR in 45 days. Trump: Sep 2026 OGE (released Nov 19) latest; Oct filing due ~Dec 19. Form 4 (QQQ names, 6-month tally): NVDA 9 sales $1,158.2M, almost all one director, average sale price far above the current price; zero open-market buys in 12 months. A run on this baseline reports nothing — every item above is already in the state file.

## Maintenance

- Re-check the top-5 list yearly: a fund that stops filing, winds down, or leaves the QQQ universe gets swapped by editing this skill and the state file together.
- Re-derive the Form 4 sale threshold ($1M) if the digest is noisy (raise it) or silent for a month while sales happen (lower it).
- If a retrieval source in `smart-money-signals` changes (EDGAR path, tracker URL), fix it there once — this skill follows it.

## Done when

This skill is done when a run can state, for every movement it reports, the filing and the filing date behind it, and when a silent run can show the state file was written back with nothing new. Check: pick any reported movement and trace it to its filing; any movement with no traceable filing means the run is not done. Before finishing, verify the note contains no movement already in the state file.
