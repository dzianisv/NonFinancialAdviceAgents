---
name: analyst-seekingalpha
description: Due diligence on Seeking Alpha for any ticker or asset (stock, ETF, crypto). Collect the latest analyst articles and news, read each one critically, weigh authors by their track record, and consolidate everything into a short report that leads with one weighted BUY / HOLD / SELL verdict. Use whenever a Seeking Alpha recap, analyst sentiment, a news check or SA ratings are needed. Supporting evidence only; it never decides a buy or sell alone. Keep this skill updated whenever access, URLs or page layout change.
---

# Seeking Alpha due diligence

Follow the steps in order and do not skip any. Every number and claim in the report gets a link.

## Step 0: inputs
- `TICKER`: the symbol Seeking Alpha uses. Stocks and ETFs use the plain ticker (`NKE`). Crypto uses the `-USD` form (`BTC-USD`, `ETH-USD`). If unsure, type the name in the site's search box and use the symbol it shows.
- `DECISION`: what the user is deciding, such as hold or sell, or buy or pass.

## Step 1: open a signed-in browser
1. Plain web fetches of seekingalpha.com return 403 or snippets, so use a real browser.
2. Open `https://seekingalpha.com/`. If the top right shows "Log in", click it, then "Sign in with Google", and pick a Google account already listed in the browser. (`/login` returns 404.)
3. If Google asks for a passkey, password, 2FA or phone approval, stop and ask the user to do that step. They can choose "Try another way" to use a password or phone. A remote browser cannot use a passkey.
4. Never click Subscribe, Start trial or anything that asks for payment. Close popups with the X.

## Step 2: collect the analyst articles
1. Open `https://seekingalpha.com/symbol/<TICKER>/analysis`.
2. Take the newest articles about this ticker from the last 90 days: at least 5, at most 10. Skip podcasts, "Wall Street Breakfast" and articles mainly about other tickers.
3. If fewer than 3 rated articles qualify, write `SA verdict: TOO THIN, not counted (N articles)` and set the score to n/a in Step 5. Still list what you found below that line.
4. For each article, record one row:
   - date
   - title
   - URL
   - author
   - stance: the rating label on the article (Strong Buy, Buy, Hold, Sell or Strong Sell). If there is no label, take it from the title or summary, such as "avoid" for bearish or "upgrade" for bullish, and add "(from title)". If it is still unclear, write "unclear".
   - price at publication, if shown
   - the author's disclosure, if shown, such as "long" or "no position"
   - whether the article is readable or paywalled
5. Open each author's profile once and record:
   - followers
   - any star or accuracy rating for the author's own stock calls
   - TipRanks or "Top Analyst" claims, marked "claim in bio" when they appear only in the bio text
   - any Investing Group service rating, marked "service rating"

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

## Step 4: read each article the right way
For the 2 most bullish and the 2 most bearish articles, open them and read the summary bullets plus all visible text. Free accounts show only the summary and the first lines; say so. Then answer these five questions in one line each:
1. **Thesis.** What is the one main argument?
2. **Facts versus opinion.** Which claims are checkable numbers (revenue, margin, debt, share count), and which are opinion (multiple, "cheap", target price)?
3. **Check the key number.** Compare the article's most important number with the company's latest filing or earnings release on SEC EDGAR, or the protocol's official data for crypto. Mark it "confirmed", "wrong" or "outdated", with a link to the source.
4. **Staleness.** Was it written before the latest earnings report or a big news item from Step 3? If so, mark it "stale". Stale articles count half (see Step 5).
5. **Bias.** Does the author disclose a position? Is the piece just a price-target or momentum call with no business evidence? If so, mark it "thin".

## Step 5: weigh and score
1. **Author weight.**
   - Use the author's own star or accuracy rating if the profile shows one: 4.5 stars gives weight 4.5.
   - Otherwise the weight is 1.
   - Never use Investing Group service ratings, bio claims or follower counts as the weight. Only mention them.
   - Never invent a rating.
2. **Adjustments.** Multiply the weight by 0.5 if the article is "stale", by 0.5 if it is "thin", and by 0.5 if its key number came back "wrong".
3. **Stance value.** Strong Buy +2, Buy +1, Hold 0, Sell −1, Strong Sell −2. "Unclear" is left out.
4. **Score** = Σ(weight × stance value) ÷ (2 × Σ weight). It runs from −1, all Strong Sell, to +1, all Strong Buy. Show the arithmetic.
5. **Verdict.** Round the score to two decimals. N = number of rated articles included in the score ("unclear" articles do not count).
   - Fewer than 3 rated articles: **TOO THIN, not counted**. Do not use it in the final decision.
   - Otherwise score ≥ +0.30 → **BUY** (exactly +0.30 is BUY).
   - Otherwise score ≤ −0.30 → **SELL** (exactly −0.30 is SELL).
   - Otherwise → **HOLD**.
6. **Site ratings.** Open `https://seekingalpha.com/symbol/<TICKER>/ratings/quant-ratings` (`/ratings/quant` returns 404). Record the SA Analysts, Wall Street and Quant ratings. If they are locked on a free account, write "locked". If only 6-months-ago values show, write them with "(6 months ago)". These are context only and are not part of the score.

## Step 6: consolidate into a short report, at most 12 lines per ticker
The reader wants ONE weighted decision, not a list of bulls and bears. The output MUST lead with the verdict line, then one sentence on what tipped the weight. This applies to standalone reports and to every table cell or one-pager row.

```
SA verdict: BUY / HOLD / SELL (score ±0.xx, N articles)
What tipped it: <one sentence naming the highest-weighted authors and their stance, with links>.
Optional detail:
News that matters (30d): <1–4 bullets with date + link, or "nothing material">
Bull case: <1–2 sentences> [link] — key number <confirmed/wrong/outdated>
Bear case: <1–2 sentences> [link] — key number <confirmed/wrong/outdated>
SA ratings: SA Analysts <..> · Wall Street <..> · Quant <..>
Caveats: <paywalled count, unrated count, stale/thin count>
```

- Write exactly one verdict and one signed score, for example: `SA verdict: SELL (score −0.42, 6 articles)`.
- Fewer than 3 rated articles: first line is `SA verdict: TOO THIN, not counted (N articles)`. In the second sentence, name the authors found and their stance, or say no rated articles were found.
- The second sentence names the authors with the highest adjusted weights (Step 5) and their stance. If many lower-weighted authors together decided the result, say that in the same sentence. For HOLD, say which top authors offset each other.
- Bull and bear lines are optional detail below the verdict. Never make them the headline, and never start a report, table cell or one-pager row with them.

## Step 7: how it feeds the decision
- This report is supporting evidence only. It never flips a HOLD to SELL, or SELL to HOLD, without filing evidence.
- When the SA verdict disagrees with the final verdict (for example SA SELL vs final HOLD, or SA BUY vs final HOLD or SELL), state the disagreement explicitly and say why the filings override it. Format: `Disagrees: SA says <BUY/HOLD/SELL>, final verdict is <final>; filings show <specific facts with links>. Seeking Alpha is supporting evidence only.`
- Before overriding SA, check the opposing side's strongest argument against the filings. If that argument holds up, redo the filing analysis. A TOO THIN result is not counted and is not a disagreement.
- Price drops, price targets and "cheap"/"expensive" calls alone are never reasons to act.

## Maintenance
When a run hits a new URL, a layout change, a login change or a paywall change, update this skill in the same session and push. Keep it generic, with no personal data.
