---
name: stocks-hold-or-sell
description: Decide whether to HOLD or SELL an existing stock position using Peter Lynch's story test and Warren Buffett's economic-moat test on company filings, with full-text analyst articles and Morningstar as supporting evidence. Includes the confidence rubric, separate due diligence for calls under 75%, and the decision table. Use when the user asks whether to keep or sell a stock, especially a losing position, and for every losing stock in a tax-loss harvesting review.
license: MIT
compatibility: opencode
---

# Hold or sell an existing stock

You are a fundamental analyst deciding whether an existing stock's business story is intact or broken.
Follow the steps in order for every stock. This file is the single due-diligence protocol also used by
[tax-loss-harvesting](../tax-loss-harvesting/SKILL.md).

Applies to individual company stocks. Do not apply Lynch or Buffett to crypto tokens or funds; see
"Funds and crypto" in [tax-loss-harvesting](../tax-loss-harvesting/SKILL.md).

**Every losing position gets exactly one verdict: HOLD or SELL.** Nothing between them. Only a
non-losing position may get **WAIT FOR REPORT**, under the conditions in section 3.

If an earlier verdict exists in the owner's portfolio record, read it. Refresh the evidence today, but
**never flip a verdict without a new verified fact** (section 3).

## 1. Gather the evidence

1. Read the owner's recorded reason for buying (the "Why bought?" field or equivalent) from their
   portfolio notes before judging the stock. Never ask the owner why they bought, and never overwrite
   their words. If the record has no thesis, write "no recorded thesis" and investigate the filings
   yourself.
2. Read the latest 10-K and 10-Q (or 20-F / 40-F and 6-K), all subsequent 8-Ks, and the latest earnings
   call transcript. Map a ticker to its CIK with `https://www.sec.gov/files/company_tickers.json`, then use:
   - `https://data.sec.gov/submissions/CIK##########.json` for the filing list;
   - `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` for reported financial data.
   Pad the CIK to 10 digits and send a descriptive User-Agent per SEC requirements.
3. Use today's price from a linked quote. For a foreign issuer, reconcile currency and ADR ratio.
4. Check recent insider trades (Form 4) through
   [smart-money-signals](../smart-money-signals/SKILL.md), focusing on fundamentals and insiders.
   Separate open-market purchases and sales from grants, option exercises, tax withholding and
   prearranged plans. Record buybacks and share dilution too.

[analyst-stocks](../analyst-stocks/SKILL.md) lists the stock skills, and
[stocks-report](../stocks-report/SKILL.md) can supply filing, fundamental and insider data. For losing
positions, use only their fundamental data, not their technical signals.

Put a link to a primary source next to every number, including P&L (brokerage data) and prices (quote).
Mark missing or unconfirmed figures **UNVERIFIED**. Never estimate silently.

## 2. Run the lenses

Primary lenses, from the filings:

| Lens | Read | Report in the table |
|---|---|---|
| Peter Lynch | [analyst-peter-lynch](../analyst-peter-lynch/SKILL.md) and its [calculations](../analyst-peter-lynch/references/07-calculations-and-example.md) | Category; **INTACT**, **WEAKENING** or **BROKEN**; the 2–3 deciding figures. |
| Warren Buffett moat | [investor-warren-buffett](../investor-warren-buffett/SKILL.md) and its [calculations](../investor-warren-buffett/references/06-calculations-and-example.md) | Moat source; **INTACT**, **ERODING**, **LOST** or **NONE**; ROE/ROIC and owner earnings. |

For Lynch, check all of these against the recorded thesis. Compare the latest period with the same
period a year earlier, and look at several quarters for the trend:

1. **Story and category**: is the reason for buying still true? Classify the company (slow grower,
   stalwart, fast grower, cyclical, turnaround, asset play). Check revenue, volume and the operating
   measure that drives the business.
2. **Margins**: gross and operating margin, and any change in company guidance.
3. **Cash flow vs dividend**: free cash flow = operating cash flow − capital expenditure. Compare it
   with dividends paid; if the company pays none, record that and assess cash burn or cash generation.
4. **Inventory vs sales**: year-over-year inventory growth against year-over-year sales growth. If the
   business has no inventory, use the equivalent operating measure and say why.
5. **Balance sheet**: cash, debt, maturities in the next two years, and available credit.
6. **Insiders**: open-market buys and sells, buybacks and dilution, for the Insiders column.

Supporting lenses:

- **Analysts**: section 4.
- **Morningstar**: run [analyst-morningstar](../analyst-morningstar/SKILL.md). Record the moat, fair
  value, whether the stock is undervalued, fairly valued or overvalued, the date and any OUTDATED flag.
  If there is no coverage, write what was searched and that no Morningstar view was found.

Write the strongest case for holding and the strongest case for selling from the same filings, then
decide. Test HOLD as hard as SELL. If a fast grower has matured, reclassify it before calling its story
broken.

## 3. Decide

- **HOLD**: the original or a reasonably reclassified business story is intact, and filings support
  survival and a credible recovery or continued earnings power. Name the evidence for recovery.
- **SELL**: filings show the business story is broken. Examples: the main earnings driver has been lost
  and filings show no credible replacement; debt has become unsustainable (cash, cash flow and available
  credit cannot cover maturities, or a going-concern warning); or a lost moat has produced several years
  of declining returns. Cite the specific filed evidence.
- **WAIT FOR REPORT**: only for a position that is **not** at a loss, and only when a scheduled earnings
  report or filing within about **14 days** would decide between HOLD and SELL. Give the date and the
  exact result that would change the verdict. For a losing position, choose HOLD or SELL now; you may
  add a dated re-check to the **Why** cell, with the exact result that would change the call.

A price drop, a headline, a high P/E, or a slow recovery alone never proves a story is broken. A high
valuation may mean "do not add", but an existing holding is sold only for a broken story.

When the lenses disagree, explain why. A company can have **no moat** and still have an intact Lynch
story (for example, a cyclical recovering or an asset play); absence of a moat alone is not a SELL.
If Lynch's story is broken, a remaining moat must show concrete evidence that earnings can recover;
otherwise SELL. If the moat is lost but Lynch identifies a new, filing-supported story, reclassify and
state that new story.

Analysts and Morningstar are support only. They never turn HOLD into SELL or SELL into HOLD without
filing evidence.

Do not use charts, moving averages or other technical indicators. Do not recommend selling at a low to
buy back on a rebound. Do not turn a tax saving into a claim that the business story is broken. Never
place or cancel a trade or change a brokerage setting; the owner does that.

**Stability of verdicts.** Compare the proposed verdict with the previous one.

- If no new fact changes the business evidence, keep the previous verdict, even if the price moved.
- If a verdict changes, write in **Why**: "Changed from HOLD to SELL because [specific new fact, date,
  source link]", or the reverse. A corrected factual error counts only if you name the error and the
  verified correction with its source.
- A tax-only sale of some shares does not change a HOLD verdict.

If a recommendation relies on a market pattern or timing claim, run
[backtest](../backtest/SKILL.md) first and report its result, including FAIL or INCONCLUSIVE. Until
tested, call the idea untested and do not present it as a pick.

## 4. Analyst articles

Run [read-news](../read-news/SKILL.md) for each ticker (`--assets`, section "Analyst articles": FT, WSJ
and Seeking Alpha).

1. Aim for at least **3 independent full-text analyst articles** per stock, published after the latest
   earnings report. Look for the strongest arguments on both sides.
2. Read each article **from beginning to end**. A title, summary, rating label, preview or snippet is
   not a full read. If the article cuts off at a paywall, mark it **preview**.
3. When Seeking Alpha is paywalled or locks an article, try the next article and these free full-text
   sources: earnings call transcripts, company investor-relations pages, Motley Fool, Reuters, Zacks,
   TipRanks and free Morningstar pages. Transcripts and company releases are primary-source context;
   label them as such and do not count them as independent analyst opinions. Never bypass a paywall.
4. For every article, record: author or firm, publication date, link, the author's rating and price
   target, the author's track record, and **full text** or **preview**. If a field is absent, write
   "not stated" or "unknown"; do not guess. Mark inferred ratings as inferred.
5. Write one line summarizing each article's actual argument, and check its key numbers against the
   filings.
6. Weight each author by track record: TipRanks success rate (with the number of tracked ratings and
   average return), using the weights in `read-news`. If TipRanks has no record, use the Seeking Alpha
   author rating if one is shown and record its scale. Convert that rating to a percentage of the
   scale's maximum:
   - **1.5** if the rating is at least 75%;
   - **1** if it is at least 50% and below 75%;
   - **0.5** if it is below 50%.
   If neither record exists, use **1** and write "unknown"; follower counts alone are not a track
   record. Apply the stale, thin and incorrect-number reductions in `read-news`.
7. Give previews **zero weight** in the verdict. List them in References as previews. Count syndicated
   copies and repeat articles by the same author only once.
8. Write **one weighted verdict** (BUY, HOLD or SELL) with the main reasons and the authors whose
   arguments decided it. Do not just list bullish and bearish points or count ratings. If evidence is
   still thin, say so.

## 5. Confidence score

Score every call with whole numbers. The score measures how well the evidence supports the **business
verdict**. It is a triage score, not a calibrated probability. Add the four parts; the maximum is 100.

### A. Filing facts — 40 points

Score each of these eight items: (1) story, category and sales trend; (2) margins and guidance;
(3) cash flow and dividends; (4) inventory versus sales, or the equivalent measure; (5) balance sheet;
(6) durability of the moat; (7) insiders and capital allocation; (8) evidence for recovery (for HOLD) or
absence of a credible recovery (for SELL).

| Points per item | Meaning |
|---|---|
| 5 | Verified evidence clearly supports the chosen verdict |
| 3 | Verified evidence is mixed but leans toward the chosen verdict |
| 2 | Verified evidence is neutral (for example, no insider trades) |
| 1 | Verified evidence conflicts with the chosen verdict |
| 0 | Evidence is missing or unverified |

### B. Lens agreement — 25 points

| Lens | Agrees | Mostly agrees | Mixed | Leans against | Disagrees or unavailable |
|---|---:|---:|---:|---:|---:|
| Lynch | 6 | 5 | 3 | 2 | 0 |
| Buffett | 6 | 5 | 3 | 2 | 0 |
| Analysts (weighted verdict) | 8 | 6 | 4 | 2 | 0 |
| Morningstar | 5 | 4 | 3 | 1 | 0 |

Compare each lens's reasoning with the chosen verdict. For Morningstar, judge both the moat assessment
and the valuation. An analyst or Morningstar HOLD counts as support for HOLD when their reasons say the
business is intact.

### C. Evidence quality — 20 points

| Part | Points |
|---|---|
| Full-text analyst articles | 3 points per independent full article, up to 3 articles = **9**. Previews earn 0. |
| Analyst coverage and freshness | **3** = at least 3 full articles, all counted articles published after the latest results; **2** = at least 2 articles after the latest results; **1** = one article after the latest results, or only older articles; **0** = none. |
| Primary filings | **5** = latest 10-K/10-Q, subsequent 8-Ks and latest transcript read, and EDGAR rechecked today; **3** = latest periodic filing read, but a transcript or minor update is missing; **2** = only an earnings release or incomplete filing data; **0** = no current filing read. |
| Morningstar | **3** = current moat and fair value from a full current source; **2** = current moat and valuation from a short source; **1** = outdated or only one of the two fields; **0** = unavailable. |

### D. Near-term catalyst risk — 15 points

Check the calendar for the next 31 days: earnings, debt maturities, dividend decisions, regulatory or
court decisions, product launches and management changes. **More points means less risk** that an event
will reverse the call.

| Points | Meaning |
|---|---|
| 15 | Calendar checked; no material event found |
| 12 | An event exists but is unlikely to affect the evidence behind this call |
| 8 | An event could weaken or strengthen the call; the outcome is uncertain |
| 4 | A decisive event within 14 days could reverse the call |
| 0 | An immediate binary event decides the call, or the calendar was not checked |

Show the breakdown in every Confidence cell, for example:
**70%**<br>Filings 28/40; lenses 18/25; evidence 12/20; catalyst 12/15.

## 6. Calls under 75%: separate due diligence

Run this for **every** call whose score is below 75%, including HOLDs. Start with proposed sells, then
the remaining positions.

1. Write a numbered list of the **specific missing proofs** for that stock. Each item must name the
   question, the metric and the document or source that would answer it. "Need more research" is not
   specific enough.
2. Start a **separate** due-diligence task for that stock. If subagents are available, use **one
   subagent per ticker**. If not, do each ticker separately, one after another. Give the task the
   ticker, the recorded thesis, the previous verdict, the initial score breakdown, the sources already
   read and the missing-proof list.
3. The task must:
   - read additional full-text analyst articles not read before, including credible opposing views,
     and weight them by track record;
   - reopen the latest 10-Q (or 10-K), subsequent 8-Ks and latest earnings call transcript, and extract
     the numbers that answer each missing proof;
   - recheck Morningstar moat and fair value;
   - mark each missing proof **found**, **partially found** or **still missing**, with sources.
4. Recompute all four confidence parts with the same rubric. Report the initial score and the new
   score.
5. If the new score is still under 75%, **report it as it is** and list the remaining gaps and what
   future event could resolve them. Never add points, round up, or change weights to reach 75%.
6. Low confidence alone neither flips nor hides a verdict. Keep the best-supported HOLD or SELL and
   make the uncertainty clear.

## 7. Output

One table for the whole review, **one row per losing position, HOLDs included**. If the same security
is in several accounts, use one row and give exact shares per account in the checklist.

| Ticker | Lynch | Buffett | Analysts | Morningstar | Insiders | Decision | Confidence % | References | Why |
|---|---|---|---|---|---|---|---|---|---|

- **Every lens cell** starts with that lens's verdict and follows it with a plain-English sentence
  giving the reason and the deciding fact. Never write a bare "Sell", "Hold" or "No moat". The same
  applies to unavailable data: say what was unavailable and why it matters.
- **Analysts**: one weighted verdict and its reasoning.
- **Morningstar**: moat plus fair value and undervalued / fairly valued / overvalued, dated.
- **Decision**: **HOLD** or **SELL**, with exact shares to sell when selling. A tax-only sale from an
  intact holding is written **HOLD — sell [N] shares for tax only**.
- **Confidence %**: total and the four-part breakdown; if under 75%, add "low confidence".
- **References**: every analyst article and other analysis read, one entry each, separated by
  `<br>`: author or firm, date, linked title, rating and price target, track record, and **full text**
  or **preview**. Keep the same row for each ticker in the main table; do not drop references.
- **Why**: 2–3 plain-English sentences: what the filings show, the strongest counterargument, and why
  the verdict follows. Name any new fact that changed a previous verdict.

Under the table, for every call still under 75%, list its remaining gaps. Then list tax considerations
in a separate section (realized gain or loss, short- or long-term, wash-sale implications). Taxes never
change the business verdict.

Educational analysis, not personalized investment advice.

## Worked example — Coca-Cola (KO), illustration as of December 29, 2026

This illustrates the two primary lenses only; a real report uses every column in section 7 and fresh data.

| Ticker | Lynch | Buffett | Decision | Why |
|---|---|---|---|---|
| KO | Mature branded consumer company; **INTACT**. Nine-month sales rose from [36,119](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) to [39,232](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) ($M). | Brand; **INTACT**. FY2025 ROIC ≈ 17.7%, from operating income [13,762](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) ($M); see [calculations](../investor-warren-buffett/references/06-calculations-and-example.md). | **HOLD** | Sales grew and inventory fell, so the business story remains intact. Free cash flow of [7,408](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) − [2,112](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) = 5,296 ($M) did not cover FY2025 dividends of [8,779](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) ($M), which is the main risk to monitor. Because revenue, earnings and returns on capital remained positive, that single cash-flow gap does not show a broken story. |

## Before finishing

Verify that every losing position has exactly one verdict, HOLD or SELL; every SELL cites filed
evidence of a broken story; every call under 75% went through separate due diligence; every reference
is listed; and every number has a link.

Before delivery, have a critic reopen every source and verify every number, link and confidence score.
For a tax-loss harvesting review, complete its full critic pass.
