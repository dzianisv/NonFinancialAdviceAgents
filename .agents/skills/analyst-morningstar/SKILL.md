---
name: analyst-morningstar
description: "Get Morningstar's view on a stock or ETF step by step: Economic Moat (Wide/Narrow/None) and moat trend, star rating, Fair Value Estimate, Price/Fair Value, Uncertainty, Capital Allocation, analyst-note date, bull/bear reasoning, and the Medalist rating for ETFs. Gives a valuation verdict (Undervalued / Fairly valued / Overvalued) that mirrors Morningstar's star bands, flags OUTDATED views, and follows an access ladder from the public morningstar.com pages to brokerage research portals to public Morningstar articles. Supporting evidence only; never decides a sell alone. Use when asked for the Morningstar moat, fair value, star rating, or whether Morningstar sees a stock as undervalued or overvalued."
---

# Analyst Morningstar

Morningstar's moat rating and fair value are an outside check on our own Lynch / Buffett read. They are **supporting evidence**: a Morningstar view never decides a buy or a sell by itself.

Rules for every run: never pay, subscribe, or start a free trial without the user's explicit go. Never estimate or compute a Morningstar figure that was not shown. Every number carries its source link and date. A field you could not see is written `locked` or `not available`, never guessed.

## Step 1: fields to capture (per ticker)

| Field | Values | Notes |
|---|---|---|
| Economic Moat | Wide / Narrow / None | ETFs have no moat rating |
| Moat Trend | Positive / Stable / Negative | Only if shown |
| Star rating | 1–5 stars | Recalculated daily from price vs fair value |
| Fair Value Estimate (FV) | $ per share | Record its "as of" date |
| Price / Fair Value (P/FV) | price ÷ FV, 2 decimals | Compute only from a shown price and a shown FV; show both inputs |
| Uncertainty | Low / Medium / High / Very High / Extreme | Widens the star bands |
| Capital Allocation | Exemplary / Standard / Poor | Only if shown |
| Analyst note / FV date | date | Needed for the staleness check |
| Bull / bear or moat reasoning | 1–2 sentences | Quote or closely paraphrase, with link |
| Source URL | link | The exact page each value came from |
| ETF only: Medalist rating | Gold / Silver / Bronze / Neutral / Negative | Plus its as-of date |

## Step 2: access ladder (in order; stop at the first step that gives the fields)

**(a) morningstar.com, public, no login.** Open in a browser or fetch with curl and a browser User-Agent:
- Stock: `https://www.morningstar.com/stocks/<exchange>/<ticker>/quote` (exchange codes seen: `xnys`, `xnas`; if one 404s, try the other).
- Analysis tab: `https://www.morningstar.com/stocks/<exchange>/<ticker>/analysis` lists the latest Company Report and "Stock Analyst Note" titles with dates.
- ETF: `https://www.morningstar.com/etfs/<exchange>/<ticker>/quote` (e.g. `arcx`).

What is visible without a subscription (checked Dec 30, 2026 on NKE): the price and its date, the **Fair Value "as of" date**, the latest Company Report title, author, date and summary paragraph (it often states the moat in words, e.g. "our narrow moat rating"), the Bulls Say / Bears Say text, and whether the stock trades at a "premium" or "discount" (the word shows, the percentage is locked). **Locked without a subscription:** star rating, Fair Value amount, Uncertainty, 1-Star / 5-Star price, Economic Moat field, Capital Allocation; ETF Medalist rating shows "Unlock" and only its date. Locked values sit in the HTML as scrambled `LOCK|` placeholders: never try to decode them, write `locked`. Record every visible field and its date, then go to (b) for the locked ones.

**(b) The user's brokerage research portal, if they have one.** Only use an account the user already has; never subscribe.
- **Interactive Brokers:** lists "Morningstar Equity, ETF, and Credit Research Reports" with the Morningstar Rating, buy/sell prices, Economic Moat and risk analysis ([IBKR Morningstar page](https://www.interactivebrokers.com/en/trading/providers/morningstar.php)). On IBKR's research pricing page the retail report package is a **paid** subscription (USD 15.00/month, free trial offered), while "Morningstar Advisor Equity Research Package" and "Morningstar Analyst Insights" are listed as free ([IBKR research pricing](https://www.interactivebrokers.com/en/pricing/research-news-services.php)). Do not start the trial without the user's go. Not verified: whether the free packages include the full per-stock report.
- **Charles Schwab:** clients get Morningstar star rating, economic moat and the equity report PDF on the stock's profile under "Ratings & Reports", at no cost. Source is a third-party guide ([brokerage-review.com](https://www.brokerage-review.com/article/ms/morningstar-at-charles-schwab.aspx)); Schwab's own [equity research reports page](https://www.schwab.com/learn/story/getting-started-with-equity-research-reports) says clients see third-party research under Research > Research Tools but does not name Morningstar. Needs a signed-in Schwab session.
- **Fidelity:** shows Morningstar analyst ratings and PDF reports for **ETFs / ETPs** ([Fidelity ETP Analyst Opinions](https://www.fidelity.com/help/research/etf/analystOpinions.shtml)). Not verified that Fidelity offers Morningstar reports for individual stocks; do not assume it does.

**(c) Public Morningstar articles that quote the metrics.** Search `site:morningstar.com <company> "Key Morningstar Metrics"` or open the ticker's articles from the quote page. Morningstar articles often carry a "Key Morningstar Metrics" box with Fair Value Estimate, star rating, Economic Moat and Uncertainty (checked Dec 30, 2026: the Oct 19, 2026 Nike article showed all four). Record the article date; an article can be older than the latest analyst note.

**(d) Otherwise** write `not available` for each missing field. Never estimate a Morningstar figure, and never substitute our own fair value for Morningstar's.

## Step 3: valuation verdict

Compute P/FV = price ÷ FV (same date's price; link both).

| P/FV | Stars | Verdict |
|---|---|---|
| < 0.80 | 4–5 stars | **Undervalued** |
| 0.80–1.05 | 3 stars | **Fairly valued** |
| > 1.05 | 1–2 stars | **Overvalued** |

- These bands mirror Morningstar's star bands for **low-uncertainty** stocks: 5 stars at a 20%+ discount (P/FV ≤ 0.80), 3 stars around fair value (0.95–1.05), 2 stars at a 5–25% premium ([How to determine whether a stock is cheap, expensive, or fairly valued](https://www.morningstar.com/stocks/how-determine-whether-stock-is-cheap-expensive-or-fairly-valued)).
- **The Uncertainty rating widens the bands.** Morningstar's "consider buying" price is 95% / 90% / 85% / 80% / 50% of FV and its "consider selling" price is 105% / 110% / 115% / 125% / 200% of FV for Low / Medium / High / Very High / Extreme uncertainty ([How to measure a stock's uncertainty](https://www.morningstar.com/stocks/how-measure-stocks-uncertainty)). So a 4-star low-uncertainty stock can sit at P/FV 0.80–0.95.
- If the star rating is visible and disagrees with the P/FV band, **report Morningstar's stars** and say the band differs because of uncertainty.
- If FV is locked but the star rating is visible, use the stars. If only the "premium"/"discount" word is visible, report that word and write the verdict as `not available (FV locked)`.

## Step 4: staleness

Mark **OUTDATED** if the fair-value / analyst-note date is **before the company's latest earnings report**, or **older than 6 months**. Find the latest earnings date from the company's SEC filing or press release, linked. An OUTDATED view is still shown, with the flag, and weighs less.

## Step 5: output, one line per ticker

```
<TICKER>: Moat <Wide/Narrow/None/locked> · <n>★/locked · FV $<..>/locked · P/FV <..> · <Undervalued/Fairly valued/Overvalued/not available> · as of <FV or note date> [source link] [OUTDATED] [locked: <fields>]
  Why: <1–2 sentences of moat or bull/bear reasoning> [link]
<ETF>: Medalist <Gold/Silver/Bronze/Neutral/Negative/locked> · as of <date> [source link]
```

## Step 6: role in the decision

- Supporting evidence only. It never decides a sell, and a "None" moat or an "Overvalued" verdict alone is not a broken story.
- If Morningstar disagrees with the filing-based verdict (e.g. filings say broken, Morningstar says undervalued with a moat), list the disagreement, check Morningstar's stated reason against the filings, and say in one line whether it holds up.

## Maintenance

When a run finds a new URL, layout, lock or access change, update this skill in the same session and push. Keep it generic: no personal data.
