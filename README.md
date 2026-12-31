# Financial Advisor Agent — Agentic Hedge-Fund + Crypto Workflows

> ⚠️ **Educational analysis only — not financial advice.** Past backtest performance does not guarantee future results. Validate with a fee-only fiduciary before deploying real capital.

A portable skill+workflow layer that turns **Claude Code, openclaw, or hermes** into a proactive financial advisor — watching markets daily and surfacing time-sensitive setups before they're missed.

The agent proposes; the human approves every order. Recommend-only, always.

## Start here: the `financial-advisor` skill is the entrypoint (Dec 17, 2026)

Any investing question starts at the governing `financial-advisor`
skill in this repo ([`.agents/skills/financial-advisor/`](.agents/skills/financial-advisor/SKILL.md)),
which routes to the asset hubs below. Equity questions route to the stock specialists
(Lynch, Weinstein, options, stocks-report, dip alert, credit regime).
Crypto questions route to this repo's crypto desk (`crypto-advisor`,
`crypto-onchain-data`, `analyse-onchain`, `crypto-defi-portfolio-manager`) —
Lynch/Weinstein are stock-only frameworks and must not be applied to
tokens, vaults, LSTs, or perps. This repo supplies proof. The owner's
`AGENTS.md` carries the standing line that loads it first in every chat.

This repo supplies the evidence: `backtests/hypotheses.md` is the
canonical ledger (one row per hypothesis, PASS/FAIL/UNTESTED), and
each suite under `backtests/` is a citable result. No advice comes
out of this repo without the proof gate — every suggestion cites a
book (title + author) or a backtest we ran (suite + head + OOS + n);
FAIL rows are banned advice, UNTESTED is watch-only. Don't reinvent
the wheel: check the ledger and the literature before any new test.

## Architecture

The `research-market-workflow` is an 8-phase dynamic pipeline where a **CIO agent (`research-manager`) discovers all skill components live at runtime** — no roster is hardcoded in the orchestrator. Phases execute as sequential gates; within each gate, work fans out in parallel across assets, keeping per-asset cost O(1) regardless of how many tickers the screener surfaces. A CIO-selectable `trend-discovery` strategy and a separate `holdings-sweep` mode extend the same workflow (see below).

![research-market-workflow](docs/research-market-architecture.svg)

Key design properties:
- **Autonomous screener** — no hardcoded tickers; `sector-screen` derives candidates from ETF holdings, analyst screeners, and earnings transcripts using runtime `screen_criteria`
- **Per-asset O(1) pipeline** — Gather, Consolidate, Panel, and Ledger all fan out independently per asset; adding more tickers does not change per-asset agent count
- **MAX_GATHER=3 / MAX_PANEL=3 caps** — hard limits on parallel gather and panel seats per asset, preventing token runaway
- **CIO discovers skills live** — `research-manager` lists `.agents/skills/` at runtime and selects `gather_skills[]`, `panel_skills[]`, `desk_skill`, and `chair_skill` from what is actually installed
- **Ledger logs calibrated Brier-scored probabilities** — every per-asset conviction score is recorded via `python3 ledger.py add` for ongoing calibration tracking

## How it works

Two tiers run on any backend. FAST catches same-day setups; SLOW produces a weekly buy brief.

```
                      DATA SOURCES
  yfinance | FRED | alternative.me | EDGAR | FT/WSJ | Polymarket
                         |
          +--------------+---------------+
          |                              |
   FAST (daily cron)             SLOW (weekly workflow)
   scan -> gate -> DM            hedge-fund-committee-workflow
          |                              |
  dip-screener                   1. COLLECT  (x6 parallel)
  crypto-dip-scanner                regime, fomc, 13f,
  regime-detection                  congress, news, dips
  feed-fomc                           |
  trend-stock-research           2. PANEL  (multi-lens-quorum)
          |                         4+ analyst lenses
  alert-smart-money-trades               |
  (>=2 sources match)            3. DECIDE
          |                         risk veto -> buy brief
          +-------------+---------------+
                        |
                   DM to owner
              (silent when nothing fires)
                        |
       +-----------------------------------+
       | Claude Code  |  openclaw  | hermes |
       +-----------------------------------+
```

- **FAST** -- daily cron fires each scanner independently. A gate must pass (e.g. stock -30% from 52w high AND regime=RISK_ON) before a DM is sent; otherwise the job is silent. The convergence alert cross-references all pools and DMs when the same ticker appears in 2+ sources.
- **SLOW** -- a weekly multi-agent workflow fans out 6 research desks in parallel, ranks candidates by source count, runs each through a 4-lens analyst panel (Buffett, Druckenmiller, Alden, fundamentals), applies a binding risk-management veto, and produces a ranked buy brief with staged entry plans.
- **Backend** -- same ~60 skills install identically onto Claude Code, openclaw, or hermes. Only the scheduling primitive differs.

---

## analyst-stocks — optional pluggable decision hierarchy

The optional [panel workflow](.agents/skills/analyst-stocks/references/panel-workflow.md) in `analyst-stocks` runs an analyst panel (fundamental / technical / narrative-macro / sentiment / smart-money) per stock, then routes through a **pluggable decision hierarchy** that replaces the default committee with a named hedge-fund decision chain.

Select a hierarchy with `--hierarchy <name>`. The panel workflow defaults to `panel`; `bsc` has the best eval score below. All 8 hierarchies are blind-scored /25 against the same IBKR portfolio input (85 positions, $578k equity, COIN 21.5%):

| Rank | Hierarchy | Key mechanism | Score |
|:----:|:----------|:--------------|:-----:|
| 1 | `bsc` ← **default** | Edge Gate + Skeptic [MEM audit] + P0/P1/P2/P3 | **25/25** |
| 2 | `bridgewater` | Skeptic → CIO → Risk Manager | 23/25 |
| 3 | `soros` | Macro thesis → Reflexivity → P0/P1/P2/P3 | 21/25 |
| 4 | `berkshire` | Circle of Competence → Moat → Munger Inversion | 20/25 |
| 4 | `millennium` | PM thesis → Automated Hard Stop (Kelly, no override) | 20/25 |
| 6 | `citadel` | Pod PM → Central Risk (bidirectional) → Griffin | 19/25 |
| 6 | `point72` | Edge Gate → Conviction → Cohen Seat | 19/25 |
| 8 | `tiger` | Variant perception → Adversarial pitch → sole authority | 15/25 |

**Why BSC Hybrid wins:** combines Bridgewater's mandatory Skeptic seat (adversarial challenge before every CIO decision), Soros's P0/P1/P2/P3 execution table (share counts + falsification conditions per row), and Cohen's Edge Gate (information / analytical / timing / structural edge must be named before deep-dive — no edge = fundamentals-only WATCH). Also adds [LIVE]/[FILED]/[MEM] citation tagging on all Skeptic factual claims to close the data-grounding ceiling shared by all lower-scoring architectures.

**Why Tiger scores lowest on a diversified portfolio:** Tiger's decision chain is designed for 15–20 name concentrated long/short books. On an 85-position book it identifies variant-perception ideas but cannot reason across positions holistically.

**Run with a specific hierarchy:**
```
Run the analyst-stocks panel with --hierarchy bridgewater on: AAPL, KO, AXP
Review my portfolio [sheet URL] using --hierarchy bsc
Compare hierarchies on: AAPL, KO — use all        # → routes to hierarchy-compare-workflow
```

Hierarchy files: `.agents/skills/analyst-stocks/references/hierarchies/`
Eval workflow: `.claude/workflows/hierarchy-compare-workflow.js`

```
BSC Hybrid decision chain (6 steps):

  ┌─────────────────────────────────────────────────────────┐
  │ Step 0.85  COHEN EDGE GATE                              │
  │            Name edge type: INFO / ANALYTICAL /          │
  │            TIMING / STRUCTURAL — or NO_EDGE → skip      │
  └──────────────────────┬──────────────────────────────────┘
                         │
  ┌──────────────────────▼──────────────────────────────────┐
  │ Step 1     5-SEAT PANEL (parallel)                      │
  │            Fundamental · Technical · Narrative ·        │
  │            Sentiment · Smart-money                      │
  └──────────────────────┬──────────────────────────────────┘
                         │
  ┌──────────────────────▼──────────────────────────────────┐
  │ Step 2     SKEPTIC SEAT  [MEM-audit]                    │
  │            Adversarial challenge · [LIVE]/[FILED]/[MEM] │
  │            tags · -30%/-50% tail stress                 │
  └──────────────────────┬──────────────────────────────────┘
                         │
  ┌──────────────────────▼──────────────────────────────────┐
  │ Step 2.5   CIO SYNTHESIS                                │
  │            Weighs panel vs Skeptic · DISSENT LOGGED     │
  │            even when Skeptic overruled                  │
  └──────────────────────┬──────────────────────────────────┘
                         │
  ┌──────────────────────▼──────────────────────────────────┐
  │ Step 2.7   RISK MANAGER GATE                            │
  │            APPROVED $X (N% book) or BLOCKED: reason     │
  │            Required for every BUY / ADD verdict         │
  └──────────────────────┬──────────────────────────────────┘
                         │
  ┌──────────────────────▼──────────────────────────────────┐
  │ Step 3.6   P0/P1/P2/P3 EXECUTION TABLE (Soros format)  │
  │            Share counts · entry zones · triggers ·      │
  │            falsification condition per row              │
  └─────────────────────────────────────────────────────────┘
```

---

## research-market-workflow pipeline

> Source: [`.agents/workflows/research-market.workflow.js`](.agents/workflows/research-market.workflow.js)

Six-phase dynamic workflow. **`research-manager`** (intake/triage desk head) reads available skills live at runtime and selects every component — no roster is hardcoded in the script.

<svg viewBox="0 0 820 960" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif" font-size="12">
<defs>
  <marker id="arr" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
    <polygon points="0 0, 8 3, 0 6" fill="#aaa"/>
  </marker>
</defs>

<!-- Lane backgrounds -->
<rect x="90" y="44"  width="716" height="72"  rx="6" fill="#f5f5f5"/>
<rect x="90" y="126" width="716" height="228" rx="6" fill="#eeeeee"/>
<rect x="90" y="364" width="716" height="116" rx="6" fill="#f5f5f5"/>
<rect x="90" y="490" width="716" height="316" rx="6" fill="#eeeeee"/>
<rect x="90" y="816" width="716" height="68"  rx="6" fill="#f5f5f5"/>
<rect x="90" y="894" width="716" height="50"  rx="6" fill="#f5f5f5"/>

<!-- Lane labels -->
<text x="14" y="82"  fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">INTAKE</text>
<text x="14" y="242" fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">GATHER</text>
<text x="14" y="422" fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">CONSOLIDATE</text>
<text x="14" y="648" fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">PANEL</text>
<text x="14" y="850" fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">DECIDE</text>
<text x="14" y="919" fill="#bbb" font-size="8" font-weight="700" letter-spacing="1">LEDGER</text>

<!-- ═══ INTAKE ═══ -->
<rect x="280" y="50" width="260" height="60" rx="8" fill="#6366f1"/>
<text x="410" y="72"  text-anchor="middle" fill="white" font-weight="700" font-size="14">research-manager</text>
<text x="410" y="89"  text-anchor="middle" fill="white" font-size="10" opacity=".85">intake / triage desk head</text>
<text x="410" y="104" text-anchor="middle" fill="white" font-size="8.5" opacity=".65">discovers skills live → builds routing plan</text>
<line x1="410" y1="110" x2="410" y2="124" stroke="#bbb" stroke-width="1.2" marker-end="url(#arr)"/>

<!-- ═══ GATHER row A: regulatory / macro / odds ═══ -->
<text x="410" y="140" text-anchor="middle" fill="#bbb" font-size="8.5" font-style="italic">— regulatory / macro / odds —</text>

<rect x="98"  y="146" width="114" height="44" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="155" y="163" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">analyse-smartmoney-13f</text>
<text x="155" y="177" text-anchor="middle" fill="#888" font-size="9">fund filings (EDGAR)</text>
<text x="155" y="189" text-anchor="middle" fill="#bbb" font-size="7.5">13F quarterly</text>

<rect x="222" y="146" width="108" height="44" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="276" y="163" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">analyse-smartmoney-13d</text>
<text x="276" y="177" text-anchor="middle" fill="#888" font-size="9">activist filings</text>

<rect x="340" y="146" width="154" height="44" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="417" y="163" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">analyse-smartmoney-ptr</text>
<text x="417" y="178" text-anchor="middle" fill="#888" font-size="9">trades disclosures</text>

<rect x="504" y="146" width="112" height="44" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="560" y="163" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">feed-fomc</text>
<text x="560" y="178" text-anchor="middle" fill="#888" font-size="9">Fed rates / statements</text>

<rect x="626" y="146" width="144" height="44" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="698" y="163" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">analyse-smartmoney-polymarket</text>
<text x="698" y="178" text-anchor="middle" fill="#888" font-size="9">Polymarket / Kalshi</text>

<!-- ═══ GATHER row B: news feeds ═══ -->
<text x="410" y="204" text-anchor="middle" fill="#bbb" font-size="8.5" font-style="italic">— news feeds —</text>

<rect x="98"  y="208" width="102" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="149" y="224" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">feed-wsj</text>
<text x="149" y="240" text-anchor="middle" fill="#888" font-size="9">Wall Street Journal</text>

<rect x="210" y="208" width="92"  height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="256" y="224" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">feed-ft</text>
<text x="256" y="240" text-anchor="middle" fill="#888" font-size="9">Financial Times</text>

<rect x="312" y="208" width="136" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="380" y="224" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">feed-cointelegraph</text>
<text x="380" y="240" text-anchor="middle" fill="#888" font-size="9">CoinTelegraph</text>

<rect x="458" y="208" width="116" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="516" y="224" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">feed-coindesk</text>
<text x="516" y="240" text-anchor="middle" fill="#888" font-size="9">CoinDesk</text>

<rect x="584" y="208" width="108" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="638" y="224" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">feed-decrypt</text>
<text x="638" y="240" text-anchor="middle" fill="#888" font-size="9">Decrypt.co</text>

<text x="700" y="204" text-anchor="end" fill="#888" font-size="7.5" font-style="italic">+ feed-coinbase · feed-theblock · feed-bitcoinmagazine · feed-bloomberg</text>

<!-- ═══ GATHER row C: onchain / quant ═══ -->
<text x="410" y="264" text-anchor="middle" fill="#bbb" font-size="8.5" font-style="italic">— onchain / quant data —</text>

<rect x="112" y="270" width="150" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="187" y="286" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">crypto-onchain-data</text>
<text x="187" y="302" text-anchor="middle" fill="#888" font-size="9">MVRV-Z, NUPL</text>

<rect x="272" y="270" width="150" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="347" y="286" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">crypto-liquidity-data</text>
<text x="347" y="302" text-anchor="middle" fill="#888" font-size="9">ETF flows / CEX depth</text>

<rect x="432" y="270" width="180" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="522" y="286" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace" font-weight="600">analyse-smartmoney-positioning</text>
<text x="522" y="302" text-anchor="middle" fill="#888" font-size="9">funding, OI, options</text>

<rect x="622" y="270" width="104" height="40" rx="5" fill="white" stroke="#ddd" stroke-width="1.2"/>
<text x="674" y="286" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">dip-scanner</text>
<text x="674" y="302" text-anchor="middle" fill="#888" font-size="9">−30% from 52w high</text>

<!-- Gather → Consolidate -->
<line x1="410" y1="317" x2="410" y2="358" stroke="#bbb" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#arr)"/>
<text x="452" y="340" fill="#bbb" font-size="8.5">all seats parallel</text>

<!-- ═══ CONSOLIDATE ═══ -->
<rect x="282" y="370" width="256" height="48" rx="8" fill="white" stroke="#6366f1" stroke-width="2"/>
<text x="410" y="391"  text-anchor="middle" fill="#111" font-weight="700" font-size="13">Research Report</text>
<text x="410" y="409" text-anchor="middle" fill="#555" font-size="10">desk skill merges all seat findings</text>

<line x1="410" y1="418" x2="410" y2="434" stroke="#bbb" stroke-width="1.2" marker-end="url(#arr)"/>

<rect x="312" y="436" width="196" height="36" rx="6" fill="#f0f0f0" stroke="#ddd" stroke-width="1.2"/>
<text x="410" y="452" text-anchor="middle" fill="#555" font-size="8" font-family="monospace" font-weight="600">crypto-research-desk</text>
<text x="410" y="466" text-anchor="middle" fill="#888" font-size="8">/ stock-research-desk</text>

<line x1="410" y1="472" x2="410" y2="488" stroke="#bbb" stroke-width="1.2" marker-end="url(#arr)"/>

<!-- ═══ PANEL ═══ -->
<text x="410" y="502" text-anchor="middle" fill="#bbb" font-size="8.5" font-style="italic">multi-lens quorum — parallel — all reason over consolidated brief</text>

<!--
  Person icon: (cx, top)
    head  circle: cx, top+13, r=11
    body  rect:   cx-12, top+24, w=24 h=18 rx=6
    name text:    cx, top+57  (600 weight, 11px)
    skill text:   cx, top+69  (monospace, 7.5px)
    desc  text:   cx, top+80  (9px)
  cols cx: 185, 410, 635   row tops: 510, 614, 718
-->

<!-- ROW 1 (top=510) -->
<!-- investor-lyn-alden -->
<circle cx="185" cy="523" r="11" fill="#6366f1"/>
<rect x="173" y="534" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="185" y="567" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Lyn Alden</text>
<text x="185" y="579" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">investor-lyn-alden</text>
<text x="185" y="590" text-anchor="middle" fill="#888" font-size="9">macro-monetary</text>

<!-- investor-ray-dalio -->
<circle cx="410" cy="523" r="11" fill="#6366f1"/>
<rect x="398" y="534" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="410" y="567" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Ray Dalio</text>
<text x="410" y="579" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">investor-ray-dalio</text>
<text x="410" y="590" text-anchor="middle" fill="#888" font-size="9">debt cycle</text>

<!-- investor-stanley-druckenmiller -->
<circle cx="635" cy="523" r="11" fill="#6366f1"/>
<rect x="623" y="534" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="635" y="567" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Druckenmiller</text>
<text x="635" y="579" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">investor-stanley-druckenmiller</text>
<text x="635" y="590" text-anchor="middle" fill="#888" font-size="9">momentum / risk</text>

<!-- ROW 2 (top=614) -->
<!-- research-lacy-hunt -->
<circle cx="185" cy="627" r="11" fill="#6366f1"/>
<rect x="173" y="638" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="185" y="671" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Lacy Hunt</text>
<text x="185" y="683" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">research-lacy-hunt</text>
<text x="185" y="694" text-anchor="middle" fill="#888" font-size="9">deflation dissent</text>

<!-- investor-warren-buffett -->
<circle cx="410" cy="627" r="11" fill="#6366f1"/>
<rect x="398" y="638" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="410" y="671" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Buffett / Graham</text>
<text x="410" y="683" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">investor-warren-buffett</text>
<text x="410" y="694" text-anchor="middle" fill="#888" font-size="9">value + margin of safety</text>

<!-- research-michael-pettis -->
<circle cx="635" cy="627" r="11" fill="#6366f1"/>
<rect x="623" y="638" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="635" y="671" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Pettis</text>
<text x="635" y="683" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">research-michael-pettis</text>
<text x="635" y="694" text-anchor="middle" fill="#888" font-size="9">global imbalances</text>

<!-- ROW 3 (top=718) -->
<!-- research-russell-napier -->
<circle cx="185" cy="731" r="11" fill="#6366f1"/>
<rect x="173" y="742" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="185" y="775" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Russell Napier</text>
<text x="185" y="787" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">research-russell-napier</text>
<text x="185" y="798" text-anchor="middle" fill="#888" font-size="9">financial repression</text>

<!-- research-morgan-housel — NON-VOTING, slate gray -->
<circle cx="410" cy="731" r="11" fill="#94a3b8"/>
<rect x="398" y="742" width="24" height="18" rx="6" fill="#94a3b8"/>
<text x="410" y="775" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Morgan Housel</text>
<text x="410" y="787" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">research-morgan-housel</text>
<text x="410" y="798" text-anchor="middle" fill="#888" font-size="9">behavioral guard · non-voting</text>

<!-- superforecasting -->
<circle cx="635" cy="731" r="11" fill="#6366f1"/>
<rect x="623" y="742" width="24" height="18" rx="6" fill="#6366f1"/>
<text x="635" y="775" text-anchor="middle" fill="#111" font-weight="600" font-size="11">Superforecaster</text>
<text x="635" y="787" text-anchor="middle" fill="#555" font-size="7.5" font-family="monospace">superforecasting</text>
<text x="635" y="798" text-anchor="middle" fill="#888" font-size="9">calibrated probabilities</text>

<!-- Panel → Decide -->
<line x1="410" y1="805" x2="410" y2="814" stroke="#bbb" stroke-width="1.2" marker-end="url(#arr)"/>

<!-- ═══ DECIDE ═══ -->
<rect x="282" y="820" width="256" height="58" rx="8" fill="#6366f1"/>
<text x="410" y="841"  text-anchor="middle" fill="white" font-weight="700" font-size="13">Chair Decision</text>
<text x="410" y="858"  text-anchor="middle" fill="white" font-size="9.5" opacity=".85">crypto-chair · stock-chair</text>
<text x="410" y="872"  text-anchor="middle" fill="white" font-size="8.5" opacity=".65">BUY · HOLD · TRIM · AVOID + tranche plan</text>

<line x1="410" y1="878" x2="410" y2="892" stroke="#bbb" stroke-width="1.2" marker-end="url(#arr)"/>

<!-- ═══ LEDGER ═══ -->
<rect x="296" y="896" width="228" height="40" rx="8" fill="white" stroke="#bbb" stroke-width="1.4" stroke-dasharray="6 3"/>
<text x="410" y="913" text-anchor="middle" fill="#333" font-weight="600">forecast-ledger</text>
<text x="410" y="929" text-anchor="middle" fill="#888" font-size="9">ledger.py · dated row · Brier-score tracked</text>

<!-- Legend -->
<rect x="666" y="820" width="140" height="116" rx="6" fill="white" stroke="#e0e0e0" stroke-width="1"/>
<text x="736" y="838" text-anchor="middle" fill="#888" font-size="9" font-weight="600">LEGEND</text>
<rect x="676" y="846" width="14" height="12" rx="3" fill="#6366f1"/>
<text x="696" y="857" fill="#333" font-size="9">Manager / Chair</text>
<rect x="676" y="864" width="14" height="12" rx="3" fill="white" stroke="#ccc" stroke-width="1"/>
<text x="696" y="875" fill="#333" font-size="9">Data seat (skill name)</text>
<circle cx="683" cy="891" r="6" fill="#6366f1"/>
<text x="696" y="895" fill="#333" font-size="9">Voting analyst</text>
<circle cx="683" cy="909" r="6" fill="#94a3b8"/>
<text x="696" y="913" fill="#333" font-size="9">Non-voting guardrail</text>
<rect x="676" y="921" width="14" height="10" rx="2" fill="none" stroke="#bbb" stroke-width="1.4" stroke-dasharray="4 2"/>
<text x="696" y="930" fill="#333" font-size="9">Logged output</text>
</svg>

| Phase | What happens |
|---|---|
| **Intake** | `research-manager` lists `/.agents/skills/` live, reads each `SKILL.md`, returns a typed routing plan (gather seats, feeds, panel lenses, desk, chair) |
| **Gather** | All selected seats run in parallel — regulatory (13F/13D/Congress), macro (FOMC/CPI), news feeds, onchain, liquidity, derivatives, dip-screener, Polymarket odds |
| **Consolidate** | Manager-selected desk skill (`crypto-research-desk` or `stock-research-desk`) merges raw seat findings into one sourced brief |
| **Panel** | All analyst lenses debate the brief in parallel; Morgan Housel seat is non-voting behavioral guardrail |
| **Decide** | Chair skill (`crypto-chair` / `stock-chair`) synthesizes verdicts + guardrail → portfolio-aware buy/hold/trim/avoid + tranche plan |
| **Ledger** | `ledger.py` appends one dated row per asset with implied bull probability for Brier-score tracking |

---

## Installation

### Prerequisites

- **TradingView Desktop** — required by the `crypto-advisor` skill to pull live chart data (OHLCV, RSI, MACD, Bollinger Bands) via the MCP TradingView server.

  **Install (macOS):**
  ```bash
  brew install --cask tradingview
  ```
  Or download from: https://www.tradingview.com/desktop/

  **Launch with remote debugging enabled** (required every session before running `/crypto-daily` or `crypto-advisor`):
  ```bash
  open -a TradingView --args --remote-debugging-port=9222
  ```

  Wait ~10 seconds for the splash screen to clear, then run your skill. The MCP server connects to port 9222. If `crypto-advisor` reports "CDP connection failed", TradingView is not running with debugging — re-run the launch command above.

  > **Why this is needed:** The `crypto-advisor` skill reads live chart data (price, RSI, MACD, OHLCV bars, Bollinger Bands) directly from your running TradingView Desktop instance via Chrome DevTools Protocol. There is no API key or cloud alternative — the desktop app is the data source.

- **Python 3** with `yfinance` — used by the data-pulling `.py` scripts bundled in `.agents/skills/` (e.g. `dip_screener.py`, `crypto_dip_scanner.py`, `ledger.py`). Install once: `pip install yfinance`.
- **Claude Code ≥ v2.1.154** with Dynamic Workflows enabled (`/config`) — required to run `/hedge-fund-committee-workflow`, `/research-market-workflow`, and the other slash-command workflows.
- **`opencode-drawer-workflows` plugin (v1.6.0+)** — required to run `.workflow.js` files from OpenCode sessions. Provides tools: `workflow`, `workflow_status`, `workflow_stop`, `workflow_save_run`. Install:
  1. Add `"opencode-drawer-workflows"` to the `plugin` array in `~/.config/opencode/opencode.json`
  2. `cd ~/.config/opencode && npm install opencode-drawer-workflows`
  3. Restart OpenCode. Workflow scripts live in `.agents/workflows/` (main: `hedge-fund-committee.workflow.js`).
  4. Run via: `workflow` tool with `script_path: ".agents/workflows/hedge-fund-committee.workflow.js"`

### Skills

Skills live in `.agents/skills/`. Portable specialist skills also live in `skills/` (for example `skills/analyst-trader-joe/`). The governing crypto registry and decision checklist is `.agents/skills/analyst-crypto/`; the stock one is `.agents/skills/analyst-stocks/`. A `.claude/skills` symlink already points at `.agents/skills/`, making every skill in that directory available to Claude Code when you open the repo:

```
.claude/skills -> ../.agents/skills   # already present in the repo
```

To install skills onto another runtime (openclaw, hermes, Cursor):

| Runtime | Command |
|---|---|
| **Claude Code** | `npx skills add dzianisv/financial-advisor-agents` (auto-detected) |
| **openclaw** | `npx skills add dzianisv/financial-advisor-agents --agent openclaw --copy` |
| **hermes** | `npx skills add dzianisv/financial-advisor-agents --agent hermes-agent --copy` |

`--copy` ships the bundled Python scripts alongside each `SKILL.md` (needed for data-pulling skills). Without `--copy`, skills install but the `.py` helpers that pull live prices are absent.


#### Stock skills map

Stock questions route through `analyst-stocks` (Cases A–E), which sends each job to the specialist that owns it and hands every buy / sell back to `financial-advisor`'s proof gate. Lynch work lives in one canonical skill, `analyst-peter-lynch` (this repo, `.agents/skills/analyst-peter-lynch/`, with `scripts/lynch_metrics.py`).

```mermaid
graph TD
    FA[financial-advisor<br/>Proof gate + router] --> AS[analyst-stocks<br/>Hub: Cases A–E + 7-item sell gate]

    AS -->|A: underwater / broken story| TRI[analyst-stocks triage.py<br/>attention only, FY-basis growth]
    TRI --> LYN[analyst-peter-lynch<br/>lynch_metrics.py, PEG guard]
    LYN --> GATE[analyst-stocks sell gate<br/>+ rotation into a stronger name]
    AS -->|B: new entry| LYN
    AS -->|B: timing| TECH[analyst-weinstein / analyse-technical<br/>timing only]
    AS -->|B: dips| DIP[alert-stocks-uptrend<br/>dips / uptrend / deployment]
    AS -->|B/C: leads, UNTESTED| TJ[analyst-trader-joe]
    AS -->|C: market regime| REG[regime-detection]
    AS -->|D: sizing| RISK[risk-desk<br/>TRIM SIZING only]
    AS -->|E: tax / sync| TAX[tax-loss-harvesting + stocks-portfolio]
```

For a filing-only decision on an existing holding, [`stocks-hold-or-sell`](.agents/skills/stocks-hold-or-sell/SKILL.md) combines Lynch and Buffett and returns HOLD, SELL, or WAIT FOR REPORT.

#### Crypto skills map

Crypto questions route through `analyst-crypto`, which sends each job to the sibling that owns it. Shared data rules and fetchers live once in `crypto-defi-yield-data`.

```mermaid
graph TD
    FA[financial-advisor] --> AC[analyst-crypto<br/>Hub: Cases A–E & decisions]

    AC --> SENTRY[crypto-portfolio-sentry<br/>Daily watch, exposure & PnL audit]
    AC --> MGR[crypto-defi-portfolio-manager<br/>Weekly caps & from→to tickets]
    AC --> ALERT[crypto-alert-uptrend<br/>BTC cycle alerts]

    AC --> CORE[crypto-defi-yield-data<br/>Shared Core: live net APY after fees,<br/>pool/vault discovery, Morpho/Fluid/HL/Merkl/T-bill,<br/>multi-chain position lister]
    SENTRY --> CORE
    MGR --> CORE
```

### Workflows (Claude Code only)

Workflow scripts live in `.agents/workflows/`. Symlinks in `.claude/workflows/` register them as slash commands — present in this repo:

```
.claude/workflows/hedge-fund-committee-workflow.js -> ../../.agents/workflows/hedge-fund-committee.workflow.js
.claude/workflows/research-market-workflow.js      -> ../../.agents/workflows/research-market.workflow.js
.claude/workflows/pairwise-eval-workflow.js        -> ../../.agents/workflows/pairwise-eval.workflow.js
.claude/workflows/crypto-advisor-workflow.js       -> ../../.agents/workflows/crypto-advisor.workflow.js
.claude/workflows/multi-lens-quorum-workflow.js    # direct workflow (not a symlink)
.claude/workflows/hierarchy-compare-workflow.js    # direct workflow (not a symlink)
```

To use them from another project, copy to `~/.claude/workflows/`:

```bash
cp financial-advisor-agents/.claude/workflows/*.js ~/.claude/workflows/
```

> On macOS/Linux the symlinks resolve automatically. On Windows, copy the real files from `.agents/workflows/` instead.

---

## Quick Start

### Plain-language (always works)

```
"research whether I should buy ETH, I hold 20% SOL"
"should I trim NVDA — I'm 40% in it"
```

Claude routes to the right workflow and passes your portfolio as args.

### Slash commands

With the repo open in Claude Code, the workflows are available as:

```
/hedge-fund-committee-workflow    ← weekly equity committee → staged buy brief
/research-market-workflow         ← ad-hoc crypto/equity research, trend-discovery screen, or holdings-sweep
/pairwise-eval-workflow           ← blind A/B comparison of two research reports
/multi-lens-quorum-workflow       ← convene N independent analyst lenses on a judgment call
```

### OpenCode workflow execution

OpenCode runs workflow scripts through its installed `workflow` tool from the `opencode-drawer-workflows` plugin. The plugin supplies the workflow primitives used by `.agents/workflows/*.workflow.js`; pass the script and arguments with the Drawers tool schema:

```json
{
  "script_path": ".agents/workflows/research-market.workflow.js",
  "args": {
    "question": "Should I buy BTC today?",
    "portfolio": "no direct BTC",
    "date": "2026-06-17"
  }
}
```

### Explicit Workflow tool form

Use this when you want to pass specific args (ticker, date, portfolio):

**Ad-hoc research — crypto** (`research-market-workflow`):

```js
Workflow({
  scriptPath: "./.agents/workflows/research-market.workflow.js",
  args: {
    question:  "BTC reached 65k from the drop to 61k. I hold 30% in COIN. Should I buy BTC today?",
    portfolio: "~30% of book in COIN (levered crypto-beta proxy); no direct BTC.",
    date:      "2026-06-16",   // required — Date.now() is unavailable in the workflow runtime
    anchor:    ""              // optional seed price; leave "" to let Gather fetch live
  }
})
```

**Ad-hoc research — equity / mixed** (`research-market-workflow`):

```js
Workflow({
  scriptPath: "./.agents/workflows/research-market.workflow.js",
  args: {
    question:  "NVDA pulled back 15% from ATH. I'm 40% concentrated in it. Should I trim?",
    portfolio: "40% NVDA, remainder unspecified. $1M tradfi book, no leverage.",
    date:      "2026-06-16"
    // assets + tickers are extracted from `question` by the manager LLM — no separate ticker arg needed
  }
})
```

**Weekly equity committee** (`hedge-fund-committee-workflow`):

```js
Workflow({
  scriptPath: "./.agents/workflows/hedge-fund-committee.workflow.js",
  args: { date: "2026-06-16" }  // no ticker needed — open-universe discovery
})
// Output: reports/hedge-fund-brief-<date>.md (30-sec read) + reports/hedge-fund-committee-<date>.md (full memo)
```

**Blind A/B comparison of two research reports** (`pairwise-eval-workflow`):

```js
Workflow({
  scriptPath: "./.agents/workflows/pairwise-eval.workflow.js",
  args: {
    a:        "/path/to/iter1.report.md",   // hypothesis: worse (baseline)
    b:        "/path/to/iter2.report.md",   // hypothesis: better (candidate)
    question: "BTC reached 65k from 61k. I hold 30% in COIN. Should I buy today?",
    judges:   5                             // number of blind judges; default 5
  }
})
```

### Output

Each research workflow writes:

- `research/research.crypto.<date>.md` or `research/research.stock.<date>.md` — the full report.
- A dated row in the `forecast-ledger` (`ledger.py`) — tracked for Brier-score grading.

### Deeper docs

| Doc | Purpose |
|---|---|
| `crypto/crypto.goal.md` | Crypto book mission + constraints |
| `crypto/crypto.prd.md` | Feature spec for the crypto workflow |
| `crypto/crypto.tdd.md` | Architecture + wiring diagrams |
| `crypto/eval/IMPROVE-LOOP.md` | How to improve a workflow with pairwise-eval-workflow |

---

## Install once, then just chat

One command installs every skill onto your agent. It auto-detects the host (Claude Code, openclaw, hermes, Cursor, +others), pulls all skills, and wires them in:

```bash
npx skills add dzianisv/financial-advisor-agents
```

That's the whole setup. **You don't run a workflow or type a slash command** — the skills route themselves from what you say. After install, just ask:

```
"Should I buy the dip on BTC today?"          → dip-scanner / analyse-onchain
"What did Buffett just buy?"                   → analyse-smartmoney-13f
"Run the weekly committee."                    → hedge-fund-manager
"What's the market regime right now?"          → regime-detection
"What would Lyn Alden think of this?"          → investor-lyn-alden
"Is there a multi-source convergence signal?"  → alert-smart-money-trades
```

Each skill's description is written as a routing trigger, so the right desk answers the right question with no ceremony.

### Per-runtime install

| Runtime | Command |
|---|---|
| **Claude Code** | `npx skills add dzianisv/financial-advisor-agents` (auto-detected) |
| **openclaw** | `npx skills add dzianisv/financial-advisor-agents --agent openclaw --copy` |
| **hermes** | `npx skills add dzianisv/financial-advisor-agents --agent hermes-agent --copy` |

`--copy` ships the Python helper scripts alongside each `SKILL.md` (needed for the data-pulling skills). For scheduled/proactive operation (daily scans + weekly committee), see [`docs/`](docs/) — `setup-claudecode.md`, `setup-openclaw.md`, `setup-hermes.md`.

### The multi-agent workflows (Claude Code only)

`npx skills add` installs **skills**, not the dynamic [Workflow](https://code.claude.com/docs/en/workflows) scripts (the committee / panel orchestrators). Those are a Claude-Code-native feature — they live in `.claude/workflows/` and Claude Code exposes any `.js` there as a `/<name>` command. Two ways to get them:

```bash
# Option A — clone the repo, open Claude Code in it; the workflows are project /commands
git clone https://github.com/dzianisv/financial-advisor-agents && cd financial-advisor-agents
#   → /hedge-fund-committee-workflow   /research-market-workflow   /pairwise-eval-workflow   /multi-lens-quorum-workflow

# Option B — make them global (available in every project)
cp financial-advisor-agents/.claude/workflows/*.js ~/.claude/workflows/
```

Then run e.g. `/hedge-fund-committee-workflow` or `/research-market-workflow`. (Needs Claude Code ≥ v2.1.154 with Dynamic workflows enabled in `/config`. Workflows are a Claude Code feature — openclaw/hermes use the skills, which orchestrate via their own primitives.)

> Note: some `.claude/workflows/*.js` entries are symlinks to `.agents/workflows/` (they resolve on macOS/Linux; on Windows copy the real files). `multi-lens-quorum-workflow.js` and `hierarchy-compare-workflow.js` are standalone files in `.claude/workflows/` directly.

---

## Two active workstreams

### 1. Stocks / TradFi portfolio workflow

Manages a **~$1M tradfi book** (RSP 70 / GLD 15 / IEF 15 baseline) through an AI-bubble environment. Runs the loop: **regime-detect → scan → committee → human-approve → execute → report**.

Key artifacts:

| Artifact | Purpose |
|---|---|
| [`GOAL.md`](GOAL.md) | Mission + bubble evidence + done/not-done checklist |
| [`strategy/v3`](strategy/v3-bubble-aware-all-weather.md) | Bubble-Aware All-Weather strategy (the recommended allocation) |
| [`docs/prd.md`](docs/prd.md) | Features, cadence, personas |
| [`docs/tdd.md`](docs/tdd.md) | Architecture, wiring diagrams, data contracts |
| [`.agents/workflows/hedge-fund-committee.workflow.js`](.agents/workflows/) | Weekly committee → ranked next-buy memo |

**Status:** fast-tier daily scanners live on openclaw (cron + liveness); weekly committee workflow validated (3 iterations); congress stock-watch wired (`congress/`).

---

### 2. Crypto portfolio workflow

Manages a **~$177k crypto book** with a BTC-as-hurdle filter — only deploy into tokens that pass the 6-point infrastructure value-accrual test (HYPE the current benchmark).

Full spec: [`crypto/`](crypto/) — `crypto.goal.md` · `crypto.prd.md` · `crypto.tdd.md` · `crypto.loop.md`

**Panel architecture:** 5 school-based analyst seats run in parallel per token. Each seat owns its own data source — the technical seat uses TradingView MCP directly; others independently fetch DeFiLlama, F&G index, and news. The orchestrator (`crypto-advisor`) only passes `{ token, price_usd }` — no shared data package.

| Seat | School | Data source |
|---|---|---|
| Trend | Druckenmiller / Carver | TradingView MCP (direct) |
| Value | Graham / Klarman | web_fetch: price history, ATH |
| Quality | Buffett / Fisher | web_fetch: DeFiLlama revenue + TVL |
| Cycle | Dalio / Templeton | web_fetch: F&G index + macro news |
| On-chain | Burniske | web_fetch: DeFiLlama fee distribution |

Full spec: [`docs/crypto-advisor-panel.prd.md`](docs/crypto-advisor-panel.prd.md) · [`docs/crypto-advisor-panel.tdd.md`](docs/crypto-advisor-panel.tdd.md)

**Status:** Panel redesign complete (PRD + TDD shipped). Skill rewrite in progress. G-Eval baseline: 3.5/5 (signal_correctness and source_discipline are the gaps).

---

## Skills

### Workflows (6 total, all in `.claude/workflows/`)

| Slash command | Description |
|---|---|
| `/hedge-fund-committee-workflow` | Find the next stocks to BUY and hand over a STAGED ENTRY plan. Open-universe candidate discovery → panel vote → risk veto → scale-in plan. RECOMMEND-ONLY. |
| `/research-market-workflow` | Unified portfolio-aware research (crypto + equities). LLM manager discovers skills live, decides everything — assets, seats, panel, chair. Pass `question` + optional `portfolio` + `date`. Also: `args.strategy: "trend-discovery"` (prescreen → parallel journalism → non-obvious beneficiary mapping → skeptic filter) and `args.mode: "holdings-sweep"` (full-book ADD/HOLD/TRIM/EXIT review). |
| `/multi-lens-quorum-workflow` | Convene N independent analyst lenses on ONE judgment call; synthesize consensus without averaging away dissent. |
| `/pairwise-eval-workflow` | Blind A/B comparison of two research reports — N position-randomized judges, majority vote. Used in the improve loop. |
| `/hierarchy-compare-workflow` | Runs the same portfolio prompt through multiple analyst-stocks decision hierarchies and blind-scores them /25. |
| `/crypto-advisor-workflow` | Sequential per-token crypto analysis: TradingView data pull → 5-seat quorum → sourced narrative. |

### Data & monitoring

| Skill | Description |
|---|---|
| `analyse-smartmoney-13f` | Watch 13F filings, surface new initiations + cross-fund conviction clusters; dedupes candidates |
| `analyse-smartmoney-ptr` | Congressional stock trades feed |
| `dip-scanner` | Unified equity (S&P 100) + crypto (BTC/ETH/SOL/BNB/AVAX) dip scanner with alerts |
| `dip-tranches-strategy` | Staged entry / tranche sizing for dip entries |
| `feed-fomc` | Fed FOMC calendar, statement, and dot-plot monitor |
| `risk-desk` | Portfolio risk rules and written-trigger discipline check |
| `analyse-smartmoney-polymarket` | Polymarket / Kalshi odds for macro/market events |
| `regime-detection` | Market regime classifier (risk-on / risk-off / transition) |
| `alert-smart-money-trades` | Multi-source convergence signal detector |

### Crypto data

| Skill | Description |
|---|---|
| `crypto-liquidity-data` | Crypto liquidity and ETF flow data seat |
| `crypto-onchain-data` | On-chain valuation data (MVRV-Z, NUPL, etc.) |
| `analyse-smartmoney-positioning` | Derivatives and options positioning data seat |

### News feeds

Per-outlet `feed-*` adapters (CoinDesk, CoinTelegraph, Decrypt, The Block, Bitcoin Magazine,
Coinbase, Bloomberg, FT, WSJ) were consolidated into `read-news` — the single front door that
fetches, normalizes, and dedupes the financial-news pipeline. Remaining standalone feeds:

| Skill | Description |
|---|---|
| `feed-cpi` | CPI release calendar and print monitor |
| `feed-fomc` | Fed FOMC calendar, statement, and dot-plot monitor |
| `read-news` | Unified news front door — fetch + normalize + dedupe all outlets |

### Research desks & chairs

| Skill | Description |
|---|---|
| `crypto-research-desk` | Consolidates crypto gather seats into one sourced brief |
| `stock-research-desk` | Consolidates equity gather seats into one sourced brief |
| `crypto-chair` | Crypto committee chair; portfolio-aware buy/sell decision |
| `stock-chair` | Equity committee chair; portfolio-aware buy/sell decision |
| `research-manager` | Intake/triage desk head; discovers skills live, assembles the research desk for any query |
| `narrative-news` | Consumes `read-news` output → deduped events with priced-in tags |
| `crypto-news-store` | Dedup/state store for crypto news events |

### Analyst lenses (analyst-* / investor-* / research-*)

| Skill | Description |
|---|---|
| `analyse-onchain` | Crypto analyst lens |
| `analyse-systematic-trading` | Systematic/quant trading lens |
| `analyse-technical` | Technical analysis lens |
| `investor-benjamin-graham` | Value investing (Graham) lens |
| `research-lacy-hunt` | Deflationary/rates dissent lens (bear seat) |
| `investor-lyn-alden` | Lyn Alden macro/monetary lens |
| `research-michael-pettis` | Global imbalances / trade lens (Pettis) |
| `research-morgan-housel` | Behavioral/sizing guardrail (non-voting) |
| `investor-ray-dalio` | Macro cycles lens (Dalio) |
| `research-russell-napier` | Credit/financial repression lens (Napier) |
| `investor-stanley-druckenmiller` | Macro momentum lens (Druckenmiller) |
| `investor-warren-buffett` | Business quality / intrinsic value lens (equity only) |
| `stocks-hold-or-sell` | Hold or sell an existing stock: Lynch story + Buffett moat, from filings |
| `analyse-defi` | DeFi on-chain seat (Burniske value-accrual) — DeFiLlama protocol revenue + fee distribution |
| `tradingview-fetch` | Fetches TradingView OHLCV + indicators for a token list, writes to .cache/tradingview/{date}/ |
| `macro-panel` | Multi-thinker macro panel conductor |
| `analyse-fundamental` | Equity fundamentals analysis |
| `superforecasting` | Tetlock-style probabilistic forecasting |

### Portfolio management

| Skill | Description |
|---|---|
| `crypto-defi-portfolio-manager` | DeFi portfolio management |
| `analyst-stocks` | Stock hub/router and decision checklists (Cases A-E) |
| `analyst-crypto` | Crypto hub/router and decision checklists (Cases A-E) |
| `crypto-portfolio-sentry` | Daily DeFi watch, deep protocol-exposure scan, realized-yield history audit |
| `crypto-alert-uptrend` | BTC cycle alerts: KNIFE / INTEREST / CAPITULATION |
| `crypto-defi-yield-data` | Shared core: live net APY after fees, T-bill, pool discovery, vault status, position lister |
| `hedge-fund-manager` | Portfolio-level management and sizing |
| `hedge-strategy-builder` | 3-stage strategy pipeline: generate 3 candidates → backtest (CAGR/Sharpe/DD/win rate) → risk-reward refinement |
| `multi-lens-quorum` | Convene N lenses on a judgment call |
| `portfolio-construction` | Portfolio construction and allocation |
| `rebalancing` | Rebalancing logic |
| `risk-management` | Risk management and position sizing |
| `tax-loss-harvesting` | Tax-loss harvesting |
| `tax-check` | Tax document completeness, IRS Wage & Income Transcript reconciliation, and quarterly estimated-tax safe-harbor checks (works without broker/IRS logins) — see `.agents/skills/tax-check/README.md` |
| `tax-audit` | Pre-delivery gates for any tax verdict or drafted 1040/1040-X: full account-completeness and ownership inventory, line-by-line PDF audit (Form 8606 line 7 vs line 8 backdoor-Roth check), Form 2210 safe-harbor precision, no invented UI paths |
| `tradfi-portfolio-manager` | TradFi portfolio manager skill |
| `trend-following` | Trend-following strategy |

### Evaluation & ops

| Skill | Description |
|---|---|
| `crypto-workflow-eval` | G-Eval harness for crypto workflow quality |
| `forecast-ledger` | Dated forecast log with Brier-score tracking |
| `hedge-fund-committee-eval` | Blind LLM judge for committee run quality |
| `skill-supervisor` | Skill quality supervision |

---

## Smart-money weekly digest (`smart-money-weekly`)

A weekly notify-only digest of smart-money flow: what moved this week among the **top 5 hedge funds' 13F filings** (Berkshire, Bridgewater, Soros, Duquesne, Appaloosa) **plus the largest movers across all 13F filers** (top 3 sellers + top 3 buyers by $ each quarter — the leg that catches a Renaissance or Edgewood the named five miss), **Pelosi (PTR) and Trump (OGE 278-T) trades** plus any other member of Congress with a QQQ trade in the last 45 days, **insider Form 4 buys/sells in QQQ stocks** (including warning flips when the 6-month tally turns a warning on or off), **ARK daily trades** (net ≥ $5M/week per QQQ ticker), and **real-time fund flows / prime-broker exposure** between 13Fs. Movements touching a held ticker are flagged `[HELD]`. It reports only new movements — a week with no movement is silent. On every 13F quarter it renders the who-sold chart (weekly candles, shaded filing window with range/avg close, fund table, insider dots) and attaches it.

It reuses the retrieval rules from `smart-money-signals` (sources, forms, lags, price rules — the canonical copy) and the QQQ universe from `stocks-report`; it does not duplicate them. The gather seats (`analyse-smartmoney-13f`, `analyse-smartmoney-ptr`, `analyse-smartmoney-form4`) do the pulling. The skill is the consolidation layer: it diffs every run against a **state file** and never repeats a movement already reported. The state file is read first and written back every run, even when silent.

### What counts as a movement

- **13F:** a new filing from one of the five, or an add / cut / exit in a QQQ stock in the latest filing. (Moves quarterly — most weeks this leg is silent.) **Largest movers:** once per quarter, top 3 sellers + top 3 buyers by $ across all filers in QQQ stocks.
- **PTR / OGE:** a new Pelosi or Trump trade, or a new trade by another tracked congressman in a QQQ stock. The congress set is re-derived each run (PTR trade in a QQQ stock in the last 45 days).
- **Form 4:** any open-market buy (any size); any open-market sale of $1M+ in the week, or 3+ insiders selling the same name in the week. Form 144 is a plan, not a sale — the digest cites the Form 4. **Warning flip:** a QQQ ticker's 6-month insider warning turning ON (sales ≥ $100M, zero buys) or OFF.
- **ARK:** net weekly flow ≥ $5M in either direction in a QQQ ticker.
- **Flows:** a fresh weekly print (Lipper/EPFR, Goldman prime broker) at a 12-week extreme in tech/semi flows or AI/chip exposure.

### Setting up the weekly job (Muse)

Create a scheduled job, weekly, Monday morning, owned by your portfolio goal, delivering to your stocks chat. The job body is a pointer to the skill — the skill holds the rules, the body holds only the schedule, the state-file path, and the delivery:

```
Read `.agents/skills/smart-money-weekly/SKILL.md` every run and follow it.
State file: <path to your smart-money-weekly-state.md> — read it first,
write it back every run even when silent; never report a movement already in it.
Notify only when at least one movement fires; otherwise silent.
Post the note to this chat and to Telegram via the shared helper
(see below). Suggestions only — never trade, never move money.
```

First run establishes the baseline from the latest filings and reports nothing already in the state file. If the state file is missing mid-run, rebuild it from the latest filings and say so in the run notes.

### Posting to Muse chat + Telegram

- **Muse chat:** the job's delivery chat. Set it when you create the job; the run's note goes there on every movement.
- **Telegram:** create a bot with BotFather and store its token in Bitwarden Secrets Manager (do not paste the token into the skill, the job body, or the repo). A small helper reads the token from Secrets Manager at runtime and posts the note:

```bash
telegram-notify "Bridgewater cut NVDA ~30% to 2.69M sh (Q3 13F, filed Nov 16)"
```

Send `/start` to the bot once from your Telegram account so it knows your chat. Until then the helper prints `no chat id yet` — the job notes `telegram pending /start` in the state file, skips Telegram, and does not fail the run. The bot token never appears in any file the job touches.

---

## Citation Validation Harness

Every `web_fetch` call during narrative analysis is logged and verified after each agent turn. Hallucinated sources (cited but never fetched) are caught **outside the LLM loop** — the agent cannot self-validate past this gate.

### How it works

```
Agent turn
  └─ postToolUse(web_fetch) ──► log-web-fetch.ts
                                  writes {url, success, ts} to /tmp/cc-fetches-{session}.jsonl

Agent finishes turn
  └─ agentStop / Stop ──────► validate-citations.ts
                                  regex-scans last response for [T1]/[T2]/[T3] https:// URLs
                                  diffs against fetch log
                                  cited but not fetched → HALLUCINATED_CITATION
                                  appends to logs/citation-errors.log
                                  warns in UI if failures found
```

### Runtime coverage

| Runtime | Hook config | Events |
|---|---|---|
| **Claude Code** | `.claude/settings.json` | `PostToolUse(web_fetch)` + `Stop` |
| **Copilot CLI** | `.github/hooks/citation-validator.json` | `postToolUse(matcher=web.?fetch)` + `agentStop` |
| **OpenCode** | `.opencode/plugins/citation-validator.ts` | `tool.execute.after` + `session.idle` |

All three runtimes share the same TypeScript scripts in `.claude/hooks/` — payload format is normalized across runtimes (`tool_input.url` for Claude Code, `toolArgs` JSON for Copilot CLI).

### Audit log

Failures append to `logs/citation-errors.log`:
```
2026-06-22T17:30:00Z   session-abc   HALLUCINATED_CITATION   https://coindesk.com/fake-article
```

### Testing

```bash
# Verify hooks are wired (Claude Code)
# Open Claude Code in this repo → /hooks → should show PostToolUse + Stop entries

# Trigger a test turn with a bad citation
# Ask the agent to cite a URL, then check:
tail -f logs/citation-errors.log
```

---

## Deployment targets

Same skills install onto any of:

| Runtime | Scheduling primitive | Notification |
|---|---|---|
| **Claude Code** | `/loop` + Routines + dynamic workflows | terminal / push |
| **openclaw** | `heartbeat` + `HEARTBEAT.md` | Telegram DM |
| **hermes-ai** | hermes scheduler | configured channel |

---

## Repository layout

```
GOAL.md                    # tradfi mission north-star
crypto/                    # crypto workflow spec (goal / prd / tdd / loop)
strategy/                  # v1→v3 strategy evolution; v3 = current recommended allocation
research/                  # cited research notes (AI bubble, crypto, macro, frameworks)
backtests/                 # runnable backtest scripts + cached results
docs/                      # prd / tdd / setup guides (openclaw / claude-code / hermes)
.agents/skills/            # all skill modules (SKILL.md + implementation)
.agents/workflows/         # multi-agent workflow scripts
congress/                  # congressional stock-watch feed
report/                    # generated charts + published write-ups
```

---

## Backtest summary (tradfi v3)

1. **Don't bet the whole $1M on cap-weight S&P/QQQ at CAPE ~41.** 2000-2026 backtest: S&P −55%, QQQ −83%; 2000-2009 was a lost decade.
2. **Selection isn't the edge.** Bottom-up stock-picking doesn't reliably beat a cheap index (backtests + SPIVA).
3. **The edge is structural.** De-concentrated diversification + trend/regime overlay (crisis alpha) + dip-reserve = caps left tail without a market call. → [`strategy/v3`](strategy/v3-bubble-aware-all-weather.md)

Tracking issue: https://github.com/dzianisv/financial-advisor-agents/issues/1
