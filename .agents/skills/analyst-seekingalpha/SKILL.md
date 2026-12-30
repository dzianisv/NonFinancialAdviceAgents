---
name: analyst-seekingalpha
description: Due diligence on Seeking Alpha for any ticker or asset (stock, ETF, crypto). Collect the latest analyst articles and news, read each one critically, weigh authors by their track record, and consolidate everything into a short report that leads with one weighted BUY / HOLD / SELL verdict. Use whenever a Seeking Alpha recap, analyst sentiment, a news check or SA ratings are needed. Supporting evidence only; it never decides a buy or sell alone. Keep this skill updated whenever access, URLs or page layout change.
---

# Seeking Alpha due diligence

Follow the steps in order and do not skip any. Every number and claim in the report gets a link.

## Step 0: inputs
- `TICKER`: the symbol Seeking Alpha uses. Stocks and ETFs use the plain ticker (`NKE`). Crypto uses the `-USD` form (`BTC-USD`, `ETH-USD`). If unsure, type the name in the site's search box and use the symbol it shows.
- `DECISION`: what the user is deciding, such as hold or sell, or buy or pass.

## Step 1: open the available sources
1. The public RSS feed `https://seekingalpha.com/api/sa/combined/<TICKER>.xml` works without signing in and lists recent articles with date, title and author, but no article text.
2. For full text, use a signed-in browser when one is available. Open `https://seekingalpha.com/`. If the top right shows "Log in", click it, then "Sign in with Google", and pick a Google account already listed in the browser. (`/login` returns 404.)
3. If Google asks for a passkey, password, 2FA or phone approval, stop and ask the user to do that step. They can choose "Try another way" to use a password or phone. A remote browser cannot use a passkey.
4. Never click Subscribe, Start trial or anything that asks for payment. Close popups with the X. Do not bypass paywalls.
5. Plain web fetches of Seeking Alpha articles usually return 403 or time out. If the full article is unavailable, use web fetch and search the exact article title for the public summary and excerpts.

## Step 2: collect the analyst articles
1. Read the RSS feed and, if available, `https://seekingalpha.com/symbol/<TICKER>/analysis`. The RSS feed holds a limited number of items, so supplement it with web search when needed.
2. Take the newest analysis articles about this ticker from the last 90 days, newest first: up to about 6. Skip podcasts, "Wall Street Breakfast", transcripts, presentations and articles mainly about other tickers. A multi-stock article counts only if it makes a specific argument about this ticker; say so.
3. If fewer than 3 rated articles qualify, write `SA verdict: TOO THIN, not counted (N articles)` and set the cross-check score to n/a. Still read what exists and list it below that line.
4. For each article, record one row: date, title, URL, author, the author's rating, price at publication if shown, and disclosure if shown.

## Step 3: collect the news
1. Open `https://seekingalpha.com/symbol/<TICKER>/news`.
2. List items from the last 30 days: date, headline, URL, and one line on what happened.
3. Keep only items that touch the business story:
   - earnings, guidance or a dividend change
   - management change
   - M&A, buybacks or an equity raise
   - regulation or lawsuits
   - insider or major-holder trades
   - for crypto, protocol, custody or exchange events
4. News is fact. It gets no stance and no weight.

## Step 4: read and understand every selected article (mandatory)
1. Read every selected article, newest first. Read the full text where you can. Never decide from titles, rating counts or a list of headlines.
2. Mark each article **full**, **partial** (summary or excerpts only) or **unreadable**, and state which articles were only partly readable in the report. Do not treat an unreadable article as evidence.
3. For each article, write one line in a working table:
   - **Author's rating:** Strong Buy, Buy, Hold, Sell or Strong Sell. If no formal rating is visible but the argument is clear, write the inferred stance and mark it "(inferred)". If unclear, write "unclear" and leave it out.
   - **Core argument:** one line stating why the author takes that position.
   - **Evidence:** current filings or current business numbers; **stale** (written before the latest earnings or based on superseded data); or **thin** (mainly price action, sentiment or a price target without business evidence).
4. Check the key number of the highest-weighted articles against the company's latest filing or earnings release on SEC EDGAR, or the protocol's official data for crypto. Mark it confirmed, wrong, outdated or not checked, with a link. Note disclosures of a position.

## Step 5: weigh authors by their track record (mandatory)
1. For every author, open the public TipRanks profile `https://www.tipranks.com/experts/bloggers/<name>` (lowercase name with hyphens). Record success rate, number of tracked ratings, average return and blogger rank. Confirm the profile belongs to the same author.
2. Check `https://www.tipranks.com/stocks/<ticker>/bloggers` for TipRanks stars. Most names there are hidden without a subscription; never assign a hidden rating to an author. Stars are often missing from public profiles, but success rate and rank are usually shown. Use live profiles rather than search snippets, which can be old.
3. Record Seeking Alpha author rank and followers if visible. Followers and popularity are context only; they do not increase weight. A publicly displayed SA accuracy rank may be used when TipRanks has no record, with the source stated.
4. Assign the base weight from the TipRanks record:
   - **0.5 — weak:** success rate below 50% with average return below +2%, or a negative average return.
   - **3 — strong:** at least 20 tracked ratings, average return at least +5%, and either success rate at least 58% or blogger rank in the top 1,000 with success rate at least 55%.
   - **1.5 — moderate:** any other known record with at least 20 tracked ratings.
   - **1 — small sample:** fewer than 20 tracked ratings and not weak. Say the sample is small.
   - **1 — unknown:** no reliable current record. Write "unknown rating, weight 1".
   - If a visible star rating conflicts sharply with this weight, note the conflict and explain which evidence you relied on.
5. Record each author's weight and a linked source. Never invent a rating. Never use Investing Group service ratings or bio claims as the weight.
6. **Adjust:** stale or thin articles get **half weight**. Halve again if a key number is wrong. A partly readable article is not automatically thin.
7. Count each author once, using their latest article with a discernible stance.

## Step 5b: make one weighted decision
1. Start with the highest-weighted recent authors. Compare their actual arguments: which ones use current business evidence, which arguments answer or undermine the others, and how consistent the authors are.
2. Choose exactly one verdict:
   - **BUY:** the best-supported, highest-weighted arguments favor buying.
   - **SELL:** the best-supported, highest-weighted arguments favor selling.
   - **HOLD:** the highest-weighted authors say hold, or credible arguments of similar weight cancel each other.
   - Fewer than 3 rated articles → **TOO THIN, not counted**.
3. **Cross-check only:** Strong Buy +2, Buy +1, Hold 0, Sell −1, Strong Sell −2. Score = Σ(weight × stance value) ÷ (2 × Σ weight), from −1 to +1. As a rough guide, ≥ +0.30 suggests BUY, ≤ −0.30 suggests SELL, and between suggests HOLD. The formula never decides the verdict by itself. If the written verdict differs from this guide, say why in one clause.
4. If every read article was partial or most authors have unknown ratings, say that confidence is lower.

## Step 5c: site ratings
If available, open `https://seekingalpha.com/symbol/<TICKER>/ratings/quant-ratings` (`/ratings/quant` returns 404). Record the SA Analysts, Wall Street and Quant ratings. If they are locked, write "locked". If only older values show, give their date. These are context only.

## Step 6: consolidate into a short report, at most 12 lines per ticker
The reader wants ONE weighted decision, not a list of bulls and bears. The output MUST lead with the verdict line, then 1–2 plain sentences explaining why the weighting lands there. This applies to standalone reports and to every table cell or one-pager row.

```
SA verdict: BUY / HOLD / SELL (N articles)
<1–2 sentences naming the highest-rated authors, their track record and stance, their main argument, and what offset them, with links.>
Optional detail:
<working table or cross-check score>
News that matters (30d): <1–4 bullets with date + link, or "nothing material">
Bull case: <1–2 sentences> [link]
Bear case: <1–2 sentences> [link]
SA ratings: SA Analysts <..> · Wall Street <..> · Quant <..>
Readability: <full count; list partial and unreadable articles>
```

- Write exactly one verdict, for example: `SA verdict: SELL (5 articles)`. The cross-check score may appear below as optional detail.
- Fewer than 3 rated articles: first line is `SA verdict: TOO THIN, not counted (N articles)`. Then name any authors found and their stance, or say no recent rated articles were found.
- Bull and bear lines are optional detail below the verdict. Never make them the headline, and never start a report, table cell or one-pager row with them.

## Step 7: how it feeds the decision
- This report is supporting evidence only. It never flips a HOLD to SELL, or SELL to HOLD, without filing evidence.
- When the SA verdict disagrees with the final verdict (for example SA SELL vs final HOLD, or SA BUY vs final HOLD or SELL), state the disagreement explicitly and say why the filings override it. Format: `Disagrees: SA says <BUY/HOLD/SELL>, final verdict is <final>; filings show <specific facts with links>. Seeking Alpha is supporting evidence only.`
- Before overriding SA, check the opposing side's strongest argument against the filings. If that argument holds up, redo the filing analysis. A TOO THIN result is not counted and is not a disagreement.
- Price drops, price targets and "cheap"/"expensive" calls alone are never reasons to act.

## Maintenance
When a run hits a new URL, a layout change, a login change or a paywall change, update this skill in the same session and push. Keep it generic, with no personal data.
