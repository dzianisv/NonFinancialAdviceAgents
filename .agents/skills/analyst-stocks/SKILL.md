---
name: analyst-stocks
description: "Governing stock skills registry and decision checklist (Cases A-E). Use first for any individual-stock or equity-market question: is the story broken on an underwater holding (sell or hold), a new buy or entry, the market regime right now, trimming a winner or sizing, tax-loss harvesting or syncing the stock book. Routes to triage.py, analyst-peter-lynch (lynch_metrics.py), analyst-weinstein, analyst-technical, analyst-trader-joe, regime-detection, risk-desk, tax-loss-harvesting, stocks-portfolio, stocks-report (portfolio snapshot with technicals + guarded Lynch valuation) and alert-stocks-uptrend (dip alerts / uptrend / knife / 30-week reclaim / stage state / deployment planning), and hands every buy or sell to financial-advisor's proof gate. Stocks only, never crypto."
compatibility: opencode
---

> **Local configuration:** If `~/.config/analyst-stocks/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `ANALYST_STOCKS_CONFIG` selects another config file; `ANALYST_STOCKS_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Stock Analyst (governing registry + decision checklist)

Entry point for stock questions. It routes; it does not duplicate the specialists. `financial-advisor` ([`../financial-advisor/SKILL.md`](../financial-advisor/SKILL.md)) stays the governing cross-asset proof gate: every buy, sell, trim or sizing call that comes out of a case below is handed to it, with a book citation or a backtest from `backtests/hypotheses.md`, and any sell goes through the seven-item sell / trim gate in this skill (below). This skill owns the stock-specific decision logic and decides which specialist runs and which checklist the case must pass.

## Hard boundary

- **Stocks only.** Never apply these skills to crypto tokens, stablecoins or DeFi — route those to `analyst-crypto`. ETFs and index funds get no single-stock verdicts (route allocation questions to `financial-advisor` / `tradfi-portfolio-manager`).
- **No skill proves a story is broken.** The filed story-break → sell rule tested **FAIL** on return (H-045: OOS 252d n=46, median +7.6pp but mean −10.7pp). A broken-story call is judgment, shown with filed evidence — never a script output.
- **Price never originates a sell.** Drawdown, Stage 4, a 200-day break, RSI, a rating cut or a price target opens research; it never closes it. Weinstein's Stage 4 exit tested PASS at 21 days only and failed in-sample (H-043): stage is a description and timing aid, not a sell signal.
- **Don't sell at a loss just to sit in cash — and don't sit in dead money out of sunk-cost bias.** Separate panic-selling a healthy business on price from holding a broken one only because selling locks in a loss. Compare the holding live, today, against cash, the index and the best Case B candidate (would you buy it today with this money?). A broken story is sold to rotate into a named, stronger candidate that passed Case B; with no better home, compare it against the index rather than defaulting to Hold. Lynch rotates between companies, not into cash (*One Up on Wall Street*, Ch. 16). The loss itself is neither a reason to sell nor to hold.
- **Hold gets no free pass.** Stress-test Hold as hard as Sell on every Case A / D verdict: fresh live numbers, cash flow vs dividend coverage, balance sheet, inventory vs sales, estimate trend, and opportunity cost vs the best Stage 2 candidate or the index. A Hold that survives only because selling realizes a loss is a sunk-cost hold, and the verdict says so.
- A missing input is `MISSING(reason)`. Never invent a price, multiple, growth rate or filing. Every number is fetched this run, dated and sourced. Educational analysis only — recommend, never place an order.

## When to load this skill

| Question | Case |
|---|---|
| "Is the story broken?", "should I sell this loser?", a list of underwater holdings | **Case A** |
| "Is X a buy?", "good entry?", new idea, theme or dip | **Case B** |
| "How is the market right now?", risk-on / risk-off, exposure | **Case C** |
| Trim a big winner, concentration, position size | **Case D** |
| Harvest a loss, wash sale, refresh / sync the stock book | **Case E** |
| Any new quantitative rule or "trade X" | `strategy-discovery-backtest` then `backtest` before sizing |

## Stock skills registry

Only real skills. Homes: `.agents/skills/<name>/` in this repo (<GITHUB_OWNER>/NonFinancialAdviceAgents) or marked **(portable)** = this repo's `skills/<name>/`. If a name is not installed in the runtime, say so and use the nearest installed specialist — never invent a skill.

### Governing, proof

| Skill | Use when |
|---|---|
| [`financial-advisor`](../financial-advisor/SKILL.md) | Any advice. Cross-asset proof gate and hypothesis ledger. The seven-item stock sell / trim gate lives in this skill. |
| `backtest` | Testing a skill or signal; the ledger is `backtests/hypotheses.md`. |
| `skeptic` | Before presenting price levels, filings claims or macro claims. |

### Verified specialists (scripts that fetch real data)

| Skill | What it actually does | Limits |
|---|---|---|
| `analyst-stocks` → `scripts/fundamentals.py` + `scripts/triage.py` | Screens every holding; ranks **attention** (REVIEW_NOW / REVIEW / NO_ACTION) and emits no verdict. Only `THESIS_DETERIORATION` (falling FY / 3y EPS or revenue, negative op margin or FCF) can open a sell question; price checks never can. Growth is fiscal-year first; a 1-quarter jump is a labelled fallback with an M&A note. | yfinance, point-in-time unsafe; attention only |
| `analyst-peter-lynch` → `scripts/lynch_metrics.py` | Six categories, two-minute story, every Ch. 13 number with source + date; PEG / fair value **N/A** for cyclicals, turnarounds and depressed EPS; manual items (segments, P/E history, pension, hidden assets) named. | Heuristic category; manual filing checks remain |
| `analyst-weinstein` → `scripts/stage_check.py` | Stage 1–4, 30-week MA, relative strength. Timing and entry veto only. | Stage-4 exit not a tested sell (H-043) |
| `analyst-technical` → `scripts/ta.py` | Trend / structure / momentum entry read with an invalidation level. | Lens, weak evidence base; never decides a sell |
| [`read-news`](../read-news/SKILL.md) → "Analyst articles" | FT, WSJ and Seeking Alpha articles for given tickers in one `--assets` command; read each article (full text or marked preview), one-line argument per author, filing check, weight by TipRanks track record, ONE weighted BUY / HOLD / SELL verdict naming who tipped it. | Supporting evidence only — never flips a filing-based verdict; free SA accounts lock most articles |
| [`analyst-morningstar`](../analyst-morningstar/SKILL.md) | Morningstar view for a stock or ETF: Economic Moat, star rating, Fair Value Estimate, Price/Fair Value, Uncertainty, valuation verdict (Undervalued / Fairly valued / Overvalued), OUTDATED flag; ETF Medalist rating. Access ladder: public morningstar.com pages, brokerage research portals, public Morningstar articles. | Supporting evidence only — never decides a sell; free routes are public Morningstar articles, Yahoo report headlines and company-report headlines; quote-page numbers are unreliable; Quant-only stocks = "no analyst rating" |
| `alert-stocks-uptrend` | Dip alerts (information only) and tranche plans citing their backtest results. | Entry only |
| `analyst-trader-joe` **(portable)** | Liquidity-regime tells, bottleneck / picks-and-shovels theme mapping, retail research template, selloff-driver falsification. | **UNTESTED** (H-094…H-103): questions and watchlists only — never timing, sizing or sells |
| `regime-detection` → `regime_monitor.py` | SPY vs 200-day, VIX term structure, HYG/LQD credit proxy, 10y-3m curve → RISK_ON / NEUTRAL / RISK_OFF and an exposure dial. | Breadth often UNAVAILABLE; persistence rule 3–5 sessions |
| `risk-desk` → `scripts/risk-desk.ts` | Concentration, cluster, give-back and winner-rollover rules over the book. | **Sizing only** — its trend-break rule is a price rule |
| `tax-loss-harvesting` | Loss harvest, partner ETF, wash-sale rules. | Its own decision with its own proof |
| `stocks-portfolio` | Refresh / sync brokerage positions into the book. | Read-only data |
| `stocks-report` | Full holdings / watchlist snapshot in ONE consolidated table: per-ticker Weinstein stage (via `analyst-weinstein`), technicals, smart-money filings, and guarded Lynch valuation (`scripts/fetch_lynch_inputs.py` → `scripts/lynch_numbers.py`, with `lynch_guard.py`: forward-estimate Lynch PEG / fair price, dividend-adjusted fair for slow growers, PEG N/A for cyclicals / depressed EPS). Also the one-pager stock card. Use it in Case A / B / D to get every held name's live technicals and guarded Lynch numbers side by side before deep dives. | Report format; its TRIM / SELL rows are leads for Case A / D, never a verdict; same PEG guard |
| `alert-stocks-uptrend` → `scripts/check_uptrend.py --tickers <T...> --state <run-local.json>` | Uptrend / stage / momentum state per ticker on the latest completed weekly close: KNIFE / KNIFE-BUY / SIGNAL (30-week MA reclaim outside a knife) / QUIET, simplified stage (`action=`), and the five-input Weinstein state (`vs_ma`, `slope10`, volume signature, Mansfield RS vs SPY, base weeks, market stage). Built for VOO / QQQ (+ VXUS / VTV / SCHD knife check); run on single stocks as a **descriptive** stage / momentum read only — its backtests are index-level. | Price / trend state: timing, entry veto and watch context. Never a sell reason (price never originates a sell); simplified `stage-2` is not a full Weinstein buy |

### Do NOT use for a broken-story sell

| Skill / signal | Why not |
|---|---|
| [`risk-desk` CSV check](../risk-desk/SKILL.md#written-triggers-and-csv-discipline-check) | Regex over trigger levels written in a CSV; tests nothing about the business |
| Raw Weinstein Stage 4 / 200-day break / drawdown bands | Price rules; would sell bottoms (H-043; triage classes them PRICE) |
| `alert-stocks-uptrend` KNIFE / stage-4 state, `stocks-report` TRIM rows | Price / trend or report leads; open research, never the verdict |
| `risk-desk` trend-break (R1) on a loser | A sizing alarm, not thesis evidence |
| `stocks-advisor-fast`, `multi-lens-quorum`, `macro-panel`, `stock-chair`, `stock-research-desk` | Prose panels — LLM judgment without their own data; may feed questions, never the verdict |
| `analyst-macro` | Crypto macro lens, not an equity regime read |
| Analyst rating cuts, price targets, options walls | Leads to research (sell / trim gate below: triggers are not advice) |

## Case A — Underwater holding / broken-story audit

**Mandatory:** when analyzing several tickers, or any ticker's filings, articles or transcripts, follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions): one worker per ticker, and the main agent only merges the short results.

1. **Triage the book.** `python3 .agents/skills/analyst-stocks/scripts/fundamentals.py <T.json>` per name, then `python3 .agents/skills/analyst-stocks/scripts/triage.py <fundamentals-dir> --positions <positions.csv>`. Work REVIEW_NOW names first. A name with no THESIS finding and only PRICE findings is **WATCH + alert**, not a sell.
1a. **Snapshot.** `stocks-report` over all held / underwater names: one table with live technicals (stage, trend) and guarded Lynch valuation per name. Use it to line the names up; its TRIM rows are leads.
1b. **Uptrend / stage state.** `alert-stocks-uptrend` `check_uptrend.py --tickers <underwater tickers> --state <run-local state file>` (point `--state` at a scratch file so an analysis run never consumes the daily alert's state): KNIFE / reclaim / QUIET, simplified stage and five-input state per name. Context for timing and "what would change" only — a KNIFE or Stage 4 reading never decides a sell.
2. **Numbers.** `python3 scripts/lynch_metrics.py T` in `analyst-peter-lynch`: category (re-classify — a stalled fast grower may now be a stalwart or turnaround), FY and multi-year EPS / revenue, inventories vs sales, net cash, debt type, FCF, dividend payout, insiders, buybacks. PEG N/A is expected for turnarounds and cyclicals; use the category's own test.
3. **Filed evidence.** Read the latest 10-Q / 10-K / 8-K earnings release: the specific metric that broke the original thesis, dated, before and after. A consensus miss or guide headline is a lead, not evidence.
4. **Seven-item sell / trim gate** (below): thesis, filed break, turnaround case, valuation vs history and what's priced in, book rule, backtest-or-UNTESTED (H-045), size and tax. Missing items → **RESEARCH NEEDED**, no exit ticket.
5. **Rotation check.** If the story is broken, name the stronger candidate (passed Case B, including its `alert-stocks-uptrend` / `analyst-weinstein` stage — not Stage 4) the proceeds go to, and compare the two on the same metrics. No stronger candidate → compare against the index and cash live before settling on **HOLD / WATCH**; do not default to Hold on the loss alone. Tax lots and wash-sale → Case E.
5a. **Hold stress test (whenever the draft says HOLD).** Re-price today; check cash flow vs dividend, balance sheet (cash, debt, maturities), inventory vs sales, estimate revisions, and opportunity cost vs the best Stage 2 name and the index. State the strongest case against holding. If Hold fails these, the verdict is SELL → ROTATE (or RESEARCH NEEDED if the sell file is incomplete), not Hold.
5b. **Analyst recap.** `read-news` "Analyst articles" (FT/WSJ/Seeking Alpha) per name: one weighted SA verdict (BUY / HOLD / SELL, or TOO THIN) first, then what tipped it; a recap that disagrees with the filings is a question to answer, not a verdict. Also `analyst-morningstar` per name: moat, star rating, fair value and valuation verdict, with OUTDATED / locked flags; a Morningstar view that disagrees with the filings is listed as a disagreement, not averaged, and never decides the sell.
6. Optional: `analyst-trader-joe` driver falsification ("what would make this selloff reverse?") as research questions only.
7. **Year-end losses.** If the loss may be harvested, hand tax lots and wash-sale checks to Case E; a harvest is its own decision and never a broken-story call.

## Case B — New buy / entry

For several tickers, follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions). Put any extra checks from this case into each worker's brief.

1. `analyst-peter-lynch`: category, two-minute story, metrics, perfect-stock and avoid lists; PEG only where valid.
2. Timing: `analyst-weinstein` `stage_check.py` (never buy Stage 4) and / or `analyst-technical` `ta.py` — timing only. Add `alert-stocks-uptrend` `check_uptrend.py` for the candidate's knife / 30-week reclaim / QUIET state and five-input momentum; a KNIFE state means the dip is still falling (entry veto / watch), a SIGNAL reclaim is a watch, not a buy.
2a. `stocks-report` guarded Lynch numbers (`fetch_lynch_inputs.py` → `lynch_numbers.py`) as the forward-estimate valuation cross-check next to `lynch_metrics.py`; PEG N/A where the guard says so.
3. Dip or tranche plan: [alert-stocks-uptrend](../alert-stocks-uptrend/SKILL.md) Parts 1 and 3 (tested cells only; deep starter limits are banned, H-050).
4. Theme leads: `analyst-trader-joe` for bottlenecks and watchlists (UNTESTED; never sizing).
5. Hand the call to `financial-advisor`'s proof gate.

## Case C — Market regime

1. `python3 .agents/skills/regime-detection/regime_monitor.py [--json]` — print every input with its date; breadth `[UNAVAILABLE]` is stated, not guessed.
1a. `alert-stocks-uptrend` `check_uptrend.py --tickers VOO QQQ --state <run-local.json>` plus `--tickers VXUS VTV SCHD` for the knife check: index knife / knife-buy / reclaim state, `mkt_spy_stage` and breadth proxy, on the latest completed weekly close. Trend context next to the regime read; never a single-name sell.
2. Credit context: H-004 credit widening is INCONCLUSIVE (era-conditional) — a moderate tilt for megacap dips only; the DXY gate failed (H-015).
3. Optional colour: `analyst-trader-joe` liquidity tells, labelled UNTESTED. No market-timing sells of single names — regime sets exposure, not story verdicts.

## Case D — Trimming winners / sizing / concentration

For several tickers, follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions). Put any extra checks from this case into each worker's brief.

1. `bun .agents/skills/risk-desk/scripts/risk-desk.ts` for concentration, cluster and give-back rules. Output is labelled **TRIM (SIZING)** with the weight number — never presented as a thesis call, and never applied to an underwater name as a sell reason.
2. Lynch's valuation exception (P/E far beyond growth for a stalwart / fast grower) goes through Case A step 4. Trim ladders and fixed trim zones tested FAIL (sell-rules, H-050): a decided exit sells now.

## Case E — Tax-loss harvesting / portfolio sync

For due diligence on losing positions, follow [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions).

1. `tax-loss-harvesting`: start with its step-by-step workflow, which reviews every losing position through the hold-or-sell protocol in [stocks-report](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions) (confidence scores and separate due diligence under 75%), then handles loss character, offsets, wash-sale window and partner security. Harvesting is its own decision — it never makes a broken-story call. Use the Case A snapshot (`stocks-report`) and `alert-stocks-uptrend` state to describe each replacement candidate, not to justify the sale.
2. `stocks-portfolio`: refresh positions; holdings and cost basis stay in the private book, never in a public file.

## Operating rules

1. Live data first; date and source every figure.
2. Route, then checklist; don't skip the case checklist because a specialist already voted.
3. Technicals may time an entry or an already-decided exit; they never decide whether to sell.
4. Every external figure carries its primary-source link inline; computed numbers show inputs.
5. Run `skeptic` before presenting price levels, filing claims or macro claims.
6. **Context travels with the signal.** Every printed verdict, stage or dip line carries its governing context in the same output: a Weinstein stage or stage-2 entry prints SPY's stage first (a buy setup only when the market and the stock's group are also Stage 2 — `analyst-weinstein` Operating Rule 14); a dip tier (−20% / −30% / −40%) prints the H-105 news-stop state (ON / OFF, driver + next deciding filing date; tiers are void while ON); a SELL / TRIM or "story broken" line prints the seven-item gate status (complete, or RESEARCH NEEDED with the missing items named). A bare stage, tier or story-break line is a reporting defect, not a verdict.

## Sell / trim gate — research first, verdict second

No sell or trim advice — especially selling at a loss — goes out without a dated research file, linked or attached, covering all seven items:

1. **Original thesis.** Why the position exists, its Lynch category at purchase, and what had to stay true. If never written down, say so and rebuild it from the filings at purchase.
2. **Filed evidence of the break, dated.** The metrics that break item 1, from 10-Q / 10-K / 8-K / earnings release, each dated, before and after. A consensus miss or guide headline is a lead, not evidence.
3. **Turnaround case.** Strongest honest case for holding: Lynch category now, management's record, restructuring under way, balance sheet (cash flow, liquidity, debt maturities).
4. **Valuation now vs history, and what's priced in.** Current multiples vs the company's own history and peers, at today's price.
5. **Book rule.** Title, author, and the sell criterion for this category (Lynch, *One Up On Wall Street*), checked against the reference file and kept separate from the backtest.
6. **Backtest, or an explicit "untested" label.** The story-break sell tested FAIL on return (H-045: tail insurance real, no return edge), so the sell is judgment. Execution tests (sell-rules `24cbcc33`: a decided exit sells now) govern *how*, not *whether*.
7. **Position size and tax.** Size, holding period, gain/loss character, offsets, wash-sale constraint. The loss is neither a reason to sell nor to hold.

**Both directions.** Apply the same file before a Hold on a stressed name: item 3 (turnaround) and item 4 (priced in) must be real, not assumed.

**Triggers are not advice.** A guide headline, an earnings-miss headline, a price drop, or the owner thinking aloud about exits opens the research file; none supplies the verdict. Until all seven items are on file the verdict is **RESEARCH NEEDED**, with the missing items named — no exit ticket, limit, trim zone, watch-sell or "closest call".

## "Convince me" — one self-contained case (deep dives and pushback only)

If the owner pushes back on a ticker already analyzed, send the question to that ticker's existing worker: [Execution: one isolated worker per ticker](../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions).

Trigger: "convince me", "why buy", "why now", "you didn't convince me", or pushback on a standing recommendation. Not for every quick reply. Deliver ONE case in one place:

1. **Price table, dated now.** Trigger price + date, recent low + date, current price, % off the trailing high, % above the low. Every multiple recomputed at the current price.
2. **Why now — at most three reasons,** each labelled [book — title + author], [our test — exact cell, n, OOS], [filing fact — dated] or [judgment].
3. **The strongest case against — at most three honest reasons,** naming what waiting buys (the specific print or filing and its date) and what it costs (test numbers only if that exact delay was tested, else "untested").
4. **What changed since the plan was made,** dated. A flip with no new evidence is banned: pushback is not evidence.
5. **One decision, and the one thing that changes it.**

Standing rule: never repeat a ticket without re-pricing it in the same session.

## `analyst-trader-joe` — use and bans

UNTESTED (H-094…H-103): liquidity tells, bottleneck / margin mapping, driver falsification. **Use for** regime context before a big allocation, mapping a new theme, challenging a held thesis (flags become dated checks), and generating leads. **Never for** entry timing (H-004 credit widening is INCONCLUSIVE, era-conditional; H-015 DXY gate FAIL), sizing, sell decisions (it can open the sell file, never fill it), or advice on its own — a name it likes is watch-only until Lynch plus a tested trigger say otherwise. State disagreements; don't average them.

## Output

The schema below is the working record for a deep dive or a written report. In chat, lead with the decision: action + dollar impact + one-line why, a few short bullets; a table only when choosing among options; expand only when asked. Each number keeps its source link inline.

## Output schema

1. **Case** — A | B | C | D | E
2. **Skills loaded** — names actually invoked, with script outputs pasted
3. **Live evidence** — dated figures, or `MISSING(reason)`
4. **Checklist** — each step pass / fail / MISSING
5. **Verdict** — HOLD | WATCH | RESEARCH NEEDED | SELL → ROTATE into <named stock> | BUY / WAIT | TRIM (SIZING) | HARVEST — each with its financial-advisor proof
6. **What would change the verdict** — one filed metric

## Example

**Underwater consumer brand.** "Down 50%, sell?" → Case A. Triage: THESIS fires on 3y EPS CAGR −13% (annual basis). Lynch: re-classified TURNAROUND?/DECLINING, PEG N/A, net debt small, FCF yield ~4.5%, dividend payout ~79%. Filings: is the decline inventory clean-up and channel reset (fixable) or lost share to competitors (broken)? Seven-item gate incomplete → **RESEARCH NEEDED**; if broken and no stronger candidate exists → **HOLD / WATCH**, not cash.

## Before finishing

- No crypto skill or token applied as a stock, and no stock lens applied to crypto.
- No sell from price, stage, rating or options levels alone; any sell names its stronger replacement.
- A Hold was stress-tested as hard as a Sell, on today's numbers, against the index and the best Stage 2 alternative.
- Every number live, dated and sourced, or MISSING.
- Matched-period & same-filing audit: YoY inventory vs YoY sales (never sequential vs YoY), forward declared dividend checked against 8-K/IR alongside trailing cash paid, debt/margin spikes verified in the 10-Q note, and next earnings date + reaffirmed full-year guidance included.
- Handoff spreadsheets audited before delivery: zero blank formula cells on active lot rows, `Limit` vs `Close` dollar amounts separated explicitly (no silent rounding gaps), and a primary source URL on every equity row.
- No owner name, account, sheet URL, share count or cost basis in a shared output.

## Screening scripts

- `python3 .agents/skills/analyst-stocks/scripts/fundamentals.py <ticker.json>` takes a JSON input such as `{"symbol": "AVGO", "period": "1y"}`. Its yfinance data is current, not point-in-time; never use it for a historical backtest.
- `python3 .agents/skills/analyst-stocks/scripts/triage.py .cache/analyst-stocks/fundamentals --positions <positions.csv>` ranks attention as REVIEW_NOW, REVIEW, or NO_ACTION. **No script may emit a verdict.**
- Workflows that request the optional multi-seat panel use [references/panel-workflow.md](references/panel-workflow.md). Its output remains subject to this skill and the financial-advisor proof gate.
