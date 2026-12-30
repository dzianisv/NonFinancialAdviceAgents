/**
 * seekingalpha.ts — Seeking Alpha per-asset adapter (keyless RSS).
 *
 * Per-ticker feed: `https://seekingalpha.com/api/sa/combined/<TICKER>.xml` (public, no login).
 * It mixes contributor ANALYSIS articles (`/article/<id>-...` links) with SA NEWS items
 * (`MarketCurrent:<id>` guids whose <link> is only the generic symbol news page). News items get
 * the stable permalink `https://seekingalpha.com/news/<id>` built from the guid so each item has
 * its own URL (the generic page URL would collapse every news item into one under URL dedup).
 *
 * The feed carries title, date, author and tagged symbols, but NO article text: `summary` is an
 * honest "[UNAVAILABLE - ...]" marker and `body` is always null. Full text needs a signed-in
 * browser (free accounts still see most articles locked behind Premium; never bypass a paywall).
 *
 * Also usable: `https://seekingalpha.com/feed.xml` (all articles) and
 * `https://seekingalpha.com/market_currents.xml` (breaking news) — global firehoses, not wired
 * by default. `/api/sa/symbol/<T>/analysis.xml` and `/symbol/<T>/analysis` return 403 to curl.
 *
 * Crypto tickers use the `-USD` form on Seeking Alpha (BTC-USD).
 */

import type { Article } from "../types";
import { stripHtml, toISO } from "../types";

const UA =
  "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36";

export function buildSeekingAlphaUrl(symbol: string): string {
  return `https://seekingalpha.com/api/sa/combined/${encodeURIComponent(symbol.toUpperCase())}.xml`;
}

export interface SeekingAlphaParse {
  articles: Article[];
  /** Company name Seeking Alpha uses for the requested symbol, if the feed names it. */
  companyName: string | null;
}

function decodeEntities(s: string): string {
  return s
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(parseInt(d, 10)))
    .replace(/&amp;/g, "&")
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">");
}

/** Parse the combined per-symbol RSS. Pure — no network. */
export function parseSeekingAlphaRss(xml: string, symbol: string): SeekingAlphaParse {
  const upper = symbol.toUpperCase();
  const articles: Article[] = [];
  let companyName: string | null = null;
  const blocks = xml.match(/<item[\s>][\s\S]*?<\/item>/gi) || [];

  for (const block of blocks) {
    const tag = (name: string): string => {
      const m = block.match(new RegExp(`<${name}[^>]*>([\\s\\S]*?)</${name}>`, "i"));
      if (!m) return "";
      const cdata = m[1].match(/<!\[CDATA\[([\s\S]*?)\]\]>/);
      return decodeEntities((cdata ? cdata[1] : m[1]).trim());
    };
    const title = stripHtml(tag("title"));
    if (!title) continue;
    let link = tag("link").replace(/\s+/g, "");
    const guid = tag("guid");
    const author = tag("sa:author_name");
    const pub = tag("pubDate");

    const stocks: Array<[string, string]> = [];
    for (const m of block.matchAll(
      /<sa:symbol>([\s\S]*?)<\/sa:symbol>\s*<sa:company_name>([\s\S]*?)<\/sa:company_name>/gi,
    )) {
      stocks.push([decodeEntities(m[1].trim()).toUpperCase(), decodeEntities(m[2].trim())]);
    }
    for (const [s, n] of stocks) if (s === upper && !companyName) companyName = n;

    const mc = guid.match(/MarketCurrent:(\d+)/i);
    const isArticle = /seekingalpha\.com\/article\//i.test(link);
    let kind: string;
    if (isArticle) {
      kind = /transcript/i.test(title) ? "sa-transcript" : "sa-analysis";
      link = link.split("?")[0];
    } else if (mc) {
      kind = "sa-news";
      link = `https://seekingalpha.com/news/${mc[1]}`;
    } else {
      kind = "sa-other";
      link = link.split("?")[0] || guid;
    }
    if (!link) continue;

    const tags = [kind];
    if (author) tags.push(`author:${author}`);
    for (const [s] of stocks) if (!s.includes(":")) tags.push(`symbol:${s}`);

    articles.push({
      source: "seekingalpha",
      url: link,
      title,
      summary: "[UNAVAILABLE - Seeking Alpha feed carries no article text; open the article]",
      body: null,
      published_at: toISO(pub),
      lang: "en",
      tags,
      assets: [upper],
    });
  }
  return { articles, companyName };
}

export async function fetchSeekingAlpha(
  symbol: string,
): Promise<{ source: string; articles: Article[]; errors: string[]; companyName: string | null }> {
  const errors: string[] = [];
  const url = buildSeekingAlphaUrl(symbol);
  let xml: string;
  try {
    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), 15_000);
    const res = await fetch(url, {
      headers: { "User-Agent": UA, Accept: "application/rss+xml, application/xml, text/xml, */*" },
      signal: ac.signal,
    });
    clearTimeout(timer);
    if (!res.ok) {
      errors.push(`seekingalpha: HTTP ${res.status} for ${symbol}`);
      return { source: "seekingalpha", articles: [], errors, companyName: null };
    }
    xml = await res.text();
  } catch (e) {
    errors.push(`seekingalpha ${symbol}: ${e instanceof Error ? e.message : String(e)}`);
    return { source: "seekingalpha", articles: [], errors, companyName: null };
  }
  if (!/<rss[\s>]/i.test(xml)) {
    errors.push(`seekingalpha: non-RSS response for ${symbol} (blocked?)`);
    return { source: "seekingalpha", articles: [], errors, companyName: null };
  }
  const { articles, companyName } = parseSeekingAlphaRss(xml, symbol);
  return { source: "seekingalpha", articles, errors, companyName };
}

/** Short company name for headline matching: "NIKE, Inc." -> "Nike"; "Conagra Brands, Inc." -> "Conagra Brands". */
export function shortCompanyName(name: string | null): string | null {
  if (!name) return null;
  let n = name
    .replace(/[,.]?\s+(Inc|Incorporated|Corp|Corporation|Co|Company|plc|Ltd|Limited|Group|Holdings?|N\.V|S\.A|AG)\b\.?/gi, "")
    .replace(/[,.]+$/, "")
    .trim();
  if (n.length < 3) return null;
  if (n === n.toUpperCase()) n = n[0] + n.slice(1).toLowerCase();
  return n;
}
