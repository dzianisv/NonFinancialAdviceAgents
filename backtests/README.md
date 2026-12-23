# backtests/ — strategy registry

> **Entrypoint: the `financial-advisor` skill** ([`.agents/skills/financial-advisor/`](../.agents/skills/financial-advisor/SKILL.md),
> Dec 17 2026; the owner's `AGENTS.md`
> loads it first for any investing advice). It routes questions to
> the specialist skills and here for proof. [hypotheses.md](hypotheses.md)
> is the ledger; no advice from this repo without its proof gate —
> book citation (title + author) or suite + head + OOS + n, FAIL
> rows banned, UNTESTED watch-only. Check the ledger and the
> literature before running a new test; don't reinvent the wheel.

> **Hypothesis ledger: [hypotheses.md](hypotheses.md)** — every investing hypothesis we have had, one row each (PASS/FAIL/INCONCLUSIVE/RUNNING/UNTESTED). A new hypothesis gets a row there before any suggestion based on it; UNTESTED = watch-only.

Every strategy/backtest, documented, committed, synced with GitHub
(audit Dec 16, 2026). Standard layout per suite: `test.py`, `readme.md`
(recap, tables, verdict, beta/alpha vs S&P 500, OOS limits), `log`,
`img/chart.webp` (strategy vs S&P 500 vs buy-and-hold, alpha/beta
annotated). Method: backtest skill (`.agents/skills/backtest/SKILL.md`) —
benchmark always (random-day + buy-and-hold + S&P 500), IS <2022 /
OOS >=2022 headline, PASS = bootstrap P>=0.95 + OOS median > random +
n>=20, FAIL = P<=0.50 or median < random, else INCONCLUSIVE.
OOS is a filter, not a certificate (one macro era, clustered entries,
overlapping windows). Educational analysis, not financial advice.

## Registry — sorted by verdict strength

| Suite | Question | Verdict | OOS CAGR | Beta (OOS) | Alpha OOS | Readme |
|---|---|---|---:|---:|---:|---|
| dip-regime-gates | Buy -20% dips only when credit widening (HYG/LQD 21d <0)? | **PASS** (widening); narrowing FAIL | +35.4% | 1.06 | +22.0% | [readme](dip-regime-gates/readme.md) |
| knife-stack | -20% dip + safety filters (PEG/earnings/congress)? | **PASS** base dip; filters FAIL (hurt) | +26.1% | 1.06 | +15.4% | [readme](knife-stack/readme.md) |
| options-flow | Drawdown tiers + straddle-low proxy entry? | **PASS** -20/-25% tiers; straddle proxy INCONCLUSIVE, real straddle UNTESTABLE (paid data) | n/a (legacy) | n/a | n/a | [readme](options-flow/readme.md) |
| index-dips | When to buy VOO/QQQ/Mag-7 dips (-10..-50%)? | VOO/QQQ **no tier proven**; Mag-7 pooled -25% **PASS** 21/42d | wait-20% VOO 7.21% full | 1.00 | ~0% | [readme](index-dips/readme.md) |
| ptr | Copy congress PTR filings? | **PASS 21d only**, FAIL 63d; Pelosi FAIL | n/a (legacy) | n/a | n/a | [readme](ptr/readme.md) |
| lump-vs-split | Lump sum vs split 3/6/12m into VOO? | Lump wins median; split = drawdown insurance (Den prefers split) | split12 median 1.400/36m | 1.00 | ~0% | [readme](lump-vs-split/readme.md) |
| weinstein | Stage-2 entry / Stage-4 exit (100 names, 2010-2026)? | INCONCLUSIVE entry, FAIL 126d; Stage-4 exit PASS 21d only | +13.1% | 0.75 | +6.0% | [readme](weinstein/readme.md) |
| lynch-agent-walkforward | Full Lynch agent walkforward, monthly? | INCONCLUSIVE 21/42d, FAIL 63d — no proven edge | n/a (full +24.4%) | 1.01 full | see readme | [readme](lynch-agent-walkforward/readme.md) |
| deep-dip | Buy deeper dips -30..-50%? | FAIL -35/-40%; -50% PASS 252d only | +14.7% | 1.16 | +5.7% | [readme](deep-dip/readme.md) |
| insider | Officer/insider buy clusters? | FAIL/INCONCLUSIVE; clusters ~nonexistent in mega-caps | +5.7% | 0.46 | +2.2% | [readme](insider/readme.md) |
| public-smh | Public.com SMH dip-in-uptrend agent? | **FAIL** OOS, loses to SMH hold and VOO OOS | +7.4% | 0.48 | +4.8% | [readme](public-smh/readme.md) |
| public-smh-improve | Improved SMH dip variants? | **FAIL**; -8% PASS = multiple-testing false positive | +7.4% | 0.48 | +4.8% | [readme](public-smh-improve/readme.md) |
| peter-lynch-fundamentals | Trailing PEG <1 buy? | **FAIL** all horizons | n/a (legacy) | n/a | n/a | [readme](peter-lynch-fundamentals/readme.md) |
| weinstein-technical | Stage-2 entry (first version)? | Superseded by `weinstein/` powered rerun | n/a (legacy) | n/a | n/a | [readme](weinstein-technical/readme.md) |
| public-dip-in-uptrend | Public dip-in-uptrend asset sweep? | FAIL vs buy-and-hold; superseded by `public-smh/` | n/a (full-period only) | n/a | n/a | [readme](public-dip-in-uptrend/readme.md) |
| public-mag7-golden-cross | Mag-7 golden cross template? | FAIL / watch-only (36% win, median -8.4%) | n/a (legacy) | n/a | n/a | [readme](public-mag7-golden-cross/readme.md) |
| daytrade | Intraday crypto/equity candidates? | **FAIL** all, loses to buy-and-hold after costs | n/a (legacy) | n/a | n/a | [readme](daytrade/readme.md) |
| archive | Superseded single-file scripts | Evidence trail only, not citable | n/a | n/a | n/a | [readme](archive/readme.md) |
| results | Cached summaries of loose root scripts | Evidence trail only, not citable | n/a | n/a | n/a | [readme](results/readme.md) |

S&P 500 (VOO) reference: CAGR full 2016-2026 +13.9%, OOS 2022-2026 +9.4%,
beta 1.00, alpha 0. Pooled fully-invested construction + hindsight
universe flatter strategy CAGR/alpha — stated in each readme. Legacy
suites (n/a) predate the beta/alpha layout; verdict rests on the OOS
median-vs-random test in their readme.

**Only clean proven entry rule: buy first -20%/-25% close, strongest when
credit is widening. VOO/QQQ: hold/recurring, do not wait for a dip level.**

## Legacy loose scripts (pre-house-standard)

## How to run

Always run **from the repo root** so the `report/img/` output path resolves:

```bash
# from /Users/engineer/workspace/backtest
python3 backtests/crash_protection_backtest.py
```

Deps: `yfinance matplotlib pandas numpy requests`. pandas freq string is `'M'` (not `'ME'`). yfinance's
sqlite cache occasionally throws "database is locked" / all-NaN tickers — `robust_download()` retries;
if a ticker still comes back empty, just re-run.

## Act on it today

| Script | What it does |
|--------|--------------|
| **`v3_allocate_today.py`** | Reads live prices and prints **today's** v3 Balanced allocation in actual dollars + shares for a given `--capital` (default $1M), the deployment schedule (Foundation/DCA/Dip-reserve), the current market regime, and the live S&P drawdown → which dip tier fires now. `--json` for automation. Notification-first; places no trades. Run: `python3 backtests/v3_allocate_today.py --capital 1000000` |

## The two that matter (current strategy — v3)

| Script | What it shows | Result file |
|--------|---------------|-------------|
| **`v3_proxy_backtest.py`** | **The actual v3 Balanced allocation** (each sleeve → long-history proxy, spliced onto the real ETF) + dip-reserve ladder, through dot-com/GFC/COVID/2022, plus a real-ETF-only 2019-2026 cross-check. Proves v3 on its own numbers (DD −27% vs S&P −55%; +73% lost decade; but lags in bulls). | `results/v3_proxy_summary.txt` |
| **`crash_protection_backtest.py`** | Generic all-weather / permanent / golden-butterfly / trend vs S&P & QQQ across dot-com, GFC, COVID, 2022 (2000-2026). The structural-edge evidence v3 is derived from. | `results/crash_protection_summary.txt` |
| **`fundamental_screens_backtest.py`** | Investable factor/selection ETFs (MOAT, COWZ, RPV, VLUE, SPHQ, QUAL, MTUM, SCHD, NOBL, USMV) vs SPY — survivorship/look-ahead safe. Shows selection ≠ alpha. | `results/fundamental_screens_summary.txt` |

## Exploratory backtests (the v1/v2 journey)

These tested entry-timing and selection ideas that were **superseded** (see
[`../strategy/`](../strategy/README.md)). Kept as the evidence trail; many have known biases (see
caveats in `../AGENTS.md`).

| Script | Strategy | Note |
|--------|----------|------|
| `backtest.py` | Dip-tranche vs lump-sum / DCA (VOO/QQQ/VXUS) | v1 — beat benchmarks on VXUS only |
| `quarterly_fan_chart.py`, `quarterly_starts_backtest.py` | Entry-point sensitivity | v1 |
| `value_factor_backtest.py`, `quality_factor_backtest.py`, `momentum_backtest.py` | Classic factors | v2 |
| `sector_rotation_backtest.py`, `tech_concentration_backtest.py` | Rotation / concentration | v2 |
| `congressional_backtest.py`, `congressional_quarterly_starts.py`, `congress_combined_quarterly.py`, `insider_backtest.py` | "Smart money" copy | v2 — weak/noisy |
| `pead_backtest.py`, `social_momentum_backtest.py`, `wheel_strategy_backtest.py` | Event/social/options | v2 — weak or biased |
| `morningstar_backtest.py` | Price-proxy "undervalued" screen | v2 — lost to VOO (the flawed proxy that motivated the clean test) |
| `era_2005_2020_backtest.py`, `alternatives_quarterly.py`, `tldr_chart.py` | Multi-era + master comparison | v2 |
| `publish_report.py`, `publish_report_v2.py` | Telegraph publishers | tooling (see `../AGENTS.md`) |

Full strategy index with key numbers and known biases: [`../AGENTS.md`](../AGENTS.md).
