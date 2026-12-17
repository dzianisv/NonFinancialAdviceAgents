# Story-break selling (H-045) — FAIL as a return rule, real as insurance

**Verdict: FAIL (return), by the pre-registered rule.** OOS ≥2022, 252d, n=46: selling the
next session into VOO beat holding in 67.4% of episodes and won the median by +7.6pp, but
lost the mean by −10.7pp (bootstrap P(mean diff >0) = 0.097). A few huge recoveries pay for
all the slow bleeders. In-sample it wasn't even close: holding won median and mean. What
selling reliably buys is a thinner left tail — underwater at 252d falls 19.6% → 4.3% OOS,
p10 rises 0.926 → 1.111. That's insurance, and the premium is the right tail.

## The gap, loudly

True guidance cuts and consensus misses need paid point-in-time history; no free archive
exists. This tests the nearest honest filed proxy from EDGAR as-first-reported numbers:
(A) impairment ≥2% of period revenue, (B) revenue YoY ≤−3% with operating margin down ≥3pp,
(C) operating income down ≥50% YoY with revenue down. Announcement = the 8-K 2.02 earnings
release (387 of 388 raw events), sell at the first close after it, 5bps/leg, episodes ≥252
trading days apart per ticker, 100-name Weinstein universe. The proxy cannot tell a
structural break (GIS impairment + shrinking categories) from a cyclical trough the price
already discounted (NVDA and META, Nov/Oct 2022 — both roughly tripled in the next year,
and together they decide the OOS mean). Lynch's judgment call is exactly that distinction;
no filing screen makes it.

## Results, $1 at the break

| Cell 252d | n | P(sell>hold) | diff median | diff mean | boot P(mean>0) | hold med/mean | sell med/mean | P underwater hold→sell |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| ANY OOS | 46 | 67.4% | +0.076 | −0.107 | 0.097 | 1.137/1.309 | 1.202/1.202 | 19.6%→4.3% |
| ANY IS | 121 | 34.7% | −0.077 | −0.123 | 0.000 | 1.259/1.315 | 1.181/1.192 | 14.0%→5.0% |
| IMPAIR OOS | 22 | 77.3% | +0.074 | +0.026 | 0.689 | 1.114/1.147 | 1.200/1.173 | 27.3%→9.1% |
| IMPAIR IS | 38 | 36.8% | −0.120 | −0.098 | 0.008 | 1.242/1.258 | 1.166/1.160 | 15.8%→0% |
| DECLINE OOS | 26 | 57.7% | +0.086 | −0.184 | 0.073 | 1.162/1.411 | 1.221/1.226 | 15.4%→0% |
| COLLAPSE OOS | 14 | 42.9% | −0.086 | −0.251 | 0.084 | 1.307/1.494 | 1.210/1.244 | 14.3%→0% |

63/126d OOS ANY: P(sell>hold) 54.0%/51.0%, diff median +0.015/+0.015, mean −0.021/−0.043 —
no post-earnings drift worth harvesting at this size and liquidity. Random-day 252d
benchmark, same universe: OOS median 1.137, mean 1.207, underwater 29.2%. Broken names held
did *better* than random days on mean (1.309) — the break usually arrives after the price
has fallen. OOS by year (mean diff): 2022 −0.370 (n=11), 2023 +0.014, 2024 +0.148,
2025 −0.231. One regime decides the sign; that's not a rule.

Impairment is the least bad leg OOS (only one with positive mean diff) and the worst
in-sample median. Anyone quoting the OOS impairment number alone is cherry-picking a regime.

## What the literature already said

- **Lynch, *One Up On Wall Street***: sell when the story breaks — but his story is
  per-category judgment (a cyclical at trough earnings is a buy signal in his framework,
  not a sell). This test's failures are mostly names Lynch wouldn't have sold.
- **Bernard & Thomas (1989), post-earnings drift**: bottom-decile surprises drift down
  ~60 days, top-minus-bottom ~4–8% in 1980s samples. Chordia, Subrahmanyam & Tong (2014):
  largely arbitraged away in liquid stocks after decimalization. Our 63d large-cap result
  (mean diff −2.1pp) agrees with the decay, not the original.
- **Odean (1998), disposition effect**: 10,000 brokerage accounts, 1987–93 — winners sold
  beat losers kept by +3.4pp over the next year. That sorts on price vs cost basis, not
  filings, and in a small-cap-heavy retail sample. It says don't hold *because you're down*;
  it doesn't prove a filing screen adds return in mega-caps.
- **Impairments** (Elliott & Shaw 1988; Li, Shroff, Venkataraman & Zhang 2011; Li & Sloan
  2017): announcement reaction negative (~−2.6% around earnings with goodwill impairment),
  impairments are delayed and partly anticipated, and inflated goodwill predicts future
  underperformance more than the charge itself does. The charge is late news — consistent
  with selling after it adding little.
- **Graham, *The Intelligent Investor***: sell discipline is price vs value and portfolio
  policy, not story events. No book gives a mechanical story-break trigger; Lynch gives
  the judgment, Graham gives the valuation anchor.

## Caveats

Survivor universe biases *against* selling — delisted and bankrupt names, where selling
saved everything, aren't in a 2026 large-cap list, and free data can't rebuild a
point-in-time universe with prices. The true mean diff is better than −10.7pp by an amount
we can't measure here; the IS result is so one-sided that survivorship alone probably
doesn't flip the verdict, but "probably" is doing work. Q4 breaks enter via the annual 10-K
or the next Q1. CB/MRK lack usable operating-income tags. Overlapping windows and clustered
2022 episodes mean n=46 overstates independence. Beta/alpha n/a: event paths, and VOO is
the sell leg itself. 2× costs move every diff by −10bps; nothing changes. Trials: 4 event
definitions × 3 horizons = 12 cells, primary (ANY 252d OOS) declared before the run.

## So what governs a real sell?

Judgment, labelled as judgment: structural vs cyclical is the whole question, and the
filing screen can't answer it. Selling a genuinely broken small line costs little expected
return in the median case and buys tail protection plus attention back — that's a defensible
choice, not a proven edge. Selling a cyclical on trough filings is where this rule loses
its money. Execution stays tested (sell-rules): if you exit, market now, no hopeful limit.
