# H-116 — "Grid & Martingale" sizing scheme (Instagram reel) on SPY

**Verdict: FAIL — on every leg of its own grading rule.** This is a
sizing scheme, not a signal, so it is graded the way the task spec
prescribed: capital demanded, drawdown, and profit per unit of peak
capital. The scheme won **62 of 62 completed cycles (100% win
rate)** — and that is exactly the trap. To bank those wins on SPY
2005–2026 it needed, at the 2009-03-05 close, **$5,497,558,139 of net
cash deployed per $1 of initial equity** (a 5.5-billion× capital
multiple, 39 doubling steps into the 2008 decline), and mid-episode
its mark-to-market equity reached **−$137,605,277 per $1 staked**.
An account with only its $1 and no credit line dies at **step 7 — a
−13.2% dip**. Even granted infinite credit, it earned $1.18 of profit
per $1 of peak capital deployed against buy-and-hold's $8.17 per $1
of its fixed capital. And the demand is **unbounded in principle**:
levels and doubling lots have no stop — a deeper decline than 2008
demands exponentially more. Win rate is not a defense; it is the
marketing.

## The claim

Source: Instagram reel by @ea_forexlab, posted 2026-12-22 —
https://www.instagram.com/reel/DhRmgncR_rD/ ("6 Popular Algorithmic
Trading Strategies", panel 6 of 6; panel 1, Momentum, is H-111).

> A grid of buy levels below price; lot sizes multiply after adverse
> moves, L_i = L_0·m^i; when price recovers to the grid anchor, the
> whole position is banked at a profit.

The reel names **no asset, no grid step, no multiplier value, and no
starting lot size**, and its own footer says *"Illustrative signals ·
Not backtested results."* The mechanics below are our
operationalization, declared before the run — the verdict, however,
does not depend on the friendly choices: every free parameter was set
in the scheme's favor (tiny first lot, liquid index, 22 years that
include a full recovery), and it still fails.

## Method (pre-declared)

- **Asset: SPY** daily closes (house test asset; the reel names
  none). Yahoo adjusted closes, 2005-01-03…2026-12-24, 5,530 rows.
- **Normalized capital:** initial equity E0 = $1. First lot
  L_0 = $0.01 (1% of E0) — deliberately small; a larger L_0 scales
  every multiple below up proportionally.
- **Anchor:** starts at the first close; while flat and the close
  exceeds it, the anchor ratchets up to the close. Buy levels at
  anchor × 0.98^i (2% grid step), i = 1, 2, …
- **Buys (at the day's close):** one lot per level newly crossed;
  lot i costs L_0 × 2^(i−1) dollars (multiplier m = 2). Several lots
  can fire on one gap-down day, all at that close.
- **Reset:** while holding and close ≥ anchor, sell ALL shares at
  that close; cycle closes; new anchor = that close.
- **Costs:** 5 bps on every buy lot and on each cycle-closing sell.
- **Capital accounting:** the scheme may draw an unlimited credit
  line so the full demand is visible. Net invested(t) = cumulative
  buy dollars − net sell proceeds. **Peak capital multiple** =
  max net invested / E0. MTM equity(t) = E0 − net invested(t) +
  shares(t) × close(t). A no-credit account dies the first day net
  invested would exceed its capital.
- **No parameter selection** (step 2%, m = 2 are the spec's) — trial
  count N = 1. **No random control:** random timing is meaningless
  for a sizing scheme whose input is the price path itself; the
  benchmark is buy-and-hold per unit of *its* capital. Declared
  deviation from the usual suite template, per the grading spec.
- **Alpha/beta are not defined** for this scheme — there is no fixed
  capital base to take returns on, which is precisely the defect
  being measured. The chart annotates the capital metrics instead.
- **Windows:** the full path is the headline (the scheme is
  path-dependent); IS (<2022) and OOS (≥2022) are additionally run as
  standalone fresh-start simulations for era detail.
- **Verdict rule (declared before the run, mechanical):** FAIL if
  peak capital multiple > 20×, OR profit per unit of peak capital <
  buy-and-hold's profit per unit of capital, OR capital demand is
  unbounded in principle. All three legs are evaluated below.

## Results

| Window | Completed cycles | Cycle win rate | Max steps in one cycle | Peak capital multiple | Peak date | Min MTM equity (per $1) | Total profit (per $1, w/ infinite credit) | Profit per $1 of peak capital | Buy-and-hold profit per $1 capital |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| Full 2005–2026 | 62 | 100% | 39 | **5,497,558,139×** | 2009-03-05 | **−$137,605,277** | +$6,512,183,628 | **$1.18** | **$8.17** (total +817.14%) |
| IS standalone 2005–2021 | 47 | 100% | 39 | 5,497,558,139× | 2009-03-05 | −$137,605,277 | +$6,512,183,601 | $1.18 | $4.51 (total +450.54%) |
| OOS standalone 2022–2026 | 15 | 100% | 13 | **81.91×** | 2022-09-29 | **−$1.29** | +$27.05 | **$0.33** | **$0.66** (total +65.63%*) |

*Standalone-window convention: each window's simulation and
benchmark start fresh at the window's first close; the OOS
buy-and-hold figure here (+65.63%) is measured from the 2022-01-03
close, the other suites' +66.59% from the 2021-12-31 close. Same
series, different base day — stated so the numbers are not mistaken
for a discrepancy.

Reading the table:

- **The 2008 cycle is the whole story.** From the October 2007
  anchor, SPY's −55% decline crosses 39 grid levels. Cumulative lots
  through step k are 0.01·(2^k − 1) per $1 — step 20 already needs
  $10,486; step 30, $10.7 million; step 39, $5.50 billion. The cycle
  did eventually close (price recovered to the anchor in 2013) and
  banked the profit that makes the "final equity" astronomical —
  *if* someone wired the scheme $5.5 billion per $1 at the bottom
  and tolerated being $137 million underwater per $1 on the way.
- **Without the credit line it is simply dead.** Cumulative demand
  passes $1 at step 7 (0.01·(2^7 − 1) = $1.27) — the level at
  0.98^7, a **−13.2% dip**. Even a 20× reserve dies at step 11 —
  0.98^11, a **−19.9% dip**, an ordinary correction. SPY has had a
  worse dip than that in 2010, 2011, 2015, 2018, 2020, 2022 and 2025.
- **The mild OOS bear does not save it.** Fresh-started in 2022, the
  scheme still demanded 81.91× by 2022-09-29 (13 steps), was
  MTM-insolvent mid-episode (−$1.29 per $1), and earned $0.33 per $1
  of peak capital against holding's $0.66.
- **Completed cycles always win — by construction.** Every buy is
  below the anchor and the exit is at the anchor, so a *completed*
  cycle cannot lose (modulo 5 bps legs, inside the ≥2% first-step
  gap). The 100% win rate over 62 cycles contains zero information
  about the scheme's quality; 100% of the risk sits in the one cycle
  that has not completed yet. At the end of the sample a 6-step cycle
  is open — trivially small this time. In 2009 it was 39 steps.
- **Costs are not the issue** (205 lots over 22 years); the shape of
  the lot ladder is the issue. Halving the grid step or doubling the
  multiplier makes the multiple worse faster; a smaller L_0 only
  delays death by a few steps (each halving of L_0 buys exactly one
  extra level). No parameter choice bounds the demand, because the
  demand is exponential in the depth of the decline and declines are
  not bounded.

## Caveats

- **The astronomical final equity is an artifact of the credit-line
  assumption**, included to show what "the scheme always wins"
  actually costs. No broker extends it; margin liquidation at the
  first MTM breach is the real-world ending, at approximately the
  min-equity point, not the recovery.
- **Closes only.** Intraday lows cross more levels than closes do;
  daily-close accounting *understates* the peak multiple.
- **One path.** SPY recovered from every decline in the sample. An
  asset that does not return to its anchor (a single stock that goes
  to zero, an index in a lost decade) leaves the final cycle open
  forever with the full multiple deployed. The scheme's true
  worst case is not in this table because it is not finite.
- **Survivor asset.** SPY is the friendliest possible test asset —
  diversified, never zero. The reel's home turf (forex EAs, often on
  exotic pairs) is worse.

## Audit

`audit.py` re-implements the accounting with an independent
array-based code path and compares, for all three windows: completed
cycles, peak capital multiple, peak date, max steps, total lots,
final MTM equity, min MTM equity, total profit — **all 24 checks
matched results.json (AUDIT PASS)**.

Files: `test.py` (runnable, fetches SPY if `prices.csv` is absent),
`prices.csv`, `results.json`, `log`, `img/chart.webp` (linear-scale
schemes need a symlog axis here — MTM equity spans −$1.4×10^8 to
+$6.5×10^9 per $1; the axis is labeled).
