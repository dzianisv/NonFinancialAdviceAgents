---
name: analyst-morningstar
description: "Step-by-step guide to get Morningstar's view on a stock or ETF for free: Fair Value Estimate, star rating, Economic Moat, Uncertainty, Capital Allocation and the date. Step 0 checks whether a brokerage that includes Morningstar research (Interactive Brokers, then Charles Schwab) is already signed in and reads the full report PDF there; otherwise it uses free public routes in order: public Morningstar articles with the 'Key Morningstar Metrics' box, Yahoo Finance Morningstar report headlines, Morningstar company-report headlines. Never trusts scrambled numbers on morningstar.com quote pages, applies a freshness rule, reports 'no analyst coverage' for Quant-only stocks, and uses paid sources only if the user already has them. Gives a valuation verdict (Undervalued / Fairly valued / Overvalued) and an OUTDATED flag. Supporting evidence only; never decides a sell alone. Use when asked for the Morningstar moat, fair value, star rating, or whether Morningstar sees a stock as undervalued or overvalued."
---

# Analyst Morningstar (free routes first)

> **Several tickers:** when doing company-level analysis of several tickers, follow [Execution: one isolated worker per ticker](../stocks-hold-or-sell/SKILL.md#execution-one-isolated-worker-per-ticker). A worker already assigned to one ticker does its own work and does not start another worker.

Morningstar's moat rating and fair value are an outside check on our own Lynch / Buffett read. They are **supporting evidence**: a Morningstar view never decides a buy or a sell by itself.

Rules for every run:
- Never pay, subscribe, or start a free trial. Never sign in to a new account to get Morningstar data.
- Never estimate, compute or decode a Morningstar figure that was not shown in plain text.
- Every number carries its source link and its date. A field you could not see is written `not shown`, `paywalled` or `not available`, never guessed.
- Keep a note of which route gave each value.

## Step 1: fields to capture (per ticker)

| Field | Values | Notes |
|---|---|---|
| Economic Moat | Wide / Narrow / None | ETFs have no moat rating |
| Moat Trend | Positive / Stable / Negative | Only if shown |
| Fair Value Estimate (FV) | $ per share | Record the date of the note that set it |
| Star rating | 1–5 stars | Changes daily with the price; record the date |
| Uncertainty | Low / Medium / High / Very High / Extreme | Widens the star bands |
| Capital Allocation | Exemplary / Standard / Poor | Only if shown |
| Price / Fair Value (P/FV) | current price ÷ FV, 2 decimals | Only from a current FV and a live price; link both |
| Date | date of the newest Morningstar note / article used | Needed for freshness and staleness |
| Bull / bear or moat reasoning | 1–2 sentences | Quote or closely paraphrase, with link |
| Source URL | link | The exact page each value came from |
| ETF only: Medalist rating | Gold / Silver / Bronze / Neutral / Negative | Plus its as-of date |

## Step 2: get the data, in this order

### Step 0: a brokerage that includes Morningstar research, if already signed in
Check whether the browser is **already signed in** to a brokerage account that includes Morningstar research. Check in this order:
1. **Interactive Brokers** (Client Portal → Research): Morningstar equity reports. IBKR lists "Morningstar Equity, ETF, and Credit Research Reports" with the Morningstar Rating, buy/sell prices, Economic Moat and risk analysis ([IBKR Morningstar page](https://www.interactivebrokers.com/en/trading/providers/morningstar.php)). On IBKR's pricing page the retail report package is paid, and "Morningstar Advisor Equity Research Package" and "Morningstar Analyst Insights" are listed as free ([IBKR research pricing](https://www.interactivebrokers.com/en/pricing/research-news-services.php)). Not verified: whether the free packages include the full per-stock report.
2. **Charles Schwab** (Research → the stock's profile → Ratings & Reports → Morningstar report PDF). A third-party guide says clients get the star rating, economic moat and equity report PDF at no cost ([brokerage-review.com](https://www.brokerage-review.com/article/ms/morningstar-at-charles-schwab.aspx)); Schwab's own [equity research reports page](https://www.schwab.com/learn/story/getting-started-with-equity-research-reports) mentions third-party research but does not name Morningstar.

If signed in and the report is available: open or download the **full Morningstar report PDF**, read fair value, stars, moat, uncertainty, capital allocation and the report date, and **save the PDF** in the run folder. If not signed in, or the report is not available, do not log in or subscribe; go to Step 2.1.
(The exact click path inside each brokerage is still being checked; follow it once it is added here.)

### Step 2.1: public Morningstar articles with the "Key Morningstar Metrics" box (free)
WebSearch: `Morningstar <Company> fair value estimate "Key Morningstar Metrics"`. Also try adding the year or the word "earnings".
Open the results on `morningstar.com/stocks/...` and `global.morningstar.com/...`. Many articles show a "Key Morningstar Metrics" box in plain text: Fair Value Estimate, Morningstar Rating (stars), Economic Moat Rating, Uncertainty Rating. The article text often repeats the FV change ("we cut our fair value estimate to $X from $Y") and sometimes the Capital Allocation rating.
Checked Dec 30, 2026:
- [American Airlines, Oct 23, 2026](https://www.morningstar.com/stocks/american-airlines-earnings-lowering-fair-value-estimate-2026-losses): FV $6.10, 1 star, moat None, uncertainty Very High.
- [Hims & Hers, Mar 9, 2026](https://www.morningstar.com/stocks/hims-hers-repartnering-with-novo-removes-legal-overhang-reshapes-weight-loss-segment): FV $23.00, 3 stars, moat None, uncertainty Very High.
- [Nike, Oct 19, 2026](https://www.morningstar.com/stocks/nike-stock-we-slash-fair-value-estimate-by-44-competition-intensifies): FV $52.50, 4 stars, moat Narrow, uncertainty High; Capital Allocation cut to Standard.
- [Coinbase, Sep 15, 2026](https://www.morningstar.com/stocks/coinbase-increasing-our-fair-value-estimate-higher-cryptocurrency-prices): FV $168, 3 stars, moat None. **Later notes cut it** (see Step 3), so an article's number is not current until Step 3 is done.

Record the article date. Then always do Step 3 (freshness).

### Step 2.2: Yahoo Finance Morningstar report headlines (free)
WebSearch: `Morningstar <Company> fair value`. Look for Yahoo Finance research report pages, `https://finance.yahoo.com/research/reports/MS_<id>_AnalystReport_<timestamp>/`. The **headline** often states the FV change ("Increasing Our Fair Value Estimate to $168 From $150") and the date; the numbers in the body are paywalled. Read the headline from the search result or the page title. A plain fetch of one such page on Dec 30, 2026 returned only a generic "Research Reports & Trade Ideas" title, so if no headline is visible, skip this route. Use only what the headline says.

### Step 2.3: Morningstar company-report and analyst-note headlines (free)
Open `https://www.morningstar.com/stocks/<exchange>/<ticker>/analysis` (exchange codes seen: `xnys`, `xnas`; if one 404s try the other). It lists the latest Company Report and "Stock Analyst Note" titles with dates, linking to `morningstar.com/company-reports/<id>-...`. The body is hidden without a subscription, but the **headline and date are public** and often say "Shares Undervalued", "Shares Overvalued", "Shares Attractive", or "Cutting/Reducing Our Fair Value Estimate ... to $X".
Checked Dec 30, 2026: [General Mills, Dec 17, 2026: "Shares Undervalued"](https://www.morningstar.com/stocks/xnys/gis/analysis); [Delta Air Lines, Oct 12, 2026: "Shares Remain Overvalued"](https://www.morningstar.com/company-reports/1502335-delta-air-lines-earnings-higher-airfares-on-flat-capacity-boost-revenue-shares-remain-overvalued); [Coinbase, Nov 19, 2026: "Cutting Our Fair Value Estimate 14% to $145"](https://www.morningstar.com/stocks/xnas/coin/analysis).
A headline verdict ("Undervalued" / "Overvalued") may be reported as Morningstar's stated view, labelled "from headline".

### Step 2.4: do NOT use numbers scraped from quote pages
Do not trust numbers scraped from `morningstar.com/stocks/<exchange>/<ticker>/quote`. Locked fields render as scrambled `LOCK|` text, and scraped fair-value / premium figures have been inconsistent. Never decode `LOCK|` text and never report a quote-page FV, star, moat or premium figure.
The quote page **is** usable for two plain-text facts only: whether the stock is **Quant-only** (it shows "About Quantitative Ratings ... not formally covered by a Morningstar analyst"), and the date of the latest note.

### Step 2.5: paid or account fallbacks, only if the user already has them
Interactive Brokers research (Morningstar reports), Charles Schwab, or a Morningstar Investor subscription, only if the user already has access. Never subscribe, pay, or start a trial. Fidelity shows Morningstar analyst ratings and PDF reports for **ETFs / ETPs** ([Fidelity ETP Analyst Opinions](https://www.fidelity.com/help/research/etf/analystOpinions.shtml)); it is not verified that Fidelity offers Morningstar reports for individual stocks.

### Step 2.6: otherwise
Write `not available` for each missing field. Never substitute our own fair value for Morningstar's.

## Step 3: freshness (always)
1. Find the **newest** Morningstar note or report for the ticker (Step 2.3 list) and compare its date with the date of the FV you found.
2. If the newest note is newer than your FV and says the FV was **cut** or **raised** without giving the new number, report: `FV below $X as of <newest note date>, new figure paywalled` (cut) or `FV above $X ...` (raised). Never present the old number as current.
3. If the newest note says it **maintains** the FV, the old number stands, dated with that note.
4. If the newest note gives the new number in its headline, use that number.
Example checked Dec 30, 2026: Coinbase FV $168 (Sep 15, 2026 article); Nov 19, 2026 note "Cutting Our Fair Value Estimate 14% to $145"; Dec 7, 2026 report "Reducing Our Fair Value Estimate on Extended Cryptocurrency Correction" with no number. Correct output: `FV below $145 as of Dec 7, 2026, new figure paywalled`.

## Step 4: no analyst coverage
If the quote page says the stock has Morningstar **Quantitative Ratings** only (not covered by an analyst), or no analyst article or note exists, report **"no analyst rating"**. Never use a quantitative fair value, moat or rating as Morningstar's analyst view. Checked Dec 30, 2026: CRCL and COUR quote pages carry the Quantitative Ratings notice.

## Step 5: valuation verdict
Compute P/FV = current price ÷ current FV (link both). If the FV is only known as "below/above $X", compute P/FV only if the bound already settles the verdict; otherwise write `not available`.

| P/FV | Stars | Verdict |
|---|---|---|
| < 0.80 | 4–5 stars | **Undervalued** |
| 0.80–1.05 | 3 stars | **Fairly valued** |
| > 1.05 | 1–2 stars | **Overvalued** |

- These bands mirror Morningstar's star bands for **low-uncertainty** stocks: 5 stars at a 20%+ discount (P/FV ≤ 0.80), 3 stars around fair value (0.95–1.05), 2 stars at a 5–25% premium ([How to determine whether a stock is cheap, expensive, or fairly valued](https://www.morningstar.com/stocks/how-determine-whether-stock-is-cheap-expensive-or-fairly-valued)).
- **The Uncertainty rating widens the bands.** Morningstar's "consider buying" price is 95% / 90% / 85% / 80% / 50% of FV and its "consider selling" price is 105% / 110% / 115% / 125% / 200% of FV for Low / Medium / High / Very High / Extreme uncertainty ([How to measure a stock's uncertainty](https://www.morningstar.com/stocks/how-measure-stocks-uncertainty)).
- If the star rating is known and disagrees with the P/FV band, **report Morningstar's stars** and say the band differs because of uncertainty.
- If a newer headline states "Shares Undervalued/Overvalued", that is Morningstar's own verdict; report it with its date.

## Step 6: staleness
Mark **OUTDATED** if the newest Morningstar note / FV date is **before the company's latest earnings report**, or **older than 6 months**. Find the latest earnings date from the company's SEC filing or press release, linked. An OUTDATED view is still shown, with the flag, and weighs less.

## Step 7: output

| Ticker | Moat | Fair value | Stars | Uncertainty | Price/FV | Date | Source link |
|---|---|---|---|---|---|---|---|
| <TICKER> | Wide/Narrow/None/not shown | $<..> / below $X, new figure paywalled / no analyst rating | <n>★/not shown | <..>/not shown | <..> · <Undervalued/Fairly valued/Overvalued> | <date> [OUTDATED] | [link] |

Add Capital Allocation when shown. For an ETF, give the Medalist rating and its date instead of moat and FV.

## Step 8: role in the decision
- Supporting evidence only. It never decides a sell, and a "None" moat or an "Overvalued" verdict alone is not a broken story.
- If Morningstar disagrees with the filing-based verdict, list the disagreement, check Morningstar's stated reason against the filings, and say in one line whether it holds up.

## Maintenance
When a run finds a new URL, layout, lock or access change, update this skill in the same session and push. Keep it generic: no personal data.
