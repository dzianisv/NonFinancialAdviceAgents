---
name: tax-check
description: Personal US tax completeness and estimated-tax checks that work even when brokerage, equity-portal, payroll, and IRS logins are logged out or blocked by MFA. Use for (1) pre-filing tax document completeness audits (did every W-2, 1099, K-1, equity vest/exercise/tender, crypto sale reach the return?), (2) post-filing IRS Wage & Income Transcript reconciliation, and (3) quarterly estimated-tax safe-harbor / underpayment checks (Form 2210). Trigger when the user asks "did I miss a W-2/1099", "am I underpaying estimated tax", "quarterly tax check", "reconcile my IRS transcript", or when income is spread across employers, equity portals, brokers, crypto exchanges, secondary email inboxes, or paper mail. Also use when an RSU vest, option exercise, tender offer, or large sale happens and should be logged for tax season.
license: MIT
metadata:
  domain: personal-finance
  jurisdiction: us-federal
---

# Tax Check — document completeness, transcript reconciliation, quarterly safe harbor

Catches the two failures that cost money: a **missed income form** (especially a non-cash
equity W-2) found after filing, and **quarterly underpayment** that triggers a Form 2210
penalty. Educational analysis only, not licensed tax advice; a CPA should review anything
material or unusual.

## Hard rules

- **Never stall on a login wall.** Walk the evidence ladder below in order; a logged-out
  site becomes a line on the human micro-checklist, never a failed run.
- Put a **source next to every number**: mail thread, file path in the drop folder, sheet
  cell, transcript page, or public URL. Unsourced numbers are labeled `ESTIMATE`.
- **Never** print a full SSN/ITIN, street address, bank/brokerage account number, or
  password. Last 4 digits at most.
- **Never** submit, e-file, sign, or amend a return, and **never** initiate a payment.
  Output what to file/pay; the human does it.
- Keep all personal state (ledger, drop folder, transcripts) **outside this repo**.
- **Save a dated record of every check** (see below). No record means the check didn't happen.

## Dated record of every check
Every check, manual or scheduled, complete or incomplete, gets its own dated record in
the private notes location the user chose (outside this repo). Save it even when a
scheduled run stays quiet. If the user has not chosen a location, use their existing
private tax ledger location and note where it was saved; flag it if nothing can be saved.

For a safe-harbor check, record:
- Date and time, mode, tax year, and quarter.
- Income by source, with amounts, sources, and anything missing.
- Withholding by source, and estimated payments with each payment's tax year and quarter.
- Required payment amount and its deadline.
- Both safe-harbor tests and their results, including when either test is unreachable.
- The final verdict given to the user, confidence label, and missing items.

For a document-completeness check, record the date, mode, tax year, findings, missing
items, and verdict. Append a new record for each rerun; never overwrite an earlier one.
Link a superseding record to the earlier verdict and say why it changed. Reopen the saved
record to confirm it was written, and link it in the output. If saving fails, tell the user
that the check is not recorded.
At the start of a check, compare saved records with the quarterly due dates so far: any
past quarterly check without a record is a missed check. Flag it and cover that quarter now.

## Private state (outside the repo)

| Item | Default location | Purpose |
|---|---|---|
| `tax-ledger.md` | `<PRIVATE_TAX_DIR>/tax-ledger.md` (local private folder, private Drive, or private notes page) | Roll-forward issuer list, taxable event log, YTD payments, per-form status |
| Drop folder | `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/` | PDFs/CSVs the user drops once a year |

Template: [`references/tax-ledger-template.md`](references/tax-ledger-template.md).
If the ledger is missing, build a draft from Tier 1–2 evidence, save it to the private
location the user named (or propose one), and say it was newly created.

Ledger contents:
1. **Roll-forward issuer list** — every W-2 / 1099 / K-1 issuer from last year's return.
   Each must be accounted for this year (`received`, or `n/a` with a reason such as
   "account closed <date>"). A silent issuer never silently disappears.
2. **Taxable event log** — recorded when events happen: RSU vest, NSO/ISO exercise, ESPP
   purchase, tender offer, private-stock sale, real-estate sale, large crypto disposal,
   foreign gift/inheritance over $100,000 (Form 3520 watch), state residency move,
   new employer or broker.
3. **YTD payments** — federal/state withholding per paystub, 1099 withholding, estimated
   payments with date, tax year and quarter, and confirmation number (last 4 only).
4. **Status per form** — `expected` / `received` / `entered-in-return` /
   `verified-on-transcript` / `n/a`.

## 4-tier evidence ladder (strict order)

**Tier 1 — always reachable, no browser login**
- Connected mail search (all connected inboxes) for the tax year and the following
  Jan–Apr: `W-2`, `W-2c`, `1099`, `1099-B`, `1099-DIV`, `1099-INT`, `1099-MISC`,
  `1099-NEC`, `1099-DA`, `1099-K`, `K-1`, `RSU`, `NSO`, `ISO`, `ESPP`, `vest`,
  `exercise`, `tender offer`, `equity`, `tax document`, `tax form available`,
  `Form 3520`, `estimated payment`, `Direct Pay`, `EFTPS`, `bonus`, `money market`,
  `escrow`, `paying agent`, `Acquiom`, `merger`, `acquisition`, `letter of transmittal`.
- Portfolio / equity spreadsheets and notes tracking vests, exercises, and realized sales.
- Prior-year return PDF or summary (issuer list, total tax, AGI, withholding).
- The private ledger.
- Cash deposit and transfer history for every bank and brokerage account (see below).
- Public block explorers for the user's wallet addresses (crypto disposals).

**Tier 2 — drop folder / exported artifacts (do once, beats MFA all year)**
Read every file in `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/`: paystubs, **IRS Wage & Income
Transcript PDF**, 1099 consolidated PDFs / CSV exports, equity-portal transaction history
CSV (<EQUITY_PORTAL>), broker annual/monthly statements (<BROKER>), exchange trade
history CSV, prior-year return.
Why one annual drop wins: a login has to succeed every run and breaks on MFA, session
expiry, and bot checks; a PDF dropped once is readable on every later run with no login.
Ask the user for at most these drops, each with the exact download page:
- Latest paystub (YTD federal withholding) — payroll portal.
- Wage & Income Transcript — https://www.irs.gov/individuals/get-transcript
- Equity transaction history — <EQUITY_PORTAL> documents/transactions export.
- Broker 1099 / realized gain-loss — <BROKER> tax documents.

**Tier 3 — optional already-open browser session**
Only if a tab is already signed in to the needed site, read it. Never log in, never guess
or retry passwords, never wait on MFA, never loop. Otherwise move on.

**Tier 4 — one human micro-checklist (2 minutes)**
For everything still unknown and gated by MFA, paper mail, or an unconnected inbox
(IRS Get Transcript, paper-only issuers, secondary encrypted inboxes, non-connected
brokers or payroll portals), output **one** checklist. Each line names the **exact issuer,
exact form, exact URL or place, and why**:
`- [ ] <ISSUER> — W-2 — <payroll portal URL or paper mail> — RSU vest on <date> creates W-2 wages; confirm it arrived by Feb 15`
Ask only for the 1–2 numbers that change the answer.

## Cash deposits and transfers (every mode)
Scan incoming cash deposits, wires, and transfers for the whole period in **every** bank
and brokerage account, including closed and transferred accounts. Private-company sales,
tender offers, and M&A payouts paid through a paying agent or escrow agent
(e.g. Acquiom) often appear only as a plain cash deposit. They may be absent from the
broker's realized P&L and from Form 1099-B.

- Identify the sender and purpose of each deposit. Exclude verified transfers between the
  user's own accounts (match both sides), and exclude accounts that do not belong to the
  taxpayer. An unexplained deposit remains an open item; list it and mark the result
  `UNVERIFIED` if it could change the verdict.
- Find the closing statement, letter of transmittal, escrow statement, or equity-portal
  record. Count the resulting gain or loss even if no 1099-B exists. Gain or loss =
  gross proceeds − adjusted cost basis − selling expenses; do not automatically treat the
  net deposit as the gain. If basis or proceeds are unknown, mark them missing.
- Classify each lot as long-term if held **more than one year**, otherwise short-term,
  using the acquisition date and the sale or closing date. Separate any compensation
  (already or also reported as wages) and any interest on escrow, and do not double-count
  a gain already in realized P&L or a 1099-B.
- Track later escrow releases and earn-outs, and look for bonuses in the same deposit
  history.
- **A large one-off gain, especially early in the year, requires a fresh safe-harbor
  check in the quarter it happens.** Flag it then and plan an estimated payment by that
  quarter's deadline or additional withholding, or document whether the
  **Form 2210 Schedule AI annualized income installment method** applies. Do not defer
  the check to year-end: a later payment does not erase an earlier quarter's underpayment.

## Mode A — Tax document completeness audit

### A1. Pre-file sweep (Feb 15, Mar 15, Apr 1)
1. Read the ledger; list roll-forward issuers and logged events.
2. Gather Tier 1 → Tier 2 → Tier 3 evidence; update statuses.
3. Checks:
   - Every roll-forward issuer is `received` or `n/a` with a reason.
   - Every private-company sale, tender, or M&A payout found in cash deposits and
     transfers is in the taxable event log and will be reported, even without a 1099-B.
   - **Every RSU vest and NSO exercise is W-2 ordinary income**, even when $0 cash was
     paid out (shares withheld for tax, or shares kept). Expect a W-2 (or W-2c) from that
     employer for that year. ISO exercise is not regular W-2 income but can trigger AMT
     (Form 6251) — flag it.
   - Sales of equity-comp shares (tender offer, cashless sale, broker sale): assign the
     **tax year by trade date**, not the settlement/payment date and not the earlier
     vest date. Check the
     **cost basis is stepped up** to the value already taxed as wages; broker 1099-B basis
     for equity comp is often $0 or wrong, so an unadjusted basis means paying tax twice.
   - Missing 1099-B / 1099-DIV / 1099-INT / 1099-DA / 1099-MISC / 1099-NEC / K-1 versus
     accounts seen in mail, sheets, or on-chain activity.
   - Foreign gifts/inheritances over $100,000 from individuals: Form 3520.
   - State traps: residency move mid-year (part-year returns, income sourced to each
     state), states that tax capital gains as ordinary income, states with no estimated
     payment credit carried from withholding.
4. Output: short list of missing/uncertain forms with source, then the Tier 4 checklist.

### A2. Post-file transcript reconciliation (Jun 1; Wage & Income transcripts are usually complete by late May)
Tell the user how to get the transcript (or read it from the drop folder):
1. Go to https://www.irs.gov/individuals/get-transcript and sign in (ID.me).
2. Choose **Wage & Income Transcript** for `<TAX_YEAR>`.
3. Download the PDF and drop it in `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/`.
4. Tell the agent it is there.

Then diff **every issuer and every box** on the transcript against the filed return:
wages (W-2 box 1), federal withholding (box 2), 1099 amounts, and equity income reported
through W-2. Report each mismatch with transcript page and return line.
- Something on the transcript but not on the return → candidate **Form 1040-X**. The
  refund window is generally 3 years from filing the original return or 2 years from
  paying the tax, whichever is later. If tax was underpaid, amending sooner limits
  interest.
- Something on the return but not on the transcript → usually fine (transcript lags,
  K-1s and some forms appear late or not at all); verify against the source form.
- Non-cash equity: shares withheld for tax are **withholding**, not missing income.
  Multiple employers in one year can withhold more Social Security than the annual wage
  base; the excess is a credit on **Schedule 3** — check it was claimed.

## Mode B — Quarterly estimated-tax safe-harbor check

Runs 10 days before each IRS estimated-tax deadline: **Jan 5 → Jan 15, Apr 5 → Apr 15,
Jun 5 → Jun 15, Sep 5 → Sep 15** (next business day if the deadline falls on a weekend
or holiday), and again whenever a new statement, tax form, or income type is found.
If a rerun follows an earlier verdict, state explicitly that the earlier verdict is
**superseded** and why.

### Confirm the quarterly schedule
On every run, check that an **active** routine or calendar reminders actually exist for
all four deadlines, about **10 days before each due date**. A written plan in this skill
is not proof; inspect the user's actual routines or calendar. If none exists, or some
quarters are missing or the routine is disabled, create the missing schedule with the
user's authorization, or flag it to the user and list it in the output. Record which
schedule was confirmed.

Definitions (verify current-year figures on https://www.irs.gov/publications/p505 and
https://www.irs.gov/instructions/i2210):
- `PriorYearTax` = prior-year Form 1040 **line 24** (total tax) from the actual return,
  after any amendments.
- `PriorYearPct` = **110%** if prior-year AGI > **$150,000** (>$75,000 if married filing
  separately); **100%** if prior-year AGI ≤ those thresholds.
- **Always calculate and report both tests independently:**
  1. **Current-year test:** 90% × projected current-year total tax.
  2. **Prior-year test:** 100% or 110% × prior-year total tax, depending on prior-year AGI.
  For each, show the annual amount, the cumulative amount due for each quarter, and
  whether payments meet it. Say plainly when a test is **unreachable**, and why
  (for example, the remaining time or available payments cannot close the gap, an earlier
  installment was already missed, or the prior-year test is unavailable because no
  full 12-month prior-year return was filed). If an input is missing, mark that test
  `UNVERIFIED` and name the input; still calculate the other test as far as possible.
- `RequiredAnnual` = min(`PriorYearPct` × `PriorYearTax`, 90% × projected current-year
  total tax). If the current-year projection is unknown, the prior-year figure alone is
  only provisional.
- Under the regular method, each required installment is **25%** of `RequiredAnnual`.
  Cumulative share due: Q1 (Apr 15) **25%**, Q2 (Jun 15) **50%**, Q3 (Sep 15) **75%**,
  Q4 (Jan 15) **100%**.
- Withholding counts as paid evenly across the four quarters, unless the taxpayer elects
  actual dates. Estimated payments count on the dates paid; a later estimated payment
  does not erase an earlier quarter's underpayment.
- `PaidToDate` (per quarter) = cumulative share × full-year withholding (or actual-date
  withholding if elected) + estimated payments made by its deadline.
- Cumulative underpayment per quarter (`Due`) = max(0, cumulative share ×
  `RequiredAnnual` − `PaidToDate`). Report this shortfall separately from the penalty
  itself, which also depends on how long the amount remained unpaid.
- Year-end tax-loss harvesting lowers current-year tax. Under the regular method it
  therefore lowers **every** quarter's required installment, as long as the 90%
  current-year amount is the binding one.
- If income was back-loaded, mention **Form 2210 Schedule AI (annualized income
  installment method)**, which can lower earlier required installments.

Steps:
1. **Build a complete income inventory before any "no penalty" verdict.** Cover every
   institution and account the taxpayer had this year, including accounts opened, closed,
   or transferred during the year. Include other issuers from the ledger and mail.
   - Wages (every employer).
   - Brokerage dividends and interest, including money-market and sweep accounts and
     reinvested dividends.
   - T-bill interest and bank interest.
   - Account-transfer (ACAT) and sign-up bonuses, which are taxable as other income.
   - Realized gains and losses, with each short- or long-term classification verified.
   - Equity compensation, private-company sales, tender proceeds, and M&A or escrow
     payouts, found by scanning cash deposits and transfers as described above, without
     double-counting amounts already included in wages or realized P&L.
   - Any other income found in the statements or ledger.

   List each item with its amount, the months covered, and its source document
   (see the [ledger template](references/tax-ledger-template.md)). A zero must also be
   supported by a document. **If any institution or month is not covered, the verdict is
   `UNVERIFIED`, not "no penalty"**; name what is missing.
   **Never answer "covered", "$0 due", or "no payment needed" from brokerage income
   alone.** Wages, withholding, every account, all bonuses (including taxable
   account-transfer bonuses), and estimated payments must each be sourced. Otherwise the
   verdict is `UNVERIFIED` and the output lists every missing item.
2. Get `PriorYearTax` and prior-year AGI from the **actual prior-year return**, and
   check for any amended return (Form 1040-X); use the amended figures if one exists.
   A ledger entry or memory alone is not verification.
3. Get YTD withholding from the latest paystub for each employer (also 1099 withholding)
   and estimated payments from Direct Pay / EFTPS receipts in mail or the ledger.
   **Tie every estimated payment and prior-year overpayment credit to the tax year and
   quarter stated on the receipt or IRS account transcript.** A payment made around
   January 15 is often the **prior** year's Q4 installment; an April payment may settle
   the prior year's balance or pay the current year's Q1. Verify either way rather than
   assigning by calendar date alone. A verified zero needs a source (for example, the
   IRS account transcript); absence from one search is not proof of zero.
4. Confidence label: `EXACT` when the income inventory is complete and current- and
   prior-year tax, withholding, and payments are all sourced; otherwise
   `ESTIMATE — missing <item>`. Flag any unverified withholding, such as a future
   paycheck, separately and show the result both with and without it.
5. **Margin:** show full-year `RequiredAnnual` minus total payments, and the
   corresponding difference for each quarter (positive = shortfall, negative = surplus). If it is covered but thin (the
   surplus is under 5% of the required amount, for example), say it is **at risk** and
   name the unverified inputs that could flip it.
6. Save the dated record described above, then confirm it was saved.
7. Output: lead with `Pay $<Due> by <deadline> via IRS Direct Pay`,
   `$0 — covered by safe harbor`, `at risk`, or `UNVERIFIED`. Then give **exact**
   shortfall figures for Q1–Q4 and for the full year, each with the withholding amount
   and its source document, plus the confidence label, both safe-harbor tests, the inputs with sources,
   the link to the saved record, and https://www.irs.gov/payments/direct-pay. Do not round away a small difference. Note
   state estimated tax separately if the state requires it.

## Routine behavior
- **Quiet when clean:** scheduled runs send nothing when every expected form is accounted
  for (Mode A) or `Due` = $0 in every quarter with `EXACT` confidence and no thin margin (Mode B).
  Always send when something is missing, a payment is due, the result is `UNVERIFIED`
  or at risk, an earlier verdict is superseded, or confidence is `ESTIMATE` on a number
  that could change the result.
- Write ledger status updates back every run, and save the dated check record every run,
  including quiet runs. Add any newly found one-off gain to the taxable event log and
  run the safe-harbor check in that same quarter.
- Keep reports short: decision first, then the missing items or payment, then sources.

## Output shape
```
<Mode> — <TAX_YEAR> — <date>
Result: <all forms accounted for | N missing | Pay $X by <date> | $0 — covered by safe harbor | at risk | UNVERIFIED>  [EXACT | ESTIMATE — missing <item>]
Safe harbor (Mode B):
- 90% current-year: <$ amount> — <met | short $X | unreachable — why | UNVERIFIED>
- 100%/110% prior-year: <$ amount> — <met | short $X | unreachable — why | UNVERIFIED>
Quarterly schedule: <confirmed | created | missing — flagged>
Record: <link to saved dated record>
Missing / action:
- <issuer> — <form> — <why> — <source>
Human checklist (only if needed):
- [ ] <issuer> — <form> — <URL/place> — <why>
```
