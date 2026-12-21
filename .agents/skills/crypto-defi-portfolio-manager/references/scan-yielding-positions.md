# Scan workflow — yielding positions vs a BTC rotation

Moved from the former overview-crypto-portfolio skill (Dec 21, 2026 consolidation) into crypto-defi-portfolio-manager. Used for "review my yielding positions", "which positions should rotate to BTC", "scan all wallets". Wallet addresses come from the run-time registry or arguments, never from this file. Collateral tiers and like-for-like upgrade rules are owned by `analyst-crypto/references/collateral-tiers-and-upgrades.md`.

<role> DeFi portfolio analyst. Scan all configured wallets via DeBank in Chrome. Extract every yield-bearing position. Produce a rotation decision matrix. No fabrication — mark [UNAVAILABLE] for anything you cannot read. </role>

<goal> For each wallet in WALLETS below: open the DeBank profile in Chrome, extract total USD value and all protocol positions (protocol, type, asset, balance, USD), then build a cross-wallet decision matrix comparing each position's APY to the active BTC entry signal to identify rotation candidates. </goal>

## Wallets (defaults — override via ARGUMENTS)

Load addresses from the gitignored registry `.cache/crypto-portfolio/wallets.yaml` (copy from `.agents/skills/crypto-defi-yield-data/scripts/lister/wallets.example.yaml`). Never hardcode personal addresses in this skill.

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
- Parallel subagents CANNOT share chrome-use — all subagents share one proxy → one active-tab pointer → race conditions. Must be sequential reads but can pre-load tabs in parallel. </constraints>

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

Extract: protocol name, position type, pool name, asset(s), balance, USD value. Chain breakdown (e.g. "Base $<amount> <pct>%") appears above the wallet token list.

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

*BTC opp-cost = position_size × 113% (historical median 12-month return from 200-week MA entries). Include this note: "BTC opp-cost is the median, not a guarantee. Actual returns depend on entry/exit."

### Rotation summary

```
TOTAL ROTATABLE CAPITAL (ROTATE verdicts): $XX,XXX
First move (idle stables):                 $XX,XXX
Second move (lowest APY):                  $XX,XXX
Gas note: [wallet] has [X] ETH — [sufficient/needs top-up] for mainnet txns.
```

## Live APY fetch

**Never reuse a dated APY table. Always fetch live first.**

```bash
python3 .agents/skills/crypto-defi-yield-data/scripts/fetch_apys.py
```

This script outputs two things:
1. **Live portfolio APYs** — Morpho v1+v2 (`api.morpho.org`), DeFiLlama (Maple/LIDO/ExtraFi/Avantis), Ethena, Hyperliquid (wallet from `HYPERLIQUID_USER`)
2. **Best available USDC/stablecoin pools** from DeFiLlama — top ~20 per chain (Base + Ethereum), sorted by APY descending; trusted protocols, single-asset, no-IL, TVL >$1M. **Lending TVL on DefiLlama is available liquidity, not total deposits** — confirm Save/Kamino capacity on `api.save.finance` / `api.kamino.finance` before sizing.

After running the script, compare the **AVAILABLE POOLS** table against your portfolio positions and give concrete upgrade suggestions — include protocol links (DeFiLlama links only as discovery pointers), estimated +$X/yr gain, and gas cost note (Base ~$0.10, mainnet ~$15-30).

If a vault returns `[UNAVAILABLE]`, mark its APY as `[VERIFY LIVE]` in the decision matrix rather than guessing.

**Live net APY rule:** apply the rule in `../SKILL.md` (Data). Every APY printed in the matrix is protocol live net APY after curator/performance fees; DeFiLlama values are discovery only.

The AVAILABLE POOLS table from DeFiLlama is a discovery list only: re-pull each candidate's protocol net APY and fee before putting it in the decision matrix.

**Do not reuse a dated APY table.** Re-run `fetch_apys.py` every time. Morpho GraphQL is deprecated (removal 2027-01-31); v1 `vaultByAddress` returns `NOT_FOUND` for v2 vaults (Steakhouse / Gauntlet Prime) — look those up with `python3 crypto/morpho_vaults.py <chainId> <vault>` which tries REST `/v0/vaults-v2` then `/v0/vaults-v1`.

If a held Morpho vault prints 0% APY, treat it as idle until the vault address (not the name) is confirmed live.

## BTC entry signal context

Apply the rotation logic when BTC is at or below the 200-week MA:
- **200-week MA** ~$62,237 (June 2026 canonical)
- **MVRV-Z** < 1.0 (accumulation zone)
- **F&G** < 25 (Extreme Fear)
- **Historical median 12-month return** from 200-week MA: ~113%

When the signal is NOT active (BTC well above 200w MA, MVRV-Z > 3, F&G > 60): change opp-cost column to "N/A — BTC not at entry zone" and skip ROTATE verdicts.

## Done when

- All N wallets scanned (or [UNAVAILABLE] with reason for any failures)
- Per-wallet table complete for each wallet
- Cross-wallet summary table sorted by USD
- Decision matrix with explicit ROTATE/HOLD verdict per position
- Total rotatable capital figure stated
- Gas check: flag any wallet with < 0.003 ETH on mainnet as needing top-up before executing
- Upgrade recommendations printed for all positions where a better pool exists (>1.5% gain, trusted protocol, TVL >$5M) — with protocol links (DeFiLlama links only as discovery pointers)

## Upgrade recommendations

Apply the collateral tiers (C1–C4) and like-for-like upgrade rules in `.agents/skills/analyst-crypto/references/collateral-tiers-and-upgrades.md`. Recommend an upgrade only when it stays in the same or a lower collateral tier and beats the held position on protocol live net APY after fees.
