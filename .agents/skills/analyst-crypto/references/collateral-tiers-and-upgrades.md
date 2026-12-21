# Collateral tiers (C1-C4) and like-for-like upgrade rules

Moved from the former overview-crypto-portfolio skill (Dec 21, 2026 consolidation). Dated APYs/TVLs in the known-vault lists are provenance only - re-pull live net APY after fees before quoting.

### Upgrade recommendations

After the rotation summary, compare the **AVAILABLE POOLS** tables from `fetch_apys.py` against each portfolio position and give concrete upgrade suggestions. The script outputs raw pool data — you do the reasoning here.

For each stablecoin position, check AVAILABLE POOLS for the relevant chain and flag any upgrade worth acting on:

```
UPGRADE: [Position label]
  Current:  X.XX% ($XX,XXX) — Collateral: C1 (wstETH/cbBTC/WETH)
  Better:   [project] — [symbol] on [chain] @ Y.YY% (TVL $ZM) — Collateral: C1
  Gain:     +X.XX% = +$YYY/yr
  Gas:      ~$0.10 gas (Base)  |OR|  ~$15-30 gas (mainnet)
  Link:     https://defillama.com/yields/pool/<pool-id>
```

If collateral tier increases, replace the upgrade block with a warning block instead:

```
⚠️ RISK MISMATCH — [Position label]
  Current:  X.XX% — Collateral: C1 (cbBTC/WETH — blue-chip)
  Candidate: [project] — [symbol] @ Y.YY% — Collateral: C3 (USDe/PT tokens — synthetic)
  Verdict:  SKIP — collateral risk increase. Not a like-for-like upgrade.
  If you want C3 exposure: verify vault at https://app.morpho.org/base/vault/<addr>
```

**Collateral risk classification — apply BEFORE recommending any pool:**

Every current position has an implied collateral tier. Every recommended pool must match or be safer. Never recommend a higher-risk collateral tier without an explicit warning.

| Tier | Collateral accepted | Examples |
|---|---|---|
| **C1 — Blue-chip** | Native ETH/BTC and their direct wrappers only | WETH, cbETH, wstETH, cbBTC, WBTC |
| **C2 — Stable/RWA** | Regulated stablecoins, T-bill-backed assets | USDC, USDT, EURC, sDAI, USD0 |
| **C3 — Synthetic** | Delta-neutral or algorithmic stablecoins | USDe, USDtb, FRAX, GHO, eUSD |
| **C4 — Structured** | Fixed-maturity tokens, LP positions, yield-bearing derivatives | PT-* (Pendle), LP tokens, ERC-4626 wrappers of the above |

**Rule: match tiers, never silently upgrade risk.** If the current position is C1, only recommend C1 or C2 targets. If recommending C3/C4, add an explicit block-letter warning:
```
⚠️ COLLATERAL RISK INCREASE: this vault lends against [USDe/PT tokens/etc.] —
   synthetic/structured collateral with depeg or maturity risk. Different risk
   profile from your current position. Verify vault composition at morpho.org
   before moving.
```

**Known vault collateral tiers (Base):**
- Morpho Seamless USDC / Gauntlet USDC Prime → **C1** (cbBTC, wstETH, WETH)
- Morpho Universal USDC → **C1** (cbBTC, wstETH, WETH — currently idle at 0%)
- Morpho BBQUSDC (Steakhouse High Yield, `0xBEEFA7B8...`) → **C3/C4** — includes USDe, USDtb, likely PT tokens. Do NOT recommend as a like-for-like upgrade from C1.
- Avantis Junior USDC → junior tranche (first-loss vs trader P&L) — structural risk, flag separately
- Morpho MWUSDC / STEAKUSDC → **C1–C2** (verify on morpho.org before recommending)
- Fluid-lending USDC (`7372edda` on DeFiLlama) → **C1** (ETH-backed, straightforward lending)

**Known vault collateral tiers (Ethereum):**
- Aave-v3 USDC Umbrella (`6f00d46b` on DeFiLlama, 7.13%, TVL $56M) → **C1** — battle-tested, blue-chip collateral, top recommendation for ETH USDC positions
- Aave-v3 USDT Umbrella (`a90d554a` on DeFiLlama, 6.27%, TVL $84M) → **C2** — best option for idle USDT
- Fluid-lending USDC (`4438dabc` on DeFiLlama, 6.29%, TVL $114M) → **C1** (ETH-backed)
- **Fluid-lite USDC (`488f06db` on DeFiLlama, ~8.44%) → C3/C4 — DO NOT RECOMMEND as C1 upgrade.** Leveraged loop vault: deposits USDC → converts to sUSDe/syrupUSDC/syrupUSDT/sUSDai → posts as collateral → borrows USDC → loops. Yield comes from synthetic leverage, not blue-chip lending. $21M bad debt March 2026 (Resolv exploit), $215K key compromise May 2026. Explicitly classified as "Higher Risk" by Summer.fi governance.
- Morpho ALPHAUSDCDELTAV2 (21.78%) → **C4** — delta-neutral strategy, complex, verify before touching
- Morpho FAUSDE (7.86%) → **C3** — backed by USDe (Ethena synthetic)
- Aave-v3 GHO Umbrella (6.51%) → **C3** — GHO is Aave's own synthetic stablecoin
- Maple Syrup USDC/USDT → **C3** — institutional credit risk (private loans to institutions), not collateral-backed like Morpho/Aave

**Reasoning rules (collateral-aware):**
- Recommend if gain ≥ 1.5% APY AND TVL > $5M AND collateral tier matches current position
- Prefer same-chain upgrades (cheaper gas)
- Base gas ~$0.10/tx; ETH mainnet ~$15-30/tx — state break-even days
- 0% idle positions: any C1/C2 yield is better than 0%; still flag if only C3/C4 options exist
- HLP vault: event-driven (lumpy) — note, don't blindly recommend exiting
- Always verify unknown vault collateral at `https://app.morpho.org/base/vault/<address>` before recommending
- Include DeFiLlama link, +$X/yr gain, gas cost, and collateral tier in every recommendation

