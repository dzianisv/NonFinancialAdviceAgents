# Tahoe market data — Stateline / Zephyr Cove / Kingsbury, NV

Perishable numbers live here, never in skill text. Every figure carries its source and as-of date. Freshness limits (analyst-housing checklist): SGOV yield — same day; VHR counts and fees — 30 days; sold comps and segment medians — 30 days. Older than the limit → re-fetch from the source before quoting.

## Risk-free rate

| Figure | Value | As of | Source |
| --- | --- | --- | --- |
| SGOV 30-day SEC yield | 3.99% | Dec 17, 2026 | iShares SGOV page, via https://yieldfinder.app/funds/sgov/ (checked Dec 20, 2026) |
| SGOV distribution (current) yield | ~3.62% | Dec 16–18, 2026 | iShares SGOV page |

Target yield for "makes sense" = live SGOV + ~1–1.4 pts illiquidity premium (≈5% at Dec 2026 rates).

## Sold comps — Tahoe Village condos

Dataset and fit script: `~/workspace/research_notes/tahoe-village-price-regression/` (data.csv, model.py, report.md). Refit when new sold records appear; do not quote the fit past 30 days without checking for new sales.

| Figure | Value | As of |
| --- | --- | --- |
| Sample | n=11 sold, Dec 2025 – Dec 2026 | Dec 2026 |
| Sold median | $476/sqft (mean $492, range $406–$625) | Dec 2026 |
| Median sold price | $390,000 | Dec 2026 |
| Sale-to-list median | 94.4% | Dec 2026 |
| Model | price = $120,131 + $334.95 × sqft; R²=0.696, RMSE ~$36,923 | Dec 2026 |
| Asking median (contrast) | $581/sqft — asks run ~+22% over sold median | Dec 2026 |
| Segment trend | Tahoe Village condos ≈ −5%/yr | Dec 2026 |

Stateline single-family benchmark: sold median ~$675/sqft, median price ~$1.24M (Dec 2026).

## STR revenue — segment medians (Fairly, Airbnb + Vrbo, 12 months to Oct 2026)

Source: https://www.fairly.com/vacation-rental-management/us/nevada/stateline — set is homes rated 4.8+, available/rented 300+ days/yr (strong performers; a specific unit can land below the median).

| Segment | Median gross/yr | Range | ADR | Occupancy |
| --- | --- | --- | --- | --- |
| Studio / 1 bedroom | $23,210 | $8,556–$37,059 | $190 | 40% |
| All sizes (median) | $42,291 | $21,093–$69,477 (middle half) | $405 | 32% |

## STR revenue — AirROI (12 months to Oct 2026)

Sources: https://www.airroi.com/airbnb-data/united-states/nevada/stateline and https://www.airroi.com/airbnb-data/united-states/nevada/kingsbury

- Stateline, average per listing: $48,366/yr (all sizes — never use for a 1bd). Monthly averages: Jul $11,134 (58.1% occ), Feb $6,323 (46.3%), Dec $6,360 (36.5%), Jan $6,143 (39.8%), Mar $5,815 (40.8%), Aug $7,501 (56.5%), Sep $5,397 (43.8%), Apr $3,638 (26.2%), Nov $2,711 (21.7%), Oct $3,220 (22.0%).
- Kingsbury (361 listings): $48,486/home/yr; July is the top month — $9,542 at 51.1% occupancy; Feb $7,227 at 45.9%; ADR $431 — lowest of the 13 Tahoe towns (Zephyr Cove revenue/home $80,839). Summer demand up the grade runs on Tahoe Rim Trail access and Heavenly summer operations, not the beach.

## VHR permits — Douglas County (Tahoe Township)

Verify live before any verdict: GIS point query (see analyst-housing source registry).

| Neighborhood | Cap | Issued | Open | As of |
| --- | --- | --- | --- | --- |
| Tahoe Village (331/356/495 Tramway, Quaking Aspen) | 358 | 162 | 196 | Dec 18, 2026 |
| Lake Village | 50 | 49 | 1 | Dec 16–18, 2026 |
| Upper Kingsbury Multi-Family (incl. Summit Village) | — | full / waitlist | 0 | Dec 18, 2026 |
| Tahoe Beach Club | 14 | 14 | 0 | Dec 1, 2026 |

Fees (county schedule; +15% from Nov 1, 2026 — always re-read the current schedule):
- Tier 2 new permit: $2,152.80 → $2,476.22 after the increase. Tier 2 renewal: $1,601.60 → ~$1,842/yr.
- Fire life-safety inspection: $300; book at (775) 588-3591; appointments up to 60 days out.
- New permits and renewals via OPAL portal only (since Mar 23, 2026). A permit does not transfer with a sale.

## Assessor land values — verified examples (Douglas County Assessor, 2026 column)

Full parcel record: https://douglasnv-search.gsacorp.io/parcel/<APN without dashes>. Always open the parcel page for the specific unit — never reuse another unit's land value.

| Property | Land | As of |
| --- | --- | --- |
| 331 Tramway Dr units (Snowdown, Tahoe Village) | $120,000/unit | Dec 18, 2026 |
| 356 Quaking Aspen Ln #A | $135,000 | Dec 18, 2026 |
| 317 Quaking Aspen Ln #6 (APN 131930540006) | $170,000 | Dec 10, 2026 |
| 495 Tramway Dr #7 (APN 131930710007) | $240,000 | Dec 10, 2026 |
| 754 Boulder Ct Ste 2 (APN 131930512007) | $120,000 | Dec 10, 2026 |
| 754 Milky Way Ct #B (APN 131930612002) | $290,000 | Dec 10, 2026 |
| 313 Tramway Dr #19 (APN 131930520020) | $120,000 | Dec 10, 2026 |
| 748 Tina Ct | $220,000 | Dec 18, 2026 |
| 111 Roxanne Ct | $245,000 | Dec 18, 2026 |

## External cross-check — GrokBot winter STR screen (Dec 21, 2026)

Independent screen of 9 winter STR markets (Granby CO, Sunriver OR, Killington VT, Sandpoint ID, Big Bear CA, Brian Head UT, Lake Harmony PA, Mammoth Lakes CA, Stateline NV): no market beats SGOV 3.99% as pure STR or under winter-split; recommendation rent + SGOV. Agrees with our Dec 21, 2026 candidate table's conclusion. Method differs — do NOT merge its numbers into our tables: its NOI stack deducts a 15.5% Airbnb host fee + 20% management in every scenario (ours: 3% host fee self-managed, management as a separate column); gross from AirROI medians (ours: Fairly segment medians); taxes mostly third-party effective-rate estimates. Open conflict: it reports 17 VHR slots open at 162 Juniper Dr's parcel (its own GIS query, Dec 21, 2026) vs our Dec 16, 2026 Kingsbury Village count of 1 of 36 left — re-query the parcel before quoting either. Report: https://app.notion.com/p/2026-12-21-Winter-STR-Market-Comparison-43dac25eb49f817babcae8999f6167c7
