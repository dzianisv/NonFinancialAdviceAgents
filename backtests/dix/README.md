# DIX/GEX backtest

Audit folder for the `analyse-smartmoney-darkpool` skill's DIX bands.
Convention: every backtest lives in `backtests/<name>/` with README + script + results.

## Question

The skill used fixed DIX bands (>=45% accumulating, <=40% distributing, 40-45% neutral)
borrowed from SqueezeMetrics' 2018 *Short Is Long* paper (>=45% -> mean +5.3% next
60 market days vs +2.8% overall, 2011-2018 sample). Do those bands, or
trailing-252-session percentile bands, predict S&P 500 forward returns — by era?

## Run

```bash
python3 backtests/dix/dix_backtest.py   # from repo root, stdlib only
```

Downloads `https://squeezemetrics.com/monitor/static/DIX.csv` at run time
(date, price=SPX, dix, gex; not redistributed), prints the report and writes
`results/dix_summary.txt`.

## Results (run 2026-12-15, data 2011-05-02..2026-12-14, 3,929 sessions)

Full output: [`results/dix_summary.txt`](results/dix_summary.txt)

| Check | Result |
|---|---|
| Paper sample 2011-2018, DIX>=45%, fwd 60 | Reproduced: mean +5.36%, hit 90.1%, vs base +2.42% |
| Fixed >=45%, 2022+ | Dead: +2.90% vs base +2.91%. Median DIX 39.5% (2014) -> 47.3% (2025) |
| Fixed <=40%, 2022+ | 7 sessions in ~5 years; band unreachable |
| Percentile quintiles 2022+, fwd 60 | Inverted: bottom quintile +4.27% (88.2% hit), top +0.97% (57.0%) |
| Non-overlapping >=45% episodes, fwd 60 | 2011-2018 n=18 +4.22%; 2022+ n=20 +2.63% |
| GEX<0 -> next 21 sessions | Robust: median realized vol 20.8% vs 11.5% (GEX>=0), higher mean return (rebound days) |
| Latest reading in run | 2026-12-14 DIX 43.00%, 17th percentile (252d), GEX -$0.34B |

## Conclusion

**Don't use DIX >=45% as a buy signal anymore. It worked before 2022, then stopped.**

- High DIX used to mean institutions buying, and the market rose after
  (2011-2018: +5.36% over 60 sessions, 90.1% positive). Since 2022 high DIX
  means nothing (+2.90% vs +2.91% for an average day), because the DIX level
  itself drifted up (median 39.5% in 2014, 47.3% in 2025): 45% used to be
  high, now it is ordinary.
- Low DIX is now the interesting side: since 2022, bottom-quintile DIX
  (lowest 20% of the last year) preceded bounces (+4.27% over 60 sessions,
  88.2% positive), while top-quintile DIX gave +0.97% (57.0% positive).
- Negative GEX still works, for volatility: next-21-session realized vol
  20.8% vs 11.5% when GEX is positive. Expect large moves, either direction.
- Reading at run time (2026-12-14): DIX 43.00% = 17th percentile (low),
  GEX -$0.34B. Plain read: bounce possible, volatility high. Not bearish,
  not a buy trigger.
- DIX/GEX is background context only. It never overrides a ticker-level
  decision (earnings, thesis, price triggers).

## Verdict applied to the skill

`analyse-smartmoney-darkpool` now reads DIX percentile-first, caps conviction
since 2022, quotes 45/40 as historical reference only, and weights GEX sign
for volatility. DIX is context, not a trigger.

## Caveats

Overlapping windows inflate n in band/quintile tables (episodes table is the
honest count); SPX price return only (no dividends); percentile uses prior
252 sessions only (no look-ahead); era split at 2022 is the observed level
shift, not pre-registered. Educational analysis only — not financial advice.
