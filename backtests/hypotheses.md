# Hypotheses — canonical ledger

Every investing hypothesis we have had, one row each (Den, Dec 17 2026: "gather all the hypotheses we have had and backtest" + "make sure to not forget, keep hypothesis.md"). Compiled Dec 17 2026 from `backtests/README.md`, every suite readme, loose legacy scripts/results, PLAN.md, memory finance files, buy-plans, Dec 12-17 reports and the credit-regime/stocks-report/analyst skills.

**Rule:** a new hypothesis gets a row here when first raised, before any suggestion based on it. UNTESTED = watch-only. Exact parameters matter — a neighboring test is not proof. Status updates the same run a backtest finishes. No row = it doesn't exist.

Verdicts use the house standard in `.agents/skills/backtest/SKILL.md` (benchmark always, IS/OOS declared first, OOS headline) unless marked legacy — legacy numbers predate it and are evidence trail, not citable. Educational analysis, not financial advice. No personal amounts in this file.

## Counts (Dec 17 2026, reconciled after all Dec 17 suites incl. valuation/destination/book-proposals/underwater)

| Status | n |
|---|---:|
| TESTED PASS | 11 |
| TESTED FAIL | 44 |
| TESTED INCONCLUSIVE | 20 |
| RUNNING | 0 |
| UNTESTED | 11 |
| UNTESTABLE | 1 |
| DESCRIPTIVE | 4 |
| NOT PURSUED | 1 |
| **Total** | **92** |

Only clean proven entry rule: first -20/-25% close, strongest when credit is widening. Income invests on arrival; VOO is not waited for. Lump index cash with an underwater objective is the one exception: Weinstein 30-week confirmation (H-084).


## 1. Dip entry + regime gates

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-001 | Buy first -20% close vs trailing 252d closing high beats random-day timing (30 large caps) | Den/Muse | 2026-12-11 | TESTED PASS — options-flow Suite 1, OOS n=342-363, PASS 21/42/63d P~1.00; reproduced knife-stack/deep-dip (126d PASS, 252d INCONCLUSIVE) | 2026-12-12 | Use as trigger; per-name power low (H-014) |
| H-002 | Buy first -25% close beats random timing | Den/Muse | 2026-12-11 | TESTED PASS — Suite 1 OOS n=234-244, PASS 21/42/63d; deep-dip 126d PASS, 252d INCONCLUSIVE | 2026-12-12 | Trigger tier 2 |
| H-003 | Buy first -15% close beats random timing | Muse | 2026-12-11 | TESTED INCONCLUSIVE — Suite 1: 63d PASS only, 21d P=0.51/42d P=0.93; earlier 12-name growth universe FAIL | 2026-12-12 | Watch-only except 63d context |
| H-004 | Credit widening (HYG/LQD 21d change <0, labelled proxy) improves -20/-25% dip; narrowing dips keep falling | Den; Marks, *The Most Important Thing* (credit cycle) | 2026-12-16 | TESTED PASS — dip-regime-gates: widening -20% 63d n=146 +13.81% P=1.0, narrowing FAIL 63/126d; -25% same. Only gate that improved base | 2026-12-16 | Real HY OAS history (H-016) |
| H-005 | Credit level stressed/calm (HYG/LQD IS percentiles) gates dips | Muse | 2026-12-16 | TESTED INCONCLUSIVE — dip-regime-gates: stressed OOS n=0, calm PASS but no improvement claim | 2026-12-16 | Macro-gates real spreads |
| H-006 | VIX >30 spike at dip improves entry | Muse | 2026-12-16 | TESTED INCONCLUSIVE — dip-regime-gates -20% spike n=64 PASS cells but did not clear improvement rule vs base/IS consistency | 2026-12-16 | Options-levels term structure |
| H-007 | Weinstein market stage (SPY stage 2/4) gates single-name dips | Weinstein, *Secrets for Profiting in Bull and Bear Markets* | 2026-12-16 | TESTED INCONCLUSIVE — dip-regime-gates: stage2/4 PASS some cells, no consistent improvement; -25% 'other' FAIL | 2026-12-16 | Macro-gates 30w slope (H-021) |
| H-008 | Tranches into a dip episode beat lump at -20% | Muse | 2026-12-16 | TESTED FAIL — dip-regime-gates: tranche median well below lump, worst decile better (insurance only); see H-031 | 2026-12-16 | Superseded by drop-deployment |
| H-009 | Knife filters on dips: PEG<1, TTM EPS YoY>=0, no congress sell 45d, full stack | Muse/Den knife test | 2026-12-16 | TESTED FAIL — knife-stack: full stack FAIL 6/6 cells; PEG hurts 5/6, earnings hurts mildly 6/6, congress mixed/unproven | 2026-12-16 | Filters = risk facts, never return claim |
| H-010 | Deeper is better: -30/-35/-40/-50% first closes | Den | 2026-12-16 | TESTED FAIL — deep-dip: -35/-40% FAIL all horizons, -30% mixed, -50% PASS 252d only (recovery median ~206d) | 2026-12-16 | Stop-add H-038 FAIL unconditional |
| H-011 | Index dip tiers VOO/QQQ -10..-50%; wait in cash for a level | Den | 2026-12-16 | TESTED FAIL — index-dips (12ebce3): no VOO/QQQ tier proven OOS (n<=11 VOO), wait-for-20% VOO 7.21% vs hold 13.98% | 2026-12-16 | Hold/recurring VOO |
| H-012 | Mag-7 pooled dip tiers; per-name tiers | Den | 2026-12-16 | TESTED PASS — index-dips: pooled -25% PASS 21/42d (42d +8.74% n=103), -40/-50% PASS 63-252d; per-name none proven, -10/-15% FAIL | 2026-12-16 | Pooled only |
| H-013 | Dips are mostly whipsaws (median duration 3-8d) — alert timing fact | Muse | 2026-12-11 | DESCRIPTIVE — dip-duration seed Dec 11-12 (goal hidden_files), folded into Suite 1 | 2026-12-12 | None |
| H-014 | Credit-widening dip rule works per-name (MSFT/TSM/NVDA...) and VOO-only, not just pooled 30/Mag-7 | Muse gap | 2026-12-17 | TESTED INCONCLUSIVE — portfolio-rules 3bcd759: pooled-only permanently (no name n>=20 OOS) | 2026-12-17 | Pooled only; never per-name claim |
| H-015 | DXY trend/change/spike gates dips, alone and combined with credit widening | Den | 2026-12-17 | TESTED FAIL — macro-gates ddac24d: DXY gates FAIL/no edge (rising $ hurt OOS, spike+widening +20.18% vs widening alone +23.24%); median gate +0.26pp, N=24 splits | 2026-12-17 | Dead as gate |
| H-016 | Real credit cycle: HY OAS level thresholds, IG spread, 10y-3m curve, Fed cutting/hiking regime | Den; Marks; Ilmanen, *Expected Returns* | 2026-12-17 | TESTED INCONCLUSIVE — macro-gates ddac24d: HY OAS level thresholds UNTESTABLE free (series Dec2023+); IG/HY OAS widening corroborates credit, no IS; curve inverted INCONCLUSIVE (one episode); fed hiking/cutting no power/one episode | 2026-12-17 | Credit widening (H-004) stays the gate; levels need paid history |
| H-017 | Breadth (% names above 200d) gates dips/deployment | Standard technical | 2026-12-17 | TESTED FAIL — macro-gates ddac24d: breadth/200d IS-strong OOS base; median gate +0.26pp, N=24 splits | 2026-12-17 | Dead as gate |
| H-018 | 200d/10m trend filter (Faber GTAA) improves risk-adjusted return | Faber, GTAA 2007 | 2026-12-17 | TESTED FAIL — macro-gates ddac24d: Faber OOS 2.11% vs SPY 9.32% FAIL era (book-exact form H-034 FAIL on wealth, drawdown control real) | 2026-12-17 | Insurance framing only |
| H-019 | Sahm rule / unemployment trend gates equity exposure | Sahm (Fed) | 2026-12-17 | TESTED INCONCLUSIVE — macro-gates ddac24d: Sahm no OOS power | 2026-12-17 | No gate claim |
| H-020 | ISM PMI, margin debt, AAII sentiment as deployment gates | Standard macro | 2026-12-17 | NOT PURSUED — macro-gates ddac24d: ISM/AAII/margin debt NOT PURSUED | 2026-12-17 | Reopen only with exact rule + data |
| H-021 | Weinstein gaps asserted on cards: stage 4->1 transition, 30w MA slope, market-stage timing alone | Weinstein book | 2026-12-17 | TESTED FAIL — macro-gates ddac24d: Weinstein market stage/4->1/30w slope nothing (FAIL as gate) | 2026-12-17 | Stage = description |
| H-022 | Options levels: put/call, VIX/VIX3M term, IV rank as dip/deployment gates | Den | 2026-12-17 | UNTESTED — options-levels 7851fef did not test put/call, VIX/VIX3M term or IV rank gates (it tested straddle low/put wall/verdict, H-023/H-024) | - | Queued: exact gate test or drop |
| H-023 | Straddle-low / put wall / call wall / gamma / max pain = better entry/exit levels | Muse whale-options-flow | 2026-12-01 | TESTED FAIL — options-levels 7851fef: straddle low/put wall TESTED — options part adds nothing vs fixed -4% placebo; single-stock put walls UNTESTABLE free, single-stock straddles testable (queued H-090) | 2026-12-17 | Reference levels only; queue H-090 |
| H-024 | Unusual options flow (whale direction) predicts returns; options NEUTRAL verdict has predictive value | Muse | 2026-12-01 | TESTED FAIL — options-levels 7851fef: NEUTRAL verdict predicts nothing, BULLISH worst bucket; whale flow itself still has no free history | 2026-12-17 | Never a decision input |
| H-025 | Valuation gate: CAPE/P-E/Buffett indicator/ERP improves deployment or contributions | Shiller, *Irrational Exuberance*; Buffett 2001; Asness et al. 2017 | 2026-12-17 | TESTED FAIL — valuation-gate 9a4a19d (1950-2026): no gate reliably beat immediate DCA for income; median gates say 'wait' 64-74% of history. Lump cash at extremes INCONCLUSIVE cheap insurance (CAPE>25 & near high +1.5% med, 59% win, 10m med wait; CAPE>30 n=46 = one 1997-2002 episode). Valuation predicts decade (CAPE>30 fwd 10y 1.5%/yr), timing doesn't convert | 2026-12-17 | No income gate; extreme+near-high labelled insurance at most |

## 2. Deployment: lump, split, DCA, reserves

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-026 | DCA into VOO monthly (income on arrival) vs every reserve/wait rule | Den; Maggiulli, *Just Keep Buying* ch.14 | 2026-12-16 | TESTED PASS — continuous-income 313c4024: immediate beat all 12 alternatives, 80/20 ladder lost 135/135 5y cohorts; wait-20% -29.5% full path | 2026-12-17 | Default for income |
| H-027 | Lump sum VOO vs split 3/6/12m, 184 monthly starts 2010-2025 | Den; Vanguard 2012/2023 | 2026-12-16 | TESTED PASS — lump-vs-split c4f10e2: lump wins median (36m 1.450 vs split12 1.400, split won 17%); split = drawdown insurance; split3 ~ lump | 2026-12-16 | Sizing = Den's drawdown choice |
| H-028 | Exact front-load 50/16.7/16.7/16.7 proposed Dec 16 (neighbors were NOT proof) | Muse | 2026-12-16 | TESTED INCONCLUSIVE — lump-vs-split ext. c4f10e2: G ~ split3, beats split6 82-90% in widening, gives up 0-3pp vs lump for ~2pp less DD; no 'optimal' | 2026-12-17 | Plateau lump-to-split3 |
| H-029 | Lump sum at different times: drawdown/credit/episode slices | Den | 2026-12-16 | TESTED INCONCLUSIVE — lump-vs-split: dd 0..-10/-10..-20/<-20% (n=2), widening/narrowing, 2020 recession/2022 bear/2025 episodes; lump dominates deep, front-load helps fast crash not slow grind | 2026-12-17 | Missing exact slices H-030 |
| H-030 | Missing lump slices: exact ATH starts, valuation (CAPE) buckets, recession-only starts with power | Den | 2026-12-17 | TESTED INCONCLUSIVE — macro-gates ddac24d: ATH starts fine (+14.52% 12m), -10..-20% bad, <=-20% positive 26/26 36m clustered; valuation-gate 9a4a19d: CAPE buckets predict 10y return but completed CAPE>30 sample is one clustered episode, recession starts never got independent power | 2026-12-17 | Slices are context; underwater objective = H-084 |
| H-031 | Drop deployment: lump vs price ladder vs time DCA vs hybrid 50/25/25 vs wait-momentum, credit-conditioned | Den | 2026-12-16 | TESTED PASS — drop-deployment bea875b: widening hybrid 1.260 > ladder 1.247 > lump 1.233 (Mag-7 -20% 252d OOS); narrowing ladder 0.944 > DCA 0.905 > lump 0.847; DCA/momentum dominated | 2026-12-16 | Skill credit-regime-dip-deployment |
| H-032 | Credit-accelerated split (double in widening dip, skip narrowing) | Muse | 2026-12-16 | TESTED FAIL — lump-vs-split E: worst median, best drawdown | 2026-12-16 | Dead |
| H-033 | Destination timing: income never waits, but routes to fresh -20% names vs VOO vs equal-weight control | Den/Muse | 2026-12-17 | TESTED FAIL — destination-timing eb0600b: routing lost to equal-weight DCA into same universe in every universe OOS; honest G2010 universe -0.8% vs VOO, beat 21% of cohorts; Mag-7 'win' is hindsight universe diluted | 2026-12-17 | Dead; income to VOO on arrival |
| H-034 | Book proposals head-to-head: Graham 50/50 bands, Edleson value averaging, Faber, Antonacci, Kitces-Pfau CAPE, Asness tilt | Books (see 2026-12-17-books-continuous-investing.md) | 2026-12-17 | TESTED FAIL — book-proposals 5d42ea97: no published rule with author's parameters beat immediate monthly DCA on terminal wealth post-publication (Faber/GTAA/GEM/value averaging/Kitces-Pfau/Asness 9-56% behind); several delivered promised drawdown control (Faber -25% vs DCA -49% over 77y). Contributor already owns much protection rules sell | 2026-12-17 | Drawdown rules labelled insurance; income stays immediate |
| H-035 | Rebalancing by contributions (redirect income to underweight) vs calendar/threshold selling | Bernstein; Vanguard | 2026-12-17 | TESTED PASS — rebalance-by-contributions b1c572d: PASS drift control equity-heavy, PARTIAL 60/40, FAIL return rule | 2026-12-17 | Use flow for drift, no return claim |
| H-036 | SGOV reserve sizing for next -20% trigger (how much cash to hold) | Muse | 2026-12-16 | TESTED INCONCLUSIVE — portfolio-rules 3bcd759: H-036 reserve INCONCLUSIVE | 2026-12-17 | Sizing preference, not proven edge |
| H-037 | Buy-plan 50/50 tranches, date-OR-price second tranche (exact MSFT/TSM form) | Muse, Den approved Dec 16 | 2026-12-16 | TESTED INCONCLUSIVE — tranche-rules 4ab811f: price-or-date sound compromise, date cap earns keep | 2026-12-17 | Keep date cap; no return-edge claim |
| H-038 | Stop-add below -35%/-40% dip (buy-plan guard) | Muse | 2026-12-16 | TESTED FAIL — tranche-rules 4ab811f: stop-add -35/-40 FAIL unconditional/dead letter on -25-or-date (1/96), narrowing stop INCONCLUSIVE, widening rewards deep ladder | 2026-12-17 | Drop unconditional stop; narrowing version unproven |
| H-039 | Require credit widening before firing a tranche (buy-plan gate) | Muse from H-004 | 2026-12-16 | UNTESTED — tranche-rules 4ab811f split stops by credit regime but did not test the exact require-widening-before-firing gate with delay cost | - | Queued: exact tranche gate |

## 3. Quality, Lynch, Weinstein, fundamentals

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-040 | Trailing PEG <1 buy / >2 exit | Lynch, *One Up On Wall Street* | 2026-12-12 | TESTED FAIL — peter-lynch-fundamentals Suite 2: FAIL all horizons OOS and IS; forward PEG untestable free | 2026-12-12 | PEG = description |
| H-041 | Full Lynch agent (classify, story test, news) monthly walkforward | Lynch book; Den | 2026-12-12 | TESTED INCONCLUSIVE — lynch-agent-walkforward v2 book-faithful: 120 months, OOS P 0.53-0.55, 63d FAIL; v1 invented gate superseded. Verdict is on SPEC, not Lynch's method | 2026-12-16 | No proven edge claim |
| H-042 | Earnings-quality-in-dip: guide raises / earnings holding / quality filter adds return | Den ('smart, not dip-only') | 2026-12-16 | TESTED FAIL — quality-in-dip 70d032d: quality ranking NOT SUPPORTED as tail control OOS (top tercile knife 13.8% vs bottom 6.6%; 2022 reversal); guide-raise UNTESTABLE free | 2026-12-17 | Quality != risk control claim |
| H-043 | Weinstein stock Stage 2 entry, full rule, Stage 4 exit | Weinstein book | 2026-12-12 | TESTED FAIL — weinstein powered 100 names 2010-2026: entry INCONCLUSIVE 21-63d, FAIL 126d; Stage 4 exit PASS 21d only, wrong IS. weinstein-technical superseded | 2026-12-16 | Stage = description |
| H-044 | Segment census + competitor bar per segment improves picks | Den Dec 16 | 2026-12-16 | DESCRIPTIVE — report completeness rule, no return claim testable as stated | 2026-12-16 | Keep in reports, no alpha claim |
| H-045 | Story-break tripwires / broken-story sell-all; trim zones into strength | Den/Muse Nov 23 | 2026-11-23 | UNTESTED — thesis statements are per-name judgment; mechanical proxy (guide cut + margin) never run. Trim zones now TESTED FAIL (sell-rules Dec 17, see H-050): distant rungs cap mean, tail identical to hold | - | Queue story-break proxy or keep judgment-labelled; trim zones banned as return/risk claim |
| H-046 | 10% single-position ceiling improves risk-adjusted outcome | House rule (NOT Lynch) | 2026-11-21 | TESTED FAIL — portfolio-rules 3bcd759: H-046 10% ceiling FAIL return+risk-adj (tail insurance only) | 2026-12-17 | Keep only as insurance, labelled |
| H-047 | ADBE one-quarter-of-proof re-entry (ARR->6%+, Creativity 5%+, guide raise, stage 2) | Den Dec 10 | 2026-12-10 | UNTESTED — single-name, n=1 forward; class version (proof quarter after story break) testable | - | Watch-only; queue class test |
| H-048 | Breakeven exit stance (sell NVDA/GOOG/META only at/above cost) | Den Nov 23 | 2026-11-23 | TESTED PASS — portfolio-rules 3bcd759: H-048 hold PASS mechanical/exit trigger adds nothing (hindsight) | 2026-12-17 | Breakeven exit = Den's choice, not edge |
| H-049 | COIN parked permanently / cyclical low-P/E = peak, PEG n/a | Den/Lynch cyclical | 2026-11-21 | DESCRIPTIVE — position decision + category framing; crypto-cycle timing untested (crypto row below) | 2026-11-21 | None |
| H-050 | Starter limit levels (QCOM/META/ASML/TSM/AVGO) and NVDA sell ladder into strength | Muse analyst proposals | 2026-12-11 | TESTED FAIL (limits) — starter-limits Dec 17: -15% limit below fresh -20% filled 33% OOS, -20% filled 20%; incl. unfilled every limit lost to buying now (Pool30 OOS NOW 1.241 vs -15% 1.101, widening 1.366 vs 1.140); narrowing -25% small-n wash. Limits = regret insurance ~14-19pp. Sell ladder TESTED FAIL too (sell-rules Dec 17): from -30% close, +37/41/44% cluster Pool30 OOS 1.210 vs hold 1.259 (n=38), -40% tier 1.182 vs 1.307 (n=17); honest G2010 mean wash but p10/underwater identical to hold — rungs only fill in recoveries, so no tail protection. Only selling now or Weinstein exit+reclaim (INCONCLUSIVE) moved the tail | 2026-12-17 | Look levels watch-only; dip+credit trigger or H-084; risk reduction = sell some now (sizing choice), never a distant ladder |
| H-051 | VOO in thirds now/-15%/-20% for new index money | Muse Nov | 2026-11-21 | TESTED FAIL — superseded: index-dips + lump-vs-split + continuous-income (waiting loses) | 2026-12-16 | Dead, do not cite |
| H-052 | Multi-lens quorum / analyst-hedgefund verdicts predict returns | Muse | 2026-06-08 | UNTESTED — discipline value shown (vetoed euphoria), return edge never scored forward with ledger | - | Queue: verdict ledger scoring |
| H-053 | Matveev AI-investing framework picks | Khariton Matveev (voice) | 2026-10-16 | UNTESTED — adopted as skill, never backtested | - | Watch-only |

## 4. Smart money

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-054 | Congress PTR buys (all members, filing date) beat random | Muse | 2026-12-12 | TESTED INCONCLUSIVE — ptr Suite 4: 21d PASS n=6,036, 42d INCONCLUSIVE, 63d FAIL; Pelosi FAIL 42/63d; Trump OGE n=7 descriptive | 2026-12-12 | 21d signal only |
| H-055 | Congress-exit veto (hard BUY block) | Muse | 2026-12-01 | TESTED FAIL — knife-stack no-exit filter mixed/unproven; Den demoted veto->signal Dec 16 (skills 2565a39) | 2026-12-16 | Signal, weighed by analyst |
| H-056 | Congress sells predict underperformance (standalone) | Muse | 2026-12-16 | UNTESTED — only tested as dip filter, never standalone sell signal | - | Queue: ptr sell leg |
| H-057 | Insider buy clusters 3+ / officer >=$500k | Lynch (insiders buy for one reason) | 2026-12-12 | TESTED FAIL — insider Suite 5: clusters OOS n=4 FAIL, officer n=11 INCONCLUSIVE 21/42d FAIL 63d; mega-cap clusters ~nonexistent | 2026-12-16 | STRONG BUY insider leg unproven |
| H-058 | 13F adds (Bridgewater/Renaissance/Millennium/top-5), filing date | Muse PLAN Suite 6 | 2026-12-12 | TESTED INCONCLUSIVE — 13f 4d2623a: copy INCONCLUSIVE (OOS +2-3pp 42-126d P .87-.93, IS opposite), quant copy FAIL, exits/trims mildly negative 21d then reverse; context not trigger | 2026-12-17 | Context in reports only |
| H-059 | Smart-money chart claims (who sold/bought overlays) predict next move | Muse | 2026-12-16 | UNTESTED — charts are filings display; predictive claim never scored | - | Descriptive; 13F H-058 inconclusive, ptr-sell H-056 queued |
| H-060 | Berkshire 13F copy, Pelosi/McCaul/Green copy portfolios | Muse v2 | 2026-05-27 | TESTED FAIL — legacy congressional/archive insider_backtest: bull-market concentrated CAGR, does not survive ptr filing-date test | 2026-12-12 | Superseded |

## 5. Public.com / technical / trading

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-061 | Public SMH dip-in-uptrend (EMA20 cross, +8/-10/30d) | Public template, Den variant | 2026-12-15 | TESTED FAIL — public-smh: FAIL OOS all horizons, CAGR +7.4% vs SMH hold +23.2%/VOO +9.4%; Dec 15 'works' was best-of-46, no benchmark | 2026-12-16 | Live agent disposition = Den |
| H-062 | SMH improvement variants (deeper, no cap, credit gate, -20% transplant) | Den | 2026-12-16 | TESTED FAIL — public-smh-improve: one -8% PASS = multiple-testing false positive, fails pooled | 2026-12-16 | Dead |
| H-063 | Dip-in-uptrend asset sweep (46 ETFs) | Muse | 2026-12-15 | TESTED FAIL — public-dip-in-uptrend legacy, superseded by public-smh | 2026-12-16 | Evidence trail |
| H-064 | Mag-7 golden cross + stop | Public template | 2026-12-15 | TESTED FAIL — public-mag7-golden-cross: 39 trades, 36% win, median -8.4% | 2026-12-15 | Watch-only/dead |
| H-065 | Intraday ORB/momentum/VWAP, crypto trend/low-freq daytrade | Muse | 2026-06-03 | TESTED FAIL — daytrade: all FAIL vs buy-and-hold after costs | 2026-06-04 | Gated, dead |
| H-066 | Intraday-bot crypto candidates (deflated Sharpe gate) | Muse | 2026-07-01 | TESTED FAIL — results/intraday_bot_summary, gate cycle Jul 1-2 | 2026-07-02 | Dead |
| H-067 | RSI(2) mean reversion SPY >200MA, idle in BIL | Connors RSI-2 | 2026-07-17 | TESTED PASS — hedge_strategy_builder legacy: OOS Sharpe 1.57 vs SPY 0.73, DD -4.8%, but CAGR 8.4% < SPY; no house median test | 2026-07-17 | Rerun house-standard before any use |
| H-068 | Momentum rotation to TLT; VIX spike fade | Muse | 2026-07-17 | TESTED FAIL — hedge_strategy_builder S1/S3 (2022 killed TLT leg) | 2026-07-17 | Dead |
| H-069 | Entry gate: momentum is best entry (BUY_NOW vs WAIT_RECLAIM) | Den | 2026-07-21 | TESTED FAIL — entry_gate: dead idea, failed Law #0 (~180 names 1993-2026) | 2026-07-21 | Dead |
| H-070 | AAPL weekly DCA capped satellite; waiting for technical dip vs immediate; $272 alert level | Den/Muse | 2026-07-10 | TESTED INCONCLUSIVE — aapl_weekly_dca v2 + aapl_entry_trigger legacy gates; $272 alert = descriptive evidence check, superseded by continuous-income | 2026-07-10 | Do not cite vs H-026 |
| H-071 | Wheel / cash-secured puts / covered calls | Muse v2 | 2026-05-27 | UNTESTABLE — wheel_strategy used Black-Scholes synthetic prices, illustrative only | 2026-05-27 | Needs real chain history |
| H-072 | PEAD gap-up, social momentum | Muse v2 | 2026-05-27 | TESTED FAIL — archive legacy; PEAD script tests gap momentum not real drift (known bias) | 2026-05-27 | Evidence trail |

## 6. Legacy v1/v2/v3 allocation + factors

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-073 | Dip-tranche 50/30/20 vs lump/DCA (VOO/QQQ/VXUS), quarterly starts | Muse v1 | 2026-05-27 | TESTED FAIL — backtest.py legacy: beat benchmarks on VXUS only; superseded by lump-vs-split/continuous-income | 2026-12-16 | Dead |
| H-074 | All-weather/permanent/golden butterfly/trend crash protection 2000-2026 | Dalio/Browne style | 2026-05-27 | TESTED INCONCLUSIVE — crash_protection legacy: DD -16% vs S&P -55%, Sharpe 0.65 vs 0.38, lags bulls; no OOS house test | 2026-05-27 | Context for v3 |
| H-075 | v3 Balanced allocation + dip ladder; v3 allocate today | Muse v3 | 2026-05-27 | TESTED INCONCLUSIVE — v3_proxy legacy: DD -27% vs -55%, 6.8% vs 8.3% CAGR; dip-reserve leg contradicted by H-026 | 2026-05-27 | Reconcile or retire v3 |
| H-076 | Factor/selection ETFs (MOAT COWZ RPV VLUE SPHQ QUAL MTUM SCHD NOBL USMV) beat SPY | Muse | 2026-05-27 | TESTED FAIL — fundamental_screens legacy: selection != alpha | 2026-05-27 | Dead as alpha claim |
| H-077 | Value/quality/momentum DIY factors, sector rotation, tech concentration, dual momentum | Antonacci, *Dual Momentum*; Muse | 2026-05-27 | TESTED INCONCLUSIVE — legacy 2020-2026 hindsight universes, CAGR inflated 5-15%; sector rotation fails 1999-2005. Antonacci exact H-034 FAIL vs DCA | 2026-05-27 | Only book-exact rerun counts |
| H-078 | Morningstar-proxy undervalued (>=20% below 52w high) | Muse v2 | 2026-05-27 | TESTED FAIL — morningstar legacy lost to VOO (flawed proxy; clean version = Suite 1) | 2026-05-27 | Superseded |
| H-079 | Mid-risk bubble-trimmed equal-weight core; alternatives (TLT/GLD/GBTC); era 2005-2020 | Muse | 2026-06-03 | TESTED INCONCLUSIVE — midrisk/alternatives/era legacy: mid-risk 7.6% CAGR DD -43%, no house test | 2026-06-03 | Context |
| H-080 | EDGAR filing-text discovery ('capacity constrained'), laggard rotation, argmax momentum | Muse | 2026-06-08 | TESTED FAIL — discovery_signal_summary: four hypotheses killed; momentum weak/decaying t=1.70 OOS; pipeline not built | 2026-06-08 | Honest law: cheap compute = priced |
| H-081 | BTC dip accumulation (Bollinger+RSI), BTC ladder, crypto uptrend/HLP | Muse/Den | 2026-06-04 | UNTESTED — BTC script legacy gate not house-standard; Nov BTC ladder was theoretical, never a rule (Den Dec 10); crypto uptrend/HLP out of equity scope, no suite | - | Flag scope: separate crypto ledger or queue |
| H-082 | Margin vs mortgage for house; Tahoe STR cost segregation | Den | 2026-12-10 | DESCRIPTIVE — arithmetic/tax math with stated rates, not a market hypothesis; rate path is Den's view | 2026-12-11 | Recompute on rate change |
| H-083 | Tax-loss harvesting / wash-sale timing adds after-tax return | Standard | 2026-12-10 | UNTESTED — mentioned in ADBE/rebalancing, never priced | - | Queue low priority |

## 7. Underwater-first deployment (Dec 17 2026)

Objective is P(underwater) and duration, not median wealth. Suite: `underwater-deployment` 5988348f (Shiller monthly 1950-2023 + SPY daily 1993-2026).

| id | Hypothesis | Origin | Added | Status | Resolved | Next step |
|---|---|---|---|---|---|---|
| H-084 | Weinstein confirmation (T-bills until index above rising 30w MA, then lump) keeps a drawdown-start deployment out of the water | Den problem; Weinstein, *Secrets for Profiting in Bull and Bear Markets* | 2026-12-17 | TESTED PASS (underwater objective) — today-like P(uw12) 2% vs lump 29% long (n=100), 2% vs 19% daily SPY+credit (n=47); med36 cost ~2pp long/10pp modern; median wait 5m | 2026-12-17 | Live rule candidate; V-shape cost stated |
| H-085 | Faster confirmations (50d, 200d reclaim, +10% rebound, credit turns positive) avoid the knife | Muse | 2026-12-17 | TESTED FAIL — daily data: bear rallies trigger all of them, underwater profile no better than lump; monthly-average results were smoothing artifacts | 2026-12-17 | Dead as entry gates |
| H-086 | Split/ladder/50-50/half-measures solve being underwater a year | Den question | 2026-12-17 | TESTED FAIL — dilute depth, keep most probability (half+Weinstein still 26% uw12); insurance only | 2026-12-17 | Sleep sizing, not knife avoidance |
| H-087 | Protective put/collar keeps deployment not-underwater | Muse | 2026-12-17 | TESTED FAIL (synthetic BS, model not market) — pays at expiry, screen still -40%, premium raises P(uw) in calm cases | 2026-12-17 | Real chains would not change mechanism |
| H-088 | Dip-names sleeve has better underwater profile than index | Muse | 2026-12-17 | TESTED FAIL — worst underwater profile tested despite hindsight Mag-7 median | 2026-12-17 | Single names = knife risk |
| H-089 | Ongoing contributions rescue an underwater lump | Muse | 2026-12-17 | TESTED FAIL — P(uw12) 27% vs 29% sleeve alone | 2026-12-17 | Report sleeve separately |
| H-090 | Single-stock straddle low beats a fixed-percentage dip line (single-stock put walls UNTESTABLE free) | options-levels follow-up | 2026-12-17 | UNTESTED — options-levels 7851fef: index version adds nothing vs fixed -4% placebo; single-stock straddles testable free, queued | - | Queued |
| H-091 | Missed dip tranche: don't chase a +3/+5/+10% rally, wait for retest or next fresh dip alert | Muse live advice Dec 17, challenged by Den | 2026-12-17 | TESTED FAIL — missed-entry: Pool30 OOS widening +5% (n=29) buy now 1.490 mean 252d vs retest 1.256 (fills 45%), next alert 1.282, half 1.373; flat 2-days-late also buy now. 63d forced retest = regret insurance only | 2026-12-17 | Rule: fired tranche gets placed now; "don't chase / next alert" banned for proven triggers |
| H-092 | Decided exit execution: limit +5/+10% above market or wait 21/63d beats selling at market now (~-19% DD, not Stage 4) | Muse live question Dec 17 (small-position exit) | 2026-12-17 | TESTED FAIL — sell-rules Q2: Pool30 delay 'edge' (+2.3pp LIM10_63 OOS n=69) is leftover winner exposure (hold +11.9pp); honest G2010 every limit -0.4..-1.8pp mean (n=67 OOS), wins median only; unfilled forced sales 0.94-1.01 vs 1.06-1.15 for selling now. Plain wait63 least bad = beta, not timing. Thesis-broken conditioning can only make delay worse | 2026-12-17 | Rule: decided exit sells at market now; half-now/half-limit only as measured regret fee (~0.2pp) |
