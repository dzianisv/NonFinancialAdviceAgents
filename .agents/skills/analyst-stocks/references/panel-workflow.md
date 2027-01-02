# Optional stock panel

Supporting procedure for workflows that still request a multi-seat panel, such as research-market holdings sweeps, and hierarchy comparisons. Normal stock questions follow [analyst-stocks](../SKILL.md). This is not a separate skill. Panel output is supporting analysis; every verdict still passes [analyst-stocks](../SKILL.md) and the [financial-advisor proof gate](../../financial-advisor/SKILL.md). Stocks only; crypto routes to analyst-crypto.

## Procedure

1. For several tickers, follow [Execution: one isolated worker per ticker](../../stocks-report/SKILL.md#hold-or-sell-review-of-losing-positions).
2. Screen every name: write a JSON input such as {"symbol": "AVGO", "period": "1y"} for each ticker, run python3 .agents/skills/analyst-stocks/scripts/fundamentals.py <ticker.json>, then run python3 .agents/skills/analyst-stocks/scripts/triage.py .cache/analyst-stocks/fundamentals --positions <positions.csv>. The positions file uses Position,MarketValue,Unrealized_PnL. Triage emits only REVIEW_NOW, REVIEW, or NO_ACTION. **No script may emit a verdict.** Prioritize REVIEW_NOW; when there are more than 12 names, run the full panel on the highest-priority names (about 10) and give the rest a one-line screen.
3. Gather live company filings, news from read-news, prices, and smart-money data with python3 .agents/skills/analyst-stocks/scripts/smartmoney.py <TICKER> --days 120 --json. Name every missing source. 13F is due 45 calendar days after quarter end; it can corroborate newer disclosures but never originates a sell.
4. Apply the verbatim prompts in [seat-prompts.md](seat-prompts.md) to each company one at a time within its worker.
5. Use [panel hierarchy](hierarchies/panel.md) by default, or the requested file in [hierarchies/](hierarchies/) when the caller specifies one. Route ETFs to financial-advisor or tradfi-portfolio-manager; report whether each ETF looks fair, undervalued, or extended, and say when only trend data was available.
6. Return per-name results, a short narrative, the SOURCES & DATA appendix, and the recap and setup alerts below. Publish only as described below.

## SELL ORIGINATION RULE

**Only a thesis seat may originate a sell.** A TRIM or EXIT is valid only if at least one of

| Seat | What counts as thesis impairment |
|---|---|
| **Fundamentals** (Buffett lens) | deteriorating unit economics, margin compression, EPS/FCF decline, balance-sheet stress, ROIC below cost of capital, accounting red flags |
| **Narrative / business** (Alden lens) | the reason you own it stopped being true — end-market gone, competitive moat breached, regulatory kill-shot, product/roadmap failure, management credibility loss |
| **Smart-money / flows** | insiders selling on Form 4 (open-market S, not 10b5-1 auto), a 13D/G exit, sustained short-interest build with a stated reason, sponsor/anchor distribution |

finds the **thesis impaired** AND states the evidence (a number, a filing, a URL, a dated event).

**Technicals may NOT originate or decide a sell.** Price is demoted to exactly two roles:

1. **Execution timing** — *after* a thesis seat has called impairment, the technical seat says when and how
   to exit (levels, liquidity, scale-out path). It answers "how", never "whether".
2. **A stated hard stop** — a pre-declared, pure risk-control level, printed as a number in advance. A stop
   firing is a risk action, not a thesis conclusion; it must be labeled as such.

**A technical break with no thesis impairment produces `WATCH` + an armed alert. Never a sell.** This is
what the old rule 3 got wrong: MRVL received a TRIM for being "expensive + in an uptrend" — a multiple and a
moving average, no seat, no evidence. That output was removed, not re-tuned.

**How this is enforced mechanically.** Every `triage.py` finding carries a `class` and a
`may_originate_sell` boolean:

```
class THESIS  → may_originate_sell: true  when FIRED  (fundamentals deterioration)
class PRICE   → may_originate_sell: false ALWAYS      (trend break, drawdown, RSI, valuation multiple)
class RISK    → may_originate_sell: false             (concentration → a SIZING action, not a thesis sell)
class DATA    → may_originate_sell: false             (integrity/missingness → escalates attention only)
```

`record["sell_origination_eligible"]` lists the codes that *could* support a sell. **If that list is empty,
no TRIM/EXIT may be printed for that name under any hierarchy, by any seat, for any reason** — the correct
output is WATCH plus an armed alert. And even when it is non-empty, triage has only established that a
thesis question exists; the seat must still do the work and state the evidence.

**Concentration is the one non-thesis reason to reduce**, and it must be labeled `TRIM (SIZING)` with the
weight number, never dressed up as a thesis call.

---

## Sources & data provenance appendix (MANDATORY — always print)

After the signal table, ALWAYS print a consolidated **SOURCES & DATA** block so every news claim and
market-data point is traceable. Aggregate from every seat that fetched:

1. **News / narrative sources** — every URL the narrative seat web_fetched OR got from the feed scripts
   (`feeds/wsj.ts`, `feeds/ft.ts`, `read_news.ts`). One per line: `[Tn] https://url (date) — "verbatim teaser/quote"`.
2. **Smart-money / filing sources** — the `scripts/smartmoney.py` JSON plus every URL the seat additionally
   web_fetched. Print each source with its STATUS and its LAG. A source that
   was unreachable is listed **by name with the reason** (`Form 4: MISSING (EDGAR HTTP 503)`) — never
   omitted and never collapsed into a bare `INSUFFICIENT_DATA`. The 13F staleness line is mandatory whenever
   13F is cited at all. One
   per line.
3. **Sell-side / analyst-consensus sources** — every analyst-page URL the sell-side seat actually
   web_fetched (Yahoo Finance analysis tab, StockAnalysis.com forecast, TipRanks, MarketBeat, Zacks,
   Morningstar, Nasdaq analyst-research, Finviz, WSJ research-ratings). One per line. If the seat returned
   `INSUFFICIENT_DATA`, list it here explicitly rather than omitting it.
4. **Market-data provenance** — state the origin of prices/indicators/fundamentals: `fundamentals.py
   (yfinance) per ticker: {tickers run}` and `Technicals: TradingView studies RSI/BB/MACD/Volume` (or, in
   DEGRADED_TECH mode: `Technicals: DEGRADED — MA levels from fundamentals.py only, no TradingView`).
5. If any seat returned `INSUFFICIENT DATA`, list it here explicitly rather than omitting it.

Format:
```
SOURCES & DATA — {DATE}
News ({n}):
  [T1] https://... (date) — "verbatim teaser"
  ...
Filings/flows ({n}):
  https://...
Sell-side / analyst pages ({n}):
  https://... (date) — "verbatim figure or quote"
Market data:
  fundamentals.py (yfinance): {tickers}
  Technicals: {TradingView studies | DEGRADED MA-only}
```

Never print a verdict that depends on a source you cannot list here. No source listed = remove the claim.
Required in BOTH normal and DEGRADED_TECH mode.

---

## High-confidence recap + setup-alerts table (MANDATORY — final output, print LAST)

End EVERY run with these two tables so the user sees the actionable subset at a glance.

**RECAP — high-confidence only.** Include ONLY decisions with conviction ≥ 4/5 (or, for a holdings review,
the unambiguous ADD / EXIT calls). Drop everything WATCH-without-a-trigger, NEUTRAL, or conviction ≤ 3 —
those live in the full table above. If nothing clears the bar, print "No high-confidence actions today — all
names are WATCH (see table above)" rather than padding the list.

```
RECAP — high-confidence ({DATE})
Asset   Action            Why (one line, plain English)
-----   ------            -----------------------------
{TICK}  BUY/ADD/EXIT/TRIM {≤12-word plain-English reason}
...
```

**SETUP ALERTS — buy/sell only when a condition fires.** Every
WATCH/WAIT name with a *defined, falsifiable* trigger (a price reclaim, a level, an indicator like RSI, or a
dated earnings catalyst) goes here — not as a buy-now. State the exact condition and the action it unlocks.
Register alerts through the `mkt` skill only when the user or the calling workflow has authorized them.

Only include a WATCH/WAIT name when its trigger is concrete and falsifiable. Otherwise list it as "no trigger, not armed".

## Optional Notion publishing configuration

Notion publishing is **opt-in**. The target lives in `.cache/analyst-stocks/notion.yaml`:

```yaml
page_url: "https://app.notion.com/p/..."
page_id: "<32-char hex id>"
```

Read `page_id` at publish time — never hardcode it here. If the file is missing OR `page_id` is
empty, **skip publishing silently** and finish the run; absence is not an error.

---

## Publishing to Notion

This skill is the **single owner** of Notion publishing for stock research. (The retired `stocks-daily` skill used to delegate here; it was folded into stocks-report on Jan 1, 2027.)
Publishing is opt-in and silent-skip — never fail the run because of it.

1. **Read the publish target:**
   ```sh
   PAGE_ID=$(grep '^page_id:' .cache/analyst-stocks/notion.yaml 2>/dev/null | sed -E 's/.*"([a-f0-9]+)".*/\1/')
   ```
   If `.cache/analyst-stocks/notion.yaml` is missing OR `PAGE_ID` is empty → **skip silently** and finish
   the run (do NOT stop, do NOT warn).
2. **Load Notion tools via ToolSearch:**
   `select:mcp__claude_ai_Notion__notion-create-pages,mcp__claude_ai_Notion__notion-fetch`
3. **Save to local file** (always — even if `PAGE_ID` is empty):
   - Filename: `YYYY-MM-DD <narrative>.md` — same title that would be used for Notion.
   - Path: `.cache/analyst-stocks/research/<title>.md`
   ```bash
   mkdir -p .cache/analyst-stocks/research
   # TITLE = computed title string, e.g. "2026-06-26 AI-bubble derisking — rotate to healthcare"
   # CONTENT = full report markdown (top recap + per-stock + sources + setup-alerts)
   python3 -c "
   import sys
   title, content = sys.argv[1], sys.argv[2]
   open(f'.cache/analyst-stocks/research/{title}.md', 'w').write(content)
   " "$TITLE" "$CONTENT"
   ```
4. **Create a NEW child page under `PAGE_ID`** (only if `PAGE_ID` non-empty):
   - **Title format `YYYY-MM-DD <narrative>`** — run date + a short narrative descriptor of the dominant
     theme (e.g. `2026-06-26 AI-bubble derisking — rotate to healthcare/defense`). Not a generic title.
   - Content: the full run output as Notion-flavored Markdown — the 2–3 sentence TOP RECAP first, then the narrative, the per-name decision tables, the SOURCES SOURCES & DATA appendix DATA appendix,
    and the high-confidence RECAP + SETUP ALERTS. Use real Notion table blocks, not
     code-fenced text.
5. On any Notion error, report it and **continue** — never fail the run because publishing failed.
6. Print: `✅ Saved: .cache/analyst-stocks/research/<title>.md` and (if published) the Notion page URL.

---
