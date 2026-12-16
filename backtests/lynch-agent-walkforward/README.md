# Suite 7 — lynch-agent-walkforward: SPEC

**Status: v2 (book-faithful) frozen 2026-12-16. v2 supersedes v1
(2026-12-12, kept below for provenance — do NOT run agents on v1).**
News is REQUIRED (Den, 2026-12-12): Lynch reads news, so the backtest
includes it — EDGAR 8-Ks (tier 1, complete) + GDELT press (tier 2,
supplementary, best-effort, §V2.7).

**Results — v2 rerun scored 2026-12-16 (phase 3): no proven OOS edge.**
567 BUY/3,600 (15.75%, vs v1 2.7%). OOS BUY vs same-stock random:
21d n=245 median +0.96% vs +0.96% P=0.5291 INCONCLUSIVE; 42d n=238
+2.10% vs +2.04% P=0.5344 INCONCLUSIVE; 63d n=229 +2.92% vs +3.15%
P=0.5496 FAIL (median below random). IS P=0.96–0.98. Monthly BUY-basket
equity ends 8.735× vs universe buy-and-hold 6.810× vs SPY 3.279×
(concentrated-mean compounding, hindsight universe — not a median PASS).
Full recap: `readme.md`; scorer `test.py`; numbers
`runs/2026-12-16/results.json`; chart `img/chart.webp`; run+audit `log`.

**Why v2 exists.** The Dec 12 run (120 monthly agents, 96 BUY) tested an
invented conjunctive gate, not Lynch's method. The Dec 13, 2026 audits
(bundle data quality + agent fidelity) proved, with numbers:

- v1 §4 required ALL conditions to pass, including gates Lynch never
  set: P/E ≤ own 5y median / 40th percentile, growth > 10% in each of
  3 years, FCF/NI ≥ 0.8, yield ≥ 3%, payout < 70%, trough ≥ 20%,
  asset-play net cash ≥ 80% of price, turnaround cash > total debt.
  Two were falsely labeled "Book rule" (stalwart P/E ≤ 5y p40; div-adj
  PEG ≤ 1.0 as a hard gate). The book's PEG is a scale, not a gate
  (§V2.4), and the category checklists are weighted characteristics
  with sell triggers — one weak item does not veto a name.
- Builder data bugs corrupted inputs: unadjusted EDGAR per-share data
  fabricated phantom split quarters (GOOGL Q4 2022 EPS −22.33, NVDA
  Q4 FY25 −4.49; 46 name-months with negative TTM EPS and positive net
  income); the fp=FY resolver fabricated JNJ Q4 2016 EPS −2.97 and
  froze JNJ fundamentals 22 months (2017-06 TTM EPS 1.60 vs true 5.95);
  NEE revenue was frozen at $14.881B (2013 tag) for 120/120 months and
  XOM inventory constant $15.158B (2012 tag) — the yfinance fallback
  could never engage (wrong statement/row names in the map); YoY
  growth across a negative EPS base reported CVX Feb 2022 as
  "−375% YoY" and 10 of 12 cyclical BUYs were buys into recovered,
  near-record earnings — the exact trap the cyclical checklist warns
  against; bundle entry prices were raw while the scorer used
  dividend-adjusted prices (348/360 mismatched).
- v2 fixes the builder (§V2.8), rewrites the decision rule to the
  book's procedure (§V2.3–V2.6), and rebuilds/freezes the bundles
  (`runs/2026-12-16/bundles/`). Universe, months, isolation, verdict
  schema, horizons, benchmark and PASS/FAIL rule are unchanged, so v1
  and v2 verdicts stay comparable. Any further rule change re-runs the
  gate from SPEC and is a new version, never a silent edit.

**Question tested (unchanged):** does the full Peter Lynch analysis —
classify, then the category checklist, then the story test, with news
as the story/risk check — applied once a month, in isolation, pick
entries that beat buying the same stock on a random day? Suite 2 showed
trailing-PEG < 1.0 alone FAILS at every horizon. This suite tests the
whole method, not the single ratio.

**Gate:** `strategy-discovery-backtest` — SPEC → DATA → BACKTEST →
WALK-FWD → DEFLATE → REGIMES → STRESS → VERDICT. This file is SPEC.
DATA is `build_bundles.py` + the frozen bundles. The 120 monthly runs
ARE the walk-forward (each month out-of-sample vs its own past).

---

## V2.1 Universe (unchanged)

The plan's 30 high-volume names (same as suites 1–3):

NVDA, MSFT, AAPL, AVGO, GOOGL, META, AMZN, NFLX, JPM, BAC, GS, UNH, JNJ, LLY,
CAT, HON, GE, HD, WMT, PG, PEP, XOM, CVX, LIN, NEE, AMGN, CRM, ORCL, ADBE, COST.

**Hindsight caveat (state on every output):** today's liquid leaders,
not a point-in-time universe. Survivorship inflates returns; the verdict
is about *relative* edge (signal vs random timing on the same names).

## V2.2 The monthly run contract (unchanged, schema frozen)

- 120 runs, one per month-end M, Dec 2016 – Nov 2026, oldest first.
- Each run is a **separate agent** receiving **only**: its own bundle
  (`runs/2026-12-16/bundles/YYYY-MM.json`) + the canonical Lynch skill
  (`analyst-peter-lynch/SKILL.md` + `references/lynch-framework.md`) +
  this v2 SPEC section. No live data, no web, no other bundle, no
  forward prices, no v1 rules.
- Per name: **BUY** or **DON'T BUY** + reason. Entry test only: buy at
  the month-end close or not. No holds/trims/exits are judged.
- **Den set no levels.** No price here is Den's decision; only the
  score can promote a signal to a decision.
- Verdict schema (identical keys to v1 verdicts, so old and new runs
  diff cleanly):

```json
{"month": "2017-01", "month_end": "2017-01-31",
 "bundle": "runs/2026-12-16/bundles/2017-01.json",
 "skill": "analyst-peter-lynch SKILL.md + references/lynch-framework.md",
 "verdicts": [{"ticker": "NVDA", "verdict": "BUY|DON'T BUY",
   "category": "slow_grower|stalwart|fast_grower|cyclical|turnaround|asset_play",
   "entry": "<bundle price.entry_price, copied exactly>",
   "reason": "one line: the deciding characteristics, values cited",
   "checklist": {"passed": ["characteristic: bundle value"],
                 "failed": ["weak/failed characteristic: bundle value"]},
   "story": "2-3 sentences: what it does, why it makes more money, what kills it",
   "news_cited": ["8-K 2017-01-15 items 2.02", "press title, domain"],
   "press_gap": true}]}
```

`checklist.passed/failed` records the weighted characteristics (§V2.4),
not gate results: a BUY may carry failed items (the tolerated weak
item, named in `reason`), and a DON'T BUY may carry passed items.

## V2.3 Classification — the book's first step

Classify before valuing: the same metric means different things per
category (a low P/E is a bargain signal in a stalwart, a danger signal
in a cyclical). Six categories, per the book/skill: **slow grower**
(~2–4% growth, dividend is the return), **stalwart** (10–12%, big and
established), **fast grower** (20–25%+, tenbagger candidates),
**cyclical** (profits rise/fall with the cycle), **turnaround**
(troubled, reviving), **asset play** (value hidden in assets).

- The bundle's `category`/`category_rule` is a **Muse operationalization**
  (deterministic builder rule, below) — a starting classification, not
  a book rule and not binding. The agent confirms it from the name's
  own bundle evidence (EPS/revenue pattern, dividend, balance sheet)
  or reclassifies and says why in `reason`. Never classify by analogy
  to another name. The recorded `category` is the agent's final one.
- Builder rule (operationalization, frozen for reproducibility):
  cyclical fixed set {NVDA, AVGO, XOM, CVX, CAT, HON, GE, LIN} first;
  then turnaround if TTM net income ≤ 0 or TTM EPS down ≥ 50% YoY
  (sign-guarded growth, §V2.8 — a sign flip never triggers this);
  then growth bands on sustainable growth (median of last 3 annual
  TTM-EPS growth rates): ≥ 20% fast grower; 10–20% fast grower if the
  latest year exceeds the median else stalwart; 5–10% stalwart;
  < 5% with yield ≥ 2% slow grower; < 5% otherwise stalwart;
  asset-play flag if net cash/share ≥ 50% of price (category only if
  also no earnings growth). Banks (JPM, BAC, GS) classify by growth
  bands; `debt`/`inventory` are n/a for banks.
- **Cyclical peer set (explicit, operationalization):** energy
  {XOM, CVX}; semiconductors {NVDA, AVGO}; industrials {CAT, HON, GE};
  chemicals {LIN} — LIN has no peer in this universe, so the peer
  inventory leg is n/a for LIN and the agent says so. Peer comparisons
  (inventories cleaned out industry-wide) use ONLY the peer set, never
  all cyclicals (v1 ambiguity: agents split both ways).
- A growth year > 50% is a spike, not a run rate (`growth_spike` flag):
  judge PEG on sustainable (median) growth and say so. Growth above
  ~50% sustained is the book's danger zone, not a PEG input.

## V2.4 What counts as BUY — weighted characteristics, not a gate

The agent works the book's procedure: category checklist + story test
(§V2.5) + news risk check (§V2.6), then weighs the characteristics.
**No single ratio and no single weak item decides.** Specifically:

- **PEG on Lynch's scale (book rule, correctly stated).** PEG =
  P/E ÷ growth%; dividend-adjusted PEGY = P/E ÷ (growth% + yield%).
  PEGY ≤ 0.5 — equivalently (growth+yield)/P/E ≥ 2, the bundle's
  `lynch_ratio_growth_yield_over_pe` — is what Lynch sought ("twice as
  much growth as P/E"); ~0.5 very positive, ~1.0 fair, ~2.0 very
  negative. It is a scale for weighing, not a pass/fail gate: a name
  at PEGY 1.2 with a strong story and clean balance sheet can be a
  BUY; a name at PEGY 0.4 whose story is cracking is a DON'T BUY.
  For dividend payers the yield belongs in the denominator; for a slow
  grower PEGY is the operative measure. PEG is only as honest as the
  growth in it — spike growth flatters it (§V2.3).
- **P/E is relative, never absolute (book).** Judge it against the
  name's own history (`pe_5y_median`/`pe_5y_p40` are context, not
  gates) and its industry/peers. No percentile or median cutoff.
- **Removed v1 gates (Muse inventions, not Lynch):** P/E ≤ 5y
  median/p40; growth > 10% each of 3 years; FCF/NI ≥ 0.8; yield ≥ 3%;
  payout < 70%; trough ≥ 20% as a requirement; asset-play net cash
  ≥ 80% of price; turnaround cash > total debt. None of these vetoes
  a BUY in v2. The underlying quantities remain characteristics to
  weigh (payout climbing toward 100% is a cut warning; earnings that
  never become cash are a warning; etc.).
- **One weak item is tolerated.** A BUY verdict names its weakest
  characteristic and why the rest outweighs it. What blocks a BUY is
  a **sell trigger / story break** (below), an unresolved news risk
  (§V2.6), or a story the agent cannot write (§V2.5) — not a missed
  threshold.
- **Missing data is unknown, not zero and not an automatic fail.** It
  weighs against the name in proportion to how central it is: no
  survival arithmetic possible → no turnaround BUY; no asset value
  computable → no asset-play BUY; a missing secondary field (e.g.
  gross margin) is noted and weighed lightly. `coverage.gaps` and
  `stale_fields_dropped` say what is missing and why.

Category characteristics (book/skill checklists; weigh, don't gate)
and the sell triggers that block a BUY:

- **Slow grower:** yield high enough to be the reason to own it;
  payout covered by earnings with room to spare; dividend never cut,
  raised regularly; share count shrinking supports the dividend.
  *Blocks:* dividend cut (or long freeze), payout unsustainable,
  balance sheet deteriorating, debt-funded acquisitions.
- **Stalwart:** P/E at the low end of its own range, in line with
  industry; PEGY near/below 1 weighs positive; dividend history and
  payout sound; no diworseification (acquisitions outside the core,
  especially debt-funded — read the 8-Ks/press). *Blocks:* P/E
  stretched well above the earnings line (PEGY toward 2), diworseifying
  acquisition, story cracking. (Selling after a 30–50% run is the
  book's exit rule; this is an entry test, so it enters only as
  "price already ran" context via `ret_1y_pct`/52w-high distance.)
- **Fast grower:** growth 20–25% sweet spot, steady not one spike;
  PEG near 1 (paying far above the growth rate is how tenbaggers die);
  balance sheet strong (more debt than cash is a red flag); room to
  expand — format still cloneable, market not saturated; share count
  shrinking. *Blocks:* growth slowing toward stalwart rates while the
  price carries a fast-grower multiple, PEG silly (toward 2+), story
  broken, debt-funded growth.
- **Cyclical (inverted):** buy when times are bad. Trough earnings in
  LEVELS (`trough_level`: TTM EPS ≤ 0, or down ≥ 20% from a positive
  prior year — never a percentage across a negative base; recovered
  record earnings at a low P/E are the danger zone, the proven way to
  lose half the money); inventories cleaned out company AND peer set
  (`inv_minus_rev_pp` < 0 for the name and its peers); product prices
  firming (bundle WTI/SOX + 8-K/press commentary); no major new
  capacity announced, weak competitors dying is bullish; balance sheet
  survives the bottom (low debt, real cash — strongest in the
  industry, never the weakest "cheapest"); dividend held through the
  downturn. *Blocks:* record earnings + low P/E, inventories building,
  product prices falling, capacity expansions announced, dividend cut
  signalling deep trouble, weak balance sheet. NVDA additionally: the
  agreed cycle signals (hyperscaler capex in bundle, TSM revenue proxy
  where present, NVDA inventory vs revenue, margin) — a price fall
  with signals green is multiple compression, not a broken cycle.
- **Turnaround:** balance sheet FIRST — cash vs debt survival
  arithmetic (can it live until the fix works?); cause identifiable
  and fixable, not a broken core in a shrinking industry; concrete
  recovery plan with named actions/numbers in filings/press; debt
  going down quarter by quarter. No PEG until earnings return.
  *Blocks:* survival arithmetic fails or cannot be established, plan
  absent/stalled, debt rising.
- **Asset play:** hidden asset value per share vs price (net cash per
  share is the computable floor in the bundle; other assets only as
  evidenced in filings/press, never invented); a catalyst that makes
  the market notice (buyback, outside stake, spin-off, asset sale).
  PEG does not apply. *Blocks:* price already at asset value, company
  spending/burning the hidden asset, no catalyst and no way to value
  the assets from the bundle.

General characteristics (all categories): earnings drive the price;
rising long-term debt is a red flag; inventories growing faster than
sales warn in every category; FCF vs reported earnings; buybacks
(shrinking share count) support, issuance dilutes. Insider buying and
institutional ownership are NOT in the bundle (§V2.9) — never invent
them, never treat absence as a signal.

## V2.5 Story test and judgment items

- **Story test (all categories):** 2–3 sentences from bundle evidence —
  what the company does, why it will make more money, what could kill
  the thesis. Cannot write it → DON'T BUY, reason `story test fails`.
- Judgment items, each cited to a bundle item (8-K date/item, press
  title/date, or bundle field): room to expand (fast growers),
  diworseification (stalwarts), capacity + product prices (cyclicals),
  recovery plan (turnarounds), catalyst (asset plays).
- The agent states the weakest characteristic on every BUY and the
  strongest counter-consideration on every DON'T BUY that was close.
  Ambiguity in the skill/SPEC is recorded in `reason`, never silently
  resolved into a rule.

## V2.6 News leg — story/risk check, 8-K item codes are evidence

Role: check the story and the risks behind a cheap price. Read news
for names the characteristics would otherwise buy; a name rejected on
fundamentals needs no news read (bundle still carries it).

- **Tier 1 — EDGAR 8-Ks (complete, binding).** Trailing 12m per name:
  file_date, items, accession, description, `risk_relevant_items`.
  **The item code itself establishes what happened**, even when the
  description is just "FORM 8-K" (v1 inconsistency: the same XOM 8-K
  read as no-risk by one agent, risk by another). Item meanings the
  agent applies: 1.01 material agreement entered; **1.02 material
  agreement terminated**; **1.03 bankruptcy/receivership**; 2.01
  acquisition/disposition completed; 2.02 earnings release; **2.03
  new material debt obligation**; **2.04 obligation triggered/
  accelerated**; **2.05 exit/disposal costs**; **2.06 material
  impairment**; **3.01 delisting notice / listing-rule failure**;
  3.02 unregistered securities sale; 4.01 auditor change; **4.02
  prior financials not to be relied on (restatement)**; 5.02 officer/
  director departure or appointment; 5.07 shareholder vote; 7.01/8.01
  other material events (read description/press). Bold = flagged in
  `risk_relevant_items`. A flagged item is evidence to weigh in
  context (a 5.02 planned retirement ≠ an abrupt CFO exit; 2.03 debt
  for a buyback ≠ distress borrowing), not an automatic block — but
  it may never be ignored as "no establishable risk" when the code
  itself establishes the event class.
- **Tier 2 — GDELT press (supplementary, best-effort).** Trailing 90d
  where fetched: title, domain, seendate (audit only; the query's
  enddatetime bounds publication date — do NOT filter on seendate,
  §V2.7). Press adds product news, lawsuits, recalls, competitor news.
- **RISK items block a BUY if unresolved at M:** fraud/investigation/
  SEC probe, material lawsuit, product recall, guidance cut, dividend
  cut, bankruptcy/distress, restatement (4.02), abrupt CEO/CFO
  departure, major customer loss, regulatory ban, delisting (3.01),
  impairment signalling story break (2.06). Cite source + date;
  verdict DON'T BUY, reason `news risk: <item>`.
- **STORY items support, never suffice alone:** earnings beat + raised
  guidance, buyback announced, dividend raised, new product/contract.
  For cyclicals, capacity expansion at the peak is a sell signal, not
  support.
- **Press absence does NOT block a BUY** (8-K leg is binding); press
  presence of a RISK item DOES. Missing press → `press_gap: true`,
  verdict rests on 8-Ks + fundamentals. Never invent news. Nothing
  after M is in the bundle.

## V2.7 News-source validation and coverage at freeze

GDELT DOC API and EDGAR FTS validation from v1 §7 stands (rate limits,
enddatetime bounds publication, seendate is ingestion lag, `ciks`-only
8-K queries, AVGO/LIN pre-2018 predecessor-CIK gap, XOM CIK 34088).
GDELT is fetched for candidate names only — pre-screen (Muse
operationalization): div-adj PEG ≤ 1.5, or P/E ≤ own 5y median, or
cyclical `trough_level`. **Coverage at the v2 freeze (2026-12-16,
counted from the frozen files, `runs/2026-12-16/bundles/FREEZE.md`):**
GDELT fetched 525 / rate_limited 609 / failed 2 / not_fetched 2,464 of
3,600 name-months (26,200 articles); 49,110 trailing-12m 8-K entries;
missing TTM EPS 70, missing TTM revenue 79 (predecessor/series-start
gaps, §V2.9). Tier-1 8-Ks are complete for every name-month except
the labeled AVGO/LIN pre-2018 gap.

## V2.8 Bundle format, price convention, builder fixes

One JSON per month-end, frozen at `runs/2026-12-16/bundles/`
(working copies in `bundles/`). Per name: category + rule, price
(close, entry_price, series label, 52w/returns/MA/stage context),
fundamentals (TTM EPS + prior-year level + sign-guarded YoY + level
change + sign-flip flag + trough_level; sustainable growth + growth_3y
with nulls for sign-flip years + spike flag; P/E + 5y median/p40
context; PEG, PEGY, lynch_ratio; yield, payout, dividend-cut flags;
cash, debt, net cash, net cash/share, debt/equity, debt YoY; inventory
+ YoY, revenue TTM + YoY, inv−rev pp; FCF, net income, FCF/NI
(positive-NI only); share CAGR, gross margin; TSM proxy, hyperscaler
capex), news_8k (with risk_relevant_items), news_gdelt
(status/reason/articles), coverage (fundamentals_asof, field_ends,
field_sources, stale_fields_dropped, gaps). Fractions are fractions
(0.20 = 20%) for growth/yield/payout/YoY fields.

**Price convention (one series everywhere):** bundle `price.close` /
`entry_price` is the **split-adjusted, dividend-unadjusted** close
(yfinance `auto_adjust=False`); EDGAR per-share data (EPS, DPS, shares)
is split-adjusted to the same scale, so P/E, PEG, yield and payout are
point-in-time correct at every month-end while absolute price/EPS
levels sit on the latest split scale. The scorer uses the identical
series: forward returns are price returns, dividends excluded, 5 bps
cost, signal and random alike. Entry = month-end close of that series.

Builder fixes in v2 (each maps to an audit finding): split adjustment
by filed date (no phantom split quarters); duration-based annual
resolver + fiscal-year spill rule (no fp=FY comparative phantom Q4, no
22-month JNJ freeze); correct EDGAR tags (NEE regulated operating
revenue, JNJ sales-revenue-goods, restricted-cash, noncurrent debt,
XOM inventory = energy-related + parts components, diluted shares,
continuing-operations OCF) and a working yfinance fallback (correct
statement/row names, 45-day report lag, labeled `yfinance` in
`field_sources`); stale fields (>9mo) dropped to null and labeled
instead of frozen; sign-guarded growth (null + levels on sign flip,
level-based trough); TTM span/dedupe guard; GDELT cache merged on
pass-1 rebuild; prices from Dec 2011 so 5y P/E history is real.

Isolation (auditable): prices ≤ M; fundamentals from EDGAR points
filed ≤ M, earliest-filed per period (no restatements; split scaling
uses only the split calendar, a corporate-action fact, and preserves
every ratio the agent could compute at M); 8-K file_date ≤ M; GDELT
enddatetime = M. The builder never writes or reconstructs news.

## V2.9 Known gaps (labeled, not hidden)

- Insider buying/selling (Form 4), institutional ownership, analyst
  coverage: not in bundle. Agent does not use them.
- TSMC monthly revenue: not available free; quarterly proxy only,
  mostly a gap. NVDA cycle read rests on capex + inventory + margin.
- GDELT press: partial by design (§V2.7); press-gap rule governs.
  Residual mis-parsed-publication-date leak risk noted, seendate is
  the audit trail.
- AVGO/LIN pre-2018 8-Ks: predecessor entities, tier-1 leg empty,
  labeled per month.
- XOM revenue TTM null until 2018-08 (tag starts 2017-03-31 quarter);
  XOM/NEE EDGAR companyfacts end at 2026-03-31 in the source as of the
  freeze, so late-2026 months for those names rest on labeled yfinance
  fallback (revenue/NI) or null EPS — see freeze note. Other residual
  nulls are counted in the freeze note; a null is "unknown", never 0.
- Universe hindsight: §V2.1. Split-scale price levels: §V2.8 (ratios
  exact, absolute levels on latest split scale — an agent must not
  read a $2.73 NVDA Jan-2017 close as "cheap because low-priced").

## V2.10 Scoring (unchanged rule, one price series)

Signal = BUY verdicts at month-end M. Forward returns 21/42/63 trading
days from the month-end close (split-adjusted, dividend-unadjusted —
§V2.8), **net of 5 bps**. Benchmark = same stock, random day, same
horizon. Confidence = bootstrap P (10,000 resamples, batched 1,000):
fraction where random timing's median is below the signal's. Plus
win-rate and up/down vs random. **IS < 2022-01-01 / OOS ≥ 2022-01-01;
OOS is the headline.** Mechanical verdict: **PASS** if P ≥ 0.95 AND
OOS median > random median AND OOS n ≥ 20; **FAIL** if P ≤ 0.50 OR
OOS median < random median; else **INCONCLUSIVE**. n < 20 OOS can
never PASS. Negative control: score DON'T BUYs the same way. Regimes
(2020 COVID, 2022 bear, 2023–24 bull, 2025 drawdown) and stress
(10 bps; +1d fill delay) reported as in v1 §10.

**DEFLATE — operationalizations are Muse's, not Lynch's** (count them
against the verdict): builder classification bands + cyclical fixed
set + peer set; sustainable growth = median-of-3; trough_level 20%
level definition; GDELT pre-screen thresholds; 8-K 12m / GDELT 90d
windows; stale-field 9mo rule; yfinance fallback 45d lag. The book's
own numbers (PEG scale 0.5/1/2, growth bands 2–4/10–12/20–25, spike
>50%) are Lynch's, not free parameters. No tuning on OOS: v2 was
written from the book + audits, before any v2 monthly run.

## V2.11 Run plan

1. Phase 1 (2026-12-16): builder fixes + this SPEC + rebuilt bundles
   frozen to `runs/2026-12-16/bundles/` with freeze note. No agents,
   no scoring.
2. Phase 2: 120 monthly agents, one per frozen bundle, v2 SPEC + Lynch
   skill only, verdicts to `runs/2026-12-16/verdicts/`.
3. Phase 3: `score_walkforward.py runs/2026-12-16` per §V2.10;
   results + charts; verdict by the mechanical rule.
4. Commit + push at each phase boundary; PLAN.md status updated.

## V2.12 Files

- `README.md` — this SPEC (v2 above, v1 below for provenance).
- `build_bundles.py` — bundle builder (v2 fixes §V2.8).
- `test.py` — final scorer (§V2.10 + equity/beta/chart, run-dir argument);
  `score_walkforward.py` is its phase-1 predecessor.
- `readme.md` — v2 final recap; `log` — run + independent-audit output;
  `img/chart.webp` — equity curves; `runs/2026-12-16/results.json`.
- `bundles/` — working bundles + `inventory.json`.
- `runs/2026-12-12/` — v1 frozen bundles, verdicts, results (provenance).
- `runs/2026-12-16/bundles/` — v2 frozen bundles + `FREEZE.md`.
- `data/` — coverage probes; `data/cache/` local except GDELT cache.

---

## v1 SPEC (2026-12-12) — SUPERSEDED by v2 above, provenance only

Do not run agents on the rules below. Corrections to v1 labels: the
"Book rule" tags in v1 §4.1/§4.2 are false — div-adj PEG ≤ 1.0 as a
hard gate and stalwart P/E ≤ 5y p40 are Muse inventions, as are the
other §4 thresholds listed in the v2 header. v1 §9 gap notes (NEE/XOM
tags, missing counts) describe the v1 builder, not v2.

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
