# Public Mag7 golden cross backtest

Run 2026-12-15. Public.com Marketplace template "Mag7 golden cross": scans
the Magnificent 7 for golden cross signals and buys with an automatic
stop-loss.

## Method

Golden cross = 50-day SMA crosses above 200-day SMA. Signal at close, buy
next open. Exit on death cross (50 < 200), -10% stop, or 252 trading days.
Costs 0.10% roundtrip. Yahoo Finance adjusted daily prices, Dec 2016–Dec 2026.
Universe: AAPL, MSFT, GOOG, AMZN, META, NVDA, TSLA.

## Results

39 trades, **36% win rate, average +35.1%, median -8.4%**, average hold
134 days.

The average is carried by a few monsters: TSLA Nov 2019 +573%, NVDA Jan 2023
+222%, NVDA Aug 2019 +207%, META Mar 2023 +177%. The typical trade loses:
most crosses whipsaw into the -10% stop within weeks (23 of 39 exits are
stop-losses). Recent signals are poor: of the last 10 trades, 8 lost,
including TSLA Dec 2026 -14.4% in 2 days.

Crosses per name: TSLA 9, AMZN 6, META 6, AAPL 5, MSFT 5, GOOG 5, NVDA 3.
On 2026-12-15, GOOG and NVDA are below (50 < 200); the other five are above.

## Verdict

Worse fit than dip-in-uptrend (see `../public-dip-in-uptrend/`): 36% win and
-8.4% median vs 71% win on SMH. Golden cross is a lagging trend signal; by
construction it buys after a large run-up and sells after a large fall. It
only pays if you hold the rare multi-hundred-percent winner through a full
year, which the template's stop-loss works against. Watch-only.

## Caveats

- Mag7 is a hindsight universe; 2016's picker did not know these seven.
- Stop level (-10%) and 1y cap are ours; the template does not specify them.
- Overlapping positions across names are counted independently; a real
  $1,348 account cannot fund 39 sequential full-size trades at this cadence
  without idle cash between signals (about 4 signals/year across 7 names).
- No tax modeled.

Run: `python3 backtest.py`

## Layout audit (Dec 16, 2026)

- Verdict: FAIL / watch-only (36% win, median -8.4%).
- `test.py` is the standard entrypoint; it runs: `backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- No `img/chart.webp`: no equity series or chart was stored by the original run, and the verdict is FAIL/superseded, so no chart was regenerated. Rerun `test.py` to produce fresh output before any reuse.
- Beta/alpha vs S&P 500: not computed for this legacy suite; verdict rests on the OOS median-vs-random test above. Do not cite CAGR/alpha for it.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
