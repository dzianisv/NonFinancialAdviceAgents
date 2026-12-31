# tax-advisor

Gathers every tax document and income source, checks that quarterly estimated taxes are on
pace to avoid an underpayment penalty, checks that every form made it onto the return,
reconciles the IRS Wage & Income Transcript, and reviews a drafted Form 1040 / 1040-X line
by line. Educational only, not licensed tax advice.

Replaces the former `tax-check` and `tax-audit` skills.

## Why it exists
- **Non-cash equity income gets missed.** RSU vests and option exercises are W-2 wages
  even when no cash arrives, and the W-2 can go to paper mail or another inbox.
- **Forms and income are spread out** across employers, equity portals, brokers, banks,
  state agencies, crypto exchanges, paper mail, and secondary inboxes, so one missing
  source is easy to overlook.
- **Lumpy gains** (tender offers, big sales) can leave quarterly payments short and
  trigger a Form 2210 penalty.
- **A drafted return can carry a wrong form line** (for example a Roth conversion on
  Form 8606 line 7 instead of line 8) that changes how the IRS reads it.

## How it gathers evidence
The agent pulls the data itself and never asks the user for data it can pull:
1. **Already available:** statements, exports and transcripts already saved in the private
   tax folder, connected mail search, portfolio/equity sheets, prior-year return, the
   private ledger, public block explorers. Saved files are reused, not re-pulled, unless
   something is missing or a later date is needed.
2. **Institutions:** connectors / APIs, or a signed-in browser session, signing in through
   the sanctioned sign-in path when needed. Downloads are saved to the private tax folder.
3. **Human-only steps:** one short checklist, only for steps the agent truly cannot do
   (a sign-in step only the user can complete, paper mail, an unreachable inbox, or a fact
   only the user knows).

## Setup
1. Install as a symlink to this repo (same as the other skills):
   ```bash
   ln -s <REPO>/.agents/skills/tax-advisor <SKILLS_DIR>/tax-advisor
   ```
2. Create a private folder outside the repo, `<PRIVATE_TAX_DIR>`, and copy
   [`references/tax-ledger-template.md`](references/tax-ledger-template.md) to
   `<PRIVATE_TAX_DIR>/tax-ledger.md`. Fill in last year's issuers and total tax.
3. Optional: create `<PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/` for statements, PDFs/CSVs.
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
Run the tax-advisor skill (SKILL.md) for tax year <TAX_YEAR>: Part 1, then Part 3, then Part 4.
Private ledger: <PRIVATE_TAX_DIR>/tax-ledger.md
Drop folder: <PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/
On Feb 15, Mar 15, and Apr 1: pre-file sweep (3.1) — check every roll-forward issuer and
every logged RSU vest, option exercise, tender offer, sale, crypto disposal, unemployment
benefit and other government payment has its form; flag equity-comp sales whose 1099-B
cost basis is not stepped up.
On Jun 1: post-file reconciliation (3.2) — diff the IRS Wage & Income Transcript against
the filed return, issuer by issuer and box by box; download the transcript if it is not
already saved.
Pull data yourself from institutions; reuse files already saved. Update the ledger.
Stay quiet if everything is accounted for; otherwise send the missing items with sources
and one human-only checklist if needed. Never submit or amend a return.
```

### 2. Quarterly Safe-Harbor Underpayment Check
```
Run the tax-advisor skill (SKILL.md) for tax year <TAX_YEAR>: Part 1, then Part 2, then Part 4.
Private ledger: <PRIVATE_TAX_DIR>/tax-ledger.md
Drop folder: <PRIVATE_TAX_DIR>/Tax <TAX_YEAR>/
Follow every step of Part 2, including the complete income inventory from Part 1.
Lead with: "Pay $X by <deadline> via https://www.irs.gov/payments/direct-pay",
"$0 — covered by safe harbor", "at risk", or "not enough data to decide / UNVERIFIED",
followed by the required details and sources, with EXACT or ESTIMATE confidence.
If a needed number is missing, pull it yourself first; ask only for a human-only step.
Stay quiet only when the skill's Routine behavior rules allow it. Never make a payment.
```

### 3. Optional event-driven logging
```
Log this event in the tax-advisor private ledger <PRIVATE_TAX_DIR>/tax-ledger.md:
<EVENT: RSU vest | option exercise | ESPP purchase | tender offer | stock/crypto/real-estate sale | unemployment or government benefit | foreign gift | residency move> on <DATE>.
Record issuer, form it will generate (e.g. W-2, 1099-B, 1099-G), shares/amount, value per share,
tax withheld, and the source link. Mark the expected form "expected". Do not change
anything else.
```
