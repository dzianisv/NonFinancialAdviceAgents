# peter-lynch-fundamentals suite — results (Dec 12, 2026)

Universe: 30 high-volume large caps, 2016–2026. Benchmark: buying the
same stock on a random day, same horizon, net of the same 5 bps cost.
IS < 2022-01-01, OOS ≥ 2022-01-01 (OOS is headline). Confidence P =
bootstrap, 10,000 resamples of N random entry dates (same ticker, same
horizon, stratified by ticker for the pooled P); P = fraction where
random timing's median forward return is below the signal's.
Verdict: PASS if P ≥ 0.95 AND OOS median > random median AND OOS n ≥ 20.
FAIL if P ≤ 0.50 OR OOS median < random median. Else INCONCLUSIVE.

Signal: trailing-PEG proxy < 1.0 buy, > 2.0 exit (Lynch, One Up On Wall
Street). PEG proxy = (price / TTM EPS) / (TTM EPS YoY growth %).
TTM EPS from yfinance reported quarterly EPS (street/non-GAAP number),
point-in-time: available the first trading day after the report date.
Trailing proxy, NOT forward PEG — forward PEG history is not free data,
and yfinance GAAP quarterly financials only go back ~5 quarters.

## Headline — episode entries (one entry per cheap episode)

Entry = PEG crosses below 1.0, with a 21-trading-day minimum separation
between entries. Without the separation the daily crossing fires on price
noise (NVDA: 1,771 crossings in 11y) and the entries overlap so heavily
the bootstrap's independence assumption breaks.

| Horizon | OOS n | Signal med | Random med | P | Win sig / rnd | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 21d | 518 | +0.92% | +1.14% | 0.07 | 54.4% / 56.1% | FAIL |
| 42d | 503 | +2.94% | +2.36% | 0.24 | 56.7% / 58.8% | FAIL |
| 63d | 490 | +3.56% | +3.64% | 0.03 | 59.0% / 60.7% | FAIL |

IS fails too (21d P=0.11, 42d P=0.24, 63d P=0.11) — the rule has no edge
in-sample either, so this is not OOS decay. Win-rate gaps are small and
not significant (two-proportion z p ≈ 0.34–0.45); the verdict rides on P.

## Sensitivity — literal daily crossing (no separation)

| Horizon | OOS n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 10,394 | +0.96% | +1.14% | 0.00 | FAIL |
| 42d | 10,097 | +2.39% | +2.36% | 0.00 | FAIL |
| 63d | 9,824 | +3.48% | +3.64% | 0.00 | FAIL |

Same conclusion. The P=0.00 values are overconfident (entries overlap
heavily — effective n is far below 10,394); the median gaps are the
robust part, and they agree with the episode version.

## Per-ticker, 42d OOS, episode entries

| Ticker | n | Signal med | Random med | P | Win sig / rnd |
|---|---:|---:|---:|---:|---|
| NVDA | 47 | +1.39% | +6.10% | 0.05 | 53.3% / 64.7% |
| MSFT | 10 | −2.36% | +1.75% | 0.13 | 44.4% / 57.3% |
| AAPL | 6 | +3.80% | +3.23% | 0.55 | 50.0% / 60.7% |
| AVGO | 25 | +2.96% | +5.87% | 0.26 | 60.9% / 63.4% |
| GOOGL | 41 | +4.21% | +3.07% | 0.63 | 53.8% / 58.1% |
| META | 28 | +2.01% | +3.07% | 0.35 | 53.8% / 59.5% |
| AMZN | 37 | +3.80% | +3.80% | 0.50 | 65.7% / 62.8% |
| NFLX | 26 | +3.70% | +3.27% | 0.52 | 66.7% / 58.3% |
| JPM | 28 | +6.37% | +4.30% | 0.90 | 60.7% / 67.3% |
| BAC | 33 | +2.30% | +3.06% | 0.39 | 61.3% / 59.4% |
| GS | 35 | +5.39% | +3.82% | 0.72 | 60.6% / 63.7% |
| UNH | 9 | −1.80% | −0.21% | 0.36 | 44.4% / 49.4% |
| JNJ | 6 | −0.54% | +1.66% | 0.23 | 50.0% / 60.7% |
| LLY | 24 | +3.76% | +5.87% | 0.27 | 59.1% / 67.6% |
| CAT | 35 | +4.27% | +5.25% | 0.41 | 60.6% / 60.8% |
| HON | 13 | −3.14% | −0.23% | 0.11 | 30.8% / 48.5% |
| GE | 25 | +7.91% | +8.00% | 0.50 | 68.0% / 68.4% |
| HD | 4 | −11.57% | +0.83% | 0.01 | 0.0% / 53.1% |
| XOM | 21 | +1.82% | +3.04% | 0.28 | 52.6% / 64.3% |
| CVX | 20 | −0.53% | +2.28% | 0.15 | 44.4% / 59.4% |
| LIN | 7 | +3.34% | +2.45% | 0.63 | 71.4% / 64.0% |
| AMGN | 4 | +8.29% | +3.00% | 0.80 | 100.0% / 62.5% |
| CRM | 28 | +5.75% | −0.93% | 0.97 | 57.7% / 48.1% |
| ORCL | 11 | −2.95% | +2.75% | 0.19 | 44.4% / 56.1% |
| ADBE | 11 | −8.84% | −3.05% | 0.10 | 33.3% / 40.4% |
| WMT / PG / PEP / NEE / COST | 0 | — | — | — | PEG never < 1.0 |

No ticker passes on its own (CRM P=0.97 is the only one ≥ 0.95, n=28,
and its random median is negative — a weak benchmark, not a strong
signal). Per-ticker n is small (4–47 OOS), so per-ticker P is noisy;
the pooled FAIL is the headline.

## Exit-rule trades (buy < 1.0, exit at PEG > 2.0 or +63d cap)

| Split | n | Median | Mean | Win | Median hold |
|---|---:|---:|---:|---:|---:|
| IS | 815 | +5.45% | +5.18% | 69.4% | 63d |
| OOS | 534 | +2.37% | +3.63% | 56.2% | 63d |

Median hold is the 63d cap in both splits — the > 2.0 exit rarely fires
within 63 days, so the exit leg adds almost nothing over the fixed
horizon. Descriptive only (no random-timing benchmark for the trade sim).

## Notes

- **Why it fails:** PEG < 1.0 fires on growth names after the price has
  fallen (P/E compressed) — often exactly when growth is decelerating.
  NVDA episode entries: +1.39% median vs +6.10% random. HD episode
  entries: −11.57% median, 0% win (n=4). The cheapness is a value trap
  more often than a bargain in this universe and window.
- **Coverage:** WMT, PG, PEP, NEE never had PEG < 1.0 in 2016–2026
  (slow growers: P/E 20–30x on 3–8% growth → PEG 3–10x). COST had 1
  entry total. The rule only ever fires on growth/cyclical names.
- **Data:** reported EPS is the street/non-GAAP number, split-adjusted
  to current share terms (verified: NVDA May 2024 $0.61 = $6.12
  pre-split / 10; AAPL Apr 2020 $0.64 = $2.55 / 4; AVGO Mar 2024 $1.10
  = $10.99 / 10). A GAAP-based PEG would differ. PEG is undefined when
  TTM EPS ≤ 0, prior TTM ≤ 0, or growth ≤ 0 — those days produce no
  signal, and an invalid report clears the PEG until the next valid one
  (no stale PEG carried past a loss).
- **First run:** the literal daily-crossing version was run first
  (Dec 12, 2026) and its full output is preserved as
  `peg-proxy-daily-crossing-2026-12-12.json`. The re-run adds the
  episode rule as headline and reproduces the daily numbers to within
  bootstrap noise (IS 21d P 0.0005 → 0.0007; all OOS P still 0.00).
- **Bootstrap memory:** the re-run OOM-killed once — the pooled
  bootstrap built a single (10000, N) draw. Fixed by batching resamples
  in groups of 1,000 in both `bootstrap_p` and `bootstrap_p_pooled`.
- Hindsight caveat: the 30-name universe is today's liquid leaders, not
  a point-in-time universe — backtested returns are inflated vs what a
  2016 picker would have held.

## Gap filled

No existing script tested an earnings-based value signal with
point-in-time quarterly data. `value_factor_backtest.py` tests price
proxies only (distance from 52-week high, 12m relative performance).
`quality_factor_backtest.py` tests momentum + low vol. `momentum_backtest.py`
tests ETFs. This suite is the first EPS-based test in the repo.

## Files

- `peg_proxy_backtest.py` → `peg-proxy-backtest-2026-12-12.json`
- `peg-proxy-daily-crossing-2026-12-12.json` — first run, literal
  daily crossing, preserved for audit
- `report/img/peg-proxy-oos-median.png` — OOS median chart (signal vs random)

## Layout audit (Dec 16, 2026)

- Verdict: FAIL all horizons.
- `test.py` is the standard entrypoint; it runs: `peg_proxy_backtest.py`.
- `log` records the original run reference; original outputs are the JSON/README tables in this directory.
- `img/chart.webp` converted Dec 16 2026 from `report/img/peg-proxy-oos-median.png` (OOS median chart from the original run; no equity-curve/beta-alpha chart was stored for this legacy suite).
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
