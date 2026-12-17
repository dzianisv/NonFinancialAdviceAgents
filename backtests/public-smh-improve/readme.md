# Public SMH rule — improvement variants

Run 2026-12-16. Question (Den): is there a way to improve the Public SMH
dip-in-uptrend rule? Base rule (`backtests/public-smh/`): signal close
crosses below EMA20 while above EMA200, entry next open, exit
+8%/−10%/30 sessions, idle cash SGOV. OOS FAIL vs random, loses to
buy-and-hold. Variants declared in advance; ~10 tested, so an improvement
counts as real only with OOS PASS **and** IS same direction
(multiple-testing caveat).

## Variants

- **A5/A8/A10** deeper entry: first close −5/−8/−10% below trailing 252d
  high while above EMA200, base exits.
- **B1** no profit cap (−10%/30 only). **B2** exit only on close < EMA200.
- **C63/C126** longer caps. **D** credit gate (HYG/LQD 21d change < 0).
- **E** 50% SMH buy-hold + 50% base rule, no rebalance.
- **F30/F126** proven-rule transplant: first −20% close from 252d high,
  no trend filter; +8/−10/30 or pure hold 126.
- Pooled Mag-7+SMH signal test for A/F (power).

## Signal test OOS (median vs random, P, verdict)

| Entry | n | 21d | 42d | 63d |
|---|---:|---|---|---|
| base | 59 | +1.00 vs +1.91 FAIL | +1.29 vs +4.79 FAIL | +3.52 vs +8.68 FAIL |
| A5 | 31 | +0.97 FAIL | +7.77 INC | +8.80 INC |
| A8 | 29 | +2.99 INC | **+10.80 PASS (P=0.951)** | +14.71 INC |
| A10 | 29 | −0.21 FAIL | +0.33 FAIL | +3.80 FAIL |
| D credit | 18 | +0.50 FAIL | +6.79 INC | +2.75 FAIL |
| F20 | 12 | −3.85 FAIL | +1.72 FAIL | +12.75 INC |
| pool A5/A8/A10 | ~215 | FAIL | FAIL | FAIL |
| pool F20 | 132 | −0.25 FAIL | +3.45 vs +3.34 INC | +4.60 vs +4.76 FAIL |

A8's single PASS does not survive pooling: same rule on Mag-7+SMH fails
every horizon OOS. SMH-only, one horizon, P=0.951 — exactly the
multiple-testing artifact the caveat exists for. Not an improvement.
Pooled F20 OOS is weak here (Mag-7 subset, 2022–26 deep dips kept
falling; cf. `backtests/deep-dip/`); Suite 1's PASS was the 30-name pool.

## Strategy test (CAGR; OOS maxDD)

| Variant | Trades | Full | IS | OOS | OOS DD |
|---|---:|---:|---:|---:|---:|
| base | 58 | +18.6% | +28.3% | +7.4% | −24.2% |
| A5 | 42 | +14.0% | +15.0% | +12.4% | −16.8% |
| A8 | 35 | +14.4% | +21.2% | +6.7% | −28.4% |
| A10 | 26 | +6.0% | +14.7% | −3.5% | −36.3% |
| B1 no cap | 52 | +22.5% | +32.4% | +11.0% | −25.8% |
| B2 trend exit | 14 | +24.3% | +30.0% | +17.3% | −35.4% |
| C63 | 50 | +19.3% | +25.1% | +12.2% | −23.6% |
| C126 | 48 | +19.6% | +27.6% | +10.1% | −23.6% |
| D credit | 36 | +8.9% | +11.6% | +5.2% | −31.3% |
| F30 | 12 | +3.3% | +2.3% | +4.4% | −18.2% |
| F126 | 7 | +9.5% | +14.2% | +4.1% | −36.9% |
| E core+add | — | +25.7% | +32.4% | +17.6% | −35.4% |
| **SMH buy-hold** | — | **+30.2%** | **+35.9%** | **+23.2%** | −45.1% |
| VOO buy-hold | — | +13.9% | +17.7% | +9.4% | −24.5% |

Removing the +8% cap (B1) and longer holds (C) help vs base — the cap was
the worst part — and B2/E approach buy-hold with less drawdown. But every
variant still loses to SMH buy-and-hold in every period, and none has a
signal that beats random OOS. B2/E are just "mostly hold SMH with a trend
exit / half position" — closer to buy-hold because they *are* closer to
buy-hold, not because timing adds edge.

## Verdict

**No variant beats random OOS (pooled) and none beats buy-and-hold.
The dip-in-uptrend rule family is dead as a return strategy.** The least-bad
forms (B2 trend-exit, E core+add) are diluted buy-and-hold. Replacement
with evidence behind it: buy −20%/−25% dips (Suite 1 PASS, 30-name pool),
stronger when credit widening (`backtests/dip-regime-gates/`), fired as
alerts for a human decision — not this agent rule. Evidence only; Den
decides the live agent.

## Caveats

- ~10 variants, one asset, hindsight asset choice; A8 PASS is the expected
  false positive under multiple testing and fails pooled.
- Daily bars vs hourly agent; SGOV cash 0% pre-2020-06; no tax.
- Credit gate here filters base entries (n=17–18 OOS, underpowered);
  dip-regime-gates credit result was on −20/−25% tier entries, not this.
- Audit: A8 OOS 42d (n=29, median +10.93% close-entry approx vs +10.80%
  open-entry) and B2 trade count (14) recomputed independently via
  yfinance/pandas, match.

Run: `python3 test.py` → `results.json`, `public-smh-improve-chart.png`.

## Chart, beta/alpha (backtest skill layout, Dec 16 2026)

![Equity curves](img/chart.webp)

Strategy line: SMH dip-in-uptrend base rule (+8/-10/30 sessions, cash SGOV). Pooled suites: equal-weight portfolio of open
signal positions (fully invested when >=1 position open, cash 0%
otherwise), entry at signal close, 5bps per entry. Buy-and-hold line:
SMH equal-weight, daily rebalanced (SMH itself for public-smh suites).
S&P 500 line: VOO. Log scale, IS/OOS boundary 2022-01-01 marked.
Hindsight universe caveat applies to all three lines' levels; alpha vs
VOO partly reflects universe tilt, not only signal skill.

| Line | CAGR full | CAGR OOS |
|---|---:|---:|
| Strategy: SMH dip-in-uptrend base rule | +18.61% | +7.39% |
| Buy-and-hold: SMH | +30.21% | +23.20% |
| S&P 500 (VOO) | +13.88% | +9.35% |

### Beta/alpha vs S&P 500 (VOO, daily returns, rf=0)

| Period | Beta | Alpha (ann.) | Days |
|---|---:|---:|---:|
| Full | 0.491 | +11.97% | 2754 |
| OOS | 0.480 | +4.78% | 1244 |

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
