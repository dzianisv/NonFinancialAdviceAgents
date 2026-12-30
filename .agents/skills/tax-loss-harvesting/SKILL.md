---
name: tax-loss-harvesting
description: Practical playbook for tax-loss harvesting (TLH) in US taxable accounts — selling stocks, ETFs or crypto at a loss to offset capital gains and up to $3,000/year of ordinary income, while managing wash-sale risk. Covers lot selection, IRA and cross-account wash sales, replacement choices (different index provider, single-stock sell-and-rebuy, crypto), this year's tax cut versus the lasting gain, underpayment-penalty targets, and state rules. Use this whenever the user mentions tax-loss harvesting, TLH, wash sales, harvesting losses, offsetting capital gains, carrying forward losses, the $3K deduction, or asks what to do with an underwater taxable position. Trigger even when the user only describes the situation ("my fund is down and I have gains this year, can I do something?"). General tax information, not personalized tax advice.
license: MIT
compatibility: opencode
metadata:
  audience: retail-investors
  domain: personal-finance
  jurisdiction: us-federal
---

# Tax-Loss Harvesting (TLH)

Selling a taxable position at a loss to realize that loss for tax purposes, usually while staying invested. General tax information, not personalized advice; suggest a CPA review before filing when the amounts are meaningful.

TLH only works in **taxable** accounts. Losses inside IRAs, 401(k)s and HSAs are not deductible.

## 1. What a harvested loss is worth

**How losses are used** ([IRC 1211(b)](https://www.law.cornell.edu/uscode/text/26/1211), [IRC 1212(b)](https://www.law.cornell.edu/uscode/text/26/1212), [Pub 550](https://www.irs.gov/publications/p550)):
1. Short-term losses first net against short-term gains; long-term losses first net against long-term gains. A net loss of one type then offsets a net gain of the other.
2. Net loss beyond gains deducts up to **$3,000** of ordinary income a year ($1,500 married filing separately). This is a deduction, not $3,000 of tax saved.
3. The rest carries forward indefinitely and keeps its short- or long-term character.

**Rates that set the value:**
- Short-term gains and ordinary income: the ordinary rate.
- Long-term gains and qualified dividends: 0%, 15% or 20%. The 0% band for 2026 ends at $49,450 taxable income for single filers ($98,900 joint); for 2027, $51,050 ($102,100 joint) ([Rev. Proc. 2025-32](https://www.irs.gov/pub/irs-drop/rp-25-32.pdf), [IRB 2026-48](https://www.irs.gov/pub/irs-irbs/irb26-48.pdf)). Check the year's revenue procedure before quoting a threshold.
- **3.8% net investment income tax** on top, when modified AGI is over $200,000 single / $250,000 joint ([IRC 1411](https://www.law.cornell.edu/uscode/text/26/1411)). A loss that offsets gains can save this too.
- State tax (section 8).

**This year's cut vs the lasting gain.** Report both:
- *This year's cut*: the tax reduction on this year's return.
- *Lasting gain*: usually smaller. The replacement starts with a lower cost basis, so the saved tax comes back when it is sold. What remains is the rate difference (for example, a loss that offset short-term gains or ordinary income now, repaid later at long-term rates), the time value of the deferral, and any loss that is never repaid (replacement held until death and stepped up, given to charity, or proceeds kept in cash or spent). If the replacement is sold within a year at a gain, that gain is short-term.

A loss harvested in a low-income year, or against gains that would be taxed at 0%, is worth little.

## 2. The wash sale rule

A loss on **stock or securities** is disallowed if, within 30 days before or after the sale, the taxpayer buys, or contracts or options to buy, **substantially identical** stock or securities ([IRC 1091(a)](https://www.law.cornell.edu/uscode/text/26/1091)). The window is 61 days ([Treas. Reg. 1.1091-1(a)](https://www.law.cornell.edu/cfr/text/26/1.1091-1)). Rebuying is safe starting on day 31.

- **Taxable-account replacement:** the disallowed loss is added to the replacement's basis, so it is deferred ([1091(d)](https://www.law.cornell.edu/uscode/text/26/1091)).
- **IRA or Roth IRA replacement:** the loss is disallowed and the IRA's basis is **not** increased, so it is **lost permanently** ([Rev. Rul. 2008-5](https://www.irs.gov/pub/irs-drop/rr-08-05.pdf); [Pub 550](https://www.irs.gov/publications/p550)). The ruling covers IRAs only; treat 401(k) and HSA purchases as a risk, not as settled.
- **The broker may not report it.** Form 1099-B shows a wash sale only when the replacement has the same CUSIP and was bought in the same account. A loss is still nondeductible if unreported; enter code W and the disallowed amount on [Form 8949](https://www.irs.gov/instructions/i8949) yourself ([Pub 550](https://www.irs.gov/publications/p550)).
- **Counts as a purchase:** dividend reinvestment, recurring and automatic buys, employer-plan purchases, option exercises, and a spouse's or controlled corporation's purchase ([Pub 550](https://www.irs.gov/publications/p550)). Only acquisitions trigger it; an earlier sale does not.
- **Partial wash sales:** replacement shares are matched to sold shares in the order acquired; losses are applied in the order sold, or oldest-acquired first if same-day order is unknown ([Reg. 1.1091-1(b)–(c)](https://www.law.cornell.edu/cfr/text/26/1.1091-1)).
- **Recent lots:** shares of the same security bought in the prior 30 days and still held can wash the loss on older lots sold. Selling those recent lots in the same harvest removes them as replacements, as long as nothing substantially identical is bought in the 30 days after. Include recent lots that show a small gain if that keeps the order simple.

## 3. Choosing what to sell and which lots

- **Lot selection.** Without identification, the earliest lot is treated as sold ([Treas. Reg. 1.1012-1(c)](https://www.law.cornell.edu/cfr/text/26/1.1012-1); [Pub 550](https://www.irs.gov/publications/p550)), and brokers default to their own method, often FIFO. Pick the specific lots with the largest loss per share (highest cost) in the broker's lot-selection tool **before** the sale; identification must be made by settlement. Selling all shares makes lot choice irrelevant.
- **Least dollars sold.** Rank candidates by loss per $1 of sale proceeds. Harvest the highest first, as long as the position is one the owner would otherwise sell or can replace closely. Show, for each plan, dollars sold, loss realized, and shares left.
- **Size to a target.** Compute the loss that offsets this year's gains plus $3,000, and any smaller loss that meets an underpayment-penalty target (section 7). Don't harvest far beyond what is useful unless carryforward has clear value.
- **Story first.** A tax sale of a stock the owner wants to keep is fine if it is rebought or replaced; don't turn a tax decision into a sell call on the business.

## 4. Replacements

**Funds.** "Substantially identical" depends on all facts and circumstances ([Pub 550](https://www.irs.gov/publications/p550)). The IRS has **not ruled** on whether two ETFs or funds tracking the same index are substantially identical, including pairs from different issuers (for example two S&P 500 funds). Don't present same-index swaps as safe or as consensus. **Prefer a fund from a different index provider that tracks a different index** with similar exposure (for example S&P 500 to a total-market index, or one international index family to another). Compare expense ratio, holdings overlap, and tracking difference.

**Single stocks.** Shares of different companies are ordinarily not substantially identical ([Pub 550](https://www.irs.gov/publications/p550)). Two choices:
- Swap into a similar company or a sector fund, and stay invested.
- **Sell and rebuy the same stock on day 31.** Before recommending it, check the calendar for the 31 days: earnings, ex-dividend dates, investor days, index changes, court or regulatory dates, and known product or management events. Estimate the typical move over that span and compare it with the tax saved. Being out of the market is the cost.

**Crypto.** Digital assets are property, not currency ([Pub 550](https://www.irs.gov/publications/p550)), and §1091 covers only "stock or securities" ([statute](https://www.law.cornell.edu/uscode/text/26/1091)), so the wash sale rule does not currently apply to directly held crypto. Pending bills would change this; check their status each time:
- [H.R. 10357](https://www.congress.gov/bill/119th-congress/house-bill/10357), Digital Asset Tax Certainty Act: would apply wash sale rules to traded digital assets for dispositions after Sept 14, 2026. As of Dec 29, 2026, ordered reported by House Ways and Means on Sept 16, 2026; not passed by the House.
- [S. 5616](https://www.congress.gov/bill/119th-congress/senate-bill/5616), ADAPT Act: Senate companion that also includes wash sale rules. As of Dec 29, 2026, referred to Senate Finance on Sept 30, 2026.
- The 119th Congress ends Jan 3, 2027; unpassed bills expire then and would need reintroduction.

Shares of a crypto ETF or trust are generally treated as securities, so assume §1091 applies to a loss on the fund itself. Whether a coin and a fund holding that coin are substantially identical has not been ruled on.

**Stand-in cost.** For each candidate stand-in, compare the round-trip cost (spread or trading fee in and out, plus expense ratio for the holding period), custody, and how closely it tracks the sold position. Direct crypto trading fees can be many times a fund's spread for a one-month hold. Include the tracking gap as a risk, not just a cost.

## 5. Before selling: cross-account checks

Pull the data from the brokerages; don't ask the user for what the accounts show.

1. List every account that could buy the same security: all taxable brokerages, IRAs, Roth IRAs, 401(k) and employer plans, HSAs, robo-advisors, DRIPs, and a spouse's accounts.
2. Find purchases of the same or substantially identical security in the 30 days before, and anything scheduled in the 30 days after.
3. **Cancel open sell orders** (limit or stop) on the position, which could fill at an unwanted price or sell lots you meant to keep. **Pause recurring buys** and **turn off dividend reinvestment** for the security in every account, including retirement accounts.
4. Note ex-dividend dates in the window: a reinvested dividend is a purchase.
5. **Qualified-dividend holding period:** shares must be held more than 60 days in the 121-day period around the ex-dividend date for the dividend to be qualified ([Pub 550](https://www.irs.gov/publications/p550)). Selling recently bought shares can turn their dividends into ordinary income; usually small, but count it.

## 6. Workflow

1. Confirm taxable account and pull lots, prices, open orders, recurring buys and DRIP settings.
2. Set the target loss (gains + $3,000, or the penalty target).
3. Choose positions and lots (section 3), run the cross-account checks (section 5), and choose replacements (section 4).
4. Sell, selecting lots explicitly; buy the replacement the same day if staying invested.
5. Buy nothing substantially identical in any account for 30 days after the sale. Record the earliest rebuy date.
6. At filing, reconcile 1099-B with the cross-account wash sales the broker could not see, and adjust Form 8949.
7. Report: dollars sold, loss (short/long), this year's tax cut, lasting gain, penalty effect, and the dates to avoid buying.

## 7. Underpayment-penalty targets

The penalty applies when payments fall short of the required annual payment: the lesser of 90% of this year's tax or 100% of last year's (110% if last year's AGI was over $150,000) ([IRC 6654(d)](https://www.law.cornell.edu/uscode/text/26/6654)). No penalty if the balance due after withholding is under $1,000 ([6654(e)](https://www.law.cornell.edu/uscode/text/26/6654)).

- Each of the four installments (due Apr 15, Jun 15, Sep 15, Jan 15) is 25% of the required annual payment ([6654(c)–(d)](https://www.law.cornell.edu/uscode/text/26/6654)).
- Withholding is treated as paid evenly across the four installments unless the taxpayer shows when it was withheld ([6654(g)](https://www.law.cornell.edu/uscode/text/26/6654)). A late estimated payment counts only from the date paid, so a January payment fixes only the last installment.
- A loss realized by Dec 31 lowers the whole year's tax, which lowers every installment. So compute two targets: the **annual** shortfall, and the shortfall **per quarter**. A December loss can clear earlier quarters that a January payment cannot.
- Withholding counts toward the penalty even if paid late in the year, because of the even-payment rule.

Before giving any underpayment-penalty target or saying there is no penalty, run [`tax-check` Mode B](../tax-check/SKILL.md#mode-b--quarterly-estimated-tax-safe-harbor-check) (complete income inventory, margin, and verified withholding), and rerun it after the harvest.

## 8. State tax

States differ; check the state revenue department for the year and state of residence.
- **Washington** has no income tax but taxes long-term capital gains above a standard deduction ($290,000 for 2026) ([WA DOR](https://dor.wa.gov/taxes-rates/other-taxes/capital-gains-tax/do-you-owe-capital-gains-tax)). Short-term losses cannot offset the long-term gains it taxes ([WA DOR FAQ](https://dor.wa.gov/taxes-rates/other-taxes/capital-gains-tax/frequently-asked-questions-about-washingtons-capital-gains-tax)).
- **New Jersey** allows no carryback or carryover of losses, and a net loss in a category is not entered ([NJ-1040 instructions](https://www.nj.gov/treasury/taxation/pdf/current/1040i.pdf)).
- **Massachusetts** lets capital losses offset gains and up to $2,000 of interest and dividends, not other income ([Mass.gov](https://www.mass.gov/info-details/differences-between-ma-and-federal-tax-law-for-personal-income)).
- States with no income or capital gains tax give no state benefit, and the lower replacement basis costs nothing there later.

## 9. Data

TLH needs lot-level cost basis and purchase dates from the broker (API, export or statement), plus live prices. No single source sees every account, so build one list of purchases across all accounts and scan the ±30-day window before any harvest. Flag opportunities; never place trades without the owner's explicit go.
