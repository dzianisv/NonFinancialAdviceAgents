# Hierarchy: Point72 (Cohen)

> ## ⚠ AUTHORITY OVERRIDE (2026-07-24) — read before anything below
>
> This file was written when `scripts/scorecard.py` emitted the ACTION and every chain was forbidden from
> setting it. **That script has been removed** (it printed WAIT on a broken-down +119% winner because the
> position fell through an unreachable branch, and printed TRIM on a name purely for being expensive). Any
> sentence below that says the ACTION "comes from the Step 0.82 scorecard", is "printed verbatim", or is
> "never computed by this chain" is **STALE — this banner supersedes it.**
>
> - **This chain's own decision step ORIGINATES the ACTION.** There is no external ACTION to defer to, and
>   `{SCORECARD_ACTION}` no longer exists as an input — do not template it in.
> - **Step 0.82 now supplies ATTENTION only** (`REVIEW_NOW | REVIEW | NO_ACTION`, from `scripts/triage.py`)
>   plus the findings behind it. Print it as input provenance. It is not a verdict and never was one to defer to.
> - **SELL ORIGINATION RULE (binding).** A `TRIM`/`EXIT` may be printed only if the **fundamentals**,
>   **narrative/business** or **smart-money/flows** seat found the thesis impaired, **with stated evidence**.
>   Print `ORIGINATED BY: {seat} — {evidence}` on the ACTION line. **Technicals may not originate or decide a
>   sell**: price is execution timing after a thesis seat has called impairment, or a pre-declared hard stop
>   (which prints as `TRIM (RISK)`). A trend break with no thesis impairment is `WATCH` + an armed alert.
>   Concentration prints as `TRIM (SIZING) — {weight}% of book`. See `analyst-stocks/references/panel-workflow.md` §SELL ORIGINATION RULE.
> - A DISSENT that exists only because this chain disagreed with a script is now moot — log real seat
>   disagreements instead.


## When to use
Short-to-medium duration equity ideas that require a named informational or analytical edge before consuming any analytical resources. Use when running a high-throughput idea filter across many names — the edge validator eliminates weak ideas cheaply before the conviction scorer spends time on them.

## Key gate
Edge Validator (Pre-Panel): analyst must articulate why they know something others don't. Edge score below 3/5 → REJECT immediately. No panel runs without a named edge.

## Action authority
This hierarchy does not set the BUY/WATCH/HOLD-family ACTION label — that is the Step 0.82 scorecard's output,
non-negotiable. Cohen's SIZE_DOWN/REJECT authority (Step C) governs whether this idea advances and at what size —
it does not relabel the scorecard ACTION. If Cohen's read disagrees with the scorecard ACTION, log it as DISSENT;
never substitute Cohen's call for the printed ACTION. The only two sanctioned ACTION modifiers are (a) a
documented caller-mandate clamp, printed as `POLICY NOTE`, and (b) the Risk Overlay's hard gate downgrading a
BUY/ADD to WATCH/HOLD — never upgrading.

---

## Pre-Panel: Edge Validator

Run inline before spawning any subagent.

**Inline prompt — fill `{placeholders}`:**

```
Edge Validator for {TICKER}: answer one question before any research runs.

"Why do I know something about {TICKER} that other market participants do not, or have not yet priced?"

Name the edge and score it 1–5:
  5 — hard-to-replicate proprietary signal (primary source, supply chain check, expert network)
  4 — analytical advantage on public data (misread earnings quality, segment mix, channel check)
  3 — timing advantage on known catalyst (event date known, market hasn't positioned)
  2 — consensus view with better execution timing (no differentiation on the idea itself)
  1 — "I have a feeling" / narrative momentum / no articulable edge

EDGE TYPE: {INFORMATION|ANALYTICAL|TIMING|STRUCTURAL|NONE}
EDGE STATEMENT: "{one sentence: what specifically do I know and why haven't others priced it?}"
EDGE SCORE: {1–5}

Gate: score < 3 → REJECT. Write "{TICKER}: REJECT — edge score {N}/5 ({EDGE_STATEMENT}). Not worth PM time."
```

Output: `EDGE_SCORE / EDGE_TYPE / EDGE_STATEMENT` or `REJECT`

Do not proceed past Pre-Panel if REJECT.

---

## Step A: Conviction Scorer (PM seat)

Spawn as a subagent (`/model sonnet /effort high`).

**Subagent prompt — inject verbatim, fill `{placeholders}`:**

```
You are the PM Conviction Scorer for {TICKER} (edge: {EDGE_TYPE} — "{EDGE_STATEMENT}").

IDEA SCORE (1–10): Score this idea on four dimensions, then average:
  (a) Quality of edge: does the edge hold up on inspection, or does it dissolve into consensus?
      Edge score from pre-panel: {EDGE_SCORE}/5. Map to idea dimension: 5→10, 4→8, 3→6.
  (b) Fundamental quality: revenue growth trajectory, FCF positive, moat present?
      Use: {DATA_PACKAGE_JSON} — forward_pe, revenue_growth, fcf_yield, gross_margin.
  (c) Technical setup: is the chart set up (above trend, not extended, named setup)?
      Use: {DATA_PACKAGE_JSON} — vs_200d_ma, dd_from_52wh, rsi (if available).
  (d) Sizing fit: does adding this name reduce concentration, fill a theme gap, or add redundancy?
      Evaluate against current portfolio factor exposures: {FACTOR_MAP}.

PORTFOLIO FIT CHECK: Would this position:
  - Fill a theme gap in the current book? {yes|no — which gap}
  - Create redundant AI/rates/USD factor exposure? {yes|no — which overlap}
  - Push any single factor above 25% of book? {yes|no — which factor}

Output exactly:
IDEA_SCORE: {1–10}  (average of four dimensions above)
DIMENSION SCORES: edge={N}, fundamental={N}, technical={N}, fit={N}
PORTFOLIO FIT: {ADDITIVE|REDUNDANT|CONCENTRATION_RISK}
PM VERDICT: {SEND_TO_COHEN (≥7, ADDITIVE or ok fit) | WATCH (5–6) | REJECT (<5 or CONCENTRATION_RISK)}
PM MEMO: {1 sentence: the controlling factor in this score}

Inputs: {DATA_PACKAGE_JSON} | {EDGE_STATEMENT} | {EDGE_SCORE} | {FACTOR_MAP} | {MACRO_REGIME}
```

**Gate:** REJECT → final verdict is REJECT. WATCH → register alert via `mkt` skill and stop here. SEND_TO_COHEN → proceed to Step B.

Cache output: `echo '{pm_json}' > "$RUN_DIR/{TICKER}/seat_pm.json"`

---

## Step B: Risk Overlay

Run inline after PM returns SEND_TO_COHEN.

**Inline prompt — fill `{placeholders}`:**

```
Risk Overlay for {TICKER} (PM score: {IDEA_SCORE}/10).

FACTOR EXPOSURE: Identify the primary risk factor this name loads on:
  {Fed/rates | USD | oil | AI-capex | China-exposure | credit-spreads | OTHER}
  Current factor weight in portfolio: {FACTOR_WEIGHT}%. After adding {PROPOSED_SIZE}%: {NEW_WEIGHT}%.
  Gate: new factor weight > 25% → flag CONCENTRATION_WARNING (PM can override with Cohen approval).

DRAWDOWN BUDGET: What is the maximum dollar loss this position can produce before it consumes more than {DRAWDOWN_BUDGET_PCT}% of the quarterly P&L budget?
  Formula: stop_distance × proposed_shares × price = max_dollar_loss
  State the implied stop price given the drawdown budget constraint.

STOP LOGIC: Name a market-based stop (not a % from entry — a structural level):
  - Below a key support level (52w low, prior breakout, 200d MA) — which one and why
  - State: "Stop fires on daily close below ${level} ({rationale})"

Output:
FACTOR: {type} | CURRENT_WEIGHT: {pct}% | AFTER_ADD: {pct}% | CONCENTRATION_WARNING: {yes|no}
DRAWDOWN_BUDGET_STOP: ${price} (max loss ${dollar_amount})
MARKET_BASED_STOP: close below ${level} ({rationale})
RISK_STATUS: {CLEAR | CONCENTRATION_WARNING (Cohen can override)}

Inputs: {PM_JSON} | {DATA_PACKAGE_JSON} | {PORTFOLIO_FACTOR_MAP} | {DRAWDOWN_BUDGET_PCT}
```

Cache output: `echo '{risk_json}' > "$RUN_DIR/{TICKER}/seat_risk.json"`

---

## Step C: Cohen Seat (adversarial override)

Spawn as a subagent (`/model sonnet /effort high`). Cohen reads the PM memo and the Risk Overlay, then probes adversarially and decides.

**Subagent prompt — inject verbatim, fill `{placeholders}`:**

```
You are the Cohen seat for {TICKER}. You have override authority over SIZE and over whether this idea ADVANCES
to execution — you can APPROVE, REJECT (from the deep-dive queue), or SIZE_DOWN based on your read of the bear
case, at your discretion. You do NOT have authority to relabel the scorecard ACTION ({SCORECARD_ACTION}) — if
your read disagrees with it, that disagreement is DISSENT, not a new label. Your instinct is a data point that
feeds conviction and sizing, not the ACTION.

READ: PM Conviction Score ({IDEA_SCORE}/10), Portfolio Fit ({PORTFOLIO_FIT}), Risk Status ({RISK_STATUS}), scorecard ACTION ({SCORECARD_ACTION}).

ADVERSARIAL PROBE — answer these before deciding:
  "What's the bear case that the PM is not pricing?"
    Name one scenario (with probability 1–20%) where this idea loses 40%+ within 6 months.
  "Is the edge real or is it narrative momentum?"
    State in one sentence whether the {EDGE_TYPE} edge will still exist in 30 days.
  "What does the market know that we don't?"
    Name one signal in the data package ({DATA_PACKAGE_JSON}) that cuts against the thesis.

COHEN DECISION:
  APPROVE → trade proceeds at PM-scored size
  SIZE_DOWN {N}% → approve but reduce proposed size by N% (state the reason)
  REJECT → kill the trade (state the single controlling reason, one sentence) — this stops the idea from advancing to execution; it does not change the printed ACTION for the ticker in the portfolio-level output, which still reflects the scorecard.

Output exactly:
ACTION: {this chain's own ACTION; for TRIM/EXIT it MUST carry ORIGINATED BY: <fundamentals|narrative|smart-money> — <evidence>}
BEAR_CASE: {scenario, probability, max loss}
EDGE_CHECK: {real|narrative} — {one sentence}
MARKET_SIGNAL: {one data point that cuts against the thesis}
COHEN_DECISION: {APPROVE | SIZE_DOWN {N}% | REJECT}
DISSENT LOGGED: {any conflict between Cohen's read and the scorecard ACTION — one sentence; "none" if aligned}
POLICY NOTE: {documented caller-mandate clamp applied, or "n/a"}
COHEN_MEMO: {1 sentence: controlling factor in the decision}

Inputs: {SCORECARD_ACTION} | {PM_JSON} | {RISK_JSON} | {DATA_PACKAGE_JSON} | {MACRO_REGIME}
```

Cache output: `echo '{cohen_json}' > "$RUN_DIR/{TICKER}/seat_cohen.json"`

---

## Output shape

```
ACTION: {BUY|WATCH|SKIP|PASS}   or {ADD|HOLD|TRIM|EXIT}   — ORIGINATED BY this chain's decision step (see AUTHORITY OVERRIDE); for any TRIM/EXIT add `ORIGINATED BY: {thesis seat} — {evidence}`
CHAIN READ: {TRADE|WATCH|REJECT} — this hierarchy's own read (informational; see DISSENT if it differs from ACTION)
EDGE: {INFORMATION|ANALYTICAL|TIMING|STRUCTURAL} score {N}/5 — "{edge statement}"
IDEA SCORE: {N}/10 (edge={N}, fundamental={N}, technical={N}, fit={N})
COHEN DECISION: {APPROVE|SIZE_DOWN N%|REJECT} — {one sentence}
CONVICTION SIZE: {conviction-scaled % of book}
STOP: close below ${level} ({rationale})
BEAR CASE: {scenario, probability}
PORTFOLIO FIT: {ADDITIVE|REDUNDANT|CONCENTRATION_RISK}
DISSENT LOGGED: {any conflict between Cohen's read and the scorecard ACTION — one sentence; "none" if aligned}
POLICY NOTE: {documented caller-mandate clamp applied, or "n/a"}
```

Execution table entry: P0/P1/P2/P3 row with conviction-scaled share count and Cohen's stop level as the falsification trigger.
