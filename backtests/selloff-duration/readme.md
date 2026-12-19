# Selloff duration — how long the panic lasts, how long recovery takes, and how to act coldly inside one

Run Dec 18, 2026. Data: yfinance daily closes (SPY from 1993, QQQ/NVDA/META
from listing, current-episode names Sep–Dec 2026). Analysis only — no advice.
Durations are calendar days unless marked td (trading days).

Question (Den, voice, Dec 18): this selloff started over a month ago, maybe
with NVDA; how long does the panic phase last, and how long does recovery
take? Then: what rules would have kept him from calling the bottom early —
he averaged NVDA at $175 and watched it fall to a $119 close. Then: numbers
alone are not enough — what did the news say at each trough?

## Part 1 — the current episode, dated from closes (through Dec 17, 2026)

| Ticker | Peak | Peak px | Trough | Depth | Peak→trough | Last close | vs peak | Off trough |
|---|---|---|---|---|---|---|---|---|
| GOOG | Sep 21 | 350.87 | Dec 15 | −26.2% | 85d | 275.29 (Dec 17) | −21.5% | +6.3% |
| META | Sep 24 | 777.59 | Nov 20 | −27.9% | 57d | 703.80 | −9.5% | +25.5% |
| MU | Oct 1 | 1,097.39 | Nov 20 | −45.8% | 50d | 859.81 | −21.6% | +44.6% |
| TSM | Oct 5 | 485.80 | Dec 15 | −34.7% | 71d | 357.07 | −26.5% | +12.5% |
| SMH | Oct 5 | 633.90 | Nov 20 | −36.9% | 46d | 468.28 | −26.1% | +17.1% |
| NVDA | Oct 6 | 239.24 | Dec 15 | −50.2% | 70d | 137.77 | −42.4% | +15.6% |
| QQQ | Oct 6 | 759.66 | Nov 20 | −19.9% | 45d | 667.39 | −12.1% | +9.7% |
| SPY | Oct 6 | 779.09 | Dec 15 | −11.6% | 70d | 719.14 | −7.7% | +4.4% |
| MSFT | Nov 4 | 555.80 | Dec 15 | −24.0% | 41d | 439.20 | −21.0% | +4.0% |
| AMZN | Nov 10 | 270.87 | Nov 25 | −9.8% | 15d | 259.43 | −4.2% | +6.1% |

**"It started with NVDA" — half right.** On dates, no: GOOG peaked 15 days
before NVDA and broke first on news (Oct 28 print, Part 5). NVDA, SPY and QQQ
peaked the same day, Oct 6. But NVDA led the fall in depth (−50.2%, the worst
name on the board) and its November events were the accelerant. Two waves:
QQQ/SMH/META/MU troughed Nov 20; SPY/NVDA/TSM/MSFT/GOOG made a second, lower
leg into Dec 15. The Dec 16–17 bounce: NVDA +15.6% off its trough close in
two sessions, MU +44.6% off its Nov 20 trough — a bounce, not a recovery;
nothing on the board is back at its high.

## Part 2 — named historical episodes

| Episode | Asset | Peak→trough | Depth | Trough→recovery | Total |
|---|---|---|---|---|---|
| 2018 Q4 | SPY | Sep 20 → Dec 24, 95d | −20.2% | 126d (Apr 29 2019) | 221d |
| 2018 Q4 | NVDA | Oct 1 → Dec 24, 84d | −56.1% | 417d (Feb 14 2020) | 501d |
| 2020 COVID | SPY | Feb 19 → Mar 23, 33d | −34.1% | 148d (Aug 18) | 181d |
| 2020 COVID | NVDA | Feb 19 → Mar 16, 26d | −37.6% | 56d (May 11) | 82d |
| 2022 bear | SPY | Jan 3 → Oct 12, 282d | −25.4% | 464d (Jan 19 2024) | 746d |
| 2022 bear | QQQ | Dec 27 2021 → Dec 28 2022, 366d | −35.5% | 350d | 716d |
| 2022 bear | NVDA | Dec 27 2021 → Oct 14, 291d | −63.7% | 216d (May 18 2023) | 507d |
| 2022 bear | META | Dec 28 2021 → Nov 3, 310d | −74.3% | 411d | 721d |
| 2023 bank dip | SPY | Feb 2 → Mar 13, 39d | −7.5% | 66d | 105d |
| Apr 2025 tariffs | SPY | Feb 19 → Apr 8, 48d | −19.0% | 80d (Jun 27) | 128d |
| Apr 2025 tariffs | NVDA | Feb 20 → Apr 4, 43d | −32.7% | 60d (Jun 3) | 103d |
| Jul–Aug 2024 yen | SPY | Jul 16 → Aug 5, 20d | −8.4% | 45d | 65d |
| Jul–Aug 2024 yen | NVDA | Jul 10 → Aug 7, 28d | −26.7% | 68d | 96d |

## Part 3 — the distribution (SPY census, every episode reaching −10% since 1993, n=12)

| Bucket | n | Peak→trough median (p25–p75) | Trough→recovery median (p25–p75) | Total median |
|---|---|---|---|---|
| All | 12 | 78.5d (44–270) | 135d (38–230) | 195.5d |
| −10% to −20% | 7 | 52d (34–79) | 39d (29–112) | 125d |
| −20% to −30% | 2 | 188.5d | 295d | 483.5d |
| Deeper than −30% | 3 | 517d | 1,466d | 1,983d |
| No recession overlap | 9 | 66d (48–95) | 80d (34–144) | 128d |
| Recession overlap | 3 | 517d | 1,466d | 1,983d |

Caveats: n=2 and n=3 buckets are anecdotes with a median attached. The
recession split uses NBER recession overlap as the "fundamentals broke"
proxy; in this sample the deep bucket and the recession bucket are the same
three episodes (2000–02, 2007–09, 2020), so depth and recession cannot be
separated. The single strongest separator in the data is depth itself.

**Where the current episode sits.** SPY at −11.6% is in the −10/−20 bucket,
but its peak→trough already ran 70d vs the bucket's 52d median — the panic
phase has run longer than the typical one for this depth. If Dec 15 was the
trough, the bucket's median trough→recovery (39d) points at late January
2027, and the median total (125d from Oct 6) at ~Feb 8, 2027. That is the
distribution talking, not a forecast: the same bucket's p75 total is ~6
months, and the names Den owns sit in deeper buckets than the index —
NVDA's own two prior deep episodes took 417d and 216d from trough back to
the old high.

## Part 4 — the panic playbook (numbers)

After a **first −20% close** vs the trailing 252d high, what happened next
(megacap names NVDA/MSFT/META/GOOG/AMZN/AAPL/TSM/AVGO, 2006–2026, n=105
episodes; index = SPY/QQQ, n=11):

| Entry | n | Further fall to trough: median | p75 | p90 | Days cross→trough: median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| Names, first −20% | 105 | 11.1% | 20.4% | 40.0% | 23 td | 101 td | 180 td |
| Names, first −25% | 75 | 9.2% | 23.2% | 40.1% | 24 td | 88 td | 184 td |
| Names, first −30% | 53 | 11.6% | 26.9% | 43.3% | 16 td | 71 td | 180 td |
| Index, first −20% | 11 | 4.9% | 14.6% | 41.9% | 7 td | 127 td | 200 td |

Read: a −20% cross in a single name is, at the median, only about halfway
down in price (another −11%) and the trough is a median 23 trading days
away — with a p75 of 101 trading days. Deeper crosses (−25%, −30%) did NOT
mean "closer to done": median further fall is the same ~10%, because the
episodes that reach −30% are the bad ones. That is the "$175 wasn't the
bottom" number.

Cold rules compared on the same −20% episodes (median across episodes;
entry vs trough = how far above the eventual trough your average entry sat;
underwater = trading days the blended position spent below cost):

| Rule | Universe | n | Entry vs trough | Underwater | 252td return from cross |
|---|---|---|---|---|---|
| (a) All-in at first −20% | Names | 105 | +12.5% | 21 td | +26.3% |
| (b) Staged ⅓ at −20/−30/−40 | Names | 105 | +8.1% | 15 td | +30.0% |
| (c) ½ now, ½ in +63 td | Names | 105 | +16.9% | 21 td | +22.8% |
| (d) Wait for 150d MA reclaim | Names | 101 | +22.3% | 20 td | +17.4% |
| (e) Regime rule (widening→a, narrowing→b) | Names | 105 | +12.5% | 21 td | +27.4% |
| (a) All-in at first −20% | Index | 11 | +5.2% | 8 td | +37.1% |
| (b) Staged tiers | Index | 11 | +5.2% | 5 td | +37.1% |
| (d) Wait for 150d MA reclaim | Index | 11 | +25.1% | 3 td | +19.3% |

Notes: (b)'s edge over (a) is entry price and underwater time, not a
different destiny — unfilled tiers stay in cash, which is the point.
(c) time-delay alone was worse than (a) on entry price: the calendar is not
information. (d) confirms the earlier single-name result (H-043 FAIL):
waiting for the average costs ~10pp of entry and ~9pp of 252td return vs
all-in. (e) barely differs from (a) because most −20% crosses happen with
credit already widening; and H-004 was downgraded Dec 18 to INCONCLUSIVE,
era-conditional — treat (e) as unproven seasoning on (b), not a gate.
Survivorship caveat: the name pool is today's megacaps; dead names of past
panics are not in it, so name-level returns are flattered. Index rows are
the honest floor.

### The NVDA $175 case, worked

Peak close $239.24 (Oct 6). Tier closes: −20% Nov 5 ($181.60), −25% Nov 9
($178.67), $175 ≈ −26.9% (first close ≤ $175.12: Nov 10, $168.89), −30%
Nov 12 ($166.19), −35% Nov 17 ($155.46), −40% Nov 20 ($125.53), trough
Dec 15 $119.22 (−50.2%) — 31.9% below the $175 average.

- (a) All-in at −20%: filled Nov 5 at $181.60 — worse than $175. His hand
  beat rule (a) on price and still sat through a further −34% to the trough.
- (b) Staged ⅓/⅓/⅓: $181.60 (Nov 5) + $166.19 (Nov 12) + $125.53 (Nov 20)
  = average $157.77, 32% above the trough instead of 47%, and the last third
  bought 28% below his actual average.
- (c) ½ + ½ in 63 td: second half lands mid-February 2027 — unknown price;
  on history this rule entered worse than (a). 
- (d) MA reclaim: no fill yet — NVDA is still below its 150d MA; the rule
  would have kept him out entirely, at the cost of every past episode's
  rebound (see table).
- (e) Regime: credit was widening in November → (a). The regime rule would
  not have saved him here; tiers would have.

## Part 5 — the news layer (what the numbers can't see)

Pattern first: in five of the six named episodes, the trough landed within
days of the *driver reversing* — a policy pivot, a backstop, a tariff pause —
not at any price level or percentage. The exception, 2022, had no pivot:
the trough was positioning exhaustion the day of a hot CPI print, and
recovery to the highs took 464 days. Price tells you how far; the driver
tells you whether it's done.

| Episode | Driver (dated) | What marked/preceded the trough |
|---|---|---|
| 2018 Q4 | Fed tightening + QT "autopilot"; Powell Oct 3 2018 "a long way from neutral"; trade war | Last hike Dec 19 2018; trough Dec 24 (Mnuchin bank-call scare Dec 23); Powell "patient" pivot Jan 4 2019 — recovery followed the pivot |
| 2020 COVID | Pandemic lockdowns; credit markets seizing | Trough Mar 23 2020 = the day the Fed announced unlimited QE + corporate credit facilities; CARES Act Mar 27 |
| 2022 bear | Inflation; fastest hiking cycle in 40y; multiple compression, then earnings cuts (META guide Feb 2 2022) | Trough Oct 12 2022; Oct 13 CPI printed hot and the market reversed up intraday — last bad news absorbed; no pivot came (last hike Jul 2023), recovery rode disinflation + AI earnings (NVDA May 2023) |
| 2023 banks | SVB failure Mar 10 2023; regional-bank contagion | Fed BTFP backstop announced Sunday Mar 12; SPY trough Mar 13 — one session later |
| Apr 2025 tariffs | Apr 2 2025 "Liberation Day" reciprocal tariffs | Trough closes Apr 7–8; Apr 9 the 90-day pause was announced and SPY rose 9.5% in a day |
| Jul–Aug 2024 | Yen carry unwind; weak US jobs Aug 2 | Trough Aug 5 (VIX intraday 65); BoJ deputy Uchida's dovish walk-back Aug 7 |

### Current episode — driver timeline (news dates vs price dates)

- **Oct 28** — GOOG reports: AI search cannibalizing ads (Search revenue
  +12% vs +15% expected, slowest in five quarters), capex +114% YoY, FCF
  −$9.1B for a second straight quarter, buybacks paused, debt/equity raised.
  Stock −13.7% in a day. This — not NVDA — is the first filed break, and it
  repriced the question from "how big is AI demand" to "who pays for it."
- **Background, Sep–Dec** — Fed under Warsh resumed hiking in September;
  10y yield crossed 5% (first time since 2007); another hike priced for the
  Dec 9 meeting. Rising discount rate on debt-funded capex all episode.
- **Nov 5** — Midterm Democratic sweep; data-center permitting/regulation
  fears; Nasdaq's worst session of the episode, chip names sold as a block
  (NVDA closed $181.60, its −20% cross).
- **Nov 8–12** — NVDA: board investigation into Jensen Huang opened; Huang
  stepped aside Nov 12, CFO Colette Kress interim CEO.
- **Nov 17** — NVDA earnings *beat and raised* (revenue $115.8B, +103% YoY;
  January guide $130B) and the stock kept falling — the tell that this leg
  was trust, not demand. Days later the 10-Q was filed late past the SEC
  deadline, disclosing material weaknesses in internal controls and SEC /
  DOJ / Commerce / California AG probes (Megaspeed, export compliance).
- **Nov 19** — New US export restrictions took effect; China shipments were
  later paused.
- **Nov 20** — First index trough cluster (QQQ, SMH, META, MU).
- **Nov 23** — Huang returned (reported Trump intervention); NVDA +31.5% to
  $165.05 — then fell for three more weeks to $119.22. A headline reversal
  of the *scandal* leg, while the *financing/trust* leg was untouched: the
  bear-rally case study of this episode.
- **Dec 15** — Second trough (SPY, NVDA, TSM, MSFT, GOOG closes).
- **Dec 16–17** — Bounce: Ackman's "stupid cheap" post Dec 16; reports of
  Anthropic arranging ~$17B of financing *to buy NVDA chips* (a demand-side
  answer to "who pays"); Lutnick's Senate testimony produced no new smoking
  gun; ORCL printed strong results; MU's Dec 17 print was a record
  (revenue $63.61B) — and MU fell after hours anyway. Two strong sessions
  (SOX +15.2% over two days, best since 2002). Whether Dec 15 was *the*
  trough depends on the driver checks below, not on these two days.

### The watch list that decides stop vs continue (remaining tranches)

Numbers stage the size; these decide whether the next tranche fires at all.

| Check | Date | Continue if | Stop if |
|---|---|---|---|
| TSM December revenue vs ~NT$514B guide line | ~Jan 8 2027 | ≥ line, no guide cut | Miss / guide cut — plan stops at any price |
| MSFT print: Azure growth, RPO/backlog (was flat ~$677B, bookings −12%) | Late Jan 2027 | Backlog growing again, Azure holds | Backlog down again or Azure miss |
| NVDA 10-K: receivables ($81B), purchase commitments ($518B), guarantees (up to $118B per Q3 commentary), controls/probes status | Feb 2027 | Receivables/commitments explained, no new probe escalation | Receivables balloon again, guarantees grow, probe escalates |
| Hyperscaler 2027 capex guides (MSFT/GOOG/META/AMZN prints) | Late Jan 2027 | Guides held or raised | First big capex guide cut — that is the 2022-style second leg |
| Credit: HY spreads / HYG-LQD | Continuous | Spreads stop widening | Spreads gap wider with a credit event (a lender, a neocloud default) |
| Fed path (post Dec 9 meeting) | Continuous | Hiking cycle credibly done | 10y through ~5.25% with hikes still coming |

## The combined playbook — numbers size it, news gates it

1. **Never all-in at the first −20%.** TESTED (this suite, names n=105):
   median further fall after the cross is 11.1%, p75 20.4%, and the trough
   is a median 23 trading days away. The first cross buys a tranche, never
   the position.
2. **Stage by tiers: ⅓ at −20%, ⅓ at −30%, ⅓ at −40% of the trailing
   high; unfilled tiers stay in cash/T-bills.** TESTED (names n=105):
   median entry +8.1% above the eventual trough vs +12.5% all-in,
   underwater 15 vs 21 trading days, 252td return +30.0% vs +26.3%.
   In NVDA 2026 it would have averaged $157.77 against his $175.
3. **Before each deeper tranche, run the news gate.** JUDGMENT (pattern
   from Part 5, untested as a rule): filings intact — guides held, no new
   probe/financing break — means multiple compression: continue the tiers.
   Thesis breaking in filings — guide cut, backlog falling, controls/probe
   escalation, a capex guide cut by a hyperscaler — means stop, at any
   price, and re-underwrite before any further tranche. This is the rule
   that separates 2025 (tariffs paused, filings fine, recovery 128d) from
   2022 (earnings broke, recovery 746d).
4. **Do not substitute the calendar or the moving average for the gate.**
   TESTED FAIL: ½-now/½-in-63-days entered worse than all-in (+16.9% vs
   trough); waiting for the 150d MA reclaim was the worst entry tested
   (+22.3%) and replicates H-043's single-name FAIL. Weinstein's cross
   remains proven only for the index lump-sum underwater objective (H-084),
   a different question.
5. **Expect the trough to be marked by the driver, not the chart.**
   JUDGMENT (5 of 6 named episodes): policy pivot, backstop, tariff pause,
   or the last bad print being absorbed. A violent 2-day bounce with no
   driver change (NVDA +31.5% on Nov 23) is not the marker; treat bounces
   as noise until a watch-list check passes.

### One-page panic checklist (run top to bottom)

1. ☐ Name the driver in one sentence, from filings/news, dated. If you
   can't, you are not ready to buy any tranche.
2. ☐ Measure: % off trailing high, tier reached (−20/−30/−40), days since
   peak, credit widening or narrowing today.
3. ☐ Tranche size comes from the tier table only: ⅓ / ⅓ / ⅓. No tranche
   larger because "it feels like the bottom."
4. ☐ News gate per name: last filing read — guide held? backlog/RPO?
   probes/controls? insider buying or selling? Any "no" answer = stop that
   name, keep the cash.
5. ☐ Market gate: has the driver reversed (pivot/backstop/pause) or is
   this only a bounce? Bounce ≠ reversal — do not accelerate tiers.
6. ☐ Write the next check and its date before placing the tranche
   (e.g. "TSM revenue, Jan 8 — miss stops the plan").
7. ☐ Assume the median: after this tranche the name falls another ~11%
   and takes ~23 trading days to trough. If that path would change your
   behaviour, the tranche is too big.
8. ☐ After the episode: score what the rules did vs what your hands
   wanted to do. Log it. That log is the next panic's evidence.

## Caveats

- Name pool is today's megacaps (survivorship): name-level returns are
  flattered; the index rows and the duration medians are the robust part.
- Episodes cluster by era (2022 contributes many name-episodes); n counts
  episodes, not independent draws.
- The −20/−30/−40 tier rule was compared on the same episodes used to
  describe it (in-sample rule comparison, no parameter search beyond the
  pre-existing house tiers); treat effect sizes as approximate.
- Part 5's trough-marker pattern is 6 hand-picked episodes — a reading
  discipline, not a tested signal.
- Current-episode news items are from dated press/filing coverage
  (AInvest Dec 2026 selloff post-mortem, TradingView/Stifel Dec 17 market
  wraps, WSJ Dec 18 wrap); single-source items (Huang return details) are
  reported as reported.
