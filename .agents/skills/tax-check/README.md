# tax-check

Checks that every tax form made it onto the return, and that quarterly estimated taxes
are on pace to avoid an underpayment penalty. Educational only, not licensed tax advice.

## Why it exists
- **Non-cash equity income gets missed.** RSU vests and option exercises are W-2 wages
  even when no cash arrives, and the W-2 can go to paper mail or another inbox.
- **Forms are spread out** across employers, equity portals, brokers, crypto exchanges,
  paper mail, and secondary inboxes, so one missing form is easy to overlook.
- **Lumpy gains** (tender offers, big sales) can leave quarterly payments short and
  trigger a Form 2210 penalty.

## How it works without logins
Broker, payroll, equity-portal, and IRS sites are often logged out or blocked by MFA, so
the skill walks a 4-tier evidence ladder and never stalls on a login:
1. **Always reachable:** connected mail search, portfolio/equity sheets, prior-year
   return, the private ledger, public block explorers.
2. **Drop folder:** PDFs/CSVs the user saves once (paystub, IRS Wage & Income Transcript,
   1099s, equity transaction CSV, statements). One yearly drop replaces repeated logins
   because the files stay readable on every later run.
3. **Already-open browser tab:** read only if already signed in; never log in or retry.
4. **Human micro-checklist:** one short list naming exact issuer, form, URL, and why.

## Setup
1. Install as a symlink to this repo (same as the other skills):
   ```bash
   ln -s <REPO>/.agents/skills/tax-check <SKILLS_DIR>/tax-check
   ```
2. Create a private folder outside the repo, `<PRIVATE_TAX_DIR>`, and copy
   [`references/tax-ledger-template.md`](references/tax-ledger-template.md) to
   `<PRIVATE_TAX_DIR>/tax-ledger.md`. Fill in last year's issuers and total tax.
3. Optional: create `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/` and drop tax PDFs/CSVs there.
4. Never commit the ledger, drop folder, or transcripts to a public repo.

## Routine prompts (times in ET)

| Routine | Schedule (ET) | Cron |
|---|---|---|
| Tax Document Completeness Sweep — pre-file | Feb 15, Mar 15, 9:00 AM | `0 9 15 2,3 *` |
| Tax Document Completeness Sweep — pre-file | Apr 1, 9:00 AM | `0 9 1 4 *` |
| Tax Document Completeness Sweep — transcript reconciliation | Jun 1, 9:00 AM | `0 9 1 6 *` |
| Quarterly Safe-Harbor Underpayment Check | Jan 5, Apr 5, Jun 5, Sep 5, 9:00 AM | `0 9 5 1,4,6,9 *` |
| Event-driven logging | On demand, when an equity or sale event happens | — |

Set the routine time zone to `America/New_York` so the ET times hold across DST.

### 1. Tax Document Completeness Sweep
```
Run the tax-check skill (SKILL.md), Mode A, for tax year <TAX_YEAR>.
Private ledger: <PRIVATE_TAX_DIR>/tax-ledger.md
Drop folder: <PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/
On Feb 15, Mar 15, and Apr 1: pre-file sweep (A1) — check every roll-forward issuer and
every logged RSU vest, option exercise, tender offer, sale, and crypto disposal has its
form; flag equity-comp sales whose 1099-B cost basis is not stepped up.
On Jun 1: post-file reconciliation (A2) — diff the IRS Wage & Income Transcript in the
drop folder against the filed return, issuer by issuer and box by box; if the transcript
is not there, put the 4-step download on the human checklist.
Use the 4-tier evidence ladder; never log in or wait on MFA. Update the ledger.
Stay quiet if everything is accounted for; otherwise send the missing items with sources
and one human checklist. Never submit or amend a return.
```

### 2. Quarterly Safe-Harbor Underpayment Check
```
Run the tax-check skill (SKILL.md), Mode B, for tax year <TAX_YEAR>.
Private ledger: <PRIVATE_TAX_DIR>/tax-ledger.md
Drop folder: <PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/
Compute the safe-harbor target: 110% of prior-year total tax (Form 1040 line 24), or 100%
if prior-year AGI was $150,000 or less ($75,000 or less if married filing separately);
use 90% of projected current-year tax if lower and known. Compare YTD withholding plus
estimated payments with the cumulative share due this quarter (25/50/75/100%).
Send one line: "Pay $X by <deadline> via https://www.irs.gov/payments/direct-pay" or
"$0 — covered by safe harbor", with EXACT or ESTIMATE confidence and sources.
If a needed number is missing, ask only for it (e.g. latest paystub YTD federal
withholding). Stay quiet when $0 is due with EXACT confidence. Never make a payment.
```

### 3. Optional event-driven logging
```
Log this event in the tax-check private ledger <PRIVATE_TAX_DIR>/tax-ledger.md:
<EVENT: RSU vest | option exercise | ESPP purchase | tender offer | stock/crypto/real-estate sale | foreign gift | residency move> on <DATE>.
Record issuer, form it will generate (e.g. W-2, 1099-B), shares/amount, value per share,
tax withheld, and the source link. Mark the expected form "expected". Do not change
anything else.
```
