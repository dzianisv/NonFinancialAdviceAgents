# Real Estate Deal Evaluation

Evaluate one property for sale and answer two questions in one pass. Is the price good and how much can be written off through cost segregation.

This is the entry-point skill for Den's property purchases. Related skills: `cost-segregation-evaluation` (the tax method — eligibility gates, land, material participation), `housing-listing-table` (rentals only — do not use its format for purchases).

## FIRST — establish the intended use, before any math (Den, Dec 18, 2026)

Ask / confirm how Den will use the property: **live-in base** (e.g. he lives there all winter), **pure rental**, or **split** (live some months, rent the rest). Every number downstream depends on it, and assuming rental-first was the Dec 18, 2026 Clubhouse/#A error. Three consequences are mandatory checks, not footnotes:

- **Personal use kills the STR tax play for that year.** If Den's personal use exceeds the greater of 14 days or 10% of fair-rental days, the unit is a "dwelling used as a home" (§280A) — the STR material-participation loophole does not apply and the Year-1 cost-seg loss cannot shelter W-2 income. A winter of living there (~90 days) is disqualifying, period. Score the Investment side under the actual use pattern: a tax vehicle Den lives in all winter is not a tax vehicle that year.
- **Live-in properties are judged against rent, not yield.** The comparison is the rent Den would otherwise pay for an equivalent place (pull the live same-complex rental listing) versus the cash carrying cost of owning (HOA + tax + insurance + maintenance). State the opportunity cost of the purchase cash separately — never blend it into the carrying cost to make owning look expensive; it applies equally to every alternative.
- **Income only counts for months he is not there.** A split-use property earns rent only in the months he is away; annualize honestly (e.g. STR in summer, his base in winter) instead of multiplying a peak-season month by 12.

## Notion property report — one page per finalist property (Den, Dec 20, 2026)

When Den asks for a report on a property (or names a Notion page for it), build/update a Notion page titled with the address (first built: "331 Tramway #9", https://app.notion.com/p/331-Tramway-9-43cac25eb49f8015a733f8c8873a297d). Exact structure, dense — tables and numbers, no prose essays:

1. **Данные (sources + seasonality), one short paragraph:** where the revenue figure comes from (source name, segment, period — e.g. Fairly, studio/1bd median, 12 months to Oct 2026, ADR, occupancy) and the seasonal split (winter $ and %, summer $ and %, shoulder $/mo), with the reason the peak months earn (ski / trails / lake) stated from the data, not assumed.
2. **Доход и расходы table:** gross, then every expense line itemized (HOA, utilities, VHR renewal, property tax with its year, platform fee, insurance, supplies, repairs reserve), net last. Estimates labeled "оценка".
3. **Доходность по цене table:** yield at ask, at our offer, and at the prices where it crosses 4% and 5%.
4. **Cost segregation table** at the offer price: land (Assessor), building basis, Year-1 deduction, Year-1 tax saving at Den's bracket, Years 2–5 saving.
5. **Вывод, 2–3 sentences:** the fair investor price and its formula (net ÷ target yield, target = live SGOV + illiquidity premium), the ceiling after the one-time tax saving, why the ask/offer is or is not выгодно для инвестора, the §280A consequence if Den lives there, and the offer status (sent to whom, when, reply or none).
6. **Источники — перепроверить:** every source as a **full visible URL** (the URL itself as the link text — Den, Dec 20, 2026: links hidden behind anchor text were rejected twice; he re-checks the numbers himself).

Write it through the Notion connector (`notion-cli`): fetch the page first, `insert_content` / `update_content`, then fetch again and verify the tables and links actually landed before reporting done.

## Den's standing filters — apply before any verdict (set Dec 18, 2026)

- **HOA stance (Den, Dec 18, 2026 — replaces the earlier hard filter the same day):** HOA is NOT a gate. Be critical about it, but accept it when the deal works. Judge every HOA on value: what the fee actually buys (utilities covered? insurance? snow? amenities Den will use?) versus what it costs per year, and price a bad HOA into the verdict and the offer — a fee that buys nothing (e.g. Snowdown $521/mo, no utilities) is a heavy negative; a fee that covers real services is a carrying cost like any other. Still verify coverage from the HOA/MLS, never from listing adjectives; "HOA not published" stays unverified and is flagged, not excluded.
- **View:** a base property needs a real view (lake view preferred). "No nice view from window" killed a rental for Den; it kills a purchase too.
- **VHR:** verify the parcel's neighborhood on the Douglas County GIS VHR layer (point query), never from listing text. Tahoe Village = open (196 of 358 remaining, Dec 18, 2026); Upper Kingsbury Multi-Family (incl. Summit Village) and Lake Village = full/waitlist = STR dead.
- **Money reporting:** state Den's available cash as ONE number. Never split a total by settlement/arrival dates.
- **Budget:** cash on hand is not a hard cap — Den can add a Robinhood margin loan. State the cash+margin split when a price needs it.

## Reporting table — the only format for purchase candidates (Den, Dec 18, 2026)

One table, only properties that make sense. Columns, in order:

| Property (address as a link to the listing) | Type | Rooms | Ask | HOA (amount + what it covers) | Makes sense at | Livable /10 | Investment /10 | Reasoning — why it fits or why not |

- **Every property in every report goes in this table — including a single new listing in a daily-watch delta (Den, Dec 20, 2026).** No prose-only property reports: the Dec 20 watch sent 416 Quaking Aspen as prose and Den had to ask for the table. One property = a one-row table. The Reasoning column states in plain words why the property is or is not a good fit — the catch goes there, never buried in text under the table.

- Scoring (revised Dec 18, 2026, twice — Den's final definition the same evening):
  1. **Gates first.** A property that has a dead STR when STR is the point of the purchase, or no acceptable view, is **capped at 4/10** in the affected score, with the gate named. (HOA is not a gate — see the HOA stance above; it is priced into the Investment score instead.)
  2. **Two scores, never one — Livable and Investment (Den, Dec 18, 2026):**
     - **Livable /10** — how good it is to actually live in: distance to the lake, distance to the ski resort, distance to grocery / daily needs, view, natural light, size and layout for a full season, condition, winter access. Proximity is measured, not vibes: state the distances the score rests on.
     - **Investment /10** — the price against what the property can rent for: net yield (NOI ÷ price) at the makes-sense price and at the ask, STR legality (VHR) as it affects rent, HOA drag priced in, segment trend, and the cost-seg tax mechanics under the actual use pattern (§280A — a live-in year traps the losses; say so in the verdict, it does not change the rent math).
     Score each from the evidence in this skill (sold comps, GIS VHR check, Assessor land, HOA coverage, live rent listings). A property may win one job and lose the other — report both; the #9 lesson was that "one property does both jobs" is how a value trap gets bought.
  3. **Achievability tag** next to every offer price: **Likely** (seller cutting / long DOM / distress signals), **Anchor** (fresh listing or anchored seller — the offer plants a number, acceptance unlikely now), **Distress-only** (only a forced process — foreclosure, estate, divorce — plausibly reaches the price). Base the tag on DOM, price-cut history, and seller signals, and state them.
  Sort by the score relevant to Den's stated purpose for that search. When no property clears the gates above 4, say the field is empty and score the rent-instead option too when it beats the field.

- Type is spelled out in plain words: House (detached, own land) / Townhome / Condo. Never leave the reader guessing which it is.
- HOA is a column, never a footnote: amount per month plus what it covers, and "no utilities" stated plainly when true.
- "Makes sense at" is the offer price from the offer method below — not the ask.
- Properties that fail get one line under the table naming the reason they are out. Do not pad the table with inventory.
- **Honesty check before sending:** re-test every row against the standing filters. If a row only survives via an exception or a seller capitulation, say so in its verdict cell. A shortlist Den has to correct is a failed report (Dec 18, 2026: a 3-row "makes sense" table where 2 rows quietly violated his own stated filters).

## When STR is dead — the "earns nothing" test and the yield-derived price (Den, Dec 18, 2026, from 200 Clubhouse)

A property with no obtainable VHR permit earns long-term and mid-term rent — never nightly rent. Test it before calling it an investment:

- Net yield = (market rent × 12 − HOA/yr − tax − insurance − vacancy/maintenance) ÷ price. Compare against the risk-free hurdle **looked up live at evaluation time** — SGOV current yield was **3.62%** on Dec 18, 2026 (30-day SEC 3.98%); quoting a stale "4–5%" from memory was a Dec 18 error Den caught. Target yield for "makes sense" = live SGOV + ~1–1.4 pts illiquidity/risk premium (≈5% at Dec 2026 rates). A net yield at or below SGOV itself means the property pays savings-account money for landlord risk.
- **Check the mid-term channel before declaring it dead (correction, Dec 18, 2026):** VHR permits govern stays under 28 days. **28+ day rentals (ski leases, travel-nurse, Furnished Finder) need no VHR permit** and pay more than plain long-term rent — in Lake Village, same-street evidence Dec 2026: $2,800/mo long-term (195 Clubhouse, identical floorplan) vs $3,100/mo for a 28+ day ski lease (201 Clubhouse). Use real same-complex rental listings for the rent input, never the Rent Zestimate alone. Use ~15% vacancy for mid-term, ~10% for long-term.
- **Cost segregation does not rescue it:** without STR, the material-participation shortcut (Reg. §1.469-5T) does not apply, so the Year-1 losses are passive — they cannot shelter Den's W-2 income now (they suspend and release at sale or against later passive income: deferred, not destroyed). A dead STR still kills the immediate tax play.
- **Makes-sense price = NOI ÷ target yield** (use 5%: risk-free + illiquidity premium). State both prices when they differ: the investment price (yield-derived) and the lifestyle/base price (comp-derived). Worked example, 200 Clubhouse Dec 18, 2026 (corrected same day after checking actual rentals): blended MTR/LTR rent ≈ $3,000/mo → NOI ≈ $21–22k after $652/mo HOA, tax, insurance, vacancy → investment price ≈ **$440–470k** vs $599k ask; base price ≈ $575–590k from comps. Same house, two prices, two different purchases. Also run the own-vs-rent check: the identical unit next door rents for $2,800/mo ($33.6k/yr) vs ~$42k/yr all-in cost of owning at ask — renting wins at ask.
- **Price cuts:** read them as market evidence, not seller biography — DOM with no pending status plus step cuts = the ask was above what buyers will pay; state the inference as inference and name the DOM/cut pattern as the proof.

## Offer method (Den, Dec 18, 2026)

- Fair value = sold-comp model and sold-median $/sqft (both, from the comps section below), midpoint when they disagree.
- Opening offer = fair value − 12 months of expected decline at the segment's measured pace (Tahoe Village condos −5%/yr base, Dec 2026) − a risk margin for credit widening (mortgage ~7%+).
- State the walk-away price with every offer: paying above today's fair value pre-pays the decline.
- Fresh listings (<30 DOM) rarely accept a full decline-adjusted offer — say so; the offer is an anchor.
- Structure Den prefers: seller pays all closing costs on the settlement statement, price grossed up so the seller nets the same. No side payments outside escrow.
- Cash + unrepresented buyer (no buyer-agent commission, ~2.5%) is a stated lever in every negotiation.

## Collect the listing facts first

- **Links: verbatim only.** Every listing link in a report must be copied exactly from a search/listing tool result. Never construct a URL or guess an ID (Zillow zpid, MLS page slug) from the address or from a neighboring unit's ID — a guessed zpid renders as a wrong or off-market property and Den reads it as the property being gone (Dec 18, 2026: four wrong zpids in one evening, incl. a sibling-guessed +1). If no verbatim URL exists for a property, link the MLS search/category page that lists it, or give the address unlinked.
- Record the address, subdivision, beds, baths, square feet, year built, and lot size.
- Record the asking price, the price history, and the days on market.
- Record the Zestimate and the Redfin estimate with their ranges when available.
- Record HOA dues, HOA name, parking, and whether the unit is furnished.
- Open the official Douglas County Assessor parcel page for the exact APN and record land, building, extra features, and taxable value from the 2026 column. Portal: https://douglasnv-search.gsacorp.io/ — parcel URL: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes>
- Verify Land + Building + Extra Features = Taxable Value on that page. Do not quote a land number from memory, a listing, or a flat percentage.
- Record whether the listing states short term rental permits are available.
- Open the listing photos and note window orientation, natural light, view, and condition.
- Do not treat listing text alone as proof of light, condition, or permit status.

## Judge the price against comps — sold prices only, how to look them up

- Never judge price from asking prices, Zestimate, or a listing's price history alone. The verdict is anchored on verified sold transactions.
- How to look up sold prices, in order:
  1. Zillow Sold / Redfin Sold / Realtor Sold filter for the subdivision, last 12 months. Open each listing and read its Price history — the row marked Sold, with sold date and sold price.
  2. realestatetahoe.com MLS pages — Status Closed, Sold Date, Sold Price, Price/Sq Ft, MLS number, APN. This is the MLS closed-sale record.
  3. Douglas County Assessor parcel page for the APN — deed / transfer record confirms the sale. Portal: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes>
  4. Same-unit price history — a unit that sold before (e.g. 331 Tramway Dr #9 sold Oct 2025 $319,000) is a comp for itself.
- Record every comp with address, sold date, sold price, sqft, beds/baths, year built, $/sqft (= sold price ÷ sqft, recompute it, do not copy a site's $/sqft), list price if known, sale-to-list %, MLS number, APN, and the source URL opened.
- Use only comps you opened live. Do not invent a sold price, date, or comp. If the sold sample is small (n<10), say so and give the sold $/sqft median and range instead of a precise verdict.
- Compute sold $/sqft median, mean, and range. Tahoe Village, Dec 2025–Dec 2026, n=11: median $476/sqft, mean $492, range $406–$625, median sold price $390,000, sale-to-list median 94.4%. Asking median $581/sqft was +22% above sold median — asking prices are set off each other, not off transactions.
- Fit the price model on sold prices only: price = intercept + coefficient × sqft (Tahoe Village sold fit: $120,131 + $334.95 × sqft, R²=0.696, RMSE $36,923). Sqft is the only significant driver at n=11; beds, age, baths, HOA, DOM, brightness are not testable on sold records. Keep an asking-only fit only as a comparison — never as the verdict.
- Verdict bands vs the sold model: good = asking >5% below sold-implied price; fair = within ±5%; overpriced = >5% above. Treat fair as "within noise" — leave-one-out error on sold data is −13% to +23%.
- Flag extrapolations: a unit smaller than the smallest sold comp or larger than the largest sold comp is out of range — say so, do not hide it.

## Compute total cost

- Add the asking price, estimated closing costs, and the VHR permit fee.
- Add the fire inspection fee for a Tahoe Township short term rental.
- Add furniture cost when the unit is sold unfurnished.
- Add annual HOA dues, property tax, insurance, and the 14 percent room tax plus 5 dollars per room per night when rented.
- Show monthly carrying cost with HOA, tax, insurance, and mortgage at the stated rate.
- Show total cash needed at closing with down payment plus closing costs plus furniture plus permit fees.
- Compare total cost to the user budget before calling a deal good.

## Check short term rental viability — and how to look up VHR permits

- Confirm the unit is in a zone that allows rentals of 28 days or less.
- Confirm the HOA and CC&Rs allow short term rental use.
- How to look up VHR permits — do this for every property, online, before any offer:
  1. Open the Douglas County VHR page: https://www.douglascountynv.gov/GOVERNMENT/departments/community-development/vacation-home-rentals/apply-permitting-process-for-new-vhr — find "Search a Geographic Map of VHRs", the interactive VHR map. Search by address or APN and read the neighborhood, its density, and the permit status for that exact parcel, in real time.
  2. Open the county VHR Waitlist page (linked from the same VHR page) — the fastest way to see which neighborhoods are full / at cap today.
  3. Record, with the date checked: neighborhood name, cap (allowed permits), issued, open (cap − issued), Zone Green / Red, and whether this parcel has a STR permit on file. Example, Dec 1 2026 snapshot: Tahoe Village 358 allowed / ~161 used / ~196 open; Lake Village 50 allowed / 49 issued / 1 open; Tahoe Beach Club 14 allowed / 14 issued / 0 open, waitlist only. A snapshot is not live — always re-check the map on the day of the verdict.
  4. Do not take a permit from listing text alone. "STR permits available" in a listing is a claim — verify it on the county map. If the map is unclear, call Douglas County Community Development to confirm that exact parcel.
  5. A VHR permit does not transfer with a sale. The new owner must apply. State this in every verdict.
  6. **MANDATORY — the mid-term check (added Dec 18, 2026 after the 200 Clubhouse miss, where "STR dead" was wrongly reported as "earns nothing"):** VHR rules govern stays under 28 days only. Before ANY income conclusion on a VHR-capped property, pull live rental listings in the same complex/street for (a) long-term rent and (b) 28+ day rentals — ski leases, Furnished Finder, travel-nurse housing, Zumper/Zillow lease listings. The 28+ day channel is legal without a permit and usually pays 10–20% above long-term rent in season. An "earns nothing" or "no rental income" verdict without this check is a failed report — the check is part of the VHR step, not an optional follow-up.
  6. To apply: OPAL online portal only, since Mar 23 2026 — all new permits and renewals go through OPAL. A passing Tahoe Douglas Fire life-safety inspection is required before approval — book it at (775) 588-3591, appointments can take up to 60 days, fees paid at scheduling.
- Put the permit result in the table: VHR open count for the neighborhood (cap / issued / open, date checked), VHR status for this parcel (Allowed / At cap / Waitlist / Unverified), and whether a permit is obtainable for a new buyer (Yes / No). If permits are not free — at cap or waitlist — say so plainly and do not call the property STR-eligible for a new buyer, even if the HOA allows STR in principle. Tahoe Beach Club is the proof: HOA allows STR, but 14/14 permits issued, so no new STR.
- If the permit is the last one left in the neighborhood (e.g. Lake Village 1 open), flag it as a permit race: the permit must be won after closing, it can be taken before closing, and the deal is not STR-safe until the county confirms it live.
- Estimate gross rent from comparable Airbnb and Vrbo listings nearby with similar beds and baths.
- Use occupancy and nightly rate from those comps and state the source.
- Subtract cleaning, management, platform fees, utilities, HOA, tax, and insurance to get net operating income.
- Compute the cap rate as net operating income divided by total cost.
- Treat a cap rate above the local STR median as strong and below it as weak.
- Flag a property with no STR income history as unproven on income.

## STR income tables — itemized or they do not ship (Den, Dec 19, 2026 — the #9 error)

The Dec 18, 2026 #9 table said gross ~$26,500 → net ~$10,200 with only the HOA line shown; the other ~$10,000 was a lumped allowance Den could not audit ("where did you lose 10k?"). The rebuild found two errors: gross was above the 1bd median, and the VHR permit renewal (~$1,842/yr) was missing entirely. Real net: ~$8,100. Rules so this never recurs:

- **Every income table is fully itemized.** Gross minus each named expense line equals net — no lumped "operating costs" line, ever. Any line that cannot be sourced is labeled "estimate" with its basis stated. A net figure quoted without the itemized lines behind it is a failed report.
- **Gross = the segment median for the unit's size class** (studio/1bd, 2bd, …) in that market, from a named source with its data date (Fairly / AirROI / Rabbu size-segment tables). Never the all-listing market average — in Stateline it is dominated by large houses ($48,366 all-listing vs $23,210 studio/1bd median, Oct 2026). Never present a top-quartile figure as typical. State ADR, occupancy, and the segment range next to the gross.
- **Mandatory expense lines — none optional:** HOA (verified figure); property tax (the actual bill — Assessor / MLS tax history, not an estimate); **VHR permit renewal at the current county fee schedule** (Tier 2 renewal was $1,601.60, +15% from Nov 1, 2026 → ~$1,842/yr — fees change, look the schedule up, never carry last year's number); utilities split by who actually pays them (from the verified HOA coverage); platform fee %; insurance; supplies/linen; repairs reserve. Cleaning fee and room tax (14% + $5/night) are guest-paid pass-throughs: show them as $0 lines so the reader sees they were considered, not forgotten.
- **Arithmetic check before presenting:** recompute gross − Σ lines = net, and yield = net ÷ price at the ask AND at the offer price. If Den asks where any dollar went, the table itself must answer line by line.
- **Offers inherit the table.** Any offer price or walk-away derived from a net figure is only as good as that table: if a rebuild moves net by >10%, every live offer and walk-away based on the old net is re-flagged to Den the same day with the new math (Dec 19, 2026: #9's strict investor price fell $205k → ~$161k on the rebuild).

## Apply cost segregation

- Follow the cost segregation evaluation skill for the full method.
- Start with purchase price plus capitalized closing costs and subtract land value.
- Treat the remaining building basis as 27.5 year property by default.
- Use 20 to 30 percent of depreciable basis as a screening range for a furnished short term rental condo.
- Do not present the screening range as a filed deduction.
- Multiply bonus eligible basis by the bonus percentage for the placed in service year.
- Add first year 27.5 year depreciation on the remaining building basis.
- Apply the mid month convention to that regular depreciation.
- Use 0.5 months of regular depreciation when placed in service in December and 1.5 months when placed in service in November.
- Do not use a full year of regular depreciation for a December purchase.
- Show the year one deduction as a range with low and high screening percentages.
- Multiply the deduction by the marginal federal rate to get the tax saving range.
- Subtract the study fee and any CPA fee to get net saving.
- Check the eligibility gates from the cost segregation skill before quoting any saving.
- Check average stay of 7 days or less and material participation under Reg. §1.469-5T(a) — any one of seven tests, not only >100 hours; the substantially-all test can pass with under 100 hours if the taxpayer does substantially all the work himself. Hours count only in the same tax year as the loss.
- Check placed in service timing against the December 31 deadline and the VHR permit timeline.
- Treat the saving as deferred when material participation fails.
- Flag depreciation recapture on a later sale.

## Run the assessment table

- Build one table row per property when the user asks for a comparison.
- Use the user marginal rate for the tax saving column and state the rate in the table title.
- Use 35 percent when the user states a 35 percent tax rate.
- Use the assessor land dollar value for the exact APN from the Douglas County Assessor parcel record, opened live. Portal: https://douglasnv-search.gsacorp.io/
- Do not use a flat 10 percent land share. That was wrong. Tahoe Village assessor land in 2026, verified Dec 10 2026: 120,000 dollars for 754 Boulder Suite 2 (https://douglasnv-search.gsacorp.io/parcel/131930512007) and 313 Tramway 19 (https://douglasnv-search.gsacorp.io/parcel/131930520020), 170,000 dollars for 317 Quaking Aspen 6 (https://douglasnv-search.gsacorp.io/parcel/131930540006), 240,000 dollars for 495 Tramway 7 (https://douglasnv-search.gsacorp.io/parcel/131930710007), and 290,000 dollars for 754 Milky Way B (https://douglasnv-search.gsacorp.io/parcel/131930612002).
- Do not allocate by land / taxable ratio. Assessor building is depreciated replacement cost, so the ratio understates basis.
- Compute depreciable basis as price minus that land dollar value.
- Flag the deal as land heavy when land is more than 40 percent of price.
- Compute bonus deduction low as depreciable basis times 20 percent and high as depreciable basis times 30 percent.
- Compute tax saving low as bonus deduction low times the marginal rate and high as bonus deduction high times the marginal rate.
- Add first year 27.5 year depreciation on the remaining basis to the bonus deduction to get total year one deduction.
- Show total tax saving including that regular depreciation in a separate column when the user asks for total saving.
- Subtract the study fee from the tax saving to get net saving and show the fee used.
- Include price per square foot and the price verdict in the same table.
- Include beds, baths, and square feet in the same table.
- Always add these columns to the comparison table, for every property: sold $/sqft median used, sold-implied price from the sold model, ask vs sold-implied %, price verdict (good / fair / overpriced), VHR permits open in the neighborhood (cap / issued / open, with the date checked), VHR status for this parcel, and permit obtainable for a new buyer (Yes / No). No table ships without the sold-price columns and the permit columns.
- Sort the table by net tax saving descending unless the user asks for a different sort.
- State the assumptions under the table in one line with land share, segregated range, bonus percentage, and tax rate.
- Do not present the table values as a filed deduction.

## Check the Tahoe Village case

- Confirm the unit is in Tahoe Village in Stateline Nevada in Douglas County Tahoe Township.
- Confirm the VHR density limit is 40 percent in Tahoe Village versus 15 percent elsewhere in the township.
- Check the current open VHR count on the Douglas County VHR map before making an offer.
- Treat about 196 open spots out of 358 allowed as of December 1 2026 as a snapshot that can change.
- Require a fire and life safety inspection by Tahoe Douglas Fire before the OPAL application can be approved.
- Check east facing or westerly sunny exposure and extra windows when the user asks for bright rooms.
- Check proximity to Stagecoach Lodge or Boulder Lodge and shuttle access as rental value factors.
- Check pool, spa, clubhouse, elevator, and parking as rental value factors.

## Present the verdict

- Lead with a one line verdict of good price, fair price, or overpriced with the comp median behind it.
- Give the assessment table from the assessment table section when the user asks for a comparison.
- Give asking price, price per square foot, comp median price per square foot, and Zestimate range.
- Give total cash needed at closing and monthly carrying cost.
- Give the year one cost segregation deduction as a range and the net tax saving as a range.
- Give the single largest price risk and the single largest tax risk.
- Name the next check that would change the verdict such as an appraisal, a study, or the VHR map.
- State clearly that a cost segregation study, an appraisal, and a CPA review are required before filing or making an offer.
- Link the listing, the comps, and the county VHR source for every property specific claim.

## Recurring watch jobs — memory discipline (Den, Dec 18, 2026)

- Every recurring property-search job (purchase watch, rental watch) owns ONE memory file in its own goal workspace: `~/workspace/goals/<goal-slug>/hidden_files/memory.md`. Two jobs never share a file — the rental watch and the purchase watch have separate files, separate criteria, separate contacted/rejected lists (Den caught the mixing risk explicitly, Dec 18, 2026).
- The job body must instruct, in this order: (1) read the memory file FIRST, before searching; (2) run the search; (3) update the memory file LAST with what changed — new listings seen, properties contacted (never recontact), properties rejected and why, offers sent and at what price.
- The memory file holds: current criteria, dead/rejected properties with the reason, contacted sellers/agents with dates, offers outstanding. Keep it pruned — it is a working list, not a log.
- Report only deltas (new listing, price cut ≥ $10k, reply to an offer, watched item pending/sold). Nothing new = silence.

## Sending an investor-price offer (Den, Dec 18, 2026)

- When the offer is far below ask, put the math in the email: the rent evidence, the NOI, the target yield, the live risk-free rate. A priced offer reads as analysis; a bare low number reads as a lowball and gets ignored.
- State in every offer: cash, no financing contingency, close time (21 days), buyer unrepresented (no buyer-agent commission), proof of funds on request. Never state the walk-away price in the email.
- Check the MLS special listing condition before offering (standard / short sale / pre-foreclosure / estate): a short sale means the lender decides and the timeline stretches — it changes the achievability tag and the expected close.
- Record every sent offer in the watch job's memory file the same day (property, price, agent, date) so no job or session ever re-sends or contradicts it.
- **Per-unit math check before any offer is sent (Dec 18, 2026 — the #10 error):** recompute the model value and the cost-seg saving from THIS unit's own sqft, beds, and land value, and cross-check against a same-size live listing in the same complex. Never carry numbers from a different unit — a 1bd's math was nearly used to price a 360sf studio at $250k when its own model said $241k and a same-size unit listed at $214,900. If the two checks disagree by more than ~10%, stop and reconcile before sending.
- **Standing delegation (Den, Dec 18, 2026 — "act as owner, act as my realtor"):** offers at or below the makes-sense price, built by this skill's method, may be sent under Den's delegation without asking per-offer. What still goes to Den: any counter above the walk-away, accepting a counter, signing a contract, and any deposit or payment. Report each sent offer to Den the same day with price, agent, and walk-away.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Douglas County Assessor parcel search, official land / building / taxable values: https://douglasnv-search.gsacorp.io/
- Parcel pages, direct links: https://douglasnv-search.gsacorp.io/parcel/131930710007, https://douglasnv-search.gsacorp.io/parcel/131930540006, https://douglasnv-search.gsacorp.io/parcel/131930512007, https://douglasnv-search.gsacorp.io/parcel/131930612002, https://douglasnv-search.gsacorp.io/parcel/131930520020
- Listings: https://www.zillow.com/homedetails/495-Tramway-Dr-7-Stateline-NV-89449/7247324_zpid/, https://www.zillow.com/homedetails/754-Boulder-Ct-SUITE-2-Stateline-NV-89449/7247277_zpid/, https://www.zillow.com/homedetails/754-Milky-Way-Ct-B-Stateline-NV-89449/7247243_zpid/, https://www.zillow.com/homedetails/313-Tramway-Dr-19-Stateline-NV-89449/7247134_zpid/
- Use Zillow, Redfin, and Realtor for listings, price history, estimates, and sold comps.
- Use Douglas County VHR permit pages and the interactive VHR map for Tahoe Township availability.
- Use Airbnb and Vrbo for short term rental rate and occupancy comps.
- Search results find sources. They never confirm price, availability, permit status, or a completed tax filing. Open the assessor parcel page itself and cite its land, building, and taxable lines before quoting any land number.
