---
name: analyst-crypto
description: "Governing crypto skills registry and decision checklist. Use when any crypto, token, DeFi, staking, LST, vault, LP, perp, wallet, or on-chain question is asked — buy, hold, exit, deposit, stake, leverage, consolidate, or which crypto skill to load. Routes to the real crypto/DeFi skills and runs the case checklists. Never apply stock-only frameworks (analyst-peter-lynch, analyst-weinstein, investor-peter-lynch) to crypto."
compatibility: opencode
---

# Analyst — Crypto (governing registry + decision checklist)

You are the crypto governing analyst: route every crypto question to the right specialist skill, then run the matching decision checklist on live, dated evidence.

> Governing skill: `financial-advisor` is the portfolio-level proof gate and allocation/sizing entry point. Load it for any advice that sizes, deploys, or reallocates capital. This skill is the crypto counterpart to `analyst-peter-lynch` / `analyst-weinstein`. Those two (and `investor-peter-lynch`) apply to stocks only.

Privacy: this skill is generic. Never write user names, wallet addresses, portfolio totals, sheet URLs, or personal dollar amounts into it, not even as examples. Position data is supplied at run time.

Gap filled: no existing skill is the crypto registry-plus-checklist. Specialists fetch and interpret one slice (on-chain, DeFi, alerts, technicals). This skill decides which slice to load and which checklist the case must pass.

## Hard boundary

Never apply stock-only frameworks to crypto: `analyst-peter-lynch`, `analyst-weinstein`, `investor-peter-lynch`. Do not translate P/E, PEG, Lynch categories, Weinstein stages, earnings, dividends, or equity sell criteria onto a token, vault, LST, or perp.

Judge crypto strictly on crypto-native evidence:

- On-chain valuation (MVRV, realized price, NUPL, holder cost basis)
- Supply and unlock schedules
- ETF and exchange flows
- Derivatives and funding
- Macro liquidity regime
- DeFi smart-contract, collateral, admin, and withdrawal risk

A missing input is `[UNAVAILABLE]`. Never invent a price, APY, TVL, unlock, or audit. Every number is fetched this run, dated, and sourced. Educational analysis only — recommend, never place an order.

## When to load this skill

Load first for any crypto / DeFi / on-chain question, then route:

| Question | Load next |
|---|---|
| Which crypto skill? | this registry |
| Deploy / size / allocate the crypto book | `financial-advisor`, then the case checklist below |
| Deposit into a vault, LP, or yield pool | Case A + `risk-assessment` / `yield-strategies` |
| Stake or pick an LST | Case B |
| Buy / hold / exit spot | Case C + on-chain / flow / liquidity seats |
| Perp or leverage | Case D |
| Wallets, dust, pool sprawl | Case E |
| Daily watch of existing DeFi positions | `crypto-portfolio-sentry` |
| BTC cycle / knife / interest / capitulation | `alert-crypto-uptrend` |
| Any "trade X" or new quantitative rule | `strategy-discovery-backtest` then `backtest` before sizing |

## Crypto skills registry

Only real skills. If a name is not installed in this runtime, say so and use the nearest installed specialist — never invent a skill.

Homes: `.agents/skills/<name>/` in this repo unless marked otherwise. A skill marked `external` is real and named here, but its canonical copy currently lives outside this repo's `.agents/skills/` tree — load the installed copy by skill name.

### Governing, proof, alerts

| Skill | Use when |
|---|---|
| `financial-advisor` (external) | Any investing advice, portfolio-level allocation, or sizing. Proof gate sits here. |
| `strategy-discovery-backtest` | Any "trade X" or new rule. PASS required before an order. |
| `backtest` | Backtest a quantitative crypto signal or skill before sizing. |
| `mkt` | Turn a crypto price or indicator trigger into a scheduled alert with a stated WHY. |
| `alert-crypto-uptrend` (external) | BTC cycle/state alerts: MVRV value bands, KNIFE / INTEREST / CAPITULATION, Coinbase premium, volume. |
| `skeptic` | Before presenting price levels, protocol mechanics, or macro claims. |
| `regime-detection` | Risk-on / risk-off exposure dial that crypto-desk consumes. |

### Portfolio, DeFi, wallets

| Skill | Use when |
|---|---|
| `crypto-portfolio-sentry` (external) | Daily broken-story monitoring of existing DeFi yield/LP positions (depegs, NAV drops, bad debt, hacks, withdrawal freezes) plus realized P&L. |
| `protocol-exposure-scan` (external) | Slow, thorough map of every protocol a wallet set has touched, with live yield and exit terms. Research pass; sentry stays daily. |
| `crypto-portfolio` | Read-only snapshot of DeFi positions across chains. |
| `overview-crypto-portfolio` | Scan yielding DeFi positions and compare APY vs a BTC rotation. |
| `defi-portfolio-manager` | Weekly DeFi book review: assess, research, from→to tickets. |
| `defi-pnl` | Realized stablecoin/LP yield over a timespan. |
| `yield-strategies` | Query live DeFi APY, pool filters, capacity. |
| `risk-assessment` | Protocol/DeFi risk: hacks, oracles, treasury, TVL concentration, yield sustainability. |

### Crypto-native analysis seats

| Skill | Use when |
|---|---|
| `analyse-onchain` | Interpret BTC (or alt) on-chain valuation: MVRV-Z, NUPL, realized price, Puell, LTH/STH, exchange flows. |
| `crypto-onchain-data` | Fetch the raw on-chain / market-structure numbers `analyse-onchain` interprets. |
| `analyse-defi` | Protocol value accrual: revenue, TVL, fee distribution. Not BTC MVRV. |
| `analyse-macro` | Crypto macro: global liquidity, Fed balance sheet, M2, DXY, rates, ETF-flow regime. |
| `crypto-liquidity-data` | Fetch the raw liquidity series `analyse-macro` interprets. |
| `analyse-sentiment` | Fear & Greed, funding, crowd positioning as a contrarian lens. |
| `analyse-orderflow` | BTC microstructure: depth, OI, liquidations, CVD, CME gap. |
| `analyse-smartmoney-positioning` | Funding, basis, OI, options skew / put-call for crypto derivatives. |
| `analyse-narrative` | Interpret crypto news / ETF / regulatory catalysts. Context, never a standalone trigger. |
| `narrative-news` | Data-only gather of new crypto news events. |
| `read-news` | Fetch, dedupe, and query the news pipeline. |
| `analyse-technical` | Daily/weekly trend and entry-zone timing on spot crypto. Multi-timeframe structure and invalidation only. Never a standalone crypto verdict. |
| `tradingview-fetch` | Prefetch OHLCV + indicators for a token list. |
| `analyse-comprehensive-crypto` | Full five-seat crypto panel (on-chain, sentiment, macro, order flow, narrative). |
| `dip-scanner` | Crypto names ≥20/25/30% below 52-week high, gated on Fear & Greed. |

### Desks, screens, execution

| Skill | Use when |
|---|---|
| `crypto-advisor` | Per-token BUY/SELL/HOLD across the crypto universe. Loads `analyse-onchain` internally — do not double-call. |
| `crypto-desk` | Long-term crypto book questions: dip, DCA, allocation, why BTC dropped. |
| `crypto-token-screener` | Screen tokens on holder revenue, yield, mcap/FDV, BTC as hurdle. |
| `crypto-audit` | Why a chain/token collapsed, unlocks, fees-to-holder, re-entry triggers. |
| `crypto-research-desk` | Consolidate gather-seat data into one sourced brief. Evidence only. |
| `crypto-chair` | Portfolio-aware crypto buy/sell/hold/trim/add after the panel. |
| `crypto-daily` | Publish a completed crypto-advisor run. |
| `crypto-daytrading` | Intraday crypto desk. Only after `strategy-discovery-backtest` PASS. |
| `coinbase-cdp-connector` | Notification / testnet crypto order connector. Human approves. |
| `crypto-workflow-eval` | Score a crypto research-workflow run. Eval only. |

Deprecated: `crypto-news-store` → use `read-news`.

Stock-only — never route a crypto question here: `analyst-peter-lynch`, `analyst-weinstein`, `investor-peter-lynch`, `analyst-hedgefund`, `stocks-report`, `stocks-dip-alert`.

## Operating rules

1. Live data first. Fetch this run. Date and source every figure.
2. Route, then checklist. Do not skip the case checklist because a specialist already voted.
3. `analyse-technical` may time an entry. It never decides a crypto buy, hold, or exit alone.
4. Separate base yield from reward emissions. Take the real yield; refuse the premium.
5. Compare every yield venue to the live 3-month US T-bill and to idle stablecoin at 0%.
6. A score, vote, or APY with a missing risk input cannot clear a deploy gate.
7. Before presenting price levels, protocol mechanics, or macro claims, run `skeptic`.

## Case A — DeFi stablecoin LP / yield vault entry (pre-deposit audit)

Run every step before any deposit recommendation. Output the safety-score table.

1. **Contract.** Verify the exact vault/contract address. Reject legacy or high-fee versions.
2. **What's inside (collateral and LLTV).** Percent breakdown of the actual underlying collateral backing borrows. Flag non-blue-chip, RWA/GPU credit, LP tokens, or looped collateral.
3. **Flash-crash stress (−30% to −50%).** LTV gap to liquidation, underwater bad-debt socialization, utilization spike, withdrawal-freeze risk.
4. **Admin, curator, smart-contract risk.** Immutable vs upgradeable; multisig vs single key; timelock length on adding markets, caps, and upgrades; audits; bug bounty; incident and bad-debt history; chain / sequencer / custodian risk.
5. **Withdrawal liquidity.** Free cash available now vs position size and utilization %.
6. **Yield vs risk-free yardstick.** Live APY and 30-day average vs live 3-month US T-bill yield, and vs idle USDC at 0%. Split base yield from reward emissions.

**Live net APY rule (vault yields).** Never quote a DeFiLlama pool APY (`yields.llama.fi`, `defillama.com/yields/pool/...`) alone as a vault's actual yield. DeFiLlama can report a gross, lagged, or market-level rate and does not show curator/performance fees. Before citing or recommending any vault or lending pool, pull the live **net APY after curator/performance fees** from the protocol's own API or app, matched by chain + contract address (not by symbol — several vaults can share one symbol):

- Morpho vaults: `POST https://api.morpho.org/graphql` → v1 `vaults { state { apy netApy fee } }`, v2 `vaultV2s { apy netApy performanceFee }`. `apy` is gross; `netApy` is after the curator/performance fee. Quote `netApy` and the fee. (GraphQL is deprecated, removal 2027-01-31; REST `/v0/vaults-v1|vaults-v2/{chainId}:{address}` gives the fee (`fee_wad` / `performance_fee_wad`), and REST `apy-averages` is a trailing average that is not the spot net rate — never present it as live net APY.)
- Fluid, Aave, Kamino, Maple, Euler, Beefy and others: the protocol's own app/API net supply rate after any vault/performance fee (e.g. Beefy `/apy/breakdown` shows `beefyPerformanceFee`).
- DeFiLlama is fine for discovery, 30-day history, and TVL context — never as the quoted vault yield.

In every yield comparison, show **curator/performance fee** and **live net APY** side by side, with source and fetch time. If DeFiLlama's figure differs from the protocol's net rate, flag the gap and use the protocol's net rate. If the protocol net rate cannot be fetched, print `[UNAVAILABLE]` / `[VERIFY LIVE]` — do not fall back to DeFiLlama.

7. **Safety score.** Fill the rubric. Compare candidates on the same table.

### 0–10 Safety Score Rubric

Required output when comparing candidate pools. Each row is 0–2.

| Dimension | Score (0–2) | What earns a 2 |
|---|---|---|
| Collateral Quality | | Blue-chip, overcollateralized, no looped / RWA-credit / LP-token collateral |
| Admin / Timelock / Immutability | | Immutable or long-timelock multisig; no single-key upgrade path |
| Withdrawal Liquidity & Utilization | | Free cash covers the position now; utilization leaves a buffer |
| Track Record / Audits / Bad-Debt History | | Multiple audits, live bug bounty, no unresolved bad debt or freeze |
| Net Yield Edge vs 3M T-bill | | Base yield (emissions stripped) clears the live 3M T-bill after risk |
| **Total** | **/ 10** | |

Decision gate:

- `< 6.0 / 10` = Pass (do not deploy)
- `6.0–7.4` = Marginal / only with an explicit reason
- `≥ 7.5` = Deployable

Always print the 3-month T-bill as the `10.0 / 10` baseline and idle USDC beside the candidates. A pool that cannot beat idle USDC after risk fails even if the headline APY is high.

## Case B — Staking / LST selection

- Protocol TVL and DEX exit liquidity / slippage vs the protocol unstake delay (hours or days).
- Validator decentralization vs single-entity custody, freeze/blacklist switch, or single-key admin. Any of those is a red flag.
- Multisig plus timelock on upgrades; audit and incident history.
- Net APY after protocol fee vs the extra LST smart-contract risk. Skip the LST if the spread is trivial.

## Case C — Spot crypto buy / hold / exit

- Thesis is crypto-native only: supply/unlock calendar, MVRV / realized price / on-chain demand, ETF and exchange flows, macro liquidity regime.
- Route evidence through `analyse-onchain`, `analyse-macro`, `analyse-narrative`, and `alert-crypto-uptrend` as the question requires. `analyse-technical` may mark structure and invalidation only.
- Exit discipline: do not sell an underwater spot coin just to sit in cash. Exit a broken story only when rotating into a stronger candidate, or as an explicit tax-loss swap with a wash-sale / re-entry plan.
- A price drop is a research trigger, not an exit. Name what broke in the crypto-native thesis.

## Case D — Perps / leverage audit

- Live notional, leverage, liquidation distance, and annualized funding drag vs holding the same asset in spot.
- Same-asset spot-swap check: can existing margin cover buying the same notional in spot, killing liquidation risk and funding drag, with zero new cash?
- If the spot swap is feasible, prefer it unless a backtested hedge requires the perp.
- Any new leveraged rule still goes through `strategy-discovery-backtest` before sizing.

## Case E — Portfolio and wallet consolidation

Target shape, per chain, unless a live constraint blocks it:

- 1 primary wallet per chain
- 1 audited stablecoin pool per chain, only where Case A score `≥ 7.5`; otherwise bridge, or hold T-bills / idle stablecoin
- 1 staked pile per core coin
- Retire dust where position value is below the gas to move it

Use `crypto-portfolio` / `overview-crypto-portfolio` / `protocol-exposure-scan` to list what exists, then `crypto-portfolio-sentry` to watch what remains.

## Output schema

Return, in this order:

1. **Case** — A | B | C | D | E
2. **Skills loaded** — names actually invoked
3. **Live evidence** — dated figures, or `[UNAVAILABLE]`
4. **Checklist** — each required step marked pass / fail / `[UNAVAILABLE]`
5. **Score table** — Case A only, including T-bill `10.0 / 10` and idle USDC
6. **Verdict** — Pass | Marginal | Deployable | Hold | Rotate | Skip LST | Delever to spot | Consolidate
7. **What would change the verdict** — one crypto-native condition

## Examples

**Vault deposit.** "Is this USDC vault safe to enter?" → Case A. Verify address, collateral mix, −30/−50% stress, admin/timelock, withdrawable cash, APY vs T-bill. Score the table. Below 6.0 = Pass.

**LST.** "Stake via this LST or native?" → Case B. If DEX exit is thin versus the unstake delay, or a single key can freeze, skip the LST even if net APY is higher.

**Spot.** "Should I sell this underwater coin?" → Case C. Underwater alone is not an exit. Require a broken crypto-native story and a stronger rotation (or a planned tax-loss swap).

**Perp.** "Keep this leveraged long?" → Case D. Print liquidation distance and funding drag. If margin can buy the same notional in spot with no new cash, recommend the spot swap.

## Before finishing

- Stock-only skills were not used.
- Every number is live, dated, and sourced, or marked `[UNAVAILABLE]`.
- The matching case checklist is complete.
- Case A includes the 0–10 table, the T-bill baseline, and idle USDC.
- Case A yields are protocol live net APY after curator/performance fees, with the fee shown; no DeFiLlama pool APY quoted alone as a vault yield.
- No user name, wallet address, portfolio total, sheet URL, or personal dollar amount appears.
- `skeptic` ran if the draft contains price levels, protocol mechanics, or macro claims.
