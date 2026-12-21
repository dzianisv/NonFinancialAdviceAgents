---
name: crypto-audit
description: Audit why a chain/token collapsed or whether it can recover — rented vs organic TVL, distribution moat, fees-to-holder linkage, unlock supply, L2BEAT stage, catalyst verification, numeric re-entry triggers. Use for "why did X token/TVL collapse", "what has to change to get back in", post-TGE red flags. Valuation multiples live in crypto-analyst; screening in crypto-token-screener.
compatibility: opencode
---

# Crypto Audit — why it collapsed, what flips it

Governing: `financial-advisor` proof gate. No buy/sell suggestion without book (title+author) or exact-variant backtest (suite+head+OOS+n); otherwise watch-only, labelled judgment. Fetch live, date every number. Sources: CoinGecko markets (price/mcap/supply/ATH), DefiLlama `/v2/chains` (TVL) + `summary/fees/{slug}` (fees 24h/30d), L2BEAT (stage), project docs/governance (unlocks, fee mechanism). Verify a counterparty claim (Gemini, X post) number by number; name errors.

## Scorecard — 6 checks, each with a number

1. **Rented vs organic TVL.** TVL peak vs now (%); was peak during points/airdrop/incentives? Retention 7–30d post-TGE / post-incentive: TVL, DAU, stablecoins, bridge net flow. Collapse >90% after incentives end = rented.
2. **Distribution moat.** Who owns the funnel (exchange users, wallet default, fiat on-ramp, native consumer app)? "Backed by X" ≠ funnel. Name the anchor app by fees; single app >30% of TVL = concentration risk.
3. **Fees → holder linkage.** Trace adoption → tx → fees → holder. Gas token? Burn/buyback/fee switch live (not proposed)? Who receives sequencer fees? Holder yield %/yr = fees to holders ÷ mcap, minus issuance. 0% = no income thesis. Mcap/annualized fees as multiple, formula shown.
4. **Supply / unlocks.** Circulating %; initial float (<25% flag); insider+VC+team % (>35–40% flag); unlock $/month as % of circulating (>1.5%/mo flag) and as days of avg trading volume to absorb (>5 days flag); unlock end date. Staking issuance %/yr counts as dilution.
5. **Trust / tech friction.** L2BEAT stage (Stage 0 = instant multisig upgrade, no exit window); EVM vs custom language/tooling; halts/outages with dates; sequencer centralization.
6. **Catalyst verification.** Pilot/testnet/pivot: shipped or announced? Audited? Binding vote passed? Does it route volume through public-chain fees to holders, with a disclosed number? Narrative ≠ fees until then.

## Re-entry triggers — numeric, sustained

Price cheaper is not a thesis. State per token, vs dated baselines:
- Fees threshold for 3 straight months with no incentive program running (derive from target Mcap/Fees, e.g. 20×: fees/yr needed = mcap ÷ 20), burn/fee-switch actually executed.
- TVL threshold retained after rewards end; DAU threshold; no single app >30% TVL.
- Structural dates: unlock overhang end, Stage 0→1, fee switch live, catalyst ship dates hit-or-miss.
- Recovery math table: price targets → mcap → fees/yr needed at stated multiple → × vs now. ATH usually not a fundamentals scenario; say so.
- Separate: speculative bounce (unlock end + market beta) vs sustained recovery (fees/linkage). Label which.

## Output — short

Verdict line first (DON'T ADD / watch-only / triggers met), one table (price, mcap, TVL, fees 24h/30d, Mcap/TVL, Mcap/Fees, % from ATH, circulating %), then ≤6 numbered causes with numbers, then triggers. Recap on request: ≤6 lines. No walls of text.

## Worked example — LINEA / STRK, Dec 18, 2026

LINEA $0.00176, mcap $43.1M, TVL $15.7M (peak $1.68B Sep 2025, −99%), fees $26k/30d, −96% ATH, 34% circulating, Stage 0, gas in ETH, surplus-only burn ~$0.25M/yr max.
STRK $0.0459, mcap $370.7M, TVL $33.3M, fees ~$50–65k/30d, −99% ATH, ~79% circulating, ~49% insider, 127M/mo unlocks (1.6% circulating) to Mar 2027, sequencer fees to StarkWare, holder yield 0%.
Base reference: TVL $3,960M, fees ~$101k/day, no token — distribution funnel, no airdrop farming.
Verdict then: DON'T ADD both; monthly trigger watch set Jan 18, 2027 first run.
