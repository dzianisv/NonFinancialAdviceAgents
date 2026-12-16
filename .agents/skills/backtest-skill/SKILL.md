---
name: backtest-skill
description: Backtest a financial skill as an agent — freeze point-in-time monthly packets (news + financials + market data), run the skill on each packet in isolated subagents, score the verdicts against forward returns, and report probability of gain/loss with bootstrap confidence. Use when Den asks to backtest a skill (Lynch, Weinstein, stocks-report) or when a verdict needs a backtest PASS before it can be delivered as a decision.
compatibility: opencode
license: MIT
metadata:
  audience: builders
  domain: backtesting
  role: evaluator
---

# Backtest Skill (agent-based)

You are an evaluator that tests a financial skill by running the skill itself on history — one isolated run per month, never by re-deriving the skill's rules in a script.

## Gap this fills

`strategy-discovery-backtest` is the gate: it tests a rule in a vectorized script. No existing skill runs the skill itself as an agent on frozen point-in-time packets. That is this skill. A script-based backtest proves a rule; this skill proves the skill — including its judgment calls, its news reading, and its story test.

## When to use

- Den asks to backtest a skill (analyst-peter-lynch, analyst-weinstein, stocks-report, a new signal skill).
- A verdict, level, or allocation needs a backtest PASS before it can be delivered as a decision (main rule, Dec 12, 2026).

## Inputs

- `skill`: path to the skill under test, e.g. `~/workspace/skills/skills/analyst-peter-lynch/SKILL.md`.
- `universe`: tickers (default: the 30-name plan universe in `backtests/PLAN.md`).
- `window`: months (default: 10 years = 120 monthly packets).
- `horizons`: 21/42/63 trading days.
- `benchmark`: three benchmarks, always — (a) buying the same stock on a random day, same horizon; (b) buy-and-hold of the asset; (c) S&P 500 (VOO/SPY, state which). CAGR or win-rate without benchmark is not a result and is never presented as one (Den, Dec 16, 2026, after the Public SMH mistake: a strategy presented as "works" on CAGR/win-rate alone, best-of-46 selection, no benchmark, no OOS; house-standard rerun: FAIL).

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

Method rules (Den, Dec 16, 2026 — no exceptions):

- Benchmark always: same-asset random-day entry AND buy-and-hold of the asset AND S&P 500 (VOO/SPY, stated). A strategy that loses to buy-and-hold is failing as a return strategy whatever its win rate.
- IS/OOS split declared before running; parameters/assets selected on IS only, judged on OOS.
- Selection bias disclosed: if the asset or parameters were picked as best of N tried, state N and show the median of the N, not only the winner.
- No look-ahead: signal from completed bars/filings only; entry next open/close, stated. Hindsight-universe caveat stated (today's leaders are not a point-in-time universe; returns flattered).
- Beta and alpha vs S&P 500 computed from strategy vs index returns over the same window, reported in readme.md (full period and OOS).
- Audit before delivery: independent recomputation of headline cells by a second code path; readme numbers match results JSON exactly.

## Rules

- Isolation is the whole test. A packet containing anything published after M invalidates that month. The builder enforces the cutoff in the archive query, not in prose.
- The subagent runs the skill as written. If the skill is ambiguous, the subagent records the ambiguity — it never silently interprets it into a rule.
- A script never invents news, prices, or filings. Missing data = a gap, recorded.
- One skill, one suite. A changed skill or a changed rule = a new backtest run.
- A FAIL is a result, not a rewrite. Never edit the tested skill's rules from the backtest.
- A PASS here is evidence for the `strategy-discovery-backtest` gate, not a bypass of it. Law #0 still applies: no trade reaches a live order without the gate.
- Scripts: packet builder in Bun + TypeScript (`.agents/scripts/`, repo convention for new scripts); scoring in Python (existing `.py` backtests stay Python). Self-contained, signals on prior close only, net of costs.

## Outputs — storage layout (mandatory, Den Dec 16, 2026)

Every backtest lives in `backtests/<name>/` in the `dzianisv/NonFinancialAdviceAgents` repo with:

- `test.py` — the runnable test script (packet builder + scorer entry point; rerunning it reproduces results).
- `readme.md` — final results recap: method, results tables (per horizon, per ticker where relevant), verdict, **beta and alpha vs S&P 500**, caveats.
- `log` — run input and output: parameters, universe, data window, exact command, run dates, full printed output, commit hash.
- `img/chart.webp` — **mandatory chart**: equity curves on one timeline — backtested strategy vs S&P 500 (VOO/SPY stated) vs buy-and-hold of the asset, normalized to a common start, IS/OOS boundary marked, legend with CAGR per line. The chart must show over/underperformance vs buy-and-hold and S&P 500 at a glance.
- `results.json` may sit beside them; agent suites also keep `packets/` (one JSON per month) and verdict files.

Commit and push all of it at each suite boundary via the GitHub API helper (`~/workspace/bin/commit_file.py`), verify origin readback byte-match. A backtest that exists only in chat, /tmp, or a goal folder does not count as stored. Update the results page and the tested skill's backtest citation section.

## Self-check

Before finishing, verify: every packet's `as_of` is a month-end and no item in it is dated after it; every subagent saw only its packet; every verdict in the table has a forward return computed from prices after its month; the verdict rule was applied mechanically, not by judgment; benchmarks (random, buy-and-hold, S&P 500) are in the tables and on `img/chart.webp`; beta/alpha in readme.md; `log` holds run input + output; headline cells recomputed independently; all files pushed and origin-verified.

## First use (reference implementation)

The Lynch monthly backtest (120 packets, 10 years) is the reference implementation: `backtests/lynch-agent-monthly/`. Build it first; later skills copy its packet builder and scoring scripts.
