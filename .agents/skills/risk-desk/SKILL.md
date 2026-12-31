---
name: risk-desk
description: "Always-on risk layer for HELD equity/crypto-beta positions, modeled on Citadel/Millennium central-risk-desk mechanics. Runs deterministic price/concentration/cluster rules over the live positions book, independent of any alpha view, and fires TRIM (RISK) / REVIEW breaches independently of any thesis view. Delivers via the watchlist-alerts sheet pipeline. Triggers: \"run risk desk\", \"check for trend breaks\", \"any positions breaching risk limits\", \"is anything oversized / rolling over\". Also runs a notification-only CSV discipline check: written price triggers (FIRED/NEAR), euphoria, unactioned sells, and concentration. Triggers: \"monitor my portfolio\", \"what changed in my book\", \"did any triggers fire\", \"check my holdings for euphoria or concentration\", \"portfolio discipline check\"."
license: MIT
compatibility: opencode
metadata:
  audience: equity-allocators
  domain: portfolio-risk-management
  role: risk-manager
  source: "Built to catch a common mistake illustrated here with invented data: a picker scores a position WAIT while it sits 8%+ of book, +100%+ gain, and broken below its 200d MA for weeks — nothing in the picker layer asked 'is this still sized right', only 'is this worth buying more of'. The picker layer no longer emits verdicts at all (analyst-stocks Step 0.82 is now attention-ranking only); this desk remains the sizing/stop authority."
---

> **Local configuration:** If `~/.config/risk-desk/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `RISK_DESK_CONFIG` selects another config file; `RISK_DESK_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# risk-desk

## risk-desk is NOT a picker

`analyst-stocks`'s removed the picker layer `decide()` answered one question: **is this a good time to add?**
Its WAIT verdict ("cheap but downtrending — do not add") is the *correct* answer to that question and a
*useless* answer to a completely different one that nothing else in the stack was asking: **is this
position still sized right, given what it's already done?**

`risk-desk` asks only the second question, continuously, over the positions actually held — not the
universe of names being screened for entry. It has no opinion on valuation, growth, or thesis. It runs
independently of the alpha view and, on held positions, **risk overrides alpha**: a panel WATCH or HOLD
does not block a risk-desk TRIM/REVIEW from firing or being delivered. This mirrors how central risk desks
at multi-strat funds (Citadel, Millennium) work — PMs pick names, but a separate, mechanical risk function
polices size, drawdown, and correlation across the whole book regardless of what any PM's view is.

See `docs/architecture.excalidraw.json` for the full system diagram (Data → Alpha/Picker (on-demand) +
Risk Desk (always-on) → Delivery).

## Winner-rollover case study (why this exists)

A common mistake is holding an oversized winning position after its trend breaks. Illustrative example
(invented data): a stock is **8% of book** with an unrealized gain of **+100%**, and rolls over below its
200-day moving average. A picker scores it **WAIT** — cheap valuation, downtrend, don't catch the knife —
which answers "should I buy more" and is silent on "should I still hold this much." Nothing trims it.
A separate failure occurs when a position matches no rule at all and falls through to WAIT. That is why
the picker layer no longer emits verdicts — see analyst-stocks Step 0.82.

In this illustrative example, the position remains below its 200d MA for **3–4 weeks** without the trend
break being addressed, while it is both oversized (5%+) and a large locked-in winner. **R1 (TREND_BREAK)**,
**R3 (CONCENTRATION_REVIEW)**, and **R4 (WINNER_ROLLOVER)** should fire — independent of, and overriding,
the picker layer's do-nothing read.

Caveat for position data: if the `Unrealized_PnL` field for a position in a positions snapshot is `0`,
this script treats it as **unknown, not a real 0% gain** (see Rules below) — so on *that specific snapshot*,
R2/R4 (which require a known gain ≥50%) correctly do not fire; only R1 and R3 (REVIEW tier) fire. This is
not a bug in risk-desk, it's a gap in that day's PnL data for a subset of rows — the rule guards against a
worse failure mode (silently reporting a real winner as flat).

## Rules

All rules are deterministic and evaluated independently — a position can breach several at once, and every
breach is reported (no first-match-wins short-circuit across rules, except within R3's own tiers).

| # | Rule | Condition | Directive |
|---|---|---|---|
| R1 | `TREND_BREAK` | weight ≥ 3% AND price < MA200 | `TRIM-REVIEW: trend broken on a meaningful position` |
| R2 | `GIVE_BACK` | gain ≥ 50% AND price ≤ 52wk-high × 0.70 (given back ≥30% off the high) | `TRIM: winner giving back gains` |
| R3 | `CONCENTRATION` (tiered, first match wins within R3) | weight ≥ 15% → **HARD CAP**; else weight ≥ 10% AND price < MA200 → **TRIM**; else weight ≥ 5% AND price < MA200 → **REVIEW** | `HARD CAP: trim to 15%` / `TRIM: oversized + trend broken` / `REVIEW: sizeable position below trend` |
| R4 | `WINNER_ROLLOVER` (the winner-rollover rule) | weight ≥ 5% AND gain ≥ 50% AND price < MA200 | `TRIM: large locked-in winner rolling over — protect the gain` |
| R5 | `CLUSTER` | static sleeve weight > 12% (`gold`: NEM/GDX/PHYS/GLD/PSLV; `crypto_beta`: COIN/TONX/CRCL/HOOD/BTC; `ai_semis`: MRVL/AVGO/QCOM/TSM/MU/SNDK/INTC/AMD/ASML/NVDA) | `CLUSTER REVIEW: <sleeve> sleeve at X%` |

R1/R2/R4 are per-position and price-conditional — these are the ones `--arm` can turn into standing
Watchlist tripwires. R3/R5 are portfolio-level (concentration/cluster), reported every run but never armed
as a standalone alert (they need a whole-book re-run to re-evaluate, not a price crossing).

**Gain% and the PnL=0 guard.** `gain% = PnL / (MV − PnL) × 100`. A `PnL` of exactly `0` is treated as
**unknown/not tracked for that lot**, not a genuine 0% gain — several rows in the live positions snapshot
carry a hard 0 because that lot's cost basis hasn't been reconciled, and reporting those as "flat" would
silently suppress R2/R4 on real winners. Divide-by-zero and a degenerate (≤0) cost basis are guarded the
same way.

## Mandate clamp

Symbols configured by the user in `RISK_DESK_HOLD_ONLY` (comma-separated tickers) are held under a standing mandate (per user instruction, not a portfolio
default) — risk-desk never suppresses a breach on them, but it never issues a trim instruction either. Any
R1–R4 breach on a mandate-clamped symbol is still reported in the table and still armable, but its
directive is replaced with:

```
[MANDATE-CLAMPED — surfaced, not auto-trimmed; tripwire]
```

When armed, mandate-clamped rows are written with `Status = ACTIVE_REVIEW_ONLY` (the same status
`watchlist-alerts.ts` already treats as "no auto-action" — its Telegram message gets a `⚠️ REVIEW ONLY`
banner automatically), instead of `ACTIVE`.

## CLI usage

```bash
bun .agents/skills/risk-desk/scripts/risk-desk.ts [--positions <csv>] [--arm] [--json]
```

- `--positions <csv>` — defaults to the newest `.cache/stocks-daily/positions_live_*.csv` by filename date,
  falling back to `.cache/stocks-daily/positions.csv`. Columns matched by header name: `Position`,
  `MarketValue`, `Unrealized_PnL` (extra columns ignored). Non-equity rows (Cash, T-Bills, money-market
  sweeps) are counted toward total book weight but skipped for market-data evaluation.
- `--arm` — for every R1/R2/R4 breach, **upserts** an `ACTIVE` (or `ACTIVE_REVIEW_ONLY` if mandate-clamped)
  row into the Watchlist sheet (spreadsheet `<PORTFOLIO_SPREADSHEET_ID>`, tab
  `Watchlist`), Alert ID `risk-<symbol>-below-<MA200 rounded>`, Desk `risk`. Idempotent — skips if that
  exact Alert ID already exists anywhere in the sheet. **Default is off** (report-only); without `--arm` the
  script prints exactly what it *would* arm.
- `--json` — also prints a machine-readable JSON summary (positions, breaches, cluster breaches, arm
  candidates) after the human-readable report.

Market data: Yahoo v8 chart (`range=1y&interval=1d`), one fetch per unique symbol per run (cached), same
`User-Agent` convention as `watchlist-alerts.ts`. Computes latest close (price), SMA200 (null if fewer than
200 closes), 52-week high (max daily high), and Wilder RSI14. Symbol remapping: `BRK.B` → `BRK-B`,
`BTC` → `BTC-USD`. A fetch failure skips only that symbol's position, with a warning — it never aborts the
run.

## Cadence

Run alongside `watchlist-alerts` on the same cron cadence (see that skill's README for the Hermes/cron
pointer) — report-only (`--arm` off) is safe to run as often as desired; arming is idempotent so repeated
`--arm` runs are also safe, but the sheet write path should be exercised deliberately, not blindly
cron'd, until it's been run live at least once and reviewed.

```bash
bun .agents/skills/risk-desk/scripts/risk-desk.ts
# add --arm once the report-only output has been reviewed for a given day
```

## Written triggers and CSV discipline check

Use this check for an equity book that has already been reviewed and annotated with theses and written triggers.
It enforces that written discipline; it does not screen for new ideas or predict returns. Run the script, read
the report, and surface what needs a human decision today.

> **Several tickers:** when doing company-level analysis of several tickers, follow [Execution: one isolated worker per ticker](../stocks-hold-or-sell/SKILL.md#execution-one-isolated-worker-per-ticker). A worker already assigned to one ticker does its own work and does not start another worker.

- **Notification-only; never trades.** This check produces a report. Route all decisions to
  [multi-lens-quorum](../multi-lens-quorum/SKILL.md) for the buy/sell/hold call. Educational, not financial advice.
- **PRIVACY.** The real holdings CSV (`stocks/portfolio-review.csv`) and generated reports
  (`stocks/monitor-report-*.md`) are gitignored. Never commit real positions or reports to the repo.
- **Trigger parse is best-effort.** The regex requires a direction followed by a literal dollar level, for example
  `below $120`, `under $120`, `< $120`, `above $200`, `over $200`, `> $200`, or `reclaims $200`
  (`k` suffix supported, as in `below $80k`). Requiring `$` avoids false fires on percentages, years, and
  share counts. Always verify the verbatim trigger text quoted in the report before acting on a FIRED/NEAR status.

### CSV input

See `scripts/sample-holdings.csv` for an example. This CSV is separate from the positions CSV used by
`scripts/risk-desk.ts`.

| Column | Purpose |
|---|---|
| `Ticker` | equity symbol (first token used) |
| `Shares` + `Sheet_Value_USD` | position sizing / concentration check |
| `Action` | SELL triggers UNACTIONED SELL flag if shares > 0 |
| `Conviction` | reported in delta summary |
| `AI_Bubble_Fragility` | HIGH + >30% ext → EUPHORIA flag |
| `Price_Flag` / `Next_Step` | free-text trigger sources (regex parsed) |
| `Thesis`, `Key_Risk`, `Reasoning` | context for the book |

Macro proxies: if the trigger text names one, its triggers use that proxy instead of the holding's own price:
`BTC`/`BITCOIN` → BTC-USD, `BRENT` → BZ=F, `OIL` → CL=F, `TON` → TON-USD.

### CSV flags

- **TRIGGER FIRED / NEAR** — a written price level from `Price_Flag` or `Next_Step` has been crossed, or is
  within 5% of current price.
- **EUPHORIA** — price >30% above 200d MA AND `AI_Bubble_Fragility` = HIGH.
- **UNACTIONED SELL** — `Action` contains SELL but `Shares` > 0.
- **CONCENTRATION** — informational flag for any position > 10% of total book value, regardless of trend.
  Sizing directives come from R3 above.

These flags are price and discipline signals only. They do not test the business and are never, by themselves,
a reason to sell.

### Run the CSV check

Run from the repository root:

```bash
# default: reads stocks/portfolio-review.csv, writes to stocks/
python3 .agents/skills/risk-desk/scripts/portfolio_monitor.py

# explicit paths
python3 .agents/skills/risk-desk/scripts/portfolio_monitor.py \
  --csv stocks/portfolio-review.csv \
  --out stocks/
```

Requires `yfinance`; use a Python environment where it is installed. Fetches 1 year of daily closes in one batch
call. Tickers with fewer than 30 closes (including dead or merged tickers) show `no-data` in the status table.
Percent from the 52-week high uses the highest daily close; the euphoria flag needs at least 200 closes.

**Candidate watchlist (same mechanism).** For standing triggers on names not yet owned, point `--csv` at a
watchlist file using the same columns and put the level in `Price_Flag` (e.g. `"below $150 = buy starter"`).
The script reports these triggers and % from 52-week high in the same way. Reserve the watchlist for specific
hand-set levels; `dip-scanner` catches generic quality dips.

### CSV output: `stocks/monitor-report-<date>.md`

Example report:

```
# risk-desk — written triggers — 2026-06-08

## ⚑ WHAT NEEDS ACTION NOW (2 positions)

- **BBB** ($8,000, MEDIUM): EUPHORIA: +38% >200dMA & HIGH bubble-fragility · TRIGGER NEAR: '> $200' (BBB=194.50)
- **CCC** ($3,000, LOW): UNACTIONED SELL: flagged SELL, still held

## Full live status

TICKER     PRICE        EXT      FROM HIGH  ACTION
AAA       $450.00    +12%>MA    -5% from hi  HOLD
BBB       $194.50    +38%>MA   -12% from hi  HOLD   ⚑ EUPHORIA | TRIGGER NEAR
CCC        $15.00      +3%>MA   -45% from hi  SELL (tax-loss)   ⚑ UNACTIONED SELL
```

EXT = % above or below the 200d MA.

### Agent steps for the CSV check

1. Confirm the CSV path with the user (default `stocks/portfolio-review.csv`).
2. Run the script and show stdout (path written, action-now list).
3. Read the generated report and summarize the flags — fired or near triggers, euphoria, unactioned sells,
   concentration — in descending dollar order.
4. For each FIRED/NEAR trigger, quote the exact trigger text from the report.
5. Recommend routing flagged positions to `multi-lens-quorum`. Do not make the buy/sell/hold call yourself.
6. Confirm that neither the real CSV nor the report is committed to git.

## Files

- `scripts/risk-desk.ts` — R1–R5 risk rules, one file, Bun built-ins only (`fetch`, `Bun.spawnSync`) plus the
  `gws` CLI on `PATH` (only invoked under `--arm`).
- `scripts/portfolio_monitor.py` — written-trigger and discipline check over a reviewed CSV book; writes `stocks/monitor-report-<date>.md`.
- `scripts/sample-holdings.csv` — illustrative input for the CSV discipline check.
- `docs/architecture.excalidraw.json` — system diagram: Data → {Alpha/Picker (on-demand), Risk Desk
  (always-on)} → Delivery, with the winner-rollover lesson annotated directly on the diagram.
