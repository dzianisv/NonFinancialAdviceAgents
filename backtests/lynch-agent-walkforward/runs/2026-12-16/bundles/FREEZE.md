# Suite 7 v2 bundle freeze — 2026-12-16

Frozen pass-1 bundles for the book-faithful rerun (SPEC v2 in
`../../README.md`). 120 month-end files, Dec 2016 – Nov 2026, 30 names
each = 3,600 name-months, plus `inventory.json`. Built with the fixed
`build_bundles.py` (`--force --skip-gdelt`, GDELT merged from the
existing cache; no new GDELT fetching waited on). Phase 2 agents read
ONLY these frozen files; do not rebuild in place — a rebuild is a new
freeze.

## Coverage at freeze (counted from the frozen files)

- GDELT press (tier 2, best-effort): **fetched 525 / rate_limited 609 /
  failed 2 / not_fetched 2,464** of 3,600 name-months; 26,200 articles
  in fetched bundles. Press absence does not block a BUY (SPEC §V2.6);
  the 8-K leg is binding.
- EDGAR 8-Ks (tier 1): **49,110** trailing-12m entries across the 120
  bundles (overlapping windows). Complete except AVGO/LIN pre-2018
  (predecessor CIKs, labeled in-bundle).
- Missing TTM EPS: **70** (AVGO 27, LIN 29, GOOGL 10, XOM 2, NEE 2 —
  predecessor-entity / series-start / late-2026 source-end gaps).
- Missing TTM revenue: **79** (LIN 32, AVGO 27, XOM 20 — same classes;
  XOM revenue tag starts 2017-03-31). COST/CRM/NEE/JNJ revenue, frozen
  or missing in v1, is present and varying in v2.
- Negative TTM EPS with positive TTM net income: **2** name-months
  (GE 2021-02/03), down from 46 in v1 (split-phantom quarters gone).
- Sign-flip YoY with a non-null percentage: **0** (growth is null +
  levels on sign flip; CVX 2022-02 YoY null, trough_level false).
- Categories (builder starting classification): cyclical 960,
  stalwart 1,023, fast_grower 1,093, slow_grower 376, turnaround 145,
  asset_play 3.
- Non-EDGAR field sources (all labeled in `coverage.field_sources`):
  XOM inventory composite EDGAR components 118; yfinance fallback
  cur_debt 112, gross_profit 79, equity 54, lt_debt 50, capex 38,
  revenue 4, net_income 4, ocf 4 (recent months only).

## Price convention

Split-adjusted, dividend-unadjusted close everywhere (bundle
`price.close`/`entry_price`, EDGAR per-share data split-adjusted to
match, scorer identical series). See SPEC §V2.8.

## Known late-2026 gap

XOM/NEE EDGAR companyfacts end at 2026-03-31 in the source as of this
freeze (refetched 2026-12-16, same end). Their last two month-ends rest
on labeled yfinance fallback for revenue/net income; TTM EPS is null
there. Every other name reports through 2026-08/09/10 quarter-ends.
