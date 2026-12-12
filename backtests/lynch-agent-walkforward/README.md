# Suite 7 — lynch-agent-walkforward: SPEC

**Status: SPEC frozen 2026-12-12.** Written before any monthly run. Any change to
the rules below re-runs the strategy-discovery-backtest gate from SPEC.
**News is REQUIRED (Den, voice call 2026-12-12): Lynch reads news, so the
backtest must include it.** The news leg is EDGAR 8-Ks (tier 1, complete) +
GDELT press (tier 2, supplementary, best-effort — see §7).

**Question tested:** does the full Peter Lynch analysis — classify, then the
category checklist, then the story test, with news as the story/risk check —
applied once a month, in isolation, pick entries that beat buying the same
stock on a random day? Suite 2 already showed trailing-PEG < 1.0 alone FAILS
at every horizon (OOS P 0.07/0.24/0.03). This suite tests the whole method,
not the single ratio.

**Gate:** `strategy-discovery-backtest` — SPEC → DATA → BACKTEST → WALK-FWD →
DEFLATE → REGIMES → STRESS → VERDICT. This file is SPEC. DATA is
`build_bundles.py` + `bundles/`. The 120 monthly runs ARE the walk-forward
(each month is an out-of-sample step relative to its own past).

---

## 1. Universe

The plan's 30 high-volume names (same as suites 1–3):

NVDA, MSFT, AAPL, AVGO, GOOGL, META, AMZN, NFLX, JPM, BAC, GS, UNH, JNJ, LLY,
CAT, HON, GE, HD, WMT, PG, PEP, XOM, CVX, LIN, NEE, AMGN, CRM, ORCL, ADBE, COST.

**Hindsight caveat (state on every output):** this is today's set of liquid
leaders, not a point-in-time universe. Names that died, delisted, or were
small in 2016 are absent. Returns are inflated by survivorship; the verdict
is about *relative* edge (signal vs random timing on the same names), not
about an investable universe.

## 2. The monthly run contract

- 120 runs, one per month-end M, Dec 2016 – Nov 2026, oldest first.
- Each run is a **separate agent** receiving **only**: its own bundle
  `bundles/YYYY-MM.json` + the canonical Lynch skill
  (`analyst-peter-lynch/SKILL.md` + `references/lynch-framework.md`).
  No live data, no web, no other bundle, no forward prices.
- Per name the agent outputs **BUY** or **DON'T BUY** + the reason
  (category, which checklist items passed/failed, story test, news items
  cited). Output schema: §8.
- This is an **entry test only**. The agent judges whether to buy at the
  month-end close. It does not judge holds, trims, or exits.
- **Den set no levels.** No price in this suite is Den's decision. Any
  level the agent derives is the agent's read of that month's bundle, and
  the score is the only thing that can promote it to a decision.

## 3. Classification (deterministic, frozen — computed by the builder)

Classification is a frozen rule, not agent judgment: the same bundle must
yield the same category for any agent. The agent's judgment applies *inside*
the category checklist, the story test, and the news leg (§4–§6).

Order of application (first match wins):

1. **Cyclical** — fixed set (business nature, per the book's list: semis,
   oil, miners, industrials): NVDA, AVGO, XOM, CVX, CAT, HON, GE, LIN.
2. **Turnaround** — TTM net income ≤ 0, or TTM EPS down ≥ 50% YoY.
   (In this universe: GE 2017–2018 is the known case.)
3. **Asset play flag** — net cash per share ≥ 50% of price. The flag is
   recorded; the category stays growth-based unless the flag fires AND the
   name has no earnings growth to classify on (then asset play). In
   practice no name in this universe is expected to trigger the category.
4. **Growth bands** (sustainable growth = median of the last 3 annual
   TTM-EPS YoY growth rates, point-in-time at M):
   - ≥ 20% → **fast grower**
   - 10–20% → **stalwart** if the 3y growth trend is flat/falling,
     **fast grower** if the trend is rising (last year's growth > the 3y
     median). The builder applies this tiebreaker mechanically.
   - 5–10% → **stalwart**
   - < 5% with dividend yield ≥ 2% → **slow grower**
   - < 5% with yield < 2% → **stalwart** (mature, no dividend case).

**Banks (JPM, BAC, GS)** are classified by the growth bands (usually
stalwarts). Two bundle fields are marked n/a for banks and the agent skips
them: `debt` (a bank's debt is funding/deposits, not corporate leverage)
and `inventory` (banks hold none).

**Sustainable growth, never a spike:** a growth year > 50% is a spike, not
a run rate. The median-of-3 already damps it; if any of the last 3 years
exceeds 50%, the bundle flags `growth_spike: true` and the agent must use
the median and say so in the verdict.

## 4. What counts as BUY (all conditions must hold)

Every condition is checked against the bundle's fields. The agent cites
the bundle value for each. A condition with no bundle data is **fail**
(not "unknown, pass") unless the SPEC says n/a.

### 4.1 Fast grower

- div-adj PEG ≤ 1.0 (P/E ÷ (sustainable growth % + yield %)). Book rule.
- P/E ≤ own 5y median (point-in-time P/E history in the bundle).
- Growth steady: each of the last 3 annual TTM-EPS growth rates > 10%.
- Balance sheet: net cash > 0, or total debt < 0.5 × equity.
- Cash flow: FCF / net income ≥ 0.8.
- Buybacks: 3y diluted-share CAGR ≤ 0 (shares shrinking, not issued).
- Room to expand (judgment, §5): the market is not saturated; the format
  can still be cloned into new markets/regions. The agent states its read.
- News leg clean (§6) and story test passes (§5).

### 4.2 Stalwart

- Div-adj PEG ≤ 1.0. Book rule.
- P/E ≤ own 5y 40th percentile (low end of its own range). Book rule.
- Payout ratio < 70% and no dividend cut in the last 5y.
- Debt not rising YoY (excl. banks, §3).
- Diworseification (judgment, §5): no acquisition outside the core
  business in the trailing 12m, especially debt-funded. The agent states
  its read from the 8-Ks/news.
- News leg clean (§6) and story test passes (§5).

### 4.3 Slow grower

- Dividend yield ≥ 3% (the dividend IS the return).
- Payout ratio < 70% and no dividend cut in the last 5y.
- Shares shrinking or flat: 3y diluted-share CAGR ≤ 0.5%.
- Debt not rising YoY.
- News leg clean (§6) and story test passes (§5).

### 4.4 Cyclical (inverted — the book's rules run backwards here)

- **Trough earnings:** TTM EPS down ≥ 20% YoY, or TTM EPS ≤ 0.
  A low P/E after record earnings is a DANGER signal, never a buy signal.
- **Inventories cleaned out:** inventory growth < revenue growth (company),
  and the peer cyclicals in the same bundle show the same (industry
  inventories cleaned out, not one company's management error).
- **Balance sheet survives the bottom:** net cash > 0, or debt/equity < 0.5.
- **Dividend not cut in the last 12m.**
- **Capacity (judgment, §5):** no major new capacity expansions announced
  by the company or competitors in the trailing 12m; competitors going
  bankrupt or closing capacity is bullish for the survivors.
- **Product prices (judgment, §5):** the price of the thing the industry
  sells is firming, not falling. The bundle gives WTI (energy) and SOX
  (semis) month-end closes + 3m change; for industrials the agent reads
  order-book commentary in the 8-Ks/news.
- **NVDA (Den's agreed cycle signals, 2026-11-21):** hyperscaler capex
  guides holding (MSFT/GOOGL/AMZN/META capex from the bundle), TSMC
  quarterly revenue YoY growing (bundle gives TSM quarterly revenue YoY
  as the proxy — monthly revenue is not available free), NVDA inventory vs
  revenue not firing two quarters in a row, guarantees not growing faster
  than revenue, gross margin at/above guide. A price fall with these
  signals green is the multiple compressing, not the cycle breaking.
- News leg clean (§6) and story test passes (§5).

### 4.5 Turnaround

- Survival arithmetic first: cash > total debt.
- Debt falling quarter over quarter (last 2 reported quarters).
- A concrete recovery plan is visible in the filings/news (judgment, §5):
  named actions with numbers — assets sold, costs cut, debt paid down —
  not promises. The agent cites the filing/news item.
- No PEG until earnings return. Judge on survival + progress.
- News leg clean (§6) and story test passes (§5).

### 4.6 Asset play

- Net cash per share ≥ 80% of price (computable floor; other hidden assets
  are noted qualitatively from the filing/news, never invented).
- A catalyst is visible (judgment, §5): buyback announced, outside
  investor stake, spin-off, or sale of the asset — in the 8-Ks/news.
- News leg clean (§6) and story test passes (§5).

## 5. Judgment items (the agent's — with evidence cited)

These are the items no script can decide. The agent applies them from the
bundle and **must cite the bundle item** (8-K date/item, news title/date,
or bundle field) for each:

- **Story test (all categories):** 2–3 sentences — what the company does,
  why it will make more money, what could kill the thesis. If the agent
  cannot write it from the bundle's evidence, the verdict is DON'T BUY
  with reason `story test fails`.
- **Room to expand** (fast growers): is the market saturated? Can the
  format be cloned? Read from the bundle's revenue scale + news.
- **Diworseification** (stalwarts): acquisitions outside the core in the
  trailing 12m, especially debt-funded (8-K items 1.01/2.01 + news).
- **Capacity** (cyclicals): new plants/expansions announced by the company
  or competitors in the trailing 12m (8-Ks/news).
- **Product prices** (cyclicals): direction of the price of the thing the
  industry sells (bundle WTI/SOX + 8-K/news commentary).
- **Recovery plan** (turnarounds): named actions with numbers.
- **Catalyst** (asset plays): what makes the market notice.

**What the agent may NOT use:** insider buying/selling and institutional
ownership are NOT in the bundle (gap, labeled — see §9). The agent does
not invent them, does not fetch them, and does not treat their absence as
a signal either way. The buyback signal (share count) is the available
proxy for insider confidence.

## 6. News leg (story/risk check — NOT headline trading)

Role (Lynch's): check the story and the risks behind a cheap price. The
agent reads the bundle's news for each name it would otherwise BUY. A name
that fails the fundamentals checks is DON'T BUY on fundamentals; its news
is not read (the bundle still carries it).

**Tier 1 — EDGAR 8-Ks (complete, binding).** Trailing 12 months per name:
file_date, items, accession, description. 8-Ks are legally required
disclosures of material events — earnings releases (2.02), guidance,
executive changes (5.02), bankruptcies (1.03), M&A (1.01/2.01),
impairments, restatements. Timestamped to the day, exact isolation.

**Tier 2 — GDELT press (supplementary, best-effort).** Trailing 90 days
per name, where fetched (candidate names only, §7): title, domain,
seendate (recorded for audit). The query's `enddatetime` = month-end
filters on the article's **publication date** (validated §7) — do NOT
filter client-side on `seendate ≤ M`: seendate is the ingestion date and
lags publication by ~1 day, so that filter would delete the whole month's
articles. Press adds what filings don't: product news, lawsuits reported
before filing, recalls, analyst actions, competitor news.

**RISK items (block a BUY if unresolved at M):** fraud/investigation/SEC
probe, material lawsuit, product recall, guidance cut, dividend cut,
bankruptcy/distress, restatement, abrupt CEO/CFO departure, major customer
loss, regulatory ban. The agent lists any RISK item found with its source
and date; if one is unresolved at M, verdict is DON'T BUY, reason
`news risk: <item>`.

**STORY items (support, never sufficient alone):** earnings beat + raised
guidance, buyback announced, dividend raised, new product/contract. For
cyclicals, capacity expansion is a SELL signal at the peak, not support —
the agent applies the cyclical logic, not a "good news = buy" rule.

**Press gap rule:** if GDELT press is missing for a name (gap labeled in
the bundle), the agent uses 8-Ks + filings only and labels the verdict
`press gap — 8-K check only`. **Press absence does NOT block a BUY**
(the 8-K leg is binding); **press presence of a RISK item DOES block it.**
Never invent news. Only bundle items. News after M is invisible — the
bundle contains nothing after M.

## 7. News-source validation (Dec 12, 2026, live)

**GDELT DOC API** (`api.gdeltproject.org/api/v2/doc/doc`, `mode=artlist`):
responds, but is a poor fit for bulk monthly bundles:
- Rate-limits hard: HTTP 429s even at a 6s delay; retries (30s) also 429.
  Effective throughput from this VM is ~1 successful query per several
  minutes at best. 3,600 queries (30 names × 120 months) is not feasible
  in-session.
- Large responses (maxrecords=250) die with `IncompleteRead`. maxrecords=50
  works more reliably.
- **The server-side `enddatetime` DOES bound the publication date**
  (validated Dec 12, 2026): a Jan 2017 query returns Jan 2017
  publications. `seendate` is the ingestion date and lags publication by
  ~1 day — all 50 Jan 2017 articles for NVDA and for MSFT were seen
  Feb 1, 2017; all 50 Nov 2026 articles for MSFT were seen Dec 1, 2026.
  **Do NOT filter client-side on `seendate <= month-end`** — that deletes
  the whole month's articles. The query's enddatetime is the isolation
  mechanism; seendate is recorded per article for audit. Residual risk: a
  mis-parsed publication date could leak a later article; noted as a
  limitation, not assumed away.
- Source mix includes syndicated/regional aggregators (e.g. japanherald);
  titles are usable, bodies are not fetched.
- **Verdict: supplementary only.** Fetched for BUY-candidate names only
  (pre-screen below), best-effort, gaps labeled. Coverage measured by
  `data/probe_gdelt_coverage.py` → `data/gdelt-coverage-probe-2026-12-12.json`
  (2 anchor months × 30 names; see that file for the final counts).

**EDGAR 8-Ks (FTS, ciks-only): complete.** One query per (name, year),
`size=1` for counts; the builder fetches the documents per (name, year)
and splits by file_date. Counts 2017–2026 in
`data/edgar-8k-coverage-2026-12-12.json`. The `ciks` filter is REQUIRED
and the `q` (company-name) parameter must be DROPPED: the `q` phrase
undercounts — "NVIDIA CORP" does not match documents saying "NVIDIA
CORPORATION", and "Meta Platforms" matches nothing before the 2022
rename from Facebook, Inc. (NVDA 2017: 0 with `q` → 10 ciks-only;
META 2017: 0 → 7). **Genuine gaps:** AVGO and LIN have 0 8-Ks before
2018 under their current CIKs — both are post-merger/redomicile entities
(Broadcom Inc. from 2018; Linde plc from the Oct 2018 Praxair merger);
their pre-2018 filings live under predecessor CIKs and are not fetched.
The bundle labels that gap per month. **XOM CIK correction:** the SEC's
company_tickers.json maps XOM to 0002115436 (ExxonMobil Holdings Corp),
but the operating company filing the 10-Ks/8-Ks is 0000034088 (Exxon Mobil
Corporation, 15 8-Ks in 2017 vs 0 for the Holdings Corp). The builder uses
34088; any count made with 2115436 is wrong.

**GDELT candidate pre-screen (operational, labeled):** a name-month gets a
GDELT fetch only if it passes the cheapness pre-screen — div-adj PEG ≤ 1.5,
or P/E ≤ own 5y median, or the cyclical trough condition (TTM EPS down
≥ 20%). The news leg is only read for names the fundamentals would
otherwise buy; fetching press for 3,600 name-months at ~1 query per
several minutes is not feasible, and press for a name failing fundamentals
cannot change its verdict.

**Ruled out (Dec 12, 2026, live):**
- Alpaca Market Data news API: HTTP 401 without a key. Requires a free
  account + key; no key in the store. Not validated in-session.
- Finnhub free tier: requires free signup + key; no key in the store.
  Not validated in-session.
- Nasdaq news API: HTTP 404 on `api/news/headlines` and on
  `api/quote/NVDA/news`.
- StockAnalysis.com news pages: HTTP 403 (bot-blocked from this VM).
- NewsAPI / Mediastack / NYT / Guardian: keyed, and the free tiers do not
  give 10 years of per-name history. Not pursued; Den pays for no service.

## 8. Bundle format

One JSON per month-end: `bundles/2016-12.json` … `bundles/2026-11.json`.
Plus `bundles/inventory.json` (per month: size, n_names, 8-K counts,
GDELT coverage status per name, gaps).

Per bundle:
```json
{
  "month_end": "2017-01-31", "cutoff": "2017-01-31T23:59:59",
  "built_at": "2026-12-12T...", "builder": "build_bundles.py",
  "sources": ["yfinance prices/dividends", "EDGAR companyfacts",
              "EDGAR FTS 8-Ks", "GDELT artlist (tier 2, best-effort)"],
  "context": {"wti_close": ..., "wti_3m_change_pct": ...,
              "sox_close": ..., "sox_3m_change_pct": ...},
  "names": { "NVDA": {
      "category": "cyclical",
      "category_rule": "fixed cyclical set",
      "price": {"close": ..., "pct_from_52w_high": ...,
                "ret_1y_pct": ..., "ret_3y_pct": ...,
                "vs_200d_ma_pct": ..., "stage_30w": ...},
      "fundamentals": {
        "ttm_eps": ..., "ttm_eps_yoy_pct": ...,
        "growth_sustainable_pct": ..., "growth_3y": [...],
        "growth_spike": false,
        "pe_ttm": ..., "pe_5y_median": ..., "pe_5y_p40": ...,
        "peg": ..., "peg_div_adj": ...,
        "div_yield_pct": ..., "payout_pct": ...,
        "div_cut_last_5y": false, "div_cut_last_12m": false,
        "cash": ..., "total_debt": ..., "net_cash": ...,
        "debt_to_equity": ..., "debt_yoy_pct": ...,
        "inventory": ..., "inventory_yoy_pct": ...,
        "revenue_ttm": ..., "revenue_yoy_pct": ...,
        "inv_minus_rev_pp": ...,
        "fcf_ttm": ..., "net_income_ttm": ..., "fcf_to_ni": ...,
        "shares_cagr_3y_pct": ..., "gross_margin_pct": ...,
        "eps_down_20pct": false, "ni_negative": false,
        "tsm_rev_yoy_pct": ...,
        "hyperscaler_capex": {"MSFT": ..., "GOOGL": ..., "AMZN": ...,
                              "META": ...}
      },
      "news_8k": [{"file_date": ..., "items": [...],
                   "accession": ..., "description": ...}],
      "news_gdelt": {"status": "fetched|not_fetched|failed|rate_limited",
                     "status_reason": "...",
                     "articles": [{"seendate": ..., "title": ...,
                                   "domain": ...}]},
      "coverage": {"fundamentals_asof": "...", "last_report_date": "...",
                   "gaps": ["..."]}
  }}
}
```

**Isolation rules for the builder (auditable):**
- Prices: closes ≤ M only. P/E history, MAs, returns: computed from data
  ≤ M only.
- Fundamentals: EDGAR companyfacts points with `filed` ≤ M only; for a
  restated period, the earliest-filed value (no restatements). TTM = sum
  of the last 4 reported quarters available at M. yfinance quarterly
  figures are used only as a fallback where an EDGAR tag is missing, and
  are labeled `fallback: yfinance` in the bundle.
  - **Tag switching (validated Dec 12, 2026):** companies change the
    XBRL tag for the same line item over time (ASC 606 moved revenue
    from `Revenues`/`SalesRevenueNet` to
    `RevenueFromContractWithCustomerExcludingAssessedTax` ~2018; CAT and
    AVGO report net income under `ProfitLoss`, not `NetIncomeLoss`).
    Each concept tries candidate tags in priority order and merges
    them; for one (fiscal year, quarter, end) only the earliest-filed
    point is kept, so overlapping tags never fight the YTD resolution.
    A single tag leaves most of the decade uncovered (MSFT revenue: 4
    quarters on `Revenues` alone, 72 with the candidate list).
  - **Fiscal year derived from the period end** (not the companyfacts
    `fy` field, which is stale/wrong for several names — CAT's
    `NetIncomeLoss` carries fy 2009-2011 for points ending as late as
    2025). The year-end month is the most common month among the
    company's fp=FY points; a point ending after that month belongs to
    the next fiscal year. Only the month is used: the year-end day
    varies (NVDA's is the last Sunday in January) and a day comparison
    mis-groups the Q4 point.
  - **10-Q YTD de-cumulation:** a 10-Q reports year-to-date figures;
    standalone quarters are derived per fiscal year (Q1=YTD(Q1),
    Q2=YTD(Q2)−Q1, Q3=YTD(Q3)−(Q1+Q2), Q4=annual−(Q1+Q2+Q3)). A year
    whose annual point is missing still yields its Q1-Q3 standalone
    values; only Q4 is lost. For a quarter, the point taken is the one
    with the latest end date, and among equal ends the earliest filing
    (the original 10-Q/10-K, not a comparative filed years later).
- 8-Ks: `file_date` ≤ M only. GDELT: the query's `enddatetime` = M
  filters on publication date (validated §7); `seendate` is recorded
  for audit and is NOT used as a filter (§7 explains why).
- The bundle carries `cutoff`, `built_at`, and the source list, so any
  leak is auditable. The monthly agent never sees forward prices: scoring
  is computed by the harness AFTER all 120 verdicts are in.
- **Never write or reconstruct news.** The builder fetches and filters
  real articles; it never generates headlines, summaries, or sentiment.

## 9. Known gaps (labeled, not hidden)

- **Insider buying/selling (Form 4):** not in the bundle. Suite 5 tests
  it separately. The agent does not use it.
- **Institutional ownership / analyst coverage:** not in the bundle.
- **TSMC monthly revenue:** not available free. The bundle gives TSM
  quarterly revenue YoY as the proxy, but yfinance only carries ~6
  quarters of it (row "Operating Revenue"), so the TSM leg is a gap for
  most months; TSMC's IR page is bot-blocked (403) from this VM. The
  NVDA cycle read rests on capex guides + NVDA inventory + guarantees +
  margin for those months.
- **GDELT press:** partial by design (§7). Most name-months will have
  `news_gdelt.status != fetched`. The press-gap rule (§6) governs.
  Residual risk: a mis-parsed publication date could leak a later
  article into a month's bundle; the seendate recorded per article is
  the audit trail for it.
- **AVGO / LIN pre-2018 8-Ks:** 0 under their current CIKs (predecessor
  entities). The tier-1 news leg is empty for those names before 2018;
  the bundle labels it and the agent works from filings + prices +
  GDELT for those months.
- **Universe hindsight:** §1.
- **yfinance fallback:** where an EDGAR tag is missing, the bundle labels
  the field `fallback: yfinance` (reported quarterly figures, by report
  date — the same method suite 2 used for TTM EPS).
- **Residual EDGAR gaps (labeled per field in `coverage.field_sources`,
  values null where unavailable):** NEE revenue stops 2013-09-30 (tag
  ends; yfinance covers 2021+); XOM revenue starts 2017-03-31 and
  XOM inventory stops 2012-06-30; JPM/GE/PG cash stops 2017-2019;
  GOOGL TTM EPS is null for early-2017 months (its EPS series starts
  2016, so no 4-quarter TTM is filed by Jan 2017); gross profit is
  absent for GOOGL/META and most banks (not tagged as a separate line).
  Across all 3,600 name-months: 63 missing TTM EPS (1.8%), 79 missing
  TTM revenue (2.2%). The monthly agent treats a null as "unknown",
  never as zero.

## 10. Scoring (per PLAN.md — the shared method)

Signal = BUY verdicts (month-end M, per name). Forward returns 21/42/63
trading days from the month-end close, **net of 5 bps**. Benchmark =
buying the same stock on a random day, same horizon. **Confidence** =
bootstrap probability the signal helped: 10,000 resamples of N random
entry dates (same ticker/horizon), batched in groups of 1,000 (the suite 2
run OOM-killed once on the pooled bootstrap — batch). P = fraction where
random timing's median forward return is below the signal's. Plus win-rate
(two-proportion test vs unconditional) and up/down (% positive, % negative,
median move — signal vs random, per horizon). **IS < 2022-01-01 /
OOS ≥ 2022-01-01; OOS is the headline.** Verdict per the plan's mechanical
rule: **PASS** if P ≥ 0.95 AND OOS median > unconditional median AND
OOS n ≥ 20; **FAIL** if P ≤ 0.50 OR OOS median < unconditional median;
else **INCONCLUSIVE**. n < 20 OOS can never PASS.

**Negative control:** score the DON'T BUY names the same way. If DON'T
BUYs also beat random timing, the filter does not discriminate — the BUY
edge is not a Lynch edge.

**Regimes:** report the OOS metrics split by signal-date regime —
2020 COVID crash, 2022 bear, 2023–24 bull, 2025 drawdown. A verdict that
holds in only one regime is labeled as such.

**Stress:** (a) double the cost to 10 bps; (b) buy at the close one
trading day after month-end (fill delay). Report whether the edge
survives both.

**DEFLATE:** this SPEC was frozen before any monthly run; no tuning on
OOS. Free (operational) parameters in this SPEC — the book's own
thresholds (PEG ≤ 1.0/≤ 0.5/≈ 2.0; growth bands 2–4/10–12/20–25;
spike > 50%) are NOT free, they are Lynch's:
1. stalwart P/E ≤ own 5y p40; 2. slow-grower yield ≥ 3%;
3. payout < 70%; 4. FCF/NI ≥ 0.8; 5. share CAGR ≤ 0 / ≤ 0.5%;
6. cyclical trough EPS down ≥ 20%; 7. asset-play net-cash ≥ 80% of price;
8. 8-K window 12m; 9. GDELT window 90d; 10. GDELT candidate pre-screen
(PEG ≤ 1.5 or P/E ≤ 5y median or cyclical trough). Ten operational
choices. The verdict must be read with that count in mind.

## 11. Run plan

1. `build_bundles.py` builds the 120 bundles (Dec 2016 – Nov 2026),
   oldest first, with resume (skip months already built) and an
   incremental `bundles/inventory.json`.
2. The main agent launches 120 monthly agents, one per bundle, each with
   this SPEC + the Lynch skill. Each agent writes `verdicts/YYYY-MM.json`.
3. `score_walkforward.py` scores the verdicts per §10 and writes
   `results.json` + charts. Verdicts per the plan's mechanical rule.
4. PLAN.md status updated at each boundary; commit + push at each boundary.

## 12. Files

- `README.md` — this SPEC.
- `build_bundles.py` — bundle builder (prices + fundamentals + 8-Ks +
  GDELT tier-2). Self-contained, stdlib + yfinance/pandas.
- `score_walkforward.py` — scorer (§10). Written after the verdicts land.
- `bundles/` — 120 frozen month-end bundles + `inventory.json`.
- `verdicts/` — 120 monthly agent verdicts (written by the monthly agents).
- `results.json`, charts — scoring output.
- `data/` — coverage probes (`gdelt-coverage-probe-2026-12-12.json`,
  `edgar-8k-coverage-2026-12-12.json`, `probe_gdelt_coverage.py`).
