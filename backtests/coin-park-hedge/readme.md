# H-108 — coin-park-hedge: parking COIN harvest proceeds for 31 days

Question (Den, 2026-12-19): for the COIN tax-harvest (sell ~179 sh, rebuy after 31 days),
which parking asset best preserves the COIN position — and what is COIN's real beta to BTC?
Grok challenged the 1.48–1.53 beta used earlier; that figure was a 50-day window vs IBIT into
mid-Nov 2026 (BlockWest Q3 print similar). Re-measured here from raw prices.

## Beta re-measurement (Yahoo adjclose, windows ending Dec 18, 2026, vs BTC-USD spot)

| Asset | 90d daily | 180d | 1y daily | 52w weekly |
|---|---:|---:|---:|---:|
| COIN | 1.14 (r .76) | 1.18 | 1.18 | 1.01 (r .79) |
| MSTR | 1.44 | 1.50 | 1.47 | 1.27 |
| MARA | 1.18 | 1.15 | 1.18 | 0.79 |
| CRCL | 1.03 | 1.18 | 1.19 | 0.94 |
| GLXY | 1.04 | 1.12 | 1.23 | 0.96 |
| HOOD | 0.89 | 0.90 | 0.92 | 0.62 |
| ETH | 0.92 | 1.04 | 1.07 | 1.14 |
| SOL | 0.94 | 1.03 | 1.07 | 1.07 |

Verdict on the dispute: Grok is right in direction. COIN beta now = ~1.0–1.2 by window,
not 1.5. The 1.5 figure is retired. (IBIT prints 0.84–0.90 vs BTC-USD — an artifact of
market-hours vs 24/7 alignment; spot BTC is the benchmark here.)

Beta-matched mix for beta 1.14: 32% MSTR / 68% BTC (0.32×1.44 + 0.68×1.00 = 1.14).

## Backtest — rolling 31-day parks (sell COIN, park, rebuy at +23 trading days)

282 windows (every 5th trading day, Apr 2021–Nov 2026), costs 5bp×2 legs on hedges.
Metric: shares-rebuy ratio (1.00 = same shares back). Headline split declared up front:
OOS = windows starting ≥2024-01-01 (post-spot-ETF regime), n=145.

| Park | OOS median | OOS p10 | OOS P(≥1) | Full-sample median | Full p10 | Tracking σ (log ratio, OOS) |
|---|---:|---:|---:|---:|---:|---:|
| Cash | 1.050 | 0.749 | 0.559 | 1.050 | 0.723 | 0.231 |
| BTC | 1.019 | 0.850 | 0.586 | 1.028 | 0.825 | 0.128 |
| MIX 32% MSTR/68% BTC | 1.042 | 0.848 | 0.593 | 1.028 | 0.843 | 0.125 |
| MSTR | 1.033 | 0.778 | 0.559 | 1.015 | 0.794 | 0.189 |
| HOOD | 1.057 | 0.898 | 0.607 | 1.032 | 0.783 | 0.150 |
| ETH | 0.984 | 0.824 | 0.462 | 1.012 | 0.792 | — |
| MARA | 0.977 | 0.762 | 0.434 | 0.980 | 0.771 | — |

Caveats: medians >1 for everything incl. cash because COIN fell in most sampled windows —
the level is regime, only the spread between parks is signal. HOOD's OOS lead reverses
pre-2024 (median 0.981, p10 0.745) — era-unstable, not crowned.

Paired MIX vs BTC (OOS): P(MIX>BTC)=0.476, bootstrap P(median diff>0)=0.286 — no difference.
Tracking σ identical (0.125 vs 0.128). COIN's idiosyncratic variance (r=0.76 → ~42%
unexplained) dominates any 31-day window; beta-matching cannot fix that.

## Verdict

- Beta correction: COIN ≈ 1.14 (90d) / 1.01 (weekly). The $25.2k beta-matched BTC figure
  built on beta 1.5 is retracted. Correct sizes for ~$16,767 of proceeds:
  BTC-only beta-matched = $16,767 × 1.14 ≈ $19,100; mix at proceeds-only = $16,767.
- Hedge choice: BTC-only and the 32/68 MSTR/BTC mix are statistically indistinguishable
  (INCONCLUSIVE between them). MSTR-only and miners FAIL on the tail (p10 0.76–0.78,
  tracking σ 0.19). Cash has the worst tracking (σ 0.231) — it is a deliberate 31-day
  de-risk, not a hedge.
- Practical read: park in BTC (no wash-sale question vs COIN stock, no single-name equity
  risk). The mix is acceptable but buys nothing measurable.

Files: test.py, prices.csv (Yahoo pull 2026-12-19), windows.csv, results.json, img/chart.webp.
Audit: betas recomputed from the saved price file; window ratios recomputed from windows.csv.
