# Quality in a dip — does quality ranking beat dip alone?

Run Dec 17, 2026. Question: on Dec 16 MSFT/TSM were ranked first among
−20..−35% names on earnings quality, asserted as risk control.
knife-stack showed safety *filters* hurt the median; it never tested
*ranking* within dip entries, growth/margin/balance-sheet specifically,
or the left tail. This suite tests all three.

## Verdict

**Quality ranking does not cut the left tail out-of-sample. NOT
SUPPORTED, and the reason matters more than the label.**

- OOS (2022–2026), −20% dip entries: the top quality tercile had a
  *higher* knife rate than the bottom (13.8%, n=109 vs 6.6%, n=76 —
  reaching −50% of the entry high within 252d), a worse worst decile
  at 252d (−31.2% vs +4.1%), and a much deeper median max drawdown
  after entry (−16.1% vs −5.6%; cluster-bootstrap P(top shallower) =
  0.001). By the pre-registered rule, top knife ≥ bottom = NOT
  SUPPORTED.
- The reversal is one regime. In-sample (2014–2021) quality cut the
  tail cleanly: knife 1.0% vs 8.8%, cluster P = 0.977. OOS ex-2022 it
  still does: 4.5% (n=66) vs 9.1% (n=44). In 2022 alone it inverted
  violently: **27.9% of top-tercile dip entries went to −50%, vs 3.1%
  of bottom-tercile ones.** The 2022 knives are NVDA, META, AMZN, ADBE
  — growing, profitable, net-cash businesses whose *multiple* was
  being repriced. Quality protects against the business breaking. It
  does nothing when the risk is the price paid for growth, and in this
  universe the top tercile *is* the expensive-growth tercile.
- Median: quality doesn't raise it OOS either. Top tercile 252d median
  +12.4% vs +24.8% for all dip entries and +22.7% bottom — FAIL vs
  random-day entry at 252d (P=0.0001), INCONCLUSIVE at 63/126d, while
  the bottom tercile PASSes at all three horizons. Mean reversion is
  stronger in beaten-down junk, which is exactly what knife-stack saw
  from the filter side.

The one place quality looks useful is the subset that actually governed
the Dec 16 call: **credit widening**. There the top tercile's 126d
median is +33.3% (n=59) vs +23.2% for all widening entries and +22.2%
bottom, and its knife rate is lower (3.9% vs 6.1%). But cluster P for
top median > bottom is 0.876, short of 0.95, and its worst decile is
still worse than the bottom tercile's (−3.5% vs +11.0% at 126d). So in
widening, quality ranking is a plausible median tilt, unproven, and it
is not tail insurance in any subset tested OOS.

Practical reading: ranking MSFT/TSM first on quality may still be right
for other reasons (the widening median tilt, business durability over
years), but "quality = risk control" is not a claim this data supports.
If the selloff is a 2022-style multiple compression, quality names are
where the knives are.

## Method

Pre-registration (hypothesis, composite, cutoffs, verdict rules) is in
the `test.py` docstring, written before the first run.

- Entry reused verbatim from dip-regime-gates/knife-stack: first daily
  close at/below −20% of the trailing 252-day closing high, buy the
  crossing close, 5 bps cost, same 30-name universe, 2014–2026.
  Re-crossings count (house convention); a 126-day episode-dedup
  sensitivity and episode-cluster bootstraps handle the clustering.
  Widening = HYG/LQD 21d change < 0 at entry (proxy, labeled proxy).
- Point-in-time financials from SEC EDGAR companyfacts: filing date ≤
  entry, latest value known at entry per period, Q4 derived as annual
  minus three quarters when the 10-K reports no quarter. Features:
  latest-quarter revenue YoY, latest-quarter diluted EPS YoY, TTM net
  margin, (cash + short-term investments − total debt)/TTM revenue
  (undefined for JPM/BAC/GS), and trailing P/E vs the median of own
  monthly P/E over the prior 5 years (traded price reconstructed from
  splits; NaN within 400d after a split). Spot check: MSFT 2022-04-26
  entry reads quarter ended 2022-03-31, revenue +18.4%, margin 37.6% —
  correct as filed.
- **Guide-raise: UNTESTABLE** with free data. No point-in-time guidance
  database exists free, and hand-parsing inconsistent 8-K guidance text
  after seeing outcomes would be researcher degrees of freedom.
- Composite = mean of IS-empirical-CDF percentiles of the first four
  features (≥3 required; P/E is valuation, kept as a separate leg).
  Tercile cutoffs from IS features only (0.405/0.586), frozen before
  OOS. IS < 2022, OOS ≥ 2022, IS entries whose window crosses into OOS
  purged per horizon. 252d outcomes require the full window.
- Benchmarks: same-stock random-day (10,000-resample bootstrap,
  stratified by ticker), equal-weight buy-and-hold, VOO. Top-vs-bottom
  differences use a cluster bootstrap over 126d episodes.
- Trial count N = 136 configurations scored. No winner was selected
  from the legs — only the pre-registered composite carries a verdict,
  and any single leg that looks good among 136 is context.

## Results

Random-day medians: IS 63d +4.7% / 126d +8.8% / 252d +17.2%; OOS +3.6%
/ +8.2% / +17.1%.

### OOS (headline), all −20% entries

| Group | n | 63d med (P, verdict) | 126d med (P) | 252d med (P) | 252d p10 | Knife | MaxDD med / p10 |
|---|---|---|---|---|---|---|---|
| All | 370 | +8.0% (1.00 PASS) | +15.0% (1.00 PASS) | +24.8% (0.91 INCONC) | −21.7% | 8.9% (291) | −9.2 / −33.2 |
| **Top quality** | 158 | +7.7% (0.90 INCONC) | +15.9% (0.86 INCONC) | +12.4% (0.00 FAIL) | **−31.2%** | **13.8% (109)** | **−16.1 / −45.2** |
| Mid | 126 | +7.0% | +13.6% | +29.4% | +1.5% | 5.8% (104) | −6.7 / −25.0 |
| Bottom | 82 | +9.9% (1.00 PASS) | +14.7% (1.00 PASS) | +22.7% (0.99 PASS) | +4.1% | 6.6% (76) | −5.6 / −32.5 |

Cluster P (top better than bottom): median 0.29/0.58/0.25 at
63/126/252d; worst decile 0.22/0.26/0.08; knife 0.19; max drawdown
0.001. Every tail measure points the wrong way.

### IS (context — where the intuition came from)

| Group | n | 63d med | 126d med | 252d med | 252d p10 | Knife | MaxDD med |
|---|---|---|---|---|---|---|---|
| All | 348 | +12.6% | +18.0% | +34.7% | −2.5% | 3.6% (331) | −8.6 |
| Top | 107 | +17.2% | +22.8% | +36.6% | −0.8% | 1.0% (98) | −10.1 |
| Bottom | 107 | +5.8% | +19.6% | +36.1% | −3.6% | 8.8% (102) | −11.3 |

IS cluster P(top knife < bottom) = 0.977, P(63d median higher) = 0.976.
The rule was real in-sample and still failed OOS — a regime break, not
noise in one cell.

### OOS credit-widening subset (the Dec 16 condition)

| Group | n | 63d med | 126d med (P vs random) | 252d med | 126d p10 | Knife | MaxDD med |
|---|---|---|---|---|---|---|---|
| All widening | 165 | +13.8% | +23.2% (1.00 PASS) | +36.4% | −0.1% | 3.8% (131) | −5.7 |
| Top | 73 | +17.2% | +33.3% (1.00 PASS) | +38.1% | −3.5% | 3.9% (51) | −11.9 |
| Bottom | 35 | +13.3% | +22.2% (1.00 PASS) | +36.4% | +11.0% | 6.1% (33) | −3.1 |

Widening itself does the heavy lifting (dip-regime-gates again: knife
3.8% vs 8.9% for all OOS entries). Quality inside it adds median,
maybe (cluster P 0.876 at 126d, 0.50 at 252d), and subtracts tail
comfort (maxDD P = 0.02).

### Episode dedup (first entry per 126d episode)

Same story, so clustering isn't the artifact: OOS top knife 9.7%
(n=31) vs bottom 4.8% (n=21), top 252d median +13.9% FAIL vs bottom
+36.4% PASS; IS top knife 3.2% vs bottom 14.8%.

### Single legs, OOS (context only, N=136 trials)

| Leg | Yes: n, 252d med, knife | No: n, 252d med, knife |
|---|---|---|
| Revenue growth >10% | 205, +27.7%, 12.0% | 162, +22.2%, 5.8% |
| Revenue growth >20% | 107, +34.9%, 13.6% | 260, +22.5%, 7.6% |
| EPS growth positive | 251, +27.5%, 9.7% | 116, +17.8%, 7.7% |
| Net margin ≥15% | 226, +25.1%, 9.4% | 140, +20.9%, 8.5% |
| Net cash | 115, +13.6%, **17.7%** | 190, +29.8%, 6.2% |
| P/E below own 5y median | 218, +17.0%, 7.4% | 107, +29.6%, 7.6% |

Growth legs raise the 252d median and raise the knife rate with it —
higher beta, not safety. Net cash is the worst tail leg in the table
(net cash ≈ tech in 2022). Cheap-vs-own-history doesn't help OOS
either, consistent with knife-stack's PEG result; in-sample it was the
best leg (knife 0.0% vs 5.1%), which says more about the era than the
signal.

### OOS by year (top vs bottom knife)

2022: 27.9% (43) vs 3.1% (32). 2023: 0% vs 0%. 2024: 6.7% (15) vs 50%
(4 — tiny n). 2025: 4.7% (43) vs 10.5% (19). 2026 entries don't have
252d yet. One year carries the pooled OOS verdict, and it's the year
that most resembles the risk quality was supposed to control.

Composition (post-hoc diagnostic): OOS top tercile is AVGO/META/GOOGL/
NVDA/MSFT/GS/LLY/ORCL (median revenue growth +22.6%, margin 31%); the
bottom is HON/GE/CVX/NEE/WMT (growth ~0%, margin 12%). "Quality
ranking" in a 30-name mega-cap universe is substantially a sector and
multiple bet. That confound is the finding, not a flaw to adjust away —
it's what the ranking would actually buy.

## Chart, beta/alpha

`img/chart.webp`: top vs bottom tercile (equal-weight open positions,
hold 126d, cash when flat) vs buy-and-hold vs VOO, 2014–2026, OOS
marked.

| Line | CAGR full | CAGR OOS |
|---|---|---|
| Top quality tercile | +25.6% | +24.6% |
| Bottom quality tercile | +17.0% | +23.4% |
| Buy-and-hold universe | +20.1% | +15.4% |
| VOO | +12.7% | +9.4% |

Top tercile vs VOO (daily, rf=0): beta full 1.12 / OOS 1.36; alpha full
+11.5%/yr / OOS +11.8%/yr. Don't read the chart against the entry
tables: the curve equal-weights *open positions per day*, so 2025's
dense top-tercile entries in a rising market outweigh 2022's knives,
while the tables equal-weight entries. The tail question lives in the
tables.

## Caveats

- **Hindsight universe, loud:** today's 30 mega-cap leaders, not a
  point-in-time universe. Every name survived; true knife rates in a
  real 2014 universe would be higher, plausibly more so at the bottom
  (dead junk isn't here to be counted). This biases *against* finding
  quality tail protection, and IS still found it — but the OOS reversal
  should be read as "not proven protection," not "quality is
  dangerous" in general.
- OOS is one macro era containing exactly one multiple-compression bear
  (2022), and that year decides the pooled verdict. Entries cluster
  hard (OOS top: 158 entries, 53 episodes); cluster bootstraps and the
  dedup sensitivity address it, effective n is still small.
- EDGAR companyfacts limits: tag choice per filer by series fullness
  (decided without outcomes), Q4 derived, debt is long-term debt +
  short-term borrowings (leases excluded), short-term investments
  understated for some filers. Revenue gaps: AVGO 6, XOM 11, LIN 6,
  CRM 3 entries unscored. yfinance adjusted closes; 5 bps cost (10 bps
  moves medians by 0.05pp, nothing turns on it).
- Composite weights growth as heavily as margin/balance sheet, because
  the Dec 16 claim did ("earnings quality" = growth + guide). A
  pure-profitability composite might behave differently; that would be
  a new pre-registered test, not a knob to turn on this one.

## Audit

Independent recomputation from `results.json` entries with a separate
code path (statistics.median, hand-rolled quantile) matched headline
cells exactly: OOS top 252d median +12.44%, p10 −31.21%, knife 13.8%
(n=109); bottom +22.72%, +4.14%, 6.6% (n=76). Feature spot check
(MSFT above) matches the filing.
