# Destination timing: monthly money to dip names, else VOO

**Verdict: FAIL as timing. The dip-routing rule beat VOO only where the
universe itself beat VOO, and it lost to equal-weight DCA into the same
universe — no timing at all — in every universe out of sample.** In the one
universe a 2010 investor could plausibly have picked in advance (the giants
of 2010: XOM, GE, IBM, CSCO, the banks), routing fresh −20% crossings to
single names finished a median −0.8% behind plain VOO DCA in OOS cohorts,
beat it in only 21% of them, and took deeper drawdowns for the privilege.
The Mag-7 version looks spectacular (+328% versus VOO full path) until you
notice that just buying all seven every month, blind, made +811%. That's
not a strategy result. It's a universe you can only pick in hindsight,
diluted by waiting for triggers.

![chart](img/chart.webp)

## Method

Contributions match the continuous-income suite exactly, so A here is A
there: 1/12 unit on the first trading day of each month, Oct 2010 to
2026-12-16 (195 contributions, normalized units), 5 bps per buy, never any
cash, no selling and no rebalancing in any rule. Signals come from prior
closes only. A "first −20% close" is a crossing of −20% against the
trailing 252-day closing high within the last 21 trading days, and credit
widening is the dip-regime-gates definition (HYG/LQD 21-day ratio change
below zero), checked at contribution time.

Trials N = 22 configurations (7 rules × 3 universes + benchmark A) across
5y/10y/OOS-3y/IS-3y cohorts, all of them reported in `log`. Nothing was fit
on in-sample data — the parameters are the round ones from the task. The OOS
judge is complete 3-year cohorts starting ≥2022 (n=24, heavily overlapping,
so bootstrap P is an upper bound on confidence) plus a fresh 2022
contributor; IS 3y cohorts end before 2022 (purged). A PASS, declared
before running, needed the OOS median above both VOO DCA **and** same-
universe equal-weight DCA, with P ≥ 0.95. Drawdown is unitized NAV, because
inflows hide losses in raw portfolio value. Returns are IRR where shown;
CAGR of portfolio value would be meaningless with inflows.

Rules: **B** whole contribution to fresh −20% names when credit is
widening, else VOO · **B25** −25% trigger · **BNG** B without the credit
gate · **BCAP** B with no name above 15% of the portfolio at buy time ·
**C** 50% VOO always, 50% to triggers · **D** knife control, whole
contribution to the single deepest name if it's ≤−20% · **EW** equal-weight
DCA into the whole universe, the control that separates universe from
timing.

### Universes, which are the whole ballgame

- **MAG7** — chosen in 2026 because they won. Pure hindsight.
- **SP100** — about 100 current large caps, hand-assembled. Current
  membership is hindsight too: survivors and promoted winners, no
  demoted or dead names. Broad enough to hold plenty of mediocrity, but
  still flattered.
- **G2010** — 31 names that were among the largest US companies around
  2010 (XOM, GE, IBM, CSCO, BAC, C, INTC, PFE, T, VZ, SLB... plus the
  then-giants AAPL/MSFT/GOOGL/AMZN). Approximate, hand-assembled, and
  still survivorship-biased — every name is still listed, GE is the
  closest thing to a near-zero. It's nonetheless the only universe here
  that doesn't require knowing the future.

## Results

### OOS 3y cohorts, starts ≥2022 (n=24) — the judge

| Config | med vs VOO DCA | beat VOO | boot P | med vs EW same univ | med NAV DD | worst vs VOO |
|---|---|---|---|---|---|---|
| MAG7 B / B25 / C | +2.3% / +1.9% / +1.2% | 100/96/100% | 1.00 | **−23.6 / −24.4 / −25.1%** | −23/−21/−20% | +0.8% |
| MAG7 BNG (no gate) | +7.8% | 96% | 1.00 | −14.6% | −34% | −0.2% |
| MAG7 EW (control) | +35.5% | 100% | — | — | −31% | +5.9% |
| G2010 B / B25 / C | **−0.8% / −1.5% / −0.4%** | 21/0/21% | 0.00 | −0.6 / −2.2 / −0.8% | −19% | −2.7% |
| G2010 BNG | +1.5% | 62% | 0.87 | −0.2% | −17% | −5.7% |
| SP100 B / B25 / C | **−2.4% / −1.9% / −1.2%** | 0/12/0% | 0.00 | −2.0 / −1.6 / −0.6% | −20% | −3.7% |
| SP100 BNG | −1.7% | 17% | 0.00 | −1.9% | −23% | −6.8% |
| A VOO DCA | — | — | — | — | −18.7% | — |

Read the EW column, not the VOO column. Routing never beat simply owning
the universe. Where the universe was chosen honestly, it didn't beat VOO
either.

### Full path and longer cohorts (context, not evidence)

Full path, 16.25 units contributed: A 53.8 (IRR 13.5%, DD −34%). MAG7 EW
489, B 230 (−53% versus EW), BNG 438, C 142. SP100 EW 100, B 117, BNG 200 —
but BNG routed to names in 193 of 195 months, because in a 100-name
universe *something* crossed −20% within the last month almost always.
That's not a dip signal; it's a permanent tilt to recent fallers among
today's survivors, and OOS it still lost to VOO. G2010 EW 55.8, B 56.3,
BNG 60.9 — single-digit differences over 16 years, bought with −32%
drawdowns and 18–31% single-name weights (AMZN, JPM).

Rolling 5y (n=135) tells the same story in the middle: G2010 B median
−0.1% versus VOO (P=0.39, beat it 49%), B25 +1.0% (P=0.93), SP100 B +15.0%
but −0.5% versus its own EW. 10y cohorts (n=75) look kinder to routing in
G2010 (+5.5% median, +0.4% versus EW) because long windows starting
2010–2013 catch banks and energy recovering from the GFC — one episode
carrying the cell, which is exactly what the sub-period check exists to
catch. IS 3y cohorts: G2010 B +0.3%, SP100 B +8.7% versus VOO and +0.2%
versus EW. The parameter plateau is flat in the wrong place: −20% or −25%,
gated or not, capped or split, the timing contribution hovers around zero
once the universe is held fixed.

The credit gate deserves a specific note, because it earned its keep in
dip-regime-gates. Here it mostly just reduced exposure to the universe
(B triggered in 51–84 of 195 months, BNG in 117–193). A gate that improves
*entry price on a name you were going to buy anyway* doesn't automatically
improve a rule where the alternative is VOO and the contribution is small
relative to the portfolio. BCAP barely differed from B outside Mag-7 — with
many trigger names splitting each contribution, a 15% cap at buy time
rarely binds; concentration came from appreciation afterwards (TSLA hit
68% of MAG7 B, NVDA 33% of SP100 B), and a contributions-only rule has no
tool to trim it.

### The knife control D, and why it isn't a discovery

D — every month into the single deepest name — produced the biggest
numbers in the suite: SP100 full path 608, OOS cohorts +58.6% median versus
VOO, beat it 100%. It also held 100% in one name for stretches (BAC in
2011, BA, BSX, META in 2022), took −31% to −64% drawdowns, and in G2010,
the honest universe, its OOS median was −0.5% with a worst cohort −32.5%
behind VOO and an IS worst of −53%. D is a lottery ticket on survivorship:
the deepest large cap in a list of companies we know survived is, by
construction, a company that recovered. Lehman, Enron, Washington Mutual
and every delisted name are missing from all three universes, and D is the
rule that would have bought them with both hands. I won't call that an
edge, and the readme shouldn't either.

### Episodes

2020 (36m fresh contributor): G2010 B +3.6% and SP100 B +6.6% versus VOO —
crash triggers bought energy and banks near the bottom — but MAG7 B lost
1.2% because its triggers bought TSLA into the 2022 collapse. 2022 (36m):
G2010 B −1.4%, SP100 B −1.1%, MAG7 B +4.8% versus VOO and far behind MAG7
EW (+56.5%). Fresh 2022 contributor to Dec 2026: G2010 B −0.3%, SP100 B
+0.1%, MAG7 B +3.2%, drawdowns all close to VOO's −24.6% because by then
most of the money *is* VOO or diversified leftovers.

Beta/alpha of NAV versus VOO (rf=0): MAG7 B 1.38/+10.0% a year full,
1.85/−1.2% OOS. SP100 B 1.23/+4.1%, 1.51/+1.5% OOS. G2010 B 1.03/+0.0%,
1.02/+0.2% OOS. Alpha that shrinks toward zero as the universe gets honest
is universe beta wearing a costume.

## Is this Graham/Bernstein rebalancing in disguise?

Partly, and the distinction explains the result. William Bernstein's
rebalancing bonus (*The Intelligent Asset Allocator*, 2001; *The Four
Pillars of Investing*, 2002) and Benjamin Graham's 25/75 discipline
(*The Intelligent Investor*, ch. 4) both assume fixed target weights,
selling what's up, and assets with similar long-run returns — the bonus
comes from volatility harvesting between comparable assets, and even then
Bernstein presents it as modest and conditional. Destination timing has
none of the machinery: no targets, no selling, and assets whose long-run
returns differ by an order of magnitude. What remains is a one-way ratchet
into whatever fell recently, which is closer to a naive contrarian tilt.
Nick Maggiulli's *Just Keep Buying* (2022, ch. 14) is the nearer reference,
and its conclusion survived another test here: the money should go in on
arrival, and cleverness about the exact day or destination rarely pays for
itself. (Book claims from the continuous-income suite's verified excerpts
plus standard references; I didn't re-verify print editions for this suite,
and the repo's `books/` folder doesn't cover Bernstein or Graham yet.)

If there's a live question left, it isn't this rule. It's whether *target-
weight* rebalancing by contributions — new money to whatever is furthest
below target, VOO included — does what Bernstein claims at contributor
scale. That's a different test, and it was running in parallel as
`rebalance-by-contributions` when this suite finished.

## Caveats

Hindsight universes, stated above and decisive. Survivorship everywhere,
worst for D. Hand-assembled SP100/G2010 lists (in `results.json`), spin-offs
enter when priced, one ticker (MMC) failed to download and is simply absent.
OOS is one macro era — bear, AI bull, 2025 drawdown, 2026 crash — with 24
overlapping cohorts, so effective n is far below 24 and P values are upper
bounds. Full-period and 10y numbers are context, not evidence. Taxes
ignored, which actually flatters nothing here since no rule sells. Costs
5 bps; turnover is contributions only, so 10 bps can't change a ranking
built on gaps of this size — the B-versus-EW OOS gaps are 0.6–25 points
against roughly 0.05 points of extra cost.

Audit: full-path A, MAG7 B and G2010 B recomputed by independent share-sum
code path, exact matches (53.757 / 229.851 / 56.262). Readme numbers match
`results.json` and `log`.

**Bottom line for the continuous-income rule:** invest on arrival into VOO.
If single names get bought, that's a stock-selection decision that has to
justify itself name by name — this test gives no support to automating it
off dip triggers, and it gives active support to not pretending the Mag-7
backtest says otherwise.
