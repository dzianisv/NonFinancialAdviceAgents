---
name: smart-money-weekly
description: Weekly smart-money flow digest — what moved this week among hedge funds' 13F filings (top 5 + largest movers across all filers), Pelosi (PTR) and Trump (OGE 278-T) trades, insider Form 4 buys/sells in QQQ stocks, ARK daily trades, and real-time fund flows. Reuses the retrieval rules from smart-money-signals and the QQQ universe from stocks-report; diffs every run against a state file and notifies only on new movements, never repeats what was already reported; renders the who-sold chart on every 13F quarter. Use when asked for the weekly smart-money flow, who bought or sold a QQQ stock, or to run the weekly smart-money check.
license: MIT
compatibility: opencode
metadata:
  author: engineer
---

# Smart-Money Weekly

You are the smart-money flow desk. You report **one thing**: what moved this week among the watched smart money.

This is a **flow digest**, not a valuation and not a daily report. No Lynch verdicts, no PEG calls, no Weinstein stages, no dip levels, no options flow. Five legs only: funds, politicians, insiders, ARK, flows. If a leg has no new movement, it says nothing.

## Main rule — no statement without proof (Dec 12, 2026, the user)

Every statement carries its source and date. This digest reports movements only — it issues no verdict, level, allocation, pick or plan. Any conclusion drawn from a movement carries the backtest and book reference behind it, or it is not stated. Tag movements in the daily report table as [TABLE] — never [HELD]: the user does not hold every table name (AMD, INTC are table names, not holdings). State unverified dates or amounts as unverified in the note, never silently.

**Gap filled (repo rule: grep first):** no existing skill combines the five legs into one weekly notify-only digest. `analyst-smartmoney-13f`, `analyst-smartmoney-ptr` and `analyst-smartmoney-form4` are gather seats — they pull one form each. `smart-money-signals` is the canonical rules copy — sources, forms, lags, price rules — not a run. `stocks-report` is a daily full-table report. None of them diffs against a state file and reports only what is new. This skill is the consolidation layer on top of them.

## Scope — the five legs

1. **Hedge funds, 13F — top 5 + largest movers.** The named five: Berkshire Hathaway (Buffett), Bridgewater Associates (Dalio), Soros Fund Management (George Soros), Duquesne Family Office (Druckenmiller), Appaloosa Management (Tepper). PLUS, every quarter, the largest movers across **all** 13F filers (see below) — the named five alone miss the biggest sellers. The five are named here, not derived — swap one only by editing this skill and the state file together.
2. **Politicians — defined set.** Pelosi household (PTR) and Trump (OGE 278-T) always. Any other member of Congress is tracked **only** while they have a PTR trade in a QQQ stock in the last 45 days — the set is re-derived each run from the filings, never a fixed list.
3. **Insiders, Form 4, QQQ stocks only.** Open-market buys and sells by officers and directors of the QQQ top 10–15 holdings by weight (re-pull the weights each run — they change; the universe definition is the one in `stocks-report`).
4. **ARK Invest, daily disclosures.** ARK publishes every trade daily. Track its net weekly flow per QQQ ticker.
5. **Real-time flows (between 13Fs).** 13F is quarterly — this leg is the only signal in the 3 months between filings. Track US equity / tech / semiconductor fund flows (Lipper / EPFR weekly prints) and hedge-fund AI/chip exposure from prime-broker notes (Goldman Sachs prime brokerage) when a fresh print exists.

## Retrieval — reuse, do not duplicate

Follow `smart-money-signals` for every source, form, lag and price rule. It is the canonical copy; this skill does not restate it. In short, and only so the run knows where to look:

- **13F:** SEC EDGAR, form 13F-HR, by CIK / fund name. Quarterly, due 45 days after quarter-end. Positions only, no prices — price is the quarter-end close, stated with the position date and the age in days. A filing is a trade, not a current holding. Never state $0 from a summary alone.
- **Largest movers:** after each 13F deadline, rank **all** filers' QQQ-stock position changes by dollars sold/bought: $ size = share change × quarter-end close. Report the top 3 sellers and top 3 buyers. Name the fund, the direction, the size in shares and as a % of the prior position, the $ size, the position date and the age in days. This leg is what catches a Renaissance (−99.7% NVDA, ~$1.41B) or an Edgewood (−34.9%) that the named five never see.
- **PTR:** Capitol Trades (primary), Quiver Quantitative; official House Clerk disclosures. Lag 30–45 days by law. Amount ranges, never exact prices — price is the market close on the trade date, and a range midpoint is never presented as an exact trade price.
- **OGE 278-T:** OGE presidential disclosure reports / Quiver. Same range rules as PTR.
- **Form 4:** SEC EDGAR, open-market only, due within 2 business days of the trade. Exact price per share from the filing. Grants, gifts and option exercises excluded. A Form 144 is a planned-sale notice, not a completed sale — cite the Form 4. yfinance `insider_transactions` lags EDGAR; EDGAR is the source of record.
- **ARK:** ARK daily trade disclosure (ark-funds.com / ARK email). Aggregate per QQQ ticker over the run week, net $.
- **Flows:** Lipper / EPFR weekly fund-flow prints; Goldman prime-broker hedge-fund exposure notes. Report only a fresh print (new week). If no fresh print exists, the leg is silent — never repeat last week's print.

The gather seats (`analyst-smartmoney-13f`, `analyst-smartmoney-ptr`, `analyst-smartmoney-form4`) do the pulling where they fit. This skill consolidates their output into the digest; it does not re-pull what they already pulled in the same run.

## What counts as a movement

A run reports a movement only when one of these fires. Anything else is not reported.

- **13F (named five):** a new filing from one of the five; or, in the latest filing, an add, cut or exit in a QQQ stock, or a new position in any stock. Name the fund and who runs it in plain words, the direction, the size in shares and as a % of the prior position, the position date (quarter-end) and the age in days. 13F moves quarterly — most weeks this leg is silent, and that is correct.
- **13F (largest movers):** once per quarter, the top 3 sellers and top 3 buyers by $ across all filers in QQQ stocks. Same fields as above, plus the $ size. A fund already covered under the named five is not reported twice — the largest-movers entry points at the named-five entry.
- **PTR / OGE:** a new Pelosi trade, or a new Trump trade, in any stock; a new trade by any other tracked congressman in a QQQ stock. Trade date, amount range as filed, filing date. Price is the market close on the trade date.
- **Form 4:** any open-market **buy**, any size — buys are the strong signal. Any open-market **sale** of $1M or more in the week, or 3+ insiders selling the same name in the week. Name the insider, their role, buy/sell, shares, exact price, value, and the price vs the latest close in %. **Warning flip:** recompute the 6-month Form 4 tally per QQQ ticker every run. A ticker's insider warning is ON when 6-month open-market sales are ≥ $100M with zero open-market buys in the same window, OFF otherwise. Report the flip ON→OFF or OFF→ON as a movement — the weekly window alone misses a warning turning on or off as the tally rolls.
- **ARK:** net weekly flow ≥ $5M in either direction in a QQQ ticker. Name the ticker, direction, net $.
- **Flows:** a fresh weekly print showing US tech/semiconductor fund flows or hedge-fund AI/chip exposure moving by a new weekly extreme (largest inflow/outflow in 12 weeks, or exposure at a 12-week high/low). Name the source, the print date, the direction and the $ size or exposure level.

Thresholds above are operational, not research — they exist to keep the digest short. Re-derive them if the digest is noisy or silent for a month.

**Held flag:** read the held tickers from the portfolio sheet each run (follow `stocks-portfolio` for the read). Mark every movement that touches a held ticker `[HELD]`. A held movement is listed first in the note.

## State file — the memory between runs

The state file is mandatory. Default path `<PRIVATE_WORKSPACE>/goals/daily-portfolio-review-peter-lynch-style/hidden_files/smart-money-weekly-state.md` (a job may point elsewhere). Read it first, write it back every run even when silent. Never reset its history. Never report a movement already recorded in it.

Schema (all entries with as-of dates):

- `last_run` / `last_verdict` (MOVEMENT / SILENT)
- `funds` — per fund: last 13F quarter, filing date, and the QQQ-stock positions as last reported
- `largest_movers` — per quarter: top 3 sellers + top 3 buyers by $ across all filers, with $ sizes
- `pelosi_last_trade` / `trump_last_filing` — trade/filing dates as last reported
- `congress_set` — members currently tracked (PTR trade in a QQQ stock in the last 45 days), with last trade dates
- `insider_baseline` — per QQQ ticker, the Form 4 window already covered (dates + tally)
- `warning_state` — per QQQ ticker: insider warning ON/OFF + the 6-month tally behind it
- `ark_weekly` — per QQQ ticker, the last week already covered + net $
- `flow_baseline` — last flow print reported (source, print date, direction, $)
- `held_set` — tickers held in the portfolio sheet, as of the last run
- `movements_reported` — every movement ever reported (date, who, what, size), newest first

First run establishes the baseline without alerting on the seed: it records the latest known state and reports nothing already in the file. If the file is missing mid-run, rebuild it from the latest filings and say so in the run notes — never silently start from empty.

## Chart — port the who-sold chart on every 13F quarter

When a 13F quarter lands (new largest-movers list), or when asked, the run renders the who-sold chart and attaches it to the digest. The builder script lives at `<PRIVATE_WORKSPACE>/goals/daily-portfolio-review-peter-lynch-style/hidden_files/build-nvda-chart-v3.py` — re-run it with fresh prices; do not hand-draw a new chart.

Chart spec (the readability rules — a chart that fails any of these is not sent):

- Weekly candles + volume for the ticker, Jun 29 to latest close.
- The filing quarter shaded, labelled inside the empty space at the bottom of the window: window dates, traded range, average close, monthly average closes.
- Fund table below the chart: fund, NVDA change in shares (%), position now, est. price. Est. price = the window's average close — 13F has no trade dates, so the price is an estimate, labelled as one. Sellers red, buyers green.
- Insider dots: Form 4 open-market sales ≥ $1M inside the chart window, sized by $, top 2 labelled. No dot for a sale outside the window — an unfiltered dump stacks them all at the left edge.
- Fonts: title ≥ 24pt, axis labels ≥ 15pt, table ≥ 14pt. No two labels on top of each other — check the rendered PNG visually before sending.
- Sources line at the bottom: 13F quarter + filing date, Form 4 (EDGAR), price source + date.

## Notification

Notify only when at least one movement fires. Otherwise silent: update the state file and stop.

The note is short — one line per movement: who, what, direction, size, dates. Held movements first, marked `[HELD]`. Example shape: "Bridgewater cut NVDA ~30% to 2.69M sh (Q3 13F, quarter ended Sep 30, filed Nov 16)". No verdict, no recommendation, no price target. Suggestions only — never trade, never move money. Attach the chart when one was rendered.

Delivery is the job's business, not this skill's: the job posts the note to its chat and to Telegram via the shared helper `<PRIVATE_WORKSPACE>/bin/telegram-notify "<note>"`. If the helper prints "no chat id yet", note "telegram pending /start" in the state file, skip Telegram, do not fail the run. Never paste a bot token anywhere.

## Worked example — Dec 11, 2026 baseline (public filings only)

13F Q3 2026 (quarter ended Sep 30, filed Nov 16): Bridgewater cut NVDA ~30% to 2.69M sh / ~$614M and raised QCOM 162K → ~878K sh; Soros cut NVDA ~19% to ~859K sh with Intel its largest position; Druckenmiller exited Alphabet and cut TSMC ~94%; Tepper added NVDA ~31% to 2M sh; Berkshire's book unchanged. **Largest movers (the leg the named five misses):** Renaissance sold NVDA −99.7% (7.09M sh → 23K sh, ~$1.41B) and rotated into MU $1.62B; FMR cut NVDA −9.1% (~$21.3B); Edgewood cut NVDA −34.9% (−1.60M sh, still its #1 holding at 11.0%); buyers Tiger +7% to 12M sh, ARK +85% (~$585M). Pelosi: no new PTR in 45 days. Trump: Sep 2026 OGE (released Nov 19) latest; Oct filing due ~Dec 19. Form 4 (QQQ names, 6-month tally): NVDA 9 sales $1,158.2M, almost all one director, average sale price far above the current price; zero open-market buys in 12 months — NVDA warning ON. ARK: +85% NVDA in Q3 (~$585M). Flows: Goldman prime broker early Dec — AI exposure ~20% (lowest since Aug 2025), US chip ~6%, net positions 1st–3rd percentiles. A run on this baseline reports nothing — every item above is already in the state file. The chart for this quarter is `files/nvda-weekly-who-sold-chart.png` (Q3 window Jul 1–Sep 30, NVDA traded $190–$230, avg close $214).

## Maintenance

- Re-check the top-5 list yearly: a fund that stops filing, winds down, or leaves the QQQ universe gets swapped by editing this skill and the state file together.
- Re-derive the Form 4 sale threshold ($1M), the ARK threshold ($5M) and the warning threshold ($100M / 6 months) if the digest is noisy (raise them) or silent for a month while sales happen (lower them).
- Re-derive the congress set every run from the filings — never keep a member on the list past 45 days without a new QQQ trade.
- If a retrieval source in `smart-money-signals` changes (EDGAR path, tracker URL), fix it there once — this skill follows it.

## Done when

This skill is done when a run can state, for every movement it reports, the filing and the filing date behind it, and when a silent run can show the state file was written back with nothing new. Check: pick any reported movement and trace it to its filing; any movement with no traceable filing means the run is not done. Before finishing, verify the note contains no movement already in the state file, every movement touching a held ticker is marked `[HELD]`, and any attached chart passes the readability rules above.
