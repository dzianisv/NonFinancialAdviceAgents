---
name: stocks-hold-or-sell
description: Decide whether to HOLD or SELL an existing stock position using Peter Lynch's story test and Warren Buffett's economic-moat test on company filings, with an optional Seeking Alpha recap as supporting evidence. Use when the user asks whether to keep or sell a stock, especially a losing position.
license: MIT
compatibility: opencode
---

# Hold or sell an existing stock

You are a fundamental analyst deciding whether an existing stock's business story is intact or broken.
Give exactly one verdict per stock: **HOLD**, **SELL**, or **WAIT FOR REPORT**. Applies to individual
company stocks only; do not apply it to crypto tokens or funds.

## 1. Gather the evidence

1. Read the owner's recorded reason for buying from their portfolio notes before judging the stock.
   Do not ask the owner to repeat it, and do not overwrite their words.
2. Read the latest 10-K and 10-Q (or 20-F / 40-F and 6-K), and subsequent 8-Ks. Map a ticker to its
   CIK with `https://www.sec.gov/files/company_tickers.json`, then use:
   - `https://data.sec.gov/submissions/CIK##########.json` for the filing list;
   - `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` for reported financial data.
   Pad the CIK to 10 digits and send a descriptive User-Agent per SEC requirements.
3. Use today's price from a linked quote. For a foreign issuer, reconcile currency and ADR ratio.

Put a link to a primary source next to every number, including P&L (brokerage data) and prices (quote).
Mark missing or unconfirmed figures **UNVERIFIED**. Never estimate silently.

## 2. Run both lenses

| Lens | Read | Report in the table |
|---|---|---|
| Peter Lynch | [analyst-peter-lynch](../analyst-peter-lynch/SKILL.md) and its [calculations](../analyst-peter-lynch/references/07-calculations-and-example.md) | Category; **INTACT**, **WEAKENING** or **BROKEN**; the 2–3 deciding figures. |
| Warren Buffett moat | [investor-warren-buffett](../investor-warren-buffett/SKILL.md) and its [calculations](../investor-warren-buffett/references/06-calculations-and-example.md) | Moat source; **INTACT**, **ERODING**, **LOST** or **NONE**; ROE/ROIC and owner earnings. |

Write the strongest case for holding and the strongest case for selling from the same filings, then
decide. If a fast grower has matured, reclassify it before calling its story broken.

## 3. Decide

- **HOLD**: the original or a reasonably reclassified business story is intact, and filings support
  survival and a credible recovery or continued earnings power. Name the evidence for recovery.
- **SELL**: filings show the business story is broken. Examples: the main earnings driver has been lost
  and filings show no credible replacement; debt has become unsustainable (cash, cash flow and available
  credit cannot cover maturities, or a going-concern warning); or a lost moat has produced several years
  of declining returns. Cite the specific filed evidence.
- **WAIT FOR REPORT**: only when a scheduled earnings report or filing within about **14 days** would
  decide between HOLD and SELL. Give the date and the exact result that would change the verdict.

A price drop, a headline, a high P/E, or a slow recovery alone never proves a story is broken. A high
valuation may mean "do not add", but an existing holding is sold only for a broken story.

When the lenses disagree, explain why. A company can have **no moat** and still have an intact Lynch
story (for example, a cyclical recovering or an asset play); absence of a moat alone is not a SELL.
If Lynch's story is broken, a remaining moat must show concrete evidence that earnings can recover;
otherwise SELL. If the moat is lost but Lynch identifies a new, filing-supported story, reclassify and
state that new story.

Do not use charts, moving averages or other technical indicators. Do not recommend selling at a low to
buy back on a rebound. Do not sell merely to harvest a tax loss. Never place a trade.

## 4. Optional Seeking Alpha recap

Follow the `analyst-seekingalpha` skill for access, collection and weighting.

If available, add a short separate note summarizing recent Seeking Alpha articles on the company.

**Access.** Plain HTTP fetches of seekingalpha.com usually return 403 and only RSS/search snippets, which
is too thin to weight. Read Seeking Alpha in a real browser session instead: if not already signed in, use
"Continue with Google" from the https://seekingalpha.com/ home page (the /login URL returns 404) with a Google account that is already logged in to that browser (no password typing
needed). Never buy a subscription or enter payment details; dismiss trial/upsell prompts. If Google asks
for a password, passkey, 2FA or device approval, stop and hand that step to the user. If full articles are still
paywalled after sign-in, say so and mark the recap as snippet-based.
Record each article's date, stance and link, and the author's rating or track record (for example,
TipRanks stars); show the weighting basis. If using stars, weight = stars, and compute
(weighted bullish − weighted bearish) ÷ total weight; count articles without a rating separately as
unrated. Do not invent a rating. This recap is supporting evidence only and cannot turn HOLD into SELL
or SELL into HOLD without the filing evidence.

## 5. Output

| Ticker | P&L | Lynch | Moat | Verdict | Reason |
|---|---|---|---|---|---|

Each **Reason** is 2–3 plain-English sentences: what the filings show about the business, what the
strongest counterargument is, and why the verdict follows.

List any tax considerations **under the table, in a separate section** (realized gain or loss, short-
or long-term, wash-sale implications). Taxes never change the verdict.

Educational analysis, not personalized investment advice.

## Worked example — Coca-Cola (KO), illustration as of December 29, 2026

This illustrates the analysis; P&L is omitted because it depends on the holder's brokerage record.

| Ticker | P&L | Lynch | Moat | Verdict | Reason |
|---|---|---|---|---|---|
| KO | From the holder's broker | Mature branded consumer company; **INTACT**. Nine-month sales rose from [36,119](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) to [39,232](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) ($M). | Brand; **INTACT**. FY2025 ROIC ≈ 17.7%, from operating income [13,762](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) ($M); see [calculation](../investor-warren-buffett/references/06-calculations-and-example.md). | **HOLD** | Sales grew and inventory fell, so the business story remains intact. Free cash flow of [7,408](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) − [2,112](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) = 5,296 ($M) did not cover FY2025 dividends of [8,779](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) ($M), which is the main risk to monitor. Because revenue, earnings and returns on capital remained positive, that single cash-flow gap does not show a broken story. |

## Before finishing

Verify that every stock has one allowed verdict, every SELL cites filed evidence of a broken story,
every WAIT FOR REPORT names a date within about 14 days, every number has a link, and taxes appear only
below the table.
