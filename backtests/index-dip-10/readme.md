# Index −10% dip alert tier, panic vs knife, partial tranche

Run Dec 30, 2026. Ledger: H-126 (tier), H-127 (panic vs knife), H-128
(partial tranche), all logged before their runs. Scripts: `test.py`
(H-126), `panic.py` (H-127/H-128), `chart.py`. Numbers:
`results.json`, `panic_results.json`. Chart: `img/chart.webp`.

## Verdict first

- **−10% as a buy tier: INCONCLUSIVE on 2022+ for both indexes, and not
  better than −15%.** S&P −10% OOS n=3–4, median above random at every
  horizon (63d +9.44% vs +3.82%) but n < 20 can never PASS. Nasdaq −10%
  OOS n=5–7, INCONCLUSIVE. Full-sample S&P −10% is mixed (21d PASS, 42d
  FAIL, 63/126d INCONCLUSIVE, 252d PASS). No index tier (−10/−15/−20/−25)
  reaches n ≥ 20 OOS, so none can PASS; −20%/−25% PASS only on single
  stocks (Suite 1), not on indexes (H-011).
- **Use −10% as an information alert, not a buy signal.** It fires about
  5 times per decade on the S&P. 11 of 38 S&P −10% episodes (29%) went on
  to −20% or worse; 19 of 38 (50%) reached −15%.
- **Panic vs knife base rate:** of 37 completed S&P −10% episodes since
  1950, 23 (62%, Wilson 95% 46–76%) were panics that recovered; 14 (38%)
  were knives. By era: 1950–89 10/19 (53%), 1990–2021 11/15 (73%),
  2022+ 2/3 (67%, plus one open episode from 2026-11-20).
- **No condition separates panic from knife (H-127 INCONCLUSIVE).** No
  metric reaches Fisher p < 0.05 in any era; the directions flip between
  eras. The IS-built score is not monotone out of sample. Ship the base
  rate, not a conditional confidence.
- **Partial tranche (H-128): INCONCLUSIVE OOS, and worse than buying all
  at −10% on the full sample.** S&P full median 252d: tranche +12.23%,
  all-in at −10% +15.40%, monthly DCA +6.19%. The tranche helps only in
  knife episodes (median +0.11% vs −7.62% all-in) and costs return in
  panics (+13.34% vs +17.56%).

## H-126 method

- ^GSPC daily closes 1950-01-03..2026-12-29 (price index, no dividends);
  ^NDX 1985-10-01..; SPY/QQQ adjusted closes as a dividend sensitivity.
  Last bar Dec 29, 2026 (Dec 30 session incomplete at run time).
- Signal: first daily close at/below −X% of the trailing 252-trading-day
  closing high, buy at that close, 5 bps. One signal per episode; the
  tier re-arms only when the close is back within 3% of the high.
  Sensitivity: index-dips re-crossing convention (re-arm above the tier).
- Horizons 21/42/63/126/252d. Benchmarks: same-index random-day entry
  (for an event study this is also the h-day buy-and-hold return),
  buy-and-hold CAGR at strategy level, S&P 500 (^GSPC; the asset itself
  for the S&P). Month-end entry median also stored.
- Bootstrap P 10,000 (batched 1,000). IS < 2022-01-01, OOS ≥ 2022-01-01
  headline, IS purge at the boundary. Verdict on the non-overlapping OOS
  set: PASS P ≥ 0.95 + median > random + n ≥ 20; FAIL P ≤ 0.50 or
  median < random; else INCONCLUSIVE.
- Trials: 40 primary cells + 40 re-crossing + 40 independent sets + 40
  SPY/QQQ + 10 knife-buy variant = 170. No parameter was tuned.

Cells show signal median / random-day median.

### ^GSPC: OOS 2022- (independent windows) — headline

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 38 | +4.66 / +1.25 (n=4, P=0.9565) INCONCLUSIVE | +6.56 / +2.36 (n=3, P=0.9136) INCONCLUSIVE | +9.44 / +3.82 (n=3, P=0.9335) INCONCLUSIVE | +19.20 / +7.97 (n=3, P=0.9946) INCONCLUSIVE | +21.28 / +16.51 (n=3, P=0.7578) INCONCLUSIVE |
| -15% | 19 | +6.76 / +1.25 (n=2, P=0.9762) INCONCLUSIVE | +6.76 / +2.36 (n=2, P=0.8994) INCONCLUSIVE | +12.94 / +3.82 (n=2, P=0.9899) INCONCLUSIVE | +14.06 / +7.97 (n=2, P=0.8966) INCONCLUSIVE | +18.62 / +16.51 (n=2, P=0.5997) INCONCLUSIVE |
| -20% | 11 | +1.04 / +1.25 (n=1, P=n/a) FAIL | +14.10 / +2.36 (n=1, P=n/a) INCONCLUSIVE | +4.83 / +3.82 (n=1, P=n/a) INCONCLUSIVE | +6.38 / +7.97 (n=1, P=n/a) FAIL | +16.56 / +16.51 (n=1, P=n/a) INCONCLUSIVE |
| -25% | 8 | +7.94 / +1.25 (n=1, P=n/a) INCONCLUSIVE | +13.74 / +2.36 (n=1, P=n/a) INCONCLUSIVE | +7.03 / +3.82 (n=1, P=n/a) INCONCLUSIVE | +14.98 / +7.97 (n=1, P=n/a) INCONCLUSIVE | +17.91 / +16.51 (n=1, P=n/a) INCONCLUSIVE |

### ^GSPC: Full sample (context)

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 38 | +2.46 / +1.04 (n=38, P=0.9836) PASS | +1.09 / +1.85 (n=37, P=0.2468) FAIL | +2.82 / +2.61 (n=37, P=0.5735) INCONCLUSIVE | +5.96 / +5.00 (n=37, P=0.7237) INCONCLUSIVE | +15.40 / +10.35 (n=37, P=0.9788) PASS |
| -15% | 19 | +3.07 / +1.04 (n=19, P=0.9851) INCONCLUSIVE | +2.29 / +1.85 (n=19, P=0.6202) INCONCLUSIVE | +5.82 / +2.61 (n=19, P=0.9656) INCONCLUSIVE | +6.35 / +5.00 (n=19, P=0.7266) INCONCLUSIVE | +18.32 / +10.35 (n=19, P=0.9833) INCONCLUSIVE |
| -20% | 11 | +1.92 / +1.04 (n=11, P=0.7615) INCONCLUSIVE | +6.31 / +1.85 (n=11, P=0.9934) INCONCLUSIVE | +5.19 / +2.61 (n=11, P=0.8747) INCONCLUSIVE | +9.27 / +5.00 (n=11, P=0.9115) INCONCLUSIVE | +22.90 / +10.35 (n=11, P=0.9926) INCONCLUSIVE |
| -25% | 8 | +7.16 / +1.04 (n=8, P=0.9999) INCONCLUSIVE | +7.59 / +1.85 (n=8, P=0.9979) INCONCLUSIVE | +6.55 / +2.61 (n=8, P=0.9423) INCONCLUSIVE | +9.82 / +5.00 (n=8, P=0.9108) INCONCLUSIVE | +20.40 / +10.35 (n=8, P=0.9618) INCONCLUSIVE |

### ^GSPC: IS <2022 (context)

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 38 | +2.04 / +1.03 (n=34, P=0.9291) INCONCLUSIVE | +0.95 / +1.84 (n=34, P=0.2143) FAIL | +2.49 / +2.54 (n=34, P=0.4752) FAIL | +5.81 / +4.85 (n=34, P=0.7109) INCONCLUSIVE | +15.08 / +9.95 (n=34, P=0.9721) PASS |
| -15% | 19 | +3.07 / +1.03 (n=17, P=0.9808) INCONCLUSIVE | +2.29 / +1.84 (n=17, P=0.6206) INCONCLUSIVE | +5.82 / +2.54 (n=17, P=0.9603) INCONCLUSIVE | +6.35 / +4.85 (n=17, P=0.7221) INCONCLUSIVE | +18.32 / +9.95 (n=17, P=0.9783) INCONCLUSIVE |
| -20% | 11 | +2.00 / +1.03 (n=10, P=0.7866) INCONCLUSIVE | +4.66 / +1.84 (n=10, P=0.9395) INCONCLUSIVE | +5.71 / +2.54 (n=10, P=0.9183) INCONCLUSIVE | +9.62 / +4.85 (n=10, P=0.925) INCONCLUSIVE | +23.74 / +9.95 (n=10, P=0.9925) INCONCLUSIVE |
| -25% | 8 | +6.39 / +1.03 (n=7, P=0.9992) INCONCLUSIVE | +7.17 / +1.84 (n=7, P=0.9928) INCONCLUSIVE | +6.07 / +2.54 (n=7, P=0.8913) INCONCLUSIVE | +4.98 / +4.85 (n=7, P=0.5061) INCONCLUSIVE | +22.89 / +9.95 (n=7, P=0.9729) INCONCLUSIVE |

### ^GSPC: re-crossing convention (index-dips), OOS independent

| Tier | Crossings | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 130 | -1.01 / +1.25 (n=7, P=0.1302) FAIL | -0.82 / +2.36 (n=5, P=0.1138) FAIL | +4.69 / +3.82 (n=4, P=0.6414) INCONCLUSIVE | +14.19 / +7.97 (n=4, P=0.9486) INCONCLUSIVE | +21.28 / +16.51 (n=3, P=0.7578) INCONCLUSIVE |
| -15% | 100 | +3.07 / +1.25 (n=7, P=0.8357) INCONCLUSIVE | +2.48 / +2.36 (n=5, P=0.5171) INCONCLUSIVE | +3.24 / +3.82 (n=5, P=0.4196) FAIL | +4.79 / +7.97 (n=3, P=0.2519) FAIL | +18.62 / +16.51 (n=2, P=0.5997) INCONCLUSIVE |
| -20% | 68 | +4.01 / +1.25 (n=5, P=0.9141) INCONCLUSIVE | +4.66 / +2.36 (n=3, P=0.7592) INCONCLUSIVE | +4.01 / +3.82 (n=3, P=0.5312) INCONCLUSIVE | +10.55 / +7.97 (n=2, P=0.7111) INCONCLUSIVE | +16.56 / +16.51 (n=1, P=n/a) INCONCLUSIVE |
| -25% | 46 | +7.94 / +1.25 (n=1, P=n/a) INCONCLUSIVE | +13.74 / +2.36 (n=1, P=n/a) INCONCLUSIVE | +7.03 / +3.82 (n=1, P=n/a) INCONCLUSIVE | +14.98 / +7.97 (n=1, P=n/a) INCONCLUSIVE | +17.91 / +16.51 (n=1, P=n/a) INCONCLUSIVE |

### ^GSPC: -10% episode + knife-buy confirm

| Set | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|
| knife-buy FULL | +4.57 / +1.04 (n=9, P=0.9962) INCONCLUSIVE | +8.36 / +1.85 (n=9, P=0.9995) INCONCLUSIVE | +11.49 / +2.61 (n=9, P=0.9999) INCONCLUSIVE | +18.12 / +5.00 (n=9, P=0.9997) INCONCLUSIVE | +22.54 / +10.35 (n=9, P=0.9825) INCONCLUSIVE |
| knife-buy OOS | +9.70 / +1.25 (n=1, P=n/a) INCONCLUSIVE | +12.66 / +2.36 (n=1, P=n/a) INCONCLUSIVE | +16.37 / +3.82 (n=1, P=n/a) INCONCLUSIVE | +24.03 / +7.97 (n=1, P=n/a) INCONCLUSIVE | +30.89 / +16.51 (n=1, P=n/a) INCONCLUSIVE |
| plain -10% episodes since 1990 FULL | +2.97 / +1.04 (n=19, P=0.9803) INCONCLUSIVE | +1.71 / +1.85 (n=18, P=0.4738) FAIL | +5.29 / +2.61 (n=18, P=0.9369) INCONCLUSIVE | +11.26 / +5.00 (n=18, P=0.9907) INCONCLUSIVE | +16.71 / +10.35 (n=18, P=0.9588) INCONCLUSIVE |

### ^NDX: OOS 2022- (independent windows) — headline

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 50 | +2.76 / +1.41 (n=7, P=0.6836) INCONCLUSIVE | +9.31 / +2.97 (n=6, P=0.97) INCONCLUSIVE | +10.56 / +4.64 (n=6, P=0.9297) INCONCLUSIVE | +22.64 / +11.13 (n=5, P=0.9882) INCONCLUSIVE | +28.43 / +24.30 (n=3, P=0.695) INCONCLUSIVE |
| -15% | 21 | +5.16 / +1.41 (n=3, P=0.8598) INCONCLUSIVE | +13.00 / +2.97 (n=2, P=0.9667) INCONCLUSIVE | +9.24 / +4.64 (n=2, P=0.7759) INCONCLUSIVE | +13.09 / +11.13 (n=2, P=0.6298) INCONCLUSIVE | +7.82 / +24.30 (n=2, P=0.1084) FAIL |
| -20% | 9 | +10.25 / +1.41 (n=2, P=0.9834) INCONCLUSIVE | +7.66 / +2.97 (n=2, P=0.8195) INCONCLUSIVE | +8.46 / +4.64 (n=2, P=0.7415) INCONCLUSIVE | +17.85 / +11.13 (n=2, P=0.8294) INCONCLUSIVE | +18.47 / +24.30 (n=2, P=0.3075) FAIL |
| -25% | 6 | +3.46 / +1.41 (n=1, P=n/a) INCONCLUSIVE | -2.74 / +2.97 (n=1, P=n/a) FAIL | +6.68 / +4.64 (n=1, P=n/a) INCONCLUSIVE | -9.98 / +11.13 (n=1, P=n/a) FAIL | +9.47 / +24.30 (n=1, P=n/a) FAIL |

### ^NDX: Full sample (context)

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 50 | +4.19 / +1.56 (n=50, P=0.9977) PASS | +6.62 / +3.15 (n=49, P=0.995) PASS | +9.44 / +4.62 (n=49, P=0.9994) PASS | +16.23 / +9.32 (n=48, P=0.9995) PASS | +20.95 / +17.23 (n=47, P=0.8359) INCONCLUSIVE |
| -15% | 21 | +5.01 / +1.56 (n=21, P=0.9926) PASS | +8.55 / +3.15 (n=20, P=0.9966) PASS | +11.94 / +4.62 (n=20, P=0.999) PASS | +19.81 / +9.32 (n=20, P=0.9993) PASS | +31.36 / +17.23 (n=20, P=0.9947) PASS |
| -20% | 9 | +6.80 / +1.56 (n=9, P=0.9927) INCONCLUSIVE | +3.59 / +3.15 (n=9, P=0.5486) INCONCLUSIVE | +8.84 / +4.62 (n=9, P=0.8868) INCONCLUSIVE | +25.50 / +9.32 (n=9, P=0.9983) INCONCLUSIVE | +41.94 / +17.23 (n=9, P=0.9938) INCONCLUSIVE |
| -25% | 6 | +6.28 / +1.56 (n=6, P=0.9737) INCONCLUSIVE | +8.46 / +3.15 (n=6, P=0.9412) INCONCLUSIVE | +12.48 / +4.62 (n=6, P=0.9694) INCONCLUSIVE | +8.65 / +9.32 (n=6, P=0.4559) FAIL | +11.18 / +17.23 (n=6, P=0.2533) FAIL |

### ^NDX: IS <2022 (context)

| Tier | Episodes | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 50 | +4.51 / +1.60 (n=43, P=0.9981) PASS | +5.72 / +3.21 (n=43, P=0.9611) PASS | +9.44 / +4.68 (n=43, P=0.999) PASS | +15.41 / +9.28 (n=43, P=0.9982) PASS | +20.71 / +16.69 (n=42, P=0.8418) INCONCLUSIVE |
| -15% | 21 | +4.59 / +1.60 (n=18, P=0.976) INCONCLUSIVE | +8.05 / +3.21 (n=18, P=0.9887) INCONCLUSIVE | +11.94 / +4.68 (n=18, P=0.9982) INCONCLUSIVE | +19.81 / +9.28 (n=18, P=0.9985) INCONCLUSIVE | +31.86 / +16.69 (n=18, P=0.9925) INCONCLUSIVE |
| -20% | 9 | -0.95 / +1.60 (n=7, P=0.1381) FAIL | +3.59 / +3.21 (n=7, P=0.5413) INCONCLUSIVE | +8.84 / +4.68 (n=7, P=0.8527) INCONCLUSIVE | +25.50 / +9.28 (n=7, P=0.9946) INCONCLUSIVE | +41.94 / +16.69 (n=7, P=0.9858) INCONCLUSIVE |
| -25% | 6 | +9.10 / +1.60 (n=5, P=0.9924) INCONCLUSIVE | +16.91 / +3.21 (n=5, P=0.9986) INCONCLUSIVE | +18.28 / +4.68 (n=5, P=0.994) INCONCLUSIVE | +11.97 / +9.28 (n=5, P=0.6918) INCONCLUSIVE | +12.89 / +16.69 (n=5, P=0.3644) FAIL |

### ^NDX: re-crossing convention (index-dips), OOS independent

| Tier | Crossings | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|
| -10% | 156 | +5.10 / +1.41 (n=10, P=0.9701) INCONCLUSIVE | +7.33 / +2.97 (n=7, P=0.8881) INCONCLUSIVE | +10.56 / +4.64 (n=6, P=0.9297) INCONCLUSIVE | +22.64 / +11.13 (n=5, P=0.9882) INCONCLUSIVE | +28.43 / +24.30 (n=3, P=0.695) INCONCLUSIVE |
| -15% | 58 | +5.16 / +1.41 (n=5, P=0.9092) INCONCLUSIVE | +8.78 / +2.97 (n=3, P=0.8882) INCONCLUSIVE | +9.24 / +4.64 (n=2, P=0.7759) INCONCLUSIVE | +13.09 / +11.13 (n=2, P=0.6298) INCONCLUSIVE | +7.82 / +24.30 (n=2, P=0.1084) FAIL |
| -20% | 49 | +4.15 / +1.41 (n=5, P=0.8074) INCONCLUSIVE | -0.37 / +2.97 (n=4, P=0.2245) FAIL | +0.63 / +4.64 (n=4, P=0.2509) FAIL | +23.57 / +11.13 (n=3, P=0.9692) INCONCLUSIVE | +18.47 / +24.30 (n=2, P=0.3075) FAIL |
| -25% | 32 | -0.44 / +1.41 (n=4, P=0.2774) FAIL | -4.45 / +2.97 (n=2, P=0.1294) FAIL | -0.08 / +4.64 (n=2, P=0.2846) FAIL | -9.98 / +11.13 (n=1, P=n/a) FAIL | +9.47 / +24.30 (n=1, P=n/a) FAIL |

### ^NDX: -10% episode + knife-buy confirm

| Set | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|
| knife-buy FULL | +9.14 / +1.56 (n=9, P=0.9995) INCONCLUSIVE | +14.14 / +3.15 (n=9, P=0.9996) INCONCLUSIVE | +18.93 / +4.62 (n=9, P=0.9997) INCONCLUSIVE | +25.45 / +9.32 (n=9, P=0.9983) INCONCLUSIVE | +40.16 / +17.23 (n=9, P=0.992) INCONCLUSIVE |
| knife-buy OOS | +13.37 / +1.41 (n=1, P=n/a) INCONCLUSIVE | +17.20 / +2.97 (n=1, P=n/a) INCONCLUSIVE | +22.39 / +4.64 (n=1, P=n/a) INCONCLUSIVE | +32.37 / +11.13 (n=1, P=n/a) INCONCLUSIVE | +40.16 / +24.30 (n=1, P=n/a) INCONCLUSIVE |
| plain -10% episodes since 1990 FULL | +4.51 / +1.56 (n=47, P=0.9993) PASS | +6.86 / +3.15 (n=46, P=0.9969) PASS | +10.14 / +4.62 (n=46, P=0.9999) PASS | +16.59 / +9.32 (n=45, P=0.9998) PASS | +21.41 / +17.23 (n=44, P=0.8608) INCONCLUSIVE |


### SPY_adj sensitivity (adjusted, dividends), episode rule

| Tier | Episodes | Period | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|---|
| -10% | 17 | OOS_independent | +3.58 / +1.37 (n=3, P=0.8185) INCONCLUSIVE | +3.06 / +2.60 (n=2, P=0.578) INCONCLUSIVE | +1.20 / +4.14 (n=2, P=0.3269) FAIL | +8.27 / +8.65 (n=2, P=0.5057) FAIL | +8.72 / +18.01 (n=2, P=0.1357) FAIL |
| -10% | 17 | FULL | +2.64 / +1.41 (n=17, P=0.8853) INCONCLUSIVE | +4.72 / +2.45 (n=16, P=0.9412) INCONCLUSIVE | +7.73 / +3.82 (n=16, P=0.9925) INCONCLUSIVE | +13.24 / +7.03 (n=16, P=0.9931) INCONCLUSIVE | +20.39 / +14.76 (n=16, P=0.9523) INCONCLUSIVE |
| -15% | 9 | OOS_independent | +6.88 / +1.37 (n=2, P=0.9764) INCONCLUSIVE | +7.09 / +2.60 (n=2, P=0.9025) INCONCLUSIVE | +13.40 / +4.14 (n=2, P=0.9902) INCONCLUSIVE | +14.91 / +8.65 (n=2, P=0.8998) INCONCLUSIVE | +20.33 / +18.01 (n=2, P=0.6074) INCONCLUSIVE |
| -15% | 9 | FULL | +7.10 / +1.41 (n=9, P=0.9999) INCONCLUSIVE | +4.25 / +2.45 (n=9, P=0.8187) INCONCLUSIVE | +12.30 / +3.82 (n=9, P=1.0) INCONCLUSIVE | +21.41 / +7.03 (n=9, P=1.0) INCONCLUSIVE | +30.95 / +14.76 (n=9, P=0.9991) INCONCLUSIVE |
| -20% | 4 | OOS_independent | +1.16 / +1.37 (n=1, P=n/a) FAIL | +14.34 / +2.60 (n=1, P=n/a) INCONCLUSIVE | +5.23 / +4.14 (n=1, P=n/a) INCONCLUSIVE | +7.24 / +8.65 (n=1, P=n/a) FAIL | +18.51 / +18.01 (n=1, P=n/a) INCONCLUSIVE |
| -20% | 4 | FULL | +3.26 / +1.41 (n=4, P=0.8499) INCONCLUSIVE | +10.65 / +2.45 (n=4, P=0.9986) INCONCLUSIVE | +6.13 / +3.82 (n=4, P=0.7937) INCONCLUSIVE | +0.45 / +7.03 (n=4, P=0.1213) FAIL | +9.41 / +14.76 (n=4, P=0.2613) FAIL |
| -25% | 3 | OOS_independent | n=0 | n=0 | n=0 | n=0 | n=0 |
| -25% | 3 | FULL | +10.85 / +1.41 (n=3, P=0.9995) INCONCLUSIVE | +16.17 / +2.45 (n=3, P=0.9993) INCONCLUSIVE | +9.32 / +3.82 (n=3, P=0.9342) INCONCLUSIVE | -8.81 / +7.03 (n=3, P=0.0194) FAIL | +3.33 / +14.76 (n=3, P=0.1242) FAIL |

### QQQ_adj sensitivity (adjusted, dividends), episode rule

| Tier | Episodes | Period | 21d | 42d | 63d | 126d | 252d |
|---|---|---|---|---|---|---|---|
| -10% | 31 | OOS_independent | +2.86 / +1.46 (n=7, P=0.6945) INCONCLUSIVE | +9.43 / +3.07 (n=6, P=0.9703) INCONCLUSIVE | +10.72 / +4.80 (n=6, P=0.9292) INCONCLUSIVE | +23.07 / +11.39 (n=5, P=0.9883) INCONCLUSIVE | +29.15 / +25.03 (n=3, P=0.6935) INCONCLUSIVE |
| -10% | 31 | FULL | +3.64 / +1.49 (n=31, P=0.9691) PASS | +5.55 / +2.74 (n=30, P=0.9634) PASS | +9.76 / +4.15 (n=30, P=0.9999) PASS | +16.67 / +8.70 (n=29, P=0.9997) PASS | +20.84 / +16.31 (n=28, P=0.82) INCONCLUSIVE |
| -15% | 12 | OOS_independent | +5.24 / +1.46 (n=3, P=0.8621) INCONCLUSIVE | +13.09 / +3.07 (n=2, P=0.9664) INCONCLUSIVE | +9.41 / +4.80 (n=2, P=0.7766) INCONCLUSIVE | +13.41 / +11.39 (n=2, P=0.63) INCONCLUSIVE | +8.43 / +25.03 (n=2, P=0.108) FAIL |
| -15% | 12 | FULL | +4.68 / +1.49 (n=12, P=0.9704) INCONCLUSIVE | +9.23 / +2.74 (n=11, P=0.9965) INCONCLUSIVE | +14.42 / +4.15 (n=11, P=0.9999) INCONCLUSIVE | +21.36 / +8.70 (n=11, P=0.9997) INCONCLUSIVE | +32.11 / +16.31 (n=11, P=0.9929) INCONCLUSIVE |
| -20% | 6 | OOS_independent | +10.31 / +1.46 (n=2, P=0.9835) INCONCLUSIVE | +7.84 / +3.07 (n=2, P=0.8238) INCONCLUSIVE | +8.70 / +4.80 (n=2, P=0.7461) INCONCLUSIVE | +18.30 / +11.39 (n=2, P=0.8339) INCONCLUSIVE | +19.32 / +25.03 (n=2, P=0.3133) FAIL |
| -20% | 6 | FULL | +8.81 / +1.49 (n=6, P=0.9995) INCONCLUSIVE | +11.34 / +2.74 (n=6, P=0.9972) INCONCLUSIVE | +16.97 / +4.15 (n=6, P=0.9995) INCONCLUSIVE | +15.71 / +8.70 (n=6, P=0.9336) INCONCLUSIVE | +19.32 / +16.31 (n=6, P=0.6257) INCONCLUSIVE |
| -25% | 4 | OOS_independent | +3.48 / +1.46 (n=1, P=n/a) INCONCLUSIVE | -2.59 / +3.07 (n=1, P=n/a) FAIL | +6.86 / +4.80 (n=1, P=n/a) INCONCLUSIVE | -9.66 / +11.39 (n=1, P=n/a) FAIL | +10.21 / +25.03 (n=1, P=n/a) FAIL |
| -25% | 4 | FULL | +1.89 / +1.49 (n=4, P=0.5668) INCONCLUSIVE | +1.02 / +2.74 (n=4, P=0.3418) FAIL | +10.58 / +4.15 (n=4, P=0.933) INCONCLUSIVE | -12.17 / +8.70 (n=4, P=0.0244) FAIL | +8.08 / +16.31 (n=4, P=0.2443) FAIL |


## Frequency and escalation

| Decade | S&P −10% episodes | Nasdaq-100 −10% episodes |
|---|---|---|
| 1950s | 4 | – |
| 1960s | 5 | – |
| 1970s | 6 | – |
| 1980s | 4 | 3 (from 1985) |
| 1990s | 5 | 15 |
| 2000s | 3 | 10 |
| 2010s | 6 | 11 |
| 2020s (to Dec 2026) | 5 | 11 |

S&P −10% episodes: 38 total, about 5 per decade (one every ~2 years).
Of them 19 reached −15%, 11 reached −20%, 8 reached −25% before the
episode reset; 1 is still open (2026-11-20, trough −11.84%).
Nasdaq-100: 50 episodes, 21 reached −15%, 9 reached −20%.

Further fall from the −10% signal to the episode trough: S&P median
−4.85%, worst −51.92% (2007-11-26 → 2009-03-09); 50% of episodes fell
another 5%+, 34% another 10%+. Nasdaq median −2.00%, worst −80.26%
(2000-04-03 → 2002-10-07).

## Knife-buy confirmation variant

−10% episode + first alert-stocks-uptrend KNIFE-BUY week (VIX fade +
weekly close in top third of range + dollar below 10-week average, in a
knife week). Feasible from 1990 (^VIX start). S&P: 9 confirmed entries
out of 19 episodes since 1990; full-sample 63d median +11.49% vs +2.61%
random (P=0.9999) vs plain −10% since 1990 +5.29%; OOS n=1. Nasdaq: 9
entries, 63d +18.93% vs +4.62%; OOS n=1. **INCONCLUSIVE** (n < 20), and
the confirmation did not protect in 2008: the 2008-03-20 entry still saw
−49.11% (S&P) within 252d. The knife-buy legs were themselves selected on
full-history evidence (skill caveat), so this is not clean OOS.

## H-127: panic vs knife at the S&P −10% close

Definitions (pre-declared): PANIC = episode trough stays above −20% AND
the close regains the pre-drop 252d high within 252 trading days of the
signal. REAL KNIFE = trough −20% or worse, OR high not regained within
252 trading days. 2026-11-20 is OPEN.

| # | -10% signal | Trough DD % | Further to trough % | Days to regain high | Days high->signal | 252d fwd % | Outcome | VIX/VXO | >30 | Falling 5d | Baa-10y | Credit chg (short) | Widening | Curve 10y-3m | Inverted | DXY < 10w avg | Above 30w MA | 30w MA rising | USREC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1953-06-09 | -14.82 | -3.77 | 189 | 108 | 20.08 | PANIC | n/a | n/a | n/a | 0.73 | -0.09 | no | 0.89 | no | n/a | no | yes | 0 |
| 2 | 1955-10-11 | -10.59 | 0.0 | 23 | 12 | 14.8 | PANIC | n/a | n/a | n/a | 0.62 | 0.03 | yes | 0.9 | no | n/a | yes | yes | 0 |
| 3 | 1956-11-21 | -14.61 | -5.1 | 463 | 77 | -8.51 | KNIFE | n/a | n/a | n/a | 0.83 | 0.14 | yes | 0.44 | no | n/a | no | no | 0 |
| 4 | 1957-08-26 | -20.66 | -11.19 | 267 | 30 | 8.77 | KNIFE | n/a | n/a | n/a | 0.8 | -0.03 | no | 0.77 | no | n/a | no | yes | 0 |
| 5 | 1960-03-04 | -13.56 | -4.34 | 227 | 148 | 17.37 | PANIC | n/a | n/a | n/a | 0.85 | 0.23 | yes | 0.53 | no | n/a | no | no | 0 |
| 6 | 1962-04-30 | -27.97 | -19.8 | 339 | 95 | 6.99 | KNIFE | n/a | n/a | n/a | 1.11 | 0.08 | yes | 1.21 | no | n/a | no | yes | 0 |
| 7 | 1966-05-16 | -22.18 | -13.28 | 244 | 66 | 10.34 | KNIFE | n/a | n/a | n/a | 0.66 | 0.21 | yes | 0.13 | no | n/a | no | yes | 0 |
| 8 | 1968-03-05 | -10.11 | 0.0 | 37 | 110 | 15.74 | PANIC | n/a | n/a | n/a | 1.24 | -0.07 | no | 0.58 | no | n/a | no | yes | 0 |
| 9 | 1969-06-19 | -33.1 | -28.74 | 686 | 134 | -21.32 | KNIFE | n/a | n/a | n/a | 1.2 | -0.17 | no | 0.28 | no | n/a | no | no | 0 |
| 10 | 1971-08-04 | -13.94 | -3.97 | 129 | 68 | 15.45 | PANIC | n/a | n/a | n/a | 2.03 | -0.2 | no | 1.33 | no | yes | no | yes | 0 |
| 11 | 1973-04-27 | -44.11 | -41.92 | 1825 | 73 | -15.9 | KNIFE | n/a | n/a | n/a | 1.32 | -0.01 | no | 0.62 | no | no | no | yes | 0 |
| 12 | 1975-08-08 | -14.14 | -4.57 | 107 | 18 | 20.66 | PANIC | n/a | n/a | n/a | 2.49 | -0.27 | no | 1.93 | no | no | no | yes | 0 |
| 13 | 1977-05-25 | -15.59 | -10.2 | 561 | 171 | 0.03 | KNIFE | n/a | n/a | n/a | 1.7 | 0.04 | yes | 2.83 | no | yes | no | no | 0 |
| 14 | 1978-10-26 | -13.55 | -3.69 | 200 | 32 | 4.13 | PANIC | n/a | n/a | n/a | 1.0 | -0.07 | no | 0.57 | no | yes | no | yes | 0 |
| 15 | 1979-10-25 | -10.25 | -0.13 | 59 | 14 | 29.53 | PANIC | n/a | n/a | n/a | 1.21 | -0.11 | no | -0.93 | yes | no | no | yes | 0 |
| 16 | 1980-03-10 | -17.07 | -7.78 | 87 | 17 | 22.49 | PANIC | n/a | n/a | n/a | 1.16 | -0.46 | no | -0.45 | yes | no | no | yes | 1 |
| 17 | 1981-08-24 | -23.15 | -18.39 | 303 | 185 | -7.48 | KNIFE | n/a | n/a | n/a | 1.89 | -0.44 | no | -0.67 | yes | yes | no | no | 1 |
| 18 | 1984-02-13 | -14.38 | -4.6 | 237 | 87 | 16.5 | PANIC | n/a | n/a | n/a | 1.98 | 0.06 | yes | 2.4 | no | yes | no | no | 0 |
| 19 | 1987-10-15 | -33.51 | -24.88 | 449 | 36 | -7.67 | KNIFE | 27.86 | no | no | 1.64 | -0.3 | no | 2.85 | no | yes | yes | yes | 0 |
| 20 | 1990-01-30 | -10.23 | 0.0 | 82 | 78 | 3.98 | PANIC | 27.25 | no | no | 1.61 | -0.33 | no | 0.51 | no | yes | no | yes | 0 |
| 21 | 1990-08-17 | -19.92 | -9.87 | 124 | 24 | 17.62 | PANIC | 27.53 | no | no | 1.61 | -0.07 | no | 1.08 | no | yes | no | yes | 1 |
| 22 | 1997-10-27 | -10.8 | 0.0 | 28 | 14 | 21.48 | PANIC | 31.12 | yes | no | 1.61 | 0.09 | yes | 0.83 | no | yes | yes | yes | 0 |
| 23 | 1998-08-14 | -19.34 | -9.92 | 70 | 20 | 25.22 | PANIC | 34.34 | yes | no | 1.74 | 0.06 | yes | 0.37 | no | no | no | yes | 0 |
| 24 | 1999-09-29 | -12.08 | -1.65 | 34 | 52 | 12.47 | PANIC | 26.49 | no | no | 2.31 | 0.08 | yes | 1.14 | no | yes | no | yes | 0 |
| 25 | 2000-04-14 | -11.19 | 0.0 | 1788 | 15 | -12.14 | KNIFE | 33.49 | yes | no | 2.53 | 0.37 | yes | 0.04 | no | no | no | yes | 0 |
| 26 | 2000-10-11 | -34.65 | -43.08 | 1664 | 139 | -21.07 | KNIFE | 26.57 | no | no | 2.61 | 0.09 | yes | -0.46 | yes | no | no | yes | 0 |
| 27 | 2007-11-26 | -52.58 | -51.92 | 1343 | 33 | -39.47 | KNIFE | 28.91 | no | no | 2.4 | 0.42 | yes | 0.7 | no | yes | no | yes | 0 |
| 28 | 2010-05-20 | -15.99 | -4.57 | 117 | 19 | 25.38 | PANIC | 45.79 | yes | no | 2.74 | 0.36 | yes | 3.08 | no | no | yes | yes | 0 |
| 29 | 2011-08-04 | -19.39 | -8.4 | 140 | 67 | 15.91 | PANIC | 31.66 | yes | no | 2.77 | 0.04 | yes | 2.45 | no | yes | no | yes | 0 |
| 30 | 2015-08-24 | -12.35 | -1.35 | 221 | 65 | 15.51 | PANIC | 40.74 | yes | no | 3.14 | 0.27 | yes | 1.95 | no | yes | no | yes | 0 |
| 31 | 2016-01-13 | -14.16 | -3.24 | 123 | 163 | 20.11 | PANIC | 25.22 | no | no | 3.28 | 0.04 | yes | 1.86 | no | yes | no | no | 0 |
| 32 | 2018-02-08 | -10.16 | 0.0 | 137 | 9 | 4.99 | PANIC | 33.46 | yes | no | 1.63 | -0.11 | no | 1.3 | no | yes | yes | yes | 0 |
| 33 | 2018-11-23 | -19.78 | -10.69 | 101 | 45 | 19.03 | PANIC | 21.52 | no | no | 2.18 | 0.22 | yes | 0.64 | no | no | no | yes | 0 |
| 34 | 2020-02-27 | -33.92 | -24.89 | 120 | 6 | 27.94 | KNIFE | 39.16 | yes | no | 2.27 | 0.23 | yes | -0.15 | yes | no | yes | yes | 0 |
| 35 | 2022-02-22 | -25.43 | -16.91 | 479 | 34 | -6.79 | KNIFE | 28.81 | no | no | 2.13 | 0.29 | yes | 1.57 | no | no | no | yes | 0 |
| 36 | 2023-10-27 | -10.28 | 0.0 | 24 | 63 | 41.67 | PANIC | 21.27 | no | yes | 1.88 | 0.11 | yes | -0.75 | yes | no | no | yes | 0 |
| 37 | 2025-03-13 | -18.9 | -9.76 | 73 | 16 | 21.33 | PANIC | 24.66 | no | yes | 1.7 | 0.24 | yes | -0.07 | yes | yes | no | yes | 0 |


Notes: 1966-05-16 and 2020-02-27 reached −20%+ but regained the high
within 252 days (still KNIFE by the −20% leg). 1956-11-21, 1977-05-25
and 2000-04-14 never reached −20% but took more than 252 days to regain
the high. Days to regain high counts trading days.

Data notes: VIX from 1990, VXO 1986–89, nothing earlier (so volatility
cannot be tested on 1950–85). Baa−10y: daily BAA10Y from 1986, monthly
BAA−GS10 before (prior month). FRED now serves HY OAS (BAMLH0A0HYM2)
only from 2023-12, so it covers the last two episodes only. Curve:
daily T10Y3M from 1982, monthly GS10−TB3MS before. Dollar from 1971.
USREC is context only (NBER dates are set long after the fact).

### Base rates

| Era | Panic / completed | P(panic) | Wilson 95% |
|---|---|---|---|
| 1950–1989 (IS) | 10/19 | 52.6% | 31.7–72.7% |
| 1990–2021 | 11/15 | 73.3% | 48.0–89.1% |
| 2022+ (OOS) | 2/3 | 66.7% | 20.8–93.9% |
| All | 23/37 | 62.2% | 46.1–75.9% |

### Conditions at the −10% signal: panic share by bucket

| Condition (bucket) | 1950–89 | 1990–2021 | 2022+ | All | Fisher p (all) |
|---|---|---|---|---|---|
| VIX/VXO > 30 | 0/0 | 6/8 (75%) | 0/0 | 6/8 (75%) | 1.00 |
| VIX/VXO ≤ 30 | 0/1 | 5/7 (71%) | 2/3 (67%) | 7/11 (64%) | |
| VIX falling 5d | 0/0 | 0/0 | 2/2 | 2/2 | 1.00 |
| VIX rising 5d | 0/1 | 11/15 (73%) | 0/1 | 11/17 (65%) | |
| Credit widening (short) | 3/7 (43%) | 8/12 (67%) | 2/3 (67%) | 13/22 (59%) | 0.74 |
| Credit not widening | 7/12 (58%) | 3/3 (100%) | 0/0 | 10/15 (67%) | |
| Credit widening (long, ~2m) | 4/8 (50%) | 8/12 (67%) | 2/3 (67%) | 14/23 (61%) | 1.00 |
| Credit not widening (long) | 6/11 (55%) | 3/3 (100%) | 0/0 | 9/14 (64%) | |
| Credit level > IS median 1.20 | 5/9 (56%) | 11/15 (73%) | 2/3 (67%) | 18/27 (67%) | 0.45 |
| Credit level ≤ 1.20 | 5/10 (50%) | 0/0 | 0/0 | 5/10 (50%) | |
| Curve inverted | 2/3 (67%) | 0/2 (0%) | 2/2 | 4/7 (57%) | 1.00 |
| Curve not inverted | 8/16 (50%) | 11/13 (85%) | 0/1 | 19/30 (63%) | |
| Dollar below 10w avg | 3/6 (50%) | 8/9 (89%) | 1/1 | 12/16 (75%) | 0.43 |
| Dollar above 10w avg | 3/4 (75%) | 3/6 (50%) | 1/2 | 7/12 (58%) | |
| Above 30w MA | 1/2 (50%) | 3/4 (75%) | 0/0 | 4/6 (67%) | 1.00 |
| Below 30w MA | 9/17 (53%) | 8/11 (73%) | 2/3 (67%) | 19/31 (61%) | |
| 30w MA rising | 8/13 (62%) | 10/14 (71%) | 2/3 (67%) | 20/30 (67%) | 0.39 |
| 30w MA falling | 2/6 (33%) | 1/1 | 0/0 | 3/7 (43%) | |
| Fast drop (≤ 73 trading days high→signal, IS median) | 6/10 (60%) | 9/12 (75%) | 2/3 (67%) | 17/25 (68%) | 0.47 |
| Slow drop | 4/9 (44%) | 2/3 (67%) | 0/0 | 6/12 (50%) | |
| Recession month (USREC=1) | 1/2 | 1/1 | 0/0 | 2/3 | 1.00 |
| No recession | 9/17 (53%) | 10/14 (71%) | 2/3 (67%) | 21/34 (62%) | |

Reading: every bucket sits near the base rate once n is counted. The
largest gaps (dollar below its 10w average 1990–2021 89% vs 50%; curve
inverted 1990–2021 0/2) rest on 2–9 episodes and reverse sign in
1950–89 (dollar below: 50% vs 75%). Credit widening, the gate that helps
−20% single-stock dips, does not separate S&P −10% panics from knives.
Verdict H-127: **INCONCLUSIVE** (no discriminator; OOS n=3).

### Confidence to ship in an alert

Ship the base rate only: "since 1950, 23 of 37 completed S&P −10%
episodes (62%) were panics that stayed above −20% and regained the high
within 12 months; 11 of 38 (29%) became −20%+ bears." Do not print a
condition-adjusted probability: no condition earned one. The open
2026-11-20 episode (VIX 35.89, credit widening, curve not inverted) is
the next out-of-sample case.

## H-128: partial tranche

1/3 at the −10% episode close; the other 2/3 at the first of −20% or a
knife-buy confirmation inside the episode, otherwise at the episode
reset. Compared with all-in at −10% and monthly DCA (1/12 per month for
12 months). Value 252 trading days after the −10% signal, idle cash 0%,
5 bps per buy. Episodes overlap in places; paired bootstrap on episodes.

| Series / era | n | All-in at −10% median | Tranche median | Monthly DCA median | Tranche − all-in (median) | Boot P(tranche > all-in) | Boot P(tranche > DCA) |
|---|---|---|---|---|---|---|---|
| S&P 1950–89 | 19 | +10.29% | +10.48% | +6.19% | −5.08% | 0.115 | 0.988 |
| S&P 1990–2021 | 15 | +15.85% | +13.00% | +7.07% | −0.49% | 0.391 | 0.994 |
| S&P 2022+ (OOS) | 3 | +21.27% | +23.66% | +4.79% | +2.39% | 0.745 | 1.000 |
| S&P all | 37 | +15.40% | +12.23% | +6.19% | −4.51% | 0.202 | 1.000 |
| Nasdaq pre-2022 | 43 | +20.46% | +13.86% | +10.03% | −6.48% | 0.000 | 1.000 |
| Nasdaq 2022+ (OOS) | 4 | +27.40% | +27.37% | +9.88% | +0.17% | 0.624 | 0.832 |

By outcome, S&P all: panic episodes all-in +17.56% vs tranche +13.34%;
knife episodes all-in −7.62% vs tranche +0.11% (DCA −0.34%). Worst S&P
episode: all-in −39.50%, tranche −37.14%, DCA −34.27% (2007-11-26).

Verdict H-128: **INCONCLUSIVE** OOS (n=3 S&P, n=4 Nasdaq). Full sample:
tranche does not beat all-in at −10% (median −4.51pp, P=0.20), and beats
monthly DCA only because both dip entries beat slow DCA over the next
year. The tranche is loss insurance in knives, paid for in panics.

## Caveats

OOS 2022–2026 has 3–7 index episodes per tier; one era, clustered
entries. Price index excludes dividends (~3–4%/yr before 1980, ~1.5%
now), which shifts signal and benchmark alike. Episode rule (reset
within 3%) splits some long bears into separate episodes on the
Nasdaq. Bootstrap P treats episodes as independent. Educational
analysis, not financial advice.

Self-audit: independent recomputation of S&P −10% episodes = 38 and
OOS 63d median +9.44% matched results.json.
