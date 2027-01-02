# AI chain dependency graph — who earns from whom, who owes whom, what breaks first

Canonical map for the `analyst-hedgefund`, `stocks-report` and `stocks-dip-alert` skills.
Built Nov 21, 2026 (user order). Every amount carries its provenance: **FILED** = in an SEC
filing; **REPORTED** = credible press / company announcement, not filed. Refresh the amounts
from the newest 10-Qs each quarter; a stale amount is marked with its date, never silently reused.

## The chain (money flows left to right: payer → earner)

```mermaid
flowchart LR
  DEMAND[End demand: subscriptions, API, ads, enterprise IT] --> LABS
  subgraph LABS[Labs — the earnings stream is thinnest here]
    OAI[OpenAI<br/>rev run-rate ~$50B/yr REPORTED Oct 2026<br/>compute spend guided $600-750B thru 2030]
    ANT[Anthropic]
  end
  LABS -->|"$250B Azure commitment, Oct 2025"| MSFT
  LABS -->|"$300B / 5 yrs, starts 2027 — REPORTED"| ORCL[Oracle]
  LABS -->|"$22.4B contracts — FILED 8-K"| CRWV[CoreWeave<br/>debt $47.5B — FILED Q3 2026 10-Q]
  LABS -->|"> $100B / 10 yrs Trainium — REPORTED"| AMZN
  LABS -->|"up to 1M TPUs, tens of $B — REPORTED"| GOOG
  subgraph CLOUD[Hyperscalers — CY2026 capex guides]
    MSFT[Microsoft ~$170B, cut from ~$175B Oct 29 2026]
    GOOG[Alphabet $195-205B; LT debt $125.1B FILED]
    AMZN[Amazon ~$220B]
    META[Meta $135-145B]
  end
  MSFT --> NVDA
  GOOG --> NVDA
  AMZN --> NVDA
  META --> NVDA
  ORCL --> NVDA
  CRWV --> NVDA
  GOOG --> AVGO
  META --> AVGO
  LABS --> AVGO
  AMZN --> MRVL
  CLOUD --> AMD
  subgraph CHIPS[Chip designers]
    NVDA[NVIDIA<br/>Q3 FY27 rev $115.8B FILED 8-K]
    AVGO[Broadcom<br/>AI rev $16.7B Q3 FY26 FILED]
    AMD
    MRVL[Marvell]
  end
  CHIPS --> TSM[TSMC — makes nearly all of it<br/>monthly revenue = chain's leading indicator]
  TSM --> EQ[Equipment: ASML, AMAT, LRCX, KLAC]
  NVDA -.->|"$108.5B guarantees — FILED 10-Q Note 10<br/>$105B of it one OpenAI campus, SB Energy"| LABS
  NVDA -.->|"$30B equity, Feb 2026 — REPORTED<br/>the $100B LOI is dead"| OAI
  AVGO -.->|"~$72B backstops on Anthropic chip financing — FILED"| ANT
  AMZN -.->|"$13B invested by Apr 2026, up to $20B more — REPORTED"| ANT
```

Dashed edges are the financing loop: the sellers fund and guarantee the buyers. That loop is
the credit risk — chip revenue is partly paid for with the chip sellers' own balance sheets.

## Earnings streams (who earns, from whom)

| Earner | Pays them | Stream |
|---|---|---|
| OpenAI | subscribers, API customers | ~$50B/yr run-rate (REPORTED, FT Oct 2026) vs $600–750B guided compute spend thru 2030 — the mismatch node of the whole chain |
| Hyperscalers | advertisers, cloud customers, subscribers | fund ~$730B of combined CY2026 capex guides (MSFT ~$170B + GOOG $195–205B + AMZN ~$220B + META $135–145B, REPORTED guides) increasingly with debt — GOOG long-term debt $21.6B → $125.1B in one year (FILED) |
| NVIDIA | hyperscalers, Oracle, CoreWeave, labs | Q3 FY27 revenue $115.8B (FILED 8-K); Microsoft commercial RPO $677B at Sep 30, 2026 (FILED), a large share OpenAI-tied, is the demand backlog behind this |
| Broadcom | Google (TPU), Meta, Anthropic | AI revenue $16.7B in Q3 FY26 (FILED); Anthropic reaches ~3.5 GW of TPU compute through Broadcom from 2027 (FILED 8-K) |
| CoreWeave | OpenAI ($22.4B contracts, FILED), Microsoft | earns compute rent, pays debt service on $47.5B (FILED) secured by depreciating GPUs |
| TSMC | every chip designer above | monthly revenue print is the chain's fastest demand signal |
| Equipment (ASML/AMAT/LRCX/KLAC) | TSMC and the fabs | last to be paid, first orders cut when the chain slows |

## Credit-risk register (ranked by blast radius)

1. **OpenAI's commitments vs its revenue.** ~$50B run-rate against $600–750B of guided compute
   spend thru 2030 (its own revisions already moved: ~$1.4T announced → ~$600B → ~$750B, REPORTED).
   The gap is carried by hyperscaler balance sheets, vendor guarantees and cloud debt.
2. **NVIDIA guarantees: $108.5B max gross exposure (FILED, Q2 FY27 10-Q Note 10)** — $105B of it
   a single counterparty complex (SB Energy / OpenAI Ohio campus), plus $279B of supply &
   capacity purchase commitments inside $366B of total future commitments (FILED). Watch each
   10-Q: guarantees growing faster than revenue = the loop tightening.
3. **Broadcom backstops: ~$72B combined cap (FILED)** on Anthropic chip-financing vehicles
   (Apollo/Blackstone SPVs: ~$29B cap on the $35B June 2026 facility, ~$43B cap on the $63B
   Oct 2026 vehicle). A called backstop converts "AI revenue" into a credit loss.
4. **CoreWeave leverage: $47.5B debt (FILED)** against GPU collateral that loses value every
   generation, with revenue concentrated in a few lab/hyperscaler contracts.
5. **Hyperscaler capex funded by debt.** Microsoft already trimmed its CY2026 guide once
   (Oct 29, 2026, ~$175B → ~$170B, "third-party capacity delays"). One guide cut is a data
   point; two is the chain's earnings stream shrinking at the source.

## Contagion paths (how a break propagates)

- **Lab break (OpenAI/Anthropic misses or restructures):** hits Oracle and CoreWeave first
  (compute receivables), then NVIDIA's campus guarantee and Broadcom's backstops, then chip
  orders → TSMC → equipment. First visible: CoreWeave credit, Oracle backlog commentary.
- **Hyperscaler capex cut:** chip guides at risk within one quarter (NVDA, AVGO, MRVL, AMD),
  then TSMC monthly revenue, then equipment orders. This is the plan's standing kill line.
- **Guarantee/backstop called:** the guarantor's "AI revenue" quality collapses — treat the
  guarantor's earnings as credit earnings from that print on; re-run its deep dive immediately.
- **TSMC monthly revenue rollover (YoY):** chain-wide demand signal, leads reported earnings
  by 1–2 quarters; equipment names fall first, designers follow.

## Node-break watch signals (checked by the daily runs)

1. Any hyperscaler capex guide cut (any of MSFT / GOOG / AMZN / META).
2. A guarantee or backstop called, restructured, or growing faster than the guarantor's revenue
   (NVDA 10-Q Note 10; AVGO 10-Q, every quarter).
3. A lab compute deal restructured or reduced (watch the direction of OpenAI's spend guidance).
4. A CoreWeave credit event: failed refinancing, blown-out spreads, a lost anchor customer.
5. TSMC monthly revenue YoY rollover.
6. NVIDIA / AVGO receivables or inventory growing faster than revenue in a 10-Q
   (the channel-stuffing tell; NVDA Q3 FY27 10-Q due ~Dec 4, 2026 is the next read).
