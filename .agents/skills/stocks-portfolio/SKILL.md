---
name: stocks-portfolio
description: >
  Refresh the owner's stock/equity book — brokerage positions (e.g. IBKR, Fidelity, etc.)
  and private equity (Carta) — in the user's portfolio Google Sheet
  (`<PORTFOLIO_SPREADSHEET_ID>`). Use when asked to "refresh my
  brokerage positions", "update the stock book", "sync Carta into the sheet", or to
  fix a broken price/ticker/table on any brokerage or Equity tab. Read-only data
  retrieval from brokers and Carta: NEVER sign, accept, exercise, or transact — quantity
  and cert data only. Crypto/DeFi wallets are OUT OF SCOPE (that's the `crypto-portfolio-sentry`
  skill) — COIN (Coinbase Global) is a STOCK, never crypto, even though the name suggests
  otherwise.
license: MIT
compatibility: >
  Needs an authenticated browser session (claude-in-chrome / chrome-use) for the broker
  sites and app.carta.com, and the `gws` CLI (Sheets OAuth scope) for all reads/writes to
  the Google Sheet. No brokerage API keys — everything is a logged-in-session scrape.
metadata:
  author: engineer
  version: "1.0"
---

> **Local configuration:** If `~/.config/stocks-portfolio/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `STOCKS_PORTFOLIO_CONFIG` selects another config file; `STOCKS_PORTFOLIO_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# stocks-portfolio — refresh the stock + private-equity book

> **Several tickers:** when doing company-level analysis of several tickers, follow [Execution: one isolated worker per ticker](../stocks-hold-or-sell/SKILL.md#execution-one-isolated-worker-per-ticker). A worker already assigned to one ticker does its own work and does not start another worker.

Read-only refresh of the owner's tradfi book in the user's portfolio Google Sheet: brokerage
positions (quantity only — prices are always live `GOOGLEFINANCE` formulas) and private
equity from Carta (options/RSUs/shares valued from each certificate's own detail page,
never its summary-page rollup).

**Scope boundary:** this skill owns stocks + PE. Crypto/DeFi wallets are the
`crypto-portfolio-sentry` skill's job — don't let a "Crypto" typed row on any brokerage tab go
unchallenged (COIN is Coinbase the *company*, a NASDAQ stock; MSTR is a stock that holds
BTC on its balance sheet, still a stock). Grep every tab's Type column for "Crypto" before
trusting a stock-side total.

## Workflow

1. **Baseline capture.** Before touching anything, read the current `Totals` tab (FORMULA
   render) so you have a before/after reconciliation number:
   ```bash
   gws sheets spreadsheets values get --params '{"spreadsheetId":"<PORTFOLIO_SPREADSHEET_ID>","range":"Totals!A1:N17","valueRenderOption":"FORMULA"}'
   ```
2. **Brokerage refresh (per broker).** Open the broker's direct all-positions URL (below)
   via claude-in-chrome/chrome-use using the user's existing logged-in session — do not
   attempt credentials yourself; if a login/2FA prompt appears, stop and report, resume
   via SendMessage once the user confirms login. Capture positions to a scratch CSV
   (Position/Quantity/Type/Cost Basis) — do NOT capture the broker's displayed price,
   value, or P&L, those are sheet-side formulas.
3. **Carta refresh (private equity).** Open
   `https://app.carta.com/investors/individual/<CARTA_INVESTOR_ID>/portfolio/` via browser. The summary
   page is a *lead*, not ground truth — open every security's own certificate/grant
   **detail** page before valuing it (see Carta validation rules below).
4. **Re-read the exact target range immediately before every write** (FORMULA render) —
   row numbers shift on insert/delete; a stale read has caused a multi-row clobber before.
   Write via `gws sheets spreadsheets batchUpdate` (see gws gotchas below), never
   values.update with A1 notation on these tabs.
5. **Verify-reconcile.** Re-read the row you just wrote plus `Equity!L1`, `Totals!C10`,
   `Totals!C11`. Small drift (tens of dollars) is live `GOOGLEFINANCE` price movement
   between reads, not an error — anything larger, stop and investigate before moving on.

## Tab map (numeric sheetIds — required for all API writes)

| Tab | sheetId | Contents |
|---|---|---|
| Brokerages | `<BROKERAGES_SHEET_ID>` | Other brokers configured by the user (e.g. Schwab, Vanguard) + the "Portfolio" named Table + third-party rows, kept separate |
| IBKR | `<IBKR_SHEET_ID>` | IBKR positions, same column schema |
| Chase | `<CHASE_SHEET_ID>` | Chase brokerage account `ai=<CHASE_ACCOUNT_ID>` |
| Fidelity | `<FIDELITY_SHEET_ID>` | Fidelity accounts configured by the user (e.g. taxable brokerage, traditional IRA, Roth IRA, HSA) |
| Banks | `<BANKS_SHEET_ID>` | Bank cash rows for the user's banks + third-party rows, kept separate |
| Equity | `<EQUITY_SHEET_ID>` | Private equity from Carta — Company/Security/Type/Shares/Vested/Strike/FMV/Value/Tax est/Notes |
| DeFi | `<DEFI_SHEET_ID>` | Owned by `crypto-portfolio-sentry` skill, not this one — don't write here |
| Totals | `<TOTALS_SHEET_ID>` | Asset-class Weight/Position/Value/Monthly-Yield breakdown |

Column schema shared by Brokerages/IBKR/Chase/Fidelity: `Position, Quantity, Type, Cost
Basis, Price (=GOOGLEFINANCE), Value, PnL, FMV`.

**Grand net worth = `Totals!C11`** = SUM of Brokerages + `DeFi!I1` + IBKR + Fidelity +
Chase + Banks + `Equity!L1` (plain ranges, not structured refs). Stable cells that Totals
depends on and that row-edits must never move or break: `Equity!L1` (PE total value,
`Equity!K1` label "PE TOTAL:"), `DeFi!I1` (owned by crypto-portfolio-sentry).

## gws / Sheets API gotchas (common failures)

1. **A1-notation writes fail on these tabs** — `values.update` with a range string throws
   "Unable to parse range". All writes go through
   `gws sheets spreadsheets batchUpdate --params '{"spreadsheetId":"..."}' --json '{...}'`
   using `updateCells` / `repeatCell` requests with a `gridRange` (`{sheetId, startRowIndex,
   endRowIndex, startColumnIndex, endColumnIndex}`, 0-based, half-open). Reads still use
   `gws sheets spreadsheets values get --params '{"spreadsheetId":"...","range":"Equity!A1:J20","valueRenderOption":"FORMULA"}'`.
2. **Structured table refs break on write.** A formula containing `Portfolio[Type]`-style
   structured references written via the API returns an instant `#ERROR!` parse error
   (existing cells with that formula keep working until touched). Rewrite any formula you
   touch with plain ranges instead (e.g. `Brokerages!C2:C156`). `Totals!C8` has already been
   converted this way; `Totals!C4/C5/C9` still carry structured refs — leave them alone,
   don't "fix" them into `#ERROR!` by rewriting.
3. **Orphaned Table objects override cell formats.** A leftover named-Table definition
   enforces its own column type over whatever number/date format you write — writes landed
   as a currency value (illustrative example: "$2,000.00") for a share count and "1/9/1900" for an FMV because the underlying Table
   object still claimed those columns. A `repeatCell` format fix silently doesn't stick
   until the Table object itself is deleted. **`deleteTable` WIPES the cell contents under
   its footprint** — capture the data first, delete the Table, then rewrite both data and
   formats from your capture.
4. **Row numbers shift on insert/delete.** Re-read the exact target range (FORMULA render)
   immediately before EVERY write, not just once at the start of a session — a stale or
   truncated read caused a 5-row clobber once.
5. `gws` prints `Using keyring backend` to stderr on every call — noise, ignore it.

## Pricing rules

Price column is **always** `=GOOGLEFINANCE(ticker)` — never overwrite it with a
brokerage-displayed price. Brokerage refreshes update **quantity only**; cost basis is a
formula (`=<per-share price>*B<row>`), never a hardcoded dollar total. If a price/value
cell errors or looks wrong (e.g. `BRK-B` → `#N/A`), fix it by testing `GOOGLEFINANCE`
ticker-string variants in a scratch cell (`BRK.B` resolves, `BRK-B` and `NYSE:BRK-B` don't)
— do **not** re-check or re-scrape the brokerage site for "the real price"; quantities come
from brokerages, prices never do.

## Broker refresh — direct all-positions URLs

Skip dashboard click-through; these land straight on the positions view given an
authenticated chrome-use session:

| Broker | URL |
|---|---|
| IBKR | `https://portal.interactivebrokers.com/portal/?loginType=1&action=ACCT_MGMT_MAIN&RL=1&locale=en_US#/dashboard/positions/` |
| Fidelity (all accounts) | `https://digital.fidelity.com/ftgw/digital/portfolio/positions` |
| Chase (brokerage, `ai=<CHASE_ACCOUNT_ID>`) | `https://secure.chase.com/web/auth/dashboard#/dashboard/oi-portfolio/positions/render;ai=<CHASE_ACCOUNT_ID>` |

Some brokers do not reliably carry a pre-authenticated session — expect
a manual login/2FA step on first use per session; stop and report rather than guessing
credentials, resume via SendMessage once the user confirms they're logged in.

**Fidelity specifics:** a Treasuries row can be an aggregate *formula*, not a position
(T-bills + money-market cash − pending) — don't overwrite such a formula with a scraped number. Cash
rows are typed "Cash" (a common mistake is mistyping cash-management and Trad-IRA cash rows as "Bonds" —
don't do that). Recurring-buy tickers configured by the user post on their recurring schedule and need
quantity bumps on refresh.

## Carta validation (Equity tab) — the discipline this skill exists to encode

Source: `https://app.carta.com/investors/individual/<CARTA_INVESTOR_ID>/portfolio/`, browser session.
**READ-ONLY: never click sign, accept, exercise, or any transaction action.**

**The summary page lies; the certificate/grant DETAIL page is ground truth.** Open every
security's detail page before valuing it. Illustrative examples of common discrepancies (invented data):
- A certificate shows cost **$0.00** on the summary but **$2,000.00** basis / **$2.00**
  price-paid on its detail page.
- A grant-total row on summary doesn't sum its own listed components (Example Co shows
  5,000 total where the components sum to 10,000).
- Summary says **"Canceled"**; the detail page says **"Acquisition, 10,000 vested"**
  (an unresolved conflict — see Known open items).
- A grant is labeled **"ISO"** on summary vs **"NSO – ISO Disqualification"** on detail.

**Canceled/expired = $0, excluded from totals — but check *why* before excluding:**
- **Repricing (issuer-side):** a canceled grant replaced by a new one at a lower strike is
  not a loss — it's the same economic position continued (illustrative example: ES-A → ES-B at $1.00).
  Value the replacement, exclude the canceled original.
- **Reorg/exchange:** a canceled cert in the old entity exactly mirrored by a new cert in
  successor entity (same count, same date) is a rename, not a loss (illustrative example: Example Co
  CS-A ↔ Successor Co CS-B, both dated the same day).
- **Partial issuer buyback:** a cert whose detail page says "created from the repurchase
  of CS-X" means the old cert was canceled and the *remainder* reissued as a new cert
  carrying the ORIGINAL cost basis and acquisition date — this is a partial liquidity
  event, not a new or missing position; don't double-count or flag it as a gap.

**Never fabricate a number.** If a company shows no FMV, leave the FMV cell blank and
exclude that row's value from the total — state the gap in Notes. Don't guess a value to
avoid an empty cell.

**Valuation formulas:**
- Options: `(FMV − strike) × vested`, floored at 0.
- RSUs not yet settled/vesting-eligible: Notes only, value = 0 (not realizable yet).
- Shares: `FMV × quantity`.
- Tax-estimate column: 35% of Value.

**Equity tab schema** (columns A–J): `Company, Security, Type, Shares, Vested, Strike,
FMV, Value, Tax est 35%, Notes`. Totals: `K1 = "PE TOTAL:"` (label), `L1 = =SUM(H2:H100)`.

**Before any rebuild of the Equity tab, duplicate it as a dated backup** (e.g. "Equity
BACKUP YYYY-MM-DD") — this tab gets rewritten more than any other and a bad batchUpdate is
otherwise unrecoverable.

**When Carta itself is inconsistent** (e.g. an Acquisition-vs-Canceled conflict),
record it verbatim in Notes ("flagged, not resolved") — don't silently pick a side.

## Formula and status-label audit (before presenting any spreadsheet output)

- **Audit formula-driven status/label columns before repeating them as advice.** Read the formula (FORMULA render), not just the displayed text.
- Flag labels driven by rules marked `INCONCLUSIVE` or `FAIL` in `backtests/hypotheses.md` (e.g., credit-regime overlays marked INCONCLUSIVE, unconditional stop-add drawdown bands marked FAIL).
- Flag broken or blank anchor references (e.g., a formula referencing `$P$1` when that cell is empty) and header rows displaced by sorting.
- For any `%` column, confirm and state what it measures: P&L vs cost basis, or drawdown off the 52-week high.
- **Never parrot a spreadsheet status label** (`BUY ZONE`, `WAIT`, `HOLD`, etc.) as an investing verdict; a drawdown band alone says nothing about whether the business is sound.

## Known open items

- **Unconfirmed Type tags:** positions typed "Stock" may not all be correct (crypto-linked or commodity instruments, for example) — needs the owner's call.
- **Stale rows** (such as a stale cluster inside a named "Portfolio" Table) are
  pending the owner's call on whether to migrate or delete.
- **Unresolved Carta conflicts:** if Carta's own summary ("Canceled") and detail page ("Acquisition,
  vested") disagree and the issuer has not resolved it — do not resolve unilaterally,
  keep the Notes flag until the owner or issuer confirms.
