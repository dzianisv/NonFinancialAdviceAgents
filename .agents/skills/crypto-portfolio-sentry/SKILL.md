---
name: crypto-portfolio-sentry
description: "DeFi position skill: daily broken-story watch (depegs, NAV drops, vault share-price haircuts, bad debt, hacks, withdrawal freezes), the multi-chain position lister and snapshot, the deep protocol-exposure scan (history, entry/exit terms), and realized-yield / history audits with realized vs unrealized PnL separated. Use when asked to \"watch my DeFi positions\", \"did this vault break\", \"list my DeFi positions\", \"refresh the DeFi snapshot\", \"what protocols have these wallets used\", \"can I exit this position\", \"what yield did I get last year\", or \"run over vault/LP history\". Read-only; not for stock analysis or placing trades."
---

> **Local configuration:** If `~/.config/crypto-portfolio-sentry/config` exists, read this skill and its references through `python3 <this-skill-directory>/private_config.py <file-relative-to-skill>` (default file: `SKILL.md`). The JSON file keeps user-specific paths, accounts and links outside the repository. `CRYPTO_PORTFOLIO_SENTRY_CONFIG` selects another config file; `CRYPTO_PORTFOLIO_SENTRY_<KEY>` overrides an individual `values` key. Without local configuration, use the generic instructions and ask the user for any required values.

# crypto-portfolio-sentry

Crypto Portfolio Sentry — watches DeFi positions for anomalies (depegs, collateral problems, broken-story news, pool/vault health) and alerts. It is also the canonical home for listing positions, scanning protocol exposure, and auditing realized yield.

Daily broken-story watch for DeFi yield positions. A position's story is the claim its yield rests on: the stablecoin stays pegged, the vault's share price only goes up, the lender's collateral covers the loans. When that claim breaks — depeg, bad debt, default, hack, withdrawal freeze — the yield is not worth the risk, and the owner hears about it the same day.

Privacy: this skill lives in a public repo. Never write wallet labels paired with deposit amounts, wallet addresses, personal names, portfolio totals, or sheet URLs into it. Addresses and labels come from the command line or the cron body at run time.

Routing: `analyst-crypto` is the crypto hub that sends position, watch, scan and realized-PnL questions here. Weekly allocation and from→to tickets belong to `crypto-defi-portfolio-manager`. BTC cycle alerts belong to `crypto-alert-uptrend`. Live net APYs, the T-bill yardstick and the multi-chain position lister live in `crypto-defi-yield-data`.

## Modes

| Mode | Use when | Procedure |
|---|---|---|
| **Daily watch** | "watch my DeFi positions", "did this vault break" | Layer 1 `scripts/watch.py` + Maple check + Layer 2 news scan (below) |
| **Position lister** | "list my DeFi positions", "what's in my wallets" | `scripts/positions.py` (below) and/or the DeBank/Zerion/TON/Solana pipeline in [../crypto-defi-yield-data/references/position-lister.md](../crypto-defi-yield-data/references/position-lister.md) with `../crypto-defi-yield-data/scripts/lister/` |
| **DeFi snapshot** | "refresh the DeFi snapshot", update the DeFi tab of the portfolio sheet | [../crypto-defi-yield-data/references/position-lister.md](../crypto-defi-yield-data/references/position-lister.md) |
| **Deep scan** | "what protocols have these wallets used", "can I exit this and how", "is this vault ERC-4626" | [references/deep-scan-protocol-exposure.md](references/deep-scan-protocol-exposure.md) |
| **History audit** | "audit vault/LP history", "compute realized yield", "what yield did I get last year" | History audit output + realized/unrealized rules (below), [references/history-audit-pnl.md](references/history-audit-pnl.md) with `scripts/pnl/` |

Full restored operating detail (method table, bug list, accounting rules, incentives, loss + compensation, news sources, manual checks) is in [references/sentry-operations.md](references/sentry-operations.md). Read the reference for the mode you run.

Two layers, both daily:

1. **Quantitative (the script).** Pegs and NAVs from public APIs. Deterministic, no judgment. `scripts/watch.py` is the only alerter for this half.
2. **News scan (the agent).** Live headlines per protocol, judged against the story. The cron body carries the owner's position list (never in this skill).

## History audit output (always)

When asked to audit, review, or "run over" vault/LP history or compute realized yield, ALWAYS print one row per position (open and closed) in a table with exactly these columns, in this order:

| Wallet (label + address) | Chain | DeFi app | Vault name + link | Asset type | Deposited (date) | Withdrawn (date or "open") | Amount deposited (USD) | PnL (USD, %, APY) |
|---|---|---|---|---|---|---|---|---|

- PnL = withdrawn + current value − deposited; APY annualized over the holding period.
- Below the table: totals (deposited, PnL, blended APY) and data gaps. Unknown fields say "unknown" and why; never invent numbers.
- Also save the same rows as a CSV.

**Realized vs unrealized, per-protocol attribution (strict):**

- Always separate **realized yield (in-kind tokens and USD)** from **unrealized spot price moves**. If the underlying token was withdrawn and kept or re-staked without being sold, never report a later token price drop as a realized vault loss.
- Attribute PnL **per protocol / per transaction leg**. Never lump a separate wrapper/AMM trade (e.g., a PT/YT swap), perp margin, or bridge fee into the underlying vault's PnL.
- Never headline a combined loss figure without first showing the realized vault yield separately from unrealized spot moves and side trades.
- Wallet-boundary realized yield over a trailing window (1Y, 2Y, YTD): run `scripts/pnl/yield_trace.ts` + `scripts/pnl/boundary_pnl.ts` per [references/history-audit-pnl.md](references/history-audit-pnl.md). Perps, bridge legs and unidentified inflows stay out of the yield headline.

### Incentives and headline APY (Dec 7, 2026 Morpho miss)

- **Headline APY is always split: base rate + incentives.** Print base rate, incentive rate, and the incentive token/campaign end date separately. If the split cannot be sourced, the headline is n/d. Excess over T-bills that is incentives is token/campaign risk, not pool earnings.
- **Incentives belong to the pool row that earned them:** claimed, claimable/unclaimed, pending, each labelled. Realized APY per pool = (share-price/NAV gain + incentives received) over time-weighted capital. Compensation for a loss stays linked to the loss, never blended into pool yield.
- **Token units are not USD** until multiplied by a dated price. State units: raw units → token amount (÷10^decimals) → USD at a named price/date.
- **Price rewards at claim date for yield; the price move after claim is Price PnL.**
- **Floating rate: average over the holding period, per pool** — rate at entry, time-weighted average while held, realized share-price APY, and the gap attribution (rate decay, idle capital, utilization, performance/management fees, incentive share).
- **Entry/exit dates + APY on every position**, holding days, APR vs APY labelled. APY denominator is time-weighted capital.
- **Check ALL reward sources before any total** (Merkl campaigns, protocol-native incentives/points, curator rewards, unclaimed, vesting/expired, airdrops) and list the sources checked. Merkl claimable = `amount − claimed` per token per chain, compared in raw integer units; `pending` is not claimable.
- **A disputed total is rechecked, never defended.**
- Same-class sweeps: fees/gas basis stated; idle-capital drag; LP fees vs impermanent loss as separate legs; perp funding as its own leg; rebasing vs share-price tokens not double-counted; unpriced points carried at $0 with a note; locked/vesting rewards marked illiquid.

Pre-delivery checklist (every box, or n/d with reason): wallet + chain, entry date, exit date or open-as-of, holding days, annualized APY on every row · headline split base + incentives · incentives per pool in token units and USD at claim-date prices · all reward sources checked and listed · no token count carrying a `$` · floating-rate gap attributed · Yield vs Price split on every row · fees/gas basis stated · aggregates recomputed from final rows, incentives counted once · owner-disputed figures rechecked from source.

## Pre-entry / roll sanity gate

Before signing any entry into or roll of a yield pool or a PT/YT fixed-rate AMM:

- **PT / fixed-yield protocols (e.g., Pendle, FIVA):** verify `PT received > USD value of collateral sent`, measured *after* slippage and fees. If `PT received < USD value sent` (negative implied APY, i.e. buying PT above par in a thin AMM), **abort** — that locks in a guaranteed loss at maturity.
- **Slippage cap:** never enter or roll a yield pool if entry/roll slippage exceeds `0.5%` (or about one month of expected yield).

## Watchlist (protocols, not positions)

| Asset | Story that must hold | What breaks it |
|---|---|---|
| Maple syrupUSDC | Overcollateralized institutional loans, collateral covers book | Borrower default, collateral shortfall, self-lending, withdrawal queue freeze |
| Fluid fUSDT | Overcollateralized lending, clean oracles | Bad debt, oracle failure, exploit, DEX/lending pause |
| Morpho vaults (v1 and v2) | Vault share price only rises; underlying markets liquidate cleanly | Share price drop (bad debt), market failure, withdrawable assets = 0 |
| Ethena sUSDe | sUSDe tracks $1 + yield | Depeg, reserve shortfall |
| Lido stETH | stETH tracks ETH 1:1 | stETH/ETH ratio < 0.98 |
| Reserve eUSD (Electronic Dollar) | eUSD tracks $1 | Depeg |
| Hyperliquid HLP vault | Vault equity only rises when market-making and liquidations are profitable | Equity down >2% in a day (vault took losses) |
| Save / Solend cUSDC | cToken exchange rate only rises; reserves liquid | Rate drop, bad debt, withdrawal freeze |
| Storm SLP (USDT/TON) | Vault rate only rises net of trader P&L | Rate drop, vault pause |
| DeDust / Coffee LP (TON) | Pool fees accrue, LP redeemable | Pool drain, depeg of a pool leg |
| Fragmetric fragSOL | Redemption rate (SOL/fragSOL) only rises | Rate drop, exit-queue freeze |
| Veranta jUSDC (junior tranche) | Junior tranche absorbs losses first, yield compensates | Tranche writedown, withdrawal freeze |
| AsterDEX / Lighter perps | Margin + liquidation price as shown in-app | Liquidation — in-app only, no keyless read |
| cbBTC | Wrapped BTC tracks BTC 1:1, Coinbase custody | cbBTC/BTC depeg, custody freeze |
| USDC / USDT | Pegged to $1 | Outside $0.98–$1.02 |

Collateral behind the loans (BTC, ETH, XRP for Maple) matters only through the story: a price crash is not a break by itself — overcollateralized loans are built to survive it. A collateral *depeg* or a liquidation failure is.

Position status, wallet labels, and invested amounts are run-time inputs. Re-verify live before quoting. A withdrawal request sent from the wrong chain queues nothing — confirm the request landed on the chain that holds the position.

## Layer 1 — the script

```bash
python3 scripts/watch.py [--state PATH] [--test-notify] [--hlp WALLET:VAULT] [--morpho CHAIN:VAULT]
```

`--hlp WALLET:VAULT` is repeatable — one per wallet/vault pair. `--morpho CHAIN:VAULT` is repeatable. Wallet and vault addresses come from the command line only and are never hardcoded in the skill.

### API calls

CoinGecko, keyless:

```
GET https://api.coingecko.com/api/v3/simple/price?ids=syrupusdc,ethena-staked-usde,lido-staked-ether,ethereum,usd-coin,tether,electronic-usd&vs_currencies=usd
```

eUSD is Reserve Protocol Electronic Dollar, CoinGecko id `electronic-usd` (the `eusd` id is an unrelated microcap — never use it). Contract on Base: `0xCfA3Ef56d303AE4fAabA0592388F19d7C3399FB4`. Lybra eUSD is a different token. No live price = UNPRICED.

Morpho vault share price, keyless REST (GraphQL retires 2027-01-31 and the v1 lookup misses v2 vaults):

```
GET https://api.morpho.org/v0/vaults-v1/{chain_id}:{address}/state
GET https://api.morpho.org/v1/vaults-v2/{chain_id}:{address}/state
share price = share_price_ray / 1e27
```

Try v1 first; on 404 try v2. Print `withdrawable_assets`. Utilization comes from each allocated Blue market:

```
GET https://api.morpho.org/v0/vaults-v1/{chain_id}:{address}/allocations
GET https://api.morpho.org/v0/blue/markets/{chain_id}:{market_id}/state
utilization = total_borrow_assets / total_supply_assets
```

Hyperliquid HLP vault equity + APR, keyless:

```
POST https://api.hyperliquid.xyz/info
{"type": "userVaultEquities", "user": "<wallet>"}
POST https://api.hyperliquid.xyz/info
{"type": "vaultDetails", "vaultAddress": "<vault>"}
```

3-month T-bill benchmark (yield vs cash): Treasury.gov daily yield curve CSV, `3 Mo` column. Do not use FRED `DGS3MO`.

```
python3 ../crypto-defi-yield-data/scripts/tbill.py
```

Always send an explicit `User-Agent` header to public RPCs and explorers: a 403 is a UA/filter issue until proven otherwise.

### Thresholds

- USDC / USDT / eUSD outside **$0.98–$1.02** → ALERT (depeg).
- syrupUSDC / sUSDe down **>2% vs yesterday** → ALERT (NAV impairment).
- stETH/ETH ratio **< 0.98** → ALERT (stETH depeg; never judge stETH by its USD price — ETH moves).
- Morpho vault share price down **>1% vs yesterday** → ALERT (vault took bad debt / a haircut).
- Hyperliquid HLP vault equity down **>2% vs yesterday** → ALERT. HLP **APR is PRINTED, never alerted**.
- Morpho market utilization **>90%** is PRINTED, never alerted.
- Never alert on a position's own size: withdrawals are the owner's action. Only the share price is protocol-side.

### State and alerting

State: `~/.cache/crypto-portfolio-sentry/state.json`.

The script is the only alerter for layer 1. On ALERT it sends a Telegram message itself via `notify_cmd + [chat_id, text]`. With no `chat_id` it prints TELEGRAM PENDING. Exit 0 on a good price read (even with alerts), 1 if the price fetch fails. A failed Morpho fetch is non-fatal.

### scripts/discover.py

```bash
python3 scripts/discover.py <wallet> [<wallet> ...] [--chain ethereum|base|all]
```

Lists live Morpho v1 **and** v2 vault positions for the given wallets via REST. Addresses come from the command line only.

### Maple credit check (scripts/maple_check.py)

```bash
python3 scripts/maple_check.py [--state PATH] [--backtest]
```

Daily loan-book health for the syrup pools. Keyless GraphQL, stdlib only, print-only WARN lines.

```
POST https://api.maple.finance/v2/graphql
{ syrupGlobals { collateralRatio collateralValue loansValue apy
                 aumTimeSeries(range: WEEK) { loansUsd collateralUsd } } }
```

**Gate — run only while a live syrupUSDC position exists.** Check the latest unified listing first: if no wallet holds syrupUSDC, skip this script and do not report Maple loan-book health — a protocol the owner no longer holds is not an alert. Re-enable only on a verified live syrupUSDC position.

**Cannot see (periodic agent deep-dive, triggered by these warnings or monthly):** borrower identities, the affiliated-wallet share of loans (Nov 2026 Bitquery: ~70% to Maple-affiliated wallets), loan rates, borrower concentration (top-3 ≈ 66% of the book, Nov 26, 2026), and per-loan margin-call distance. No public endpoint exposes them — they need on-chain tracing and third-party assessments (Bitquery, LlamaRisk, TID). A (b)/(c) warning can also fire in a broad crypto selloff (collateral prices falling): a firing means "look at the book", not "money is lost".

Thresholds (all WARN, never auto-alert): collateralRatio < 150%; series ratio down >3pp in 7 days; series loansUsd down >10% in 7 days; syrupUSDC NAV up <0.05% in 7 days while apy >4%. A warning means "look at the book", not "money is lost" — check whether the driver is collateral prices or loan-book shrinkage.

## Unified listing (scripts/positions.py)

```bash
python3 scripts/positions.py --evm <addr> [--evm ...] \
                             --ton <addr> [--ton ...] \
                             --sol <addr> [--sol ...] \
                             [--label <addr>:<name> ...] \
                             [--deposit-cache PATH] [--refresh-deposits]
```

Addresses come from the command line only and are never hardcoded. `--label` is a short display name supplied at run time. A wallet missing from the run's wallet list is invisible to the lister — when a new wallet appears, the cron body must be updated too.

For a DeBank-first EVM snapshot (DeBank owns completeness; per-venue APIs own valuation; Zerion is the cross-check), use [../crypto-defi-yield-data/references/position-lister.md](../crypto-defi-yield-data/references/position-lister.md) and `../crypto-defi-yield-data/scripts/lister/defi_positions.py`.

### Total invested — one uniform rule

Total invested = the sum of the underlying tokens the wallet actually sent INTO the protocol, read from transaction history. No Sheet snapshot is ever a source for invested amounts. n/d is a last resort, with a one-line reason. Approximations are labelled ("≈", "net flow").

- **EVM vault/receipt tokens:** one tokentx scan per wallet via Routescan's keyless Etherscan-compatible API on Ethereum (`https://api.routescan.io/v2/network/mainnet/evm/1/etherscan/api`). Blockscout (`eth.blockscout.com`) returns HTTP 403 from this environment — do not call it. Base / Arbitrum / Optimism tokentx is not on Routescan; Morpho invested uses Morpho REST `.../users/{user}/position/activity`.
- **Solana:** `getSignaturesForAddress` + `getTransaction`. Flows are stored signed (deposits positive, withdrawals negative). Native-SOL flows add back tx fee + created-account rent when the wallet is fee payer.
- **TON:** TonAPI jetton transfer history.
- **Wallet stables:** invested = current balance.
- **Hyperliquid HLP / spot / perps:** protocol API (HLP: `vaultDeposit − vaultWithdraw`; spot: net buy fills; perps: current margin, labelled).
- **Merkl rewards:** $0.00 invested — rewards are income of the pool that earned them, never principal.

Dead discovery sources — do not call:

- Rabby `api.rabby.io/v1/user/token_list` returns `[]`.
- Keyless Zerion returns HTTP 402. Zerion needs `ZERION_API_KEY`.

### Pricing

Receipt / LST tokens price at live redemption/NAV, never par, never 1× underlying, never a static fallback. ERC-4626: on-chain `convertToAssets`. Save/Solend: `cTokenExchangeRate` from `https://api.save.finance/v1/reserves?scope=all&deployment=production` (the old `api.solend.fi` host still answers; prefer Save). fragSOL: Fragmetric fund-account rate. Storm SLP: Storm vault rate. Jupiter Price **v2** is HTTP 404; Solana spot prices use Jupiter Price **v3**:

```
GET https://lite-api.jup.ag/price/v3?ids=<mint>[,<mint>...]
```

Fallback: DefiLlama coins by mint. Rate unreadable → UNPRICED. Unpriced rows are never dropped. DeBank misprices receipt tokens — never use DeBank for NAVs.

### Spam / poison token filters

- TON: "GRAM" alone is not a spam signal (the Coffee DEX LP token is "GRAM/USDT LP"). Filter on UNLOCK / FROZEN / GRAMEVENT / SWPG / $BLUM / TSLA / UNFREEZE, and skip TonAPI `verification == "blacklist"`. The real TON USDT jetton is symbolled `USD₮` (U+20AE): normalize it to USDT and request `currencies=usd`, or the row disappears.
- EVM: drop homoglyph poison tokens and dust spam ("1"/"FAM"/"PAP"/"PORT").
- Solana: query **both** token programs (SPL and Token-2022); querying only SPL once hid a Token-2022 LST account.

### Lending TVL cross-check

DefiLlama yields TVL on Save USDC reports **available cash**, not total deposits. Always cross-check:

```
GET https://api.save.finance/v1/reserves?scope=all&deployment=production
deposits = availableAmount + borrowedAmountWads/1e18
GET https://api.kamino.finance/kamino-market
GET https://api.kamino.finance/kamino-market/{lendingMarket}/reserves/metrics?env=mainnet-beta
```

Print DefiLlama TVL, Save total deposits, Save available cash, and Kamino USDC supply side by side. A capacity or safety score that uses DefiLlama TVL alone is wrong.

### Live shares (Save / Solend)

The obligation `depositedAmount` field is untrusted. Live shares come from the obligation's tx history (cToken minted − burned). A `getTransaction` returning null counts as a failed fetch. If history cannot be fetched, the row is unpriced — never fall back to `depositedAmount`.

### Yield column

Current rate only where a protocol exposes it keyless. Split headline APY into base rate + incentives. Compare annualized yield to the live 3-month T-bill from Treasury.gov. Rows whose rate came from DeFiLlama print with a `(DL discovery)` tag: discovery only, never the quoted yield. The Morpho APY cell prints n/d; quote Morpho net APY per the rule below.

**Live net APY rule (vault yields):** canonical wording in `crypto-defi-yield-data` (`.agents/skills/crypto-defi-yield-data/SKILL.md`). Pull the live net APY after curator/performance fees from the protocol's own API or app, matched by chain + contract address; never quote a DeFiLlama pool APY alone, and never present Morpho REST `apy-averages` as live net APY. If the protocol net rate cannot be fetched, print `[UNAVAILABLE]` / `[VERIFY LIVE]`.



### Risk column

Print a flag only when a live check fires or a documented structural risk applies. ERC-4626 exit gate: read `maxWithdraw(wallet)` on-chain; if it is 0 while balance > 0, print `NO INSTANT REDEEM`. A 0 is a flag, never an error and never a reason to drop or reprice the row. Bridged Base syrupUSDC/sUSDe are not ERC-4626 — never call `maxWithdraw` on them. Name wallet + chain on every zero and every balance.

**STUCK state:** balance > 0 but withdrawable = 0 (or APY 0% with a balance) → flag STUCK, unrealized, not realized, not lost. Dig into WHY it is stuck, why it cannot be retrieved, and what it is waiting for. Only when retrieval is established impossible is it written off ("stuck irreversibly = loss"). A stuck position's paper value is not live value — a vault can print a healthy share price while nothing is withdrawable.

### Accounting rules

- Every external figure carries source + date, **with its primary-source link inline where the figure appears** (sentence, bullet, table cell); computed numbers show formula/inputs; >7 days = STALE.
- Yield comparisons are annualized, with the holding period printed beside them.
- Whole-position denominator: realized/unrealized % include partial exits; a remainder-only % is labelled as such.
- Aggregates are recomputed from rows at delivery.
- Token units are not USD until multiplied by a dated price.
- A value diff is a price diff only if the live balance is read and matches; otherwise UNATTRIBUTED. A position in withdrawal is the first hypothesis for a balance change.
- Check user flows between snapshots before attributing a difference; a user-stated withdrawal/deposit is a fact.
- One position, one row: same-wallet raw + receipt pairs (ETH/stETH, SOL/fragSOL, TON/TON-SLP) count price exposure once.
- Perp-vault pools (Storm/HLP/Veranta): Yield = net pool result, Price = external token price only.
- Common-sense sign check before delivery: negative staking/lending yield, identical percentages on unrelated rows, and yield magnitudes vs holding period are verified, not shipped (`positions.py` prints VALIDATION RED FLAG lines).

### Loss + compensation reconciliation

When a position is hit by a depeg, bad debt or exploit, the loss and any compensation are two legs of ONE event — recorded together, never netted silently.

- A depeg / bad-debt loss on an exited position is a realized exit row: deposit minus what actually came back on-chain, with the incident link beside it.
- Compensation (e.g. a Merkl compensation campaign) is income LINKED to the same incident, with the claim date or "unknown". Show deposit, recovered, compensation and net as separate figures.
- The P&L total shows realized exits, compensation income, and open (unrealized) losses as separate lines and states its basis.
- Merkl claimed totals are split by campaign/reason and linked to the position they compensate.

## Layer 2 — the news scan

```bash
python3 scripts/news.py [--hours 720]
```

Sources: Google News RSS per protocol, CoinTelegraph RSS, Protos RSS, DefiLlama hacks feed, plus browser news search and protocol X accounts for gaps. Default window 720 h (30 days); RSS reach is effectively ~7–10 days, so run the browser queries as a monthly sweep. Dedup against recent daily run logs — alert only on items not already reported. The script surfaces; the agent decides.

- **ALERT:** a concrete event breaking a watched story — default, depeg, NAV fall, bad debt, paused withdrawals/lending, exploit, reserve shortfall.
- **NO ALERT:** launches, APY moves, partnerships, TVL growth, price commentary, listings; a headline that only mentions a hack *near* a protocol — verify first.

One short alert per event, with the source link and what it means for the position. Silent on clean days.

## Manual checks

1. Receipt-token secondary-market price — confirm the pool exists and has real TVL.
2. Maple withdrawal queue — only after a withdrawal request on the chain that holds the position.
3. Aave / Uniswap v3 positions — DeBank profile; manual NPM reads.
4. eUSD peg — Reserve app / CoinGecko `electronic-usd`.

## Known gaps

- AsterDEX / Lighter — in-app only (Aster privacy-enabled accounts return only `accountPrivacy: enabled`).
- Blockscout is 403; Base/Arbitrum/Optimism tokentx has no keyless Routescan route. Morpho history uses Morpho REST activity.
- Rabby returns `[]`. Keyless Zerion returns 402.
- DeBank misprices receipt tokens and is EVM-only.
- Morpho GraphQL is deprecated (2027-01-31); use REST v1 and v2 for state, and the net APY rule above for yields.
- Storm perp margin is not SLP — check Storm's API for open positions before booking a transfer as a loss.
- News judgment is the agent's.

## Done when

A daily run prints peg/NAV/share-price status from live APIs, Morpho reads use REST (v1 and v2), yields quoted are protocol live net APY after fees with the fee shown, Save TVL is cross-checked against `api.save.finance`, no Blockscout/Rabby/keyless-Zerion call is made, history audits separate realized yield from unrealized price moves and side legs, and no personal wallet label, deposit amount, wallet address, or sheet URL appears in the skill or its committed output.
