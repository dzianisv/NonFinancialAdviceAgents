---
name: alert-stocks-uptrend
description: "Stock index and ETF dip alerts, weekly uptrend and falling-knife checks, and dip deployment planning for VOO, QQQ, broad ETFs (VXUS, VTV, SCHD) and a user-configured stock watchlist. Use when asked to \"warn me when VOO is a falling knife\", \"tell me when the dip is safe to buy\", \"alert me when VOO turns up\", \"notify me when VOO / QQQ drops 20%\", \"show only what dropped\", \"how to buy the dip\", \"ladder or DCA\", or to make a tranche plan. Stocks and stock ETFs only, never crypto. Alerts are information only, never buy orders."
---

> **Local configuration:** If `~/.config/alert-stocks-uptrend/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `ALERT_STOCKS_UPTREND_CONFIG` selects another config file; `ALERT_STOCKS_UPTREND_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Alert Stocks Uptrend

One skill for dip alerts, weekly trend checks and deployment planning.

- [Part 1: Index/ETF and watchlist dip alerts](#part-1-indexetf-and-watchlist-dip-alerts)
- [Part 2: Weekly uptrend and knife checks](#part-2-weekly-uptrend-and-knife-checks)
- [Part 3: Deployment and tranche planning](#part-3-deployment-and-tranche-planning)

The daily job `alert-stocks-uptrend` runs all three parts after the US close, in one combined chat alert. Combine them into one chat alert; Telegram delivery is described in Part 2. If nothing new fired, send nothing.

## Rules for every part

1. **Alerts are information only. Never place, change or cancel an order.** An alert is not a buy or sell instruction. A deployment plan is a proposal until the user approves its funds, assets, levels and start date. Approved plans still produce only a proposed ticket for the user, who places every order.
2. **Every buy rule cites its backtest result.** Before proposing any buy or tranche schedule, read the current row in [`backtests/hypotheses.md`](../../../backtests/hypotheses.md) and follow [`financial-advisor`](../financial-advisor/SKILL.md) and [`backtest`](../backtest/SKILL.md). Cite the hypothesis id or suite, verdict, and out-of-sample (OOS, 2022 onward) evidence. If a row here differs from the ledger, the ledger wins. FAIL rules are never recommended. INCONCLUSIVE, descriptive, legacy and UNTESTED rules are watch-only. Testing a neighboring strategy does not prove a different exact rule.
3. **Fixed −15% entry is not recommended.** The Dec 12, 2026 test on 12 growth stocks recorded fixed −15% as **FAIL** OOS (42 days: mean +2.97% vs +5.49% for random days; median +2.09% vs +4.52%; win rate 56.0% vs 66.7%). H-003 is overall INCONCLUSIVE (30-name test passed only at 63 days), and H-012 records −10%/−15% as FAIL for mega-cap stocks. H-011: waiting for any VOO/QQQ dip tier FAIL. See the index result for Nasdaq −15% in Part 1.
4. **Every fact carries its source and date.** Link the primary source of market numbers. Never use stale data as current; if a fetch fails, record the failure and send no alert based on that data.
5. **Public skill, generic content.** Keep watchlists beyond the broad benchmark funds, holdings, amounts, shares, cost basis, account ids and state in the user's private configuration. Never write them here.
6. **Write in plain English.** No idioms or unexplained jargon. Explain any technical term at first use. For a company, say what it sells rather than printing only an investing category.
7. **Recurring buys are a separate plan.** These alerts do not stop the user's approved recurring investments. Monthly income invested on arrival: H-026 PASS. Never apply this skill to crypto; Lynch analysis does not apply to indexes or ETFs.
8. When company-level analysis covers several tickers, follow [Execution: one isolated worker per ticker](../stocks-hold-or-sell/SKILL.md#execution-one-isolated-worker-per-ticker). A worker assigned to one ticker does its own work.

| Level (first close from the trailing 52-week / 252-day closing high) | Indexes: S&P 500, Nasdaq-100, VOO, QQQ | Individual stocks |
|---|---|---|
| −10% | Information only. H-126 INCONCLUSIVE | Information only. H-012 −10% FAIL for mega-caps; otherwise untested |
| −15% | Information only. Never recommend a fixed −15% buy | Information only. Never recommend a fixed −15% buy (FAIL in the 12-name test; H-003 INCONCLUSIVE overall) |
| −20% | Information only. H-011 FAIL; H-126 INCONCLUSIVE | Pooled **PASS**, H-001 (30 large caps, OOS n=342–363, 21/42/63 days; 126 days PASS, 252 days INCONCLUSIVE) |
| −25% | Information only. H-011 FAIL; H-126 INCONCLUSIVE | Pooled **PASS**, H-002 (OOS n=234–244, 21/42/63 days; 126 days PASS, 252 days INCONCLUSIVE); mega-caps pooled H-012 PASS |
| −30%, −35%, −40%, −50% | Information only. H-011 FAIL | Deeper is not better: H-010 FAIL (−35%/−40% FAIL at every horizon, −30% mixed, −50% PASS at 252 days only). No new entry solely because it is cheaper |

The −20%/−25% passes are pooled: per-name results are INCONCLUSIVE (H-014). Check the per-ticker table in [`backtests/options-flow`](../../../backtests/options-flow). Even for a passing level, the alert only reports the crossing; any proposed buy is made separately under Part 3.

## Part 1: Index/ETF and watchlist dip alerts

### Daily index alerts

The weekly knife check can miss a sharp daily drop. Each day, check daily closes of **^GSPC** (S&P 500) and **^NDX** (Nasdaq-100) against their trailing 252-trading-day closing high. Notify the **first close at or below −10%, −15%, −20% and −25%**, each tier once per episode. Intraday touches do not count. Reset the tiers when the index closes within 3% of its trailing high. Keep episode state in a private state file so repeated runs do not repeat alerts. If one close crosses several tiers, send one alert naming the deepest tier and mark all crossed tiers as notified. The S&P −10% crossing is uncommon (about 5 episodes per decade since 1950) and always notifies.

Every index-tier alert is **information, not a buy signal**: [`backtests/index-dip-10/`](../../../backtests/index-dip-10/readme.md), **H-126, H-127, H-128 — all INCONCLUSIVE**, too few episodes since 2022 (no index tier reached 20 OOS episodes); **−15% on the Nasdaq-100 FAILs at 252 days**. Waiting in cash for an index dip lost to holding (H-011 FAIL: hold CAGR 13.98% vs wait for −20% 7.21%).

Each index alert prints:

1. **Index, close date, close, 52-week closing high and drawdown**, and the price levels (high × 0.90 / 0.85 / 0.80 / 0.75) as reference levels only.
2. **Base-rate confidence only.** "Since 1950, 23 of 37 completed S&P −10% episodes (62%, Wilson interval 46–76%) recovered to a new high within 252 trading days without reaching −20%; 11 of 38 (29%) became a −20%+ decline" (H-127 INCONCLUSIVE). No market condition tested separates recoveries from continued declines reliably, so show no condition-adjusted probability. State which base rate applies: it is the S&P 500 −10% base rate, not a separate forecast for the Nasdaq-100 or for deeper tiers.
3. **Conditions panel (context, not a score):**
   - **VIX:** level, and whether it was above 30 last week and is now falling.
   - **Credit spreads:** FRED BAA10Y, plus BAMLH0A0HYM2 when available; level and 4–8 week change, widening or easing. Label any HYG/LQD proxy as a proxy.
   - **Yield curve:** 10-year minus 3-month (FRED T10Y3M), inverted or not.
   - **Dollar:** DXY vs its 10-week average.
   - **30-week MA:** index vs its 30-week MA and the MA slope (stage), per [analyst-weinstein](../analyst-weinstein/SKILL.md).
   - **Speed:** days from the high to the −10% close.
   - **Knife-buy state:** fired / not fired, from Part 2.
4. **Overall market regime:** take it from [regime-detection](../regime-detection/SKILL.md); do not recompute its scoring here. Regime is context and does not change the base rate.
5. **Further-decline line:** after an S&P −10% signal the median further fall was −4.85%; the worst was −51.9% (Nov 2007 signal). Nasdaq-100 worst −80.3% (Apr 2000).
6. **Sizing note:** buying 1/3 at −10% and the rest at −20% or the knife-buy confirmation helped only when the decline continued, and trailed buying all at −10% by about 4.5 points at 252 days on the full sample (**H-128 INCONCLUSIVE**). Present sizing as the user's choice, not a tested rule.

Re-run H-127 when new episodes complete; promote a condition only if it PASSes under the backtest skill.

### Watchlist dips

Use VOO, QQQ plus the user's private watchlist. Run after the US close within the same daily job.

1. Pull the latest regular-session closes and 52-week highs (with dates) from a live source such as Finnhub, the exchange or TradingView. The 52-week window ends on the last regular-session close, even in a mid-session run; only a new close moves it. Drawdown = (price − high) / high.
2. For an on-demand check, use the current live price or the price the user states, and label it as live. Only a completed close fires a close-based tier alert or records a tier as crossed.
3. Notify **once** when a watchlist stock or broad fund first closes at or below **−20%** or **−25%**, regardless of the analyst's verdict. Verdicts do not suppress an informational alert. Record NOTIFY or NO (no new crossing) on every row in the private run file `dip-alert-<date>.md`. Re-arm a tier after the price recovers: use the index reset above for indexes, and for single stocks re-arm above −15% (the same re-arm as the Part 3 rolling watch).
4. −15% crossings, straddle lows and put walls do not trigger notifications (H-003; H-023 FAIL for options levels). Save them to the run file for the daily report. Index −10% alerts come from the index check above.
5. Also notify a sell or trim review when the business thesis broke **and** insiders or members of Congress are exiting; or on a **new** insider warning with corroboration (Form 4 sale filed in the last 24 hours meeting the warning rule, plus a congressional exit, an earnings break, a broken thesis, opportunistic sales, or biggest sellers selling more than 25% of their own holdings; see [`smart-money-signals`](../smart-money-signals/SKILL.md) gate 3); or when a tracked member of Congress exits a held position, even if the stock did not drop. An insider or congressional signal alone is not a veto, and a broken thesis still goes to the user's fundamental review. Route any sell decision through `financial-advisor`. Do not carry trim-into-strength sell ladders: distant trim ladders **FAIL** (H-050, `backtests/sell-rules`).
6. Compute **days of growth lost**: calendar days from the first daily close at or above today's price to the date of the price used. Show the number and the date. Derive the reference date from the current data pull, never from a previous run. If the first such close is at, or within 30 days after, the start of the available history, print "at least N days (price already reached by <date>, near the start of available data)". Cross-check counts against the daily report for shared tickers.

### Watchlist alert content and review

The alert lists only tickers that triggered: **Ticker | % down | days of growth lost | why it fell | review and evidence**. Give one line on why it fell, with source and date ([tradingview-news](../tradingview-news/SKILL.md)).

Every −20%/−25% (or deeper) row, and every matching valuation-table row, prints:

- **News check:** OFF (filings intact; name the cause of the fall) or ON (guidance cut, backlog decline, or a filing that breaks the thesis; name and date it, and give the next filing date that decides). While ON, propose no purchase.
- **Market context:** SPY's Weinstein stage on the latest completed weekly close. A stage-2 or reclaim reading is a Weinstein setup only when SPY and the stock's group are also stage 2; otherwise label it "not a Weinstein setup — the overall market does not support it" ([analyst-weinstein](../analyst-weinstein/SKILL.md), Operating Rule 14). Treat this as context: market-stage gates for single-stock dips are **H-007 INCONCLUSIVE**.
- For companies in the AI supply chain, classify the fall with the chain graph in [analyst-hedgefund](../analyst-hedgefund/SKILL.md) (`references/ai-chain-graph.md`): **company-specific** (the customers and related earnings are intact) or **chain-wide** (a major customer cuts capital spending, a financing or guarantee event, a change to a major lab agreement, or falling supplier revenue). While a chain-wide problem is unresolved, propose no purchase in affected companies until the analysis is rerun.

Review an individual stock on why it fell: earnings and guidance, estimate revisions, filings, valuation at the current price, insiders, Congress and other filings. A broad market decline and a company-specific decline are different situations, but neither automatically means buy. Use these views, in order:

1. **Business:** [analyst-peter-lynch](../analyst-peter-lynch/SKILL.md). Have earnings held up while the price fell, or have earnings declined?
2. **Options:** [whale-options-flow](../whale-options-flow/SKILL.md), descriptive only.
3. **Filings:** institutional 13F, congressional PTR and government official OGE disclosures.
4. **Insiders:** Form 4, per `smart-money-signals`.

Use one review label per row: **REVIEW FOR A PROPOSED BUY** (only with a cited PASS for that asset type and level), **WAIT**, **HOLD**, **TRIM**, **SELL**, or **DON'T ADD**. The alert remains information only.

Supporting evidence and limits:

- Valuation and momentum do not by themselves create a buy. Treating PEG < 1, earnings and congressional filters as a return-improving stack: **H-009 FAIL**. Quality ranking as protection: **H-042 FAIL**. Valuation gates for deployment: **H-025 FAIL**. Momentum as an entry rule: **H-069 FAIL**. Waiting for a turn above the 50-day MA was among the worst deployment methods in **H-031**. Momentum, the 50-day and valuation are information, never entry gates.
- Straddle lows and put walls: **H-023 FAIL**; single-stock straddles **H-090 UNTESTED**. The Dec 12, 2026 volatility proxy for straddle lows was **INCONCLUSIVE** (12 stocks; the 30-name Suite 1 passed at 42 days only). Unusual options flow is UNTESTABLE without paid data; options sentiment as a predictor **H-024 FAIL**.
- Index forward P/E bands are descriptive only: VOO ≤17 low, 17–19 middle; QQQ ≤20 low, 20–23 middle; above those ranges relatively high. Label them untested valuation context. Do not turn a cheap index or a −15% index decline into a buy.

**Insider buying plus options (context only, formerly labelled STRONG BUY).** Report it as an observation, not a stronger buy verdict. The combination is **UNTESTED**; insider-cluster buying is **H-057 FAIL**, and options levels are H-023 FAIL. Both observations must hold to mention the combination; for a company with no Form 4 filings, mark the insider side unavailable, never passed.

- Insiders: opportunistic open-market purchases (Form 4 code P) in the last 90 days; exclude option exercises, gifts and scheduled purchases. Either 3+ distinct insiders within 30 days or one CEO/CFO/COO purchase of at least $500K; total buys at least $500K; buy prices within 15% of the dip level; no open-market sales by officers in the same 90 days.
- Options: put wall at or within 5% below the level, at the nearest expiry with real open interest; level inside the straddle range; put-wall open interest at least 5,000 contracts; call-minus-put implied-volatility spread not negative where available.
- These numeric thresholds were chosen by the skill's authors, not derived from research. Put walls are inferred from daily open interest and change. Never use max pain as a price floor.

### Dip chart

Post one chart with each dip alert, built by [`scripts/build_dip_chart.py`](scripts/build_dip_chart.py) (matplotlib):

```bash
python3 scripts/build_dip_chart.py <run-input>.json <output>.png
```

Input JSON: `{"as_of": "<date and time>", "rows": [{"ticker": "<TICKER>", "pct": -20.5}], "footnote": "<sources and dates>"}`. `pct` is negative below the 52-week high. The script draws vertical bars, worst at the left: red ≤ −25%, orange −20% to −25%, gold −15% to −20%, green above −15%, with dashed lines at −15%, −20% and −25% and a label on every bar. Deliver the PNG in chat and, if configured, through Telegram `photo_cmd` (Part 2). One chart per alert.

For the full watchlist valuation table, insider-warning facts and agreement with the daily report, follow [watchlist reporting](references/watchlist-reporting.md).

## Part 2: Weekly uptrend and knife checks

Weekly checks for VOO (S&P 500) and QQQ (Nasdaq-100), evaluated by the daily run on completed weeks, plus a knife-only check on VXUS, VTV and SCHD.

### Broad-ETF knife check: VXUS, VTV, SCHD

Run check_uptrend.py --tickers VXUS VTV SCHD with its own state file, using the same knife condition: drawdown ≤ −10% from the 52-week high, or weekly close below a falling 30-week MA. Notify only on a state change: newly entering KNIFE, exiting KNIFE, or crossing −10% / −15% drawdown. Report close, drawdown %, close vs 30-week MA and MA slope. These are information alerts; no tranche follows from them. Approved recurring buys continue. The weekly [stocks-report](../stocks-report/SKILL.md) carries the summary; this skill owns the daily warning.

### 30-week MA reclaim (backtested Dec 4, 2026)

Weekly data, SPY 1993–2026 and QQQ 1999–2026 (Yahoo Finance, adjusted close). Outcome "uptrend follows" = no new low below the signal week's low in the next 4 weeks AND close 4 weeks later above the signal week's close.

| Rule | SPY | QQQ | Combined |
|---|---|---|---|
| 30w MA reclaim, no filter | 52.7% (39/74) | 46.9% (23/49) | 50.4% (62/123) |
| **30w MA reclaim + volume > 12w avg** | **65.4% (17/26)** | 47.4% (9/19) | **57.8% (26/45)** |
| 50w MA reclaim, no filter | 51.2% (22/43) | 62.2% (23/37) | 56.2% (45/80) |
| 200d MA reclaim, no filter | 45.5% (25/55) | 52.4% (22/42) | 48.5% (47/97) |

- **The rule is 30-week MA reclaim, no volume condition.** First weekly close above the 30-week MA after at least one prior weekly close below it. Volume is NOT a condition — it is reported as a side note in the alert (this week's volume vs the 12-week average, up or down). The volume-filtered variant (65.4% SPY / 57.8% combined) is documented only; the alert trigger stays simple. The 50-week MA is better on QQQ alone (62.2%) — documented, not the rule; one rule for both tickers, no per-ticker cherry-picking.
- **No reclaim-family rule reached 75%.** Higher volume thresholds (1.5x, 2x) made hit rates worse, not better. The binding leg is no-new-low: even the best rule holds the low only ~81% of the time on SPY. Never present the reclaim signal as a 75%+ confirmation. The shipped reclaim rule (no volume filter) is a ~50% signal (50.4% combined, 52.7% SPY) — a reclaim watch, not an edge. The 75% rule is the knife-buy rule below — a different signal, not a reclaim filter.
- Volume average = mean weekly volume of the 12 weeks BEFORE the signal week, excluding the signal week, so the reclaim week's own volume cannot inflate the average.
- No row in the canonical ledger records this reclaim as a PASS; treat these results as historical observations. Faster 50-day and 200-day reclaim confirmations: **H-085 FAIL**. Do not recommend a buy on a reclaim alone.

### The knife-buy signal (backtested Dec 5, 2026, round 12)

A signal that a decline may be ending — different from the reclaim: it fires at the fade week, in the knife, not weeks later at the moving average. Backtest: SPY 1993–2026 + QQQ 1999–2026, Yahoo Finance; same strict outcome as above (no new low below the signal week's low in 4 weeks AND higher close 4 weeks later). The live check runs VOO/QQQ (VOO tracks SPY; the backtest was on SPY).

**The rule: VIX fade AND close in the top third of the week's range AND dollar below its 10-week average, in a knife week.** Every leg observable at the signal week's Friday close:
- **Knife gate:** drawdown ≤ −10% from the trailing 52-week high, OR close below a falling 30-week MA (MA slope over 10 weeks < 0 and close < MA).
- **VIX fade (first-completion only):** weekly VIX above 30 last week and falling this week. A run of falling weeks counts once — the second falling week is not a new signal.
- **Close location:** loc = (Friday raw Close − weekly raw Low) ÷ (weekly raw High − weekly raw Low); top third means loc ≥ 0.67. Zero-range week counts as 0.5.
- **Dollar below:** DXY weekly close below its own 10-week MA (spread < 0) at the signal week. A state, not an event.

**Backtest (round 12, family A, cross-checked by family B): O1 90.0% (18/20), main 90.0% / holdout 90.0%; also 95% higher in 8 weeks, 100% in 12 weeks.** Widened to 8 indices the same legs give O1 80.0% (n=80, main 82.9% / holdout 76.9%). Both legs are necessary, neither sufficient: within the fade set, adding the dollar leg lifts O1 43.5% → 90.0%, adding the location leg lifts 38.5% → 90.0%; the negative control (fade with dollar ABOVE its average) is 31.0%.

**Caveats that travel with every knife-buy alert — print them in the message:** n=20 exactly (one flip = 5pp), only 12 distinct weeks behind the 20 rows, legs selected on full-history evidence so the split is not clean out-of-sample validation, and the next live fire is the first true out-of-sample test. ~1 signal per 2–3 years per ticker. This result is not a recorded PASS in the canonical ledger. H-126 tested an index −10% episode followed by the first knife-buy confirmation: **INCONCLUSIVE** (n=9). DXY as a gate on stock dips: **H-015 FAIL**. Report KNIFE-BUY as information, not as a recommended buy.

### The knife warning (don't buy the dip)

A knife week is a week when the knife gate is true — drawdown ≤ −10% from the trailing 52-week high, OR close below a falling 30-week MA. Buying the dip in a knife week is the losing side of the backtest: across 5 indices, a buy in a knife week wins the strict outcome (no new low in 4 weeks AND higher close after 4 weeks) only 31.8% of the time (n=1,989) — it fails about 2 times in 3. A reclaim that fires inside a knife is worse still: 26.7% (n=30) vs 50.4% ungated (round 7) — a reclaim ≥10% down is a fade, not a confirmation, so the reclaim signal does NOT fire inside a knife.

The alert fires once per knife episode, on the week the gate first turns true. Message: ticker, week, close, which branch fired (drawdown −X% from the 52-week high and/or close below a falling 30-week MA), the fail rate above. No tranche follows from this alert; approved plans are checked separately in Part 3. The regular weekly DCA is a separate plan and this alert does not stop it. (Stage 4 is a subset of the knife gate.)

### The signals

1. **KNIFE.** The knife gate first turns true for a ticker (one alert per knife episode). Message: ticker, week, close, which branch fired (drawdown −X% from the 52-week high and/or below a falling 30-week MA), the fail rate (buys in knife weeks win the strict outcome only ~32% of the time). Information only.
2. **KNIFE-BUY.** VIX fade AND close in the top third of the week's range AND DXY below its 10-week average, in a knife week (all legs at the signal week's Friday close, first-completion only). Message: ticker, week, close, VIX last week → this week, close location, DXY spread, the backtest (90.0%, 18/20, both halves 90%) AND the caveats (n=20 on 12 distinct weeks; legs selected on full history; next live fire is the first true out-of-sample test) and H-126's confirmation variant INCONCLUSIVE; information only. A knife-buy week can coincide with a reclaim week; when both fire, report KNIFE-BUY (the stronger signal) and note the reclaim.
3. **RECLAIM (SIGNAL).** First weekly close above the 30-week SMA after at least one prior weekly close below it — and NOT in a knife week (a reclaim inside a knife is a fade, 26.7%, and does not fire). Message: ticker, week, close, 30-week MA, analysis only, no tranche due. Side note in the message: whether this week's volume was above or below the 12-week average (volume ratio) — context only, never a condition.
4. **KNIFE-OVER.** The knife gate clears after having been true — the episode that started on the recorded `knife_start_week` is over. Fires once, when the episode closes. Message: ticker, week, close, the episode start week, and that the falling-knife episode is over. (The broad-ETF exit event; same rule for VOO/QQQ.)

### Weekly-check rules

1. **Daily check, weekly-close confirmation only.** Evaluate only the latest COMPLETED week (Friday close). A mid-week poke above the MA is not a signal.
2. **Volume is a side note, not a condition.** The alert reports whether this week's volume was above or below the 12-week average; it never gates the signal. Never alert on volume alone.
3. **One alert per signal.** State tracks the last alerted signal week and last stage per ticker. If nothing changed since the last alert, stay silent.
4. **Never place orders.** No signal here is a buy call.
5. **If the data fetch fails, log the failure and stay silent.** Never alert on stale data.
6. **No private data in this skill:** no holdings, no position sizes, no account ids.
7. **Knife-buy is evaluated exactly as backtested.** Same-week AND of the three legs, knife-gated at the signal week, first-completion only on the VIX fade. Never fire on a mid-week reading, never fire twice on one falling-VIX run, never alert on the VIX fade alone (48.0% on the strict outcome) or on location or the dollar alone.
8. **The knife gate excludes the reclaim, and KNIFE-BUY outranks KNIFE.** Verdict precedence: KNIFE-BUY > KNIFE > SIGNAL > KNIFE-OVER > QUIET. One KNIFE alert per knife episode (state tracks the episode's first week); a knife-buy week inside an open episode reports KNIFE-BUY, not KNIFE.
9. **Provisional week: never alert on it.** If the latest Friday's price is not published yet (Close NaN in Yahoo — the row exists but the price is missing), the weekly bar silently reuses the prior day's close. The script reports the would-be verdict as PROVISIONAL and never alerts on it or touches state; the alert fires when the week completes. Found Dec 5, 2026: the Dec 4 week printed Dec 3 closes while Dec 4 Close was NaN.
10. **QUIET is not "wait" — the script action describes the current state.** Before discussing a buy or wait on any checked ETF, run check_uptrend.py for that ticker and state its action verbatim with close, MA, drawdown, knife and stage. action=stage-2 means only simplified Stage 2 (above the MA, no knife) — not a buy call; the full analyst-weinstein check decides. The latest completed weekly close is the confirmation; never invent an extra week of waiting, and never convert QUIET (no new alert) into "do not buy". The reclaim rule gates tickers below the MA (transition/Stage 4); it never delays a Stage 2 ticker already above it.

11. **The alert action is simplified Weinstein, not the full book (Dec 8, 2026).** Before advising a buy on a Stage 2 ETF, read and follow [analyst-weinstein](../analyst-weinstein/SKILL.md) and run its five-input check on the latest completed week. Do not duplicate its criteria here. Never present simplified `stage-2` as a clean full-Weinstein buy when that check conflicts. Since Dec 13, 2026 the script prints the full five-input Weinstein state alongside the simplified action (see "The five-input output" below) — the inputs are there so the conflict is visible in the same line; the script itself still never issues a buy call, and when RS and/or volume conflict with a `stage-2` label the analyst-weinstein downgrade rule ("Stage 2/3 borderline — topping watch") is the call, not the simplified label. A run that labels stages saves the script output for every labelled ticker in the run record before delivering the label.

### The five-input output

`check_uptrend.py` prints the full five-input Weinstein state on every line, next to the simplified `action=` (which stays state-only: `knife-buy` / `knife` / `stage-2` / `transition` / `stage-4`, never a buy call). Definitions are the analyst-weinstein framework's operational definitions, identical to `stage_check.py`:

1. **Price vs 30-week MA + MA slope** — `close_adj` / `close_raw`, `ma30`, `vs_ma` (price vs MA, %), `slope10` (MA change over 10 weeks, %). Source: Yahoo Finance weekly bars, Friday closes, split/dividend-adjusted.
2. **Volume** — `vol_ratio` (this week vs the 12-week average, excluding this week) plus the 12-week signature: `vol_up12` / `vol_dn12` (average weekly volume, billions, of up weeks vs down weeks over the last 12 weeks; a week's direction is its close vs the prior week's close) and `distrib` (true when down-week average volume exceeds up-week average — distribution). Volume is context only, never a condition.
3. **Relative strength (Mansfield)** — `rs_bench=SPY`, `rs26w` (26-week change of the ticker/SPY weekly-close ratio), `rs_vs_avg52` (ratio vs its own 52-week average, the zero line). Positive = beating the market. For VOO the ratio is near-flat by construction (VOO tracks SPY); read QQQ/SCHD/VXUS/VTV against it. Source: Yahoo Finance daily closes, same window as the price series.
4. **Base** — `base_weeks` (consecutive weeks back from the latest close during which the weekly close stayed within ±5% of the 30-week MA — basing around the average; 0 = not basing) and `base_range` ((max−min) weekly close over those base weeks, %). A stage-2 label with no base underneath and no breakout volume is the retest trap, not a breakout (Nov 9, 2026 SPY).
5. **Breadth / market context** — `mkt_spy_stage` (SPY's own simplified stage, same price-vs-MA + slope rules), `mkt_spy_slope10`, and `breadth` (share of the tickers in this run above their 30-week MA, e.g. `1/3` — a narrow breadth proxy over the checked tickers only, not the whole market). A stage-4 market vetoes new longs regardless of the ticker's own inputs.

When reporting a run, the table carries the five inputs per row (or the key ones: vs MA, slope, volume signature, RS, base, market stage) — a stage label without its inputs is not a Weinstein call. `--asof YYYY-MM-DD` reruns the check as of that US Eastern date (historical reruns only; the latest completed week on/before that date is used).

### Telegram delivery

The script owns Telegram delivery, like `watch.py` in
crypto-alert-uptrend. The job posts the same text to the Stocks chat;
the script sends it to Telegram itself when the alert fires.

- Config lives in the state file only, never in this skill or the
  script: `chat_id` (the Telegram chat with the bot), `notify_cmd`
  (any command that sends a message when called as
  `<cmd> <chat_id> <text>`), `photo_cmd` (any command that sends a
  photo when called as `<cmd> <chat_id> <photo_path> <caption>`).
  Both state files carry them
  (`voo-qqq-uptrend-state.md`, `etf-knife-state.json`):
  `notify_cmd` = `["python3", "<path-to-sender>/send_message.py"]`,
  `photo_cmd` = the same path with `send_photo.py`. The token and the
  chat id never go in this skill, in the script, or in the job body —
  the notifier owns authentication, and the chat id lives only in the
  local state files.
- Every firing alert (KNIFE, KNIFE-BUY, SIGNAL, KNIFE-OVER) is sent
  to Telegram by the script with the plain-English text from the
  signal sections above, and the run line ends with
  `TELEGRAM SENT`. With no `chat_id` or `notify_cmd` configured, the
  line ends with `TELEGRAM PENDING` and nothing is sent.
- **Failure isolation is absolute:** a Telegram send failure never
  blocks the run, the state update, or the chat alert — the line ends
  with `TELEGRAM FAILED` and the job's batched Telegram message
  includes that alert as fallback. Silent runs stay silent in both
  channels.
- **Verify the path with `--test-notify`:** `check_uptrend.py
  --state <state> --test-notify` sends a test message through the
  configured notifier and exits without running the check or touching
  alert state.
- **Dip chart:** the chart is built by the Part 1 chart script, not by
  check_uptrend.py, so it goes out from the job — Telegram photo via
  `photo_cmd` from the state file (short caption; the full alert text
  already went out as its own message), chat as an attachment. A
  photo-send failure never blocks, delays or replaces the text alert.
- **Batching:** the job's one batched Telegram
  message covers only the checks the script does not send itself
  (index and watchlist dips, broad-ETF drawdown crossings, approved
  tranche proposals, and any other checks configured in the job). Uptrend alerts arrive on Telegram straight from the
  script when they fire — so on a day when both an uptrend alert and
  another check fire, Telegram gets two messages instead of one
  batched message. Chat still gets one batch.

### Running the check

```bash
python3 scripts/check_uptrend.py [--tickers VOO QQQ] [--state PATH] [--asof YYYY-MM-DD] [--test-notify]
```

Prints one line per ticker: `SIGNAL`, `KNIFE-BUY`, `KNIFE`, `KNIFE-OVER`, or `QUIET`, with close, 30-week MA, volume ratio, Weinstein stage, plain action, the knife legs (VIX last week → this week, close location, DXY spread, drawdown, knife-gate state and which branch fired), and the full five-input Weinstein state (price vs MA + slope, 12-week up/down volume signature, Mansfield RS vs SPY, base weeks/range, SPY market stage + breadth — see "The five-input output" above). A firing line ends with `TELEGRAM SENT` / `TELEGRAM PENDING` / `TELEGRAM FAILED` — the script sends the alert to Telegram itself (see "Telegram delivery"). `--test-notify` sends a test message through the configured notifier and exits without running the check or touching alert state. When reporting a run to the user — on an alert, or when the user asks to see the results — present ALL checked tickers (VOO, QQQ, VXUS, VTV, SCHD) as one table: Ticker | Close (date) | Drawdown % | 30-week MA | MA slope 10w | Price vs MA | Volume 12w (up/down, distrib) | RS 26w / vs 52w avg | Base weeks | Market (SPY stage) | Knife now | Weinstein stage | Action. Knife now is the current gate (`knife=True/False`), separate from the alert verdict: an already-alerted knife episode can print `QUIET` while the knife is still on, and the table must still say knife = yes. Action mapping: `action` is a state only, never a buy call: `knife-buy` / `knife` / `stage-2` / `transition` / `stage-4`. Never report only the firing ticker and never paste raw script lines as the report. A `PROVISIONAL` tag means the latest Friday price is missing — no alert, no state change. Exit 0 when the check ran, exit 1 when the data fetch failed (state untouched). State defaults to `~/.cache/alert-stocks-uptrend/state.json` and holds, per ticker, the last alerted signal week, the last alerted knife-buy week, the first week of the current knife episode, and the last stage, plus the Telegram config (`chat_id`, `notify_cmd`, `photo_cmd` — see "Telegram delivery"). The script is the only alerter for these weekly signals; index and watchlist dip alerts are Part 1. A schedule runs the script (or an agent runs it and reports); the script decides whether a signal fired. No agent judgment in between.

### Weekly check is done when

- A run prints KNIFE only on the first week of a new knife episode (gate first true), KNIFE-BUY only on a new knife-buy week (all three legs, knife-gated, first-completion), SIGNAL only on a new weekly-close reclaim outside a knife week, KNIFE-OVER only on the week the gate clears after an episode, QUIET otherwise.
- A firing line ends with `TELEGRAM SENT` (alert delivered to Telegram by the script), `TELEGRAM PENDING` (no notifier configured — nothing sent), or `TELEGRAM FAILED` (send failed — the job's batched Telegram message covers it as fallback). A Telegram failure never blocks the run, the state update, or the chat alert.
- A reclaim inside a knife week never prints SIGNAL.
- A run on a provisional week (latest Friday price missing) prints PROVISIONAL, returns QUIET and leaves the state file untouched.
- A mid-week run never alerts on the unfinished week.
- The state file records the last alerted week per ticker and the current knife episode's first week, so a repeated run does not re-alert.
- A user-facing run report is one table for all checked tickers with current knife state, Weinstein stage, and state for every row — including rows whose alert verdict is QUIET.

## Part 3: Deployment and tranche planning

Use this part when the user asks how to invest cash during or after a dip, or when the daily run checks a previously approved plan. Deployment method changes the shape of risk; it is not a promise of extra return. Every plan is a proposal until the user approves it.

### Proof before a proposal

A proposal cites a backtest from the ledger (hypothesis, suite, OOS numbers and sample size) or, for framing only, a book (title, author and what it says; chapter or section when known). If the exact variant is untested, run a backtest first under [backtest](../backtest/SKILL.md) or present it explicitly as unproven and watch-only, never as the recommendation. If a book and a backtest disagree about timing, the backtest decides. Label sizing choices as the user's or the analyst's choice.

### Separate the kinds of money

1. **Recurring income:** invest in the index on arrival (Maggiulli, *Just Keep Buying*, ch. 14; **H-026 PASS**). Reserves and routing income to dip candidates lost to this (**H-033 FAIL**, **H-034 FAIL**). Income does not wait for a dip.
2. **Lump cash for an index:** no index dip tier is proven (**H-011 FAIL**, **H-126 INCONCLUSIVE**). When the objective is higher median wealth, lump sum beat splitting (**H-027 PASS**: median value of $1 after 36 months 1.450 lump vs 1.400 split over 12 months; first-year drawdown −6.4% for the split vs −10.1% for lump; split over 3 months ≈ lump). When the objective is to avoid being below the purchase price, holding T-bills until the index is above a rising 30-week MA and then investing reduced that probability (**H-084 PASS** for this objective: 29% → 2% in the long history; median wait 5 months, 90th percentile 17 months; costly in a fast recovery such as 2020). Name the user's objective.
3. **Individual stocks:** plan tranches only after a fresh first close at −20% or −25% below the trailing 252-day closing high (**H-001 PASS**, **H-002 PASS**, pooled stocks only). Review the business first under Part 1. If the thesis is broken, propose nothing. A crossing in the last ~30 trading days is the tested case; treat an older crossing as weaker and say that reducing its size is an untested choice.

### Credit conditions

Get the overall market regime and credit data through [regime-detection](../regime-detection/SKILL.md). For the 21-trading-day direction used by the deployment tests below, use the change over the last 21 trading days in the ICE BofA US high-yield option-adjusted spread (FRED `BAMLH0A0HYM2`): a rise = **WIDENING**, a fall = **NARROWING**. The backtest proxy is the 21-day change in the HYG/LQD price ratio: a falling ratio = widening. Label real spread and proxy separately; the proxy's change is not in percentage points. A credit spread is the extra yield on riskier bonds over Treasuries; it is not the policy interest rate. If the change is exactly zero or the data is missing, report it as unchanged or unavailable and do not force a regime. Display conventions: [stocks-report](../stocks-report/SKILL.md), "Credit spread — how wide, in %".

Credit widening as a filter that improves dip entries is **H-004 INCONCLUSIVE** (downgraded Dec 18, 2026): the 2022–2026 result was mostly driven by Treasury yields, pre-2022 excess was −0.92 points, 2007–2009 widening lost money, and banks failed. Report credit as context, not as proof.

### Single-stock tranche options

**H-031 PASS** — `backtests/drop-deployment` (head `bea875b`), Mag-7 stocks at −20%, OOS, median value of $1 after 252 days. Widening: hybrid 1.260, ladder 1.247, lump 1.233, time DCA 1.214, wait for moving average 1.197. Narrowing: ladder 0.944, DCA 0.905, hybrid 0.887, lump 0.847. Ladder maximum drawdown −14.2% vs lump −22.8% across all regimes. At −25% with widening credit, lump was best (1.380 vs ladder 1.311). Percentages below are shares of the amount the user allocates to that plan.

**Widening → hybrid 50/25/25**

| Tranche | Size | Condition |
|---|---|---|
| 1 | 50% | at or after the −20%/−25% crossing close |
| 2 | 25% | price reaches −25% or +21 days, whichever first |
| 3 | 25% | price reaches −30% or +63 days, whichever first |

If the plan starts at −25%, or the first close is already below a later tranche's price, state which later tranches are immediately eligible and get the user's approval; do not combine them silently.

**Narrowing → price ladder 25% × 4**

| Tranche | Size | Condition |
|---|---|---|
| 1 | 25% | −20% |
| 2 | 25% | −25% |
| 3 | 25% | −30% |
| 4 | 25% | −35% |
| Remaining | any unfilled | +126 days from the starting event |

Time conditions complete the approved plan even if the price recovers. A named event check (monthly revenue, earnings) may replace a time condition if the user approved it; verify that check before proposing the tranche. The later −30%/−35% steps are remaining parts of a plan started at −20%/−25%, not new entry signals: starting a new position merely because a stock fell further is **H-010 FAIL**.

- Pure time DCA and waiting for a momentum turn were worse for these single-stock dip events (**H-031**). This does not change monthly investing of new income (H-026).
- General tranches at −20% did not beat lump on median return (**H-008 FAIL**); other variants: **H-037 INCONCLUSIVE**, **H-106 FAIL** for return, **H-128 INCONCLUSIVE** for indexes.
- Fixed starter limit orders below the current price: **H-050 FAIL**, **H-093 FAIL**. Never recommend a fixed −15% entry (see the rules at the top).

### Pausing for review

- A broken thesis at any depth (guidance cut, problematic filing) stops further purchases regardless of credit.
- A user may choose to pause additional purchases below **−35%** (or −40% for a plan written when the stock was already deep) and review the thesis. Honor that limit if it is in the approved plan: pending tranches stay pending until the user re-approves or edits the plan. The unconditional −35%/−40% stop-add rule is **H-038 FAIL** as a way to improve returns; present it only as an optional risk limit, and write down which limit, if any, the plan uses.

### Sizing

Backtests compare methods; they do not set position size. Illustrative choice only: fresh crossing + widening credit + small existing position, 1.5–2% of the portfolio for the whole plan; older or deeper crossing or concentrated sector, 0.5–1%. Label these as choices. Check the user's single-stock and sector limits before the first tranche. About 1 in 10 −25% entries reached −50%; size the plan so that a further decline can be absorbed without a forced sale.

### Approved plans and daily tranche check

Store approved plans in the user's private `buy-plans.yaml`. Create or edit a plan only from the user's explicit approval. Before each run, verify that the private file exists. If it is missing and no plan was approved, skip tranche checks. If an approved plan's file is missing, record the gap and propose no tranche; never recreate a plan from memory.

```yaml
created: YYYY-MM-DD
approved: true
plans:
  - ticker: TICKER
    total_usd: <usd>            # private; user can edit any time
    evidence: "H-001 PASS; H-031 PASS"
    sizing_note: "<size range and whose choice>"
    source: <report link>
    regime_at_plan: widening    # or narrowing
    method: hybrid              # hybrid | ladder
    require_credit: widening    # optional; omit if not used
    stop_add_below_dip_pct: -35 # optional user-chosen limit
    tranches:
      - pct: 50
        trigger: {type: now}
        trigger_text: "now (fresh -20% close, credit widening)"
        status: pending         # pending | fired | confirmed | skipped
      - pct: 25
        trigger: {any: [{price_lte: <level>}, {date_gte: "YYYY-MM-DD"}]}
        trigger_text: "-25% level OR date, whichever first"
        status: pending
      - pct: 25
        trigger: {any: [{price_lte: <level>}, {date_gte: "YYYY-MM-DD"}]}
        trigger_text: "-30% level OR date, whichever first"
        status: pending
```

Each daily run, after Parts 1 and 2, check the live completed close, drawdown from the 252-day closing high, credit and thesis. Use the user's private plan-check script if one exists; otherwise evaluate the file directly.

- **Pause first:** if the stock is below the plan's chosen pause limit, alert once `STOP ADD <TICKER>, thesis review` and send no ticket. A broken thesis also pauses the plan.
- **Credit condition:** if `require_credit: widening` and credit is not widening, the tranche waits; record why. This extra gate is **H-039 UNTESTED**.
- **Condition met** for a pending tranche: mark it `fired` with date and ticket, and send the user a proposed ticket: `PROPOSED BUY ~<shares> <TICKER> ~$<usd> (tranche i/n) — <backtest citation>; confirm after placing`. Shares = floor(tranche amount ÷ close).
- **Confirmed** only on the user's word after they place the order themselves. Never confirm from price action or portfolio changes.
- **Regime change during a plan:** report it and leave the plan unchanged. Widening to narrowing is a reason to consider pausing time-based tranches; narrowing to widening is a reason to consider moving sooner. Change the plan only if the user decides.
- **Missed tranche:** for an approved plan based on a passing entry, remind the user of the unplaced tranche at the current price. Waiting for a retest or the next alert: **H-091 FAIL** for that waiting advice. In OOS tests after a +5% rise within 5 sessions following a widening-credit dip (n=29), mean value of $1 after 252 days was 1.490 buying now, 1.256 waiting for a retest (retest came 45% of the time), 1.282 at the next alert, and 1.373 splitting half/half. Waiting wins in the median episode and loses on the mean. An optional alternative is a 63-day limit order at the original price with a purchase at expiry, labelled as insurance. The user still decides.
- Every standalone deployment proposal or ticket includes the credit line and, for index cash, the index vs its 30-week MA and whether that MA is rising.

### Optional deployment watches

Run only watches the user configured, preferably with private state that alerts once per change. If the state file is missing, compute from live data, report the gap, and do not rebuild state from memory.

- **Index lump cash:** alert when VOO changes to a close above its rising 150-day MA (MA vs 21 trading days ago), corresponding to the 30-week confirmation of **H-084 PASS** for the underwater objective.
- **Rolling single-stock dip:** first close at or below −20% from the trailing 252-day closing high, re-arming above −15% (**H-001 PASS**; rolling trigger vs fixed limit **H-093**: the fixed limit filled in 35% of OOS cohorts, the rolling trigger fired in 67%).
- No trim-into-strength sell ladders (**H-050 FAIL**): they cap gains during recoveries and leave the worst losses much the same.

### Index reserve example (unapproved)

An earlier proposal split cash into half invested in equal amounts over 12 months and half held as a dip reserve: of the reserve, 10% at −10%, 15% at −15%, 20% at −20%, 25% at −25%, 20% at −35%, 10% at −50%, each level once across VOO and QQQ, with the remainder at a knife-buy signal or month 24. **Do not recommend it:** this exact variant is untested, index dip tiers are **H-011 FAIL**, and waiting with income failed **H-026** and **H-034**. In its monthly-start test (1999–2021) it had a lower median final value than a lump sum and a smaller median deepest decline (−10.9% vs −14.9%). It can exhaust the reserve well before a long decline ends.

### Report card line

When a [stocks-report](../stocks-report/SKILL.md) card or row for an individual stock is at −20% or deeper, print one line under the analyst rows, with the method only (the header already has the dip and credit data):

`Dip-credit cycle · <hybrid 50/25/25 | ladder 25x4> · tranches: <levels/dates> · stop-add <limit or none> · H-031 PASS · proposal only`

If credit data is unavailable, say so on that line. No personal amounts or portfolio percentages on the card. Above −20%, print no such line.

### Other frameworks for an ETF decision

When the user asks for a full ETF buy/wait analysis, show each framework separately with computed numbers. None changes the evidence rules above.

1. **Trend — Stan Weinstein, *Secrets for Profiting in Bull and Bear Markets*:** follow [analyst-weinstein](../analyst-weinstein/SKILL.md).
2. **Trend cross-check — Meb Faber, *The Ivy Portfolio*:** completed month-end adjusted close vs its 10-month average; report above/below and the gap. A mid-month dip is not a signal.
3. **Relative momentum — Gary Antonacci, *Dual Momentum Investing*:** 12-month adjusted returns of VOO vs VXUS; the winner must also beat BIL. Report disagreements with Weinstein.
4. **Valuation — Robert Shiller, *Irrational Exuberance*:** CAPE = price / 10-year average real earnings, with date and percentile, pulled fresh. It concerns long-horizon expected returns, not timing.
5. **Allocation — William Bernstein, *The Four Pillars of Investing*; John Bogle, *The Little Book of Common Sense Investing*:** fixed allocation and rebalancing for money that must be invested.

Faber and Antonacci rules failed to beat immediate monthly DCA on final wealth (**H-034 FAIL**); Faber reduced drawdowns. Report that alongside their readings.

### Limits

The main OOS period, 2022–2026, is one market era. Events cluster in crashes, windows overlap, and the Mag-7 are a universe selected with hindsight. HYG/LQD is a proxy for credit spreads. Medians describe many trades, not the next one. See [backtest](../backtest/SKILL.md) for full limits.

## Done when

- Every configured index, broad ETF and watchlist stock was checked with dated data, or its missing data was recorded.
- Each new dip tier was notified once as information, and repeated runs sent no duplicate.
- Weekly signals follow Part 2, including provisional-week handling and Telegram fallback.
- Every proposed buy cites a current ledger result; no alert or plan placed an order.
- Any user-facing full report shows all checked index and broad-ETF tickers in one table.

## Critic rules (Dec 31, 2026, on the Dec 30 dip alert)

- **A reference-only level does not replace the entry.** Dec 30 eleven rows printed "reference level only ... not the entry" and several WAIT rows (MRVL, URNM, CRCL, AMD) then carried no entry price at all. Every row still names its entry price with its reason, or entry n/d with the reason and when it becomes available; the reference level is extra, never the row's only price.
- **The standing warning test is stated, not only the new-sale test.** Dec 30 tested only the new AVGO sales against today's price and never stated the 6-month tally result for any ticker. Each run states the standing result from the latest tally file (count, total $, average vs price) for the names it covers, or "EDGAR tally not yet pulled" with the correction owed when the report's tally lands.

## Critic rules (Jan 1, 2027, on the Dec 31 dip alert)

- **Dec 31 broke both Dec 31 rules again — they are now a counted delivery gate.** Eleven rows printed "reference level only" with no entry price (GOOG, PLTR, NVDA, COIN, ASML, BRK.B, MRVL, URNM, CRCL, AMD, TSM), and the standing 6-month warning result was never stated (only the new Olivan sale was tested). Before delivery: count reference-only rows and confirm each also carries an entry price or "entry n/d" with reason and when; confirm one standing-warning line (count, total $, average vs price, or "tally not yet pulled — correction owed") is present. A run that cannot pass prints the gap in its header, not a clean NO NOTIFY.
- **Adjusted highs only, matching the report.** Dec 31 this skill's pull used unadjusted prices (`auto_adjust=False`), so its 52-week highs and levels disagreed with the report's adjusted highs on 8 of 9 shared tickers. Pull adjusted; name "adjusted" beside the high column.
- **Revenue falling is not an earnings break.** Dec 31 COIN printed DON'T ADD on "earnings falling (Q3 revenue -35% year on year)" with no source in the run files. DON'T ADD needs calculated PEG above 2 or an earnings (profit) break with figure, date and source file; a revenue fall alone is a WAIT/HOLD note.
- **Define FPE and days wiped in the alert.** FPE = forward P/E (price divided by forecast earnings per share); days wiped = calendar days since the price was last at or above today's price. Print both in plain words above the table.
