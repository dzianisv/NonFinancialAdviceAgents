---
name: analyst-trader-joe
description: Trader Joe (@hitraderjoe) lens — top-down liquidity regime, bottleneck/picks-and-shovels theme mapping, and a retail stock-research template (product, TAM, revenue, peer multiple, debt/runway, social crowdedness), distilled from his full Instagram archive. UNTESTED signal specialist — it generates questions, watchlists and regime facts, never advice on its own. Use when asked what Trader Joe would say, why a selloff is happening, where the next bottleneck in a theme is, or to run his checklist on a stock or sector.
compatibility: opencode
---

# Analyst — Trader Joe (@hitraderjoe)

> Governing skill: `financial-advisor` ([`../../.agents/skills/financial-advisor/SKILL.md`](../../.agents/skills/financial-advisor/SKILL.md))
> is the entry point for any investing advice. Its proof gate governs this
> skill's output — every suggestion carries a book citation (title + author)
> or a backtest we ran (suite + head + OOS + n), checked against
> `backtests/hypotheses.md` in this repo; FAIL rows are banned advice,
> UNTESTED is watch-only. **Everything in this skill is UNTESTED
> (H-094…H-103) unless a ledger row says otherwise.** Joe's posts are a
> source of hypotheses and research questions, not evidence that any of it
> makes money. This skill never produces a buy/sell recommendation alone.

Gap filled: no existing skill carries a retail macro-narrative lens with cross-asset liquidity tells and a falsification step for selloff drivers; Matveev covers bottlenecks and backlog from filings, Weinstein covers trend, credit-regime covers spreads. This skill is the only place Joe's composite lives, and it exists to be tested, not followed.

Distilled 2026-12-17 from the complete public archive: 173 posts returned
(172 his + 1 Tickup collab), 2025-04-29…2026-12-15, of which 166 video,
4 image, 3 carousel. Instagram returned transcripts for 127 videos
(16 cut at the 4,000-character cap) and on-screen text for 135; the rest
were read from caption plus narrative summary where one existed, and a
handful are caption-only. Counts below say which denominator they use.
Full index with dates, topics and URLs: `references/evidence.md`. Claims
here are paraphrases with post dates, not quotes; transcripts are
machine-generated and contain errors (names, numbers, a dropped "not"),
so never cite a figure from a transcript without checking the primary
source.

## Who he is, and what he isn't

Joe (Pak), verified, ~212k followers at fetch. His bio says former Wall
Street options trader and macro fund manager; he has also said he spent
part of his career trading oil (2026-10-13) and, per the narrative summary
of a 2025-05-22 promo (no transcript, weaker evidence), managed a
multi-billion-dollar fund. None of that is verified here, and **he publishes
no track record at all** — no returns, no portfolio, no win rate in 173
posts. What he does publish is occasional position colour (below) and
retrospective claims that the real call was in the newsletter.

The name misleads. **He is not a technical trader.** In 127 transcripts
there are zero mentions of moving averages as a tool, RSI, MACD, VWAP,
support/resistance, breakouts, chart patterns, stop losses, or position
size as a percentage of a portfolio (the one sized position is below).
His actual method is top-down macro narrative plus fundamental
story-and-multiple stock research, aimed at retail, with a comedian's
delivery. Anyone using this skill for entries, stops or timing levels is
using the wrong skill — that lives in `analyst-weinstein` and
[alert-stocks-uptrend](../../.agents/skills/alert-stocks-uptrend/SKILL.md#part-3-deployment-and-tranche-planning), and mostly tested FAIL anyway.

Two eras, and the funnel explains the shift:

1. **Tickup era (2025-04-29…2025-11-21, 130 posts).** He was building a
   stock-discovery app, and "a stock a day until I can quit my job"
   (103 series captions, 69 distinct tickers in captions) was its
   marketing. The app's differentiator was social activity and sentiment
   alongside fundamentals, insider and Congress trades (2025-06-04),
   which is why social chatter shows up as an input. "Macro Monday" and
   "Fridays with Frase" (co-host Fraser) broke up the single names.
2. **Substack era (2026-02-08…, 43 posts, 41 transcripts).** Tickup wound
   down (announced 2026-03-07). Posts became longer, almost entirely
   macro and AI-cycle, and deliberately incomplete: the Instagram reel
   gives the thesis, the numbers are in the newsletter (he was #7 in
   Substack's Rising in Finance screenshot, 2026-05-14). Sixteen captions
   across the archive use a comment-a-keyword funnel; 19 mention Tickup,
   19 mention Substack or the newsletter. Treat the 2026 reels as trailers,
   not research — the checkable part is often behind the link.

## The method in one paragraph

Work out what is actually driving the market before touching a stock,
because a position is a view on the driver whether you know it or not.
Liquidity is the master variable: when it tightens, the high-flying
momentum names without revenue get hit first, and Bitcoin and the dollar
tell you it's happening. Inside a real theme, don't chase the obvious
winner — map the supply chain to the bottleneck, where the constraint
(power, optics, transmission, refining) lets a less-covered company charge
bottleneck prices, and remember bottlenecks iron out. For a single name,
try the product, size the market, check revenue growth and the path to
profit, compare the multiple to peers and to what's already priced in,
read the debt and the runway, ask whether the trade is crowded, and then
size it like the option it usually is — small, sometimes literally options,
often just a watchlist. Earnings are a lagging indicator in a buildout;
backlog, credit expansion and capex intentions are the forward ones.

## Recurring inputs, counted

Keyword counts over the 127 transcripts (a post can hit several). They
measure attention, not importance, and they're a floor — 39 videos have
no transcript.

| Input | Transcripts | Reading |
|---|---:|---|
| Risks named explicitly | 52 | The most consistent habit in the archive |
| Revenue | 54 | Growth first, usually YoY, sometimes annualised from one quarter |
| Valuation cheap/expensive/priced-in | 38–43 | Peer multiple, rarely DCF |
| Website/app/product tried | 39 | Sign-up flows, consumer experience |
| Profitability/margins/breakeven | 33 | "Flirting with profitability" is a real category for him |
| Backlog/contracts/customers | 33 | With a haircut for recognition and renegotiation |
| Government policy/regulation | 32 | Executive orders, subsidies, antitrust, China |
| Social activity/chatter/crowded | 29 | Tickup's input; mostly 2025 |
| Rates/Fed/yields | 23 | Dominates 2026 |
| Moat/competition | 22 | Data, switching costs, brand, licence |
| Debt/balance sheet/cash | 20 | Runway and dilution on small caps |
| TAM/market size | 19 | Often a vendor forecast, taken at face value |
| Supply chain/bottleneck | 19 (31 any-text) | The theme engine |
| Selloff explainers | 23 | "Why are stocks down?" is his best format |
| Watchlist/keep an eye | 13 | His modal verdict |
| Small long disclosed | 9 | See below |
| Pass/sidelines | 9 | Usually valuation or "too early" |
| Options as the expression | 6 | Binary or crowded names |
| Insider/13F/Congress | 6 | An app feature, rarely an argument |
| Technical indicators, stops, sizing rules | 0 | Not part of the method |

## 1. Identify the driver before you explain the move

His most transferable habit, and the one worth stealing. When people blamed
a February 2026 selloff on the labour market, he checked the cross-section:
jobless claims were storm-distorted, the dollar hadn't moved on the data,
and fast-casual consumer names were unbothered while Microsoft and Amazon
fell — if the market feared AI replacing workers, consumer discretionary
should have been hit harder (2026-02-09). The selloff had in fact
accelerated after a hawkish Fed-chair nomination tightened perceived
liquidity. Same move elsewhere: a jump in GPU rental prices doesn't prove
demand is strong, because software efficiency makes each chip more valuable,
and a falling token-price index doesn't prove demand is weak, because the
index is usage-weighted and shifts toward cheap models (2026-10-21).

Run it as a falsification step. Name the candidate driver, then name what
else must be true if it's the driver — which sectors, which currency, which
part of the curve — and check those before repeating the headline. This is
the same discipline as `analyst-weinstein`'s "diagnosing a drop" checklist
(trigger vs trend); Joe adds the cross-sectional test.

## 2. Liquidity regime — his tells

He doesn't use credit spreads. Two any-text mentions in 173 posts, none in
transcripts. His liquidity read is built from other things:

- **M2 and Bitcoin.** Bitcoin has the highest directional correlation with
  M2 of major asset classes (he credits Lyn Alden's chart, 2025-07-14), so
  while M2 grows, finite-supply assets do well. By 2026-02-11 the same
  observation is bearish framing: Bitcoin is just the tech trade, highly
  correlated with a Nasdaq software index since the pandemic, and software
  doesn't have a potential forced seller sitting in it. Consistent
  mechanism, opposite conclusion depending on direction.
- **Idiosyncratic dollar strength.** His named warning flag on 2025-11-21:
  the dollar index strengthening for its own reasons, alongside Bitcoin
  falling, regional-bank wobbles, a weakening consumer and a Fed with
  little room to cut. Bitcoin weakness, he says, typically leads to more
  weakness in momentum and small caps. Verdict that day: not adding on the
  dip, not cutting what he owned either, and he'd take off more risk once
  the two remaining positive catalysts (a dovish Fed chair, stimulus
  checks) were priced in.
- **Real rates.** Nominal yield minus inflation. A jump in real rates can
  take stocks, bonds and gold down together and strengthen the dollar
  (2026-06-07 caption; the transcript of that reel is garbled, so cite the
  caption's claim, not its sentences). Gold's enemy is real yields, though
  the relationship broke after 2022 on central-bank and retail buying, and
  the dollar has explained gold better recently (2026-03-03).
- **Credit panic vs orderly selloff.** The telltale sign of a credit panic
  is bonds and gold selling off into a risk-off event while the dollar gets
  bid — people selling whatever they can to raise cash. If that isn't
  happening, the selloff is orderly (2026-10-15, on CoreWeave). The
  "sell-everything trade" version is 2026-03-03.
- **What's priced in.** SOFR futures for cuts already in the price, S&P
  e-minis rather than thin premarket prints for how news lands
  (2025-08-25). Good news that's priced in isn't a reason to get excited
  (2025-08-04, with two and a half cuts already priced).
- **Aggressive sector rotation.** Tech down about 2.5% while staples rise
  about 1% is a rotation of unusual magnitude; he says three such rotations
  in a short period have, in a limited 30-year sample, been followed by the
  Nasdaq falling more, and that this is why he put hedges on
  (2026-10-30). He doesn't define "short period" on Instagram. H-098
  records it with that hole stated, not papered over.
- **Long end and fiscal supply.** The Fed controls the front end; long
  yields carry growth, inflation expectations, regulation, Treasury
  issuance to fund the deficit, and foreign demand — Japanese yields at
  30-year highs matter because Japan is the largest foreign buyer
  (2026-08-18). Supply-shock inflation with strong demand gives a
  wage-price spiral; with weak demand it doesn't, which was his argument
  against a hike (2026-07-28, and 2025-08-11 for the demand/supply split).

**Prior evidence is against parts of this.** Our ledger already tested
neighbours: DXY trend/change/spike as a dip gate FAIL (H-015), Sahm rule no
OOS power (H-019), valuation gates including the Buffett indicator FAIL for
income (H-025), breadth FAIL (H-017), Fed hiking/cutting regimes
inconclusive on one episode (H-016). The one regime gate that passed is
credit widening (H-004), which Joe doesn't look at. So his composite
(dollar + Bitcoin + banks + consumer) is untested, but it starts from a
hole: its most mechanical component already failed alone. Say that out
loud whenever this skill's regime read is used.

## 3. Theme mapping — bottleneck, then margin

The clearest statement of his approach is 2026-05-12: observe the success
in the most direct trade, then analyse the supply chain and picks and
shovels to find stocks likely to follow before they become mainstream; he
says it applies to almost any major trend. The archive is that sentence
repeated: Nvidia's supply chain into optics and co-packaged optics
(2025-07-30…09-13, Himax, Poet, GSI), energy into transmission and cooling
rather than generation (2025-08-18), nuclear week, quantum week, AI data
centre power, Bitcoin miners as power-contract owners (2025-09-16,
2026-05-24), physical AI and humanoids component by component
(2026-05-29, 08-24), diesel refining capacity rather than crude
(2026-10-13).

Three refinements matter more than the slogan:

1. **Where the profit margin sits decides who pays bottleneck prices.**
   Cheaper open-source models may raise inference demand (Jevons), but if
   revenue shifts from frontier labs with huge margins to hyperscalers and
   neoclouds, the most desperate buyer leaves the market, deal terms get
   shorter and more flexible, and an ROI-focused buyer won't pay any cost
   for compute (2026-06-28, 07-19, 07-22). Demand up and supplier pricing
   power down can both be true.
2. **Bottlenecks iron out, and the levered players break first.** Credit
   expansion fuels modern bubbles; circular financing (Nvidia investing in
   customers who buy Nvidia chips, guaranteeing loans, backstopping unused
   compute) expands it faster; when support pulls back, neoclouds are the
   canary (2025-09-22, 2026-08-12, 10-15, 11-18). Collateralising loans with
   GPUs isn't like a mortgage, because nobody knows what the GPUs will be
   worth as inference chips specialise.
3. **Backlog is the forward indicator, earnings are lagging.** Hyperscaler
   RPO growth slowing points to capex slowing; 2026–27 order books are
   already sold out, so strong earnings tell you about advanced sales you
   already knew about, and it's hard to stay short through them
   (2026-11-13, 11-18, 09-13). He also asks whether capex is justified by
   the backlog it monetises, and whether AI is producing productivity or
   just transferring profits between companies — Bain's roughly $2tn of
   annual AI revenue needed by 2030 against about $1.5tn of global software
   spend (2026-09-10, 10-06). Check those figures at the source before use.

**This is largely Matveev under another name.** `local-matveev-ai-investing`
already has bottlenecks, backlog/RPO first, contract quality, capex
guidance as the depression test, and forced selling as emotional rather
than fundamental. Don't reinvent it: use Matveev for the filing-level
backlog work (funded vs unfunded, concentration, cancellation clauses) and
Joe for the macro overlay, the margin-location question, and the
cross-asset tells. Where they genuinely differ, name it: Matveev won't buy
unprofitable names and won't use leverage; Joe buys small loss-makers,
uses call options, hedges and goes short, and treats social attention as
data.

## 4. Single-name template

What a "stock a day" reel actually does, in order. Not every reel does every
step — the two-parters split story from numbers — but this is the shape.

1. **Why now.** Social activity and volume jumping together, a headline, an
   IPO, a theme week. He usually says the stock has already moved, and by
   how much.
2. **What it does, in plain words, with the product tried.** Sign-up flow,
   app, website, whether he'd use it. He passes on consumer names he
   doesn't use and can't ask anyone about (2025-07-24, 08-10) — Lynch's
   "know what you own" without the citation.
3. **Market size and share.** A TAM number and the company's sliver of it.
   Weakest step in the archive: vendor forecasts ("telehealth to over a
   trillion", 2025-06-21) go in unchallenged.
4. **Revenue growth and the path to profit.** YoY growth, shrinking losses,
   first positive net income, margins, churn, cross-sell, users. He flags
   one-offs when he sees them — 3D Systems' positive quarter came from
   selling a software line (2025-08-26).
5. **Moat.** Proprietary dataset, switching costs from deep integration,
   licences and power contracts, brand, distribution. Complexity as a
   feature is his SaaS argument (2026-03-06).
6. **Backlog and contracts, haircut.** Backlog is recognised over years,
   contracts get renegotiated, budgets get cut, so present-value it
   (2025-06-24). Prototypes and partnerships aren't purchase orders
   (2025-09-05).
7. **Valuation against peers and against expectations.** Times revenue for
   growth names, forward P/E where earnings exist, market cap against a
   familiar comparable, and sometimes the growth the price implies —
   Lemonade needed over 40% annual revenue growth for four years to align
   with peers while growing 22.5% (2025-08-22). That implied-growth step is
   the best thing in the template; use it always, not sometimes. He also
   knows the earnings yield competes with the 10-year (2025-07-30).
   Caution: price-to-sales across business models misleads, and he does it
   anyway — an insurer at under 0.5x forward revenue (2025-06-22) is
   premiums, not software revenue.
8. **Balance sheet.** Cash against burn and months of runway, dilution and
   convertibles, debt structure and who guarantees it, regulatory retention
   of the riskiest tranche (2025-08-13). Short reports and legal scrutiny
   get named, not resolved (2025-06-23, 06-27).
9. **Crowdedness.** Social attention, analyst targets, how far it's run.
   Sharp pullbacks in a loss-maker after a huge run-up shouldn't surprise
   anyone (2025-06-24, 09-14, 10-30).
10. **Verdict in his small vocabulary:** watchlist, a little bit, options,
    not for me, too early, I'm stuck. Plus what would change it — a
    catalyst, a purchase order, strong deliveries, a pullback.

Stock selection is retail-popular and theme-driven, not screened: names
trending on X and Reddit, theme weeks, China ADRs, SPACs and IPOs, small
and mid caps with a story, occasional mega-cap when there's a regulatory
angle (Google, 2025-08-14). There's no universe, no screen, no factor, and
no follow-up ledger — six transcripts refer back to earlier coverage, and
none scores it.

## 5. Position expression — what little he discloses

- **Small longs, nine times in transcripts:** BlackSky, dLocal, Chegg,
  Cadeler, Ferroglobe ahead of earnings, Pagaya, 3D Systems, Poet (calls),
  GSI Technology. Several are loss-making small caps bought after a pop.
  The stated reason is asymmetry and participation, not conviction.
- **"View it as an option, size accordingly."** Pagaya could halve or more
  in a recession, so a little bit lets him participate if the party
  continues (2025-08-13). SMR companies are call options on an already
  elevated nuclear industry (2025-07-20). The only number in the archive:
  Poet longer-dated calls as a 3% position, a minor slice (2025-09-05) —
  and even that doesn't say whether 3% is premium or notional, which is
  most of the risk. Never copy it as a sizing rule.
- **Options for binary or crowded exposure** (Poet purchase orders, IREN
  after a big run, far out-of-the-money puts on Hims for regulatory risk,
  2025-07-03). He uses options to define risk. He never reads options flow,
  gamma, put walls or IV as a signal — that's `whale-options-flow`, and
  H-023/H-024 say it doesn't predict anything anyway.
- **Exits are macro or expiry, never price.** He'd take 3D Systems off on
  further signs of the economy slowing; he sold IREN because the options
  were near expiry (2025-10-06) and again said he'd sold out of IREN while
  reducing consumer discretionary (2025-11-06); he took off most positions
  before November 2025 and again in June 2026 when hike expectations looked
  too low, went short, then selectively bought back (2026-07-19, 07-28);
  hedges on after the rotation signal (2026-10-30). No stop, no target, no
  instrument named for the shorts or hedges.
- **Dip behaviour is conditional and unfalsifiable as stated.** Not adding
  on the dip when liquidity tightens (2025-11-21); buying when forced
  selling is done, because forced selling is price-insensitive and overshoots
  (2026-07-30); buying software when it bounces off its lows while the market
  is weak and the dollar strong, which he reads as institutional buying and a
  knife that may have stopped falling (2026-03-06); mocking dip-of-the-dip
  buying in the dotcom pattern (2026-11-13). Each is defensible alone.
  Together there's no trigger an agent could run without knowing the answer
  first, which is why H-100 and H-101 define the conditions mechanically
  before anyone tests them.

Two aphorisms do real work for him and are worth keeping as questions, not
rules: being right too early is the same as being wrong (software earnings
will keep contradicting a "SaaS is dead" view for a year, 2026-03-06;
shorting AI means sitting through several sold-out quarters, 2026-09-13),
and don't catch a falling knife. Our ledger has its own view: the proven
entry is the first −20/−25% close with credit widening (H-001…H-004), and
"don't chase" tested FAIL (H-091). Joe's knife intuition doesn't override
that; it's a hypothesis about relative strength, H-101.

## Red flags and contradictions

State these when the skill is used to justify interest in a name. They're
about the source, not the man.

- **No track record, selective retrospectives.** The calls he revisits are
  the ones that worked: photonics found "about a year ahead of everyone
  else" (2026-05-29 — the Poet reel was 2025-09-05 and optics was hardly
  secret), anticipating the AI panic and going short last month
  (2026-07-19), posting yesterday that the selloff felt like a specific
  fund blowup (2026-07-30; that post isn't on Instagram). The 2025 small
  longs never get scored. Instagram can't verify any of it, and the
  newsletter is where he says the real calls were.
- **The funnel shapes the content.** Social-activity spikes were the app he
  was selling; the Beyond Meat carousel (2025-10-22) is a product demo
  built on a winner he says he didn't invest in, with no base rate for how
  often the flag fires and nothing happens. In 2026 the numbers move behind
  the link, so the reel keeps the narrative and drops the checkable part.
- **Social attention cuts both ways without a threshold.** It's discovery
  when activity rises before volume (2025-10-22, 06-22) and a reason to
  stay away when a name has too much of it (Figma IPO, 2025-07-29; crowded
  Oscar, 06-22). Both can be true at different horizons, but he never says
  where the line is. H-094 and H-095 test them separately.
- **Risk-off words, risk-on small longs.** "Getting closer to reducing my
  equity risk" on 2025-08-04, then a little Pagaya (levered equity tranche
  of near-prime ABS) on 08-13 and a little 3D Systems on 08-26, both with
  the slowing economy named as the risk. Small size may reconcile it; the
  posts don't.
- **Bubble call that moves.** Signs of a bubble (2025-08-13), not saying
  we're in a bubble (09-22), big-tech valuations somewhat justified and
  capacity genuinely short (10-29), then the full dotcom pattern with a
  late-2027/2028 recession (2026-11-13, 12-13). That's a view evolving with
  evidence, and he does name the differences from 2000 — but a follower
  can't tell from Instagram what would falsify it, or when "too early"
  becomes "now".
- **Sloppy details.** A caption labels MicroStrategy part 2 as MSFT
  (2025-08-20); Constellation Energy becomes "Constellation Group";
  annualising one quarter's revenue; TAM vendor numbers; price-to-sales on
  insurers. Some of that is machine transcription, some isn't. Verify every
  figure at the filing.
- **Credentials as argument.** "Only professional traders tend to follow
  real rates" (2026-06-07) is marketing; real rates are in every macro
  textbook. Sahm rule and Buffett indicator reels (2025-09-08, 09-15, both
  without transcripts) are standard material our ledger already tested.
- **What he does well, for balance:** he names risks in most reels, says
  when he has no edge (a medical debate, 2025-07-03; a brand he's out of
  touch with), tells viewers to verify what they see on social media
  including from him (2025-07-23), discloses when he's bought something,
  and puts "not financial advice, do your own research" on 93 of 127
  transcripts. The disclaimer is boilerplate; the no-edge admissions aren't.

## Overlap — don't reinvent

| Joe | Already lives in | Difference worth keeping |
|---|---|---|
| Bottleneck, backlog/RPO, capex, forced selling | `local-matveev-ai-investing` | Joe adds margin location, credit expansion, cross-asset tells; he'll buy unprofitable names |
| Product, moat, story, know what you own | `analyst-peter-lynch` | Lynch has categories, balance-sheet and sell criteria; Joe has none |
| Knife stopped falling, bounce off lows | `analyst-weinstein` (stage, RS) | Joe's version is relative strength during market weakness, no weekly closes, no MA |
| Liquidity tightening | [alert-stocks-uptrend](../../.agents/skills/alert-stocks-uptrend/SKILL.md#part-3-deployment-and-tranche-planning), `credit-cycle-watch` | Ours is HY spreads and it passed; his is dollar/Bitcoin/M2 and DXY alone failed (H-015) |
| Options | `whale-options-flow` | He expresses views with options; he doesn't read flow |
| Insider/Congress | `smart-money-signals` | An app feature for him, six mentions, no weights |
| Sahm, Buffett indicator, real rates, Jevons | Ledger H-019, H-025; standard macro | Nothing new; cite the ledger |

## Checklist an agent can run

Output is facts, a watchlist verdict and open questions. If the user wants
an action, hand the result to `financial-advisor` and let the proof gate
decide what can be suggested.

**A. Regime (once per run, dated, with sources)**
1. What moved, and what's the candidate driver? Name two things that must
   also be true if it's the driver, and check them.
2. Liquidity tells, each with a number and a date: dollar index direction,
   Bitcoin vs Nasdaq software, 10y real yield, long-end yields and issuance,
   regional banks or levered players under stress, consumer delinquencies
   by type, cuts/hikes already priced in SOFR futures.
3. Orderly or panic? Are bonds and gold falling with stocks while the dollar
   is bid? Any aggressive sector rotations in the last month, counted
   mechanically, not by feel?
4. Our tested gate beside his: HY spread level and 21-day change
   ([alert-stocks-uptrend](../../.agents/skills/alert-stocks-uptrend/SKILL.md#part-3-deployment-and-tranche-planning)). If they disagree, say so — the tested
   one governs deployment, his is colour.
5. What positive catalysts remain unpriced, and what happens when they're
   priced in?

**B. Theme**
6. Map the chain from the obvious winner to the constraint. Where is
   capacity genuinely short, and who owns the licence, power, component or
   dataset?
7. Where does the margin sit, and is it moving? Who's the most desperate
   buyer, and are deal terms getting shorter or more flexible?
8. Forward indicators: backlog/RPO growth, capex intentions against the
   backlog they monetise, credit expansion and circular financing, who
   guarantees whose debt. Earnings last, labelled lagging.
9. Who breaks first if support pulls back? Name the canary and what you'd
   see.

**C. Company**
10. Product tried or user evidence found; if neither, say there's no edge.
11. Revenue growth, margins, path to profit, churn/users/cross-sell, one-offs
    stripped out. Filings, not vendor TAM.
12. Backlog haircut for recognition, renegotiation and cancellation;
    prototypes and partnerships separated from purchase orders.
13. Cash, burn, runway in months, dilution, debt structure and guarantees,
    short reports and legal exposure.
14. Valuation vs peers on a like-for-like basis, plus the growth the price
    implies, plus how far the stock has already run and how crowded the
    social and analyst picture is.
15. Binary or compounding? If binary, name the event, the date if known, and
    what defined-risk expression would even look like — without recommending
    one.

**D. Verdict**
16. Watch / interesting-if / pass / no edge, with the one fact that would
    change it and where you'd see that fact first.
17. Label every claim: sourced fact, Joe's framing, our backtest, or
    inference. Cite the ledger row for anything testable and say UNTESTED
    when it is.
18. No entry price, no stop, no size, no "he'd buy it here". He doesn't
    publish those, so inventing them in his voice is fabrication.

## Testable claims

Rows H-094…H-103 in `backtests/hypotheses.md`, all UNTESTED: social
attention before volume, crowded attention as a negative, bottleneck
laggards after the leader moves, the dollar-plus-Bitcoin liquidity
composite, aggressive sector rotations, the credit-panic cross-asset tell,
forced-selling-done bounces, relative-strength knife-stopped entries, real
rate jumps across assets, and a forward ledger of his disclosed positions.
Hyperscaler backlog slowing as a capex predictor is in there too, with the
power problem stated: a handful of quarters of one cycle won't prove
anything, so it may stay a dated forward call rather than a backtest.

## Refreshing this skill

Fetch with the Instagram connector, paginate fully, stop on 429, and expect
transcripts to be missing for a chunk of videos and truncated at 4,000
characters for long ones — state the n you actually got. Raw JSON stays in
a private working directory, not this repo; the evidence index carries
dates, topics and URLs only. New posts extend `references/evidence.md` and
only change the method sections when he says something that contradicts
them, with the date.
