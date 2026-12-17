# archive — superseded scripts, not suites

Legacy single-file backtests (`insider_backtest.py`, `pead_backtest.py`,
`social_momentum_backtest.py`), superseded by the `insider/` suite and the
Dec 12-16 house-standard suites. No `test.py`/`log`/`img/chart.webp` by
design: these are kept as evidence trail only, verdicts are not citable
under the current backtest skill (no OOS/beta-alpha layout). Do not trade
on them; rerun under the skill if a question reopens.

## Out-of-sample limits — a filter, not a certificate

OOS (>=2022) is the judge; full-period numbers are context, never evidence.
Limits: one macro era (post-COVID, high rates, AI capex boom; no 2008-type
crisis), entries cluster in crashes so effective independent sample is far
below entry count, overlapping forward windows make bootstrap P optimistic,
one split is one draw — a lucky rule can pass, especially after many
variants. Mitigations in this suite: sub-period/regime consistency, trial
count declared, parameter plateau where applicable. Escalation before real
money: walk-forward, longer history, CPCV/PBO. (Backtest skill, Dec 16 2026.)
