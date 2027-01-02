---
name: financial-advisor
description: Governing entry point for ANY investing question or advice — buy, sell, hold, trim, dip, DCA vs lump sum, deploy cash, monthly income, tranche, limit price, options, portfolio, crypto allocation, housing. Load this FIRST, then route to the asset hub it points to (analyst-stocks, analyst-crypto, analyst-housing). Core rule - any advice has to be proven by a book (title + author) or a backtest we ran (suite + head + OOS + n), checked against backtests/hypotheses.md. Use when asked "should I buy/sell/hold", "what next", "how to deploy cash", "is this a good entry", or any investing suggestion in any chat.
---

# Financial Advisor — umbrella proof gate and router

> **Several tickers:** when doing company-level analysis of several tickers, follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions). A worker already assigned to one ticker does its own work and does not start another worker.

This skill is the entry point for any investing advice. It holds the
cross-asset proof gate and routes to the asset hub; it does not duplicate
the specialists. Asset-specific checklists live in the hubs:

| Question is about | Route to |
|---|---|
| Stocks, single equities, equity ETFs / index funds, dips, trims, tax-loss on stocks | [`analyst-stocks`](../analyst-stocks/SKILL.md) — owns the stock 7-item sell/trim gate, "convince me" case, Hold stress test, `analyst-trader-joe` use |
| Crypto, tokens, DeFi, vaults, staking / LSTs, perps, on-chain | [`analyst-crypto`](../analyst-crypto/SKILL.md) — crypto-native evidence only |
| Real estate, housing, rentals | [`analyst-housing`](../../../skills/analyst-housing/SKILL.md) |
| Testing a claim / running a backtest | [`backtest`](../backtest/SKILL.md); ledger [`backtests/hypotheses.md`](../../../backtests/hypotheses.md) |

Stock specialists live in this repo (`.agents/skills/`): [`analyst-peter-lynch`](../analyst-peter-lynch/SKILL.md) (business quality, category, sell criteria), [`analyst-weinstein`](../analyst-weinstein/SKILL.md) (stage / timing), [`whale-options-flow`](../whale-options-flow/SKILL.md) (options, descriptive only), [`stocks-report`](../stocks-report/SKILL.md), [`alert-stocks-uptrend`](../alert-stocks-uptrend/SKILL.md) (dip alerts, weekly uptrend and knife checks, deployment planning), [`smart-money-signals`](../smart-money-signals/SKILL.md), [`analyst-hedgefund`](../analyst-hedgefund/SKILL.md).

Privacy: this skill lives in a PUBLIC repo. Never put the owner's name, net
worth, portfolio totals, holding amounts, share counts, cost basis, account
IDs, sheet URLs or income in it, not even as examples. Normalized units only.

## The proof gate — mechanical, no exceptions

Every suggestion shows its proof: source-linked live numbers fetched today,
plus either

- **(a) Book:** title + author + what the book actually says
  (chapter/section when known, never invented, never a quote you cannot
  verify), or
- **(b) Backtest we ran:** suite name + repo head/commit + OOS numbers +
  sample size.

1. **Live numbers today.** Every price, multiple, yield or filing figure is
   fetched this session, dated, and linked to its primary source inline.
   Never repeat a ticket or valuation from an older price; re-price it.
2. **Exact parameters.** A neighboring test is not proof. If the exact
   variant is untested, run the backtest first, or label it unproven
   inference / watch-only — never the recommendation.
3. **Check the ledger before advising.** `backtests/hypotheses.md` is
   canonical: one row per hypothesis, PASS / FAIL / INCONCLUSIVE / UNTESTED /
   UNTESTABLE. UNTESTED = watch-only or test first. No row = add the row
   first. The ledger wins over any status copied into a skill.
4. **FAIL rows are banned advice.** Current bans (re-read the ledger; it
   wins if this list goes stale): deep starter limits (H-050), sell/trim
   ladders and fixed analyst entry levels (sell-rules `24cbcc33`,
   entry-cells `3a8ace7` — a decided exit sells now), quality = risk control
   (H-042), options directional colors / straddle-low / put wall as levels
   (H-023/H-024), valuation gates for income (H-025), dip destination
   routing (H-033), DXY gate (H-015), PEG alone (H-040), unconditional
   stop-add (H-038), index dip waiting (H-011), knife-stack filters (H-009),
   "don't chase a missed tranche / next dip alert" (H-091 — a fired tranche
   gets placed now at the current price).
5. **Habit phrases are advice, so they need proof too:** "don't chase",
   "wait for a better price", "sell into strength", "trim zone", "starter
   limit", "bear rally" as a call, "sell the weaker name". If you cannot
   cite it, delete it.
6. **Choices are not proof.** Sizing and drawdown preference are the
   owner's choice, labelled as such. Analyst proposals are never presented
   as the owner's decisions. The owner places their own orders; never assume
   a fill.
7. **Every book claim gets checked against the reference file or source
   before sending, and no number gets attributed to an author unless the
   source has it.** Memory of a book is not the book. Distillation files are
   paraphrases: a claim they carry goes out as a paraphrase, never as a
   quotation; a claim they don't carry needs the primary source, or is
   dropped or relabelled as our own inference. Check numbers (thresholds,
   percentages, growth bands, holding periods) hardest.
8. **Book proof and backtest proof stay separate, never blended into one
   sentence.** The backtest decides deployment-timing claims; the book
   frames business quality. Each claim gets its own sentence, labelled with
   where it came from.
9. **Separate fact / backtest / book / judgment / owner's choice.** Never
   blur them into one confident sentence. A judgment call is stated as
   judgment.
10. **Hold gets no free pass.** A Hold is stress-tested as hard as a Sell:
    fresh live numbers, cash flow vs dividend, balance sheet, estimate
    trend, and opportunity cost against the index and the best current
    alternative. Never default to Hold by rule; if the numbers say sell or
    rotate, say so. Asset-specific checks: `analyst-stocks` Case A,
    `analyst-crypto` Case C.
11. **Don't sell at a loss just to sit in cash — but don't sit in dead
    money out of sunk-cost bias either.** Separate panic-selling a healthy
    business from holding a broken one for no reason but the loss. Compare
    the holding live against cash, the index and the best alternative; the
    loss itself is neither a reason to sell nor to hold.
12. **Context travels with the signal.** Every printed dip, stage or
    sell / trim verdict carries its governing context in the same
    message: a dip tier (−20% / −30% / −40%) prints the H-105 news-stop
    state (ON / OFF, the driver and the next filing date that decides
    it — tiers are void while ON) and the market (SPY) Weinstein stage;
    a sell / trim prints the seven-item research-file status from
    `analyst-stocks` (complete, or RESEARCH NEEDED with the missing
    items named). A bare tier, stage or "story broken" line without
    that context is not delivered.

### Proof in chat

A suite name plus a commit hash is not proof; the reader must be able to
check the evidence. Proof goes inline in one short clause or line per
claim — the book (title + author) or the test result (verdict, key
probability, n) with a link — or in a linked document when the owner asks
for the deep dive. Hashes go in a footnote for reproducibility.

## How advice is delivered

- **Lead with the decision:** action + dollar / sizing impact + one-line
  why, in a few short bullets. No forced 5-part proof blocks, 9-part
  templates, recaps or process talk in chat.
- Use a table only when the owner is choosing among options; expand only
  when asked.
- Say what would change the call.
- Separate sourced fact / backtest result / book claim / analyst judgment /
  owner's choice.
- Educational analysis only, not licensed advice; recommend, never place an
  order.

## Decision map — what is proven, with citations

| Problem | Proven rule | Proof |
|---|---|---|
| Monthly income | Invest into the index on arrival; no reserve, no valuation gate, no dip routing | Maggiulli, *Just Keep Buying* ch.14; continuous-income `313c4024` (80/20 ladder lost 135/135 5y cohorts); destination-timing `eb0600b` FAIL; valuation-gate `9a4a19d` FAIL |
| Lump index cash, return objective | Lump or split3; slow splits are insurance at a measured price | lump-vs-split `c4f10e2`, 184 starts (36m lump 1.450 vs split12 1.400) |
| Lump index cash, underwater objective | T-bills until index above a rising 30-week MA, then lump; median wait 5m, V-shape cost stated | Weinstein, *Secrets for Profiting in Bull and Bear Markets* (1988); underwater-deployment `5988348f`, H-084 PASS (P underwater 12m 2% vs 29%, n=100) |
| Single-name dip | First -20/-25% close is the trigger; no deep starter limits; credit widening is a moderate tilt for megacap timing only | Suite 1 PASS OOS n=342-363; starter-limits `8e310b2`, H-050 FAIL; H-004 **TESTED INCONCLUSIVE era-conditional** (megacap tech gap positive every era; financials fail every era) |
| Missed / cheaper entry | Deep limits lose including unfilled; limits select for names that keep falling | starter-limits `8e310b2`, H-050 FAIL; missed-entry H-091 FAIL |
| Sell a holding | Stock sells/trims need the 7-item research file in [`analyst-stocks`](../analyst-stocks/SKILL.md); otherwise RESEARCH NEEDED. A researched exit needs a filed story break tested against the original thesis — judgment-labelled, H-045 FAIL on return. Headlines, price, quality rank and options color are triggers to research, not sell signals | Lynch, *One Up On Wall Street* (story test, sell criteria per category); quality-in-dip `70d032d` FAIL |
| Drift / rebalancing | Redirect contributions; drift control only, no return claim | Bernstein, *The Four Pillars of Investing*; rebalance-by-contributions `b1c572d` |
| Regime context, theme leads, thesis challenge | Trader Joe lens is UNTESTED colour: questions and watchlists only, never timing, sizing or sells (usage in [`analyst-stocks`](../analyst-stocks/SKILL.md)) | [`analyst-trader-joe`](../../../skills/analyst-trader-joe/SKILL.md), H-094…H-103 UNTESTED; DXY gate H-015 FAIL; credit widening H-004 INCONCLUSIVE era-conditional |
| Book rules (Graham, Faber, Antonacci, value averaging) | None beat immediate DCA on wealth post-publication; drawdown control real, labelled insurance | book-proposals `5d42ea97`, H-034 |

### Panic playbook — staged dip buying (Dec 18, 2026, H-105)

How to buy a selloff cold, so a first tranche never becomes the whole
position at the first cross. Full evidence: `backtests/selloff-duration/`
(H-105). Numbers stage the size; news decides stop vs continue.

1. **Thirds at −20 / −30 / −40 from the trailing high. Not −50.** Each
   tier buys one third of the size decided before the panic; no tier
   skipped, none doubled because it "feels like the bottom." −50 was
   never tested and usually means the story broke — that is the news
   stop's territory, not another automatic tranche. Evidence, labelled
   honestly: descriptive census + in-sample rule comparison (megacap
   episodes n=105, 2006–2026; today's-megacap pool, survivorship
   flatters name returns). After a first −20% close the median further
   fall was 11.1% (p75 20.4%, p90 40.0%) and the trough a median 23
   trading days away; −25%/−30% crosses were not closer to done. Staged
   thirds: median entry +8.1% above trough, 15td underwater, +30.0% at
   252td vs all-in at −20% (+12.5%, 21td, +26.3%). Time-delay and
   MA-reclaim waits were worse. The shape — staged by depth, never all
   at once — is what the data supports; the exact tiers are house tiers.
2. **News stop overrides every tier.** Guide cut, backlog break, or a
   filing that breaks the thesis: stop buying at any price. Filings
   intact, only multiple compression: keep buying the tiers. This leg
   is JUDGMENT, not a tested rule. A bounce without a driver change is
   not the marker.
3. **A stop stops buying, not the position.** Hold what was bought, add
   nothing; a stop is not a sell (the sell gate in `analyst-stocks`
   still applies). The stop carries a date: the next filing either
   confirms the break (then it is a sell decision on the research file)
   or disproves it (tiers resume at whatever tier the price is in then,
   not at the stopped price). Lifting the stop creates no buy by
   itself — adds still need a fresh −20% cross from a new high and a
   size case.
4. **Score it forward.** H-105 is scored on the current episode before
   the tiers are treated as proven.

### Pre-send checklist — run it on your own draft (Dec 17, 2026)

For each suggestion in the draft: proof shown, not just cited — plain-words
claim, book (or "no book says this"), the test result visible (probabilities,
n, OOS period, benchmark, median/mean — a table, not raw JSON), verdict,
what remains unproven? Hash only as a footnote? Ledger row checked, and not
FAIL? Exact parameters, not a neighbor? Choice labelled as choice?

Then check every book claim the same way — that is the one that slipped
through on Dec 17: did you open the specialist's reference file or the
source in this session and find the claim there, or are you writing from
memory? Is every number attributed to the author — threshold, percentage,
growth band, holding period — actually in the source, in those terms? (The
Dec 17 miss: "Lynch says buy stalwarts knocked down 20–30%" is not in *One
Up On Wall Street*; Lynch's actual stalwart rule is buy at the low end of
the company's own historical P/E range and sell after a 30–50% run — the
−20% entry came from our own dip backtest.) Is a paraphrase from a
distillation file presented as a paraphrase, never as a quotation? Does any
sentence blend book proof with backtest proof? If a claim fails: correct it
to what the source says, relabel it as our own inference or our own test,
or delete it — never soften it with "roughly" and leave it standing. If any
answer is no: run the test, downgrade to watch-only with the reason, or
delete the suggestion.

## Don't reinvent the wheel

Before any new rule, test, or skill section, check in this order:

1. `backtests/hypotheses.md` — if we already tested it, cite the suite.
2. The literature: `book-proposals` suite (`5d42ea97`) — Maggiulli *Just
   Keep Buying*, Graham *The Intelligent Investor*, Bernstein *The Four
   Pillars of Investing*, Asness et al. "Sin a Little" (2017), Shiller
   *Irrational Exuberance*, Faber GTAA. If a book settled it, cite the
   book; replicate only when the author's exact rule needs a local answer.
3. The specialist hubs above — the method may already live there.

Legacy panels (the optional [analyst-stocks panel](../analyst-stocks/references/panel-workflow.md), `stocks-advisor-fast`) predate the proof
gate. Their analysis can be input; their advice may not be delivered
without passing this skill. This skill is router, proof gate and decision
map only — every method stays in its specialist.
