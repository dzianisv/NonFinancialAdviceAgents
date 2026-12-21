# Analyst — Housing

Entry point for all of Den's housing work: buying, renting, and the tax math behind a purchase. This skill routes, holds the canonical sources, and sets the evidence rules and the purchase chat-table format — the method lives in the three skills below.

## Which skill to use when

| Situation | Skill |
| --- | --- |
| A property for sale: is the price good, what is it worth, what to offer, seller/agent outreach, a Notion report on a finalist | `housing-deal-evaluation` |
| Cost segregation, bonus depreciation, Year-1 deduction size, §280A personal-use trap, material participation, whether the tax saving is usable this year | `housing-cost-segregation` |
| Rentals, house sits, monthly stays — finding, comparing, or reporting places to live (not buy) | `housing-rental-table` |
| A purchase where the tax saving is part of the verdict | `housing-deal-evaluation` first for price/yield, then `housing-cost-segregation` for the deduction — never quote a tax saving the cost-seg skill has not produced |
| A watch/daily search job | The job's own memory file + the skill for its kind (deal-evaluation for purchases, rental-table for rentals) |

## Source registry — canonical sources, fetch from here

Method lives in the skills; **numbers live in `analyst-housing/data/<market>.md`** (Tahoe: `data/tahoe.md`), each figure with its source and as-of date. Skill text carries no live numbers.

| Need | Source | What to extract |
| --- | --- | --- |
| VHR neighborhood, cap/issued/open for a parcel | Douglas County GIS REST — point query: https://gisservices.douglasnv.us/server/rest/services/LT_Neighborhoods/MapServer/5/query?geometry=<lon,lat>&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json | Neighborhood name, allowed, issued, remaining — with the date checked |
| VHR rules, fee schedule, waitlist | https://www.douglascountynv.gov/GOVERNMENT/departments/community-development/vacation-home-rentals/apply-permitting-process-for-new-vhr | Current fee schedule (fees change — never carry last year's), waitlisted neighborhoods, OPAL link |
| Land / building / taxable value | Assessor parcel page: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes> | Land, building, extra features, taxable value — verify the three sum to taxable |
| STR revenue by size segment | Fairly market page (Stateline): https://www.fairly.com/vacation-rental-management/us/nevada/stateline | Segment median gross, range, ADR, occupancy; source set is Airbnb + Vrbo, 4.8+ rated, 300+ days |
| STR monthly pattern | AirROI Stateline: https://www.airroi.com/airbnb-data/united-states/nevada/stateline · Kingsbury: https://www.airroi.com/airbnb-data/united-states/nevada/kingsbury | Monthly revenue + occupancy; market revenue per home |
| Liens, deeds, title issues | Douglas County Recorder online index (search by parcel / owner name); Assessor tax status on the parcel page | Deeds, liens, judgments, lis pendens; taxes current or delinquent. Preliminary title report at contract closes the check |
| Room tax, business license | Douglas County VHR / room-tax pages (room tax is administered by HdL — the owner files monthly; Airbnb does not collect it in Douglas County); Nevada Secretary of State for a state business license | Registration requirements as they stand today |
| Risk-free yield (SGOV) | iShares SGOV fund page (cross-check: https://yieldfinder.app/funds/sgov/) | 30-day SEC yield and distribution yield, dated the day of the evaluation |
| Listings + sold comps | MLS portals first (realestatetahoe.com, nevadarealestategroup.com), then Zillow / Redfin | MLS is the fresher record — Zillow lagged a live price by $23,500 on Dec 18, 2026; sold rows from price history / MLS closed records only |
| Sold-comp model | Dataset + fit script: ~/workspace/research_notes/tahoe-village-price-regression/ (data.csv, model.py, report.md) | Refit when new sales land; coefficients and medians live in the data file, not in skill text |

Freshness limits: SGOV yield — same day. VHR counts, fee schedule, sold comps, segment medians — 30 days. A figure past its limit is re-fetched before it is quoted, and the data file is updated with the new as-of date.

## Evidence rule — links or it did not happen (Den, Dec 20, 2026)

Anti-hallucination rule, no exceptions: **every factual statement in a reply to Den carries a link to its source.** A price, an HOA figure, a tax amount, a rent, a revenue median, a permit count, a fee schedule — if it is stated, the page it came from is linked in the same message, as a full visible URL or a linked address/title. A number with no link is treated as invented and does not ship.

- Links are copied verbatim from a tool result — never constructed, never guessed (no invented zpids, slugs, or IDs). No verbatim URL → say the figure is unverified instead of linking a search page as if it were the source.
- Market data names its source, segment, and period next to the number (e.g. "Fairly, studio/1bd median, 12 months to Oct 2026").
- Estimates are labeled "estimate" with their basis; they never borrow a verified figure's link.

### Inline links next to every number (Dec 21, 2026)

A Sources list at the bottom of a page or reply does not satisfy the evidence rule. **Every external figure — price, fee, tax, yield, revenue, rent, comp, permit count, rate, metric — carries a direct, working link to its primary source inline, right where the number appears**: in the same sentence or bullet, and in the same table cell (or an adjacent Source cell in that row). This applies to chat replies, tables, and Notion/document reports alike.

- A bottom Sources section may stay as a duplicate index, but it never replaces the inline link.
- **Computed numbers** (net, yield, price ceiling, % change, totals) show their formula and inputs where they appear (e.g. "net = gross − expenses = …"), and each input links its own source.
- **Unverified estimates** are labeled "unverified" or "estimate" with their basis, and carry no source link they did not come from.
- Before a report ships, scan every number: if it has no inline link, formula, or unverified label, fix it before sending.

## Chat report — purchase table (Den, Dec 21, 2026)

The old 9-column purchase table (`Property | Type | Rooms | Ask | HOA | Makes sense at | Livable /10 | Investment /10 | Reasoning`) is retired. A purchase chat report is one table with exactly these columns, then two lines under it. `housing-deal-evaluation` §10 uses this same contract — do not keep a second column list.

| Address | Listing price | 5% ROI price | Reasoning |

- **Address:** linked verbatim listing URL, e.g. `[331 Tramway #13](https://...)`. Copied from a tool result, never constructed or guessed.
- **Listing price:** the current live ask, with its source link inline in the cell.
- **5% ROI price:** `max(STR 5% price, LTR 5% price)`, where each price is that case's NOI ÷ ~5% (live SGOV + ~1% illiquidity premium). Label which case sets it: `~$675k (STR)` or `~$520k (LTR)`. `None` only when both STR and LTR NOI are ≤ 0. A personal-use / base note stays a brief Reasoning clause, and only when Den asked for that scenario — never another column.
- **Reasoning:** both net yields at the ask, `STR X%` and `LTR Y%`, each with its primary-source rent or revenue link, plus rooms/sqft, HOA/tax/permit catch, comp value or achievability, and why it works or fails. Every figure in the cell still carries its inline primary-source link (evidence rule above).

Default underwriting for both cells is **Pure 12-month STR** (full year rented, 0 personal use) and **12-month LTR**. No Winter-Split column or split numbers unless Den explicitly asks for a personal-use scenario. Under the table: one line naming rejected or out listings and why, then one line of recommendation. No prose-only property report, and no extra columns. Rental and monthly-stay reports keep `housing-rental-table` (`Address | Price | Rooms | Amenities | Link`) — that format is for places to live, not for purchases.

## Validation checklist — run before every report ships

1. **Traceability:** every number in the report maps to a source opened in this work episode, and its link sits **inline next to the number** (sentence, bullet, or table cell) — a bottom Sources section alone does not count. Computed numbers show their formula/inputs; unverified estimates are labeled.
2. **Freshness:** every figure is inside its freshness limit (registry above) or was re-fetched this episode; the data file's as-of dates match what was quoted.
3. **Arithmetic:** itemized lines sum to the stated total; net = gross − expenses recomputed, not copied; yield = net ÷ price recomputed at each price shown.
4. **Segment check:** STR revenue comes from the property's own size segment (studio/1bd, 2bd…), never an all-listing market average; ADR and occupancy stated. An AirROI median is labeled as including part-time listings and paired with a full-year cross-check (`ADR × occupancy × 365` or a full-year benchmark). LTR rent comes from same-complex or same-segment long-term listings. Both yields are shown.
5. **Per-unit check:** this unit's own sqft/beds/land in every calculation — never a sister unit's numbers; cross-check against a same-size live listing in the same complex; disagreement >10% → stop and reconcile before reporting.
6. **Status check:** listing status, price, and DOM read live this episode — a stale snapshot is labeled with its date, never presented as current.
7. **Links check:** every link in the output was returned by a tool this episode; click-risky IDs (zpid, MLS slug) re-verified against the listing they claim to point to.
8. **Completeness:** no found option silently dropped — every purchase candidate is a row in the 4-column chat table (`Address | Listing price | 5% ROI price | Reasoning`) with its catch in Reasoning, or named in the one rejected/out line under the table, followed by a one-line recommendation. Rental reports use `housing-rental-table`.
9. **Completeness of the evaluation:** carrying cost computed (HOA + tax + insurance + structure-based maintenance + owner utilities), licenses/permits checked, liens/tax status checked, Pure 12-month STR and 12-month LTR both underwritten, ROI shown against SGOV and as cash vs mortgage (terms stated) — a report missing any of these is not finished (`housing-deal-evaluation` §6–§7). Maintenance is ~1% of building value or a flat reserve, never 1% of land + building. Cash vs mortgage is the Notion доходность table, not extra columns on the 4-column chat table. No Winter-Split unless Den asked.
10. **Offers:** any offer at or below the makes-sense price follows `housing-deal-evaluation`'s delegation; counters above walk-away, acceptances, contracts, and payments go to Den, and every sent offer is recorded in the watch memory the same day.
