---
name: housing-rental-table
description: "Format every housing report for Den as one table — Address | Price | Rooms | Amenities | Link — with the recommendation in one line underneath. Use for rentals, house sits, Airbnb/monthly stays, property candidates, and any comparison of places to live."
---

# Housing rental table (Den, 2026-12-18)

Scope: rentals and places to live. For properties FOR SALE, use `housing-deal-evaluation` instead (hub: `analyst-housing`) — purchase chat and Notion tables use `Address | Ask (STR% / LTR%) | STR @ 5% | LTR @ 5% | Reasoning` (Den, Dec 22, 2026). Ask is the linked live price plus net yields at that ask, e.g. `[$499,950](url) (2.90% / 6.17%)`. STR @ 5% and LTR @ 5% are the fair price plus `(fair_price − ask) / ask` (`~$318k (−36%)`, `~$602k (+20%)`, or `None` when that case's NOI ≤ 0) — no yield in those cells. Not this rental table.

Den: "Show a final table, address, price, rooms, amenities" / "And link" / "This is how you have to post."

## Format — every housing post, no exceptions

One markdown table, exactly these columns:

| Address | Price | Rooms | Amenities | Link |
|---|---|---|---|---|

- **Address:** street address or named area + town + state (NV/CA matters). Never hide the state.
- **Price:** bold the best fit. Say what the number really is: all-in, or rent + gas/elec, or utilities unknown with `?`. Never present rent-only as the cost.
- **Rooms:** `2bd/2ba`, `Studio`, `1bd`. Add sqft only if it decides something.
- **Amenities:** the deciding facts only, comma-separated, one line: hot tub (private/shared/none stated), brightness from photos, availability date, minimum term, garage/laundry/snow removal, distance to Heavenly or the anchor place, and the one catch (FICO gate, stale listing, dark interior, term unstated). Catch goes in this cell — a row without its catch is a sales pitch.
- **Link:** direct listing link with a short label (`[Zillow](...)`). If the source has no stable link, name the source plainly (FB Marketplace) — never invent a URL.

Under the table: **one line** of recommendation with the reason, then what needs Den's decision. Nothing else.

## Rules

- No prose listing dumps, no numbered essays per property, no intro recap. Detail that doesn't fit the table wasn't deciding detail.
- Rank rows by fit, best first. Near-misses stay in the table, labeled by their catch — not filtered out, not in a separate section unless Den asks.
- **Never silently drop a found listing (Den, 2026-12-19, after 132 Kahle #A / 757 Tina Ct A were dropped):** term (12-month), size, dated/dim interior, or Muse's judgment are catches for the Amenities cell, never reasons to omit a row. Only Den's explicit rejection of that exact unit, a hard requirement he stated (e.g. Nevada side only), or a dead/unavailable listing removes a row.
- **Old exclusions are re-verified per unit before excluding:** an address on a rejected list does not exclude a different unit at that address, and a stale rejection does not survive a price/term change. Check the live listing first.
- Already-contacted or dead options: keep only if they still compete, marked in Amenities (`inquiry sent`, `Feb 7 — out`). Dead ones usually leave the table.
- Estimates are labeled estimates. Unstated is `?`, not a guess.
- Inquiries go out only for rows Den picks (or already authorized). The table ends by asking which rows, when that decision is open.

## Contact numbers — verify before dialing or handing to Den (Den, 2026-12-21, after the 307 E Peak failure)

- **Never dial, text, or give Den a phone number taken from a listing aggregator's click-to-call** (Zillow, HotPads, Zumper, Realtor.com). Those numbers are lead-routing relays or a different brokerage's line — on 2026-12-21 the Zillow number for 307 E Peak Loop #C routed to Penny Johnson / a HotPads relay in Reno, not to the listing agent; three calls and Den's own text went to the wrong party.
- A contact number is usable only when verified on the **brokerage's or agent's own official page**, with the person's name and the number on the same page (or the brokerage's own contact page). Cross-check the listing's named agent against that page before any call.
- If the only number available is an aggregator relay, say so plainly and use the brokerage's site contact form or published email instead.
- Report a number to Den only after this verification, labeled with whose number it is (agent cell / office / toll-free).

### Pre-contact checklist — run every item before ANY call, text, or number handed to Den

1. **Whose number is this?** Name the exact person and role (listing agent / team realtor / office) from the brokerage's own page — not from the aggregator listing.
2. **Name + number on the same official page?** Open the brokerage/agent page and confirm both appear together. A search snippet alone is not verification; open the page.
3. **Aggregator check:** if the number came from Zillow/HotPads/Zumper/Realtor click-to-call or a "contact" relay, discard it and find the official one. Relay numbers often answer with a different brokerage's name — if a call connects and the greeting names a different company, hang up and re-verify, do not leave the inquiry there.
4. **Agent match:** the person the number belongs to must be the person named on the listing (or their stated team/office). A mismatch = stop, re-verify.
5. **Numbers in the message double-checked:** rent, deposit, term, and dates quoted in any call/text/email are re-read from the live listing in the same session — never from a cached copy, an earlier table, or memory (a stale Zillow cache showed $4,350 for 307 E Peak when the live rent was $2,650).
6. **One verified number per person in the report:** when Den asks "what number do I call", answer with the single verified number for the decision-maker, labeled — not a list of candidates.
