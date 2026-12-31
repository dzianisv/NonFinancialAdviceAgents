---
name: tax-advisor
description: Single entry point for US federal personal tax work — gathering every tax document and income source, quarterly estimated-tax safe-harbor / underpayment checks (Form 2210), pre-filing document completeness, post-filing IRS Wage & Income Transcript reconciliation, and line-by-line review of a drafted Form 1040 / 1040-X (including the Form 8606 backdoor-Roth line 7 vs line 8 check). Use when the user asks "did I miss a W-2/1099", "did you get income from all sources", "am I underpaying estimated tax", "quarterly tax check", "is there a penalty", "reconcile my IRS transcript", "check my 1040-X", or before telling a user their tax is final, safe from an underpayment penalty, or that a drafted or amended return is ready to sign or mail. Also use when an RSU vest, option exercise, tender offer, or large sale happens and should be logged for tax season. For sizing a tax-loss harvest, use tax-loss-harvesting.
license: MIT
metadata:
  domain: personal-finance
  jurisdiction: us-federal
---

# Tax Advisor — gather, estimate, review, gate

One skill for personal US federal tax checks. It catches the failures that cost money: a
**missed income form or income source** (especially a non-cash equity W-2, unemployment
benefits, or a payout that appears only as a cash deposit) found after filing, **quarterly
underpayment** that triggers a Form 2210 penalty, and a **drafted return with a wrong form
line**. Educational analysis only, not licensed tax advice; a CPA should review anything
material or unusual.

| Part | Use for |
|---|---|
| [Part 1 — Gather documents and build the income inventory](#part-1--gather-documents-and-build-the-income-inventory) | Every run starts here: evidence ladder, cash-deposit scan, full inventory |
| [Part 2 — Quarterly estimated tax / safe harbor](#part-2--quarterly-estimated-tax--safe-harbor) | "Am I underpaying?", "how much do I pay by Jan 15?", Form 2210 |
| [Part 3 — Return review and reconcile](#part-3--return-review-and-reconcile) | Pre-file completeness, IRS transcript reconciliation, drafted 1040 / 1040-X and Form 8606 |
| [Part 4 — Final pre-delivery gate](#part-4--final-pre-delivery-gate) | Last check before any tax answer leaves the agent |

Loss-harvest sizing, lot selection, wash-sale mechanics and replacements live in
[tax-loss-harvesting](../tax-loss-harvesting/SKILL.md). This skill supplies the income
inventory and the safe-harbor figures that skill needs.

## Shared rules

- **Pull the data yourself.** Get every figure from the taxpayer's institutions: connected
  mail, connectors / APIs, signed-in browser sessions, and files already saved in the
  private tax folder. Sign in when a login is needed and a sanctioned sign-in path exists.
  Never ask the user for data that can be pulled from a financial institution, a payroll or
  equity portal, the IRS, mail, or saved files.
- **Do not re-pull what is already obtained.** Reuse statements, exports and transcripts
  already downloaded. Pull again only when something needed is missing from them, or the
  answer needs data for a later date than they cover.
- **Never stall on a login wall.** If a site cannot be reached after trying the available
  access paths, record it as a missing item and continue with the other sources.
- Put a **source next to every number**: mail thread, file path, sheet cell, transcript
  page, statement, or public URL. Unsourced numbers are labeled `ESTIMATE`.
- **Never** print a full SSN/ITIN, street address, bank/brokerage account number, or
  password. Last 4 digits at most.
- **Never** submit, e-file, sign, or amend a return, and **never** initiate a payment.
  Output what to file/pay; the human does it.
- Keep all personal state (ledger, drop folder, transcripts, check records) **outside this
  repo**. This skill is public: never write names, account numbers, or personal amounts
  into it.
- **Save a dated record of every check** (see below). No record means the check didn't happen.
- **No verdict without complete data.** Never say "covered", "$0 due", "no payment
  needed", "safe", "final", or "ready to sign" while any required input is missing. Say
  **not enough data to decide** (status `UNVERIFIED`), list every missing item in
  **bold**, and go get it first.
- **Compute only from the Part 1 inventory — never from a prior estimate.** A summary
  sheet, a notes page, or another model's earlier output is a lead, not a source. When
  two builds disagree, the one built from primary records with the later source dates
  governs. When a figure is superseded, strike or replace it in its own record in the
  same session — a stale figure left standing will be quoted again (2026-12-30: a
  shortfall verdict was computed from a Dec 29 estimate row while a fuller audit build
  already existed).
- **One set of figures across every surface.** When the same tax figures live on more
  than one surface (ledger, sheet tab, audit tab, notes page), a check that changes
  any of them updates or explicitly flags every other surface in the same session.
  Surfaces left disagreeing are listed as a missing item.

## Dated record of every check
Every check, manual or scheduled, complete or incomplete, gets its own dated record in
the private notes location the user chose (outside this repo). Save it even when a
scheduled run stays quiet. If the user has not chosen a location, use their existing
private tax ledger location and note where it was saved; flag it if nothing can be saved.

For a safe-harbor check, record:
- Date and time, part, tax year, and quarter.
- Income by source, with amounts, sources, and anything missing.
- Withholding by source, and estimated payments with each payment's tax year and quarter.
- Required payment amount and its deadline.
- Both safe-harbor tests and their results, including when either test is unreachable.
- The final verdict given to the user, confidence label, and missing items.

For a document-completeness or return-review check, record the date, part, tax year,
findings, missing items, and verdict. Append a new record for each rerun; never overwrite
an earlier one. Link a superseding record to the earlier verdict and say why it changed.
Reopen the saved record to confirm it was written, and link it in the output. If saving
fails, tell the user that the check is not recorded.
At the start of a check, compare saved records with the quarterly due dates so far: any
past quarterly check without a record is a missed check. Flag it and cover that quarter now.

## Private state (outside the repo)

| Item | Default location | Purpose |
|---|---|---|
| `tax-ledger.md` | `<PRIVATE_TAX_DIR>/tax-ledger.md` (local private folder, private Drive, or private notes page) | Roll-forward issuer list, taxable event log, YTD payments, per-form status |
| Drop folder | `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/` | Statements, PDFs/CSVs saved or pulled during the year |

Template: [`references/tax-ledger-template.md`](references/tax-ledger-template.md).
If the ledger is missing, build a draft from the evidence gathered in Part 1, save it to
the private location the user named (or propose one), and say it was newly created.

Ledger contents:
1. **Roll-forward issuer list** — every W-2 / 1099 / K-1 issuer from last year's return.
   Each must be accounted for this year (`received`, or `n/a` with a reason such as
   "account closed <date>"). A silent issuer never silently disappears.
2. **Taxable event log** — recorded when events happen: RSU vest, NSO/ISO exercise, ESPP
   purchase, tender offer, private-stock sale, real-estate sale, large crypto disposal,
   unemployment or other government benefits, foreign gift/inheritance over $100,000
   (Form 3520 watch), state residency move, new employer, broker or bank.
3. **YTD payments** — federal/state withholding per paystub, withholding on 1099 income
   (including unemployment), estimated payments with date, tax year and quarter, and
   confirmation number (last 4 only).
4. **Status per form** — `expected` / `received` / `entered-in-return` /
   `verified-on-transcript` / `n/a`.

## Part 1 — Gather documents and build the income inventory

### Evidence ladder

Work down the ladder, but pull whatever is needed yourself at each level.

**Level 1 — already available, no new login**
- Statements, exports, paystubs, returns and transcripts already saved in the drop folder
  `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/` or the private ledger. Read every file there.
- Connected mail search (all connected inboxes) for the tax year and the following
  Jan–Apr: `W-2`, `W-2c`, `1099`, `1099-B`, `1099-DIV`, `1099-INT`, `1099-G`,
  `1099-MISC`, `1099-NEC`, `1099-R`, `1099-DA`, `1099-K`, `K-1`, `RSU`, `NSO`,
  `ISO`, `ESPP`, `vest`, `exercise`, `tender offer`, `equity`, `unemployment`,
  `benefit payment`, `tax document`, `tax form available`, `Form 3520`,
  `estimated payment`, `Direct Pay`, `EFTPS`, `bonus`, `money market`, `escrow`,
  `paying agent`, `merger`, `acquisition`, `letter of transmittal`.
- Portfolio / equity spreadsheets and notes tracking vests, exercises, and realized sales.
- Prior-year return PDF or summary (issuer list, total tax, AGI, withholding).
- Cash deposit and transfer history for every bank and brokerage account (see below).
- Public block explorers for the taxpayer's wallet addresses (crypto disposals).

**Level 2 — institutions, pulled by the agent**
- Use connectors / APIs for banks, brokerages and payroll where available.
- Otherwise use a signed-in browser session, signing in through the sanctioned sign-in
  path when needed, and download the statements, activity exports, realized gain/loss
  reports and tax documents for the period.
- Save what you download to the drop folder so later runs can reuse it.
- Do not guess or retry passwords, and do not loop on a failing login.

**Level 3 — human-only steps**
Only for things the agent truly cannot do: a sign-in step only the user can complete
(for example an identity approval or a one-time code sent to the user), paper mail,
an inbox or encrypted store the agent cannot reach, or a fact only the user knows
(for example whether accounts exist outside the US). Output **one** checklist. Each line
names the **exact issuer, exact form or step, exact place, and why**:
`- [ ] <ISSUER> — W-2 — <payroll portal or paper mail> — RSU vest on <date> creates W-2 wages; confirm it arrived by Feb 15`
Ask only for the 1–2 items that change the answer.

### Cash deposits and transfers (every part)
Scan incoming cash deposits, wires, and transfers for the whole period in **every** bank
and brokerage account, including closed and transferred accounts. Private-company sales,
tender offers, and M&A payouts paid through a paying agent or escrow agent often appear
only as a plain cash deposit. They may be absent from the broker's realized P&L and from
Form 1099-B. Unemployment and other government benefits also arrive as deposits.

- Identify the sender and purpose of each deposit. Exclude verified transfers between the
  taxpayer's own accounts (match both sides), and exclude accounts that do not belong to
  the taxpayer. An unexplained deposit remains an open item; list it and mark the result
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

### Employer equity — trace the basis chain
When reconciling a sale or tender of employer stock, trace the cost basis back to
the original compensation event on the W-2 for the year it happened: Box 12 Code V
(NSO exercise spread), RSU vesting inside Box 1 wages, or an ESPP Form 3922. The
amount already taxed as wages is the basis credit — the later sale is taxed only on
the gain above it. After a spinoff or split, pre-split events appear under the
**predecessor** employer's name and EIN, never under the new company's; search the
predecessor before concluding an event is undocumented, and carry the basis through
the split (2026 tender of post-split shares: basis traced to a Code V line on the
predecessor's 2025 W-2).

### Full income and account inventory

**No tax or safe-harbor verdict until every row below is marked `verified`, `n/a` (with reason), or `UNVERIFIED` (missing).**

Build the inventory from last year's return and transcripts, connected mail, saved and
pulled statements, and portfolio/equity sheets. One row per account or issuer. Cover every
institution and account the taxpayer had this year, including accounts opened, closed, or
transferred during the year.

| Source | What to verify | Common miss |
|---|---|---|
| Every W-2, including former employers | Box 1 wages, box 2 federal withholding | Equity vest/exercise W-2s that arrive late or by paper mail |
| Every taxable brokerage | YTD dividends (ordinary vs qualified), interest, realized short- and long-term gains/losses | — |
| Brokerages **closed, zeroed, or transferred (ACATS) mid-year** | Activity from Jan 1 to the transfer/close date | The receiving broker's statement starts at the transfer; the old broker's Jan–transfer dividends and sales are missing |
| Money-market / cash-sweep positions | Dividends through the date the account moved | Account moved to another broker mid-year; partial-year dividends dropped |
| Equity portals (cap-table / stock-plan administrators) | Vest, exercise, tender, secondary-sale records; acquisition dates; tax basis | **Private tender offers paid by a paying agent are wired as cash and often do not appear in the broker's realized gain/loss report.** Reconcile deposits against equity-portal records |
| Single-member LLC / Schedule C accounts | Revenue vs deductible expenses | Owner capital contributions and draws are **not** income or expense |
| Bank, Treasury, savings interest | 1099-INT amounts | Small accounts |
| **Unemployment compensation (Form 1099-G, box 1)** | Total benefits paid, federal and state withholding (box 4), repayments | Deposits from a state unemployment agency not matched to any form; net deposits after withholding taken as the gross amount |
| **State-paid benefits and other government payments** (paid family/medical leave, disability, other Form 1099-G amounts such as taxable grants or state tax refunds) | Amount, payer, which box/form reports it, whether it is taxable | Treated as a transfer or ignored because no broker statement shows it |
| Transfer (ACAT) and sign-up bonuses | Taxable cash bonuses reported as other income | Bonus treated as a transfer between the taxpayer's own accounts |
| Crypto exchanges / on-chain (only accounts the taxpayer owns) | Disposals, staking/earn income | Ownership — see below |
| Foreign funds held in a US broker (PFICs: e.g. Canadian/Irish/other non-US ETFs, closed-end bullion trusts) | One **Form 8621 per PFIC per year** while held; QEF/mark-to-market election status from the first-year 8621; fund's PFIC Annual Information Statement (QEF ordinary earnings + net capital gain, which is income even with no distribution and increases basis) | Treated as an ordinary US ETF because it trades on a US exchange; QEF inclusion missing from Schedule D; election made but 8621 never attached to the filed return |
| Securities lending / fully-paid lending programs | Lending fees and substitute payments in lieu of dividends (usually Form 1099-MISC, taxed as ordinary income, **not** qualified dividends) | Counted as qualified dividends, or ignored as tiny |
| Retirement accounts (IRA, Roth IRA, HSA) | Distributions, conversions, rollovers, contributions (1099-R, 5498, 5498-SA); purchases of the same securities sold at a loss in taxable accounts | A taxable-account loss whose replacement was bought in an IRA within 30 days (loss permanently disallowed); HSA purchases treated the same way are a risk to flag |
| Foreign financial accounts | FBAR (FinCEN 114) if aggregate non-US accounts exceed $10,000 at any time; Form 8938 above its thresholds (assets held at a US broker are not reported on 8938) | Assumed none without checking records and, if still unknown, asking |
| Prior-year return and carryforwards | Form 8606 line 14 basis carried to this year; capital-loss carryforward; prior-year overpayment credited to this year | Using original figures after the prior year was amended |

List each income item with its amount, the months covered, and its source document. A zero
must also be supported by a document (for example a closed-account statement or the IRS
account transcript); absence from one search is not proof of zero.

**Ownership check (mandatory).** For every account, confirm whose taxpayer ID it is under
before counting it. Accounts owned by a parent, spouse filing separately, or another third
party are listed as `excluded — not taxpayer's` with the evidence, never silently included
or silently dropped. If ownership is unclear, it is `UNVERIFIED`.

**Missing-item rule.** While any active, closed, or transferred account lacks a YTD
statement or equivalent record, the verdict is **not enough data to decide**. Say so in the
first line and list each missing item in **bold**, e.g. **UNVERIFIED: <broker> YTD realized
gain/loss statement**. Never write "final", "safe", "nothing left to check", or
"guarantees $0 penalty" while an item is missing.

## Part 2 — Quarterly estimated tax / safe harbor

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

### Safe-harbor math (the only copy)

Sources: https://www.irs.gov/instructions/i2210 · https://www.irs.gov/publications/p505 ·
26 U.S.C. § 6654: https://www.law.cornell.edu/uscode/text/26/6654. Verify current-year
figures there.

- `PriorYearTax` = prior-year Form 1040 **line 24** (total tax) from the actual return.
  If the prior-year return was amended, use the amended total tax.
- `PriorYearPct` = **110%** if prior-year AGI > **$150,000** (>$75,000 if married filing
  separately); **100%** if prior-year AGI ≤ those thresholds.
- **Always calculate and report both tests independently:**
  1. **Current-year test:** 90% × projected current-year total tax, **including NIIT**
     (Form 8960) and other additional taxes.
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
  actual dates (26 U.S.C. § 6654(g)(1)). Withholding therefore helps every quarter, even
  for a job started mid-year or paid late in the year. Estimated payments count on the
  dates paid; a later estimated payment does not erase an earlier quarter's underpayment,
  so a Q4 payment by Jan 15 does not fix Q1–Q3.
- `PaidToDate` (per quarter) = cumulative share × full-year withholding (or actual-date
  withholding if elected) + estimated payments made by its deadline.
- Cumulative underpayment per quarter (`Due`) = max(0, cumulative share ×
  `RequiredAnnual` − `PaidToDate`). Report this shortfall separately from the penalty
  itself, which also depends on how long the amount remained unpaid.
- No penalty if the tax owed at filing after withholding and credits is under **$1,000**
  (26 U.S.C. § 6654(e)).
- Year-end tax-loss harvesting lowers current-year tax. Under the regular method it
  therefore lowers **every** quarter's required installment, as long as the 90%
  current-year amount is the binding one. A December loss can clear earlier quarters that
  a January payment cannot. Sizing the loss is in
  [tax-loss-harvesting](../tax-loss-harvesting/SKILL.md), and a harvest sized from this
  run inherits this run's status: while the run is `UNVERIFIED` or `ESTIMATE`, the
  harvest plan is provisional and no penalty target from it is stated as fact.
- If income was back-loaded, mention **Form 2210 Schedule AI (annualized income
  installment method)**, which can lower earlier required installments. If income was
  front-loaded (for example a large gain early in the year), Schedule AI usually does not
  help; say so rather than suggesting it.

### Character of income, verified not assumed
- Short-term vs long-term: long-term requires holding **more than one year**. Use the
  verified acquisition, exercise, vest, or delivery date from equity-portal or broker
  records and the sale/tender trade date. If the date is unverified, show both cases.
- Dividends: use 1099-DIV box 1a vs box 1b. Money-market **fund** payouts are reported
  as dividends (https://www.irs.gov/publications/p550) and are generally nonqualified
  (ordinary) when the fund earns interest; do not assume they are qualified.
- Substitute payments from securities lending are ordinary income, not qualified dividends.

### Steps
1. **Complete Part 1 first.** The full income and account inventory must be done before any
   "no penalty" verdict. It must include wages (every employer), dividends and interest
   (including money-market, sweep and reinvested dividends), T-bill and bank interest,
   ACAT and sign-up bonuses, realized gains and losses with verified character,
   equity compensation, private-company sales, tender and escrow payouts, unemployment
   compensation, state-paid benefits and other government payments, PFIC inclusions, and
   any other income found. **Never answer "covered", "$0 due", or "no payment needed"
   from brokerage income alone.** Wages, withholding, every account, all bonuses, all
   benefits, and estimated payments must each be sourced. Otherwise the verdict is
   `UNVERIFIED` and the output lists every missing item.
2. Get `PriorYearTax` and prior-year AGI from the **actual prior-year return**, and
   check for any amended return (Form 1040-X); use the amended figures if one exists.
   A ledger entry or memory alone is not verification.
3. Get YTD withholding from the latest paystub for each employer (also withholding on
   1099 income such as unemployment) and estimated payments from Direct Pay / EFTPS
   receipts in mail or the ledger.
   **Tie every estimated payment and prior-year overpayment credit to the tax year and
   quarter stated on the receipt or IRS account transcript.** A payment made around
   January 15 is often the **prior** year's Q4 installment; an April payment may settle
   the prior year's balance or pay the current year's Q1. Verify either way rather than
   assigning by calendar date alone.
4. Confidence label: `EXACT` when the income inventory is complete and current- and
   prior-year tax, withholding, and payments are all sourced; otherwise
   `ESTIMATE — missing <item>`. Flag any unverified withholding, such as a future
   paycheck, separately and show the result both with and without it.
5. **Margin:** show full-year `RequiredAnnual` minus total payments, and the
   corresponding difference for each quarter (positive = shortfall, negative = surplus).
   If it is covered but thin (the surplus is under 5% of the required amount, for
   example), say it is **at risk** and name the unverified inputs that could flip it.
6. Save the dated record described above, then confirm it was saved.
7. Output: lead with `Pay $<Due> by <deadline> via IRS Direct Pay`,
   `$0 — covered by safe harbor`, `at risk`, `not enough data to decide`, or
   `UNVERIFIED`. Then give **exact** shortfall figures for Q1–Q4 and for the full year,
   each with the withholding amount and its source document, plus the confidence label,
   both safe-harbor tests, the inputs with sources, the link to the saved record, and
   https://www.irs.gov/payments/direct-pay. Do not round away a small difference. Note
   state estimated tax separately if the state requires it.

### If a payment is due — mechanics
- Use **one** Form 2210 method on the return. Ticking two methods (e.g. actual
  withholding dates **and** the default even spread) lets the IRS discard the
  favorable one and recompute its own way (2025 return: both boxes ticked, the IRS
  spread the withholding evenly and billed more than the filed penalty).
- Pay early enough for the payment to **settle** before the deadline, counting
  weekends and federal holidays; a payment initiated on the deadline that settles
  days later is late for that quarter (2025 Q4 payment settled after a holiday
  weekend). Record the confirmation number in the ledger the same day.

## Part 3 — Return review and reconcile

### 3.1 Pre-file completeness sweep (Feb 15, Mar 15, Apr 1)
1. Read the ledger; list roll-forward issuers and logged events.
2. Gather evidence with the Part 1 ladder and inventory; update statuses.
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
     vest date. Check the **cost basis is stepped up** to the value already taxed as
     wages; broker 1099-B basis for equity comp is often $0 or wrong, so an unadjusted
     basis means paying tax twice.
   - Missing 1099-B / 1099-DIV / 1099-INT / 1099-G / 1099-DA / 1099-MISC / 1099-NEC /
     1099-R / K-1 versus accounts seen in mail, sheets, deposits, or on-chain activity.
   - Unemployment compensation, state-paid benefits and other government payments are on
     the return (Schedule 1) with any withholding credited.
   - Every PFIC has its Form 8621, and a prior-year QEF or mark-to-market election was
     actually attached to the filed return.
   - Foreign gifts/inheritances over $100,000 from individuals: Form 3520.
   - Foreign accounts: FBAR / Form 8938 status resolved, not assumed.
   - State traps: residency move mid-year (part-year returns, income sourced to each
     state), states that tax capital gains as ordinary income, states with no estimated
     payment credit carried from withholding.
4. Output: short list of missing/uncertain forms with source, then the human-only
   checklist if any.

### 3.2 Post-file IRS transcript reconciliation (Jun 1; Wage & Income transcripts are usually complete by late May)
Get the **Wage & Income Transcript** for `<TAX_YEAR>` from
https://www.irs.gov/individuals/get-transcript: read it from the drop folder if already
saved; otherwise download it yourself through a signed-in session. Only if the sign-in
needs a step only the user can complete, put that step on the human-only checklist.

Then diff **every issuer and every box** on the transcript against the filed return:
wages (W-2 box 1), federal withholding (box 2), 1099 amounts (including 1099-G), and
equity income reported through W-2. Report each mismatch with transcript page and return line.
- Something on the transcript but not on the return → candidate **Form 1040-X**. The
  refund window is generally 3 years from filing the original return or 2 years from
  paying the tax, whichever is later. If tax was underpaid, amending sooner limits
  interest.
- Something on the return but not on the transcript → usually fine (transcript lags,
  K-1s and some forms appear late or not at all); verify against the source form.
- Non-cash equity: shares withheld for tax are **withholding**, not missing income.
  Multiple employers in one year can withhold more Social Security than the annual wage
  base; the excess is a credit on **Schedule 3** — check it was claimed.

### 3.3 Line-by-line PDF audit before handing over any 1040 or 1040-X

Before saying a drafted return or amended return is ready to sign or mail:

1. Export the generated PDF from the tax software. Convert it with
   `pdftotext -layout <file>.pdf <file>.txt` and read every page, including attached
   schedules and forms.
2. Build an audit table: **form → line → value on PDF → source document → source value →
   match / mismatch**. Sources are the W-2s, 1099-R, 1099-B, 1099-DIV, 1099-INT, 1099-G,
   K-1s, and IRS transcripts (Account Transcript, Return Transcript, Wage & Income
   Transcript).
3. For a 1040-X, check columns A (original), B (net change), and C (corrected) on every
   changed line, and that the explanation names every change. Check that every required
   attachment (for example Forms 8606 and 8621) is included.
4. Any mismatch → fix it in the tax software, regenerate the PDF, and **re-run the whole
   audit** on the new PDF. Do not hand over a return with an open mismatch.

#### Backdoor Roth / Form 8606 mandatory check

Form: https://www.irs.gov/pub/irs-pdf/f8606.pdf · Instructions: https://www.irs.gov/instructions/i8606

| Line | Meaning | Check |
|---|---|---|
| 1 | Current-year nondeductible traditional IRA contributions | Matches the contribution records / Form 5498 |
| 2 | Total basis in traditional IRAs carried in | **Read from the prior-year Form 8606 line 14 PDF.** Never guess or infer it |
| 6 | Value of all traditional IRAs on Dec 31, plus outstanding rollovers | Year-end statements; a leftover balance makes part of the conversion taxable (pro-rata rule) |
| **7** | Distributions from traditional IRAs **not** converted or rolled over | **Must be $0 (or blank) for a pure Roth conversion.** A conversion amount here is an error |
| **8** | Net amount converted from traditional IRAs to Roth IRAs | **Must hold the converted amount.** Must match the 1099-R conversion and Form 5498 box 3 |
| 14 | Basis carried forward to next year | Recompute: line 3 minus line 13 |
| 15c | Taxable part of non-conversion distributions | Goes to Form 1040 line 4b |
| 16 | From line 8 | Equals line 8 |
| 17 | Nontaxable part of the conversion | From line 11 when Part I was completed |
| 18 | Taxable amount of the conversion | Line 16 minus line 17; goes to Form 1040 line 4b |

Also verify:
- **Form 1099-R**: box 1 gross distribution, box 2a taxable amount, box 7 distribution
  code, and the IRA/SEP/SIMPLE checkbox, and that the software's follow-up questions
  marked the amount as a **Roth conversion** (software that treats it as a plain
  distribution puts it on line 7).
- **Form 5329**: a distribution from a traditional IRA converted to a Roth IRA is not
  subject to the 10% additional tax on early distributions
  (https://www.irs.gov/instructions/i5329). Confirm no 10% penalty was added because the
  conversion was entered as a distribution. Separately, money later withdrawn from the
  Roth within 5 years can trigger recapture — flag it, do not assume it.
- Form 1040 lines 4a/4b agree with Form 8606 lines 15c + 18 (+ 25c if Part III applies).

**Never call a wrong IRS form line "cosmetic."** Line placement changes how the IRS and
its automated matching read the form; a conversion shown as a distribution can lead to a
mismatch or penalty notice even when the computed tax is the same. Fix it in the software
and re-audit the regenerated PDF before the user signs.

## Part 4 — Final pre-delivery gate

### No invented UI paths or stale facts
- **Never invent menu or click paths** for a brokerage, bank, payroll, equity-portal, IRS,
  or tax-software website or mobile app. Before giving steps, confirm them from the live
  page or the vendor's official help/FAQ found by search, and link that source. If you
  cannot confirm, say the path is unverified and give the official help link or use a
  statement export instead. If the user says a path you gave is wrong, do not defend it;
  re-verify.
- Accept whatever export format is available (CSV, PDF).
- **Never recycle an earlier verdict.** Reuse statements already obtained, but pull data
  again when something needed is missing or the answer needs data for a later date.
  Re-check prices and rules that can change for the day of the answer.
- Put a primary source (IRS form/instructions, statute, vendor page, statement file) next
  to every rule, threshold, and number.

### Pre-delivery checklist

Check every box before sending any tax verdict or drafted return:

- [ ] Part 1 inventory complete: every W-2, brokerage (including closed/transferred), money-market position, equity portal/tender, LLC account, interest source, unemployment / state benefit / government payment, and prior-year carryforward is `verified`, `n/a` with reason, or listed as a **bold** missing item.
- [ ] Ownership confirmed for every counted account; third-party accounts excluded with evidence.
- [ ] If any item is missing, the first line says **not enough data to decide** and names the missing items.
- [ ] For any drafted 1040/1040-X: PDF converted with `pdftotext`, every line matched to source forms and transcripts, mismatches fixed and re-audited.
- [ ] Form 8606 (if any IRA contribution/conversion): line 2 from prior-year line 14; line 7 vs line 8 correct for a conversion; lines 14, 16–18 recomputed; 1099-R code checked; no erroneous Form 5329 penalty.
- [ ] No form-line error described as "cosmetic".
- [ ] Both safe harbors computed (amended prior-year tax used if amended); withholding vs estimated-payment timing applied correctly.
- [ ] Holding periods and dividend character verified from records, not assumed.
- [ ] Every holding screened for PFIC status (non-US-domiciled fund, trust or holding company); each PFIC has a Form 8621 for the year with the issuer's annual information statement figures, and the prior-year election was actually attached to the filed return.
- [ ] Wash sales checked across every account the taxpayer and spouse own, IRAs and HSAs included; ACAT/sign-up bonuses and securities-lending payments classified by the form that reports them (often 1099-MISC), not as interest or qualified dividends.
- [ ] Foreign financial accounts checked (FBAR / Form 8938), not assumed absent.
- [ ] Loss-harvest amount (if given) was sized with [tax-loss-harvesting](../tax-loss-harvesting/SKILL.md).
- [ ] Every UI path verified from a live page or official documentation; sources linked.
- [ ] Dated record saved and linked.
- [ ] Nothing filed, signed, submitted, or paid by the agent.

## Routine behavior
- **Quiet when clean:** scheduled runs send nothing when every expected form is accounted
  for (Part 3) or `Due` = $0 in every quarter with `EXACT` confidence and no thin margin
  (Part 2). Always send when something is missing, a payment is due, the result is
  `UNVERIFIED` or at risk, an earlier verdict is superseded, or confidence is `ESTIMATE`
  on a number that could change the result.
- Write ledger status updates back every run, and save the dated check record every run,
  including quiet runs. Add any newly found one-off gain to the taxable event log and
  run the safe-harbor check in that same quarter.
- Keep reports short: decision first, then the missing items or payment, then sources.

## Output shape
```
<Part> — <TAX_YEAR> — <date>
Result: <all forms accounted for | N missing | Pay $X by <date> | $0 — covered by safe harbor | at risk | not enough data to decide / UNVERIFIED>  [EXACT | ESTIMATE — missing <item>]
Safe harbor (Part 2):
- 90% current-year: <$ amount> — <met | short $X | unreachable — why | UNVERIFIED>
- 100%/110% prior-year: <$ amount> — <met | short $X | unreachable — why | UNVERIFIED>
Quarterly schedule: <confirmed | created | missing — flagged>
Record: <link to saved dated record>
Missing / action:
- <issuer> — <form> — <why> — <source>
Human-only checklist (only if needed):
- [ ] <issuer> — <form or step> — <place> — <why>
```
