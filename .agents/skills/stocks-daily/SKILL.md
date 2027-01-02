---
name: stocks-daily
description: "STUB — retired Jan 1, 2027, folded into stocks-report. Its only unique asset, the SWAP table (every BUY/ADD paired with a funding SELL), now lives in stocks-report §'SWAP table — accumulate on weakness, funded by a sell'. Daily stock monitoring and verdicts run through stocks-report. This stub exists only so old links and triggers resolve; it contains no rules."
license: MIT
compatibility: opencode
---

# Stocks Daily — STUB

**This skill is retired (Jan 1, 2027, user's consolidation order).** Do not run a daily monitor from this file and do not add rules here.

- Daily/weekly stock verdicts: **[stocks-report](../stocks-report/SKILL.md)**.
- The SWAP table (funding discipline, buy/sell pairing, HOLD-ONLY exemption, harvest-with-redeploy-target rule): **stocks-report §"SWAP table — accumulate on weakness, funded by a sell"**.
- Notion publishing for stock research stays owned by `analyst-stocks` (panel workflow), as before.

**Not migrated, deliberately:** stocks-daily's Telegram recap wiring (channel id read from `.cache/stocks-daily/telegram.yaml`) and its optional X post. Both were config-gated and no cron job ran this skill; the SWAP section in stocks-report carries a publishing note recording this. The `.cache/stocks-daily/` data paths (positions CSVs) are unchanged — `risk-desk` still defaults to them.
