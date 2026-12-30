import { test, expect } from "bun:test";
import { buildSeekingAlphaUrl, parseSeekingAlphaRss, shortCompanyName } from "./seekingalpha";

const RSS = `<?xml version="1.0"?>
<rss xmlns:sa="https://seekingalpha.com/api/1.0" version="2.0"><channel>
<title>NIKE, Inc. - News and Analysis on Seeking Alpha</title>
<item>
  <title>Nike: Valuation Shoe Now Fits (Rating Upgrade)</title>
  <link>https://seekingalpha.com/article/4980896-nike-valuation-shoe-now-fits?source=feed_symbol_NKE</link>
  <guid isPermaLink="false">https://seekingalpha.com/Article:4980896</guid>
  <pubDate>Tue, 29 Dec 2026 12:11:59 -0500</pubDate>
  <sa:author_name>Paul Franke</sa:author_name>
  <sa:stock><sa:symbol>NKE</sa:symbol><sa:company_name>NIKE, Inc.</sa:company_name></sa:stock>
</item>
<item>
  <title>Nike declines 6% following fiscal Q2 results</title>
  <link>https://seekingalpha.com/symbol/NKE/news?source=feed_symbol_NKE</link>
  <guid isPermaLink="false">https://seekingalpha.com/MarketCurrent:4686001</guid>
  <pubDate>Fri, 18 Dec 2026 10:00:00 -0500</pubDate>
  <sa:author_name>SA News</sa:author_name>
  <sa:stock><sa:symbol>NKE</sa:symbol><sa:company_name>NIKE, Inc.</sa:company_name></sa:stock>
</item>
<item>
  <title>Nike to freeze hiring</title>
  <link>https://seekingalpha.com/symbol/NKE/news?source=feed_symbol_NKE</link>
  <guid isPermaLink="false">https://seekingalpha.com/MarketCurrent:4686002</guid>
  <pubDate>Fri, 18 Dec 2026 09:00:00 -0500</pubDate>
  <sa:author_name>Amy Thielen</sa:author_name>
</item>
<item>
  <title>NIKE, Inc. (NKE) Q2 2027 Earnings Call Transcript</title>
  <link>https://seekingalpha.com/article/4978827-nike-q2-2027-earnings-call-transcript?source=feed_symbol_NKE</link>
  <guid isPermaLink="false">https://seekingalpha.com/Article:4978827</guid>
  <pubDate>Thu, 17 Dec 2026 17:00:00 -0500</pubDate>
  <sa:author_name>SA Transcripts</sa:author_name>
</item>
</channel></rss>`;

test("buildSeekingAlphaUrl uppercases the symbol", () => {
  expect(buildSeekingAlphaUrl("nke")).toBe("https://seekingalpha.com/api/sa/combined/NKE.xml");
});

test("parseSeekingAlphaRss classifies analysis, news and transcripts and keeps authors", () => {
  const { articles, companyName } = parseSeekingAlphaRss(RSS, "NKE");
  expect(articles.length).toBe(4);
  expect(companyName).toBe("NIKE, Inc.");
  expect(articles[0].tags).toContain("sa-analysis");
  expect(articles[0].url).toBe("https://seekingalpha.com/article/4980896-nike-valuation-shoe-now-fits");
  expect(articles[0].tags).toContain("author:Paul Franke");
  expect(articles[0].assets).toEqual(["NKE"]);
  expect(articles[1].tags).toContain("sa-news");
  expect(articles[3].tags).toContain("sa-transcript");
});

test("news items get distinct permalinks so URL dedup keeps each one", () => {
  const { articles } = parseSeekingAlphaRss(RSS, "NKE");
  expect(articles[1].url).toBe("https://seekingalpha.com/news/4686001");
  expect(articles[2].url).toBe("https://seekingalpha.com/news/4686002");
});

test("feed carries no article text, and says so", () => {
  const { articles } = parseSeekingAlphaRss(RSS, "NKE");
  for (const a of articles) {
    expect(a.body).toBeNull();
    expect(a.summary.startsWith("[UNAVAILABLE")).toBe(true);
  }
});

test("shortCompanyName strips legal suffixes and title-cases all-caps names", () => {
  expect(shortCompanyName("NIKE, Inc.")).toBe("Nike");
  expect(shortCompanyName("American Airlines Group Inc.")).toBe("American Airlines");
  expect(shortCompanyName("Conagra Brands, Inc.")).toBe("Conagra Brands");
  expect(shortCompanyName(null)).toBeNull();
});
