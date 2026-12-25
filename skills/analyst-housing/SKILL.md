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
| Listing agent direct email | MLS syndication pages (`ezhomesearch.com`, `cbselectre.com`) | Zillow, Redfin, and Coldwell Banker hide agent emails behind lead forms; pull direct email only from MLS syndication pages, never from people-search sites |
| Sold-comp model | Dataset + fit script: ~/workspace/research_notes/tahoe-village-price-regression/ (data.csv, model.py, report.md) | Refit when new sales land; coefficients and medians live in the data file, not in skill text |

Freshness limits: SGOV yield — same day. VHR counts, fee schedule, sold comps, segment medians — 30 days. A figure past its limit is re-fetched before it is quoted, and the data file is updated with the new as-of date.

## Off-MLS and non-Zillow listing sources (Den, Dec 21, 2026)

MLS portals and Zillow/Redfin are the baseline, not the whole market. When Den asks for a wider search, or the public set fails the 5% test, also check these channels. Each find keeps its verbatim link (or a plain source name when there is no stable URL) and goes into the same 5-column purchase table.

| Channel | Working websites, portals & APIs | What to watch |
| --- | --- | --- |
| FSBOs Zillow hides or misses | **Redfin GIS CSV API (includes `For-Sale-by-Owner Listing` rows):** `https://www.redfin.com/stingray/api/gis-csv?al=1&market=sanfrancisco&num_homes=350&ord=redfin-recommended-asc&page_number=1&region_id=<id>&region_type=2&status=9&uipt=1,2,3,4,5,6,7,8&v=8` (Tahoe NV ZIP region IDs: `37389` = 89449 Stateline, `37388` = 89448 Zephyr Cove, `37391` = 89451 Incline Village) · Redfin ZIP pages (`https://www.redfin.com/zipcode/89449`, `/89448`, `/89451`) · Craigslist Reno/Tahoe by-owner (`https://www.craigslist.org/search/area/reno?cat=rea&purveyor=owner` or `https://reno.craigslist.org/search/reo`, add `&query=tahoe`) · Facebook Marketplace · `https://www.fsbo.com/` · `https://www.forsalebyowner.com/` · `https://www.beycome.com/for-sale-by-owner/nevada` · Zillow FSBO / "Other listings" (`https://www.zillow.com/stateline-nv/fsbo/`, blocks curl — use web search/fetch) · Manufactured-home portals (`https://www.mhvillage.com/`, `https://www.mhbo.com/`) | FSBO posts are often stale or thin on HOA/fees — verify status and dues before a row ships. Flag leased-land / mobile-home-park listings separately: park space rent is a carrying cost, and leased land is not fee-simple |
| MLS portals & Brokerage Coming Soon / pocket | **Coldwell Banker** (`https://www.coldwellbankerhomes.com/nv/stateline/`, `/nv/incline-village/`, `/nv/zephyr-cove/`, `/nv/glenbrook/` — shows both master & secondary HOAs) · **Nevada Real Estate Group** (`https://www.nevadarealestategroup.com/stateline/`, `/zephyr-cove/`, `/incline-village/`) · `https://www.renonvpropertysearch.com/` · Compass Coming Soon (`https://www.compass.com/coming-soon/stateline-nv/`) · Chase International & Sierra Sotheby's (true office exclusives require a local NNRMLS buyer's agent) | True pocket listings are not public. Always check Coldwell Banker or NNRMLS detail pages for second HOA dues that Zillow/Redfin often omit |
| Expired & withdrawn MLS listings | 2025–2026 listings that sat unsold and were pulled by the seller; pulled through a local MLS agent (NNRMLS) and cross-checked on Assessor transfer history | Top targets for 15%–25% below the last ask; confirm the unit is still unsold and still owned by the same seller |
| Public-record distress, tax sales & county APIs | **Douglas County Assessor CSV API:** `https://douglasnv-search.gsacorp.io/export?format=csv&catalog=r&search_str=<STREET>` · Parcel page: `https://douglasnv-search.gsacorp.io/parcel/<APN no dashes>` · **Douglas County GIS VHR API (all neighborhoods):** `https://gisservices.douglasnv.us/server/rest/services/LT_Neighborhoods/MapServer/5/query?where=1%3D1&outFields=*&returnGeometry=false&f=json` · **VHR Waitlist:** `https://www.douglascountynv.gov/government/departments/community-development/vacation-home-rentals/vhr-permit-waitlist` · **Douglas County Treasurer tax sales & delinquent PDFs:** `https://cltr.douglascountynv.gov/treasury-taxes/delinquent-property-list-tax-sales` · **Washoe County Treasurer tax auction (Incline Village):** `https://www.washoecounty.gov/treas/TaxSale.php` · **Trustee / HOA lien sale notices:** Record-Courier legal notices (find via web search `site:recordcourier.com "douglas county legal"` + street/trustee sale; site `?s=` search misses legals) · Bank-owned aggregator: `https://www.bankownedproperties.org/bankhomes/zipcodes/89449.html` (note: Auction.com, Foreclosure.com, RealtyTrac, and Zillow/Trulia block raw curl) | Verify redemption/ownership on Assessor before assuming a tax-sale or HOA-lien unit is still distressed. Note auction terms (cash only, as-is, no inspection, unpaid balance vs ask, title/lien risk) per `housing-deal-evaluation` |

**Skeptical underwriting rule:** off-market does not mean cheap — pocket listings often ask above market. Apply the exact same Pure 12-month STR + 12-month LTR underwriting, verify both master and sub-HOAs, verify fee-simple vs leased land, and target motivated sellers. No contact with sellers, agents, or auctioneers goes out without Den's go.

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

## Chat and Notion report — purchase table (Den, Dec 22, 2026)

The old 9-column purchase table (`Property | Type | Rooms | Ask | HOA | Makes sense at | Livable /10 | Investment /10 | Reasoning`) is retired, and so is the 4-column collapse (`Address | Listing price | 5% ROI price | Reasoning`) that put one `max(STR, LTR)` price in a single cell. A purchase chat report and the Notion purchase table are one table with exactly these columns, then two lines under it. `housing-deal-evaluation` §10 uses this same contract — do not keep a second column list.

| Address | Ask (STR% / LTR%) | STR @ 5% | LTR @ 5% | Reasoning |

Yields at the asking price and the 5% ROI fair prices never share a cell.

- **Address:** verbatim listing URL, linked, plus beds/type, e.g. `[331 Tramway #13](https://...) · 2bd/2ba condo`. Copied from a tool result, never constructed or guessed.
- **Ask (STR% / LTR%):** the live asking price, linked, then the net yields at that ask. Example: `[$499,950](url) (2.90% / 6.17%)`. The first percent is Pure 12-month STR net yield at the ask (self-managed); the second is 12-month LTR net yield at the ask. This cell holds the ask and those two yields only — never a 5% fair price.
- **STR @ 5%:** the Pure 12-month STR 5% ROI fair price (self-managed NOI ÷ ~5%, live SGOV + ~1% illiquidity premium) and its gap versus the ask. Example: `~$318k (−36%)`. Parentheses are `(fair_price − ask) / ask`, nearest percent: negative means the fair price is below the ask, positive means it is above the ask (the listing is underpriced). No yield in this cell. `None` when STR NOI ≤ 0 — no gap percent on `None`.
- **LTR @ 5%:** the 12-month LTR 5% ROI fair price (that case's NOI ÷ ~5%) and the same ask gap. Example: `~$602k (+20%)`. No yield in this cell. `None` when LTR NOI ≤ 0. Do not replace either fair price with `max(STR, LTR)`.
- **Reasoning:** primary-source links for the STR revenue and the LTR rent comps; the full-year `ADR × occ × 365` cross-check when the STR gross is an AirROI median; a managed vs self-managed note when that split is relevant (the managed yield and its 5% price stay here, not in STR @ 5%); the HOA/tax/permit catch; and why it works or fails (sqft, view, light, layout, winter access, and distance only when they decide the row). Every figure still carries its inline primary-source link (evidence rule above). STR figures are Pure 12-month, not a winter split.

A personal-use / base note stays a brief Reasoning clause, and only when Den asked for that scenario — never a sixth column, never a Winter-Split column. A price Den himself named is "Den's target" in Reasoning only, never merged into STR @ 5% or LTR @ 5%. The bare phrase "makes sense" without its basis stays banned in tables, chat, and memory files.

Default underwriting is **Pure 12-month STR** (full year rented, 0 personal use) and **12-month LTR**. No Winter-Split column or split numbers unless Den explicitly asks for a personal-use scenario. Under the table: one line naming rejected or out listings and why, then one line of recommendation. No prose-only property report, and no extra columns. Rental and monthly-stay reports keep `housing-rental-table` (`Address | Price | Rooms | Amenities | Link`) — that format is for places to live, not for purchases.

## Validation checklist — run before every report ships

1. **Traceability:** every number in the report maps to a source opened in this work episode, and its link sits **inline next to the number** (sentence, bullet, or table cell) — a bottom Sources section alone does not count. Computed numbers show their formula/inputs; unverified estimates are labeled.
2. **Freshness:** every figure is inside its freshness limit (registry above) or was re-fetched this episode; the data file's as-of dates match what was quoted.
3. **Arithmetic:** itemized lines sum to the stated total; net = gross − expenses recomputed, not copied; yield = net ÷ price recomputed at each price shown.
4. **Segment check:** STR revenue comes from the property's own size segment (studio/1bd, 2bd…), never an all-listing market average; ADR and occupancy stated. An AirROI median is labeled as including part-time listings and paired with a full-year cross-check (`ADR × occupancy × 365` or a full-year benchmark). LTR rent comes from verified 12-month unfurnished same-complex or same-segment listings — reject seasonal ski leases and furnished STRs, and cross-check any `<3`-comp median against city averages and the next bedroom tier up. Both yields at the ask are shown in the Ask cell as `(STR% / LTR%)`, and they are not repeated inside STR @ 5% or LTR @ 5%.
5. **Per-unit check:** this unit's own sqft/beds/land in every calculation — never a sister unit's numbers; cross-check against a same-size live listing in the same complex; disagreement >10% → stop and reconcile before reporting.
6. **Status check:** listing status, price, and DOM read live this episode — a stale snapshot is labeled with its date, never presented as current.
7. **Links check:** every link in the output was returned by a tool this episode; click-risky IDs (zpid, MLS slug) re-verified against the listing they claim to point to.
8. **Completeness:** no found option silently dropped — every purchase candidate is a row in the 5-column chat and Notion table (`Address | Ask (STR% / LTR%) | STR @ 5% | LTR @ 5% | Reasoning`) with its catch in Reasoning, or named in the one rejected/out line under the table, followed by a one-line recommendation. Ask holds the linked live price and `(STR% / LTR%)` at that ask; STR @ 5% and LTR @ 5% are the fair price plus `(fair_price − ask) / ask` (e.g. `~$318k (−36%)`, `~$602k (+20%)`), or `None` when that case's NOI ≤ 0, with no yield in those cells. Rental reports use `housing-rental-table`.
9. **Completeness of the evaluation:** carrying cost computed (HOA + tax + insurance + structure-based maintenance + owner utilities), licenses/permits checked, liens/tax status checked, Pure 12-month STR and 12-month LTR both underwritten, ROI shown against SGOV and as cash vs mortgage (terms stated) — a report missing any of these is not finished (`housing-deal-evaluation` §6–§7). Maintenance is ~1% of building value or a flat reserve, never 1% of land + building. Cash vs mortgage is the Notion доходность table, not extra columns on the 5-column purchase table. No Winter-Split unless Den asked.
10. **Offers & cost-stack lock:** chat/Notion `Ask (STR% / LTR%)` and `STR @ 5%` always use Pure 12-month self-managed AirROI on one locked cost stack (never mix Fairly + 20% management or improvised rent/1%-of-building maintenance into the main row). Flag manufactured homes and leased-land parks explicitly. Check Gmail for replies on open sent offers during every watch run; never submit offers, contracts, or payments without Den's go (draft cards by default). Keep reports ultra-short (table + 2 lines, no filler).
