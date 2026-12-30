---
name: analyst-seekingalpha
description: Moved. Seeking Alpha due diligence now lives in the read-news skill, section "Analyst articles", which gathers FT, WSJ and Seeking Alpha articles for given tickers in one command and produces one weighted BUY / HOLD / SELL verdict. This stub only points there.
---

# Seeking Alpha → read-news

This skill was merged into [`read-news`](../read-news/SKILL.md). Use that skill instead.

- **Gather:** `bun .agents/skills/read-news/scripts/read_news.ts --assets <TICKERS> --equities-only --days 90` returns `articles_by_asset` with Seeking Alpha analysis/news (author included) plus FT and WSJ items.
- **Read and weigh:** follow read-news → "Analyst articles: FT, WSJ and Seeking Alpha for given tickers" for full-text vs preview handling, one-line argument per author, filing check, TipRanks track-record weights, and ONE weighted BUY / HOLD / SELL verdict naming who tipped it (score formula is a cross-check only).

Supporting evidence only; it never decides a buy or sell alone.
