# Valuation gate: deploy only when the market is not overvalued?

Run 2026-12-17. Den's question: deep waiting is not correct; deploy
cash if the market is not overvalued — what defines overvalued?
P/E vs median (how many years), Buffett indicator, or what else?

**Answer: valuation predicts 10-year returns strongly, but no gate
reliably beat immediate monthly DCA for continuous income. Median
gates are unusable (they say "wait" 64-74% of history, episodes up
to 35 years). The least-bad gates are extreme + near-high combos,
and even those are insurance with era-dependent payoff, not return.
The one big lump-cash winner, CAPE>30, is a single episode
(1997-2002) in the 10y sample — not proof.**

## Method

Shiller monthly S&P (monthly-average price, dividends, earnings,
CAPE, long rate; datasets mirror of ie_data.xls, 1871-2026) + FRED
NCBEILQ027S/GDP (Buffett: nonfinancial corporate equities / GDP,
publication-lagged 6m from quarter start) + TB3MS for cash. Total
return = price change + D/(12*P_prior). Signals prior data only:
last known t-1, rolling/expanding windows ending t-1. ERP =
1/CAPE - nominal long rate. Practical window 1950-2026, eras
1950-79/1980-99/2000+ declared upfront; fixed round parameters,
nothing fit, so no purge/embargo applies. Costs 5bps. Benchmarks:
immediate DCA / deploy now (= buy-and-hold S&P total return);
random-start distribution = all monthly cohorts. Trials: 20 signals
x (4 income + 2 lump variants) x 2 horizons = 240 nominal cells;
gates are correlated (median pairwise corr 0.42, CAPE family near
1), effective trials far lower. Median signal, income hold 10y:
1.000x DCA — the winner below must be read against that.

Income: 1 unit/yr monthly, 10y/20y rolling cohorts. Hold = reserve
while gate on, deploy when gate off OR price <=-15% from prior peak;
half = half now; f12/f24 = lot forced in after 12/24m. Lump: gated
starts only, wait vs deploy now, 5y/10y.

## The predictive part is real

Forward 10y annualized total return, median, 1950+ starts:
CAPE <15: **15.2%** (n=252) · 15-20: 10.0% · 20-25: 8.5% ·
25-30: 7.9% · >30: **1.5%** (n=55, clustered 1997-2002).
Prior-20y CAPE percentile quintiles: 15.3 / 13.6 / 13.5 / 10.2 /
8.2%. Valuation tells you the decade will probably be poor. It does
not tell you when, and cash earns less than even a poor decade in
most cohorts — that gap is the whole lesson.

## Gates (selected; full 20 in results.json / log)

| Gate | % months "overvalued" | max episode | Income 10y hold med/beat | 1980-99 cohorts | Lump 10y wait med/beat, wait |
|---|---|---|---|---|---|
| CAPE > med10y | 64% | 213m | 0.991 / 33% | 0.908 | 0.951/43%, 33m (p90 105) |
| CAPE > med20y | 68% | 266m | 1.000 / 50% | 0.916 | 1.018/53%, 27m (p90 106) |
| CAPE > medExpanding | 74% | 239m | 1.001 / 51% | 0.915 | 0.989/48%, 30m |
| PE > med20y | 64% | 185m | 1.000 / 47% | 0.909 | 0.988/47%, 27m |
| BUFF > med20y | 68% | 213m | 0.998 / 43% | 0.936 | 0.992/49%, 27m |
| BUFF > medExpanding | 69% | **427m** | 0.998 / 41% | 0.937 | 0.991/48%, 29m |
| CAPE > p80 (20y) | 40% | 125m | 1.002 / 55% | 0.949 | 1.013/52%, 26m (p90 92) |
| BUFF > p80 (20y) | 46% | 126m | 1.000 / 40% | 0.943 | 0.981/46%, 21m |
| CAPE > 25 | 29% | 79m | 1.000 / 17%* | 1.000 | 1.029/60%, 14m (p90 46) |
| CAPE > 30 | 15% | 51m | 1.000 / 25%* | 1.000 | **1.138/74%**, 22m — n=46, one episode |
| ERP < 0 | 48% | 190m | 1.001 / 51% | 0.875 | 1.009/51%, 20m (p90 114) |
| CAPE>p80 & near high (dd>-10%) | 38% | 91m | 1.001 / 53% | 0.943 | 1.016/55%, 16m |
| CAPE>25 & near high | 22% | 33m | 1.000 / 16%* | 0.999 | 1.015/59%, **10m** (p90 25) |

*Low %beat with median 1.000 = gate rarely binds in most cohorts;
when it binds it usually loses a little or wins a little.

How to read the median question directly: **no median window works.**
10y median adapts too fast (calls 1990s bull overvalued late, then
normalizes the bubble); 20y and expanding medians sit below a
structurally rising valuation level, so the gate is on two-thirds of
the time and once stayed on 22 years (CAPE med20y) / 35 years
(Buffett expanding — the ratio trended up as foreign earnings and
public-market share grew, so its old median is meaningless).
Trailing P/E is worst (earnings collapse in recessions makes P/E
spike exactly when prices are low). Percentile (p80 of prior 20y)
beats median only because it binds less. ERP<0 was best in 1966
(+8.6% cohort) and worst in 1980-99 (0.875) — high rates, not cheap
stocks, drove it.

Forced deployment f12/f24 was usually *worse* than pure hold for
median gates (it forces buys mid-bubble, then the reserve is gone
for the dip). Half-size halves both the gain and the damage —
arithmetic, not edge.

## Named cohorts (income, hold vs DCA)

- **1966, 10y:** ERP<0 1.086, CAPE>med20y 1.047, BUFF>p80 1.030,
  CAPE>p80 1.017, CAPE>25 1.000 (CAPE never reached 25 — absolute
  thresholds miss relative bubbles).
- **2000, 10y:** everything 1.02-1.04. Gates helped, modestly,
  because contributions are small next to a lost decade.
- **2021 to Dec 2026 (71m, censored):** CAPE>p80 0.972, CAPE>25 /
  BUFF>p80 0.930, ERP<0 0.911. Waiting cost 3-9% so far, and the
  reserve released on -15% dips, not on valuation normalizing.

Full path 1950-2026: all strategies within 1% of DCA (chart lines
are indistinguishable), max drawdown -49% for every one — gating
new money cannot protect a portfolio that is mostly old money.
CAPE>p80 half: beta 1.00, alpha +0.04%/yr full; beta 1.00,
alpha -0.02%/yr 2000+ (rf=0).

## Today (Dec 2026, prior-month values)

CAPE 38.4 (med10y 31.7, med20y 27.3, p80_20y 33.4, expanding 16.6);
Buffett 259% of GDP (med20y 137%); ERP -2.4pp; price -4.4% from peak
(monthly-avg basis). 18 of 20 gates on. History says the forward
decade from CAPE>30 was poor (one completed episode), and also that
holding income in cash until valuation "normalizes" has taken
years and usually lost to DCA except starting 1966/2000. Both are
true; the second is the tradable one.

## Books (verifiable claims only)

- Robert Shiller, *Irrational Exuberance* (2000): CAPE = price /
  10y average real earnings; high CAPE preceded low 10-20y returns.
  Confirmed here as prediction, not as a timing gate.
- Buffett indicator: Warren Buffett with Carol Loomis, *Fortune*,
  Dec 10 2001 — market cap/GNP "probably the best single measure of
  where valuations stand"; 70-80% attractive, ~200% "playing with
  fire". Our Z.1/GDP version reads 259% now and its median has
  drifted so far that median gates stayed on for decades.
- Nick Maggiulli, *Just Keep Buying* (2022), ch. on buying the dip:
  even perfect dip timing underperformed monthly DCA in >70% of
  40y windows, because cash waits too long. Same mechanism here.

## Verdict

FAIL as a return strategy for continuous income (every gate:
median ~1.000, era losses to 0.875-0.95 in 1980-99, drawdown
unchanged). For existing lump cash, extreme gates (CAPE>25,
CAPE>25 & near high) gave +1.5-2.9% median over 10y with 10-14m
median waits and ~60% win rate — cheap insurance, small and
episode-clustered, INCONCLUSIVE as edge. If a gate is used at all,
evidence favors: absolute/extreme threshold, only near highs,
dip release at -15%, half-size at most — and it should be labeled
insurance with measured cost, never "wait for fair value".
Sizing remains Den's choice.

Caveats: Shiller monthly-average prices (dips understated vs daily);
earnings interpolated/revised in Shiller data, GDP current vintage
(mild look-ahead); US only, one country that won; cohorts overlap
heavily; CAPE>30 10y sample = 1997-2002 only; taxes ignored;
contribution timing cannot protect existing holdings.
Audit: DCA 2000 10y simulation = direct sum, 10.792868 both ways.
