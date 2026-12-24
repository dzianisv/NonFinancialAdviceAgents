# Tax ledger — <TAX_YEAR> (PRIVATE — keep outside any public repo)

Last updated: <YYYY-MM-DD>
Filing status: <single | MFJ | MFS | HOH>
States: <STATE> (residency changes this year: <none | moved from X to Y on date>)

## Prior-year baseline
| Item | Value | Source |
|---|---|---|
| Prior-year total tax (Form 1040 line 24) | <$> | <return file> |
| Prior-year AGI (Form 1040 line 11) | <$> | <return file> |
| Safe-harbor % (110% if AGI > $150,000; > $75,000 MFS) | <100% / 110%> | <computed> |

## Roll-forward issuers (from last year's return)
| Issuer | Form | Last year amount | This year status | Source |
|---|---|---|---|---|
| <EMPLOYER_1> | W-2 | <$> | expected | <return> |
| <BROKER_1> | 1099-B / DIV / INT | <$> | expected | <return> |
| <EXCHANGE_1> | 1099-DA / 1099-MISC | <$> | expected | <return> |
| <PARTNERSHIP_1> | K-1 | <$> | expected | <return> |

Status: expected / received / entered-in-return / verified-on-transcript / n/a (reason)

## Taxable event log (record as events happen)
| Date | Event | Issuer / portal | Shares / amount | Value per unit | Tax withheld | Expected form | Source |
|---|---|---|---|---|---|---|---|
| <date> | <RSU vest> | <EQUITY_PORTAL> | <n> | <$> | <$> | W-2 | <mail/file> |
| <date> | <option exercise> | <EQUITY_PORTAL> | <n> | <$> | <$> | W-2 (NSO) / Form 6251 (ISO) | <mail/file> |
| <date> | <tender offer / sale> | <BROKER> | <n> | <$> | — | 1099-B (check stepped-up basis) | <mail/file> |
| <date> | <crypto disposal> | <EXCHANGE> | <n> | <$> | — | 1099-DA | <explorer/CSV> |
| <date> | <foreign gift > $100,000> | <person/country> | <$> | — | — | Form 3520 | <note> |
| <date> | <residency move> | <STATE_FROM → STATE_TO> | — | — | — | part-year state returns | <note> |

## YTD payments
| Date | Type | Federal | State | Confirmation (last 4) | Source |
|---|---|---|---|---|---|
| <date> | W-2 withholding YTD (<EMPLOYER>) | <$> | <$> | — | <paystub> |
| <date> | Estimated payment (Direct Pay / EFTPS) | <$> | <$> | <####> | <receipt mail> |

## Quarterly safe-harbor log
| Check date | Quarter | Required cumulative | Paid to date | Due | Confidence |
|---|---|---|---|---|---|
| <Jan 5 / Apr 5 / Jun 5 / Sep 5> | <Q4 prior / Q1 / Q2 / Q3> | <$> | <$> | <$> | <EXACT / ESTIMATE> |

## Open human checklist
- [ ] <issuer> — <form> — <URL/place> — <why>
