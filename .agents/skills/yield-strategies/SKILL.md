---
name: yield-strategies
description: Guide for querying DeFi yield and APY data using get_yield_pools. Covers pool filtering by token, chain, protocol, category, stablecoin-only mode, and capacity assessment. Explains APY conventions, lending vs borrowing rates, and sort options. Use when users ask about yields, APY, lending rates, borrowing costs, best pools, or DeFi yield strategies.
---

# DeFi Yield Strategies

## APY Convention

APY values are **already percentages**: `apy = 2.32` means 2.32%.

Do NOT multiply by 100. This is the most common mistake when working with yield data.

## Net APY verification

**Live net APY rule (vault yields).** Never quote a DeFiLlama pool APY (`yields.llama.fi`, `defillama.com/yields/pool/...`) alone as a vault's actual yield. DeFiLlama can report a gross, lagged, or market-level rate and does not show curator/performance fees. Before citing or recommending any vault or lending pool, pull the live **net APY after curator/performance fees** from the protocol's own API or app, matched by chain + contract address (not by symbol — several vaults can share one symbol):

- Morpho vaults: `POST https://api.morpho.org/graphql` → v1 `vaults { state { apy netApy fee } }`, v2 `vaultV2s { apy netApy performanceFee }`. `apy` is gross; `netApy` is after the curator/performance fee. Quote `netApy` and the fee. (GraphQL is deprecated, removal 2027-01-31; REST `/v0/vaults-v1|vaults-v2/{chainId}:{address}` gives the fee (`fee_wad` / `performance_fee_wad`), and REST `apy-averages` is a trailing average that is not the spot net rate — never present it as live net APY.)
- Fluid, Aave, Kamino, Maple, Euler, Beefy and others: the protocol's own app/API net supply rate after any vault/performance fee (e.g. Beefy `/apy/breakdown` shows `beefyPerformanceFee`).
- DeFiLlama is fine for discovery, 30-day history, and TVL context — never as the quoted vault yield.

In every yield comparison, show **curator/performance fee** and **live net APY** side by side, with source and fetch time. If DeFiLlama's figure differs from the protocol's net rate, flag the gap and use the protocol's net rate. If the protocol net rate cannot be fetched, print `[UNAVAILABLE]` / `[VERIFY LIVE]` — do not fall back to DeFiLlama.

## Tool: `defillama:get_yield_pools`

### Filtering Guide

| Want | Parameter | Example |
|------|-----------|---------|
| Pools with specific token | `token` | `"coingecko:ethereum"` |
| Pools on specific chain | `chain` | `"ethereum"` |
| Pools from specific protocol | `protocol` | `"aave"` |
| Pools from protocol category | `category` | `"Lending"`, `"DEXes"` |
| Only stablecoin pools | `stablecoin_only` | `true` |
| Minimum APY threshold | `min_apy` | `5` (= 5%) |
| Minimum TVL | `min_tvl` | `1000000` (= $1M) |
| Include borrow-side data | `include_borrow` | `true` |

### Key Distinction

- **"ETH pools"** = **token** filter: `token: "coingecko:ethereum"`
- **"Pools on Ethereum"** = **chain** filter: `chain: "ethereum"`

### Token Family Matching

The `token` param expects canonical token keys (e.g., `coingecko:ethereum`) and uses `dim.pool_set()` for family resolution. `coingecko:ethereum` finds pools containing ETH, wETH, stETH, cbETH, and all other variants in the ETH family -- not just native ETH.

### Sort Options

`sort_by` accepts strings like: `"apy desc"`, `"tvl desc"`, `"apy_base desc"`, `"apy_reward desc"`

### Returned Columns

Each result includes: `symbol`, `protocol` (sub-protocol slug), `parent_protocol`, `category`, `chain`, `apy`, `apy_base`, `apy_reward`, `apy_base_borrow`, `apy_reward_borrow`, `tvl`, `total_supply`, `total_borrow`

### Historical Data & Volatility

- Use `period` param (`7d`, `30d`, `90d`, `180d`, `365d`) for daily APY/TVL time-series history
- Use `include_volatility: true` to add APY volatility stats (`apy_avg_30d`, `apy_median_30d`, `apy_std_30d`, `cv_30d`) — current queries only
- Use `start_date` / `end_date` for custom date ranges (overrides `period`)

## Borrowing Costs

For lending protocols, borrowing rate data is available:

- `apy_base_borrow`: Base borrowing cost (what you pay)
- `apy_reward_borrow`: Reward offset on borrowing (incentives you earn)
- Net borrow cost = `apy_base_borrow - apy_reward_borrow`

Use `include_borrow: true` to ensure borrow columns are populated.

## Capacity Assessment

When allocating capital, check pool TVL. Allocating more than 10% of a pool's TVL may cause significant rate impact or slippage. Larger pools absorb capital more easily.

**Lending TVL caveat:** DefiLlama `tvl` / `tvlUsd` on lending reserves is **available liquidity**, not total deposits. Example: Save USDC can print ~$4.3M available while the reserve holds ~$17.8M deposits. For Save/Solend and Kamino, pair the DefiLlama print with the protocol APIs (`https://api.save.finance/v1/reserves/?ids=<reserve>`, `https://api.kamino.finance/kamino-market/<market>/reserves/metrics`) before sizing a deposit.

## Examples

**Example 1:**
User: "Best stablecoin lending yields"
Tool call: `defillama:get_yield_pools(stablecoin_only: true, category: "Lending", sort_by: "apy desc")`

**Example 2:**
User: "Top ETH yield pools with over $1M TVL"
Tool call: `defillama:get_yield_pools(token: "coingecko:ethereum", min_tvl: 1000000, sort_by: "apy desc")`

**Example 3:**
User: "Cheapest borrowing rates for stablecoins on Arbitrum"
Tool call: `defillama:get_yield_pools(stablecoin_only: true, chain: "arbitrum", category: "Lending", include_borrow: true, sort_by: "apy_base_borrow asc")`

**Example 4:**
User: "Where can I earn yield on USDC?"
Tool call: `defillama:get_yield_pools(token: "coingecko:usd-coin", sort_by: "apy desc", min_tvl: 100000)`

**Example 5:**
User: "Aave yields on Ethereum"
Tool call: `defillama:get_yield_pools(protocol: "aave", chain: "ethereum", sort_by: "apy desc")`
