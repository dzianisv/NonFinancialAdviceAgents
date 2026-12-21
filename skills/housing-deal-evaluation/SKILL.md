# Housing Deal Evaluation

Evaluate one property for sale: is the price right, what does it earn, what should we offer. Entry point is `analyst-housing` (routing, evidence rule, validation checklist). Tax method: `housing-cost-segregation`. Market numbers: `analyst-housing/data/tahoe.md` — read it before any evaluation; figures older than its freshness limits get re-fetched, never quoted stale.

## 1. Intended use — before any math

Confirm how Den will use the property: **live-in base**, **pure rental**, or **split**. Everything downstream depends on it.

- **Personal use over the §280A limit** (greater of 14 days or 10% of fair-rental days) makes the unit a home for that year: the STR material-participation loophole does not apply and the Year-1 cost-seg loss cannot shelter W-2 income. A winter of living there (~90 days) is disqualifying, period.
- **Live-in properties are judged against rent**, not yield: the rent Den would otherwise pay for an equivalent place (live same-complex rental listing) vs the cash carrying cost of owning (HOA + tax + insurance + maintenance). State the opportunity cost of the purchase cash separately — never blend it in.
- **Income counts only for months he is away.** Annualize honestly; never multiply a peak month by 12.

## 2. Standing filters

- **HOA is not a gate.** Judge it on value — what the fee buys (utilities? insurance? snow?) vs its yearly cost — and price a bad HOA into the verdict and the offer. Verify coverage from HOA/MLS documents, never listing adjectives. "HOA not published" = unverified, flagged, not excluded.
- **View:** a base property needs a real view (lake view preferred). No nice view from the window kills a purchase.
- **VHR:** verify the parcel's neighborhood on the Douglas County GIS layer (registry in `analyst-housing`), never from listing text.
- **Money:** Den's available cash is stated as ONE number, never split by settlement dates. Cash is not a hard cap — a Robinhood margin loan can extend it; state the cash+margin split when a price needs it.

## 3. Collect the facts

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

1. GIS point query for the parcel (endpoint in `analyst-housing` registry): record neighborhood, cap, issued, open, with the date checked. Cross-check the county Waitlist page for full neighborhoods.
2. A permit does **not** transfer with a sale; the new owner applies via OPAL after a Tahoe Douglas Fire inspection. State this in every verdict.
3. One permit left in the neighborhood = a **permit race** — flag it; the deal is not STR-safe until the county confirms.
4. HOA allowing STR means nothing when the county cap is full — report county status, not HOA permission.
5. **Mid-term check is mandatory:** VHR governs stays under 28 days only. Before any income conclusion on a capped property, pull live same-complex listings for long-term rent AND 28+ day rentals (ski leases, Furnished Finder, travel-nurse). An "earns nothing" verdict without this check is a failed report. Use real listings for the rent input, never the Rent Zestimate alone; vacancy ~15% mid-term, ~10% long-term.

## 6. Carrying cost, licenses, liens — computed and checked for every finalist

- **Carrying cost (computed, never estimated as a lump):** annual HOA + property tax (actual bill) + insurance (HO-6/landlord quote or labeled estimate) + maintenance reserve + owner-paid utilities = **annual carrying cost**, stated per year and per month. One-time cash at closing stated separately: price + closing costs + new VHR permit fee + fire inspection + furniture when unfurnished = **total cash at closing**. Both figures appear in every report.
- **Licenses and permits — check each, report status per item:** VHR permit (§5); fire life-safety inspection; **room-tax registration** — in Douglas County the 14% + $5/night room tax is NOT collected by Airbnb; the owner registers and files monthly with the county's administrator (HdL); Nevada state business license when the rental is operated as a business/LLC; HOA rental registration when the CC&Rs require one. Verify the current list on the county VHR page (registry in `analyst-housing`) — never from memory.
- **Liens and title issues — check before any offer:** MLS special listing condition (standard / short sale / pre-foreclosure / estate); Assessor tax status (current or delinquent); County Recorder index search on the parcel and seller name (deeds, liens, judgments, lis pendens); HOA lien and special-assessment risk on older complexes (ask for the HOA resale/estoppel package at contract). A preliminary title report from the title company closes the check at contract stage — the public checks above are the screen, not the guarantee. Findings go in the report (§10), not in chat memory.

## 7. Income — itemized or it does not ship

- **Gross = the size-segment median** (studio/1bd, 2bd…) from a named source with its data date (data file). Never the all-listing market average, never a top-quartile figure as typical. State ADR, occupancy, and the segment range next to the gross. When an exact-address estimate exists (AirROI calculator / Fairly for the specific property), pull it too — if it disagrees with the segment median by >15%, reconcile before quoting either.
- **Every expense line named; gross − Σ lines = net.** Mandatory lines: HOA (verified), property tax (actual bill), VHR renewal at the **current** county fee schedule, utilities split by who pays (from verified HOA coverage), platform fee %, insurance, supplies/linen, repairs reserve. Cleaning fee and room tax (14% + $5/night) are guest-paid pass-throughs — show them as $0 lines so they read as considered, not forgotten. Unsourced lines are labeled "estimate" with their basis.
- Recompute the arithmetic before presenting; state yield at the ask AND at the offer price.
- **STR-dead pricing:** makes-sense price = NOI ÷ target yield (target = live SGOV + ~1–1.4 pts, in the data file). When the yield price and the comp price differ, state both — investment price and base price are two different purchases. Also run own-vs-rent: identical unit's rent vs all-in owning cost at ask.
- Cost segregation does not rescue a dead STR: without STR the Year-1 loss is passive (deferred to sale or later passive income), it cannot shelter W-2 now.
- **Offers inherit the table:** if a rebuild moves net >10%, every live offer and walk-away built on the old net is re-flagged to Den the same day with the new math.
- **ROI comparison — mandatory for every finalist, three ways:** (1) net yield at the offer price vs the **live SGOV yield** (data file, same-day) side by side — a property yielding at or below SGOV pays savings-account money for landlord risk; (2) **Bought for cash:** ROI = net ÷ total cash in (price + closing + one-time fees); (3) **Bought with mortgage:** state the terms used (down %, rate, term — a live quote or a labeled assumption, never an unnamed number), ROI = (net − annual debt service) ÷ cash in (down payment + closing + fees). When the mortgage rate exceeds the net yield, leverage lowers ROI — say so plainly (negative leverage); Den's default is cash, the mortgage column exists to price the option, not to recommend it.

## 8. Cost segregation — pointer

Basis = price + capitalized closing costs − Assessor land for the exact APN. Land >40% of price = land-heavy, flag it. The deduction, saving range, and eligibility gates come from `housing-cost-segregation` — run it and quote its output; never re-derive the tax math here, and never present a screening range as a filed deduction.

## 9. Offer method

- Fair value = sold-comp model and sold-median $/sqft, midpoint when they disagree.
- Opening offer = fair value − 12 months of expected decline at the segment's measured pace (data file) − a risk margin. Walk-away stated with every offer; paying above today's fair value pre-pays the decline.
- Fresh listings (<30 DOM) rarely accept a full decline-adjusted offer — the offer is an anchor; tag it.
- Preferred structure: seller pays closing costs on the settlement statement, price grossed up so the seller nets the same. No side payments outside escrow. Cash + unrepresented buyer (no ~2.5% buyer-agent commission) is a stated lever.
- **Per-unit math check before sending:** recompute model value and cost-seg saving from THIS unit's sqft, beds, and land; cross-check a same-size live listing in the same complex. Disagreement >10% → stop and reconcile.
- **Investor-price offers carry the math in the email:** rent evidence, NOI, target yield, live risk-free rate. State: cash, no financing contingency, 21-day close, unrepresented, proof of funds on request. Never state the walk-away in the email. Check the MLS special listing condition first (short sale / pre-foreclosure / estate changes the timeline and the achievability tag).
- **Standing delegation:** offers at or below the makes-sense price, built by this method, may be sent without asking per-offer. To Den: any counter above walk-away, accepting a counter, signing a contract, any deposit/payment. Report each sent offer the same day (price, agent, walk-away) and record it in the watch job's memory file the same day.

## 10. Reporting

**Chat — one table, only properties that make sense:**

| Property (address as a link to the listing) | Type | Rooms | Ask | HOA (amount + what it covers) | Makes sense at | Livable /10 | Investment /10 | Reasoning — why it fits or why not |

- Every property in every report goes in this table — including a single new listing in a watch delta. No prose-only property reports. Properties that fail get one line under the table naming why they are out.
- Type spelled out: House / Townhome / Condo. Rooms = bd/ba + sqft. The catch lives in the Reasoning cell, never buried in text under the table.
- **Two prices, always labeled (Dec 20, 2026 — the #9 confusion):** when a property is evaluated for Den's own use, the Makes-sense cell shows BOTH prices with their labels — "Investment $161–200k / Base $250k" — never one bare number. The bare phrase "makes sense" without its basis is banned in tables, chat, and memory files. A price Den himself named is recorded as "Den's target," never merged into or substituted for the computed price; when the two differ, both appear and the Reasoning cell says which job the recommendation follows.
- **Never reverse-fit math to a number Den tosses out (Dec 20, 2026 — the $250k failure):** a round number in a chat message ("would be nice to get it for 250k") is a wish, not a priced decision — Den relies on this skill for pricing. Compute independently, report the computed price and the gap to his number plainly, and never construct a justification that lands on his figure or record a rationale he did not state. Attributing Muse's math to Den as his "target" is a falsified record.
- **Gates first:** dead STR (when STR is the point) or no acceptable view caps the affected score at 4/10, gate named. HOA is not a gate — it is priced into Investment.
- **Livable /10:** distance to lake, ski resort, grocery/daily needs (state the distances), view, natural light, size/layout for a full season, condition, winter access.
- **Investment /10:** net yield at makes-sense price and at ask, STR legality, HOA drag, segment trend, cost-seg mechanics under the actual use pattern (§280A stated in the verdict).
- **Achievability tag** on every offer price: Likely (cutting / long DOM / distress) / Anchor (fresh or anchored seller) / Distress-only (foreclosure, estate, divorce). State the DOM and cut history behind the tag.
- Sort by the score matching Den's stated purpose. When nothing clears the gates above 4, say the field is empty — and score the rent-instead option when it beats the field.
- **Honesty check:** re-test every row against the standing filters before sending. A row that survives only via an exception or seller capitulation says so in its Reasoning cell. A shortlist Den has to correct is a failed report.

**Notion report — one page per finalist** (first built: "331 Tramway #9", https://app.notion.com/p/331-Tramway-9-43cac25eb49f8015a733f8c8873a297d), dense, tables only:

1. **Данные** — one short paragraph: revenue source, segment, period, ADR, occupancy; the seasonal split (winter $/%, summer $/%, shoulder $/mo) with the demand reason the data shows.
2. **Доход и расходы** table — the itemized table from §7.
3. **Доходность и сравнение** table — yield at ask, at our offer, at the 4% and 5% prices; the live SGOV yield next to them; and ROI in two columns — **Bought for cash** / **Bought with mortgage** (mortgage terms stated: down %, rate, term).
4. **Cost segregation** table at the offer price — land, building basis, Year-1 deduction, Year-1 saving, Years 2–5 saving (from `housing-cost-segregation`).
5. **Проверки** — one line per check from §6, with status: annual carrying cost and total cash at closing; VHR permit; fire inspection; room-tax registration; business license; liens / tax status / recorder findings.
6. **Вывод** — 2–3 sentences: the fair investor price and its formula, the ceiling after the one-time tax saving, why the ask/offer is or is not выгодно для инвестора, the §280A consequence under Den's use, offer status (to whom, when, reply or none).
7. **Источники** — every source as a full visible URL (the URL itself as link text; Den re-checks the numbers himself). This list is an index only: every number in sections 1–6 still links its source **inline**, in the same sentence or table cell (inline-links rule in `analyst-housing`). Computed values show their formula and inputs; unverified estimates are labeled.

Write via the Notion connector: fetch the page first, insert/update, fetch again and verify the tables and links landed before reporting done.

## 11. Watch jobs — memory discipline

- Every recurring search job owns ONE memory file in its own goal workspace (`~/workspace/goals/<goal-slug>/hidden_files/memory.md`). Two jobs never share a file — purchase and rental watches have separate files, criteria, and contacted/rejected lists.
- Job body order: (1) read the memory file FIRST; (2) search; (3) update the memory file LAST — new listings, contacted sellers/agents (never recontact), rejections with reasons, offers sent with prices.
- Report only deltas (new listing, price cut ≥ $10k, offer reply, watched item pending/sold). Nothing new = silence.
