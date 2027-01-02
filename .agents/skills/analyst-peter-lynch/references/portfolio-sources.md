# Portfolio — data sources for a holdings review

The holdings live wherever the operator keeps them (a spreadsheet, a brokerage export, a positions CSV). The location, account names, position sizes and cost basis are **private**: keep them only in the operator's workspace (non-repo) copy of this file and read them from there at run time. Never write a spreadsheet ID, account number, share count, cost basis or a personal ticker rule into this public repo.

## What to read

| Data | Why the Lynch pass needs it |
|------|-----------------------------|
| Ticker, quantity, cost basis | Size and tax character for the sell gate (analyst-stocks item 7) — never a reason to sell by itself |
| Original thesis / category at purchase, if recorded | analyst-stocks sell gate item 1; if never written down, say so and rebuild it from the filings at purchase |
| Account type (taxable vs tax-advantaged) | Loss harvesting and wash-sale constraints only |

## Rules

- Individual stocks only. ETFs, funds, bonds and crypto tokens are out of scope for this skill.
- Prices in a spreadsheet may lag — re-fetch the price live (`scripts/lynch_metrics.py` prints it with its date) before any verdict.
- Any standing personal rule (e.g. "never trim X") belongs to the operator's private copy, is labelled as the operator's rule, and is never presented as a Lynch rule.

## Workbook layout (from the operator-copy detail in the former dzianisv/skills copy)

When the operator's holdings are kept in a spreadsheet with one tab per brokerage account, the tabs that matter for the stock review are:

| Tab | Contents | How to read |
|-----|----------|-------------|
| `Robinhood` | Main equity positions: Symbol, Quantity, Type, Cost Basis, Price, USD, PnL, Fair Market Value. Individual stocks + index/sector ETFs. | `hatch_gws_cli sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Robinhood!A1:H50"}'` |
| `Fidelity` | Brokerage plus retirement accounts (Traditional IRA, Roth IRA, HSA). Mostly ETFs and bonds — out of scope except equity tickers. | `Fidelity!A1:H60` |
| `Chase` | Brokerage positions, including crypto-exposed names. Any name-specific operator rule (e.g. never-trim) lives in the private copy, not here. | `Chase!A1:H20` |
| `Brokerages` | Employer stock plan plus a small second brokerage (fractional positions, ignore). | `Brokerages!A1:H30` |
| `Plan` | Recurring auto-invest schedule. Context for what the "auto-pilot" is buying. | — |
| `Crypto`, `DeFi` | Token positions — out of scope for the stock skill. | — |
| `Totals` | Portfolio-wide allocation snapshot. Context only. | — |

Reading pattern: read `Robinhood` first, then `Chase` + `Brokerages` for crypto-exposed equity exposure, then `Fidelity` for the equity slivers. The spreadsheet ID, position sizes and cost basis stay in the operator's private copy only — never in this repo.
