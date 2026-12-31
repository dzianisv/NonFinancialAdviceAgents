---
name: tax-loss-harvesting
description: Practical playbook for tax-loss harvesting (TLH) in US taxable accounts — selling stocks, ETFs or crypto at a loss to offset capital gains and up to $3,000/year of ordinary income, while managing wash-sale risk. Covers lot selection, IRA and cross-account wash sales, replacement choices (different index provider, different companies, crypto), fundamental due diligence on every losing position, confidence scoring, this year's tax cut versus the lasting gain, underpayment-penalty targets, and state rules. Use this whenever the user mentions tax-loss harvesting, TLH, wash sales, harvesting losses, offsetting capital gains, carrying forward losses, the $3K deduction, or asks what to do with an underwater taxable position. Trigger even when the user only describes the situation ("my fund is down and I have gains this year, can I do something?"). General tax information, not personalized tax advice.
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

## Start here: step-by-step workflow

The owner places, changes and cancels every trade. The agent only prepares recommendations. Record
trades in the owner's portfolio and tax records only after the owner confirms the fills.

### Step 1 — Build the candidate list

1. Pull current positions, tax lots, adjusted cost basis, acquisition dates, open orders, recurring
   buys and dividend-reinvestment settings from all of the owner's accounts, and get today's prices.
   Do not ask the owner for data that financial institutions provide. **stocks-portfolio** can refresh
   the holdings.
2. Include **every position with an unrealized loss**: current value is below adjusted cost basis. Also
   include a losing tax lot inside a position that is profitable overall, and label it as a losing lot.
   Merge the same security held in several accounts into one row, keeping each account and lot in the
   working notes.
3. Exclude accounts that belong to someone else. Keep retirement-account losses out of the tax
   calculation; still check those accounts for wash sales.
4. For each candidate, read the owner's recorded **why bought** thesis and any previous verdict.
   **Never ask the owner why they bought it**, and never overwrite their words.

### Step 2 — Run due diligence on every candidate

Follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions). Start one worker per ticker, including each fund and crypto asset, and give it that
ticker's position, recorded thesis, current call, confidence and missing proofs. The main agent does
not read filings, articles or transcripts.

Each worker runs the hold-or-sell protocol consolidated in [stocks-report](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions) for its stock. It is
the single protocol for:

- Peter Lynch from the filings and Warren Buffett's moat, with full-text analysts weighted by track
  record and Morningstar as support;
- exactly one verdict per loser: **HOLD** (story intact and expected to recover) or **SELL** (story
  broken);
- the 100-point confidence score, the separate due diligence for every call under 75%, and the rule
  against flipping a verdict without a named new fact.

**Funds and crypto.** Include these in the same table. Analyze each one in its own worker under
[Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions), and put the applicable fund or crypto rules below into that worker's brief.

- **Funds:** check whether the exposure and purpose the owner bought remain intact, using the issuer's
  prospectus and latest shareholder report (index or strategy, fees, holdings, closure risk), plus
  analysts and Morningstar's fund rating. Mark company-specific cells "Not applicable" and give the
  reason. Use fund data in place of filing facts when scoring, and say so.
- **Crypto:** use [analyst-crypto](../analyst-crypto/SKILL.md) and crypto-native evidence only. Do not
  apply Lynch or Buffett; mark those cells "Not applicable" with that reason.

### Step 3 — Build the tax plan

Use the returned calls and the owner's tax lots. You may give the tax sizing to a separate worker that
reads the per-ticker files; see [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions).

1. **Set the target.** Pull realized gains and losses for this tax year from brokerage records,
   carryforwards from prior returns, and any underpayment-penalty calculation (sections 1 and 7).
   Compute the loss needed to offset net gains, plus up to $3,000 of ordinary income ($1,500 married
   filing separately), or the smaller amount that meets the owner's tax or penalty target. In the base
   plan, use only confirmed data. If a payment or withholding is expected but not received, show the
   result without it as the base plan and the result with it as a separate scenario.
   **The target inherits the tax-advisor run's status.** If the Part 1 / Part 2 run behind
   the target is `UNVERIFIED`, or its confidence is `ESTIMATE — missing <item>`, do not
   present the sized plan as final and do not state a penalty target as fact: label the
   plan provisional, name the missing inputs, and re-run Parts 1–2 when they land. Sizing
   to offset *confirmed realized gains* may proceed; sizing to a penalty or safe-harbor
   target may not.
2. **Order the sales.** First include all shares of positions whose story is broken (**SELL**). Deduct
   only their usable losses from the target.
3. **Fill any remainder only if useful.** If the target is still unmet, a partial sale of an intact
   holding may be proposed **for tax only** (sections 3 and 4). Keep its business verdict **HOLD** and
   label the action as tax-only. Explain the cost of being out of the position during the wash-sale
   window. Do not propose selling at lows to buy back on a rebound.
4. **Size each tax-only sale** at the latest price, lot by lot. **First** run the item 6
   wash-sale scan for every candidate: purchases in the prior 30 days, scheduled or
   recurring buys, DRIP, and IRA activity can disallow part of a lot's loss before it is
   sized. Size on the usable loss only.
   - `C` = adjusted cost per share = the lot's adjusted cost basis ÷ shares in the lot.
   - `P` = latest price; `F` = total selling fees for the proposed sale (usually $0).
   - `loss per share` = `C − P`.
   - If loss per share is zero or negative, skip that lot.
   - `R` = remaining loss needed = target − usable losses from sales already planned.
   - If `R` is zero or negative, stop. Otherwise
     **shares = ceil((R + F) ÷ (C − P))**, which with no fees is
     **ceil(remaining loss needed ÷ per-share loss)**. Round up to a whole share for a partial sale,
     unless the broker supports the fractional quantity you specify.
   - If the result exceeds the shares in the lot, use all shares in that lot, subtract that lot's usable
     loss, and repeat with the next lot.
   - Recalculate the realized loss at `P`: `shares × (C − P) − F`. It must cover `R`, unless shares ran
     out.
   - Give a **fill-price threshold**: `C − (R + F) ÷ shares`. Any fill above this price realizes too
     little loss. Recalculate the same threshold with **one extra share** and state the higher price
     above which that extra share is also insufficient. If the calculated threshold falls between
     cents, round it down to a tradable cent and verify by substituting it back. Do not exceed the
     shares available.
   - If the final partial sale spans several lots, use the weighted average adjusted cost of the shares
     sold in place of `C`, and recheck the threshold if the extra share comes from a different lot.
5. **Check character.** For each lot, classify the loss as **short-term** (held one year or less) or
   **long-term** (held more than one year), using the acquisition date, any wash-sale holding-period
   adjustment and the proposed sale trade date ([Pub 550](https://www.irs.gov/publications/p550)). Net
   short-term with short-term and long-term with long-term, then cross-net (section 1). Note if a lot
   will change character before the planned sale.
6. **Check wash sales — twice.** Run section 5 across every account, including IRAs: once
   before sizing (item 4), to exclude or haircut lots with known replacement purchases,
   and again after sizing, on the final sale list. Subtract any disallowed loss from the
   usable loss; do not count a disallowed loss toward the target. If the subtraction
   drops usable loss below the target `R`, return to item 4 and size the next lots;
   repeat until the target is covered or the lots run out.
7. **Say where the cash goes.** Name a specific destination for all proceeds, consistent with the
   owner's goal: for example a Treasury-bill fund or money-market fund if the owner needs cash, or a
   different investment that is not substantially identical (section 4). Explain the choice in one
   sentence. The owner makes that purchase too.
8. **Set the deadline.** For losses to count in the current tax year, the sale's **trade date** must be
   on or before the last trading day of the year. Check the exchange calendar for holidays and early
   closes, and give the date, time and time zone.

### Step 4 — Critic pass before delivery

Have a separate critic worker review the whole draft using the per-ticker files and their sources
([Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions)). Send corrections for a ticker back to that ticker's worker. Only if the host offers no
isolation, reopen every source yourself, one ticker at a time, and audit the draft line by line.
Do not approve a number from memory.

- [ ] Every losing position appears once in the table, including holds.
- [ ] Every number, quote, analyst rating and date matches its linked source. Fix mismatches; mark
      anything that cannot be checked **UNVERIFIED**.
- [ ] Each confidence score adds up, and every call initially under 75% received separate due diligence.
- [ ] No verdict changed without a named new fact.
- [ ] Recompute from the raw inputs: target loss, remaining loss, each lot's loss per share, share
      counts, both fill-price thresholds, expected loss, wash-sale disallowances, cash proceeds and
      totals. Confirm that one share fewer would miss the target when selling a partial tax-only lot.
- [ ] Refresh prices before sending. If a price changed enough to alter the plan, recompute the shares.
- [ ] Check short-term vs long-term character, netting, and this year's tax saving versus the lasting
      gain.
- [ ] Check the wash-sale window: purchases in the 30 days before and 30 days after, in every account,
      including IRAs. Set the earliest rebuy date to the sale date + 31 calendar days.
- [ ] List every open sell order to cancel and every DRIP or recurring buy to turn off **before**
      selling. Confirm the deadline.
- [ ] Run the [tax-advisor](../tax-advisor/SKILL.md) Part 4 final pre-delivery gate for the tax figures.

Fix any failure and repeat the affected checks before delivering.

### Step 5 — Deliver

Use the single table defined in [stocks-report's hold-or-sell section](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions):

| Asset | -% ATH | Lynch | Buffett | News | Unusual flows | Smart money | Final verdict |
|---|---|---|---|---|---|---|---|

Follow it with any remaining gaps for low-confidence calls, then this checklist:

- [ ] **Before selling:** the owner cancels each named open limit or stop sell order (account, shares,
      price) and turns off DRIP and recurring buys for each security being sold.
- [ ] **Sell:** for each sale, the generic account label (for example "taxable individual"), ticker,
      exact shares including the full fractional balance when selling all, specific lot and its
      acquisition date, expected **short-term** or **long-term** loss, and expected cash. Add the
      fill-price threshold for one extra share.
- [ ] **Totals:** expected usable short-term and long-term losses, compared with the target; total cash
      raised; this year's tax cut; lasting gain; penalty effect.
- [ ] **Cash destination:** where the cash goes and how much.
- [ ] **Deadline:** the last date and time to sell, with time zone.
- [ ] **No rebuying:** do not buy any harvested security or a substantially identical one in **any**
      account, including IRAs, until the stated date (sale date + 31 days), through dividend
      reinvestment or otherwise.
- [ ] **After fills:** the owner sends the fills; then update their private portfolio and tax records.

State plainly that the owner places all trades. This is educational analysis, not personalized advice.

# Tax rules and reference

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
- **Story first.** Decide HOLD or SELL from the business evidence using the hold-or-sell protocol in [stocks-report](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions). If more loss is still needed, a partial tax-only sale of an intact holding is allowed; keep its verdict HOLD and label the sale tax-only. Don't turn a tax decision into a sell call on the business.

## 4. Replacements

**Funds.** "Substantially identical" depends on all facts and circumstances ([Pub 550](https://www.irs.gov/publications/p550)). The IRS has **not ruled** on whether two ETFs or funds tracking the same index are substantially identical, including pairs from different issuers (for example two S&P 500 funds). Don't present same-index swaps as safe or as consensus. **Prefer a fund from a different index provider that tracks a different index** with similar exposure (for example S&P 500 to a total-market index, or one international index family to another). Compare expense ratio, holdings overlap, and tracking difference.

**Single stocks.** Shares of different companies are ordinarily not substantially identical ([Pub 550](https://www.irs.gov/publications/p550)). Two choices:
- Swap into a similar company or a sector fund, and stay invested.
- Do not recommend selling at a low and buying back the same stock on a rebound. Broken-story positions are not rebought. For a tax-only sale of an intact holding, the owner may independently decide to restore the position from day 31 onward. Mention the risk of being out of the market and check the calendar for the 31 days: earnings, ex-dividend dates, investor days, index changes, court or regulatory dates, and known product or management events. If using historical moves to estimate that risk, use [backtest](../backtest/SKILL.md).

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
3. Before the sale, the **owner** must **cancel open sell orders** (limit or stop) on the position, which can lock the shares or fill at an unwanted price or sell lots meant to be kept. The owner must also **pause recurring buys** and **turn off dividend reinvestment** for the security in every account, including retirement accounts. The agent does not make these changes.
4. Note ex-dividend dates in the window: a reinvested dividend is a purchase.
5. **Qualified-dividend holding period:** shares must be held more than 60 days in the 121-day period around the ex-dividend date for the dividend to be qualified ([Pub 550](https://www.irs.gov/publications/p550)). Selling recently bought shares can turn their dividends into ordinary income; usually small, but count it.

## 6. Execution and filing

1. The owner follows the delivered checklist and, if they choose to sell, selects the specific lots explicitly. For an intact holding, any replacement different investment can be bought the same day.
2. The owner buys nothing substantially identical in any account, including IRAs, for 30 days after the sale. The earliest safe rebuy date is 31 days after the sale. If parts of one security are sold on different days, use the last sale date.
3. After the owner confirms the fills, record the actual trades in their private portfolio and tax records.
4. At filing, reconcile 1099-B with the cross-account wash sales the broker could not see, and adjust Form 8949.
5. Report: dollars sold, loss (short/long), this year's tax cut, lasting gain, penalty effect, and the dates to avoid buying.

## 7. Underpayment-penalty targets

The safe-harbor math (90% of current-year tax, 100%/110% of prior-year tax, the four
installments, withholding timing, and the $1,000 rule) lives in one place:
[tax-advisor Part 2](../tax-advisor/SKILL.md#part-2--quarterly-estimated-tax--safe-harbor).

For a harvest, use that math to compute two targets: the **annual** shortfall, and the
shortfall **per quarter**. A loss realized by the last trading day of the year lowers the
whole year's tax, which can lower every installment, including earlier quarters that a
January payment cannot fix.

Before giving any underpayment-penalty target or saying there is no penalty, run
[tax-advisor](../tax-advisor/SKILL.md) Part 1 (complete income inventory) and Part 2
(margin and verified withholding), and rerun them after the harvest. If that run returns
`UNVERIFIED` or `ESTIMATE`, the harvest plan is provisional (Step 3.1) — no penalty
target is stated as fact until the run is `EXACT`.

## 8. State tax

States differ; check the state revenue department for the year and state of residence.
- **Washington** has no income tax but taxes long-term capital gains above a standard deduction ($290,000 for 2026) ([WA DOR](https://dor.wa.gov/taxes-rates/other-taxes/capital-gains-tax/do-you-owe-capital-gains-tax)). Short-term losses cannot offset the long-term gains it taxes ([WA DOR FAQ](https://dor.wa.gov/taxes-rates/other-taxes/capital-gains-tax/frequently-asked-questions-about-washingtons-capital-gains-tax)).
- **New Jersey** allows no carryback or carryover of losses, and a net loss in a category is not entered ([NJ-1040 instructions](https://www.nj.gov/treasury/taxation/pdf/current/1040i.pdf)).
- **Massachusetts** lets capital losses offset gains and up to $2,000 of interest and dividends, not other income ([Mass.gov](https://www.mass.gov/info-details/differences-between-ma-and-federal-tax-law-for-personal-income)).
- States with no income or capital gains tax give no state benefit, and the lower replacement basis costs nothing there later.

## 9. Data

TLH needs lot-level cost basis and purchase dates from the broker (API, export or statement), plus live prices. No single source sees every account, so build one list of purchases across all accounts and scan the ±30-day window before any harvest. Flag opportunities; never place or cancel trades. The owner places every trade.
