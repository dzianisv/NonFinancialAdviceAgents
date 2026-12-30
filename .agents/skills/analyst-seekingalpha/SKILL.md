---
name: analyst-seekingalpha
description: Read Seeking Alpha for a stock and produce an author-rating-weighted analyst recap (bullish vs bearish) as supporting evidence for a hold/sell or buy decision. Use whenever a Seeking Alpha recap, SA analyst sentiment, or SA ratings are needed. Keep this skill updated whenever access or page layout changes.
---

# Seeking Alpha recap

Supporting evidence only. It never turns HOLD into SELL (or back) without filing evidence.

## 1. Access (browser, signed in)
- Plain HTTP fetches/WebFetch of seekingalpha.com return 403 or snippets only. Use a real browser session.
- If signed out: open https://seekingalpha.com/ (the /login URL returns 404), click "Log in" -> "Sign in with Google", and pick a Google account already logged in to the browser.
- If Google asks for a passkey, password, 2FA or device approval, hand that step to the user ("Try another way" lets them use password/phone; passkeys can't be used on a remote browser).
- Never subscribe, start a trial or enter payment details. Close upsell / model-portfolio popups.
- Free accounts: stock analysis articles are paywalled and show only the summary bullets and the opening lines; use those and mark the recap "summary-based". Free news and podcast transcripts are readable.
- Many articles show no rating label. Take the stance from the title or summary, such as "Strong Sell" or "avoid", and mark it "(from title)". Leave out news, podcasts and articles on other tickers.
- Author profiles usually show followers and a bio but no TipRanks star rating for the author. Stars shown for an author's paid Investing Group rate that service, not the author's stock calls, so don't use them as the weight. Treat TipRanks rankings that appear only in a bio as unverified. In practice most authors end up with weight 1.
- If fewer than 3 articles fall in the 90-day window, say the coverage is too thin to score and report the score as n/a.

## 2. What to collect (per ticker)
Open `https://seekingalpha.com/symbol/<TICKER>/analysis`. Take the most recent articles, at least 5 and up to 10, from about the last 90 days.

For each article:
- date
- title
- article URL
- author
- author stance on the stock (Strong Buy / Buy / Hold / Sell / Strong Sell)
- author track record shown, such as a TipRanks-style star rating, "Top Analyst" badge, ranking or followers
- readable or paywalled
- if readable, the core argument in 1–2 sentences

Also record the SA Analysts rating, Wall Street rating and Quant rating from `https://seekingalpha.com/symbol/<TICKER>/ratings/quant-ratings` (`/ratings/quant` returns 404). On a free account the current ratings are locked; the 6-months-ago values are sometimes visible, so label them as old.

## 3. Weighting
- Weight = the author's star rating when shown (e.g. 4.5 stars -> 4.5). Never invent a rating.
- Unrated authors get weight 1 and are listed separately as "unrated".
- Bullish = Buy or Strong Buy. Bearish = Sell or Strong Sell. Hold = neutral, which counts in the total weight only.
- Score = (weighted bullish − weighted bearish) ÷ total weight, ranging from −1 to +1.
- Show the arithmetic.

## 4. Output (per ticker)
- One line: Score, the count of bullish / neutral / bearish articles, and the SA Analysts / Wall Street / Quant ratings.
- The 2–3 strongest bull and bear arguments, each with an article link.
- Caveats: paywalled count, unrated count, and any stale articles.

Every number has a source link next to it.

## 5. Maintenance
When access, URLs or page layout change, or a run hits a new blocker, update this skill in the same session. Keep it generic, with no personal data.
