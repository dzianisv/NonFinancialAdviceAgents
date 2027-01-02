> **Local configuration:** If `~/.config/housing-deal-evaluation/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `HOUSING_DEAL_EVALUATION_CONFIG` selects another config file; `HOUSING_DEAL_EVALUATION_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Housing Deal Evaluation

Evaluate one property for sale: is the price right, what does it earn, what should we offer. Entry point is `analyst-housing` (routing, evidence rule, validation checklist). Tax method: `housing-cost-segregation`. Market numbers: `analyst-housing/data/tahoe.md` — read it before any evaluation; figures older than its freshness limits get re-fetched, never quoted stale.

## 1. Intended use — before any math

Default underwriting, in chat and in Notion, is always two full-year cases with **0 personal use**: **Pure 12-month STR** (rented every month) and **12-month LTR**. Do not show a Winter-Split column or split numbers unless the user explicitly asks for a personal-use scenario.

- **Personal use, only when the user asks.** Over the §280A limit (greater of 14 days or 10% of fair-rental days) the unit is a home for that year: the STR material-participation loophole does not apply and the Year-1 cost-seg loss cannot shelter W-2 income. A winter of living there (~90 days) is disqualifying, period. In that asked-for case, income counts only for months the user is away — never multiply a peak month by 12. The default STR gross is the full year, not months-away.
- **Live-in properties are judged against rent**, not yield: the rent the user would otherwise pay for an equivalent place (live same-complex rental listing) vs the cash carrying cost of owning (HOA + tax + insurance + maintenance). State the opportunity cost of the purchase cash separately — never blend it in.

## 2. Standing filters

- **HOA is not a gate.** Judge it on value — what the fee buys (utilities? insurance? snow?) vs its yearly cost — and price a bad HOA into the verdict and the offer. Verify coverage from HOA/MLS documents, never listing adjectives. "HOA not published" = unverified, flagged, not excluded.
- **View:** a base property needs a real view (lake view preferred). No nice view from the window kills a purchase.
- **VHR:** verify the parcel's neighborhood on the Douglas County GIS layer (registry in `analyst-housing`), never from listing text.
- **Money:** The user's available cash is stated as ONE number, never split by settlement dates. Cash is not a hard cap — an available brokerage margin loan can extend it; state the cash+margin split when a price needs it.

## 3. Collect the facts

- **Jurisdiction comes from the parcel, never from the mailing address.** Record the APN and county from the assessor record / MLS subdivision field / Redfin county field, and determine whether the parcel sits inside an incorporated town/city or in unincorporated county (town-limits GIS or the MLS subdivision/area fields). A USPS city name and ZIP are mailing labels, not jurisdiction: 96161 spans both the Town of Truckee (which caps STRs) and unincorporated Placer County (Northstar — Placer County program, no town cap). Every permit, tax, and fee conclusion keys off the parcel's actual jurisdiction; a report that names a jurisdiction without a parcel-level source does not ship. (Added Jan 1, 2027 after the 102 Basque Dr evaluation assigned Northstar to the Town of Truckee from its mailing address and wrongly reported STR blocked.)
- **Community consistency check:** the subdivision name, MLS area, listing-text landmarks (resort and HOA names), and the comp set must all agree with the community named in the report. Any disagreement (e.g. comps and listing text say Northstar while the narrative says Tahoe Donner) stops the report until reconciled — the mismatch is exactly how a wrong jurisdiction survives into the verdict.
- **Links verbatim only** — copied from a tool result, never constructed or guessed (a guessed Zillow zpid renders as a different property). No verbatim URL → link the MLS category page that lists it, or give the address unlinked.
- Record: address, subdivision, beds/baths, sqft, year built, lot; ask, price history, DOM; Zestimate/Redfin estimate with ranges; HOA dues + name + coverage; parking; furnished or not; listing's STR claims (claims, not facts).
- **Assessor:** open the parcel page for the exact APN (URL pattern in `analyst-housing` registry). Record land, building, extra features, taxable value. Verify Land + Building + Extra Features = Taxable Value before using any of it. Never quote land from memory, a listing, or a percentage.
- Open the photos: window orientation, natural light, view, condition. Listing text is not proof of any of them.

## 4. Price against sold comps — sold only

Never judge price from asks, Zestimate, or price history alone.

- Lookup order: (1) Zillow/Redfin/Realtor Sold filter for the subdivision, last 12 months — open each, read the Sold row in its price history; (2) MLS closed records (realestatetahoe.com) — sold date, sold price, $/sqft, MLS #, APN; (3) Assessor deed record for the APN; (4) the unit's own prior sale is a comp for itself.
- Record every comp with address, sold date, sold price, sqft, beds/baths, $/sqft **recomputed** (sold ÷ sqft — never copy a site's figure), sale-to-list % when known, and the source URL opened.
- Small samples: n<10 → report the sold $/sqft median and range, no precise verdict. A unit outside the sold sqft range is an extrapolation — flag it, don't hide it.
- Verdict bands vs the sold-comp model (fit and current numbers in the data file): **good** = ask >5% below model; **fair** = within ±5% (within noise); **overpriced** = >5% above.

## 5. VHR — verify before any income verdict

0. **Name the governing body from §3's parcel check first** (county vs incorporated town/city — mountain towns like Truckee, South Lake Tahoe and Mammoth Lakes run their own STR caps that do not apply one street outside the town line, and county programs differ from all of them). The Douglas County steps below are the Douglas County instance of this check, not a default: for any other jurisdiction, pull that body's own program page, cap/waitlist status, transfer rule, and fee schedule the same way, and cite it.
1. GIS point query for the parcel (endpoint in `analyst-housing` registry): record neighborhood, cap, issued, open, with the date checked. Cross-check the county Waitlist page for full neighborhoods.
2. A permit does **not** transfer with a sale; the new owner applies via OPAL after a Tahoe Douglas Fire inspection. State this in every verdict.
3. One permit left in the neighborhood = a **permit race** — flag it; the deal is not STR-safe until the county confirms.
4. HOA allowing STR means nothing when the county cap is full — report county status, not HOA permission.
5. **Mid-term check is mandatory:** VHR governs stays under 28 days only. Before any income conclusion on a capped property, pull live same-complex listings for long-term rent AND 28+ day rentals (ski leases, Furnished Finder, travel-nurse). An "earns nothing" verdict without this check is a failed report. Use real listings for the rent input, never the Rent Zestimate alone; vacancy ~15% mid-term, ~10% long-term.

## 6. Carrying cost, licenses, liens — computed and checked for every finalist

- **Carrying cost (computed, never estimated as a lump):** annual HOA + property tax (actual bill) + insurance (HO-6/landlord quote or labeled estimate) + maintenance reserve + owner-paid utilities = **annual carrying cost**, stated per year and per month. One-time cash at closing stated separately: price + closing costs + new VHR permit fee + fire inspection + furniture when unfurnished = **total cash at closing**. Both figures appear in every report.
- **Maintenance is structure-based.** Use ~1% of Assessor building value, or a flat annual reserve labeled as such. Never 1% of land + building. When land is a large share of value, do not apply 1% to the full purchase price either.
- **Licenses and permits — check each, report status per item:** VHR permit (§5); fire life-safety inspection; **room-tax registration** — in Douglas County the 14% + $5/night room tax is NOT collected by Airbnb; the owner registers and files monthly with the county's administrator (HdL); Nevada state business license when the rental is operated as a business/LLC; HOA rental registration when the CC&Rs require one. Verify the current list on the county VHR page (registry in `analyst-housing`) — never from memory.
- **Liens and title issues — check before any offer:** MLS special listing condition (standard / short sale / pre-foreclosure / estate); Assessor tax status (current or delinquent); County Recorder index search on the parcel and seller name (deeds, liens, judgments, lis pendens); HOA lien and special-assessment risk on older complexes (ask for the HOA resale/estoppel package at contract). A preliminary title report from the title company closes the check at contract stage — the public checks above are the screen, not the guarantee. Findings go in the report (§10), not in chat memory.

## 7. Income — itemized or it does not ship

- **Underwrite both, every property:** Pure 12-month STR and 12-month LTR. No Winter-Split in either case.
- **STR gross = the size-segment median** (studio/1bd, 2bd…) from a named source with its data date (data file), for a full year rented. Never the all-listing market average, never a top-quartile figure as typical. State ADR, occupancy, and the segment range next to the gross. When an exact-address estimate exists (AirROI calculator / Fairly for the specific property), pull it too — if it disagrees with the segment median by >15%, reconcile before quoting either. **AirROI medians include part-time listings.** Say so, and show a full-year cross-check beside the median: `ADR × occupancy × 365`, or a full-year benchmark (Fairly's 300+ day set). Do not let the part-time median be the only gross.
- **LTR gross = 12-month market rent** from live same-complex or same-segment 12-month unfurnished long-term listings (furnished labeled separately), each with a primary-source link. Never the Rent Zestimate alone, and never seasonal ski leases or short-term listings (a common mistake is counting a seasonal ski lease, illustrative example: $3,000/mo, as long-term rent). If a segment has `<3` comps, cross-check against city averages and the next bedroom tier up before quoting. Vacancy ~10%. LTR net = rent − vacancy − HOA − tax − insurance − structure-based maintenance − owner utilities.
- **Every expense line named; gross − Σ lines = net,** separately for STR and for LTR. STR lines: HOA (verified), property tax (actual bill), VHR renewal at the **current** county fee schedule, utilities split by who pays (from verified HOA coverage), platform fee %, insurance, supplies/linen, repairs reserve (structure-based, §6). Cleaning fee and room tax (14% + $5/night) are guest-paid pass-throughs — show them as $0 lines so they read as considered, not forgotten. Unsourced lines are labeled "estimate" with their basis.
- Recompute the arithmetic before presenting. Both net yields at the ask appear only as `(STR% / LTR%)` in the Ask cell. Yields at the offer price stay in the Notion доходность table. Neither yield goes in STR @ 5% or LTR @ 5%.
- **Two 5% fair prices, never one max.** STR @ 5% = Pure 12-month self-managed STR NOI ÷ ~5%. LTR @ 5% = 12-month LTR NOI ÷ ~5%. The ~5% target is live SGOV + ~1% illiquidity premium (the data-file target is SGOV + ~1–1.4 pts). Each cell is that price plus its signed gap versus the ask, `(fair_price − ask) / ask` to the nearest percent — `~$318k (−36%)` when the fair price is 36% below the ask, `~$602k (+20%)` when it is 20% above (ask is underpriced). No yield in the cell; `None` carries no gap percent. `None` for a case whose NOI is ≤ 0 — a dead STR does not blank the LTR price, and the reverse. Net yields at the ask are `(STR% / LTR%)` in the Ask cell, never inside STR @ 5% or LTR @ 5%. When a fair price and the comp price differ, they are two different purchases; the base price and own-vs-rent stay a brief Reasoning note, not extra columns (§10). Also run own-vs-rent: identical unit's rent vs all-in owning cost at ask. A managed STR case, when run, is a Reasoning note (its yield and its 5% price); it does not replace the self-managed STR @ 5% cell.
- Cost segregation does not rescue a dead STR: without STR the Year-1 loss is passive (deferred to sale or later passive income), it cannot shelter W-2 now.
- **Offers inherit the table:** if a rebuild moves net >10%, every live offer and walk-away built on the old net is re-flagged to the user the same day with the new math.
- **ROI comparison — mandatory for every finalist, three ways, on both the STR net and the LTR net:** (1) net yield at the offer price vs the **live SGOV yield** (data file, same-day) side by side — a property yielding at or below SGOV pays savings-account money for landlord risk; (2) **Bought for cash:** ROI = net ÷ total cash in (price + closing + one-time fees); (3) **Bought with mortgage:** state the terms used (down %, rate, term — a live quote or a labeled assumption, never an unnamed number), ROI = (net − annual debt service) ÷ cash in (down payment + closing + fees). When the mortgage rate exceeds the net yield, leverage lowers ROI — say so plainly (negative leverage); the default is cash, the mortgage column exists to price the option, not to recommend it.

## 8. Cost segregation — pointer

Basis = price + capitalized closing costs − Assessor land for the exact APN. Land >40% of price = land-heavy, flag it. The deduction, saving range, and eligibility gates come from `housing-cost-segregation` — run it and quote its output; never re-derive the tax math here, and never present a screening range as a filed deduction.

## 9. Offer method

- Fair value = sold-comp model and sold-median $/sqft, midpoint when they disagree.
- Opening offer = fair value − 12 months of expected decline at the segment's measured pace (data file) − a risk margin. Walk-away stated with every offer; paying above today's fair value pre-pays the decline.
- Fresh listings (<30 DOM) rarely accept a full decline-adjusted offer — the offer is an anchor; tag it.
- Preferred structure: seller pays closing costs on the settlement statement, price grossed up so the seller nets the same. No side payments outside escrow. Cash + unrepresented buyer (no ~2.5% buyer-agent commission) is a stated lever.
- **Per-unit math check before sending:** recompute model value and cost-seg saving from THIS unit's sqft, beds, and land; cross-check a same-size live listing in the same complex. Disagreement >10% → stop and reconcile.
- **Investor-price offers carry the math in the email:** rent evidence, NOI, target yield, live risk-free rate. State: cash, no financing contingency, 21-day close, unrepresented, proof of funds on request. Never state the walk-away in the email. Check the MLS special listing condition first (short sale / pre-foreclosure / estate changes the timeline and the achievability tag).
- **Standing delegation:** offers at or below the makes-sense price, built by this method, may be sent without asking per-offer. To the user: any counter above walk-away, accepting a counter, signing a contract, any deposit/payment. Report each sent offer the same day (price, agent, walk-away) and record it in the watch job's memory file the same day.

## 10. Reporting

**Chat and Notion — one 5-column table.** The 9-column table (`Property | Type | Rooms | Ask | HOA | Makes sense at | Livable /10 | Investment /10 | Reasoning`) is retired, and so is the 4-column `max(STR, LTR)` price. Do not add those columns back, and do not collapse the two fair prices into one. Same contract as `analyst-housing`. Yields at the ask and the 5% fair prices never share a cell.

| Address | Ask (STR% / LTR%) | STR @ 5% | LTR @ 5% | Reasoning |

- **Address:** verbatim listing URL, linked, plus beds/type, e.g. `[100 Example St #1 (illustrative example)](https://...) · 2bd/2ba condo`. Copied from a tool result, never constructed or guessed.
- **Ask (STR% / LTR%):** the live asking price, linked, then net yields at that ask — `[$499,950](url) (2.90% / 6.17%)`. First percent = Pure 12-month self-managed STR net ÷ ask. Second percent = 12-month LTR net ÷ ask. No 5% fair price in this cell.
- **STR @ 5%:** Pure 12-month STR 5% ROI fair price from the itemized self-managed net in §7, plus the ask gap. Example: `~$318k (−36%)`. Parentheses are `(fair_price − ask) / ask`, nearest percent (negative = fair price below ask; positive = fair price above ask, so the ask is underpriced). No yield in this cell. `None` when STR NOI ≤ 0 — no gap percent on `None`.
- **LTR @ 5%:** 12-month LTR 5% ROI fair price from the itemized LTR net in §7, plus the same ask gap. Example: `~$602k (+20%)`. No yield in this cell. `None` when LTR NOI ≤ 0.
- **Reasoning:** primary-source links for the STR revenue and the LTR rent comps; the full-year `ADR × occ × 365` cross-check when using an AirROI median; a managed vs self-managed note when relevant; the HOA/tax/permit catch; comp value or the achievability tag; and why it works or fails (sqft, view, light, layout, winter access, and distance belong here only when they decide the row). Inline-link every figure (evidence rule in `analyst-housing`). STR figures are Pure 12-month, not a winter split. When the user asked for personal use, the base value is one brief labeled note here ("base $X") — never a sixth column, never a Winter-Split column, and never a bare "makes sense". A price the user themselves named is "User's target" in Reasoning only, never merged into STR @ 5% or LTR @ 5%; when the two differ, Reasoning says which job the recommendation follows. The bare phrase "makes sense" without its basis stays banned in tables, chat, and memory files.

Every candidate being reported goes in this table, including a single new listing in a watch delta. No prose-only property reports. The catch lives in Reasoning, not in text under the table. A hard out (the user's explicit rejection of that unit, unavailable, or a gate fail that removes it) is not a row — it goes on the line under the table. Nothing found is dropped silently.

Under the table, exactly two lines, then stop:

1. Rejected / out listings — one line naming each and why it is out.
2. One-line recommendation — which row, how the ask sits against STR @ 5% and against LTR @ 5%, and the decision still open. When nothing clears the gates, this line says the field is empty, and names the rent-instead option when it beats the field.

Judgment that used to be its own columns still binds the row, inside Reasoning:

- **Gates first.** Dead STR (when STR is the point) or no acceptable view is a gate fail. Name the gate in Reasoning when the listing stays in the table, or on the out line when it is removed — do not drop it. HOA is not a gate — price it into STR @ 5% and LTR @ 5% and name the drag. When §280A or the cost-seg result changes whether the yield is usable this year, say so in Reasoning.
- **Achievability tag** on every offer price, inside Reasoning: Likely (cutting / long DOM / distress) / Anchor (fresh or anchored seller) / Distress-only (foreclosure, estate, divorce). State the DOM and cut history behind the tag.
- **Livable / Investment judgment (the retired /10 columns, still applied inside Reasoning):** Livable — stated distances to lake, ski resort, and grocery/daily needs; view, natural light, size/layout for a full season, condition, winter access. Investment — net yield at the ask and at the fair prices, STR legality, HOA drag, segment trend, and cost-seg mechanics under the actual use pattern (§280A stated in the verdict). A gate fail (dead STR when STR is the point, or no acceptable view) caps the affected judgment at the equivalent of 4/10 — name it, do not average it away.
- **Never reverse-fit math to a number the user tosses out:** a round number in a chat message (illustrative example: "would be nice to get it for 300k") is a wish, not a priced decision. Compute STR @ 5% and LTR @ 5% independently, report the gap to the user's number in Reasoning, and never construct a justification that lands on the user's figure or record a rationale the user did not state. Attributing this skill's math to the user as their "target" is a falsified record.
- Rank rows by fit for the stated purpose (gates first, then the ask versus STR @ 5% and versus LTR @ 5%).
- **Honesty check:** re-test every row against the standing filters before sending. A row that survives only via an exception or seller capitulation says so in its Reasoning cell. A shortlist the user has to correct is a failed report.

**Notion report — one page per finalist**, dense, tables only:

1. **Данные** — one short paragraph for Pure 12-month STR: revenue source, segment, period, ADR, occupancy, and the full-year cross-check when the source is AirROI (part-time listings included). Seasonal pattern (winter $/%, summer $/%, shoulder $/mo) is context for that full year, not a Winter-Split. No personal-use split unless the user asked.
2. **Доход и расходы** table — the itemized §7 lines for Pure 12-month STR and, labeled separately, for 12-month LTR. No Winter-Split column.
3. **Доходность и сравнение** table — STR and LTR yield at ask, at our offer, and at each case's own 5% price (the same STR @ 5% and LTR @ 5% as the purchase table — do not mark a max of the two); the live SGOV yield next to them; and, for each case, ROI in two columns — **Bought for cash** / **Bought with mortgage** (mortgage terms stated: down %, rate, term). No Winter-Split column. The purchase row itself, on this page and in chat, is the 5-column table above — yields stay in Ask (STR% / LTR%), fair prices stay in STR @ 5% and LTR @ 5%.
4. **Cost segregation** table at the offer price — land, building basis, Year-1 deduction, Year-1 saving, Years 2–5 saving (from `housing-cost-segregation`).
5. **Проверки** — one line per check from §6, with status: annual carrying cost and total cash at closing; VHR permit; fire inspection; room-tax registration; business license; liens / tax status / recorder findings.
6. **Вывод** — 2–3 sentences: the fair investor price and its formula, the ceiling after the one-time tax saving, why the ask/offer is or is not выгодно для инвестора, the §280A consequence under the user's use, offer status (to whom, when, reply or none).
7. **Источники** — every source as a full visible URL (the URL itself as link text; the user re-checks the numbers themselves). This list is an index only: every number in sections 1–6 still links its source **inline**, in the same sentence or table cell (inline-links rule in `analyst-housing`). Computed values show their formula and inputs; unverified estimates are labeled.

Write via the Notion connector: fetch the page first, insert/update, fetch again and verify the tables and links landed before reporting done.

## 11. Watch jobs — memory discipline

- Every recurring search job owns ONE memory file in its own goal workspace (`<PRIVATE_WORKSPACE>/goals/<goal-slug>/hidden_files/memory.md`). Two jobs never share a file — purchase and rental watches have separate files, criteria, and contacted/rejected lists.
- Job body order: (1) read the memory file FIRST; (2) check Gmail/inbox for replies to open sent offers; (3) search listings on the locked Pure 12-month self-managed AirROI + verified LTR + flat/structure-based maintenance stack (never drift cost stacks between runs); (4) update the memory file LAST — new listings, contacted sellers/agents (never recontact), rejections with reasons, offers sent with prices and reply status.
- Report only deltas (new listing, price cut ≥ $10k, offer reply, watched item pending/sold) in the 5-column table + 2 lines. Nothing new = silence.
