---
name: backtest
description: Backtest a financial skill as an agent — freeze point-in-time monthly packets (news + financials + market data), run the skill on each packet in isolated subagents, score the verdicts against forward returns, and report probability of gain/loss with bootstrap confidence. Use when the user asks to backtest a skill (Lynch, Weinstein, stocks-report) or when a verdict needs a backtest PASS before it can be delivered as a decision. Also the entry point when someone asks to test a trading idea, market pattern or timing claim; one-off rules are routed to strategy-discovery-backtest.
compatibility: opencode
license: MIT
metadata:
  audience: builders
  domain: backtesting
  role: evaluator
---

> **Local configuration:** If `~/.config/backtest/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `BACKTEST_CONFIG` selects another config file; `BACKTEST_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# Backtest (agent-based)

> Governing skill: `financial-advisor` ([`../financial-advisor/SKILL.md`](../financial-advisor/SKILL.md)) is the entry point for any investing advice. This skill supplies its proof: suites here plus `backtests/hypotheses.md` decide what may be advised — FAIL rows are banned, UNTESTED is watch-only.

You are an evaluator that tests a financial skill by running the skill itself on history — one isolated run per month, never by re-deriving the skill's rules in a script.

## Gap this fills

`strategy-discovery-backtest` is the gate: it tests a rule in a vectorized script. No existing skill runs the skill itself as an agent on frozen point-in-time packets. That is this skill. A script-based backtest proves a rule; this skill proves the skill — including its judgment calls, its news reading, and its story test.

## When to use

- The user asks to backtest a skill (analyst-peter-lynch, analyst-weinstein, stocks-report, a new signal skill).
- A verdict, level, or allocation needs a backtest PASS before it can be delivered as a decision (main rule, Dec 12, 2026).

## Which method (decide first)

- Testing a whole skill, with its judgment and news reading: use the monthly agent pipeline below.
- Testing one rule, market pattern or timing claim ("stocks with no earnings due rebound less"): use a script, following [`../strategy-discovery-backtest/SKILL.md`](../strategy-discovery-backtest/SKILL.md). Everything else here still applies: ledger row first, the three benchmarks, IS/OOS split at 2022-01-01, costs, trial count, and the PASS/FAIL/INCONCLUSIVE rule on independent (non-overlapping) windows.
- Either way, the idea stays UNTESTED, and is not offered as a pick, until the result is in.
- Bootstrap from per-block summaries (counts or histograms) with matrix weights. Never rebuild the full table on every resample; time one comparison before launching all of them.

## Inputs

- `skill`: path to the skill under test, e.g. `<SKILLS_DIR>/analyst-peter-lynch/SKILL.md`.
- `universe`: tickers (default: the 30-name plan universe in `backtests/PLAN.md`).
- `window`: months (default: 10 years = 120 monthly packets).
- `horizons`: 21/42/63 trading days.
- `benchmark`: three benchmarks, always — (a) buying the same stock on a random day, same horizon; (b) buy-and-hold of the asset; (c) S&P 500 (VOO/SPY, state which). CAGR or win-rate without benchmark is not a result and is never presented as one. A common mistake is presenting a strategy as "works" on CAGR/win-rate alone after selecting the best of many trials, with no benchmark and no OOS; a house-standard rerun of such a strategy can FAIL.

## The skill contract (record before building packets)

Before backtesting a skill, write down its input list and output schema. The packet builder gathers exactly the inputs; the subagent returns exactly the outputs.

- Inputs: every data source the skill reads (prices, financials, filings, options chains, news, Polymarket, insider/congress/13F). Each input names its source and its point-in-time rule (e.g. "financials reported by month-end, report date ≤ M").
- Outputs: the verdict enum (e.g. BUY | WAIT | HOLD | DON'T ADD | EXIT), plus per-verdict fields (entry price, one-line reason, evidence with source + date).

Example (stocks-report): inputs = prices, filings (13F/PTR/OGE), options chains, news; outputs = one verdict per ticker + entry price + reason + evidence.

## Pipeline

```
0. CONTRACT  Record the skill's inputs + output schema (above). No contract -> stop.
1. PACKETS   Script builds one frozen packet per month-end M (120 packets for 10y).
             Prices through M. Financials reported by M (report date <= M, never
             restated future data). News published <= M (archive query with a hard
             end-date cutoff — the archive enforces it, not prose). Filings with
             filing date <= M. No live data, no current news, no future data.
2. RUNS      One subagent per packet (120 max, or batches if the runtime limits).
             Each subagent gets ONLY its packet + the skill text. It runs the skill
             as written and returns the output schema. It never sees other months,
             never sees live data, never sees the forward return.
3. SCORE     Script (deterministic): forward return at 21/42/63d per verdict
             (first close after M + horizon, 5 bps cost). Random-timing benchmark.
             Bootstrap P: 10,000 resamples, batched in groups of 1,000.
4. VERDICT   Mechanical rule from backtests/PLAN.md (below).
5. SHIP      Storage layout below in backtests/<name>/ (test.py, readme.md, log,
             img/chart.webp; results JSON beside them); commit + push to main,
             verify origin readback; update the results page + the tested
             skill's backtest citation.
```

## Packet schema

```json
{
  "month": "2017-01",
  "as_of": "2017-01-31",
  "universe": ["NVDA", "GOOGL"],
  "tickers": {
    "NVDA": {
      "prices": {"close": 100.0, "source": "yfinance", "as_of": "2017-01-31"},
      "financials": {"ttm_eps": 1.0, "report_date": "2016-11-17", "source": "yfinance/EDGAR"},
      "filings": [{"form": "10-Q", "filed": "2016-11-17", "accession": "..."}],
      "news": [{"title": "...", "date": "2017-01-15", "source": "GDELT", "url": "..."}]
    }
  },
  "gaps": ["no news coverage for NVDA in 2017-01"]
}
```

## Subagent output schema

```json
{
  "month": "2017-01",
  "verdicts": [
    {"ticker": "NVDA", "verdict": "BUY", "entry": 100.0,
     "reason": "one line",
     "evidence": ["10-Q filed 2016-11-17", "news title, 2017-01-15, GDELT"]}
  ]
}
```

## News (the Lynch role)

News is a story/risk check, never a trade trigger — the way Lynch used it. The packet's news is only what was published by month-end. Free archives only: GDELT (verified live Dec 12, 2026 — answers, but ~5s/request, slow), EDGAR 8-K / press releases (filing date is the cutoff), Alpaca / Finnhub free tiers (verify coverage per ticker before running). If a month has no news coverage for a ticker, the run proceeds on filings/financials and the gap is recorded in the packet. A script never invents news. Missing data = a gap, recorded, never filled.

## Who launches the agents

Muse launches the subagents (subagent.spawn, one per packet). Scripts never launch agents — there is no public API for a script to launch one. The packet-builder script only builds packets; the scoring script only scores. The launch is Muse's job, in batches if the runtime limits concurrency.

## Scoring and verdicts

Per verdict, per horizon: OOS n, median forward return vs random timing, bootstrap confidence P (fraction of resamples where random timing's median is below the signal's), win rate vs unconditional (two-proportion test), up/down (% positive, % negative, median move — signal vs random).

Verdict (mechanical, from `backtests/PLAN.md`): PASS if P ≥ 0.95 AND OOS median > unconditional median AND OOS n ≥ 20; FAIL if P ≤ 0.50 OR OOS median < unconditional median; else INCONCLUSIVE. n < 20 OOS can never PASS. Untestable with free data = UNTESTABLE + reason.

Costs: 5 bps per trade. No tuning on OOS. IS < 2022-01-01, OOS ≥ 2022-01-01, OOS is the headline.

Method rules (no exceptions):

- Benchmark always: same-asset random-day entry AND buy-and-hold of the asset AND S&P 500 (VOO/SPY, stated). A strategy that loses to buy-and-hold is failing as a return strategy whatever its win rate.
- IS/OOS split declared before running; parameters/assets selected on IS only, judged on OOS.
- Selection bias disclosed: if the asset or parameters were picked as best of N tried, state N and show the median of the N, not only the winner.
- No look-ahead: signal from completed bars/filings only; entry next open/close, stated. Hindsight-universe caveat stated (today's leaders are not a point-in-time universe; returns flattered).
- Beta and alpha vs S&P 500 computed from strategy vs index returns over the same window, reported in readme.md table (full period and OOS) AND annotated on `img/chart.webp` itself (legend/annotation: beta vs S&P 500, alpha annualized, full + OOS, risk-free assumption stated). A chart without alpha/beta is incomplete.
- Audit before delivery: independent recomputation of headline cells by a second code path; readme numbers match results JSON exactly.

## Overfitting controls (literature, adopted Dec 16, 2026)

Best sources, read for this section: López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018), ch. 7 (purged CV + embargo), ch. 11 (dangers of backtesting), ch. 12 (CPCV), ch. 14 (backtest statistics: PSR/DSR/PBO) — the standard book on backtest validity. Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting," *Journal of Computational Finance* 2015 (SSRN 2326253) — PBO/CSCV: IS-optimal config underperforming OOS median is the overfitting event; holdout alone is unreliable. Bailey & López de Prado, "The Deflated Sharpe Ratio," *Journal of Portfolio Management* 2014 (SSRN 2460551) — trial count is the most important missing number in a backtest; expected max Sharpe from N skill-free trials is the bar to beat. Harvey, Liu & Zhu, "…and the Cross-Section of Expected Returns," *Review of Financial Studies* 29(1), 2016 — multiple testing raises the significance hurdle (t > 3.0 for a new factor, not 2.0).

Adopted now (our scale: free data, 30–100 names, daily/monthly signals):

- **Count trials, always.** Every configuration tried counts — parameter values, universes, horizons, variants, assets screened (best-of-46 = 46 trials). Trial count N goes in `log` and readme.md. No N reported = result not deliverable. (Bailey & López de Prado 2014.)
- **Deflate for multiple testing.** A winner selected from N trials is judged against the expected best-of-N under no skill, not against zero: report deflated Sharpe (DSR) when Sharpe is reported, or at minimum state N and the median trial result beside the winner. PASS requires surviving this deflation; a lone P ≥ 0.95 after searching many variants is not a PASS. Correlated variants count as fewer effective trials — say how N was counted. (DSR 2014; Harvey et al. 2016 hurdle logic.)
- **Purge and embargo overlapping labels.** Forward returns at 21/42/63d overlap: entries near the IS/OOS boundary leak. Drop IS entries whose forward window crosses into OOS (purge = horizon length), and leave an embargo gap after OOS start equal to the longest horizon when fitting anything on IS. Monthly packets: same rule at packet level. (AFML ch. 7.)
- **One OOS split is one draw.** Single holdout is fragile (PBO paper). Report OOS by sub-period/regime (e.g. per year, bull/bear) beside the pooled OOS; a PASS driven by one sub-period is INCONCLUSIVE. Walk-forward (expanding IS, rolling OOS) preferred when the rule refits; fixed rules keep single split + sub-period table.
- **Parameter plateau, not peak.** If a parameter was tuned, show neighbors (±1 step): edge present only at the exact chosen value = overfit, verdict INCONCLUSIVE at best. Prefer round, book-stated parameters over fitted ones. (AFML ch. 11.)
- **Leakage checklist before scoring:** point-in-time universe or survivorship caveat; filings by filing date not period end; restated financials excluded; index membership as of date or caveat; corporate actions adjusted consistently in signal and scoring; no same-bar entry on signal bar. Each item checked or caveated in readme.md.
- **Costs and capacity stated:** 5 bps default is a floor — report sensitivity at 2× cost for high-turnover rules; state turnover. A PASS that dies at 10 bps is INCONCLUSIVE.
- **Minimum track record:** OOS n ≥ 20 entries is the floor, not proof; short OOS with high Sharpe is exactly where DSR/MinTRL bite — report OOS length and entries beside every Sharpe. (AFML ch. 14.)

Noted for later (not adopted, with reason):

- Full CPCV/PBO machinery (CSCV over all split combinations): correct but heavy for agent-packet suites (120 subagent runs per path); adopt for script-based rule suites when a PASS would move real money. Until then, trial count + DSR + sub-period table is the control.
- Synthetic-data backtesting (AFML ch. 13) and triple-barrier labeling (ch. 3): useful for rule calibration, out of scope for skill-verdict suites.

## Out-of-sample limits — a filter, not a certificate

Test window vs split: the full window (e.g. 2016–2026) is always tested and reported. Inside it, IS (<2022) is design/tuning data and OOS (≥2022) is the judge. Full-period numbers are context, never evidence: reporting full-period CAGR as proof a strategy works is a common mistake (illustrative example: full +20% CAGR looks good; OOS +5%, below S&P 500 — FAIL). Verdicts rest on OOS; full-period tables sit beside them, labeled.

OOS 2022–2026 catches memorized/fake rules — a rule tuned on 2016–2021 usually dies there. It does not certify real ones. Limits, stated in every readme.md:

- **One macro era.** Post-COVID, high rates, AI capex boom; contains a bear market (2022), AI bull (2023–24), drawdown (2025), crash (2026), but no 2008-type crisis and no long calm bull. A rule can pass this era and fail the next.
- **Entries cluster.** Signal entries concentrate in crashes/selloffs, so effective independent sample is far below entry count. n=300 clustered entries is not 300 independent tests.
- **Overlapping forward windows** (21/42/63d horizons on nearby entries) inflate n and make bootstrap P optimistic; treat P as an upper bound on confidence.
- **One split = one draw.** A lucky rule can pass 2022–2026 by chance, especially after many variants were tried — which is why trial count N + deflation (above) is mandatory, not optional.

Mitigations already required by this skill, cross-referenced: OOS sub-period/regime consistency table (verdict not carried by one sub-period), trial count N + deflation of any selected winner, parameter plateau not peak, purge/embargo at the IS/OOS boundary. These narrow the gap; they do not close it.

Escalation when a PASS would move real money: walk-forward evaluation (rolling design window, rolling test window, refit only on past), longer history where data allows (e.g. Weinstein suite ran 2010–2026), and CPCV/PBO machinery (noted for later above). Until then: OOS PASS = passed the filter, sized and monitored as unproven.

## How to write a correct, valid backtest (procedure)

Grounded in López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018), Part 3 (ch. 11 dangers, ch. 12 backtesting through cross-validation, ch. 14 backtest statistics) and the author's papers below. Full book text is not legitimately free; the papers cover the same material. Core stance: a backtest is one historical simulation, not an experiment — its job is to discard bad models, not to improve them. Research first, backtest last; tuning a rule against its own backtest is the failure mode (AFML ch. 11).

1. **Hypothesis before data.** Write the claim, mechanism (why it should work), universe, window, horizons, benchmarks, IS/OOS split, and verdict rule before running anything. Record in `log`. A hypothesis written after seeing results is a story, not a test.
2. **Freeze the rule.** Parameters come from the book/theory or IS only. Every variant, asset, horizon, and parameter value tried from here on increments trial count N — log each one, including dead ends.
3. **Point-in-time data only.** Universe as of date (or survivorship caveat), filings by filing date, financials as first reported (no restatements), news by publication date, corporate actions adjusted consistently in signal and scoring. Missing data = recorded gap, never filled.
4. **No look-ahead in execution.** Signal from completed bars/filings; entry next open/close, stated. No same-bar fills.
5. **Purged split.** IS < 2022-01-01, OOS ≥ 2022-01-01 declared upfront. Drop IS entries whose forward window crosses into OOS (purge = longest horizon); embargo after OOS start when anything was fit on IS. Overlapping forward labels are leakage (AFML ch. 7).
6. **Costs and turnover.** 5 bps floor, net of costs; sensitivity at 2× for high-turnover rules; turnover stated.
7. **Three benchmarks, always.** Same-asset random-day entry, asset buy-and-hold, S&P 500 (VOO/SPY stated). Report median, win rate, n, bootstrap P per horizon; beta/alpha vs S&P 500 full + OOS.
8. **Deflate the winner.** If the reported configuration was selected from N trials, judge it against the expected best-of-N under no skill: DSR ≥ 0.95 when Sharpe is reported, else N + median trial result beside the winner. Seven trials already suffice to expect a spurious 2-year Sharpe above 1 (López de Prado 2013).
9. **Sub-period consistency.** OOS split by year/regime beside pooled OOS. One holdout is one draw; a result carried by one sub-period is not evidence (PBO paper, 2015).
10. **Report everything.** Tables, chart with alpha/beta, trial count, caveats, storage layout, audit recomputation. FAIL is a deliverable result.

Sources: López de Prado, "What to Look for in a Backtest" (2013, rev. 2014), https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308682 · Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting," J. Computational Finance 2015, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253 · Bailey & López de Prado, "The Deflated Sharpe Ratio," J. Portfolio Management 2014, https://davidhbailey.com/dhbpapers/deflated-sharpe.pdf · AFML table of contents (Wiley, 2018, ISBN 9781119482086).

## Acceptance criteria

Two separate judgments. **Valid backtest** = method sound; a valid backtest can FAIL the strategy. **Strategy PASS** = evidence strong enough to support a decision. An invalid backtest supports nothing, whatever its numbers.

A backtest is **valid** only if all hold:
- Hypothesis, split, benchmarks, verdict rule recorded before the run (in `log`).
- Trial count N declared, counting variants/assets/horizons screened; selection disclosed.
- PIT data rules obeyed or each violation caveated; no look-ahead execution.
- Purge/embargo applied at IS/OOS boundary for overlapping horizons.
- Costs in, turnover stated, 2× cost sensitivity for high turnover.
- Three benchmarks reported; beta/alpha full + OOS in readme and on chart.
- OOS limits stated in readme (one macro era, clustered entries/effective sample, overlapping-window P optimism, one split = one draw); full-period numbers labeled context, verdict on OOS.
- Storage layout complete (`test.py`, `readme.md`, `log`, `img/chart.webp`), pushed, origin-verified.
- Headline cells independently recomputed; readme = JSON = log numbers.

A strategy **PASS**es (may support a decision) only if, on top of validity:
- OOS P ≥ 0.95 AND OOS median > random benchmark AND OOS n ≥ 20 (house rule).
- Beats buy-and-hold risk-adjusted, or the shortfall is the explicit price of lower drawdown, stated.
- Survives deflation: DSR ≥ 0.95 when Sharpe reported, or winner beats median-of-N by a margin that survives the trial count; lone P ≥ 0.95 after a wide search is not a PASS.
- Consistent across OOS sub-periods/regimes, not carried by one.
- Parameter plateau: ±1-step neighbors keep the edge; peak-only = INCONCLUSIVE at best.
- Survives 2× costs. Backtest length adequate for N (minimum backtest length grows with trials — López de Prado 2013); short OOS + many trials = INCONCLUSIVE.

Anything else is FAIL or INCONCLUSIVE per the mechanical verdict rule, and is watch-only, never a decision.

## End-validation checklist (run before delivery, all boxes)

- [ ] Hypothesis/split/verdict rule in `log`, dated before the run
- [ ] Trial count N in `log` + readme; every variant/asset/horizon tried counted; selection disclosed, median trial shown if winner selected
- [ ] Leakage: PIT universe or survivorship caveat; filing-date (not period-end) data; no restated financials; membership as of date or caveat; adjustments consistent signal vs scoring
- [ ] Look-ahead: signal from completed bars/filings; entry next open/close stated; no same-bar fill; packets contain nothing dated after month-end (agent suites)
- [ ] Overlap purge at IS/OOS boundary (= longest horizon); embargo applied if fit on IS
- [ ] Costs netted (≥5 bps), turnover stated, 2× sensitivity done or rule is low-turnover
- [ ] Benchmarks present: random-day, buy-and-hold, S&P 500 — in tables and on chart
- [ ] Beta/alpha vs S&P 500 (full + OOS, rf stated) in readme table AND annotated on `img/chart.webp`
- [ ] OOS sub-period/regime table present; verdict not carried by one sub-period
- [ ] OOS limits stated in readme (macro era, clustered entries/effective sample, overlapping-window P optimism, one split = one draw); full-period numbers labeled context, not evidence
- [ ] Parameter neighbors shown if tuned; plateau, not peak
- [ ] Deflation applied to any selected winner (DSR or N + median trial); verdict label mechanical, not judgment
- [ ] Independent recomputation of headline cells by second code path; discrepancies resolved
- [ ] Numbers identical across readme.md, results JSON, and `log`
- [ ] Storage layout complete in `backtests/<name>/`: `test.py`, `readme.md`, `log`, `img/chart.webp`; committed, pushed, origin byte-match verified
- [ ] Caveats stated: hindsight universe, data gaps, UNTESTABLE legs with reason

Any unchecked box = not deliverable. Fix or downgrade the verdict; never ship around it.

## Rules

- Isolation is the whole test. A packet containing anything published after M invalidates that month. The builder enforces the cutoff in the archive query, not in prose.
- The subagent runs the skill as written. If the skill is ambiguous, the subagent records the ambiguity — it never silently interprets it into a rule.
- A script never invents news, prices, or filings. Missing data = a gap, recorded.
- One skill, one suite. A changed skill or a changed rule = a new backtest run.
- A FAIL is a result, not a rewrite. Never edit the tested skill's rules from the backtest.
- A PASS here is evidence for the `strategy-discovery-backtest` gate, not a bypass of it. Law #0 still applies: no trade reaches a live order without the gate.
- Scripts: packet builder in Bun + TypeScript (`.agents/scripts/`, repo convention for new scripts); scoring in Python (existing `.py` backtests stay Python). Self-contained, signals on prior close only, net of costs.

## Outputs — storage layout (mandatory)

Every backtest lives in `backtests/<name>/` in the configured working repo with:

- `test.py` — the runnable test script (packet builder + scorer entry point; rerunning it reproduces results).
- `readme.md` — final results recap: method, results tables (per horizon, per ticker where relevant), verdict, **beta and alpha vs S&P 500**, caveats.
- `log` — run input and output: parameters, universe, data window, exact command, run dates, full printed output, commit hash.
- `img/chart.webp` — **mandatory chart**: equity curves on one timeline — backtested strategy vs S&P 500 (VOO/SPY stated) vs buy-and-hold of the asset, normalized to a common start, IS/OOS boundary marked, legend with CAGR per line, **alpha and beta vs S&P 500 annotated on the chart** (beta, alpha annualized, full + OOS, risk-free assumption stated; same numbers as the readme.md table). The chart must show over/underperformance vs buy-and-hold and S&P 500 at a glance.
- `results.json` may sit beside them; agent suites also keep `packets/` (one JSON per month) and verdict files.

Commit and push all of it at each suite boundary via the configured GitHub API helper, verify origin readback byte-match. A backtest that exists only in chat, /tmp, or a goal folder does not count as stored. Update the results page and the tested skill's backtest citation section.

## Self-check

Before finishing, run the End-validation checklist above in full — every box checked, agent-suite boxes included (packet `as_of` month-end, nothing dated after it, subagent saw only its packet, forward returns from prices after its month). Any unchecked box = not deliverable.

## First use (reference implementation)

The Lynch monthly backtest (120 packets, 10 years) is the reference implementation: `backtests/lynch-agent-monthly/`. Build it first; later skills copy its packet builder and scoring scripts.

## Hypothesis ledger — mandatory

`backtests/hypotheses.md` is the canonical ledger. Every new investing
hypothesis — the user's, Muse's, or from a book — gets a row there when it is
first raised, BEFORE any suggestion based on it: id, statement, origin
(User/Muse/book+author), date added, status, date resolved, next step.
No row = the hypothesis doesn't exist; don't cite it, don't build on it.

- UNTESTED = watch-only, per the proof rule: a suggestion needs either a
  book (title + author + what it actually says) or a backtest of the
  EXACT parameters. A neighboring variant tested is not proof of a
  different schedule, level, or gate — run the exact one or label it
  unproven inference.
- The run that finishes a backtest updates the row in the same run:
  TESTED PASS/FAIL/INCONCLUSIVE with suite, commit/head, OOS n, date
  resolved, next step. RUNNING when a suite launches; UNTESTABLE needs
  the reason and what would make it testable.
- Legacy or superseded tests stay in the ledger, marked as such. Deleting
  a dead idea invites re-proposing it.
- Keep personal dollar amounts out of the ledger and the repo.
