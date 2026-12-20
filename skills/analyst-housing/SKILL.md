# Analyst — Housing

Entry point for all of Den's housing work: buying, renting, and the tax math behind a purchase. This skill only routes — the method lives in the three skills below, load the one that matches the task.

| Task | Skill |
| --- | --- |
| Buy — is this property a good price, what to offer, Notion report | `housing-deal-evaluation` |
| Tax — cost segregation, bonus depreciation, §280A, material participation | `housing-cost-segregation` |
| Rent — rentals, house sits, monthly stays, comparison tables | `housing-rental-table` |

Rules that hold across all three:

- Tables, not prose. Purchases use the table in `housing-deal-evaluation`; rentals use Address | Price | Rooms | Amenities | Link.
- Every number carries its source; income tables are itemized or they do not ship.
- Links are copied verbatim from a tool result, never constructed.
- Den's cash is stated as one number; HOA is priced in, never a gate; a base property needs a real view.
