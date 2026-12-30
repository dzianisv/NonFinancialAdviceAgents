# Concrete calculations and a worked example

Peter Lynch's rules of thumb come from *One Up on Wall Street* and *Beating the Street*. Thresholds
marked **operating rule** are conventions for applying them, not Lynch's numbers. Refresh all figures
before a new analysis; the worked example is historical.

| Check | Formula | Threshold and reading |
|---|---|---|
| P/E | price ÷ EPS | Keep GAAP and adjusted EPS separate. P/E is undefined when EPS ≤ 0. |
| PEG | P/E ÷ long-term EPS growth % | P/E at half the growth rate is very positive, equal to it fairly priced, twice it very negative (*One Up*, Ch. 10 and 13): PEG ≤ 0.5 / ≈ 1 / ≥ 2. Do not use for cyclicals, asset plays or turnarounds without normal earnings. |
| Dividend-adjusted ratio | (long-term EPS growth % + dividend yield %) ÷ P/E | < 1 poor; 1.5 acceptable; ≥ 2 desirable (Ch. 13). |
| Debt factor | debt share = long-term debt ÷ (long-term debt + equity); debt/equity = debt ÷ equity | Lynch described a normal balance sheet as about 25% debt and 75% equity: debt/equity ≈ **0.33**. Below 25% is less leveraged; above it, check maturities and whether the debt is bank debt callable on demand. At ≥ 100% debt share or negative equity, report the amounts instead of a misleading ratio. |
| Cash position | (cash + marketable securities − debt) ÷ shares | State which debt was deducted; net cash > 0 means the business is being bought at a lower effective price: effective price = price − net cash per share. |
| Inventory vs sales | inventory growth % and sales growth %, same year-over-year periods | Inventory growth > sales growth is a warning. Also compare inventory ÷ sales: a rising ratio is the same warning even when both are falling. |
| Dividend payout | dividends ÷ net income; dividends ÷ free cash flow | Operating rule: > 100% of net income means the dividend is not covered by earnings; compare with free cash flow over several years before calling it unsustainable. |
| Cash flow | free cash flow = operating cash flow − capital expenditures; price ÷ cash flow per share | Lynch: 10× cash flow is a reasonable benchmark and 5× is attractive, for businesses with low capital needs (Ch. 13). |
| Banks and S&Ls | equity ÷ total assets | *Beating the Street* (S&L chapters): below 5% is a danger zone, around 5.5–6% average; also track nonperforming and high-risk assets, where Lynch became uneasy above roughly 5–10% of assets. |
| Share count | shares now ÷ shares earlier − 1 | A decline confirms that buybacks actually reduced shares; a rise is dilution. Adjust for splits. |

## Worked example — Coca-Cola (KO), data as of December 29, 2026

Sources: [FY2025 10-K](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm), [Q3 2026 10-Q](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm), [Q3 2025 10-Q](https://www.sec.gov/Archives/edgar/data/21344/000162828025046054/0001628280-25-046054-index.html). Dollars in millions unless per share.

| Check | Calculation | Reading |
|---|---|---|
| Growth | Diluted EPS from [$2.07](https://www.sec.gov/Archives/edgar/data/21344/000002134422000009/0000021344-22-000009-index.html) (FY2019) to [$3.04](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) (FY2025): (3.04 ÷ 2.07)^(1/6) − 1 = **6.6%** per year. | Stable mature business; earnings growth is below the typical stalwart 10–12% and above a slow grower's 2–4%. Classify by the whole record, not one year. |
| Inventory vs sales | Nine months: inventory [4,802](https://www.sec.gov/Archives/edgar/data/21344/000162828025046054/0001628280-25-046054-index.html) → [4,410](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) = **−8.2%**; net sales [36,119](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) → [39,232](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) = **+8.6%**. | Pass: sales grew while inventory fell. |
| Debt factor | Long-term debt [36,623](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) ÷ (36,623 + equity [37,372](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm)) = **49.5%**. Including current maturities [4,923](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) and loans [73](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm), total debt = 41,619 and net debt after cash and cash equivalents [13,454](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) and short-term investments [231](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) = **27,934**. | More leveraged than Lynch's 25/75 benchmark. Check maturities; leverage alone does not make the story broken. |
| Cash flow and dividend | FY2025 free cash flow = [7,408](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) − [2,112](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) = **5,296**. Dividends [8,779](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) ÷ net income [13,107](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) = **67.0%**; free cash flow ÷ dividends = **0.60×**. | Earnings covered the dividend, but that year's free cash flow did not. The 10-K shows operating assets and liabilities used [7,208](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm); check whether this persists. |
| Valuation | [Price $94.70](https://finance.yahoo.com/quote/KO/) on December 29, 2026. Trailing EPS = [3.04](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm) + [2.86](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) − [2.51](https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm) = **3.39**. P/E = 94.70 ÷ 3.39 = **27.9**. PEG using the 6.6% historical growth = **4.2**. | Expensive on historical growth. This argues against paying today's price for a new purchase; it does not by itself show that the business story is broken. |

Result of the Lynch check: the operating story above is intact on sales and inventory, while leverage,
valuation and one year of weak free-cash-flow dividend coverage need monitoring.
