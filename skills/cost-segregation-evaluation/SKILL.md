# Cost Segregation Evaluation

Evaluate whether a short term rental purchase earns a first year bonus depreciation deduction through cost segregation and how large that deduction can be.

Entry point for property purchases is `housing-deal-evaluation` (hub: `analyst-housing`) — it owns Den's standing criteria (HOA stance — critical but not a gate, view, VHR-GIS check), the 5-column purchase table (`Address | Ask (STR% / LTR%) | STR @ 5% | LTR @ 5% | Reasoning`: the Ask cell is the linked live price plus net yields at that ask; STR @ 5% and LTR @ 5% are the Pure 12-month STR and 12-month LTR fair prices plus `(fair_price − ask) / ask` (e.g. `~$318k (−36%)`, `~$602k (+20%)`), `None` when that case's NOI ≤ 0, and never a yield), and the offer method. This skill is the tax method it calls.

## Check the eligibility gates first

- Confirm the property is residential rental property held for short term rental use.
- Confirm the average stay is 7 days or less for the tax year.
- Confirm the taxpayer meets material participation under Section 469, Reg. §1.469-5T(a): seven tests, passing ANY ONE is enough — 100 hours is NOT the only test.
- Use the 100 hour test when the taxpayer works more than 100 hours on the rental in the year and works more than any other person including a manager or cleaner.
- Use the 500 hour test when the taxpayer works more than 500 hours on the rental in the year.
- Use the substantially-all test when the taxpayer does substantially all the work on the rental himself, with no minimum hour count — this can pass with under 100 hours, but fails if a manager/cleaner does most of the work.
- Count hours only in the same tax year as the loss. Hours in 2027 do not make a 2026 loss non-passive.
- Treat a loss as passive and suspended against W-2 income when no test is met in that year; it carries forward to future passive income or sale, it does not disappear.
- Confirm the property was placed in service in the tax year claimed.
- Treat placed in service as ready and available for rental use with furniture in place and a live listing at market rent.
- Do not treat a signed purchase contract or a closed purchase alone as placed in service.
- Confirm the short term rental permit is in hand or can be issued before the listing goes live.
- Confirm the HOA and CC&Rs allow rentals of 28 days or less.
- Confirm the property was acquired after January 19 2025 for 100 percent bonus under current law.
- Check the bonus percentage for the placed in service year in IRS Publication 946 before quoting a rate.
- Confirm used property qualifies when its first use by this taxpayer starts after acquisition.
- Exclude property previously used by the taxpayer or a related party.

## Separate land and building — check the official documents, do not hallucinate numbers

- Start with the purchase price plus capitalized closing costs that belong in basis.
- Subtract the land value before any depreciation math.
- Open the official Douglas County Assessor parcel page for that exact APN. Never guess land from a percentage, a listing, or memory.
- Portal: https://douglasnv-search.gsacorp.io/
- Parcel URL pattern: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes>
- Record from the parcel page, for the 2026 column unless stated otherwise: Total Land Value, Total Building Value, Total Extra Features Value, Taxable Value, subdivision, year built, and the page date.
- Verify the arithmetic on the page: Land + Building + Extra Features = Taxable Value. If it does not add up, stop and re-read the page.
- Use the assessor land dollar value for that parcel, not a flat percentage of price.
- Do not use 10 percent land. That was wrong for Tahoe Village. Assessor land in Tahoe Village in 2026 is 120,000 to 290,000 dollars per unit, or 30 to 73 percent of price.
- Do not use the full purchase price as depreciable basis.
- Do not allocate by the assessor land to taxable value ratio. That ratio uses a heavily depreciated building value and understates basis. Example: 495 Tramway building is at 29.5 percent condition in the assessor record, so the ratio method gives a basis of 83,149 dollars versus 259,000 dollars by price minus land.
- Treat the remaining building basis as 27.5 year residential rental property by default.
- Do not treat the building structure itself as bonus eligible.
- Label the 20 to 30 percent segregated range as a screening estimate. It is not in the assessor record.
- Final allocation for filing needs an appraisal and a qualified cost segregation study, not the assessor record alone.

Verified examples, Douglas County Assessor, Dec 10 2026, 2026 values:

- 495 Tramway Dr #7, APN 1319-30-710-007, https://douglasnv-search.gsacorp.io/parcel/131930710007 — Land $240,000, Building $41,719, Extra $6,269, Taxable $287,988
- 317 Quaking Aspen Ln #6, APN 1319-30-540-006, https://douglasnv-search.gsacorp.io/parcel/131930540006 — Land $170,000, Building $55,349, Extra $3,883, Taxable $229,232
- 754 Boulder Ct Suite 2, APN 1319-30-512-007, https://douglasnv-search.gsacorp.io/parcel/131930512007 — Land $120,000, Building $39,291, Extra $3,179, Taxable $162,470
- 754 Milky Way Ct #B, APN 1319-30-612-002, https://douglasnv-search.gsacorp.io/parcel/131930612002 — Land $290,000, Building $34,952, Extra $2,818, Taxable $327,770
- 313 Tramway Dr #19, APN 1319-30-520-020, https://douglasnv-search.gsacorp.io/parcel/131930520020 — Land $120,000, Building $33,407, Extra $4,616, Taxable $158,023

## Estimate the segregated portion

- Ask a qualified cost segregation engineer for a study before filing a deduction.
- Use a screening estimate only to decide whether a study is worth ordering.
- Use 20 to 30 percent of depreciable basis as a screening range for a furnished short term rental condo.
- Do not present the screening range as a filed deduction.
- Put furniture, appliances, carpet, window coverings, and decorative lighting in the 5 year class.
- Put office furniture and similar personal property in the 7 year class.
- Put land improvements such as landscaping, fencing, paving, sidewalks, and exterior lighting in the 15 year class.
- Keep structural components such as walls, roof, plumbing, electrical distribution, and HVAC in the 27.5 year class.
- Raise the screening estimate when the unit is fully furnished with new appliances and extensive land improvements.
- Lower the screening estimate when the unit is unfurnished or has minimal site work.
- Record the study fee separately and compare it to the expected tax saving.

## Compute the year one deduction

- Multiply depreciable basis by the segregated percentage to get bonus eligible basis.
- Multiply bonus eligible basis by the bonus percentage for the placed in service year to get the year one bonus deduction.
- Add the normal first year 27.5 year depreciation on the remaining building basis.
- Apply the mid month convention to that regular depreciation.
- Use 0.5 months when placed in service in December and 1.5 months when placed in service in November.
- Do not use a full year of regular depreciation for a December purchase.
- Add first year depreciation on any 5 year, 7 year, or 15 year property not covered by bonus when bonus is less than 100 percent.
- Show the math line by line with purchase price, land, depreciable basis, segregated percentage, bonus percentage, and year one deduction.
- Show the same math at the low end and the high end of the screening range.
- Never quote a single point estimate without its range.

## Compute the tax saving

- Multiply the year one deduction by the taxpayer marginal federal rate.
- Add state saving only when the state follows federal bonus depreciation.
- Check Nevada separately because Nevada has no state income tax.
- Subtract the cost segregation study fee and any CPA fee for the election.
- Treat the result as a cash tax saving only when the loss can offset other income in that year.
- Treat the result as a deferred passive loss when material participation fails.
- Flag depreciation recapture on a later sale under Section 1250.
- Flag that recapture is taxed at up to 25 percent on the portion attributable to depreciation.
- Flag that a sale within a few years can erase much of the first year benefit.

## Check the Tahoe Village case

- Confirm the unit is in Tahoe Village in Stateline Nevada in Douglas County Tahoe Township.
- Confirm the VHR density limit is 40 percent in Tahoe Village versus 15 percent elsewhere in the township.
- Treat about 196 open spots out of 358 allowed as of December 1 2026 as a snapshot that can change.
- Check the current open VHR count on the Douglas County VHR map before making an offer — how to look it up: open https://www.douglascountynv.gov/GOVERNMENT/departments/community-development/vacation-home-rentals/apply-permitting-process-for-new-vhr, use "Search a Geographic Map of VHRs", search by address or APN, record neighborhood cap / issued / open with the date checked, and check the VHR Waitlist page for full neighborhoods. Do not take permit availability from listing text.
- Remember a VHR permit does not transfer with a sale and the new owner must apply through OPAL, after a Tahoe Douglas Fire inspection booked at (775) 588-3591 (up to 60 days).
- Allow time for the inspection booking and the OPAL review before the December 31 placed in service date.
- Do not assume a December purchase can be placed in service in the same year when the permit is still pending.
- Check the listing for east facing or westerly sunny exposure and extra windows when the user asks for bright rooms.
- Check HOA dues, parking, elevator access, and proximity to Stagecoach or Boulder Lodge as rental value factors.

## Present the result

- Lead with a pass or fail on each eligibility gate.
- Give the year one deduction as a range with the low and high screening percentages.
- Give the tax saving as a range at the stated marginal rate.
- Name the study fee and the net saving after that fee.
- Name the single largest risk to the 2026 claim such as permit timing or material participation hours.
- State clearly that a cost segregation study and a CPA review are required before filing.
- Link the listing and the county VHR source for every property specific claim.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Douglas County Assessor parcel search, official land / building / taxable values: https://douglasnv-search.gsacorp.io/
- Parcel pages, direct links: https://douglasnv-search.gsacorp.io/parcel/131930710007, https://douglasnv-search.gsacorp.io/parcel/131930540006, https://douglasnv-search.gsacorp.io/parcel/131930512007, https://douglasnv-search.gsacorp.io/parcel/131930612002, https://douglasnv-search.gsacorp.io/parcel/131930520020
- Use IRS Publication 946 for bonus depreciation and recovery periods.
- Use Douglas County VHR permit pages and the interactive VHR map for Tahoe Township availability.
- Use Zillow, Redfin, and Realtor for Tahoe Village listings and price history.
- Search results find sources. They never confirm price, availability, permit status, or a completed tax filing. Open the assessor parcel page itself and cite its land, building, and taxable lines before quoting any land number.
