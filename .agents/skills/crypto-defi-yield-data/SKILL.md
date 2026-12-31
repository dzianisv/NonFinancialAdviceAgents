---
name: crypto-defi-yield-data
description: "Shared crypto/DeFi data core for analyst-crypto, crypto-portfolio-sentry, crypto-defi-portfolio-manager and crypto-alert-uptrend. Canonical home of the live net APY after curator/performance fees rule (Morpho v1/v2 GraphQL + REST fee note, 2027-01-31 GraphQL retirement, Fluid/Aave/Kamino/Maple/Euler/Beefy, match by chain + contract address, never DeFiLlama alone). Owns the shared fetchers: tbill.py, fetch_apys.py, morpho_vault_status.ts, hyperliquid_status.ts, merkl_rewards.ts, portfolio_cache.ts, the multi-chain lister/ scripts, and references for pool discovery and position listing. Use when a crypto skill or question needs a live net APY, vault lifecycle status, Hyperliquid/Merkl figures, the T-bill yardstick, pool discovery, or a multi-chain position list."
---

> **Local configuration:** If `~/.config/crypto-defi-yield-data/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `CRYPTO_DEFI_YIELD_DATA_CONFIG` selects another config file; `CRYPTO_DEFI_YIELD_DATA_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# crypto-defi-yield-data — shared crypto/DeFi data core

One home for the data rules and fetchers the crypto skills share, so each of them stays focused on its own job and every rule lives in exactly one place:

| Skill | Its job | Uses this core for |
|---|---|---|
| `analyst-crypto` | Hub/router; decision checklists Cases A–E | Live net APY, T-bill yardstick, pool discovery, risk-free comparison inputs |
| `crypto-portfolio-sentry` | Daily broken-story watch, deep scan, history audit | Live net APY, multi-chain position lister, T-bill |
| `crypto-defi-portfolio-manager` | Weekly review, caps, from→to tickets, scan workflow | Live net APY, pool discovery, vault status, Hyperliquid, Merkl, wallet cache |
| `crypto-alert-uptrend` | BTC cycle alerts | Nothing required; T-bill if a yield comparison is requested |

Routing in: `analyst-crypto` is the hub. This core is a data layer; it does not make buy/hold/exit decisions.

Privacy: this skill is generic. Never write wallet addresses, wallet labels, personal names, portfolio totals or sheet URLs into it. Addresses come from the command line or the gitignored cache at run time.

## Live net APY rule (canonical)

**Live net APY rule (vault yields).** Never quote a DeFiLlama pool APY (`yields.llama.fi`, `defillama.com/yields/pool/...`) alone as a vault's actual yield. DeFiLlama can report a gross, lagged, or market-level rate and does not show curator/performance fees. Before citing or recommending any vault or lending pool, pull the live **net APY after curator/performance fees** from the protocol's own API or app, matched by chain + contract address (not by symbol — several vaults can share one symbol):

- Morpho vaults: quote `netApy` (after the curator/performance fee) and the fee. GraphQL (`POST https://api.morpho.org/graphql` → v1 `vaults { state { apy netApy fee } }`, v2 `vaultV2s { apy netApy performanceFee }`) serves `netApy` until it retires on 2027-01-31 (`apy` is gross). Morpho REST has no spot `netApy` field: `/v0/vaults-v1/{chainId}:{address}` gives the fee (`fee_wad`), `/v0/vaults-v2/{chainId}:{address}` gives `performance_fee_wad` / `management_fee_wad`, and REST `apy-averages` / `apy/history` are trailing/period averages — never present them as live net APY. After GraphQL retires, read live net APY and fee from the Morpho app for that chain + vault address, or label a REST trailing average as a trailing average with its lookback; otherwise print `[UNAVAILABLE]`.
- Fluid, Aave, Kamino, Maple, Euler, Beefy and others: the protocol's own app/API net supply rate after any vault/performance fee (e.g. Beefy `/apy/breakdown` shows `beefyPerformanceFee`).
- DeFiLlama is fine for discovery, 30-day history, and TVL context — never as the quoted vault yield.

In every yield comparison, show **curator/performance fee** and **live net APY** side by side, with source and fetch time. If DeFiLlama's figure differs from the protocol's net rate, flag the gap and use the protocol's net rate. If the protocol net rate cannot be fetched, print `[UNAVAILABLE]` / `[VERIFY LIVE]` — do not fall back to DeFiLlama.

### Protocol sources

- **Morpho:** see the Morpho bullet above. Vault lifecycle / deprecation: `bun .agents/skills/crypto-defi-yield-data/scripts/morpho_vault_status.ts <wallet> [--chains 1,8453]` (exits 2 if any held vault is delisted, deposit-disabled or ~0% APY).
- **Fluid lending:** `GET https://api.fluid.instadapp.io/v2/lending/{chainId}/tokens` (verified live 2026-12-21 for chain 1 and 8453). Match the fToken by `address` (and `asset.symbol`). `supplyRate` is the base supply rate in basis points (523 = 5.23%); `rewardsRate` is incentives; `totalRate` = supply + rewards. Quote base and rewards separately. `convertToAssets` / `convertToShares` give the live share price; `liquiditySupplyData.withdrawable` is withdrawable liquidity.
- **Aave, Kamino, Maple, Euler, Beefy and others:** the protocol's own app/API net supply rate after any vault/performance fee (e.g. Beefy `/apy/breakdown` shows `beefyPerformanceFee`).
- **T-bill yardstick:** `python3 .agents/skills/crypto-defi-yield-data/scripts/tbill.py` — live 3-month US T-bill from the Treasury.gov daily yield curve (`3 Mo` column). Do not use FRED `DGS3MO` CSV; it 403s or times out.

## Shared scripts

Run from the repo root.

| Script | Purpose |
|---|---|
| `scripts/tbill.py` | Live 3-month T-bill yield |
| `scripts/fetch_apys.py` | Live portfolio APYs (Morpho v1+v2, DeFiLlama discovery for Maple/LIDO/ExtraFi/Avantis, Ethena, Hyperliquid HLP) plus a DeFiLlama discovery list of top stable pools. Discovery only: re-pull protocol net APY before quoting |
| `scripts/morpho_vault_status.ts` | Held Morpho vaults by address: listed / warnings / netApy; flags DEAD vaults |
| `scripts/hyperliquid_status.ts` | Hyperliquid perp account, positions, vault deposits incl. HLP, spot priced off perp marks |
| `scripts/merkl_rewards.ts` | Merkl earned / claimed / claimable rewards, priced by canonical address |
| `scripts/portfolio_cache.ts` | Wallet registry + dated position cache in `.cache/defi-portfolio-manager/crypto-portfolio.csv` (gitignored; path kept for continuity) |
| `scripts/lister/` | Multi-chain position lister: `defi_positions.py` (DeBank/Zerion), `zerion_positions.py`, `ton_positions.py`, `hyperliquid_positions.py`, `aster_positions.py`, `solend_positions.py`, `wallets.example.yaml` |

Tests: `bun test .agents/skills/crypto-defi-yield-data/scripts/`

## References

- [references/yield-strategies.md](references/yield-strategies.md) — pool discovery, DeFiLlama filters and caveats (lending TVL is available liquidity), borrowing costs, capacity.
- [references/position-lister.md](references/position-lister.md) — multi-chain position listing and DeFi snapshot procedure, pricing and spam/poison filters.
