# Dip regime gates — credit / Weinstein / VIX / tranches on the dip rule

Run Dec 16, 2026. Question (Den): connect credit cycle, Weinstein
cycle, or something else to the one proven rule (buy first close
−20%/−25% below trailing 252d closing high) and backtest whether a
regime gate improves it.

## Method

- Base: Suite 1 / knife-stack definition exactly — crossing close,
  30-name universe, 5 bps, IS < 2022-01-01 / OOS ≥ 2022-01-01 (OOS
  headline), random-day benchmark, bootstrap P 10,000 batched by
  1,000, stratified by ticker. Horizons 21/42/63/126d.
- Gates split base entries; thresholds IS-defined and frozen.
  A gate counts as improvement only if ON subset PASSes OOS, beats
  base median OOS, and IS direction agrees.
- Credit: FRED HY OAS (BAMLH0A0HYM2) CSV tried Dec 16, 2026 —
  reachable but capped at trailing ~3y (2023-12-18..2026-12-15), no
  IS history. Proxy used, labeled proxy: HYG/LQD adjusted-close
  ratio. Level: ≤ IS 33rd pct (0.5974) stressed, ≥ IS 67th pct
  (0.6220) calm, middle excluded. Direction: ratio 21d change < 0 =
  widening (HY lagging IG), ≥ 0 = narrowing.
- Weinstein: SPY weekly close vs 30w MA, slope over 4w; Stage 2
  price>MA+rising, Stage 4 price<MA+falling, other = 1/3. Completed
  weeks only (last week ending strictly before entry).
- VIX: IS terciles 13.71 / 18.48; spike split VIX > 30.
- Tranches: from each −20% episode, outcome +126d/+252d: lump at
  −20% vs lump at first −25% within 126d (else cash 0%) vs equal
  thirds at −20%/−30%/−40% within 126d (uninvested cash 0%).
- Script `test.py`, results `dip-regime-gates-2026-12-16.json`,
  chart `report/img/dip-regime-gates-oos-63d.png`.
- Self-audit: independent recomputation matched exactly —
  credit-widening −20%/63d OOS n=146 median +13.81%; lump20 126d
  OOS n=322 median +14.95% p10 −19.82%.

## Results (OOS; cell = n / median% / P / verdict)

### −20% tier

| Subset | 42d | 63d | 126d | IS 63d n/med |
|---|---|---|---|---|
| BASE | 351/6.66/1.0/PASS | 342/8.03/0.9999/PASS | 322/14.95/0.9997/PASS | 266/15.13 |
| credit_level=calm | 320/7.25/1.0/PASS | 311/9.69/1.0/PASS | 291/15.96/0.9999/PASS | 87/10.22 |
| credit_level=stressed | 0/—/—/INCONCLUSIVE | 0/—/—/INCONCLUSIVE | 0/—/—/INCONCLUSIVE | 150/18.90 |
| credit_direction=narrowing | 203/2.77/0.5024/INCONCLUSIVE | 196/4.26/0.4877/FAIL | 181/8.41/0.1693/FAIL | 75/8.18 |
| credit_direction=widening | 148/9.86/1.0/PASS | 146/13.81/1.0/PASS | 141/23.24/1.0/PASS | 191/16.34 |
| weinstein_spy=other | 105/5.47/0.8992/INCONCLUSIVE | 105/5.43/0.569/INCONCLUSIVE | 105/15.01/0.9059/INCONCLUSIVE | 73/19.49 |
| weinstein_spy=stage2 | 161/5.34/0.9795/PASS | 152/9.96/0.9996/PASS | 132/13.74/0.8635/INCONCLUSIVE | 122/5.67 |
| weinstein_spy=stage4 | 85/8.73/1.0/PASS | 85/9.46/0.9995/PASS | 85/15.66/1.0/PASS | 71/19.90 |
| vix_level=high | 254/6.97/1.0/PASS | 253/7.65/0.9969/PASS | 250/14.95/0.9994/PASS | 195/17.22 |
| vix_level=low | 10/6.40/0.8684/INCONCLUSIVE | 10/13.03/0.9697/INCONCLUSIVE | 10/19.83/0.9876/INCONCLUSIVE | 25/11.28 |
| vix_level=mid | 87/3.60/0.6967/INCONCLUSIVE | 79/9.90/0.9912/PASS | 62/14.16/0.8276/INCONCLUSIVE | 46/7.44 |
| vix_spike=no_spike | 287/5.88/0.9994/PASS | 278/7.82/0.9965/PASS | 258/14.82/0.9951/PASS | 180/11.60 |
| vix_spike=spike_gt30 | 64/10.28/1.0/PASS | 64/11.30/0.9999/PASS | 64/15.38/0.9977/PASS | 86/25.30 |

### −25% tier

| Subset | 42d | 63d | 126d | IS 63d n/med |
|---|---|---|---|---|
| BASE | 240/5.06/0.9975/PASS | 234/7.30/0.9983/PASS | 218/13.15/0.9962/PASS | 176/16.28 |
| credit_level=calm | 217/5.97/0.9997/PASS | 211/9.55/1.0/PASS | 195/16.01/1.0/PASS | 40/7.85 |
| credit_level=stressed | 0/—/—/INCONCLUSIVE | 0/—/—/INCONCLUSIVE | 0/—/—/INCONCLUSIVE | 121/22.33 |
| credit_direction=narrowing | 139/0.04/0.0757/FAIL | 134/2.67/0.455/FAIL | 118/5.35/0.2642/FAIL | 57/11.88 |
| credit_direction=widening | 101/9.18/1.0/PASS | 100/12.25/1.0/PASS | 100/22.02/1.0/PASS | 119/19.89 |
| weinstein_spy=other | 57/0.73/0.2021/FAIL | 57/−0.56/0.0685/FAIL | 57/−1.60/0.002/FAIL | 56/23.35 |
| weinstein_spy=stage2 | 103/7.51/1.0/PASS | 97/11.03/1.0/PASS | 81/15.14/0.9996/PASS | 62/11.52 |
| weinstein_spy=stage4 | 80/5.06/0.894/INCONCLUSIVE | 80/7.80/0.9479/INCONCLUSIVE | 80/14.89/0.9447/INCONCLUSIVE | 58/18.84 |
| vix_level=high | 178/4.70/0.9661/PASS | 178/4.80/0.7268/INCONCLUSIVE | 176/12.18/0.904/INCONCLUSIVE | 135/19.55 |
| vix_level=low | 7/8.09/0.9269/INCONCLUSIVE | 7/7.57/0.8555/INCONCLUSIVE | 7/22.30/0.9805/INCONCLUSIVE | 15/13.86 |
| vix_level=mid | 55/7.26/0.997/PASS | 49/12.07/0.9998/PASS | 35/14.39/0.9944/PASS | 26/4.55 |
| vix_spike=no_spike | 189/4.42/0.9865/PASS | 183/3.84/0.7559/INCONCLUSIVE | 167/11.02/0.9582/PASS | 106/12.05 |
| vix_spike=spike_gt30 | 51/14.75/1.0/PASS | 51/14.00/0.9998/PASS | 51/16.89/0.9566/PASS | 70/26.85 |

### Tranche sizing (from −20% episode; median% / p10%)

Reached within 126d of 588 episodes: −25% 326, −30% 225, −40% 75.

| Strategy | 126d IS n=266 | 126d OOS n=322 | 252d IS n=266 | 252d OOS n=291 |
|---|---|---|---|---|
| lump at −20% | 21.86 / −4.18 | 14.95 / −19.82 | 35.65 / −3.17 | 24.75 / −21.66 |
| lump at −25% (else cash) | 0.00 / 0.00 | 0.00 / −12.57 | 0.00 / 0.00 | 0.00 / −8.50 |
| tranches −20/−30/−40 | 9.51 / +2.53 | 5.81 / −6.49 | 14.81 / +1.37 | 11.59 / −8.43 |

## Reading

- **Credit direction is the one gate that improves the rule.**
  Entries while credit was widening (HY lagging IG over prior 21d):
  PASS both tiers all horizons, median roughly double base at 126d
  (−20%: +23.24% vs +14.95%; −25%: +22.02% vs +13.15%), IS same
  direction. Entries while narrowing FAIL OOS at 63/126d both tiers.
  Plain reading: dips during active market stress bounce; dips in
  calm/narrowing credit are stock-specific and keep falling.
- **Credit level proxy is broken as a gate**: stressed subset has
  zero OOS entries — HYG/LQD ratio drifted permanently above its IS
  tercile (nonstationary price ratio, not a spread). No verdict;
  direction split is the usable credit signal here.
- **VIX spike > 30 also improves median** (PASS, beats base 42/63d
  both tiers, IS agrees) but keeps only ~1/5 of entries. It overlaps
  credit-widening stress; not independent evidence.
- **Weinstein market stage: no consistent gate.** Stage 4 entries
  strong at −20% (PASS, IS agrees), Stage 2 strong at −25% OOS but
  IS direction disagrees; "other" FAILs OOS at −25% after huge IS
  medians. Inconsistent across tiers/periods = multiple-testing
  noise, not a gate.
- **VIX terciles: no gate** (high ≈ base; low n too small).
- **Tranches trade median for tail.** Lump at −20% median is ~2.5×
  tranches OOS, but worst decile −19.82% vs −6.49% at 126d.
  Waiting for −25% lump is worst: median episode never gets filled
  (median outcome 0% cash).

## Caveats

- Multiple testing: 5 gates × subsets × 2 tiers × 4 horizons; some
  cells look good by chance. Improvement rule (OOS PASS + beat base
  + IS agreement) is the guard; credit direction and VIX spike pass
  it, Weinstein/VIX-tercile do not.
- Hindsight universe (today's 30 leaders), pooled entries cluster in
  selloffs; independence < n. Gate subsets overlap heavily (stress
  entries are the same episodes across gates).
- Credit is a price-ratio proxy, not spreads; FRED full history was
  unavailable (3y cap). Direction of ratio is robust to the level
  drift that broke the level split, but a real OAS series could
  differ.
- Tranche cash earns 0 (no T-bill yield), penalizing waiting;
  episodes overlap.
- Evidence only — no buy/sell advice.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: buy -20% dip + credit widening (HYG/LQD 21d < 0), hold 126d. Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
30-name universe equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: buy -20% dip + credit widening, hold 126d | +22.38% | +35.36% |
| Buy-and-hold: 30-name universe equal-weight | +20.25% | +15.44% |
| S&P 500 (VOO) | +12.63% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 1.066 | +8.84% | 3007 |
| OOS | 1.064 | +22.01% | 1244 |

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
