# Portfolio rules — reserve, ceiling, breakeven, per-name power

Ledger H-036, H-046, H-048, H-014. Run 2026-12-17. Normalized $1 portfolios,
generic rules, no personal amounts. Educational analysis, not financial advice.

**Bottom line**

- **H-036 cash reserve: INCONCLUSIVE at every size, and the effect is mostly
  "own more single names", not timing.** A reserve never waits long in a
  30-name universe — the first trigger lands in about three weeks and all five
  slots usually spend within the year — so holding BIL is barely priced at all.
  2022 cohorts loved it, 2023 cohorts lost to VOO, and no size beats the random
  deployment control by enough to call it skill.
- **H-046 10% ceiling: FAIL as a return rule, real as insurance.** It cut the
  median 3-year drawdown by about 3 points and gave up far more return than
  that, because in this era the cap mostly meant systematically selling the
  winners into VOO.
- **H-048 breakeven exit: the hold leg PASSes mechanically, the breakeven exit
  itself adds nothing.** Down-20% names in this universe recovered 93% of the
  time within five years, so selling into VOO lost — but holding outright beat
  selling at breakeven, and the universe is hindsight winners, which builds
  much of the recovery in.
- **H-014 per-name dip rule: pooled-only, permanently.** No name reaches even
  half the house n≥20 OOS floor for widening −20% triggers. There is no honest
  per-name test to run.

## Method

Universe is the dip-regime-gates 30 names (hindsight — today's liquid leaders,
so every return here is flattered), plus VOO, BIL, HYG, LQD, and TSM for the
power check only. A dip trigger is the first close at or below −20% of the
trailing 252-day closing high with credit widening (HYG/LQD 21-day change < 0,
a labelled proxy, not spreads). Signals execute at the next close. Costs are
5 bps per leg, with 2× sensitivity on the headline rules. IS starts before
2022 and is purged where the forward window crosses into 2022; OOS starts in
2022 or later and carries the verdicts. Cohorts and events overlap heavily,
so the effective sample is far below n and bootstrap P is an upper bound on
confidence. OOS is one macro era — a 2022 bear, an AI bull, no 2008 — and one
split is one draw. 36 return configurations were tried and all are reported;
none was selected as a winner. Hypotheses, split, and verdict rules were
written into `test.py` before the run.

## H-036 — how much cash to hold for the next dip?

Monthly cohorts hold 0/5/10/20% in BIL and the rest in VOO. The reserve splits
into five slots; each new widening −20% trigger in the first 252 days spends
one slot on that name, and anything unspent expires into VOO at one year. The
random control spends the same reserve on random names on random days.
Continuous-income already refuted holding *income* in reserve; this asks about
an existing portfolio, which is a different question.

Terminal value of $1, median cohort. The verdict uses the median paired
difference against VOO, not the difference of medians — 2022 and 2023 cohorts
end at wildly different levels, so subtracting medians compares different
cohorts (the two disagreed in sign here, which is how this got caught).


### 252d

| window | n | VOO | 30-name EW | 5% | 10% | 20% | 10% random | 10% paired diff vs VOO | P | win% | median wait | slots spent |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| IS | 72 | 1.146 | 1.256 | 1.149 | 1.153 | 1.147 | 1.143 | 0.000 | 0.5245 | 50.0% | 18d | 5/5 |
| OOS | 48 | 1.185 | 1.221 | 1.189 | 1.194 | 1.196 | 1.181 | 0.007 | 0.9548 | 62.5% | 18d | 5/5 |

### 756d

| window | n | VOO | 30-name EW | 5% | 10% | 20% | 10% random | 10% paired diff vs VOO | P | win% | median wait | slots spent |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| IS | 49 | 1.470 | 1.842 | 1.485 | 1.482 | 1.467 | 1.481 | 0.021 | 0.9942 | 67.3% | 23d | 5/5 |
| OOS | 24 | 1.751 | 2.174 | 1.738 | 1.732 | 1.734 | 1.748 | 0.048 | 0.9654 | 66.7% | 17d | 5/5 |

The 10% reserve's 3-year OOS paired difference is 0.048 on $1
(P 0.9654, wins 66.7% of cohorts), and 5% and 20% scale almost
exactly linearly (0.024 and 0.095), which is what you'd expect when the
reserve is simply a sleeve of dip names. It still doesn't PASS, for two
reasons. First, the year split flips sign: 2022 starts gained
0.121 while 2023 starts lost 0.031, so the pooled
result is one bear market, not a rule. Second, the random control ends at
1.748 against the strategy's 1.732 — buying random names on random days
did about as well, because in a hindsight universe almost any single-name
sleeve beats VOO (the equal-weight 30 ended at 2.174). Drawdowns didn't
improve either: median max drawdown -19.4% against VOO's -18.7%, since the
cash is gone within months. Doubling costs moves the 10% median from
1.732 to 1.731; turnover isn't the issue.

So the honest answer to "how much cash?" is that this test can't price it,
because a 30-name trigger list spends any reserve almost immediately. A
reserve only becomes a real decision against a short watchlist where triggers
are rare — and that version would have almost no historical episodes, which is
the same power problem H-014 runs into below. Keep it as a sizing preference,
not a proven edge.

## H-046 — does a 10% single-position ceiling help?

Ten tech names start equal weight. Every 21 days anything above the cap trims
into VOO and isn't bought back. Caps 5/10/15/25% and no cap, monthly cohorts.


### 252d IS (n=72, VOO median 1.146)

| cap | median $1 | p10 | median maxDD | worst maxDD | vol | return/|DD| | turnover |
|---|--:|--:|--:|--:|--:|--:|--:|
| 5% | 1.298 | 1.082 | -13.0% | -30.2% | +18.6% | 1.68 | 0.59 |
| 10% | 1.415 | 1.101 | -16.3% | -30.0% | +23.1% | 2.13 | 0.12 |
| 15% | 1.452 | 1.106 | -16.4% | -30.3% | +24.1% | 2.15 | 0.00 |
| 25% | 1.456 | 1.106 | -16.4% | -30.3% | +24.2% | 2.17 | 0.00 |
| none | 1.456 | 1.106 | -16.4% | -30.3% | +24.2% | 2.17 | 0.00 |

### 252d OOS (n=48, VOO median 1.185)

| cap | median $1 | p10 | median maxDD | worst maxDD | vol | return/|DD| | turnover |
|---|--:|--:|--:|--:|--:|--:|--:|
| 5% | 1.247 | 1.037 | -12.9% | -33.9% | +18.1% | 1.38 | 0.60 |
| 10% | 1.297 | 0.962 | -18.2% | -43.9% | +23.3% | 1.27 | 0.16 |
| 15% | 1.315 | 0.940 | -18.9% | -45.7% | +24.5% | 1.33 | 0.02 |
| 25% | 1.314 | 0.940 | -19.0% | -45.7% | +24.6% | 1.32 | 0.00 |
| none | 1.314 | 0.940 | -19.0% | -45.7% | +24.6% | 1.32 | 0.00 |

### 756d IS (n=49, VOO median 1.470)

| cap | median $1 | p10 | median maxDD | worst maxDD | vol | return/|DD| | turnover |
|---|--:|--:|--:|--:|--:|--:|--:|
| 5% | 1.893 | 1.732 | -23.5% | -30.4% | +16.5% | 3.48 | 0.69 |
| 10% | 2.300 | 2.067 | -27.7% | -29.9% | +21.1% | 4.76 | 0.22 |
| 15% | 2.368 | 2.150 | -29.8% | -30.6% | +22.8% | 4.68 | 0.04 |
| 25% | 2.365 | 2.149 | -29.9% | -33.6% | +23.8% | 4.63 | 0.00 |
| none | 2.365 | 2.149 | -29.9% | -35.8% | +24.1% | 4.53 | 0.00 |

### 756d OOS (n=24, VOO median 1.751)

| cap | median $1 | p10 | median maxDD | worst maxDD | vol | return/|DD| | turnover |
|---|--:|--:|--:|--:|--:|--:|--:|
| 5% | 2.069 | 1.647 | -21.4% | -33.9% | +18.6% | 5.00 | 0.73 |
| 10% | 2.441 | 1.857 | -24.3% | -43.9% | +22.9% | 5.74 | 0.34 |
| 15% | 2.633 | 1.925 | -26.2% | -45.7% | +24.9% | 6.28 | 0.15 |
| 25% | 2.730 | 1.948 | -27.1% | -45.7% | +26.8% | 6.38 | 0.02 |
| none | 2.728 | 1.949 | -27.5% | -45.7% | +27.5% | 6.34 | 0.00 |

**Verdict for the 10% cap: FAIL.** Over three years OOS it ended at
2.441 against 2.728 uncapped — about a tenth of terminal wealth — while
shallowing the median drawdown from -27.5% to -24.3%. Return per unit of
drawdown fell from 6.34 to 5.74, so even on its own risk-adjusted terms the
cap didn't pay. The sweep is monotone and there's no sweet spot hiding in it:
tighter cap, less drawdown, much less return, with 25% nearly indistinguishable
from no cap because ten names rarely drift that far in three years. In-sample
told the same story more quietly. Costs aren't the cause (2× costs:
2.439 vs 2.441); selling winners into the index is.

What the cap does buy shows up in the tail rather than the median — worst
cohort drawdown -43.9% capped against -45.7% uncapped, and the single 2015 path in
the chart draws down -39% instead of -55%. That's insurance with a known
premium. It's a perfectly reasonable preference; it just isn't a return rule,
and it shouldn't be cited as one.

## H-048 — hold a loser to breakeven, or move on?

Quarterly entries into each name; an event is the first close down 20%
(separately 30%) from entry within three years. From the event, $1 either
holds until the name closes back at breakeven and then switches to VOO,
switches to VOO immediately, or switches to the most recent fresh widening
dip name. Hold-only is shown too, because it's the comparison that isolates
the breakeven exit itself.


### Down 20% (424 events)

Recovery: 66.0% back to breakeven within a year (n=368), 95.2% within three (n=313), 93.3% within five (n=193), so 6.7% never recovered in five years. Median time to breakeven among those that made it inside five years: 62 trading days (quartiles 25/234).

| horizon | window | n | hold→breakeven | VOO now | fresh dip | hold only | paired diff vs VOO | P | win% | recovered |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 252d | IS | 193 | 1.452 | 1.328 | 1.331 | 1.515 | 0.086 | 1.0 | 69.4% | 73.6% |
| 252d | OOS | 175 | 1.298 | 1.167 | 1.199 | 1.210 | 0.109 | 1.0 | 66.9% | 57.7% |
| 252d | ALL | 368 | 1.356 | 1.224 | 1.277 | 1.366 | 0.091 | 1.0 | 68.2% | 66.0% |
| 756d | IS | 88 | 1.855 | 1.635 | 1.876 | 2.076 | 0.165 | 1.0 | 76.1% | 83.0% |
| 756d | OOS | 120 | 1.899 | 1.573 | 1.542 | 2.124 | 0.298 | 1.0 | 95.0% | 100.0% |
| 756d | ALL | 313 | 1.851 | 1.639 | 1.687 | 2.092 | 0.172 | 1.0 | 80.8% | 95.2% |
| 1260d | IS | 32 | 2.461 | 2.205 | 2.864 | 2.612 | 0.278 | 1.0 | 87.5% | 100.0% |
| 1260d | OOS | 0 | — | — | — | — | — | — | — | — |
| 1260d | ALL | 193 | 2.399 | 2.197 | 2.099 | 2.433 | 0.151 | 1.0 | 72.0% | 93.3% |

### Down 30% (252 events)

Recovery: 54.7% back to breakeven within a year (n=214), 93.7% within three (n=191), 89.6% within five (n=106), so 10.4% never recovered in five years. Median time to breakeven among those that made it inside five years: 176 trading days (quartiles 58/256).

| horizon | window | n | hold→breakeven | VOO now | fresh dip | hold only | paired diff vs VOO | P | win% | recovered |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 252d | IS | 106 | 1.573 | 1.417 | 1.337 | 1.636 | 0.115 | 0.9999 | 67.0% | 63.2% |
| 252d | OOS | 108 | 1.336 | 1.160 | 1.190 | 1.336 | 0.148 | 1.0 | 72.2% | 46.3% |
| 252d | ALL | 214 | 1.473 | 1.253 | 1.288 | 1.465 | 0.125 | 1.0 | 69.6% | 54.7% |
| 756d | IS | 39 | 2.078 | 1.658 | 1.751 | 2.351 | 0.234 | 0.9954 | 69.2% | 69.2% |
| 756d | OOS | 85 | 2.155 | 1.697 | 1.547 | 2.445 | 0.476 | 1.0 | 98.8% | 100.0% |
| 756d | ALL | 191 | 1.956 | 1.669 | 1.727 | 2.367 | 0.291 | 1.0 | 82.2% | 93.7% |
| 1260d | IS | 8 | 2.832 | 2.182 | 2.886 | 2.849 | 0.615 | 1.0 | 100.0% | 100.0% |
| 1260d | OOS | 0 | — | — | — | — | — | — | — | — |
| 1260d | ALL | 106 | 2.497 | 2.185 | 2.283 | 2.736 | 0.189 | 1.0 | 68.9% | 89.6% |

Mechanically this PASSes at both thresholds: three years OOS, holding to
breakeven beat switching to VOO by a median paired 0.298 on $1 for
down-20% events (n=120, wins 95.0%) and 0.476 for down-30% (n=85,
wins 98.8%). Switching to a fresh dip name was worst of all.

Don't take that at face value, for two reasons. The universe is names we know
in 2026 survived and mostly won, so "a loser eventually recovers" is partly
true by construction — a point-in-time universe would include the ones that
went to zero, and the 93% five-year recovery rate would fall. And the
breakeven trigger itself isn't what won: hold-only ended at
2.124 against 1.899 for sell-at-breakeven, so the exit gave up return
relative to just keeping the position. What the test really shows is that
selling a large-cap loser into the index, purely because it's down, has been
a bad trade in this era — and that cost basis is not information. The tail
deserves respect too: the 10th percentile of hold-only is
1.242 and 6.7% of down-20% positions hadn't recovered
after five years. Breakeven as a sell level stays a personal preference, not
a proven rule.

## H-014 — can the dip rule be proven per name? No.

Counts of widening dip crossings, 2015 onward. This is a power check only; no
per-name returns were computed, because with samples this small any per-name
number would be noise dressed as evidence.


Pooled OOS widening −20% triggers: 165 across 30 names over 4.96 years. The busiest single name managed 14; the median name managed 5. Names at the house n≥20 floor: 0.

| name | −20% IS | −20% OOS | −20% OOS usable 63d | all −20% OOS | −25% OOS |
|---|--:|--:|--:|--:|--:|
| NVDA | 7 | 5 | 4 | 17 | 10 |
| MSFT | 3 | 6 | 5 | 13 | 9 |
| AAPL | 10 | 10 | 10 | 16 | 4 |
| AVGO | 14 | 14 | 14 | 28 | 7 |
| GOOGL | 7 | 6 | 4 | 16 | 10 |
| META | 5 | 10 | 7 | 19 | 5 |
| AMZN | 12 | 4 | 4 | 12 | 3 |
| NFLX | 18 | 1 | 1 | 10 | 1 |
| JPM | 4 | 5 | 4 | 9 | 1 |
| BAC | 5 | 5 | 2 | 9 | 10 |
| GS | 12 | 7 | 4 | 18 | 7 |
| UNH | 8 | 4 | 2 | 6 | 3 |
| JNJ | 1 | 0 | 0 | 0 | 0 |
| LLY | 0 | 6 | 6 | 14 | 1 |
| CAT | 12 | 8 | 8 | 20 | 4 |
| HON | 6 | 3 | 3 | 12 | 3 |
| GE | 7 | 7 | 5 | 15 | 0 |
| HD | 5 | 5 | 5 | 13 | 1 |
| WMT | 8 | 7 | 7 | 11 | 3 |
| PG | 4 | 0 | 0 | 3 | 0 |
| PEP | 3 | 2 | 2 | 7 | 3 |
| XOM | 8 | 4 | 3 | 4 | 0 |
| CVX | 16 | 9 | 9 | 16 | 0 |
| LIN | 7 | 3 | 3 | 5 | 0 |
| NEE | 3 | 5 | 5 | 18 | 2 |
| AMGN | 8 | 7 | 7 | 10 | 0 |
| CRM | 12 | 4 | 4 | 10 | 6 |
| ORCL | 13 | 9 | 9 | 16 | 4 |
| ADBE | 13 | 4 | 4 | 8 | 7 |
| COST | 1 | 5 | 5 | 15 | 4 |
| VOO | 2 | 3 | 3 | 6 | 0 |
| TSM | 14 | 4 | 3 | 11 | 5 |

Even the crossings that exist aren't independent — AVGO's 14 OOS triggers
cluster in a handful of selloffs, and whipsaws around the −20% line inflate
the count without adding episodes. VOO itself has 3 widening −20% crossings
OOS, so an index-only version is untestable for the same reason. Waiting
doesn't fix this: at roughly one widening trigger per name per year, a single
name needs about two decades of out-of-sample data to reach n=20, by which
point the company isn't the same company. The pooled rule is the only version
that can ever carry evidence, and per-name dip claims should be labelled as
the pooled rule applied to a name, never as proven for that name.

## Beta and alpha vs VOO (rf=0, daily)

Single continuous paths from 2015 — context, not the verdicts above.

| path | final $1 | CAGR | maxDD | beta full | alpha full | beta OOS | alpha OOS |
|---|--:|--:|--:|--:|--:|--:|--:|
| 10% ceiling | 15.18 | +25.6% | -39.4% | 1.20 | +9.4% | 1.30 | +1.9% |
| Tech, no cap | 38.08 | +35.6% | -55.0% | 1.49 | +16.3% | 1.90 | +10.5% |
| 10% reserve 2015 cohort | 5.00 | +14.4% | -33.9% | 1.02 | +1.4% | 1.05 | +3.2% |
| 30-name equal weight | 16.16 | +26.2% | -41.6% | 1.28 | +9.7% | 1.56 | +8.6% |
| VOO | 4.14 | +12.6% | -34.0% | 1.00 | -0.0% | 1.00 | -0.0% |

## Caveats

Hindsight universe throughout, which flatters single-name sleeves, dip buying,
and especially recovery rates. Cohorts overlap, so n overstates independent
evidence and bootstrap P is optimistic. One OOS era with no 2008-type crisis;
caps and cash would both look better in one. Taxes are ignored, which
penalizes the cap and the switches in real life. Credit widening is a HYG/LQD
price proxy. Five-year breakeven windows have no OOS observations at all,
since 2022 plus five years hasn't happened yet.

Audit: the reserve cohort terminal was recomputed through an explicit share
ledger, the MSFT trigger count through pandas, and path sanity was asserted —
all passed in the run itself. Readme numbers are generated from
`results.json`, not typed.
