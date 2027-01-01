> **Local configuration:** If `~/.config/analyst-housing/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `ANALYST_HOUSING_CONFIG` selects another config file; `ANALYST_HOUSING_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Analyst — Housing

Entry point for all of the user's housing work: buying, renting, and the tax math behind a purchase. This skill routes, holds the canonical sources, and sets the evidence rules — the method lives in the three skills below.

## Which skill to use when

| Situation | Skill |
| --- | --- |
| A property for sale: is the price good, what is it worth, what to offer, seller/agent outreach, a Notion report on a finalist | `housing-deal-evaluation` |
| Cost segregation, bonus depreciation, Year-1 deduction size, §280A personal-use trap, material participation, whether the tax saving is usable this year | `housing-cost-segregation` |
| Rentals, house sits, monthly stays — finding, comparing, or reporting places to live (not buy) | `housing-rental-table` |
| Vacant land for a custom build (for example, Marin / Bay Area) — search, buildability kill gates, land comps, total project cost | `analyst-land` |
| A purchase where the tax saving is part of the verdict | `housing-deal-evaluation` first for price/yield, then `housing-cost-segregation` for the deduction — never quote a tax saving the cost-seg skill has not produced |
| A watch/daily search job | The job's own memory file + the skill for its kind (deal-evaluation for purchases, rental-table for rentals) |

## Source registry — canonical sources, fetch from here

Method lives in the skills; **numbers live in `analyst-housing/data/<market>.md`** (Tahoe: `data/tahoe.md`), each figure with its source and as-of date. Skill text carries no live numbers.

| Need | Source | What to extract |
| --- | --- | --- |
| VHR neighborhood, cap/issued/open for a parcel | Douglas County GIS REST — point query: https://gisservices.douglasnv.us/server/rest/services/LT_Neighborhoods/MapServer/5/query?geometry=<lon,lat>&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json | Neighborhood name, allowed, issued, remaining — with the date checked |
| VHR rules, fee schedule, waitlist | https://www.douglascountynv.gov/GOVERNMENT/departments/community-development/vacation-home-rentals/apply-permitting-process-for-new-vhr | Current fee schedule (fees change — never carry last year's), waitlisted neighborhoods, OPAL link |
| STR program, Placer County CA (unincorporated — incl. Northstar) | Placer County STR page: https://www.placer.ca.gov/str | Permit requirement, cap and issued/open counts, transfer rule, fee schedule — with the date checked |
| STR program, Town of Truckee CA (incorporated only — NOT Northstar/Martis, which are county) | Town of Truckee STR pages (townoftruckee.gov) | Cap, waitlist standings, post-sale waiting period, fees — town limits only |
| Land / building / taxable value | Assessor parcel page: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes> | Land, building, extra features, taxable value — verify the three sum to taxable |
| STR revenue by size segment | Fairly market page (Stateline): https://www.fairly.com/vacation-rental-management/us/nevada/stateline | Segment median gross, range, ADR, occupancy; source set is Airbnb + Vrbo, 4.8+ rated, 300+ days |
| STR monthly pattern | AirROI Stateline: https://www.airroi.com/airbnb-data/united-states/nevada/stateline · Kingsbury: https://www.airroi.com/airbnb-data/united-states/nevada/kingsbury | Monthly revenue + occupancy; market revenue per home |
| Liens, deeds, title issues | Douglas County Recorder online index (search by parcel / owner name); Assessor tax status on the parcel page | Deeds, liens, judgments, lis pendens; taxes current or delinquent. Preliminary title report at contract closes the check |
| Room tax, business license | Douglas County VHR / room-tax pages (room tax is administered by HdL — the owner files monthly; Airbnb does not collect it in Douglas County); Nevada Secretary of State for a state business license | Registration requirements as they stand today |
| Risk-free yield (SGOV) | iShares SGOV fund page (cross-check: https://yieldfinder.app/funds/sgov/) | 30-day SEC yield and distribution yield, dated the day of the evaluation |
| Listings + sold comps | MLS portals first (realestatetahoe.com, nevadarealestategroup.com), then Zillow / Redfin | MLS is the fresher record — a common discrepancy is Zillow lagging a live price (illustrative example: lagging by $20,000); sold rows from price history / MLS closed records only |
| Sold-comp model | Dataset + fit script: <PRIVATE_RESEARCH_DIR>/price-regression/ (data.csv, model.py, report.md) | Refit when new sales land; coefficients and medians live in the data file, not in skill text |

Freshness limits: SGOV yield — same day. VHR counts, fee schedule, sold comps, segment medians — 30 days. A figure past its limit is re-fetched before it is quoted, and the data file is updated with the new as-of date.

## Evidence rule — links or it did not happen

Anti-hallucination rule, no exceptions: **every factual statement in a reply to the user carries a link to its source.** A price, an HOA figure, a tax amount, a rent, a revenue median, a permit count, a fee schedule — if it is stated, the page it came from is linked in the same message, as a full visible URL or a linked address/title. A number with no link is treated as invented and does not ship.

- Links are copied verbatim from a tool result — never constructed, never guessed (no invented zpids, slugs, or IDs). No verbatim URL → say the figure is unverified instead of linking a search page as if it were the source.
- Market data names its source, segment, and period next to the number (e.g. "Fairly, studio/1bd median, 12 months to Oct 2026").
- Estimates are labeled "estimate" with their basis; they never borrow a verified figure's link.

## Validation checklist — run before every report ships

1. **Traceability:** every number in the report maps to a source opened in this work episode; the link for each is in the reply or the Notion page's Sources section.
2. **Freshness:** every figure is inside its freshness limit (registry above) or was re-fetched this episode; the data file's as-of dates match what was quoted.
3. **Arithmetic:** itemized lines sum to the stated total; net = gross − expenses recomputed, not copied; yield = net ÷ price recomputed at each price shown.
4. **Segment check:** revenue/rent figures come from the property's own size segment (studio/1bd, 2bd…), never an all-listing market average; ADR and occupancy stated.
5. **Per-unit check:** this unit's own sqft/beds/land in every calculation — never a sister unit's numbers; cross-check against a same-size live listing in the same complex; disagreement >10% → stop and reconcile before reporting.
6. **Status check:** listing status, price, and DOM read live this episode — a stale snapshot is labeled with its date, never presented as current.
7. **Links check:** every link in the output was returned by a tool this episode; click-risky IDs (zpid, MLS slug) re-verified against the listing they claim to point to.
8. **Completeness:** no found option silently dropped — every candidate is in the table with its catch, or named as out with the reason.
9. **Completeness of the evaluation:** carrying cost computed (HOA + tax + insurance + maintenance + owner utilities), licenses/permits checked, liens/tax status checked, ROI shown against SGOV and in both columns (cash / mortgage with terms stated) — a report missing any of these is not finished (`housing-deal-evaluation` §6–§7).
10. **Offers:** any offer at or below the makes-sense price follows `housing-deal-evaluation`'s delegation; counters above walk-away, acceptances, contracts, and payments go to the user, and every sent offer is recorded in the watch memory the same day.
11. **Jurisdiction:** the governing jurisdiction (county vs incorporated town/city) is verified from the parcel/APN and an incorporated-boundary or MLS subdivision source, linked in the report — never inferred from the mailing city or ZIP.
