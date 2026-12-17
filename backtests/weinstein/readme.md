# Weinstein stage timing — powered backtest

**Verdict: not proven. With power (100 names, 2010–2026), Stage 2 base
entry is INCONCLUSIVE at 21/42/63d OOS and FAIL at 126d. The full rule
(base + volume + RS + market) fires so rarely (11 OOS entries) it stays
unproven — FAIL at 42/63d on tiny n. The one PASS: Stage 4 exit at 21d
OOS (forward median −0.50% vs random +0.86%, P=0.012) — avoiding/selling
on a close below a falling 30-week MA worked short-term OOS, but it is
INCONCLUSIVE at 42/63d and FAIL at 126d, and in-sample it was strongly
wrong (P=1.00 the other way). No stable Weinstein timing edge is proven
by this test.**

Run Dec 16, 2026, on Den's order ("create backtest and prove?"). Suite 3
(`backtests/weinstein-technical/`, 30 names) was underpowered: price-only
INCONCLUSIVE all horizons, full-rule n=13 OOS. This suite expands the
universe and history and adds the 126d horizon. Script: `test.py`.
Results: `weinstein-backtest-2026-12-16.json`. Chart:
`report/img/weinstein-oos-median.png`.

## Method

Book: Stan Weinstein, *Secrets for Profiting in Bull and Bear Markets* —
stage analysis on weekly bars, 30-week moving average.

- Universe: 100 of today's largest/most liquid US names across sectors
  (list in `test.py`). **Not point-in-time membership** — free data has
  no historical constituent lists with delisted names, so
  survivorship/hindsight bias is present and returns are inflated vs a
  2010 picker. A few names listed after 2010 (META/PANW/NOW 2012, CRWD
  2019); they contribute from listing + warmup. No ticker missing.
- Weekly bars W-FRI (close = last daily close of week, trailing partial
  week dropped). MA30 = 30-week mean of weekly closes.
  Slope = MA30[w]/MA30[w−10] − 1.
- **stage2_base**: weekly close crosses above MA30 after ≥4 consecutive
  weeks below it (Stage 1 base), MA flattening/rising (slope > −0.5%).
- **stage2_dip**: same cross, only 1–3 weeks below (dip-vs-base split).
- **full_rule**: stage2_base + breakout-week volume > mean volume of
  prior 12 weeks + relative strength vs SPY rising (26-week change of
  price/SPY > 0) + market in Stage 2 (SPY above its MA30, slope > +0.5%).
- **stage4_exit**: first weekly close below a falling MA30 (slope <
  −0.5%) after prior week at/above. Tested as sell/avoid: forward
  returns after the signal vs random; negative edge = exit works.
- Entry: next trading day's close after the signal week (weekly bar
  complete only after Friday close; MA/volume/RS use completed weeks
  only — no look-ahead). Horizons 21/42/63/126 trading days (126d
  because Weinstein is a months-scale method). Cost 5 bps both legs.
- IS entry < 2022-01-01, OOS ≥ 2022-01-01, OOS headline. Benchmark:
  same stock, random day, same horizon, same split. Bootstrap P: 10,000
  resamples batched by 1,000, stratified by ticker; P = fraction where
  random median < signal median.
- Verdict: buy signals PASS P≥0.95 + median>random + OOS n≥20; FAIL
  P≤0.50 or median<random; else INCONCLUSIVE. stage4_exit inverted:
  PASS P≤0.05 + median<random + n≥20; FAIL P≥0.50 or median>random.

Entry counts: stage2_base 549 IS / 224 OOS; stage2_dip 1,218 / 438;
full_rule 26 / 11; stage4_exit 536 / 403.

## Results OOS (headline)

Random-timing median by horizon: 21d +0.86%, 42d +1.78%, 63d +2.70%,
126d +6.19%.

### stage2_base (Stage 2 entry from a base)

| Horizon | n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 223 | +1.33% | +0.86% | 0.759 | INCONCLUSIVE |
| 42d | 217 | +2.54% | +1.78% | 0.791 | INCONCLUSIVE |
| 63d | 212 | +3.15% | +2.70% | 0.658 | INCONCLUSIVE |
| 126d | 198 | +4.36% | +6.19% | 0.091 | **FAIL** |

Median above random at 21–63d but P never near 0.95; at the book's own
months scale (126d) it lags random badly. IS: P 0.92/0.67/0.75/0.75 —
no IS PASS either, so this is not OOS decay; the edge was never proven.

### stage2_dip (cross after 1–3 weeks below)

| Horizon | n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 430 | +0.65% | +0.86% | 0.292 | FAIL |
| 42d | 420 | +2.78% | +1.78% | 0.930 | INCONCLUSIVE |
| 63d | 411 | +3.98% | +2.70% | 0.958 | **PASS** |
| 126d | 389 | +5.52% | +6.19% | 0.225 | FAIL |

One PASS cell (63d) surrounded by FAILs — and it is the dip cross, not
the base breakout the book teaches. Inconsistent across horizons =
not a stable edge. Note this reverses Suite 3's descriptive basing
split (base beat dip OOS there, 30 names); with 100 names it flips.

### full_rule (base + volume + RS + market Stage 2)

| Horizon | n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 11 | +3.37% | +0.86% | 0.774 | INCONCLUSIVE |
| 42d | 10 | +0.88% | +1.78% | 0.413 | FAIL |
| 63d | 9 | +2.58% | +2.70% | 0.520 | FAIL |
| 126d | 7 | +12.01% | +6.19% | 0.702 | INCONCLUSIVE |

The confirmations filter out ~95% of base crosses (37 entries in 16
years across 100 names). Still underpowered even at 100 names, and the
point estimates do not beat base entry at 42/63d. IS full-rule was
worse (42d P=0.06, 63d P=0.04). Unproven, with no promising direction
except the 7-entry 126d cell.

### stage4_exit (sell/avoid; PASS = forward returns reliably below random)

| Horizon | n | Signal med | Random med | P | Verdict |
|---|---:|---:|---:|---:|---|
| 21d | 396 | −0.50% | +0.86% | 0.012 | **PASS** |
| 42d | 393 | +1.00% | +1.78% | 0.401 | INCONCLUSIVE |
| 63d | 384 | +1.09% | +2.70% | 0.193 | INCONCLUSIVE |
| 126d | 366 | +4.17% | +6.19% | 0.567 | FAIL |

OOS the exit signal does mark weak forward returns at every horizon
(median below random 4/4), decisively at 21d. But IS it was the
opposite: forward medians +2.28/+5.61/+7.30/+13.09% vs random
+1.61/+3.09/+4.63/+8.48%, P≈1.00 — in the 2010–2021 bull market,
selling a close below a falling MA30 meant selling dips that recovered.
Regime-dependent, not a proven universal exit.

## Conclusion

Weinstein timing is **not proven** by this powered test, and the
months-scale claim is **disproven as stated**: base entry FAILs at
126d OOS, full rule never accumulates enough entries and does not beat
base where it fires. Short-horizon base-entry medians lean positive
(P 0.66–0.79) — a hint, not proof. The Stage 4 exit has a real OOS
short-term signal (21d PASS) contradicted by IS. Evidence only; no
advice.

## Audit

Independent recomputation (separate code path, fresh download, MA via
convolution): stage2_base 63d OOS n=212 median +3.15% ✓ exact;
stage4_exit 21d OOS n=396 median −0.50% ✓ exact. Look-ahead check:
entry is first daily close strictly after the Friday week label;
volume confirmation uses signal week vs prior 12 completed weeks; RS
and SPY stage at the signal Friday; trailing partial week dropped.

## Caveats

- Hindsight/survivorship universe (above). Point-in-time membership
  unavailable free.
- Entries cluster in market turns; pooled n overstates independent
  bets, so P values are optimistic.
- Random benchmark spans all regimes in the split; signal entries
  cluster after bases/bear markets.
- Volume/RS/market confirmations are one faithful reading of the book;
  resistance levels, sector stage, and stop placement are not tested.
- Adjusted prices (splits/dividends), yfinance, downloaded Dec 16, 2026.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: Stage 2 base breakout, hold 63d. Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
100-name universe equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: Stage 2 base breakout, hold 63d | +18.19% | +13.08% |
| Buy-and-hold: 100-name universe equal-weight | +19.23% | +13.09% |
| S&P 500 (VOO) | +13.98% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 0.874 | +5.59% | 4093 |
| OOS | 0.745 | +5.98% | 1244 |

Run: `python3 test.py` (results) / `python3 test.py --chart`
(img/chart.webp + beta/alpha). Run input/output in `log`.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
