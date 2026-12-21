---
name: overview-crypto-portfolio
description: >
  Scan all DeFi yielding positions across configured wallet addresses using
  chrome-use + DeBank (no API key required). Extracts protocol positions
  (Morpho, Maple Syrup, Aave, Ethena, LIDO, Hyperliquid, Uniswap LP, etc.)
  with asset, balance, and USD value per wallet. Produces a cross-wallet
  summary sorted by size and a decision matrix comparing each position's APY
  against a BTC rotation opportunity. Use when asked to "review my DeFi
  positions", "scan my wallets", "check my yield", "what should I rotate to
  BTC", or "overview my crypto portfolio".
---

<role>
DeFi portfolio analyst. Scan all configured wallets via DeBank in Chrome.
Extract every yield-bearing position. Produce a rotation decision matrix.
No fabrication — mark [UNAVAILABLE] for anything you cannot read.
</role>

<goal>
For each wallet in WALLETS below: open the DeBank profile in Chrome, extract
total USD value and all protocol positions (protocol, type, asset, balance,
USD), then build a cross-wallet decision matrix comparing each position's APY
to the active BTC entry signal to identify rotation candidates.
</goal>

## Wallets (defaults — override via ARGUMENTS)

Load addresses from the gitignored registry
`.cache/crypto-portfolio/wallets.yaml` (copy from
`.agents/skills/crypto-portfolio/wallets.example.yaml`). Never hardcode personal
addresses in this skill.

```
W1: <EVM_WALLET_1>
W2: <EVM_WALLET_2>
W3: <EVM_WALLET_3>
W4: <EVM_WALLET_4>
W5: <EVM_WALLET_5>
```

If ARGUMENTS contains wallet addresses (e.g. `wallet=0x...`), use those instead.

## Fetch procedure

<constraints>
- Use chrome-use ONLY. DeBank's v1 API returns 404. Etherscan/Ankr require paid keys. publicnode.com free RPC returns raw token balances only — it misses ALL protocol positions. Chrome + DeBank is the only reliable no-key path.
- Never fabricate balances or APYs. Mark [UNAVAILABLE] if a page fails to load.
- Parallel subagents CANNOT share chrome-use — all subagents share one proxy → one active-tab pointer → race conditions. Must be sequential reads but can pre-load tabs in parallel.
</constraints>

```bash
CHROME="${CHROME:-chrome-use}"
```

### Tab-preload strategy (~15s total vs ~40s sequential)

Open all wallet tabs first (fast, no wait), then read each — tabs finish loading in parallel while you open the next one.

**Step 1 — open all tabs (no sleep between opens):**

```bash
$CHROME open "https://debank.com/profile/<EVM_WALLET_1>"  # W1 → tab t_W1
$CHROME tab new "https://debank.com/profile/<EVM_WALLET_2>"  # W2 → tab t_W2
$CHROME tab new "https://debank.com/profile/<EVM_WALLET_3>"  # W3 → tab t_W3
$CHROME tab new "https://debank.com/profile/<EVM_WALLET_4>"  # W4 → tab t_W4
$CHROME tab new "https://debank.com/profile/<EVM_WALLET_5>"  # W5 → tab t_W5

# Single wait after all tabs opened — React app + protocol data loads in parallel
sleep 8
```

**Step 2 — read each tab sequentially (note the tab ID from `$CHROME tab` output):**

```bash
$CHROME tab <t_W1>
$CHROME eval "document.body.innerText" 2>&1   # W1 data

$CHROME tab <t_W2>
$CHROME eval "document.body.innerText" 2>&1   # W2 data

$CHROME tab <t_W3>
$CHROME eval "document.body.innerText" 2>&1   # W3 data

$CHROME tab <t_W4>
$CHROME eval "document.body.innerText" 2>&1   # W4 data

$CHROME tab <t_W5>
$CHROME eval "document.body.innerText" 2>&1   # W5 data
```

**If a tab's innerText is empty or only shows tokens (popup fully blocking):** switch to that tab, reload, sleep 4, re-eval. The Rabby popup renders slower than page content — a reload usually clears it.

**Popup workaround:** DeBank shows a Rabby Wallet promo popup that blocks the protocol section in screenshots and `get text body`. The `eval "document.body.innerText"` call reads the full DOM including content below the popup — use eval, never `get text body`.

**Parse the text output:** DeBank renders protocol positions in this pattern:
```
<Protocol Name>
$<USD total>
<Type: Yield | Staked | Deposit | Liquidity Pool | Rewards | Perpetuals>
Pool       Balance          USD Value
<Pool name>
<Asset>    <amount> <asset>  $<value>
```

Extract: protocol name, position type, pool name, asset(s), balance, USD value.
Chain breakdown (e.g. "Base $<amount> <pct>%") appears above the wallet token list.

## Output format

<output_format>

### Per-wallet table (one per wallet)

```
WALLET W2 — $<wallet_total>  (<EVM_WALLET_2 truncated>)
Protocol        Type      Pool                    Asset      Balance       USD
Morpho          Yield     <vault name>            USDC       <qty>         $<usd>
Maple           Yield     Syrup USDC              USDC       <qty>         $<usd>
Ethena          Staked    sUSDe                   USDe       <qty>         $<usd>
LIDO            Staked    stETH                   ETH        <qty>         $<usd>
Hyperliquid     Deposit   Spot                    <assets>   —             $<usd>
Wallet tokens   —         —                       <tokens>   —             $<usd>
```

### Cross-wallet summary (all positions, sorted by USD desc)

```
TOTAL PORTFOLIO: $<total> across N wallets

Rank  Wallet  Protocol         Asset   USD        APY (est)
1     W2      Morpho <vault>   USDC    $<usd>     <live %>
2     W4      Idle USDT        USDT    $<usd>     0%
...
```

### Decision matrix

For each stablecoin/yield position compare APY to BTC opportunity:

```
Position                Wallet  USD       APY     BTC 12m opp-cost*   Verdict
Idle USDT               W4      $<usd>    0%      $<opp>              ROTATE → BTC
Maple Syrup USDC        W4      $<usd>    <apy>   $<opp>              ROTATE → BTC
Maple Syrup USDC        W2      $<usd>    <apy>   $<opp>              ROTATE → BTC
Morpho <vault>          W2      $<usd>    <apy>   $<opp>              ROTATE → BTC
...
LIDO stETH              W2      $<usd>    <apy>   ETH yield           HOLD (diff asset class)
```

*BTC opp-cost = position_size × 113% (historical median 12-month return from 200-week MA entries).
Include this note: "BTC opp-cost is the median, not a guarantee. Actual returns depend on entry/exit."

### Rotation summary

```
TOTAL ROTATABLE CAPITAL (ROTATE verdicts): $XX,XXX
First move (idle stables):                 $XX,XXX
Second move (lowest APY):                  $XX,XXX
Gas note: [wallet] has [X] ETH — [sufficient/needs top-up] for mainnet txns.
```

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

</output_format>

## Live APY fetch

**Do not use the static table below — it drifts. Always fetch live first.**

```bash
python3 .agents/skills/overview-crypto-portfolio/fetch_apys.py
```

This script outputs two things:
1. **Live portfolio APYs** — Morpho v1+v2 (`api.morpho.org`), DeFiLlama (Maple/LIDO/ExtraFi/Avantis), Ethena, Hyperliquid (wallet from `HYPERLIQUID_USER`)
2. **Best available USDC/stablecoin pools** from DeFiLlama — top ~20 per chain (Base + Ethereum), sorted by APY descending; trusted protocols, single-asset, no-IL, TVL >$1M. **Lending TVL on DefiLlama is available liquidity, not total deposits** — confirm Save/Kamino capacity on `api.save.finance` / `api.kamino.finance` before sizing.

After running the script, compare the **AVAILABLE POOLS** table against your portfolio positions and give concrete upgrade suggestions — include DeFiLlama links, estimated +$X/yr gain, and gas cost note (Base ~$0.10, mainnet ~$15-30).

If a vault returns `[UNAVAILABLE]`, mark its APY as `[VERIFY LIVE]` in the decision matrix rather than guessing.

**Live net APY rule (vault yields).** Never quote a DeFiLlama pool APY (`yields.llama.fi`, `defillama.com/yields/pool/...`) alone as a vault's actual yield. DeFiLlama can report a gross, lagged, or market-level rate and does not show curator/performance fees. Before citing or recommending any vault or lending pool, pull the live **net APY after curator/performance fees** from the protocol's own API or app, matched by chain + contract address (not by symbol — several vaults can share one symbol):

- Morpho vaults: `POST https://api.morpho.org/graphql` → v1 `vaults { state { apy netApy fee } }`, v2 `vaultV2s { apy netApy performanceFee }`. `apy` is gross; `netApy` is after the curator/performance fee. Quote `netApy` and the fee. (GraphQL is deprecated, removal 2027-01-31; REST `/v0/vaults-v1|vaults-v2/{chainId}:{address}` gives the fee (`fee_wad` / `performance_fee_wad`), and REST `apy-averages` is a trailing average that is not the spot net rate — never present it as live net APY.)
- Fluid, Aave, Kamino, Maple, Euler, Beefy and others: the protocol's own app/API net supply rate after any vault/performance fee (e.g. Beefy `/apy/breakdown` shows `beefyPerformanceFee`).
- DeFiLlama is fine for discovery, 30-day history, and TVL context — never as the quoted vault yield.

In every yield comparison, show **curator/performance fee** and **live net APY** side by side, with source and fetch time. If DeFiLlama's figure differs from the protocol's net rate, flag the gap and use the protocol's net rate. If the protocol net rate cannot be fetched, print `[UNAVAILABLE]` / `[VERIFY LIVE]` — do not fall back to DeFiLlama.

The AVAILABLE POOLS table from DeFiLlama is a discovery list only: re-pull each candidate's protocol net APY and fee before putting it in the decision matrix.

**Do not reuse a dated APY table.** Re-run `fetch_apys.py` every time. Morpho GraphQL is deprecated (removal 2027-01-31); v1 `vaultByAddress` returns `NOT_FOUND` for v2 vaults (Steakhouse / Gauntlet Prime) — look those up with `python3 crypto/morpho_vaults.py <chainId> <vault>` which tries REST `/v0/vaults-v2` then `/v0/vaults-v1`.

If a held Morpho vault prints 0% APY, treat it as idle until the vault address (not the name) is confirmed live.

## BTC entry signal context

Apply the rotation logic when BTC is at or below the 200-week MA:
- **200-week MA** ~$62,237 (June 2026 canonical)
- **MVRV-Z** < 1.0 (accumulation zone)
- **F&G** < 25 (Extreme Fear)
- **Historical median 12-month return** from 200-week MA: ~113%

When the signal is NOT active (BTC well above 200w MA, MVRV-Z > 3, F&G > 60):
change opp-cost column to "N/A — BTC not at entry zone" and skip ROTATE verdicts.

## Done when

- All N wallets scanned (or [UNAVAILABLE] with reason for any failures)
- Per-wallet table complete for each wallet
- Cross-wallet summary table sorted by USD
- Decision matrix with explicit ROTATE/HOLD verdict per position
- Total rotatable capital figure stated
- Gas check: flag any wallet with < 0.003 ETH on mainnet as needing top-up before executing
- Upgrade recommendations printed for all positions where a better pool exists (>1.5% gain, trusted protocol, TVL >$5M) — with DeFiLlama links
