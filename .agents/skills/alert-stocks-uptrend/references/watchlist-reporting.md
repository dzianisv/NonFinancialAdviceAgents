# Watchlist reporting

Supporting reference for [alert-stocks-uptrend](../SKILL.md). The rules in that skill govern: alerts are information only, and every buy rule cites its backtest.

## Valuation and momentum table

Save the full table to the private run file every run, including tickers that did not drop. Deliver it only with an alert or when the user asks to see the run; a quiet day stays quiet. The alert list itself shows only triggered tickers.

[`smart-money-signals`](../../smart-money-signals/SKILL.md) owns the definitions, sources, forms, publication delays and price rules for insiders, Congress, 13F, options, forward P/E, PEG and momentum. Link to it; do not redefine them here.

Columns: **Ticker | Forward P/E (date, source) | Forward EPS growth % | PEG (basis named) | Momentum | Trend | Review**. Include one row per watched ticker.

- PEG = forward P/E ÷ forecast forward EPS growth, using earnings with one-off gains removed. Growth comes from a sourced, dated forecast. Never derive growth by dividing forward P/E by a published PEG. With no sourced forecast, print n/d and the reason. A published PEG of unnamed basis is only a labelled cross-check.
- VOO and QQQ use index forward P/E and PEG. For QQQ, a published holdings-weighted PEG (for example BUSTUDY Nasdaq-100 forward PEG, bustudy.kr/en/nasdaq100) may be shown with its source and date; never hardcode it. Read the latest valuation file available at run time. If a later report updates the figure, append the correction to the current day's `dip-alert-<date>.md`. If the report drops the figure, both print n/a.
- Carry forward P/E from the last stockanalysis.com or other provider crawl only when labelled with the crawl date. Rescaled forward P/E = provider forward P/E × (current close ÷ close on the provider figure's date), holding EPS estimates fixed. Never invert the ratio. A dip alert and a report must use the same basis; one provider and date wins per ticker per day, or both show their inputs and explain the difference. Check whether estimates changed before saying they did not.
- Valuation descriptions use the calculated PEG: below 1 low, 1–1.5 middle, above 2 high. Apply the same bands to every ticker. These are descriptions, not buy rules (H-009 FAIL). A price implied by a target PEG may be noted as a valuation line, never used as an entry price.
- Compute MACD internally but do not print MACD numbers. Show dated words:
  - **Momentum**, from the MACD histogram: Rising / Falling / Flat, plus Strong when the MACD line is at least 0.05 × price away from zero, otherwise Weak.
  - **Trend:** Uptrend (price above the 50-day average and MACD line above zero), Downtrend (price below it and MACD line below zero), Sideways (the two disagree). Print the % distance from the 50-day average. Always state the basis so the label can be checked against the printed numbers.
  - If the dip alert and the daily report show different momentum for the same ticker, find and fix the wrong calculation before delivery.
- Any price mentioned names its basis: a drawdown level, a straddle low with its strike and expiry, a put wall with open interest and expiry, a recent low with its date, or the 50-day average. Give forward P/E and PEG at that price and say whether valuation is published or calculated. If a price cannot be pulled, write n/d, the reason, and when it becomes available. A level above the current price is a level the price would need to rise to; say so.
- Re-derive options levels from the current run's chain. Pull options chains after the close. Write the dip run's options data to `options-check-<date>-dipalert.json`; the report writes `options-check-<date>-report.json`. Never share one filename. Store the computed values for every level actually printed. If a level changes, state the change. Keep an older level only if it is still a current market level (a put wall at that strike with open interest, a recent low at that price with its date, a drawdown level, or the 50-day average).
- Use one review label and one primary price per ticker per day. The dip alert and the daily report must agree on the review, entry price and tranche state. If they disagree, resolve it from current data before delivery; any other level is labelled "reference level only, not the entry". If unresolved, name the difference and its reason before delivery.
- **DON'T ADD** requires calculated PEG above 2 (show the figure) or an earnings break (show the date). A high forward P/E without growth data is a valuation note under WAIT/HOLD. A broken thesis, established by the fundamental review, is a SELL/TRIM review, not a reason to hold merely because the price fell.
- If options terms appear, add a short glossary: "Straddle = the price of a call plus a put at the same strike; it shows how far the market expects the price to move by that date. Breakevens = the low and high prices the stock must reach for the straddle buyer to break even. Call wall = the strike with the most open call contracts. Put wall = the strike with the most open put contracts." Max pain agrees with the report for the same expiry and open-interest date; a disagreement is a computation error to fix before delivery.

## Insiders and other filings

- Read the latest report's shared filings files (`filings-<date>.md`/json and `oge-<date>.json`). If none exists, run the check yourself. Name the source and check time for Congress and government-official disclosures. Correct any line that contradicts the shared file.
- Use the EDGAR tally file `form4-tally-<date>.json` for insider sales: sale count, total sold, average price and biggest seller. Never run the warning test on an aggregator tally. If no EDGAR tally exists, say "EDGAR tally not yet pulled"; list known individual sales without claiming a complete total. A total printed beside its components must equal their sum.
- Put any insider warning in that ticker's review and in a one-line note under the full table, including warnings for tickers that did not drop.
- Every warning states the facts: number of open-market sales, total sold, largest seller, sale price range, how far those prices are above the current price in $ and %, what % of their own holdings the largest sellers sold, and how much was under a 10b5-1 plan or a repeated pattern versus a one-off sale. Definition and warning test: `smart-money-signals`.
- Call a filing watch settled only after the SEC EDGAR intake closes (22:00 ET), and name the check time. Source and timing details live in `smart-money-signals`.

## Corrections

- If a later run, including a rerun, corrects a fact the dip alert stated — a price, entry, earnings, filing, insider tally, sizing base or partial fill — the later run appends a dated correction to the earlier file before it delivers. A note in the later file saying it supersedes the earlier one is not enough.
- Re-read the newest daily report by file modification time. Re-read the user's private portfolio data every run for sizing, even when there is no new close, and state the base and its date beside any share count. If that read fails, record the gap and the last successful read date, and print no share counts.
- A tranche whose condition has already been met keeps its remaining shares sized at its entry price; the next tranche is sized at the next entry price. Name the price basis.
- Never state that a file or folder exists without checking it in the current run.
