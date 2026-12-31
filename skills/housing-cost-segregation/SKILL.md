# Housing Cost Segregation

The tax method: whether a short-term-rental purchase earns a Year-1 bonus-depreciation deduction through cost segregation, and how large it can be. Entry point for purchases is `housing-deal-evaluation` (hub: `analyst-housing`) — it owns the criteria, the price verdict, and the offer; this skill is called for the deduction and returns a range, never a point estimate.

## 1. Eligibility gates — check first, quote nothing before these pass

- Residential rental property held for STR use; average stay **7 days or less** for the tax year.
- **Material participation** under §469, Reg. §1.469-5T(a): seven tests, passing ANY ONE is enough — the 100-hour test is not the only one. The substantially-all test can pass with under 100 hours when the taxpayer does substantially all the work himself; it fails if a manager/cleaner does most of the work. Use the 100-hour test when the taxpayer works more than 100 hours on the rental in the year and more than any other person, including a manager or cleaner. Use the 500-hour test when the taxpayer works more than 500 hours on the rental in the year. Hours count only in the same tax year as the loss; later-year hours do not make an earlier loss non-passive.
- No test met → the loss is **passive**: suspended against W-2 income, carried forward to future passive income or sale. Deferred, not destroyed — but it is not a current saving, and is never quoted as one.
- **Placed in service** in the tax year claimed = ready and available for rental: furniture in place, live listing at market rent. A signed contract or a closing alone is not placed in service.
- **Permit timing is a gate:** the STR permit must be in hand or issuable before the listing goes live. Permit status is verified by `housing-deal-evaluation` §5 (GIS check) — use its result. Fire inspection booking can take up to 60 days plus OPAL review: a December purchase with a pending permit usually cannot be placed in service that year.
- HOA/CC&Rs allow rentals of 28 days or less.
- Bonus percentage: confirm for the placed-in-service year in IRS Publication 946 before quoting a rate. 100% applies to property acquired after Jan 19, 2025 under current law. Used property qualifies when its first use by this taxpayer starts after acquisition; exclude property previously used by the taxpayer or a related party.
- **§280A:** personal use over the greater of 14 days or 10% of fair-rental days makes the unit a home for the year — the STR loophole does not apply regardless of hours. `housing-deal-evaluation` §1 establishes the use pattern; apply it here.

## 2. Land and building — from the Assessor page, never a percentage

- Basis starts as purchase price + capitalized closing costs. Subtract land before any depreciation math.
- Open the official Assessor parcel page for the exact APN (URL pattern in the `analyst-housing` registry; for Douglas County, Nevada: https://douglasnv-search.gsacorp.io/ and https://douglasnv-search.gsacorp.io/parcel/<APN without dashes>) and record, from the current column: Total Land Value, Total Building Value, Total Extra Features Value, Taxable Value, subdivision, year built, and the page date. Search results find sources; they never confirm price, availability, permit status, or a completed tax filing. Verify Land + Building + Extra Features = Taxable Value; if it does not add up, stop and re-read the page.
- Use the assessor land dollar value for that parcel. **Never** a flat land percentage or a guess from a listing or memory (land can vary widely between parcels in the same neighborhood), and never the full price as basis.
- **Never allocate by the land-to-taxable ratio:** Assessor building value is depreciated replacement cost, so the ratio understates basis.
- The remainder is 27.5-year residential rental property by default; the building structure itself is never bonus-eligible.
- Final allocation for filing needs an appraisal and a qualified cost-segregation study — the Assessor record is a screening input, not the filing basis.

## 3. Documents — what exists and what to pull

- **Public, county/state (pull directly):** Assessor parcel record (land / building / taxable, §2); County Recorder deed and transfer history for the parcel; property-tax payment history; GIS parcel data. These are the only government documents that exist for the screening — Nevada has no state income tax and no state cost-seg filing.
- **From the buyer's closing file (request, never invent):** settlement statement (Closing Disclosure), appraisal, purchase contract, floor plans and photos for the study engineer, any prior depreciation schedule or cost-seg study on the property.
- The study itself is a private engineering report — it is not filed with the county or state; it supports the federal return through the CPA (Form 3115 when the method changes on an already-owned property).

## 4. The segregated portion — screening range only

- 20–30% of depreciable basis is the screening range for a furnished STR condo. Label it a screening estimate in every output; never present it as a filed deduction.
- The screening range is not in the assessor record. Ask a qualified cost segregation engineer for a study before filing a deduction.
- Classes: furniture, appliances, carpet, window coverings, decorative lighting → 5-year. Office furniture and similar → 7-year. Land improvements (landscaping, fencing, paving, sidewalks, exterior lighting) → 15-year. Structure (walls, roof, plumbing, electrical distribution, HVAC) stays 27.5-year.
- Raise the estimate for fully furnished with new appliances and extensive land improvements; lower it for unfurnished or minimal site work.
- Record the study fee separately and compare it with the expected saving before recommending a study.

## 5. Year-1 deduction — show the math, low and high

For each end of the screening range, line by line: purchase price → land → depreciable basis → segregated % → bonus-eligible basis → × bonus % for the placed-in-service year = bonus deduction. Then add first-year 27.5-year depreciation on the remaining basis under the **mid-month convention** (0.5 months if placed in service in December, 1.5 in November — never a full year for a late-year purchase), plus first-year depreciation on any 5/7/15-year property not covered when bonus is under 100%.

## 6. Tax saving

- Saving = Year-1 deduction × marginal federal rate. State the rate used; get the taxpayer's marginal rate rather than assuming one.
- State saving: Nevada has no state income tax; add a state saving only when the property's state follows federal bonus depreciation.
- Net saving = saving − study fee − CPA fee.
- The saving is **cash this year only when the loss can offset other income this year** (gates in §1). Otherwise report it as deferred passive loss with its release path (later passive income or sale).
- Flag **recapture**: depreciation is recaptured on sale (§1250, up to 25% on the attributable portion); a sale within a few years can erase much of the Year-1 benefit.

## 7. Local permit example — Douglas County, Nevada

Apply the local equivalent elsewhere. For a property in this county:

- Open https://www.douglascountynv.gov/GOVERNMENT/departments/community-development/vacation-home-rentals/apply-permitting-process-for-new-vhr, use "Search a Geographic Map of VHRs", search by address or APN, and record neighborhood cap / issued / open with the date checked. Check the VHR Waitlist page for full neighborhoods. Permit limits differ by neighborhood; never take permit availability from listing text.
- A VHR permit does not transfer with a sale. The new owner must apply through OPAL after a Tahoe Douglas Fire inspection, which can take up to 60 days to book. Allow time for the inspection and OPAL review before the year-end placed-in-service deadline.
- Historical market context, if needed, is in `analyst-housing/data/tahoe.md`; treat any snapshot as changeable and verify current figures.

## 8. Present the result

- Pass/fail on each eligibility gate, first.
- Year-1 deduction as a range (low/high screening %), tax saving as a range at the stated rate, study fee and net saving named.
- The single largest risk to the claim (permit timing, participation hours, §280A use) named in one line.
- One closing line: a cost-segregation study, an appraisal, and a CPA review are required before filing.
- Every property-specific claim links its source (listing, Assessor parcel page, county VHR record) **inline, next to the figure** — the evidence rule in `analyst-housing`. Deduction and saving figures show their formula and inputs.
