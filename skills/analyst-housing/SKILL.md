# Analyst — Housing

Entry point for all of Den's housing work: buying, renting, and the tax math behind a purchase. This skill routes and sets the evidence rules — the method lives in the three skills below.

## Which skill to use when

| Situation | Skill |
| --- | --- |
| A property for sale: is the price good, what is it worth, what to offer, seller/agent outreach, a Notion report on a finalist | `housing-deal-evaluation` |
| Cost segregation, bonus depreciation, Year-1 deduction size, §280A personal-use trap, material participation, whether the tax saving is usable this year | `housing-cost-segregation` |
| Rentals, house sits, monthly stays — finding, comparing, or reporting places to live (not buy) | `housing-rental-table` |
| A purchase where the tax saving is part of the verdict | `housing-deal-evaluation` first for price/yield, then `housing-cost-segregation` for the deduction — never quote a tax saving the cost-seg skill has not produced |
| A watch/daily search job | The job's own memory file + the skill for its kind (deal-evaluation for purchases, rental-table for rentals) |

## Evidence rule — links or it did not happen (Den, Dec 20, 2026)

Anti-hallucination rule, no exceptions: **every factual statement in a reply to Den carries a link to its source.** A price, an HOA figure, a tax amount, a rent, a revenue median, a permit count, a fee schedule — if it is stated, the page it came from is linked in the same message, as a full visible URL or a linked address/title. A number with no link is treated as invented and does not ship.

- Links are copied verbatim from a tool result — never constructed, never guessed (no invented zpids, slugs, or IDs). No verbatim URL → say the figure is unverified instead of linking a search page as if it were the source.
- Market data names its source, segment, and period next to the number (e.g. "Fairly, studio/1bd median, 12 months to Oct 2026").
- Estimates are labeled "estimate" with their basis; they never borrow a verified figure's link.

## Validation checklist — run before every report ships

1. **Traceability:** every number in the report maps to a source opened in this work episode; the link for each is in the reply or the Notion page's Sources section.
2. **Arithmetic:** itemized lines sum to the stated total; net = gross − expenses recomputed, not copied; yield = net ÷ price recomputed at each price shown.
3. **Segment check:** revenue/rent figures come from the property's own size segment (studio/1bd, 2bd…), never an all-listing market average; ADR and occupancy stated.
4. **Per-unit check:** this unit's own sqft/beds/land in every calculation — never a sister unit's numbers; cross-check against a same-size live listing in the same complex; disagreement >10% → stop and reconcile before reporting.
5. **Status check:** listing status, price, and DOM read live this episode — a stale snapshot is labeled with its date, never presented as current.
6. **Links check:** every link in the output was returned by a tool this episode; click-risky IDs (zpid, MLS slug) re-verified against the listing they claim to point to.
7. **Completeness:** no found option silently dropped — every candidate is in the table with its catch, or named as out with the reason.
8. **Offers:** any offer at or below the makes-sense price follows `housing-deal-evaluation`'s delegation; counters above walk-away, acceptances, contracts, and payments go to Den, and every sent offer is recorded in the watch memory the same day.
