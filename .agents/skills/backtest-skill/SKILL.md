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
- `benchmark`: buying the same stock on a random day, same horizon.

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
5. SHIP      Results JSON + README + chart in backtests/<suite>/; push to main;
             update the results page + the tested skill's backtest citation.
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

## Rules

- Isolation is the whole test. A packet containing anything published after M invalidates that month. The builder enforces the cutoff in the archive query, not in prose.
- The subagent runs the skill as written. If the skill is ambiguous, the subagent records the ambiguity — it never silently interprets it into a rule.
- A script never invents news, prices, or filings. Missing data = a gap, recorded.
- One skill, one suite. A changed skill or a changed rule = a new backtest run.
- A FAIL is a result, not a rewrite. Never edit the tested skill's rules from the backtest.
- A PASS here is evidence for the `strategy-discovery-backtest` gate, not a bypass of it. Law #0 still applies: no trade reaches a live order without the gate.
- Scripts: packet builder in Bun + TypeScript (`.agents/scripts/`, repo convention for new scripts); scoring in Python (existing `.py` backtests stay Python). Self-contained, signals on prior close only, net of costs.

## Outputs

`backtests/<skill-slug>-agent/` — `packets/` (one JSON per month), `results.json`, `README.md` (verdict tables + per-ticker + caveats), `report/img/` chart. Push to `dzianisv/NonFinancialAdviceAgents` main via the GitHub API helper. Update the results page and the tested skill's backtest citation section.

## Self-check

Before finishing, verify: every packet's `as_of` is a month-end and no item in it is dated after it; every subagent saw only its packet; every verdict in the table has a forward return computed from prices after its month; the verdict rule was applied mechanically, not by judgment.

## First use (reference implementation)

The Lynch monthly backtest (120 packets, 10 years) is the reference implementation: `backtests/lynch-agent-monthly/`. Build it first; later skills copy its packet builder and scoring scripts.
