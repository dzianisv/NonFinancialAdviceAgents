---
name: tax-audit
description: Hard-gated pre-delivery audit for any US federal tax verdict — estimated tax, quarterly safe harbor (Form 2210), underpayment penalty, loss-harvest sizing, or a drafted Form 1040 / 1040-X. Use before telling a user their tax is final, that they are safe from an underpayment penalty, how much loss to harvest before Dec 31, or that a drafted or amended return is ready to sign or mail. Enforces a full account-completeness inventory with ownership checks, a line-by-line PDF audit of drafted returns (including the Form 8606 backdoor-Roth line 7 vs line 8 check), precise Form 2210 safe-harbor math, and no invented app/portal menu paths. Pairs with tax-check (document gathering) and tax-loss-harvesting (wash-sale mechanics).
license: MIT
metadata:
  domain: personal-finance
  jurisdiction: us-federal
---

# Tax Audit — delivery gates for tax verdicts and drafted returns

Use this skill as the **last check before any tax answer leaves the agent**. `tax-check`
gathers documents; this skill decides whether the answer is allowed to be called final,
safe, or ready to sign. Educational analysis only, not licensed tax advice.

## Failures this skill exists to prevent

| # | Failure | Gate |
|---|---|---|
| 1 | Tax or safe-harbor verdict given before every account was checked (brokerages closed or transferred mid-year, private tender offers paid by a paying agent, a money-market account moved to another broker, an LLC bank account) | Gate 1 |
| 2 | An account belonging to a family member or other third party counted as the taxpayer's income | Gate 1 |
| 3 | A drafted amended return handed over with a Roth conversion on Form 8606 line 7 (distributions) instead of line 8 (conversions), and the error called "cosmetic" | Gate 2 |
| 4 | Prior-year IRA basis assumed instead of read from the prior-year Form 8606 | Gate 2 |
| 5 | Safe-harbor gap computed from a partial income picture, or a January estimated payment described as curing earlier quarters | Gate 3 |
| 6 | Holding period (short- vs long-term) assumed instead of verified from acquisition dates | Gate 3 |
| 7 | Menu/click paths for a brokerage app or portal invented from memory and wrong | Gate 4 |

## Gate 1 — Full account-completeness inventory

**No tax or safe-harbor verdict until every row below is marked `verified`, `n/a` (with reason), or `BLOCKER`.**

Build the inventory from last year's return and transcripts, connected mail, statements
the user uploaded, and portfolio/equity sheets. One row per account or issuer:

| Source | What to verify | Common miss |
|---|---|---|
| Every W-2, including former employers | Box 1 wages, box 2 federal withholding | Equity vest/exercise W-2s that arrive late or by paper mail |
| Every taxable brokerage | YTD dividends (ordinary vs qualified), interest, realized short- and long-term gains/losses | — |
| Brokerages **closed, zeroed, or transferred (ACATS) mid-year** | Activity from Jan 1 to the transfer/close date | The receiving broker's statement starts at the transfer; the old broker's Jan–transfer dividends and sales are missing |
| Money-market / cash-sweep positions | Dividends through the date the account moved | Account moved to another broker mid-year; partial-year dividends dropped |
| Equity portals (cap-table / stock-plan administrators) | Vest, exercise, tender, secondary-sale records; acquisition dates; tax basis | **Private tender offers paid by a paying agent are wired as cash and often do not appear in the broker's realized gain/loss report.** Reconcile deposits against equity-portal records |
| Single-member LLC / Schedule C accounts | Revenue vs deductible expenses | Owner capital contributions and draws are **not** income or expense |
| Bank, Treasury, savings interest | 1099-INT amounts | Small accounts |
| Transfer (ACAT) and sign-up bonuses | Taxable cash bonuses reported as other income | Bonus treated as a transfer between the taxpayer's own accounts |
| Crypto exchanges / on-chain (only accounts the taxpayer owns) | Disposals, staking/earn income | Ownership — see below |
| Foreign funds held in a US broker (PFICs: e.g. Canadian/Irish/other non-US ETFs, closed-end bullion trusts) | One **Form 8621 per PFIC per year** while held; QEF/mark-to-market election status from the first-year 8621; fund's PFIC Annual Information Statement (QEF ordinary earnings + net capital gain, which is income even with no distribution and increases basis) | Treated as an ordinary US ETF because it trades on a US exchange; QEF inclusion missing from Schedule D; election made but 8621 never attached to the filed return |
| Securities lending / fully-paid lending programs | Lending fees and substitute payments in lieu of dividends (usually Form 1099-MISC, taxed as ordinary income, **not** qualified dividends) | Counted as qualified dividends, or ignored as tiny |
| Retirement accounts (IRA, Roth IRA, HSA) | Distributions, conversions, rollovers, contributions (1099-R, 5498, 5498-SA); purchases of the same securities sold at a loss in taxable accounts | A taxable-account loss whose replacement was bought in an IRA within 30 days (loss permanently disallowed) |
| Foreign financial accounts | FBAR (FinCEN 114) if aggregate non-US accounts exceed $10,000 at any time; Form 8938 above its thresholds (assets held at a US broker are not reported on 8938) | Assumed none without asking |
| Prior-year return and carryforwards | Form 8606 line 14 basis carried to this year; capital-loss carryforward; prior-year overpayment credited to this year | Using original figures after the prior year was amended |

**Ownership check (mandatory).** For every account, confirm whose taxpayer ID it is under
before counting it. Accounts owned by a parent, spouse filing separately, or another third
party are listed as `excluded — not taxpayer's` with the evidence, never silently included
or silently dropped. If ownership is unclear, it is a `BLOCKER`.

**Blocker rule.** While any active, closed, or transferred account lacks a YTD statement or
equivalent record, the verdict is **provisional**. Say so in the first line and list each
missing item in **bold** as a blocker, e.g. **BLOCKER: <broker> YTD realized gain/loss
statement**. Never write "final", "safe", "nothing left to check", or "guarantees $0
penalty" while a blocker is open.

## Gate 2 — Line-by-line PDF audit before handing over any 1040 or 1040-X

Before saying a drafted return or amended return is ready to sign or mail:

1. Export the generated PDF from the tax software. Convert it with
   `pdftotext -layout <file>.pdf <file>.txt` and read every page, including attached
   schedules and forms.
2. Build an audit table: **form → line → value on PDF → source document → source value →
   match / mismatch**. Sources are the W-2s, 1099-R, 1099-B, 1099-DIV, 1099-INT, K-1s,
   and IRS transcripts (Account Transcript, Return Transcript, Wage & Income Transcript).
3. For a 1040-X, check columns A (original), B (net change), and C (corrected) on every
   changed line, and that the explanation names every change.
4. Any mismatch → fix it in the tax software, regenerate the PDF, and **re-run the whole
   audit** on the new PDF. Do not hand over a return with an open mismatch.

### Backdoor Roth / Form 8606 mandatory check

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

## Gate 3 — Form 2210 / quarterly safe-harbor precision

Sources: https://www.irs.gov/instructions/i2210 · https://www.irs.gov/publications/p505 ·
26 U.S.C. § 6654: https://www.law.cornell.edu/uscode/text/26/6654

1. **Gate 1 must be clear first.** A safe-harbor gap computed from partial income is wrong. Confirm the verdict against [`tax-check` Mode B](../tax-check/SKILL.md#mode-b--quarterly-estimated-tax-safe-harbor-check).
2. **Compute both safe harbors** and use the lower one:
   - 90% of current-year total tax, **including NIIT** (Form 8960) and other additional taxes.
   - 100% of prior-year total tax, or **110%** if prior-year AGI was over $150,000
     (over $75,000 if married filing separately). **If the prior-year return was or will be
     amended, use the amended prior-year total tax** — it raises this threshold.
3. **Timing of payments** (26 U.S.C. § 6654(g)(1)): federal income tax withheld from wages
   is treated as paid in four equal parts on the four installment due dates, unless the
   taxpayer shows the actual withholding dates. Withholding therefore helps every quarter,
   even for a job started mid-year. **Estimated tax payments are credited on the date
   actually paid**, so a Q4 payment by Jan 15 does not erase underpayments for Q1–Q3.
   Mention Form 2210 Schedule AI (annualized income) when income was lumpy late in the year.
4. **Character of income, verified not assumed:**
   - Short-term vs long-term: long-term requires holding **more than one year**. Use the
     verified acquisition, exercise, vest, or delivery date from equity-portal or broker
     records and the sale/tender trade date. If the date is unverified, show both cases.
   - Dividends: use 1099-DIV box 1a vs box 1b. Money-market **fund** payouts are reported
     as dividends (https://www.irs.gov/publications/p550) and are generally nonqualified
     (ordinary) when the fund earns interest; do not assume they are qualified.
5. **Loss-harvest sizing before Dec 31** (only when withholding is short of the safe harbor):
   - Compute the tax reduction needed: current 90%-of-current-year figure minus withholding
     (and timely estimated payments), compared against the prior-year leg.
   - Convert that to a realized-loss amount using the taxpayer's **actual** marginal rate on
     the gains being offset (short-term losses offset short-term gains first, long-term
     losses offset long-term gains first), plus **3.8% NIIT** when MAGI is above the
     threshold ($200,000 single/head of household, $250,000 married filing jointly,
     $125,000 married filing separately — https://www.irs.gov/instructions/i8960).
     Net capital losses beyond gains offset at most $3,000 of ordinary income per year.
   - Check the wash-sale rule across **all** of the taxpayer's accounts, IRAs included
     (see `tax-loss-harvesting`), and that the loss positions are in taxable accounts.
   - Losses must be realized by **Dec 31** of the tax year to count for that year.
   - State the result as a range when any input (holding period, blocker) is unverified.

## Gate 4 — No hallucinated UI paths or unverified facts

- **Never invent menu or click paths** for a brokerage, bank, payroll, equity-portal, IRS,
  or tax-software website or mobile app. Before giving steps, confirm them from the live
  page or the vendor's official help/FAQ found by search, and link that source. If you
  cannot confirm, say the path is unverified and give the official help link or ask the
  user for a statement export instead. If the user says a path you gave is wrong, do not
  defend it; re-verify.
- Prefer accepting whatever export the user provides (CSV, PDF) over insisting on a format.
- **Never recycle prior-day figures or earlier verdicts.** Re-pull current statements,
  prices, and rules for the day of the answer.
- Put a primary source (IRS form/instructions, statute, vendor page, statement file) next
  to every rule, threshold, and number.

## Pre-delivery checklist

Check every box before sending any tax verdict or drafted return:

- [ ] Gate 1 inventory complete: every W-2, brokerage (including closed/transferred), money-market position, equity portal/tender, LLC account, interest source, and prior-year carryforward is `verified`, `n/a` with reason, or listed as a **bold blocker**.
- [ ] Ownership confirmed for every counted account; third-party accounts excluded with evidence.
- [ ] If any blocker is open, the first line says the result is provisional and names the blockers.
- [ ] For any drafted 1040/1040-X: PDF converted with `pdftotext`, every line matched to source forms and transcripts, mismatches fixed and re-audited.
- [ ] Form 8606 (if any IRA contribution/conversion): line 2 from prior-year line 14; line 7 vs line 8 correct for a conversion; lines 14, 16–18 recomputed; 1099-R code checked; no erroneous Form 5329 penalty.
- [ ] No form-line error described as "cosmetic".
- [ ] Both safe harbors computed (amended prior-year tax used if amended); withholding vs estimated-payment timing applied correctly.
- [ ] Holding periods and dividend character verified from records, not assumed.
- [ ] Every holding screened for PFIC status (non-US-domiciled fund, trust or holding company); each PFIC has a Form 8621 for the year with the issuer's annual information statement figures, and the prior-year election was actually attached to the filed return.
- [ ] Wash sales checked across every account the taxpayer and spouse own, IRAs and HSAs included; ACAT/sign-up bonuses and securities-lending payments classified by the form that reports them (often 1099-MISC), not as interest or qualified dividends.
- [ ] Foreign financial accounts asked about (FBAR / Form 8938), not assumed absent.
- [ ] Loss-harvest amount (if given) uses actual marginal rate + NIIT where applicable, respects the $3,000 limit and wash-sale rule, and is due by Dec 31.
- [ ] Every UI path verified from a live page or official documentation; every figure current as of today; sources linked.
- [ ] Nothing filed, signed, submitted, or paid by the agent.
